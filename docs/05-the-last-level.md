# Lesson 5: The last level, and reset (level 2)

- **Goal:** remove the last level, see what Ansible does when a variable isn't set anywhere, then put everything back.
- **Time:** about 5 minutes.
- **Start:** running the playbook prints `[02]`.

## Steps

---

### Step 1: Remove level 2 (role defaults)

**What it is:** the role's `defaults/main.yml`, its starting values. This is the weakest level. Any other level overrides it.

1. Open **`playbooks/roles/ringbearer/defaults/main.yml`**.
2. Go to **line 15**. It looks like this:

   ```yaml
   the_one_ring: "[02] role defaults | Lost in Gollum's cave beneath the Misty Mountains"  # LEVEL:02
   ```

3. Type `# ` at the start of the line, then save the file.
4. Run:

   ```bash
   ansible-playbook playbooks/site.yml
   ```

**You should see an error.** It's long, but the important part looks like this:

```text
fatal: [frodo]: FAILED! => ... 'the_one_ring' is undefined
```

`PLAY RECAP` will also show `failed=1`.

**Why:** you removed every level, so `the_one_ring` isn't set anywhere, and the task can't print it. "Undefined" is Ansible's word for "this variable has no value."

**Why it matters:** this is why well-written roles put a value for **every** variable in `defaults/main.yml`. Then the role always works, and anyone can override any value from a stronger level.

---

### Step 2: Put everything back

1. See everything you changed (press `q` to exit the list):

   ```bash
   git diff --stat
   ```

2. Undo all of it:

   ```bash
   git checkout -- .
   ```

3. Put level 11 back too. Remember, it's not in a file git tracks. It lives in the fact cache:

   ```bash
   ansible-playbook playbooks/seed_fact_cache.yml
   ```

4. Check that you're back at the start:

   ```bash
   ansible-playbook playbooks/site.yml
   ```

   Press Enter at the question.

**You should see:**

```text
"msg": "[21] include params | Held over the Crack of Doom"
```

---

### Step 3: Meet the shortcut

Now that you know how it works, here's a script that does the commenting out for you. It works on a **temporary copy**, so your files are never changed. Give it the highest level to keep:

```bash
python3 scripts/peel.py 14
```

**You should see:**

```text
Kept levels 2-14. Removed levels 15-22.
Your own files were not changed (this ran in a temporary copy).

Winner: [14] vars_files | Before the Black Gate, which is shut
Where:  playbooks/vars/black_gate.yml
What:   Variables loaded from another file by the play's vars_files: list.
```

Try a few other numbers between 2 and 22. To check all of them at once:

```bash
python3 scripts/peel.py --ladder
```

That takes about 30 seconds and ends with:

```text
21/21 levels behave as documented.
```

---

## What you learned

Here's the whole ladder, grouped the way the lessons were. Strongest is at the top.

```text
 22         -e on the command line                  ← nothing beats it
 21 → 15    inside the role and tasks               (Lesson 2)
 14 → 11    the play, and the fact cache             (Lesson 3)
 10 → 3     hosts and groups in the inventory        (Lesson 4)
  2         role defaults                           ← everything beats it
  1         command-line settings like -u            (not really a variable)
```

And the five rules that explain almost all of it:

1. **`-e` beats everything.**
2. **The closer a value is set to the task, the stronger it is.** Task beats block, block beats role, role beats play, play beats inventory.
3. **A host beats a group, and a named group beats `all`.**
4. **Files next to the playbook beat files next to the inventory.**
5. **Role `defaults/` are weak and role `vars/` are strong.** Put settings people should change in `defaults/`.

And three surprises to remember:

- `set_fact` loses to role params and include params.
- Group variables written inside the inventory file lose to every `group_vars/` folder.
- A fact cache can keep an old value alive between runs.

## ✅ Checkpoint

- [ ] You saw the "undefined" error and know what it means.
- [ ] You reset everything, and the playbook prints `[21]` again.
- [ ] You ran `scripts/peel.py` at least once.

You've finished the main course. 🎉

**Next (optional):** [Lesson 6: Side quest, when a host is in two groups →](06-side-quest-groups.md)

**Keep handy:** the [cheat sheet](cheat-sheet.md).
