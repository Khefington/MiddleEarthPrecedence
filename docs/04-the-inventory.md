# Lesson 4: The inventory (levels 10 → 3)

- **Goal:** remove the levels that are attached to hosts and groups.
- **Time:** about 15 minutes.
- **Start:** running the playbook prints `[10]`, with no question.

## The rules for this lesson

There are three rules. Each step points out which one is at work.

> **Rule A: a host beats a group.** A value for one specific machine beats a value for a whole group.
>
> **Rule B: a named group beats `all`.** The `fellowship` group is more specific than `all`, which means every host.
>
> **Rule C: next to the playbook beats next to the inventory.** There are two `group_vars/` folders and two `host_vars/` folders. The ones in `playbooks/` win.

## A few words first

- A **host** is one machine Ansible manages. Here, every host is your own computer with a Lord of the Rings name.
- A **group** is a named set of hosts. Groups can contain other groups, called **child groups**.
- The **inventory** lists the hosts and groups. Ours is **`inventory/hosts.yml`**. You can see its shape with:

  ```bash
  ansible-inventory --graph
  ```

  **You should see** (shortened):

  ```text
  @all:
    |--@fellowship:
    |  |--@hobbits:
    |  |  |--frodo
    |  |  |--sam
    |  |--@ringbearers:
    |  |  |--frodo
  ```

- **`group_vars/` and `host_vars/` folders** hold variable files. The file name says who the variables are for. `group_vars/fellowship.yml` is for the `fellowship` group, and `host_vars/frodo.yml` is for the host `frodo`.

This lesson's eight levels live in these files:

```text
inventory/hosts.yml                    levels 3 and 8
inventory/group_vars/all.yml           level 4
inventory/group_vars/fellowship.yml    level 6
inventory/host_vars/frodo.yml          level 9
playbooks/group_vars/all.yml           level 5
playbooks/group_vars/fellowship.yml    level 7
playbooks/host_vars/frodo.yml          level 10
```

## A handy tool: look without running

`ansible-inventory` shows the variables for a host **without running a playbook**. Try it:

```bash
ansible-inventory --host frodo
```

**You should see** `the_one_ring` among frodo's variables:

```text
"the_one_ring": "[09] inventory host_vars/frodo | Weighing heavier in the Mines of Moria"
```

But the playbook just printed `[10]`! That's because `ansible-inventory` only looks at the inventory folder. To also include the folders next to the playbook, tell it where the playbook lives:

```bash
ansible-inventory --host frodo --playbook-dir playbooks
```

**You should see:**

```text
"the_one_ring": "[10] playbook host_vars/frodo | Refused by Galadriel at her Mirror"
```

Remember `--playbook-dir`. Without it, `ansible-inventory` can show you a value the playbook won't actually use.

---

### Step 1: Remove level 10 (playbook host_vars)

**What it is:** a variable file for the host `frodo`, in the folder next to the playbook.

1. Open **`playbooks/host_vars/frodo.yml`**.
2. Go to **line 13**. It looks like this:

   ```yaml
   the_one_ring: "[10] playbook host_vars/frodo | Refused by Galadriel at her Mirror"  # LEVEL:10
   ```

3. Type `# ` at the start of the line, then save the file.
4. Run:

   ```bash
   ansible-playbook playbooks/site.yml
   ```

**You should see:**

```text
"msg": "[09] inventory host_vars/frodo | Weighing heavier in the Mines of Moria"
```

**Why (Rule C):** the same kind of file, a `host_vars/frodo.yml`, also exists next to the inventory. It's a little weaker than the one next to the playbook, so it was hidden until now.

---

### Step 2: Remove level 9 (inventory host_vars)

**What it is:** a variable file for the host `frodo`, in the folder next to the inventory.

1. Open **`inventory/host_vars/frodo.yml`**.
2. Go to **line 16**. It looks like this:

   ```yaml
   the_one_ring: "[09] inventory host_vars/frodo | Weighing heavier in the Mines of Moria"  # LEVEL:09
   ```

3. Type `# ` at the start of the line, then save the file.
4. Run:

   ```bash
   ansible-playbook playbooks/site.yml
   ```

**You should see:**

```text
"msg": "[08] inventory file host vars | Laid on the stone table at the Council of Elrond"
```

**Why:** you can also write host variables **directly inside** the inventory file, under the host's name. That's level 8.

---

### Step 3: Remove level 8 (host vars inside the inventory file)

**What it is:** a variable written under `frodo:` inside `hosts.yml` itself.

1. Open **`inventory/hosts.yml`**.
2. Go to **line 46**. It's indented under `frodo:` and looks like this:

   ```yaml
                 the_one_ring: "[08] inventory file host vars | Laid on the stone table at the Council of Elrond"  # LEVEL:08
   ```

