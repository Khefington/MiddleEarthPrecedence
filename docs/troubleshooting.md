# Troubleshooting

Find the symptom that matches what you see.

---

## `command not found: ansible-playbook`

**Cause:** the virtual environment isn't active. This happens every time you open a new terminal.

**Fix:**

```bash
cd ~/middle-earth-precedence
source .venv/bin/activate
```

You should see `(.venv)` at the start of your prompt. If the `source` command fails with "No such file," you haven't created the venv yet. Do [Lesson 0, Step 4](00-setup.md#step-4-create-a-virtual-environment).

---

## `No matching distribution found for ansible-core==2.22.0`

You may also see `Ignored the following versions that require a different python version: 2.22.0 Requires-Python >=3.13`.

**Cause:** you have an **old copy** of the course. The first version required exactly ansible-core 2.22.0, which needs Python 3.13 or newer.

**Fix:** get the latest copy of the course. To check which copy you have:

```bash
grep ansible-core requirements.txt
```

The current copy says `ansible-core>=2.20,<2.23`. That works on Python 3.12 and newer, and pip picks the right version for you: 2.21 on Python 3.12, and 2.22 on Python 3.13 and newer.

If you can't get a new copy, change that line in `requirements.txt` to `ansible-core>=2.20,<2.23` yourself, save the file, and run `pip install -r requirements.txt` again.

---

## `Requires-Python` errors for every ansible-core version from 2.20 up

**Cause:** your Python is older than 3.12. Check with `python3 --version`.

**Fix:** install a newer Python (see [Lesson 0, Step 2](00-setup.md#step-2-check-that-python-and-git-are-installed)). Then delete the old virtual environment and make a new one:

```bash
deactivate
rm -rf .venv
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## `Could not match supplied host pattern, ignoring: frodo`

You may also see `No inventory was parsed` and `skipping: no hosts matched`.

**Cause:** you ran the command from the wrong folder, so Ansible didn't find `ansible.cfg`, which tells it where the inventory is.

**Fix:** go to the repo root and run the command again:

```bash
cd ~/middle-earth-precedence
ansible-playbook playbooks/site.yml
```

To check: `ansible-playbook --version` must show `config file = .../middle-earth-precedence/ansible.cfg`.

---

## Windows / WSL: the `config file` is `None`, even in the right folder

**Cause:** the folder is under `/mnt/c/...`. Ansible refuses to read `ansible.cfg` from folders that every user can write to, and Windows drives look like that from WSL.

**Fix:** move the course into your Linux home folder and work from there:

```bash
cp -r /mnt/c/path/to/middle-earth-precedence ~/
cd ~/middle-earth-precedence
```

---

## `YAML parsing failed` or `Syntax Error while loading YAML`

**Cause:** an edit changed the spacing or deleted a character, such as a quote.

**Fix:** the error shows the file name and the line. Compare that line with the lesson. Usually you either deleted a space at the start of the line, or typed the `#` in the middle of the line instead of before `the_one_ring`. To undo your changes to just that file:

```bash
git checkout -- path/to/the/file.yml
```

Then try the step again. Lessons 2–5 build on each other, so after undoing a file, you may need to redo that file's earlier steps. Or use `git checkout -- .` and start the lesson again.

---

## The playbook seems frozen

**Cause:** it's waiting for your answer to the question (level 13). The question might have scrolled out of view.

**Fix:** press **Enter**. The question stops appearing after [Lesson 3, Step 2](03-the-play.md).

---

## The number didn't change after my edit

Check these, in order:

1. **Did you save the file?** Many editors show a dot on the tab when a file isn't saved.
2. **Did you edit the right line?** Run `git diff`. It shows exactly what you changed. The changed line should end with the `# LEVEL:` marker for the level you're removing.
3. **Did you skip a step?** Each step expects the previous ones to be done. Compare your result with the "Start" line at the top of the lesson.

---

## Saw `[10]` instead of `[11]` in Lesson 3

**Cause:** the fact cache is empty. Maybe Lesson 0, Step 6 was skipped, or the cache was cleared.

**Fix:**

```bash
ansible-playbook playbooks/seed_fact_cache.yml
ansible-playbook playbooks/site.yml
```

---

## My version number is different from the lesson's

That's fine. The course is tested on ansible-core 2.20, 2.21 and 2.22, and the `"msg"` results are the same on all three. Error messages can be worded a little differently between versions.

---

## I want to start over completely

```bash
git checkout -- .
ansible-playbook playbooks/seed_fact_cache.yml
ansible-playbook playbooks/site.yml
```

You should be back to `[21]`.

---

## Still stuck?

Run the automatic check. It tells you whether the lab itself is working on your computer:

```bash
python3 scripts/peel.py --ladder
```

If it ends with `21/21 levels behave as documented.`, the lab is fine, and the problem is in an edit. Use `git diff` to find it. If the check fails, ask whoever runs the course and send them the output.
