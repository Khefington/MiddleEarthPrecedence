# Middle-earth Precedence

A hands-on course on **Ansible variable precedence**, for engineers who have never used Ansible before.

## The problem this course solves

In Ansible you can set the same variable in many different places: in a file about a group of servers, in a file about one server, inside a playbook, inside a role, on the command line, and more. When the same variable is set in two places with two different values, Ansible has to pick one.

The rules it uses to pick are called **variable precedence**. There are 22 levels. They cause real bugs, such as "I changed the value but nothing happened," because a stronger level somewhere else is hiding your change.

## How you'll learn it

This repo sets **one variable, `the_one_ring`, in every one of those levels at the same time**. Each value says which level it came from, like this:

```text
"msg": "[21] include params | Held over the Crack of Doom"
```

The number in brackets is the level that won. You remove that level by typing a `#` at the start of one line. Then you run the playbook again and watch the next level take over.

You do this, one level at a time, from the strongest (level 22) down to the weakest (level 2). The story follows the One Ring on its journey: the weakest level leaves it in Gollum's cave, and the strongest destroys it in Mount Doom.

Everything runs on your own computer. Nothing connects to a real server, so you can't break anything. Every change can be undone with one command.

## What you need

- About **60–90 minutes**, if you do it all in one sitting.
- A Mac or Linux computer. On Windows, use **WSL** (Windows Subsystem for Linux). See [Lesson 0](docs/00-setup.md).
- **Python 3.12 or newer**, and **git**.
- A text editor, such as VS Code.
- No Ansible experience. Words you might not know are explained in the [glossary](docs/glossary.md).

## The lessons

Do them in order. Each one starts where the last one finished.

| Lesson | What you do | Levels | Time |
| --- | --- | --- | --- |
| [0. Setup](docs/00-setup.md) | Install Ansible and run the playbook for the first time | – | 15 min |
| [1. How this lab works](docs/01-how-this-lab-works.md) | Learn to read the output, remove a level and undo it; try `-e` | 22, 1 | 10 min |
| [2. Tasks and roles](docs/02-tasks-and-roles.md) | Remove the levels set inside the role | 21 → 15 | 15 min |
| [3. The play](docs/03-the-play.md) | Remove the levels set in the playbook | 14 → 11 | 10 min |
| [4. The inventory](docs/04-the-inventory.md) | Remove the levels set on hosts and groups | 10 → 3 | 15 min |
| [5. The last level, and reset](docs/05-the-last-level.md) | Remove the last level, see what "undefined" means, then reset | 2 | 5 min |
| [6. Side quest: groups](docs/06-side-quest-groups.md) | Find out which group wins when a host is in two groups | – | 10 min |

Reference pages for afterwards:

- [Cheat sheet](docs/cheat-sheet.md): all 22 levels on one page.
- [Glossary](docs/glossary.md): every Ansible word used in the course.
- [Troubleshooting](docs/troubleshooting.md): what to do when something doesn't match the lesson.

## Folder map

You don't need to memorize this. Each lesson tells you exactly which file to open.

```text
ansible.cfg            Ansible's settings for this repo
inventory/             the list of machines and groups, plus their variables
playbooks/
  site.yml             THE playbook you run in every lesson
  roles/ringbearer/    a role (a reusable bundle of tasks)
  ...                  more variable files, one per level
extra_vars/            a file you pass with -e (level 22)
docs/                  the lessons
scripts/peel.py        a shortcut that removes levels for you (Lesson 5)
tests/                 automatic checks that the lessons are correct
```

## Teaching or maintaining this repo?

See [docs/for-maintainers.md](docs/for-maintainers.md). It explains how the lab, the tests and CI work.
