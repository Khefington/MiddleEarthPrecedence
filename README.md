# Middle-earth Precedence

A small sandbox for learning **Ansible variable precedence** by taking it apart.

One variable, `the_one_ring`, is defined at **every documented variable level (2–22)**. Each value starts with its level number and follows the Ring's journey: the weakest level leaves it in Gollum's cave, and the strongest (`-e`) casts it into Mount Doom. Run the play and the output tells you which level won. Remove that level and the next one takes over.

Everything runs on `localhost`. Nothing connects to another machine.

## Quick start

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt

ansible-playbook playbooks/site.yml                               # press Enter at the prompt
ansible-playbook playbooks/site.yml -e @extra_vars/mount_doom.yml
```

The first run prints `[21] include params | Held over the Crack of Doom`. The second prints `[22] extra vars | ...`.

Always run commands from the repo root, so Ansible picks up `ansible.cfg`.

## The ladder

Higher numbers win. The numbers match the list in the [Ansible docs](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_variables.html#understanding-variable-precedence).

| # | Level | Where it lives here | Where the Ring is |
|---|---|---|---|
| 1 | command-line values (`-u`, …) | *not a variable; see below* | – |
| 2 | role defaults | `playbooks/roles/ringbearer/defaults/main.yml` | Gollum's cave |
| 3 | inventory file group vars | `inventory/hosts.yml` → `fellowship: vars:` | Bilbo's pocket |
| 4 | inventory `group_vars/all` | `inventory/group_vars/all.yml` | Bag End mantelpiece |
| 5 | playbook `group_vars/all` | `playbooks/group_vars/all.yml` | Frodo's neck, the Shire |
| 6 | inventory `group_vars/*` | `inventory/group_vars/fellowship.yml` | The Prancing Pony |
| 7 | playbook `group_vars/*` | `playbooks/group_vars/fellowship.yml` | Weathertop |
| 8 | inventory file host vars | `inventory/hosts.yml` → `frodo:` | Council of Elrond |
| 9 | inventory `host_vars/*` | `inventory/host_vars/frodo.yml` | Moria |
| 10 | playbook `host_vars/*` | `playbooks/host_vars/frodo.yml` | Galadriel's Mirror |
| 11 | host facts / cached `set_fact` | `fact_cache/` (written by `playbooks/seed_fact_cache.yml`) | Amon Hen |
| 12 | play `vars` | `playbooks/site.yml` | Emyn Muil |
| 13 | play `vars_prompt` | `playbooks/site.yml` | Dead Marshes |
| 14 | play `vars_files` | `playbooks/vars/black_gate.yml` | The Black Gate |
| 15 | role `vars` | `playbooks/roles/ringbearer/vars/main.yml` | Henneth Annûn |
| 16 | block `vars` | `playbooks/roles/ringbearer/tasks/main.yml` | Stairs of Cirith Ungol |
| 17 | task `vars` | `playbooks/roles/ringbearer/tasks/report.yml` | Shelob's Lair |
| 18 | `include_vars` | `playbooks/roles/ringbearer/vars/cirith_ungol.yml` | Tower of Cirith Ungol |
| 19 | `set_fact` / registered vars | `playbooks/roles/ringbearer/tasks/main.yml` | Gorgoroth |
| 20 | role params | `playbooks/site.yml` → `roles:` | Slopes of Mount Doom |
| 21 | include params | `playbooks/roles/ringbearer/tasks/main.yml` → `include_tasks` `vars:` | The Crack of Doom |
| 22 | extra vars (`-e`) | `extra_vars/mount_doom.yml` | Unmade in the fire |

The value is printed by a single `debug` task in `report.yml`. That task sits inside every scope at once: the play, the role, the block, the include and its own task vars. So all 21 levels compete in one place.

## How to experiment

### By hand

Every definition ends with a marker: `# LEVEL:NN`. The `vars_prompt` entry is a block between `# BEGIN LEVEL:13` and `# END LEVEL:13`.

1. Run the play and note the winner.
2. Find that level's line (`grep -rn "LEVEL:21" .`) and comment it out.
3. Run the play again. The next level down wins.

Level 11 is different. Run `ansible-playbook playbooks/seed_fact_cache.yml` once to create the cache. Delete `fact_cache/s1_frodo` (or whatever file is there) to remove that level again.

To reset your edits, run `git checkout .`.

### With the peel script

The peel script does the same thing in a temporary copy, so your files are never changed:

```bash
python3 scripts/peel.py 14          # keep levels 2–14, remove 15–22, show who wins
python3 scripts/peel.py 14 --keep   # also keep the temp copy so you can read the edited files
python3 scripts/peel.py --ladder    # check every level from 22 down to 2
```

### Inspecting without running a play

```bash
ansible-inventory --host frodo                           # inventory-side vars only -> [09]
ansible-inventory --host frodo --playbook-dir playbooks  # adds playbook-adjacent vars -> [10]
ansible-inventory --graph
```

## Gotchas this repo shows (each one is covered by a test)

- **Vars in the inventory file are weak.** `fellowship: vars:` in `hosts.yml` is set on a child group, yet it loses to `inventory/group_vars/all.yml`. Every `group_vars/` directory beats vars written inside the inventory file.
- **Playbook-adjacent beats inventory-adjacent.** `playbooks/group_vars/` and `playbooks/host_vars/` win over their counterparts under `inventory/`.
- **Role `vars/` are not defaults.** Role vars (15) beat inventory, play vars and `vars_files`. Put anything a user should be able to override in `defaults/`.
- **`set_fact` doesn't always win.** It loses to role params (20), include params (21) and `-e` (22).
- **Nothing beats `-e`.** If you pass `-e` twice, the last one wins.
- **`vars_prompt` still asks.** You're prompted even when a higher level will override the answer. Only `-e` skips the prompt.
- **The fact cache leaks into `ansible-inventory`.** Once seeded, `ansible-inventory --host frodo` shows `[11]`. A stale cache can hide changes you make to the inventory.
- **Command-line values are level 1.** `-u frodo` loses to `ansible_user` set anywhere in inventory or vars. It's a CLI setting, not a variable.

## Side quest: the Council of Elrond (group merge order)

This side quest covers what happens when one host is in several groups at the same level.

```bash
ansible-playbook playbooks/council.yml
```

`council_seat` is set in `inventory/group_vars/` for three groups:

- `fellowship`, the parent group.
- `hobbits` and `ringbearers`, both children of `fellowship`.

What happens:

- **sam** gets `hobbits`, because a child group beats its parent.
- **gandalf** gets `fellowship`, because `wizards` doesn't set the variable.
- **frodo** is in both `hobbits` and `ringbearers`. Groups at the same depth merge alphabetically, and `ringbearers` sorts last, so it wins.

Now uncomment the two `ansible_group_priority` lines under `hobbits` in `inventory/hosts.yml` and run the play again. Frodo moves to the hobbits' cushion.

`ansible_group_priority` only works in the inventory source, not in `group_vars/`.

## Proof it's correct

The source of truth is Ansible itself, not this README.

`tests/test_precedence.py` runs real `ansible-playbook` once for each level. It checks that level N wins once every level above it is removed. Together, those 21 runs prove the full order. The tests also check:

- that every level marker exists exactly once
- the double `-e` case
- the council side quest, with and without `ansible_group_priority`
- what `ansible-inventory` shows

```bash
pytest -v
yamllint .
ansible-lint        # pip install ansible-lint; passes the 'production' profile
```

CI (`.github/workflows/ci.yml`) runs the ladder on ansible-core 2.20, 2.21 and 2.22, plus a weekly run that catches behaviour changes in new releases. All three versions pass locally: 2.20.11, 2.21.6 and 2.22.0.

## Layout

```
ansible.cfg                  inventory path, jsonfile fact cache
inventory/                   levels 3, 4, 6, 8, 9 (+ side-quest groups)
playbooks/
  site.yml                   levels 12, 13, 20 (+ vars_files 14)
  group_vars/ host_vars/     levels 5, 7, 10
  vars/black_gate.yml        level 14
  roles/ringbearer/          levels 2, 15, 16, 17, 18, 19, 21
  seed_fact_cache.yml        writes level 11
  council.yml                side quest
extra_vars/mount_doom.yml    level 22
scripts/peel.py              remove levels above N in a temp copy and run
tests/                       the proof
```

## Not covered (yet)

- Config-setting precedence: CLI flag > `ANSIBLE_*` env var > `ansible.cfg` (from `ANSIBLE_CONFIG`, then `./`, then `~/.ansible.cfg`, then `/etc/ansible/`).
- `ANSIBLE_PRECEDENCE`, which reorders levels 3–7.
- `hash_behaviour = merge`, and merging dicts with `combine` instead of replacing them.
