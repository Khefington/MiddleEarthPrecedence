# For maintainers and instructors

This page is for people who run or change the course. Learners don't need it.

## How the lab works

- `the_one_ring` is set at levels 2–22. Each value starts with `[NN]`, the level number from the [Ansible precedence list](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_variables.html#understanding-variable-precedence).
- Exactly one task prints it: `playbooks/roles/ringbearer/tasks/report.yml`. That task is nested inside the play, the role, a block, an `include_tasks` and its own task vars, so every level competes at that point.
- Every definition carries a machine-readable marker:
  - Single line: `... # LEVEL:NN`
  - Block: `# BEGIN LEVEL:NN` … `# END LEVEL:NN` (only `vars_prompt` uses this)
- Two levels aren't lines in a file:
  - **11** comes from the jsonfile fact cache in `fact_cache/`, written by `playbooks/seed_fact_cache.yml` and emptied by `playbooks/clear_fact_cache.yml`. The cache file isn't committed: its format depends on the ansible-core version, and it stores absolute paths.
  - **22** is `-e @extra_vars/mount_doom.yml`.

## `scripts/peel.py`

`peel.py N` copies the repo to a temp folder, comments out every marker above N, seeds the fact cache when N ≥ 11, adds `-e` when N = 22, runs `site.yml` (answering the prompt with Enter), and parses the `"msg"` line. It pins `ANSIBLE_CONFIG` to the copy, so a learner's own `ANSIBLE_CONFIG` can't interfere. `--ladder` runs every N.

## The tests (`pytest -v`)

| Test | What it proves |
| --- | --- |
| `test_every_level_is_marked_exactly_once` | Every level 2–21 (except 11) has exactly one active marker. |
| `test_level_beats_everything_below_it[N]` | With levels above N removed, real Ansible prints level N. Together, the 21 runs prove the full order. |
| `test_last_extra_var_wins` | With two `-e` flags, the last one wins. |
| `test_council_group_merge_order` / `_priority` | The Lesson 6 results, with and without `ansible_group_priority`. |
| `test_ansible_inventory_view` | What the Lesson 4 `ansible-inventory` commands print. |
| `test_docs_expected_output_matches_ansible` | Every `"msg"` and `"the_one_ring"` result shown in the docs matches what Ansible actually prints. |
| `test_docs_step_lines_match_files` | Every "Open file X, go to line N, it looks like this" step in the lessons matches the file exactly. |
| `test_docs_grep_output_matches_files` | Sample `grep -rn` output in the docs matches the files. |
| `test_docs_paths_and_links_exist` | Every repo path and relative link mentioned in the docs exists. |

**If you change a YAML file:** adding or removing comment lines shifts the line numbers that the lessons quote. The doc tests catch this and say which step to fix.

## Linting

```bash
yamllint .
ansible-lint                                       # 'production' profile
npx markdownlint-cli2 "**/*.md" "#.venv"           # docs
```

## CI

`.github/workflows/ci.yml` runs lint, then `pytest` and `peel.py --ladder` on ansible-core 2.20, 2.21 and 2.22, plus a weekly scheduled run that catches behaviour changes in new releases.

## Adding a level or a new lesson

1. Add the definition with a `# LEVEL:NN` marker.
2. Add the level to `LEVELS` in `scripts/peel.py`, with a plain-English description.
3. Write the step in the lesson using the same shape as the others: **Open `path`**, **line N**, a `yaml` block with the exact line, the run command, and a `text` block with the exact `"msg"` result.
4. Run `pytest -v`. The doc tests will check your step against real Ansible.

## Ideas not covered yet

- Config-setting precedence: CLI flag > `ANSIBLE_*` environment variable > `ansible.cfg` (from `ANSIBLE_CONFIG`, then `./`, then `~/.ansible.cfg`, then `/etc/ansible/`).
- `ANSIBLE_PRECEDENCE`, which reorders levels 3–7.
- `hash_behaviour = merge`, and merging dictionaries with the `combine` filter instead of replacing them.