3. Type `# ` in front of `the_one_ring`, then save the file.
4. Run:

   ```bash
   ansible-playbook playbooks/site.yml
   ```

**You should see:**

```text
"msg": "[07] playbook group_vars/fellowship | Slipped on in the dark at Weathertop"
```

**Why (Rule A):** that was the last **host** level. Everything left is a **group** level, and any host level beats any group level.

---

### Step 4: Remove level 7 (playbook group_vars for a named group)

**What it is:** a variable file for the `fellowship` group, next to the playbook.

1. Open **`playbooks/group_vars/fellowship.yml`**.
2. Go to **line 13**. It looks like this:

   ```yaml
   the_one_ring: "[07] playbook group_vars/fellowship | Slipped on in the dark at Weathertop"  # LEVEL:07
   ```

3. Type `# ` at the start of the line, then save the file.
4. Run:

   ```bash
   ansible-playbook playbooks/site.yml
   ```

**You should see:**

```text
"msg": "[06] inventory group_vars/fellowship | Hidden from the Black Riders at the Prancing Pony"
```

**Why (Rule C):** the same file exists next to the inventory, one level weaker.

---

### Step 5: Remove level 6 (inventory group_vars for a named group)

**What it is:** a variable file for the `fellowship` group, next to the inventory.

1. Open **`inventory/group_vars/fellowship.yml`**.
2. Go to **line 14**. It looks like this:

   ```yaml
   the_one_ring: "[06] inventory group_vars/fellowship | Hidden from the Black Riders at the Prancing Pony"  # LEVEL:06
   ```

3. Type `# ` at the start of **that line only**. (The `council_seat` line further down is for Lesson 6. Leave it alone.) Then save the file.
4. Run:

   ```bash
   ansible-playbook playbooks/site.yml
   ```

**You should see:**

```text
"msg": "[05] playbook group_vars/all | On a chain around Frodo's neck in the Shire"
```

**Why (Rule B):** the named group levels are gone. What's left is `all`, the group that every host belongs to.

---

### Step 6: Remove level 5 (playbook group_vars/all)

**What it is:** a variable file for every host, next to the playbook.

1. Open **`playbooks/group_vars/all.yml`**.
2. Go to **line 14**. It looks like this:

   ```yaml
   the_one_ring: "[05] playbook group_vars/all | On a chain around Frodo's neck in the Shire"  # LEVEL:05
   ```

3. Type `# ` at the start of the line, then save the file.
4. Run:

   ```bash
   ansible-playbook playbooks/site.yml
   ```

**You should see:**

```text
"msg": "[04] inventory group_vars/all | In an envelope on the mantelpiece at Bag End"
```

**Why (Rule C):** the same file exists next to the inventory, one level weaker.

---

### Step 7: Remove level 4 (inventory group_vars/all)

**What it is:** a variable file for every host, next to the inventory.

1. Open **`inventory/group_vars/all.yml`**.
2. Go to **line 17**. It looks like this:

   ```yaml
   the_one_ring: "[04] inventory group_vars/all | In an envelope on the mantelpiece at Bag End"  # LEVEL:04
   ```

3. Type `# ` at the start of the line, then save the file.
4. Run:

   ```bash
   ansible-playbook playbooks/site.yml
   ```

**You should see:**

```text
"msg": "[03] inventory file group vars | In Bilbo's waistcoat pocket"
```

**Why:** this one surprises people. See the next step.

---

### Step 8: Remove level 3 (group vars inside the inventory file)

**What it is:** a variable written under `fellowship:` → `vars:` inside `hosts.yml` itself.

**The surprise:** this value is set on the `fellowship` group, which is a named group. By Rule B, you might expect it to beat `group_vars/all.yml`. **It doesn't.** Group variables written inside the inventory file are weaker than **every** `group_vars/` folder, even the `all` ones. This is why most teams keep variables out of the inventory file and put them in `group_vars/` instead.

1. Open **`inventory/hosts.yml`**.
2. Go to **line 36**. It looks like this:

   ```yaml
           the_one_ring: "[03] inventory file group vars | In Bilbo's waistcoat pocket"  # LEVEL:03
   ```

3. Type `# ` in front of `the_one_ring`, then save the file.
4. Run:

   ```bash
   ansible-playbook playbooks/site.yml
   ```

**You should see:**

```text
"msg": "[02] role defaults | Lost in Gollum's cave beneath the Misty Mountains"
```

**Why:** only one level is left: the role's defaults, the weakest level of all.

---

## ✅ Checkpoint

- [ ] Running the playbook now prints `[02]`.
- [ ] You can explain rules A, B and C in your own words.
- [ ] You know why level 3 is weaker than level 4.
- [ ] You know to add `--playbook-dir playbooks` when you use `ansible-inventory`.

**Don't undo your changes yet.** Lesson 5 starts from here.

**Next:** [Lesson 5: The last level, and reset →](05-the-last-level.md)
