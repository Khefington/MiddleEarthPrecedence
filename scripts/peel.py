#!/usr/bin/env python3
"""Peel precedence levels off the repo and ask Ansible which value wins.

    python3 scripts/peel.py 14          # remove levels 15-22, run, show the winner
    python3 scripts/peel.py 14 --keep   # same, but keep the temp copy to inspect
    python3 scripts/peel.py --ladder    # check every level 22 -> 2 (exit 1 on mismatch)

Your working copy is never modified. The script copies the repo to a temp
folder and comments out every definition marked with a level above N:

    some_var: value  # LEVEL:NN          <- single line
    # BEGIN LEVEL:NN ... # END LEVEL:NN  <- block (used for vars_prompt)

Two levels aren't lines in a file, so they're handled differently:
    11 (cached facts)  ->  playbooks/seed_fact_cache.yml runs first when N >= 11
    22 (extra vars)    ->  -e @extra_vars/mount_doom.yml is added when N >= 22
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

# Level -> (name in the Ansible docs, where this repo defines it)
LEVELS: dict[int, tuple[str, str]] = {
    2: ("role defaults", "playbooks/roles/ringbearer/defaults/main.yml"),
    3: ("inventory file group vars", "inventory/hosts.yml (fellowship: vars:)"),
    4: ("inventory group_vars/all", "inventory/group_vars/all.yml"),
    5: ("playbook group_vars/all", "playbooks/group_vars/all.yml"),
    6: ("inventory group_vars/*", "inventory/group_vars/fellowship.yml"),
    7: ("playbook group_vars/*", "playbooks/group_vars/fellowship.yml"),
    8: ("inventory file host vars", "inventory/hosts.yml (frodo:)"),
    9: ("inventory host_vars/*", "inventory/host_vars/frodo.yml"),
    10: ("playbook host_vars/*", "playbooks/host_vars/frodo.yml"),
    11: ("host facts / cached set_fact", "fact_cache/ (via playbooks/seed_fact_cache.yml)"),
    12: ("play vars", "playbooks/site.yml (vars:)"),
    13: ("play vars_prompt", "playbooks/site.yml (vars_prompt:)"),
    14: ("play vars_files", "playbooks/vars/black_gate.yml"),
    15: ("role vars", "playbooks/roles/ringbearer/vars/main.yml"),
    16: ("block vars", "playbooks/roles/ringbearer/tasks/main.yml (block vars:)"),
    17: ("task vars", "playbooks/roles/ringbearer/tasks/report.yml"),
    18: ("include_vars", "playbooks/roles/ringbearer/vars/cirith_ungol.yml"),
    19: ("set_facts / registered vars", "playbooks/roles/ringbearer/tasks/main.yml (set_fact)"),
    20: ("role params", "playbooks/site.yml (roles:)"),
    21: ("include params", "playbooks/roles/ringbearer/tasks/main.yml (include_tasks vars:)"),
    22: ("extra vars (-e)", "extra_vars/mount_doom.yml"),
}
FILE_MARKED_LEVELS = sorted(set(LEVELS) - {11, 22})

LINE_MARKER = re.compile(r"#\s*LEVEL:(\d+)\s*$")
BEGIN_MARKER = re.compile(r"#\s*BEGIN LEVEL:(\d+)\s*$")
END_MARKER = re.compile(r"#\s*END LEVEL:(\d+)\s*$")
RESULT = re.compile(r'"msg":\s*"(\[(\d{2})\][^"]*)"')


def yaml_files(root: Path):
    for path in root.rglob("*.yml"):
        if ".git" not in path.parts and ".github" not in path.parts:
            yield path


def find_markers(root: Path) -> dict[int, list[str]]:
    """Return {level: [file:line, ...]} for every marker in the tree."""
    found: dict[int, list[str]] = {}
    for path in yaml_files(root):
        for n, line in enumerate(path.read_text().splitlines(), 1):
            m = BEGIN_MARKER.search(line)
            if not m and not line.lstrip().startswith("#"):
                m = LINE_MARKER.search(line)  # an active (not commented) definition
            if m:
                found.setdefault(int(m.group(1)), []).append(f"{path.relative_to(root)}:{n}")
    return found


def comment_out_above(root: Path, n: int) -> None:
    for path in yaml_files(root):
        out, in_block = [], None
        for line in path.read_text().splitlines(keepends=True):
            begin, end, single = BEGIN_MARKER.search(line), END_MARKER.search(line), LINE_MARKER.search(line)
            if begin:
                in_block = int(begin.group(1))
            elif end:
                in_block = None
            elif in_block is not None and in_block > n and not line.lstrip().startswith("#"):
                line = _comment(line)
            elif single and int(single.group(1)) > n and not line.lstrip().startswith("#"):
                line = _comment(line)
            out.append(line)
        path.write_text("".join(out))


def _comment(line: str) -> str:
    indent = line[: len(line) - len(line.lstrip())]
    return f"{indent}# {line.lstrip()}"


def run(cmd: list[str], cwd: Path, stdin: str = "") -> subprocess.CompletedProcess:
    env = os.environ.copy()
    # Pin config to the copy, so a learner's ANSIBLE_CONFIG can't leak in.
    env.update(ANSIBLE_CONFIG=str(cwd / "ansible.cfg"), ANSIBLE_NOCOLOR="1", ANSIBLE_FORCE_COLOR="0")
    return subprocess.run(cmd, cwd=cwd, input=stdin, capture_output=True, text=True, env=env)


def peel(n: int, keep: bool = False, extra_args: list[str] | None = None) -> tuple[int | None, str, str]:
    """Return (winning level, winning value, temp dir or full output on failure)."""
    tmp = Path(tempfile.mkdtemp(prefix=f"peel-{n:02d}-"))
    work = tmp / "repo"
    shutil.copytree(REPO, work, ignore=shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache"))
    try:
        # Start with an empty fact cache, whatever the learner has locally.
        cache = work / "fact_cache"
        shutil.rmtree(cache, ignore_errors=True)
        cache.mkdir()
        comment_out_above(work, n)

        if n >= 11:
            seed = run(["ansible-playbook", "playbooks/seed_fact_cache.yml"], work)
            if seed.returncode:
                return None, "", seed.stdout + seed.stderr

        cmd = ["ansible-playbook", "playbooks/site.yml"]
        if n >= 22:
            cmd += ["-e", "@extra_vars/mount_doom.yml"]
        cmd += extra_args or []
        # Press Enter at the vars_prompt (if it's still there).
        result = run(cmd, work, stdin="\n")
        m = RESULT.search(result.stdout)
        if result.returncode or not m:
            return None, "", result.stdout + result.stderr
        return int(m.group(2)), m.group(1), str(work)
    finally:
        if not keep:
            shutil.rmtree(tmp, ignore_errors=True)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("level", nargs="?", type=int, help="highest level to keep (2-22)")
    ap.add_argument("--ladder", action="store_true", help="check every level from 22 down to 2")
    ap.add_argument("--keep", action="store_true", help="keep the temp copy and print its path")
    args = ap.parse_args()

    if args.ladder:
        failures = 0
        print(f"{'keep<=':>6}  {'expected':<30}  {'Ansible says':<84}  ok")
        for n in sorted(LEVELS, reverse=True):
            won, value, _ = peel(n)
            ok = won == n
            failures += not ok
            print(f"{n:>6}  {LEVELS[n][0]:<30}  {value or 'ERROR':<84}  {'yes' if ok else 'NO'}")
        print(f"\n{len(LEVELS) - failures}/{len(LEVELS)} levels behave as documented.")
        return 1 if failures else 0

    if args.level not in LEVELS:
        ap.error(f"level must be one of {min(LEVELS)}-{max(LEVELS)}")
    won, value, info = peel(args.level, keep=args.keep)
    if won is None:
        print("Ansible failed:\n" + info, file=sys.stderr)
        return 2
    removed = [k for k in LEVELS if k > args.level]
    print(f"Removed levels: {', '.join(map(str, removed)) or 'none'}")
    print(f"Winner: {value}")
    print(f"        defined in {LEVELS[won][1]}")
    if args.keep:
        print(f"Temp copy kept at: {info}")
    return 0 if won == args.level else 1


if __name__ == "__main__":
    sys.exit(main())
