#!/usr/bin/env python3
"""
main.py – Entry point for the Todo CLI.

Usage examples
--------------
  todo add "buy milk"
  todo add "deploy v2.0" --priority high --due 2025-12-31
  todo list
  todo done 2
  todo delete 3
"""

from __future__ import annotations

import argparse
import sys

from colorama import Fore, Style, init

import todo_manager

# Initialise colorama (no-op on modern terminals; enables ANSI on Windows)
init(autoreset=True)

# ── Palette ───────────────────────────────────────────────────────────────────

_PRIORITY_FG: dict[str, str] = {
    "high":   Fore.RED,
    "medium": Fore.YELLOW,
    "low":    Fore.CYAN,
}

_STATUS_FG: dict[str, str] = {
    "done":    Fore.GREEN,
    "pending": Fore.WHITE,
}

_STATUS_ICON: dict[str, str] = {
    "done":    "✔",
    "pending": "○",
}


# ── Colour helpers ────────────────────────────────────────────────────────────

def _c(text: str, fg: str) -> str:
    return f"{fg}{text}{Style.RESET_ALL}"


def _priority_badge(priority: str) -> str:
    return _c(f"[{priority.upper():^6}]", _PRIORITY_FG.get(priority, Fore.WHITE))


def _status_cell(status: str) -> str:
    icon = _STATUS_ICON.get(status, "?")
    return _c(f"{icon} {status}", _STATUS_FG.get(status, Fore.WHITE))


# ── Table renderer ────────────────────────────────────────────────────────────

def _render_table(todos: list[dict]) -> None:
    """
    Print todos as a colour-coded table to stdout.

    Args:
        todos: List of todo dicts (already sorted by caller).
    """
    if not todos:
        print(_c('\n  No tasks yet. Try:  todo add "your first task"\n', Fore.CYAN))
        return

    COL = "  "
    header = f"{COL}{'ID':>3}  {'PRIORITY':^10}  {'STATUS':^12}  {'DUE DATE':^12}  TITLE"
    rule   = COL + "─" * 72

    print()
    print(_c(header, Style.BRIGHT))
    print(_c(rule, Fore.WHITE))

    for t in todos:
        id_col    = _c(f"{t['id']:>3}", Fore.WHITE)
        pri_col   = _priority_badge(t.get("priority", "medium"))
        stat_col  = f"{_status_cell(t['status']):<20}"   # pad for ANSI codes
        due_col   = _c(t.get("due_date") or "—", Fore.MAGENTA)
        title_col = _c(t["title"], Fore.GREEN) if t["status"] == "done" else t["title"]
        print(f"{COL}{id_col}  {pri_col}  {stat_col}  {due_col:^20}  {title_col}")

    print()
    total   = len(todos)
    pending = sum(1 for t in todos if t["status"] == "pending")
    print(_c(f"  Total {total}  ·  Pending {pending}  ·  Done {total - pending}\n",
             Fore.WHITE))


# ── Command handlers ──────────────────────────────────────────────────────────

def _cmd_add(args: argparse.Namespace) -> None:
    try:
        todo = todo_manager.add(args.title, priority=args.priority, due_date=args.due)
        badge = _priority_badge(todo["priority"])
        print(
            _c("  ✔ Added:", Fore.GREEN)
            + f"  [{todo['id']}] {todo['title']}  {badge}"
        )
    except ValueError as exc:
        print(_c(f"  ✖ {exc}", Fore.RED))
        sys.exit(1)


def _cmd_list(_args: argparse.Namespace) -> None:
    _render_table(todo_manager.all_todos(sort_by_priority=True))


def _cmd_done(args: argparse.Namespace) -> None:
    try:
        todo = todo_manager.mark_done(args.id)
        print(_c(f"  ✔ Done: [{todo['id']}] {todo['title']}", Fore.GREEN))
    except ValueError as exc:
        print(_c(f"  ✖ {exc}", Fore.RED))
        sys.exit(1)


def _cmd_delete(args: argparse.Namespace) -> None:
    try:
        todo = todo_manager.delete(args.id)
        print(_c(f"  🗑  Deleted: [{todo['id']}] {todo['title']}", Fore.YELLOW))
    except ValueError as exc:
        print(_c(f"  ✖ {exc}", Fore.RED))
        sys.exit(1)


# ── Parser factory ────────────────────────────────────────────────────────────

def _build_parser() -> argparse.ArgumentParser:
    """
    Construct the top-level argument parser with all subcommands.

    Returns:
        Fully configured ArgumentParser.
    """
    root = argparse.ArgumentParser(
        prog="todo",
        description=(
            "📝  Colourful command-line Todo manager\n\n"
            "Quick start:\n"
            '  todo add "buy milk"\n'
            '  todo add "deploy v2.0" --priority high --due 2025-12-31\n'
            "  todo list\n"
            "  todo done 1\n"
            "  todo delete 3\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = root.add_subparsers(dest="command", metavar="COMMAND")
    sub.required = True

    # ── add ──────────────────────────────────────────────────────────────────
    p_add = sub.add_parser("add", help="Add a new task")
    p_add.add_argument("title", help="Task description")
    p_add.add_argument(
        "--priority", "-p",
        choices=["low", "medium", "high"],
        default="medium",
        metavar="LEVEL",
        help="Priority level: low | medium (default) | high",
    )
    p_add.add_argument(
        "--due", "-d",
        metavar="YYYY-MM-DD",
        default=None,
        help="Optional due date, e.g. 2025-12-31",
    )
    p_add.set_defaults(func=_cmd_add)

    # ── list ─────────────────────────────────────────────────────────────────
    p_list = sub.add_parser("list", help="Show all tasks sorted by priority")
    p_list.set_defaults(func=_cmd_list)

    # ── done ─────────────────────────────────────────────────────────────────
    p_done = sub.add_parser("done", help="Mark a task as completed")
    p_done.add_argument("id", type=int, help="Task ID")
    p_done.set_defaults(func=_cmd_done)

    # ── delete ───────────────────────────────────────────────────────────────
    p_del = sub.add_parser("delete", help="Permanently remove a task")
    p_del.add_argument("id", type=int, help="Task ID")
    p_del.set_defaults(func=_cmd_delete)

    return root


# ── Entry point ───────────────────────────────────────────────────────────────

def main() -> None:
    """Parse CLI arguments and dispatch to the matching handler."""
    parser = _build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
