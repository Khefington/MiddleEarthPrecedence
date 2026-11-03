# Lesson 2: Tasks and roles (levels 21 → 15)

- **Goal:** remove the seven strongest file-based levels, one at a time.
- **Time:** about 15 minutes.
- **Start:** running the playbook prints `[21]`. (If you still have changes from Lesson 1, undo them with `git checkout -- .`.)

## The rule for this lesson

> **The closer a value is set to the task that uses it, the stronger it is.**

All seven levels in this lesson live inside, or right next to, the task that prints the answer.

## A few words first

- A **task** is one action, such as "print a message." Our printing task is called `Where is the Ring?`.
- A **role** is a folder that bundles tasks and variables together so you can reuse them. Ours is called `ringbearer`. A role always has the same folder layout:

```text
playbooks/roles/ringbearer/
├── defaults/main.yml       starting values, very weak    (level 2)
├── vars/main.yml           role variables, quite strong   (level 15)
├── vars/cirith_ungol.yml   loaded while running           (level 18)
├── tasks/main.yml          the role's tasks               (levels 16, 19, 21)
└── tasks/report.yml        the task that prints the answer (level 17)
```

- A **block** groups several tasks so they can share settings, such as variables.
- **include_tasks** pulls in the tasks from another file, like copy and paste at run time.

Every step below works the same way:

1. Open a file.
2. Go to a line.
3. Type `# ` at the start of that line.
4. Save.
5. Run the playbook and press Enter at the question.
6. Check the `"msg"` line.

---

### Step 1: Remove level 21 (include params)

**What it is:** variables passed into `include_tasks` with `vars:`. They apply to every task in the included file.

1. Open **`playbooks/roles/ringbearer/tasks/main.yml`**.
2. Go to **line 40**. It looks like this:

   ```yaml
           the_one_ring: "[21] include params | Held over the Crack of Doom"  # LEVEL:21
   ```

3. Type `# ` in front of `the_one_ring`, then save the file.
4. Run:

   ```bash
   ansible-playbook playbooks/site.yml
   ```

**You should see:**

```text
"msg": "[20] role params | Carried up the slopes of Mount Doom"
```

**Why:** with 21 gone, the next strongest is level 20, a value handed directly to the role.

---

### Step 2: Remove level 20 (role params)

**What it is:** a value given to a role at the moment the playbook calls it, under `roles:`.

1. Open **`playbooks/site.yml`**.
2. Go to **line 52**. It looks like this:

   ```yaml
         the_one_ring: "[20] role params | Carried up the slopes of Mount Doom"  # LEVEL:20
   ```

3. Type `# ` in front of `the_one_ring`, then save the file.
4. Run:

   ```bash
   ansible-playbook playbooks/site.yml
   ```

**You should see:**

```text
"msg": "[19] set_fact | Dragged across the plains of Gorgoroth"
```

**Why it matters:** many people think `set_fact` (level 19) always wins, because it runs last. It doesn't. **Role params beat `set_fact`.** If your `set_fact` seems to be ignored inside a role, check whether the role was called with that same variable as a param.

---

### Step 3: Remove level 19 (set_fact)

**What it is:** `set_fact` is a task that sets a variable while the play is running. Saving a task's result with `register:` is the same level.

1. Open **`playbooks/roles/ringbearer/tasks/main.yml`**.
2. Go to **line 23**. It looks like this:

   ```yaml
       the_one_ring: "[19] set_fact | Dragged across the plains of Gorgoroth"  # LEVEL:19
   ```

3. Type `# ` in front of `the_one_ring`, then save the file.
4. Run:

   ```bash
   ansible-playbook playbooks/site.yml
   ```

**You should see:**

```text
"msg": "[18] include_vars | Taken up by Sam at the Tower of Cirith Ungol"
```

**Why:** the next strongest is `include_vars`, a task that loads a whole file of variables while the play is running.

---

### Step 4: Remove level 18 (include_vars)

**What it is:** the first task in `tasks/main.yml` runs `include_vars`, which loads `vars/cirith_ungol.yml`. Here you remove the value from that file.

1. Open **`playbooks/roles/ringbearer/vars/cirith_ungol.yml`**.
2. Go to **line 17**. It looks like this:

   ```yaml
   the_one_ring: "[18] include_vars | Taken up by Sam at the Tower of Cirith Ungol"  # LEVEL:18
   ```

3. Type `# ` at the start of the line, then save the file.
4. Run:

   ```bash
   ansible-playbook playbooks/site.yml
   ```

**You should see:**

```text
"msg": "[17] task vars | In the dark of Shelob's Lair"
```

**Why:** the remaining levels are all variables written directly on a task or block. The one on the printing task itself is the strongest of them.

---

### Step 5: Remove level 17 (task vars)

**What it is:** `vars:` written on a single task. They only apply to that one task.

1. Open **`playbooks/roles/ringbearer/tasks/report.yml`**.
2. Go to **line 16**. It looks like this:

   ```yaml
       the_one_ring: "[17] task vars | In the dark of Shelob's Lair"  # LEVEL:17
   ```

3. Type `# ` in front of `the_one_ring`, then save the file.
4. Run:

   ```bash
   ansible-playbook playbooks/site.yml
   ```

**You should see:**

```text
"msg": "[16] block vars | Climbing the Stairs of Cirith Ungol"
```

**Why:** the printing task sits inside a block, and the block has its own `vars:`. A block is one step further from the task, so it's a little weaker.

---

### Step 6: Remove level 16 (block vars)

**What it is:** `vars:` written on a block. They apply to every task inside the block.

1. Open **`playbooks/roles/ringbearer/tasks/main.yml`**.
2. Go to **line 30**. It looks like this:

   ```yaml
       the_one_ring: "[16] block vars | Climbing the Stairs of Cirith Ungol"  # LEVEL:16
   ```

3. Type `# ` in front of `the_one_ring`, then save the file.
4. Run:

   ```bash
   ansible-playbook playbooks/site.yml
   ```

**You should see:**

```text
"msg": "[15] role vars | Shown to Faramir at Henneth Annun"
```

**Why:** next is the role's own `vars/main.yml`, which loads automatically whenever the role runs.

---

### Step 7: Remove level 15 (role vars)

**What it is:** the file `vars/main.yml` inside a role.

1. Open **`playbooks/roles/ringbearer/vars/main.yml`**.
2. Go to **line 16**. It looks like this:

   ```yaml
   the_one_ring: "[15] role vars | Shown to Faramir at Henneth Annun"  # LEVEL:15
   ```

3. Type `# ` at the start of the line, then save the file.
4. Run:

   ```bash
   ansible-playbook playbooks/site.yml
   ```

**You should see:**

```text
"msg": "[14] vars_files | Before the Black Gate, which is shut"
```

**Why it matters:** role `vars/` are **strong**. They beat the whole inventory and the playbook's own variables. A role has two variable folders, and they behave very differently:

| Folder | Strength | Use it for |
| --- | --- | --- |
| `defaults/main.yml` | Weakest of all (level 2) | Settings users **should** be able to change |
| `vars/main.yml` | Strong (level 15) | Values users should **not** change |

If you set a value in your inventory and a role seems to ignore it, check the role's `vars/main.yml`.

---

## ✅ Checkpoint

- [ ] Running the playbook now prints `[14]`.
- [ ] You can explain why `set_fact` didn't win in Step 2.
- [ ] You know the difference between a role's `defaults/` and `vars/`.

**Don't undo your changes.** Lesson 3 starts from here.

**Next:** [Lesson 3: The play →](03-the-play.md)
