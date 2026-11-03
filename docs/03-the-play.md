# Lesson 3: The play (levels 14 → 11)

- **Goal:** remove the levels that belong to the playbook itself.
- **Time:** about 10 minutes.
- **Start:** running the playbook prints `[14]`. (If it doesn't, see the note at the end of this lesson.)

## The rule for this lesson

> **Variables written in the play beat everything in the inventory, but lose to anything set inside the role or tasks.**

## A few words first

A **playbook** is a YAML file containing one or more **plays**. Open **`playbooks/site.yml`** and look at its parts. Each part is labelled with a comment:

```yaml
- name: The Quest of the Ring
  hosts: frodo           # which hosts to run on
  gather_facts: false
  vars_prompt: ...       # LEVEL 13: ask the person running it
  vars_files: ...        # LEVEL 14: load variables from another file
  vars: ...              # LEVEL 12: variables written right here
  roles: ...             # which roles to run
```

Notice that the order the parts are **written in** doesn't decide which one wins. Ansible's precedence list does. `vars_files` (14) beats `vars_prompt` (13), which beats `vars` (12), no matter where they appear in the file.

---

### Step 1: Remove level 14 (vars_files)

**What it is:** variables loaded from another file through the play's `vars_files:` list. Here, that's `vars/black_gate.yml`.

1. Open **`playbooks/vars/black_gate.yml`**.
2. Go to **line 15**. It looks like this:

   ```yaml
   the_one_ring: "[14] vars_files | Before the Black Gate, which is shut"  # LEVEL:14
   ```

3. Type `# ` at the start of the line, then save the file.
4. Run:

   ```bash
   ansible-playbook playbooks/site.yml
   ```

   It asks the question again. **This time, read the default value in the square brackets**, then press Enter.

**You should see:**

```text
"msg": "[13] vars_prompt | Glimmering over the Dead Marshes"
```

**Why:** now that `vars_files` is gone, your answer to the question finally wins. In fact, you could type your own answer instead of pressing Enter. Try it, if you like.

---

### Step 2: Remove level 13 (vars_prompt)

**What it is:** a question the playbook asks the person running it. The answer becomes a variable.

This level takes **four lines** instead of one, because a prompt has four settings.

1. Open **`playbooks/site.yml`**.
2. Go to **lines 31–34**. They are between `# BEGIN LEVEL:13` and `# END LEVEL:13`, and they look like this:

   ```yaml
       - name: the_one_ring
         prompt: "Where is the Ring? (press Enter to accept the default)"
         default: "[13] vars_prompt | Glimmering over the Dead Marshes"
         private: false
   ```

3. Type `# ` in front of **each** of the four lines. When you're done, they should look like this:

   ```yaml
       # BEGIN LEVEL:13
       # - name: the_one_ring
       #   prompt: "Where is the Ring? (press Enter to accept the default)"
       #   default: "[13] vars_prompt | Glimmering over the Dead Marshes"
       #   private: false
       # END LEVEL:13
   ```

   Tip: in VS Code, select the four lines and press Ctrl+/ (Cmd+/ on Mac) to comment them all at once.

4. Save the file, then run:

   ```bash
   ansible-playbook playbooks/site.yml
   ```

   **It doesn't ask the question any more.**

**You should see:**

```text
"msg": "[12] play vars | Lost among the crags of the Emyn Muil"
```

**Why it matters:** a prompt still asks its question even when a stronger level will override the answer. Only `-e` skips the prompt. If you're prompted for something and your answer seems to be ignored, a stronger level is winning.

---

### Step 3: Remove level 12 (play vars)

**What it is:** the `vars:` section written directly in the play.

1. Open **`playbooks/site.yml`**.
2. Go to **line 46**. It looks like this:

   ```yaml
       the_one_ring: "[12] play vars | Lost among the crags of the Emyn Muil"  # LEVEL:12
   ```

3. Type `# ` in front of `the_one_ring`, then save the file.
4. Run:

   ```bash
   ansible-playbook playbooks/site.yml
   ```

**You should see:**

```text
"msg": "[11] cached fact | Clutched at Amon Hen as the Fellowship breaks"
```

**Why:** this value isn't written in any of the lab's YAML files. It comes from the **fact cache** you created in Lesson 0, Step 6.

A **fact** is a piece of information about a host. Normally Ansible collects facts (operating system, IP address, and so on) when a play starts. A **fact cache** saves facts to disk, so later runs can reuse them. The `seed_fact_cache.yml` playbook used `set_fact` with `cacheable: true`, which means "save this to the cache." So the value was remembered between runs. You can see the saved file in the `fact_cache/` folder.

---

### Step 4: Remove level 11 (the fact cache)

**What it is:** facts remembered from an earlier run. There's no line to comment out. Instead, you empty the cache with a playbook made for that:

1. Run:

   ```bash
   ansible-playbook playbooks/clear_fact_cache.yml
   ```

2. Then run the main playbook:

   ```bash
   ansible-playbook playbooks/site.yml
   ```

**You should see:**

```text
"msg": "[10] playbook host_vars/frodo | Refused by Galadriel at her Mirror"
```

**Why it matters:** a fact cache can hold **old values**. If you change a variable in your inventory and nothing happens, an old cached fact might be winning. Clearing the cache fixes it.

---

## ✅ Checkpoint

- [ ] Running the playbook now prints `[10]`, and it no longer asks a question.
- [ ] You know that `vars_files` beats the play's own `vars:`.
- [ ] You know that a fact cache can remember values between runs.

> **Saw `[10]` in Step 3 instead of `[11]`?** The fact cache was empty, probably because Lesson 0, Step 6 was skipped. Run `ansible-playbook playbooks/seed_fact_cache.yml`, then run `site.yml` again. Now you'll see `[11]`.

**Don't undo your changes.** Lesson 4 starts from here.

**Next:** [Lesson 4: The inventory →](04-the-inventory.md)
