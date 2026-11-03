"""The proof: real ansible-playbook runs, checked against the documented order.

Run from the repo root:  pytest -q
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import peel  # noqa: E402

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
    won, value, info = peel.peel(level)
    assert won == level, info if won is None else value


def test_last_extra_var_wins():
    won, value, info = peel.peel(22, extra_args=["-e", "the_one_ring='[99] a second -e | Last one wins'"])
    assert won == 99, info if won is None else value


def _copy_repo(tmp_path: Path) -> Path:
    work = tmp_path / "repo"
    shutil.copytree(peel.REPO, work, ignore=shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache"))
    shutil.rmtree(work / "fact_cache")  # start clean, whatever is cached locally
    (work / "fact_cache").mkdir()
    return work


def _council(work: Path) -> dict[str, str]:
    out = peel.run(["ansible-playbook", "playbooks/council.yml"], work)
    assert out.returncode == 0, out.stdout + out.stderr
    return dict(re.findall(r'ok: \[(\w+)\] => \{\s*"msg": "(\w+) \|', out.stdout))


def test_council_group_merge_order(tmp_path):
    seats = _council(_copy_repo(tmp_path))
    assert seats["frodo"] == "ringbearers"  # siblings merge alphabetically; r > h
    assert seats["sam"] == "hobbits"  # child group beats parent
    assert seats["gandalf"] == "fellowship"  # wizards sets nothing, parent applies


def test_council_group_priority(tmp_path):
    work = _copy_repo(tmp_path)
    hosts = work / "inventory" / "hosts.yml"
    text = hosts.read_text()
    assert PRIORITY_OFF in text, "side-quest lines in hosts.yml changed; update this test"
    hosts.write_text(text.replace(PRIORITY_OFF, PRIORITY_ON))
    assert _council(work)["frodo"] == "hobbits"


@pytest.mark.parametrize(
    ("playbook_dir", "seeded", "expected"),
    [(None, False, "[09]"), ("playbooks", False, "[10]"), (None, True, "[11]")],
)
def test_ansible_inventory_view(tmp_path, playbook_dir, seeded, expected):
    """ansible-inventory sees playbook-adjacent vars only with --playbook-dir,
    and it also shows whatever is sitting in the fact cache."""
    work = _copy_repo(tmp_path)
    if seeded:
        assert peel.run(["ansible-playbook", "playbooks/seed_fact_cache.yml"], work).returncode == 0
    cmd = ["ansible-inventory", "--host", "frodo"]
    if playbook_dir:
        cmd += ["--playbook-dir", playbook_dir]
    out = peel.run(cmd, work)
    assert out.returncode == 0, out.stderr
    assert json.loads(out.stdout)["the_one_ring"].startswith(expected)
