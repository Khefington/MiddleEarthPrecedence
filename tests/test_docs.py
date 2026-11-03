"""Keep the lessons honest: what the docs say must match the files and real Ansible.

Learners follow the lessons literally, so a stale line number or a wrong
"You should see" is a real bug. These tests catch both.
"""
from __future__ import annotations

import re
from pathlib import Path

from conftest import ladder_result

import peel

DOCS = sorted((peel.REPO / "docs").glob("*.md")) + [peel.REPO / "README.md"]
YAML_TEXT = "\n".join(p.read_text() for p in peel.yaml_files(peel.REPO))

RESULT_LINE = re.compile(r'"(?:msg|the_one_ring)":\s*"([^"]*)"')
LEVEL_VALUE = re.compile(r"^\[(\d{2})\]")
STEP_FILE = re.compile(r"Open \*\*`([^`]+)`\*\*")
STEP_LINES = re.compile(r"\*\*lines? (\d+)(?:–(\d+))?\*\*")
YAML_BLOCK = re.compile(r"```yaml\n(.*?)```", re.S)
GREP_LINE = re.compile(r"^((?:playbooks|inventory)/[\w/.-]+\.yml):(\d+):(.*)$", re.M)
REPO_PATH = re.compile(r"`((?:playbooks|inventory|extra_vars|scripts|tests|docs|fact_cache)/[\w./-]*)`")
MD_LINK = re.compile(r"\]\(([^)]+)\)")


def _file_lines(rel: str) -> list[str]:
    return (peel.REPO / rel).read_text().splitlines()


def test_docs_expected_output_matches_ansible():
    checked = 0
    for doc in DOCS:
        for value in RESULT_LINE.findall(doc.read_text()):
            m = LEVEL_VALUE.match(value)
            if m:
                won, actual, info = ladder_result(int(m.group(1)))
                assert won is not None, info
                assert value == actual, f"{doc.name}: docs say {value!r}, Ansible prints {actual!r}"
            else:
                assert f'"{value}"' in YAML_TEXT, f"{doc.name}: {value!r} isn't a value in the repo"
            checked += 1
    assert checked >= 30, f"only {checked} expected outputs found; did the docs format change?"


def test_docs_step_lines_match_files():
    """'Open **`file`** ... line **N** ... ```yaml <line>```' must match the file exactly."""
    checked = 0
    for doc in DOCS:
        for section in re.split(r"^### ", doc.read_text(), flags=re.M)[1:]:
            f, n = STEP_FILE.search(section), STEP_LINES.search(section)
            if not (f and n):
                continue
            block = YAML_BLOCK.search(section, n.end())
            assert block, f"{doc.name}: step '{section.splitlines()[0]}' has no yaml block"
            start, end = int(n.group(1)), int(n.group(2) or n.group(1))
            want = [ln.strip() for ln in block.group(1).splitlines() if ln.strip()]
            have = [ln.strip() for ln in _file_lines(f.group(1))[start - 1 : end]]
            assert want == have, f"{doc.name}: step '{section.splitlines()[0]}': {f.group(1)}:{start}-{end} is {have}"
            checked += 1
    assert checked >= 20, f"only {checked} steps checked; did the docs format change?"


def test_docs_grep_output_matches_files():
    for doc in DOCS:
        for rel, n, content in GREP_LINE.findall(doc.read_text()):
            assert _file_lines(rel)[int(n) - 1] == content, f"{doc.name}: {rel}:{n}"


def test_docs_paths_and_links_exist():
    for doc in DOCS:
        text = doc.read_text()
        for rel in REPO_PATH.findall(text):
            assert (peel.REPO / rel).exists(), f"{doc.name} mentions missing path {rel}"
        for link in MD_LINK.findall(text):
            if link.startswith(("http://", "https://", "#")):
                continue
            target = (doc.parent / link.split("#")[0]).resolve()
            assert target.exists(), f"{doc.name} links to missing {link}"
