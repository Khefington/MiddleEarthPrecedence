"""Act like a learner: follow Lessons 2-5 literally, in order, in a fresh copy.

For every step, the test:
  1. makes the edit the step describes: types "# " in front of the text on the
     quoted line(s), exactly as a learner would
  2. runs the step's bash commands
  3. checks the output against the step's "You should see" block

This catches problems the per-level tests can't see, such as a step that only
works if an earlier step was done differently.
"""
from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

from test_docs import STEP_FILE, STEP_LINES

import peel

LESSONS = ["02-tasks-and-roles.md", "03-the-play.md", "04-the-inventory.md", "05-the-last-level.md"]
BASH_BLOCK = re.compile(r"```bash\n(.*?)```", re.S)
SHOULD_SEE = re.compile(r"\*\*You should see[^\n]*\n+\s*```text\n(.*?)```", re.S)
MSG = re.compile(r'"msg":\s*"([^"]*)"')
SKIP = ("peel.py --ladder",)  # slow, and already covered by test_precedence.py


def _sh(cmd: str, cwd: Path) -> str:
    env = os.environ | {"ANSIBLE_CONFIG": str(cwd / "ansible.cfg"), "ANSIBLE_NOCOLOR": "1", "GIT_PAGER": "cat"}
    out = subprocess.run(["bash", "-c", cmd], cwd=cwd, input="\n", capture_output=True, text=True, env=env)
    return out.stdout + out.stderr


def _comment_lines(path: Path, start: int, end: int) -> None:
    lines = path.read_text().splitlines(keepends=True)
    for i in range(start - 1, end):
        body = lines[i].lstrip()
        lines[i] = lines[i][: len(lines[i]) - len(body)] + "# " + body
    path.write_text("".join(lines))


def test_follow_the_lessons_literally(repo_copy):
    # Lesson 0 setup that the lessons depend on: a git repo and a seeded cache.
    _sh("git init -q && git add -A && git -c user.name=t -c user.email=t@t commit -qm start", repo_copy)
    _sh("ansible-playbook playbooks/seed_fact_cache.yml", repo_copy)

    steps = 0
    for lesson in LESSONS:
        text = (peel.REPO / "docs" / lesson).read_text()
        for section in re.split(r"^### ", text, flags=re.M)[1:]:
            title = f"{lesson}: {section.splitlines()[0]}"
            f, n = STEP_FILE.search(section), STEP_LINES.search(section)
            if f and n:
                _comment_lines(repo_copy / f.group(1), int(n.group(1)), int(n.group(2) or n.group(1)))

            output = ""
            for block in BASH_BLOCK.findall(section):
                for cmd in block.strip().splitlines():
                    if cmd.strip() and not any(s in cmd for s in SKIP):
                        output = _sh(cmd, repo_copy)

            expected = SHOULD_SEE.findall(section)
            if not expected:
                continue
            want = expected[-1]
            if "is undefined" in want:
                assert "'the_one_ring' is undefined" in output, title
            elif MSG.search(want):
                got = MSG.findall(output)
                assert got and got[0] == MSG.search(want).group(1), f"{title}\n{output[-1500:]}"
            else:  # e.g. peel.py output: every expected line must appear
                for line in filter(str.strip, want.splitlines()):
                    assert line.strip() in output, f"{title}: missing {line!r}\n{output}"
            steps += 1

    assert steps >= 21, f"only {steps} steps verified"
