"""The proof: real ansible-playbook runs, checked against the documented order.

Run from the repo root:  pytest -v
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from conftest import ladder_result

import peel

PRIORITY_OFF = "          # vars:\n          #   ansible_group_priority: 10\n"
PRIORITY_ON = "          vars:\n            ansible_group_priority: 10\n"


def test_every_level_is_marked_exactly_once():
    """If someone edits the lab and breaks a marker, fail loudly here first."""
    found = peel.find_markers(peel.REPO)
    assert sorted(found) == peel.FILE_MARKED_LEVELS, found
    duplicates = {lvl: where for lvl, where in found.items() if len(where) != 1}
    assert not duplicates, duplicates


@pytest.mark.parametrize("level", sorted(peel.LEVELS, reverse=True))
def test_level_beats_everything_below_it(level):
    """Remove every level above N. Level N must win over all levels below it."""
    won, value, info = ladder_result(level)
    assert won == level, info if won is None else value


def test_no_levels_left_means_undefined(repo_copy):
    """Lesson 5, Step 1: with every level removed, the variable is undefined."""
    peel.comment_out_above(repo_copy, 1)
    out = peel.run(["ansible-playbook", "playbooks/site.yml"], repo_copy, stdin="\n")
    assert out.returncode != 0
    assert "'the_one_ring' is undefined" in out.stdout + out.stderr


def test_last_extra_var_wins():
    won, value, info = peel.peel(22, extra_args=["-e", "the_one_ring='[99] a second -e | Last one wins'"])
    assert won == 99, info if won is None else value


def _council(work: Path) -> dict[str, str]:
    out = peel.run(["ansible-playbook", "playbooks/council.yml"], work)
    assert out.returncode == 0, out.stdout + out.stderr
    return dict(re.findall(r'ok: \[(\w+)\] => \{\s*"msg": "(\w+) \|', out.stdout))


def test_council_group_merge_order(repo_copy):
    seats = _council(repo_copy)
    assert seats["frodo"] == "ringbearers"  # siblings merge alphabetically; r > h
    assert seats["sam"] == "hobbits"  # child group beats parent
    assert seats["gandalf"] == "fellowship"  # wizards sets nothing, parent applies


def test_council_group_priority(repo_copy):
    hosts = repo_copy / "inventory" / "hosts.yml"
    text = hosts.read_text()
    assert PRIORITY_OFF in text, "side-quest lines in hosts.yml changed; update this test"
    hosts.write_text(text.replace(PRIORITY_OFF, PRIORITY_ON))
    assert _council(repo_copy)["frodo"] == "hobbits"


def test_group_priority_is_ignored_in_group_vars(repo_copy):
    """Lesson 6's 'one catch': ansible_group_priority only works in the inventory file."""
    with (repo_copy / "inventory" / "group_vars" / "hobbits.yml").open("a") as f:
        f.write("ansible_group_priority: 10\n")
    assert _council(repo_copy)["frodo"] == "ringbearers"


@pytest.mark.parametrize(
    ("playbook_dir", "seeded", "expected"),
    [(None, False, "[09]"), ("playbooks", False, "[10]"), (None, True, "[11]")],
)
def test_ansible_inventory_view(repo_copy, playbook_dir, seeded, expected):
    """ansible-inventory sees playbook-adjacent vars only with --playbook-dir,
    and it also shows whatever is sitting in the fact cache."""
    if seeded:
        assert peel.run(["ansible-playbook", "playbooks/seed_fact_cache.yml"], repo_copy).returncode == 0
    cmd = ["ansible-inventory", "--host", "frodo"]
    if playbook_dir:
        cmd += ["--playbook-dir", playbook_dir]
    out = peel.run(cmd, repo_copy)
    assert out.returncode == 0, out.stderr
    assert json.loads(out.stdout)["the_one_ring"].startswith(expected)


def test_clear_fact_cache_removes_level_11(repo_copy):
    assert peel.run(["ansible-playbook", "playbooks/seed_fact_cache.yml"], repo_copy).returncode == 0
    assert peel.run(["ansible-playbook", "playbooks/clear_fact_cache.yml"], repo_copy).returncode == 0
    out = peel.run(["ansible-inventory", "--host", "frodo"], repo_copy)
    assert json.loads(out.stdout)["the_one_ring"].startswith("[09]")
