# Lesson 6 (side quest): When a host is in two groups

- **Goal:** find out which value wins when two groups at the same level both set a variable.
- **Time:** about 10 minutes.
- **Start:** any state is fine. This lesson uses a different variable, `council_seat`, and a different playbook.

## The setup

Every member of the Fellowship needs a seat at the Council of Elrond. The variable `council_seat` is set for three groups, in three files:

```text
inventory/group_vars/fellowship.yml    "fellowship | a plain seat at the Council of Elrond"
inventory/group_vars/hobbits.yml       "hobbits | a cushion on the floor, feet dangling"
inventory/group_vars/ringbearers.yml   "ringbearers | the seat beside Elrond himself"
```

And here is who is in which group:

```text
fellowship                  ← the parent group (everyone is in it)
├── hobbits                 frodo, sam, merry, pippin
├── ringbearers             frodo
└── wizards, men, ...       gandalf, aragorn, boromir, legolas, gimli
```

**Frodo is in two groups**: `hobbits` and `ringbearers`. Both are children of `fellowship`, so they are tied in rank. Which seat does he get?

---

### Step 1: Run the council playbook

```bash
ansible-playbook playbooks/council.yml
```

**You should see** one result per host. The order of the hosts may be different on your screen. Look for these three:

```text
ok: [frodo] => {
    "msg": "ringbearers | the seat beside Elrond himself"
}
ok: [sam] => {
    "msg": "hobbits | a cushion on the floor, feet dangling"
}
ok: [gandalf] => {
    "msg": "fellowship | a plain seat at the Council of Elrond"
}
```

**Why:**

- **gandalf** is only in `wizards`, and `wizards` doesn't set `council_seat`. So he gets the value from the **parent** group, `fellowship`.
- **sam** is in `hobbits`, a **child** of `fellowship`. **A child group beats its parent**, so he gets the hobbits' cushion.
- **frodo** is in `hobbits` **and** `ringbearers`, which are tied. Ansible breaks the tie **alphabetically**: it applies the groups in A-to-Z order, and the last one wins. `ringbearers` (r) comes after `hobbits` (h), so ringbearers wins.

Yes, really: renaming a group can change which value wins. That's surprising, so Ansible gives you a way to set the order on purpose.

---

### Step 2: Change the winner with `ansible_group_priority`

`ansible_group_priority` gives a group a priority number. The default is 1. When groups are tied, the one with the **higher** number wins, whatever its name.

1. Open **`inventory/hosts.yml`**.
2. Go to **lines 40–41**, just under `hobbits:`. They look like this:

   ```yaml
             # vars:
             #   ansible_group_priority: 10
   ```

3. Delete the `# ` from the start of **both** lines (that's a `#` and the space after it), so they look like this:

   ```yaml
             vars:
               ansible_group_priority: 10
   ```

   **Check the spacing carefully.** `vars:` must line up exactly with `hosts:` on the line below it. The second line must start two spaces further in than `vars:`.

4. Save the file, then run:

   ```bash
   ansible-playbook playbooks/council.yml
   ```

**You should see** that frodo has moved:

```text
ok: [frodo] => {
    "msg": "hobbits | a cushion on the floor, feet dangling"
}
```

**Why:** `hobbits` now has priority 10, which beats `ringbearers` at the default of 1. The alphabet only matters when the priorities are equal.

**One catch:** `ansible_group_priority` only works when it's set **in the inventory file**, like you just did. If you put it in a `group_vars/` file, Ansible ignores it.

---

### Step 3: Undo

```bash
git checkout -- inventory/hosts.yml
```

---

## ✅ Checkpoint

- [ ] You know that a child group beats its parent group.
- [ ] You know that tied groups are applied alphabetically, and the last one wins.
- [ ] You know that `ansible_group_priority` (set in the inventory file) overrides the alphabet.

**Back to:** [the course overview](../README.md) · [cheat sheet](cheat-sheet.md)
