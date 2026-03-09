<div align="center">

# 📝 todo-cli

**A colourful, priority-aware command-line Todo manager built with Python 3.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=flat-square&logo=python)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)
[![Dependency](https://img.shields.io/badge/dependency-colorama-yellow?style=flat-square)](https://pypi.org/project/colorama/)

[Demo Page](./index.html) · [Quick Start](#quick-start) · [Commands](#commands) · [Project Structure](#project-structure)

</div>

---

## ✨ Features

| Feature | Detail |
|---|---|
| 🎨 Colour-coded output | HIGH → red · MEDIUM → yellow · LOW → cyan · done → green |
| ⚡ Priority sorting | `list` always sorts: **high → medium → low** |
| 📅 Due dates | Optional `--due YYYY-MM-DD` per task |
| 💾 JSON persistence | All tasks saved to `todos.json` — portable, no DB needed |
| 🧩 3-layer architecture | `main.py` · `todo_manager.py` · `storage.py` |
| 🔍 Built-in help | Every command has `--help` with examples |

---

## Quick Start

### Prerequisites

- Python **3.10** or later
- pip

### Installation

```bash
# 1. Clone the repo
git clone https://github.com/your-username/todo-cli.git
cd todo-cli

# 2. Install the only runtime dependency
pip install colorama

# 3a. Run directly with Python
python main.py list

# 3b. (Optional) Create an alias so you can just type `todo`
#     macOS / Linux — add this line to ~/.bashrc or ~/.zshrc
alias todo="python /absolute/path/to/todo-cli/main.py"

#     Windows PowerShell — add to $PROFILE
function todo { python C:\path\to\todo-cli\main.py @args }
```

---

## Commands

### `add` — Create a new task

```
todo add "<title>" [--priority high|medium|low] [--due YYYY-MM-DD]
```

| Option | Short | Default | Description |
|---|---|---|---|
| `--priority` | `-p` | `medium` | Task urgency: `low`, `medium`, `high` |
| `--due` | `-d` | _(none)_ | Deadline in `YYYY-MM-DD` format |

```bash
# Basic task (medium priority, no due date)
todo add "buy milk"

# High-priority task with deadline
todo add "deploy v2.0 to production" --priority high --due 2025-12-31

# Low-priority task with deadline
todo add "read Clean Code book" --priority low --due 2025-04-15

# Short flags work too
todo add "team meeting" -p medium -d 2025-03-14
```

**Output:**
```
  ✔ Added:  [1] buy milk  [MEDIUM]
  ✔ Added:  [2] deploy v2.0 to production  [ HIGH ]
  ✔ Added:  [3] read Clean Code book  [ LOW  ]
```

---

### `list` — Show all tasks

```
todo list
```

Tasks are always displayed **sorted by priority** (high → medium → low):

```
   ID   PRIORITY      STATUS       DUE DATE    TITLE
  ────────────────────────────────────────────────────────────────────────
    2  [ HIGH ]  ○ pending    2025-12-31   deploy v2.0 to production
    5  [ HIGH ]  ○ pending         —       fix critical bug #42
    1  [MEDIUM]  ○ pending         —       buy milk
    4  [MEDIUM]  ○ pending    2025-03-14   weekly team sync
    3  [ LOW  ]  ○ pending    2025-04-15   read Clean Code book

  Total 5  ·  Pending 5  ·  Done 0
```

After completing some tasks the row colours change:

```
   ID   PRIORITY      STATUS       DUE DATE    TITLE
  ────────────────────────────────────────────────────────────────────────
    2  [ HIGH ]  ○ pending    2025-12-31   deploy v2.0 to production
    1  [MEDIUM]  ✔ done            —       buy milk          ← green
    4  [MEDIUM]  ✔ done       2025-03-14   weekly team sync  ← green
    3  [ LOW  ]  ○ pending    2025-04-15   read Clean Code book

  Total 4  ·  Pending 2  ·  Done 2
```

---

### `done` — Mark a task as completed

```
todo done <id>
```

```bash
todo done 1
# ✔ Done: [1] buy milk

todo done 4
# ✔ Done: [4] weekly team sync
```

---

### `delete` — Remove a task permanently

```
todo delete <id>
```

```bash
todo delete 3
# 🗑  Deleted: [3] read Clean Code book
```

---

### `--help` — Built-in documentation

```bash
todo --help          # top-level help
todo add --help      # help for the add subcommand
todo done --help     # help for the done subcommand
```

---

## Error Handling

All user errors produce a clear, coloured message and exit with code `1`:

```bash
# Task not found
todo done 99
# ✖ Task ID 99 not found.

# Invalid priority
todo add "sprint deadline" --priority urgent
# ✖ Unknown priority 'urgent'. Valid options: high, low, medium.

# Bad date format
todo add "submit report" --due 31-12-2025
# ✖ Invalid date '31-12-2025'. Expected format: YYYY-MM-DD (e.g. 2025-12-31).
```

---

## Project Structure

```
todo-cli/
├── main.py           # CLI entry point · argparse · colour rendering
├── todo_manager.py   # Business logic · add / list_todos / mark_done / delete
├── storage.py        # I/O abstraction · load() / save() via JSON
├── todos.json        # Auto-generated data file (add to .gitignore)
├── index.html        # Interactive web demo page
└── README.md         # This file
```

### Architecture diagram

```
┌─────────────────────────────────────────────────────┐
│                      main.py                        │
│   argparse CLI · colour rendering · user output     │
└────────────────────────┬────────────────────────────┘
                         │ calls
┌────────────────────────▼────────────────────────────┐
│                  todo_manager.py                    │
│   add() · all_todos() · mark_done() · delete()      │
└────────────────────────┬────────────────────────────┘
                         │ calls
┌────────────────────────▼────────────────────────────┐
│                    storage.py                       │
│            load(path) · save(todos, path)           │
└────────────────────────┬────────────────────────────┘
                         │ reads/writes
                   todos.json
```

**Why this separation?**  
Swapping the storage backend (e.g. to SQLite) only requires changing `storage.py`. Adding a new command only requires touching `main.py` and `todo_manager.py`. No layer leaks into another.

---

## Data Format

Each task is stored in `todos.json` as a JSON object:

```json
[
  {
    "id": 2,
    "title": "deploy v2.0 to production",
    "status": "pending",
    "priority": "high",
    "due_date": "2025-12-31",
    "created_at": "2025-03-09 14:22:01"
  },
  {
    "id": 1,
    "title": "buy milk",
    "status": "done",
    "priority": "medium",
    "due_date": null,
    "created_at": "2025-03-09 14:21:55"
  }
]
```

---

## Recommended `.gitignore`

```gitignore
# Python
__pycache__/
*.py[cod]
*.egg-info/
dist/
build/
.venv/
venv/

# Todo CLI data
todos.json
```

---

## Publishing to GitHub — Step by Step

```bash
# 1. Initialise git (skip if already done)
cd todo-cli
git init

# 2. Create a .gitignore
echo "__pycache__/\n*.pyc\ntodos.json\n.venv/" > .gitignore

# 3. Stage all files
git add .

# 4. First commit
git commit -m "feat: initial todo-cli implementation"

# 5. Create a new repo on GitHub (via website or gh CLI)
gh repo create todo-cli --public --source=. --remote=origin
# — or —
git remote add origin https://github.com/your-username/todo-cli.git

# 6. Push
git push -u origin main
```

### Suggested commit conventions

```bash
git commit -m "feat: add due-date support"
git commit -m "fix: handle missing todos.json on first run"
git commit -m "refactor: extract storage layer to storage.py"
git commit -m "docs: update README with examples"
```

---

## Possible Extensions

| Idea | Hint |
|---|---|
| `todo edit <id>` — update title/priority/due | Add `update()` in `todo_manager.py` |
| `todo list --status pending` — filter view | Add `status` param to `all_todos()` |
| `--file path` — custom storage location | Thread `path` arg through all commands |
| Overdue highlighting | Compare `due_date` to `date.today()` in renderer |
| Export to CSV | Add `export_csv()` in `storage.py` |
| Bash/Zsh autocomplete | Use `argcomplete` library |

---

## License

MIT — see [LICENSE](LICENSE) for details.
