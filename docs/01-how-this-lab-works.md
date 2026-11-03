# Lesson 1: How this lab works

- **Goal:** understand the output, and learn how to remove a level and how to undo it.
- **Time:** about 10 minutes.

## What's a variable?

A **variable** is a name with a value. In Ansible, variables are written in **YAML** files, one per line, like this:

```yaml
the_one_ring: "In Bilbo's waistcoat pocket"
```

- `the_one_ring` is the **name**.
- `"In Bilbo's waistcoat pocket"` is the **value**.

Tasks use a variable by putting its name inside double curly braces: `{{ the_one_ring }}`. When the task runs, Ansible swaps in the value.

## What's precedence?

In a real project, the same variable is often set in more than one place. For example, a team might set a default port in a role, another port for all web servers, and yet another for one special server. Ansible needs a rule for which one to use. That rule is **precedence**: a fixed ranking of all the places a variable can be set. **The higher level always wins.**

Think of it like a **stack of sticky notes**: you can only read the note on top. Peel it off, and you can read the one underneath. In this lab, every level is a sticky note with a different value, and the levels are stacked in precedence order.

## How this lab is built

The variable `the_one_ring` is set at **21 levels at once**, in 21 different places. Every value starts with its level number:

```text
"[21] include params | Held over the Crack of Doom"
  ^^   ^^^^^^^^^^^^^^   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  |    |                where the Ring is in the story
  |    the official Ansible name for this level
  the level number (higher wins)
```

There's only **one** task that prints the variable: `Where is the Ring?`. Whatever value it prints is the winner.

## How to remove a level

Every line that sets a level ends with a **marker**: `# LEVEL:` and the level number. To remove a level, you turn its line into a **comment**. In YAML, any line that starts with `#` is a comment, and Ansible ignores it.

**Before** (level 21 is active):

```yaml
        the_one_ring: "[21] include params | Held over the Crack of Doom"  # LEVEL:21
```

**After** (level 21 is removed):

```yaml
        # the_one_ring: "[21] include params | Held over the Crack of Doom"  # LEVEL:21
```

All you did was type `# ` in front of the text. You can type it right before `the_one_ring`, or at the very start of the line. Both work. **Don't delete or add any other spaces.** In YAML, spaces at the start of a line matter.

## How to find a level's line

Every lesson tells you which file to open. To search for a level yourself, use `grep`, which searches files for some text:

```bash
grep -rn "LEVEL:21" playbooks inventory
```

**You should see:**

```text
playbooks/roles/ringbearer/tasks/main.yml:40:        the_one_ring: "[21] include params | Held over the Crack of Doom"  # LEVEL:21
```

That reads as **file** `:` **line number** `:` **the line**. In VS Code, you can press Ctrl+G (Cmd+G on Mac) and type the line number to jump straight to it.

## How to undo

This folder is a **git repository**. Git remembers every file exactly as it was when you started. You can't permanently break anything.

To see what you've changed:

```bash
git diff
```

To undo **all** your changes and go back to the start:

```bash
git checkout -- .
```

(The `.` means "everything in this folder.")

## Step 1: Run the playbook normally

You did this in Lesson 0, but do it again so you know what "normal" looks like:

```bash
ansible-playbook playbooks/site.yml
```

Press Enter at the question.

**You should see:**

```text
"msg": "[21] include params | Held over the Crack of Doom"
```

Level 21 is the strongest level that is written in a file. But there's one level that's even stronger.

## Step 2: Level 22, extra vars (the strongest level)

**Extra vars** are variables you type on the command line, using `-e`. They beat every other level. Nothing inside a playbook can override them.

Run the playbook again, with `-e` pointing at a file of variables. The `@` means "read the variables from this file":

```bash
ansible-playbook playbooks/site.yml -e @extra_vars/mount_doom.yml
```

Notice that **it doesn't ask you the question this time.** When a variable is given with `-e`, Ansible skips the prompt, because the answer would lose anyway.

**You should see:**

```text
"msg": "[22] extra vars | Unmade in the fires of Mount Doom"
```

You can also give a value directly, with no file. Try it:

```bash
ansible-playbook playbooks/site.yml -e "the_one_ring='anything you like'"
```

**You should see** your own text in the `"msg"` line.

**Why this matters at work:** `-e` is the "emergency override." If a value looks wrong and you can't find where it comes from, check whether someone (or a CI pipeline) is passing `-e`.

## What about level 1?

The Ansible docs list one level below all the others: **command-line values**, such as `-u alice`, which means "log in as alice." These are settings, not variables, and they are the **weakest** thing of all. If the inventory sets `ansible_user: bob`, Ansible logs in as bob even when you type `-u alice`.

This lab doesn't log in anywhere, so there's nothing to try. Just remember: **`-e` wins everything, but `-u` loses to everything.**

## ✅ Checkpoint

- [ ] You know that the number in `[brackets]` is the level that won.
- [ ] You know that removing a level means typing `# ` in front of its line.
- [ ] You know how to undo with `git checkout -- .`.
- [ ] You saw level 22 win with `-e`.

From now on, run the playbook **without** `-e`, so you can see the other levels.

**Next:** [Lesson 2: Tasks and roles →](02-tasks-and-roles.md)
