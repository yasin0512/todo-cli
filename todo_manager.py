"""
todo_manager.py – Business logic for the Todo CLI.

This module is intentionally free of I/O and display concerns;
it only reads/writes through the storage abstraction.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

import storage

# ── Constants ─────────────────────────────────────────────────────────────────

PRIORITY_RANK: dict[str, int] = {"high": 0, "medium": 1, "low": 2}
VALID_PRIORITIES: frozenset[str] = frozenset(PRIORITY_RANK)
DATE_FMT = "%Y-%m-%d"
DATETIME_FMT = "%Y-%m-%d %H:%M:%S"

Todo = dict[str, Any]


# ── Helpers ───────────────────────────────────────────────────────────────────

def _next_id(todos: list[Todo]) -> int:
    """Return the next available task ID (max existing + 1)."""
    return max((t["id"] for t in todos), default=0) + 1


def _validate_priority(priority: str) -> str:
    """Normalise and validate *priority*; raise ValueError on bad input."""
    p = priority.lower().strip()
    if p not in VALID_PRIORITIES:
        raise ValueError(
            f"Unknown priority '{priority}'. "
            f"Valid options: {', '.join(sorted(VALID_PRIORITIES))}."
        )
    return p


def _validate_due_date(due: str | None) -> str | None:
    """Validate *due* is YYYY-MM-DD; raise ValueError on bad format."""
    if due is None:
        return None
    try:
        datetime.strptime(due, DATE_FMT)
        return due
    except ValueError:
        raise ValueError(
            f"Invalid date '{due}'. Expected format: YYYY-MM-DD (e.g. 2025-12-31)."
        )


def _find(todos: list[Todo], task_id: int) -> tuple[int, Todo]:
    """
    Locate a task by ID.

    Returns:
        (index, todo) tuple.

    Raises:
        ValueError: When no task with *task_id* exists.
    """
    for idx, todo in enumerate(todos):
        if todo["id"] == task_id:
            return idx, todo
    raise ValueError(f"Task ID {task_id} not found.")


# ── Public API ────────────────────────────────────────────────────────────────

def add(
    title: str,
    priority: str = "medium",
    due_date: str | None = None,
    path: Path = storage.DEFAULT_FILE,
) -> Todo:
    """
    Create and persist a new todo task.

    Args:
        title:    Task description (will be stripped of leading/trailing spaces).
        priority: One of 'low', 'medium', 'high'.
        due_date: Optional due date in YYYY-MM-DD format.
        path:     Storage file path.

    Returns:
        The newly created todo dict.
    """
    priority = _validate_priority(priority)
    due_date = _validate_due_date(due_date)

    todos = storage.load(path)
    todo: Todo = {
        "id": _next_id(todos),
        "title": title.strip(),
        "status": "pending",
        "priority": priority,
        "due_date": due_date,
        "created_at": datetime.now().strftime(DATETIME_FMT),
    }
    todos.append(todo)
    storage.save(todos, path)
    return todo


def all_todos(
    path: Path = storage.DEFAULT_FILE,
    sort_by_priority: bool = True,
) -> list[Todo]:
    """
    Return all tasks, optionally sorted high → medium → low.

    Args:
        path:             Storage file path.
        sort_by_priority: When True tasks are sorted by priority rank.

    Returns:
        List of todo dicts.
    """
    todos = storage.load(path)
    if sort_by_priority:
        todos.sort(key=lambda t: PRIORITY_RANK.get(t.get("priority", "medium"), 1))
    return todos


def mark_done(task_id: int, path: Path = storage.DEFAULT_FILE) -> Todo:
    """
    Mark task *task_id* as done.

    Args:
        task_id: ID of the task to complete.
        path:    Storage file path.

    Returns:
        The updated todo dict.

    Raises:
        ValueError: When the task ID does not exist.
    """
    todos = storage.load(path)
    idx, todo = _find(todos, task_id)
    todos[idx]["status"] = "done"
    storage.save(todos, path)
    return todos[idx]


def delete(task_id: int, path: Path = storage.DEFAULT_FILE) -> Todo:
    """
    Permanently remove task *task_id*.

    Args:
        task_id: ID of the task to delete.
        path:    Storage file path.

    Returns:
        The deleted todo dict.

    Raises:
        ValueError: When the task ID does not exist.
    """
    todos = storage.load(path)
    idx, _ = _find(todos, task_id)
    removed = todos.pop(idx)
    storage.save(todos, path)
    return removed
