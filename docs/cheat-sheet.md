# Cheat sheet: Ansible variable precedence

**Higher numbers win.** These numbers match the official list in the [Ansible docs](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_variables.html#understanding-variable-precedence).

| # | Level | Plain-English meaning | Where it is in this repo |
| --- | --- | --- | --- |
| **22** | extra vars | `-e` on the command line. **Always wins.** | `extra_vars/mount_doom.yml` (passed with `-e @...`) |
| 21 | include params | `vars:` on an `include_tasks` | `playbooks/roles/ringbearer/tasks/main.yml` |
| 20 | role params | A value passed to a role under `roles:` | `playbooks/site.yml` |
| 19 | set_fact / register | Set by a task while running | `playbooks/roles/ringbearer/tasks/main.yml` |
| 18 | include_vars | A file loaded by a task while running | `playbooks/roles/ringbearer/vars/cirith_ungol.yml` |
| 17 | task vars | `vars:` on one task | `playbooks/roles/ringbearer/tasks/report.yml` |
| 16 | block vars | `vars:` on a block | `playbooks/roles/ringbearer/tasks/main.yml` |
| 15 | role vars | A role's `vars/main.yml`. **Strong!** | `playbooks/roles/ringbearer/vars/main.yml` |
| 14 | vars_files | Files listed in the play's `vars_files:` | `playbooks/vars/black_gate.yml` |
| 13 | vars_prompt | The answer to a question the play asks | `playbooks/site.yml` |
| 12 | play vars | The play's `vars:` section | `playbooks/site.yml` |
| 11 | facts / cached facts | Facts about a host, including saved ones | `fact_cache/` (from `playbooks/seed_fact_cache.yml`) |
| 10 | playbook host_vars | `host_vars/<host>.yml` next to the playbook | `playbooks/host_vars/frodo.yml` |
| 9 | inventory host_vars | `host_vars/<host>.yml` next to the inventory | `inventory/host_vars/frodo.yml` |
| 8 | inventory file host vars | Host variables written in the inventory file | `inventory/hosts.yml` |
| 7 | playbook group_vars | `group_vars/<group>.yml` next to the playbook | `playbooks/group_vars/fellowship.yml` |
| 6 | inventory group_vars | `group_vars/<group>.yml` next to the inventory | `inventory/group_vars/fellowship.yml` |
| 5 | playbook group_vars/all | `group_vars/all.yml` next to the playbook | `playbooks/group_vars/all.yml` |
| 4 | inventory group_vars/all | `group_vars/all.yml` next to the inventory | `inventory/group_vars/all.yml` |
| 3 | inventory file group vars | Group variables written in the inventory file | `inventory/hosts.yml` |
| 2 | role defaults | A role's `defaults/main.yml`. **Weakest variable.** | `playbooks/roles/ringbearer/defaults/main.yml` |
| 1 | command-line values | Settings like `-u`. Not variables; lose to everything. | – |

## Five rules of thumb

1. **`-e` beats everything.**
2. **Closer to the task is stronger:** task > block > role > play > inventory.
3. **A host beats a group. A named group beats `all`. A child group beats its parent.**
4. **Next to the playbook beats next to the inventory.**
5. **Role `defaults/` are weak, role `vars/` are strong.**

## Surprises

- `set_fact` (19) **loses** to role params (20), include params (21) and `-e` (22).
- Group variables written **inside** the inventory file (3) lose to every `group_vars/` folder (4–7).
- A fact cache (11) can keep an **old** value alive. Clear it if a change seems ignored.
- `vars_prompt` (13) still asks its question when a stronger level will override the answer. Only `-e` skips it.
- When a host is in two groups at the same depth, they apply **alphabetically** and the last one wins, unless `ansible_group_priority` is set in the inventory file.

## "I changed a value but nothing happened": a checklist

1. Am I running from the repo root? (`ansible-playbook --version` shows the `config file`.)
2. Did I save the file?
3. Is someone passing `-e`, for example a script or a CI job?
4. Does the role set it in `vars/main.yml`, or does the play pass it as a role param?
5. Is there a `set_fact` for it?
6. Is a stronger file setting it? Search for it: `grep -rn "my_variable" .`
7. Is an old value in the fact cache?

## Handy commands

```bash
ansible-playbook playbooks/site.yml                         # run the lab
ansible-playbook playbooks/site.yml -e @extra_vars/mount_doom.yml
ansible-inventory --host frodo --playbook-dir playbooks     # frodo's variables, without running
ansible-inventory --graph                                   # the group tree
ansible-playbook playbooks/seed_fact_cache.yml              # put level 11 back
ansible-playbook playbooks/clear_fact_cache.yml             # remove level 11
python3 scripts/peel.py 14                                  # keep levels 2-14, see who wins
git checkout -- .                                           # undo all your edits
```
