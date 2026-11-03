# Lesson 0: Setup

- **Goal:** install Ansible and run the playbook once.
- **Time:** about 15 minutes.

You'll type commands into a **terminal**: the text window where you run programs by typing their names. In this course, a grey box like this one is a command to type, followed by Enter:

```bash
echo hello
```

## Step 1: Open a terminal

- **Mac:** press Cmd+Space, type `Terminal`, then press Enter.
- **Linux:** open your Terminal app.
- **Windows:** Ansible can't run directly on Windows. Install WSL (Windows Subsystem for Linux), which gives you a Linux terminal inside Windows:
  1. Open PowerShell as Administrator and run `wsl --install`.
  2. Restart your computer.
  3. Open the **Ubuntu** app. Use it for every step from now on.
  4. Keep the course files in your Linux home folder (`~`), **not** under `/mnt/c/`. On `/mnt/c/`, Ansible ignores the settings file for safety reasons, and the lessons won't work.

## Step 2: Check that Python and git are installed

```bash
python3 --version
git --version
```

**You should see** version numbers. Python must be **3.12 or newer**:

```text
Python 3.12.3
git version 2.43.0
```

If either command says `command not found`, install it first:

- **Mac:** run `xcode-select --install` for git, and install Python from <https://www.python.org/downloads/>.
- **Ubuntu / WSL:** run `sudo apt update && sudo apt install -y python3 python3-venv git`.

## Step 3: Get the course files and go into the folder

If someone sent you a zip file, move it to your home folder, then run:

```bash
cd ~
unzip middle-earth-precedence.zip
cd middle-earth-precedence
```

If the course is on GitHub instead, run this (replace `<repo-url>` with the link you were given):

```bash
cd ~
git clone <repo-url> middle-earth-precedence
cd middle-earth-precedence
```

> **Important:** every command in this course must be run from **inside the `middle-earth-precedence` folder**. That folder is called the **repo root**. If you open a new terminal, run `cd ~/middle-earth-precedence` first.

Check that you're in the right place:

```bash
ls
```

**You should see** these names, among others:

```text
README.md  ansible.cfg  docs  extra_vars  fact_cache  inventory  playbooks  requirements.txt  scripts  tests
```

## Step 4: Create a virtual environment

A **virtual environment** ("venv") is a private folder of Python packages for this one project. Ansible gets installed in there, so it can't clash with anything else on your computer.

```bash
python3 -m venv .venv
```

> If your prompt already starts with the name of a different environment, such as `(venv)` or `(base)`, run `deactivate` first (for conda, run `conda deactivate`). Mixing environments makes errors confusing.

Now **activate** it. This tells your terminal to use the programs inside the venv:

```bash
source .venv/bin/activate
```

**You should see** `(.venv)` at the start of your prompt, like this:

```text
(.venv) you@computer:~/middle-earth-precedence$
```

> **Every time you open a new terminal**, run these two commands again before starting work:
>
> ```bash
> cd ~/middle-earth-precedence
> source .venv/bin/activate
> ```

## Step 5: Install Ansible

```bash
pip install -r requirements.txt
```

This reads the list in `requirements.txt` and installs Ansible, plus two small tools used by the automatic tests. It takes a minute or two. pip picks the newest Ansible your Python supports: ansible-core 2.21 on Python 3.12, and 2.22 on Python 3.13 and newer. Both work.

If you see `ERROR: No matching distribution found for ansible-core`, see [troubleshooting](troubleshooting.md#no-matching-distribution-found-for-ansible-core2220).

Check that it worked:

```bash
ansible-playbook --version
```

**You should see** something like this (your exact version number may be different, and that's fine):

```text
ansible-playbook [core 2.22.0]
  config file = /home/you/middle-earth-precedence/ansible.cfg
```

Look at the `config file` line. It must point at the `ansible.cfg` **inside this folder**. If it says `None`, you're in the wrong folder (see Step 3).

## Step 6: Prepare level 11 (the fact cache)

One of the 22 levels, level 11, is a value that Ansible **remembers from an earlier run**. To create that memory, run this small playbook once:

```bash
ansible-playbook playbooks/seed_fact_cache.yml
```

**You should see** a summary that ends with `failed=0`:

```text
PLAY RECAP *********************************************************************
frodo                      : ok=1    changed=0    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0
```

You'll learn what this did in [Lesson 3](03-the-play.md). For now, just know it only has to be done once.

## Step 7: Run the main playbook for the first time

```bash
ansible-playbook playbooks/site.yml
```

First, it asks you a question:

```text
Where is the Ring? (press Enter to accept the default) [[13] vars_prompt | Glimmering over the Dead Marshes]:
```

**Press Enter.** (This question is level 13. It shows up on every run until you remove it in Lesson 3.)

**You should see** this:

```text
PLAY [The Quest of the Ring] ***************************************************

TASK [ringbearer : Sam takes up the Ring (include_vars)] ***********************
ok: [frodo]

TASK [ringbearer : Frodo takes it back (set_fact)] *****************************
ok: [frodo]

TASK [ringbearer : Enter the Sammath Naur] *************************************
included: /home/you/middle-earth-precedence/playbooks/roles/ringbearer/tasks/report.yml for frodo

TASK [ringbearer : Where is the Ring?] *****************************************
ok: [frodo] => {
    "msg": "[21] include params | Held over the Crack of Doom"
}

PLAY RECAP *********************************************************************
frodo                      : ok=4    changed=0    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0
```

### How to read that output

| Line | What it means |
| --- | --- |
| `PLAY [The Quest of the Ring]` | The play is starting. A **play** is a list of tasks to run on some hosts. |
| `TASK [ringbearer : ...]` | One task is running. `ringbearer` is the name of the role the task belongs to. |
| `ok: [frodo]` | The task worked on the host called `frodo`. (`frodo` is just a name. It's really your own computer.) |
| `"msg": ...` | **The answer.** This is the value of `the_one_ring`. The number `[21]` is the level that won. |
| `PLAY RECAP` | A summary. `failed=0` means nothing went wrong. |

**In every lesson, the only line you need is the `"msg"` line.**

## ✅ Checkpoint

You've finished setup if:

- [ ] `ansible-playbook --version` shows a `config file` inside this folder.
- [ ] Running `site.yml` printed `"msg": "[21] include params | Held over the Crack of Doom"`.

If something didn't match, see [troubleshooting](troubleshooting.md).

**Next:** [Lesson 1: How this lab works →](01-how-this-lab-works.md)
