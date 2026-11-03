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

# Level -> (name in the Ansible docs, where this repo sets it, what it is in plain words)
LEVELS: dict[int, tuple[str, str, str]] = {
    2: ("role defaults", "playbooks/roles/ringbearer/defaults/main.yml",
        "A role's starting values. The weakest level: anything else overrides it."),
    3: ("inventory file group vars", "inventory/hosts.yml (under fellowship: vars:)",
        "Group variables written inside the inventory file. Weaker than every group_vars/ folder."),
    4: ("inventory group_vars/all", "inventory/group_vars/all.yml",
        "Variables for every host, in the group_vars/ folder next to the inventory."),
    5: ("playbook group_vars/all", "playbooks/group_vars/all.yml",
        "Variables for every host, in the group_vars/ folder next to the playbook."),
    6: ("inventory group_vars/*", "inventory/group_vars/fellowship.yml",
        "Variables for one named group, in the folder next to the inventory."),
    7: ("playbook group_vars/*", "playbooks/group_vars/fellowship.yml",
        "Variables for one named group, in the folder next to the playbook."),
    8: ("inventory file host vars", "inventory/hosts.yml (under frodo:)",
        "Variables for one host, written inside the inventory file."),
    9: ("inventory host_vars/*", "inventory/host_vars/frodo.yml",
        "Variables for one host, in the host_vars/ folder next to the inventory."),
    10: ("playbook host_vars/*", "playbooks/host_vars/frodo.yml",
         "Variables for one host, in the host_vars/ folder next to the playbook."),
    11: ("host facts / cached set_fact", "fact_cache/ (written by playbooks/seed_fact_cache.yml)",
         "Facts remembered from an earlier run in the fact cache."),
    12: ("play vars", "playbooks/site.yml (vars:)",
         "Variables written directly in the play's vars: section."),
    13: ("play vars_prompt", "playbooks/site.yml (vars_prompt:)",
         "The answer to a question the playbook asks when it starts."),
    14: ("play vars_files", "playbooks/vars/black_gate.yml",
         "Variables loaded from another file by the play's vars_files: list."),
    15: ("role vars", "playbooks/roles/ringbearer/vars/main.yml",
         "A role's vars/main.yml. Strong: it beats the inventory and the play."),
    16: ("block vars", "playbooks/roles/ringbearer/tasks/main.yml (vars: on the block)",
         "Variables on a block. They apply to every task inside the block."),
    17: ("task vars", "playbooks/roles/ringbearer/tasks/report.yml",
         "Variables on a single task. They apply to that task only."),
    18: ("include_vars", "playbooks/roles/ringbearer/vars/cirith_ungol.yml",
         "A file of variables loaded by a task while the play runs."),
    19: ("set_facts / registered vars", "playbooks/roles/ringbearer/tasks/main.yml (set_fact)",
         "A variable set by a task while the play runs (set_fact or register)."),
    20: ("role params", "playbooks/site.yml (under roles:)",
         "A value handed to a role when the play calls it. Beats set_fact."),
    21: ("include params", "playbooks/roles/ringbearer/tasks/main.yml (vars: on include_tasks)",
         "Variables passed into include_tasks. They apply to every included task."),
    22: ("extra vars (-e)", "extra_vars/mount_doom.yml, passed with -e",
         "Variables given on the command line with -e. Nothing beats them."),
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
        print("Ansible failed. Its output is below:\n" + info, file=sys.stderr)
        return 2
    kept = f"levels {min(LEVELS)}-{args.level}" if args.level > min(LEVELS) else f"level {args.level}"
    removed = (f"levels {args.level + 1}-{max(LEVELS)}" if args.level < max(LEVELS) - 1
               else f"level {max(LEVELS)}" if args.level < max(LEVELS) else "nothing")
    name, where, what = LEVELS[won]
    print(f"Kept {kept}. Removed {removed}.")
    print("Your own files were not changed (this ran in a temporary copy).\n")
    print(f"Winner: {value}")
    print(f"Where:  {where}")
    print(f"What:   {what}")
    if args.keep:
        print(f"\nThe temporary copy is kept here, so you can look at the edited files:\n  {info}")
    return 0 if won == args.level else 1


if __name__ == "__main__":
    sys.exit(main())
