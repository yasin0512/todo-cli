"""
storage.py – JSON persistence layer for Todo CLI.

All I/O is isolated here so swapping the backend (SQLite, etc.)
only requires changing this single module.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

DEFAULT_FILE = Path("todos.json")
TodoList = list[dict[str, Any]]


def load(path: Path = DEFAULT_FILE) -> TodoList:
    """
    Load the todo list from *path*.

    Returns an empty list when the file does not exist yet;
    logs a warning and returns an empty list on malformed JSON.

    Args:
        path: Path to the JSON storage file.

    Returns:
        Deserialized list of todo dicts.
    """
    if not path.exists():
        return []

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except json.JSONDecodeError as exc:
        print(f"[warning] '{path}' is malformed ({exc}). Starting fresh.")
        return []


def save(todos: TodoList, path: Path = DEFAULT_FILE) -> None:
    """
    Persist *todos* to *path* as pretty-printed JSON.

    Args:
        todos: List of todo dicts to write.
        path:  Destination file path.

    Raises:
        OSError: Propagated when the file cannot be written.
    """
    path.write_text(
        json.dumps(todos, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
