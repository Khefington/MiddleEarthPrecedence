# Glossary

The words used in this course, in plain English, in alphabetical order.

**Ansible:** a tool that runs tasks on many computers at once, from a description written in YAML files. People use it to set up servers, install software and change settings.

**ansible.cfg:** Ansible's settings file. Ansible only reads the one in the folder you run commands from, which is one reason to always work from the repo root.

**Block:** a way to group several tasks inside a playbook or role, so they can share settings such as `vars:`.

**Child group:** a group inside another group. In this repo, `hobbits` is a child of `fellowship`. A child group's variables beat its parent's.

**Comment:** a line in a YAML file that starts with `#`. Ansible ignores comments. In this course, you "remove" a level by turning its line into a comment.

**Extra vars:** variables given on the command line with `-e`. The strongest level (22).

**Fact:** a piece of information about a host, such as its operating system or IP address. Facts can also be set by `set_fact`.

**Fact cache:** a place where Ansible saves facts between runs. This repo keeps it in the `fact_cache/` folder.

**git:** a tool that tracks changes to files. In this course, you use it to undo your edits (`git checkout -- .`).

**Group:** a named set of hosts, such as `hobbits`. Every host is also in the special group `all`.

**group_vars/:** a folder of variable files for groups. The file name is the group name: `group_vars/hobbits.yml` is for the `hobbits` group.

**Host:** one machine that Ansible manages. In this repo, all the hosts are really your own computer, with Fellowship names.

**host_vars/:** a folder of variable files for single hosts. The file name is the host name: `host_vars/frodo.yml` is for `frodo`.

**include_tasks:** a task that pulls in more tasks from another file while the play runs.

**include_vars:** a task that loads a file of variables while the play runs.

**Inventory:** the list of hosts and groups. Here it's `inventory/hosts.yml`.

**Level:** one of the places a variable can be set, ranked by precedence. Higher levels win.

**Module:** the piece of code that does a task's actual work. `ansible.builtin.debug` (print a message) and `ansible.builtin.set_fact` (set a variable) are modules.

**Play:** one section of a playbook. It says which hosts to run on and which tasks or roles to run.

**Playbook:** a YAML file with one or more plays. You run one with `ansible-playbook <file>`.

**Precedence:** the ranking Ansible uses to decide which value wins when the same variable is set in more than one place.

**Prompt (vars_prompt):** a question a playbook asks when it starts. Your answer becomes a variable (level 13).

**Repo / repo root:** the course folder (`middle-earth-precedence`), and specifically its top level. Run every command from the repo root.

**Role:** a reusable bundle of tasks, variables and files, in a fixed folder layout (`tasks/`, `defaults/`, `vars/`, and so on). This repo has one role: `ringbearer`.

**Role defaults:** a role's `defaults/main.yml`. The weakest variable level (2).

**Role params:** values handed to a role when a play calls it, written under `roles:` (level 20).

**Role vars:** a role's `vars/main.yml`. A strong level (15), much stronger than defaults.

**set_fact:** a module that sets a variable while the play runs (level 19). With `cacheable: true`, it also saves the value to the fact cache.

**Task:** one action in a play or role, such as "print a message."

**Terminal:** the window where you type commands.

**Undefined:** Ansible's word for a variable that isn't set at any level.

**Variable:** a name with a value, such as `the_one_ring: "..."`. Tasks use it with `{{ the_one_ring }}`.

**Virtual environment (venv):** a private folder of Python packages for one project. You turn it on with `source .venv/bin/activate`.

**YAML:** the file format Ansible uses. It's built from `name: value` lines, and the spaces at the start of each line (the indentation) matter.
