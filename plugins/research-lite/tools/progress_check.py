#!/usr/bin/env python3
"""Stop `git commit` in a Claude Code session until PROGRESS.html is current.

PROGRESS.html, in the repo root, tells in plain language what has happened since
the "As of" date of `project/global/state/core.md`. A Claude session writes it;
`.claude/commands/progress.md` says how. It is in git, so a coauthor gets it with
a pull, and each commit of a Claude session carries the page as rewritten for it.

This script writes nothing. It is the PreToolUse hook on Bash that
`.claude/settings.json` installs:

    python3 tools/progress_check.py            the hook: reads the tool call on stdin
    python3 tools/progress_check.py --status   say whether the page is current, and why not

The page is current when it exists and is newer than

  - every file under `project/global/state/` (an entry was written or pulled, or
    `core.md` changed, so the account or the "As of" date may be out of date), and
  - the last commit (so the page was looked at again for this commit, and its
    list of commits with no entry reaches the last commit).

A current page must also be in the commit. It is when the index holds a change
to it, or when the command itself puts it there: the command names the page,
adds everything (`git add -A`, `--all`, `-u`, `.`), or commits every tracked
file (`git commit -a`) while the page is tracked.

The hook lets every other command through. For a `git commit` in this repository
with a page that is not current or not in the commit, it exits with code 2 and
the reason on stderr. Claude Code then cancels the commit and shows the reason
to the session, which writes the page, adds it and commits again. A commit typed
in a terminal does not pass through Claude Code, so nothing checks it.

If the hook itself fails, it lets the commit through: a broken check must not
stop work.
"""
from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "PROGRESS.html"
STATE = ROOT / "project" / "global" / "state"
HOW = ".claude/commands/progress.md"

# `git commit` at a command position: at the start, or after ; & | ( or a newline,
# with optional VAR=value words before it and git's own options after `git`.
_COMMIT = re.compile(
    r"(?:^|[;&|(\n])\s*(?:[A-Za-z_][A-Za-z0-9_]*=\S*\s+)*"
    r"git\b(?P<opts>(?:\s+(?:-C\s+\S+|-c\s+\S+|--[a-z-]+(?:=\S+)?))*)\s+commit\b(?![-\w])")
_CD = re.compile(r"(?:^|[;&|(\n])\s*cd\s+(?P<dir>\"[^\"]+\"|'[^']+'|\S+)")
# A heredoc: the line that opens it stays, its body and its end line go. The body
# is text, often an entry or a commit message, and may hold the words "git commit".
_HEREDOC = re.compile(r"(<<-?\s*(['\"]?)(\w+)\2[^\n]*)\n.*?\n[ \t]*\3[ \t]*(?=\n|$)", re.S)
# The command adds everything, or commits every tracked file.
_END = r"(?=\s|$|[;&|)])"
_ADD_ALL = re.compile(r"\bgit\b[^;&|\n]*\sadd\b[^;&|\n]*\s(?:-A|--all|-u|--update|\.)" + _END)
_COMMIT_ALL = re.compile(r"\bgit\b[^;&|\n]*\scommit\b[^;&|\n]*\s(?:-[a-zA-Z]*a[a-zA-Z]*|--all)" + _END)


def _git(args: list[str], cwd: Path) -> str:
    out = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=10)
    return out.stdout.strip() if out.returncode == 0 else ""


def _target_dir(command: str, match: re.Match, cwd: Path) -> Path:
    """The folder the `git commit` would run in: -C, else the last `cd` before it, else cwd."""
    c = re.search(r"-C\s+(\S+)", match.group("opts") or "")
    where = c.group(1) if c else None
    if where is None:
        cds = [m.group("dir") for m in _CD.finditer(command[: match.start() + 1])]
        where = cds[-1] if cds else None
    if where is None:
        return cwd
    try:
        where = shlex.split(where)[0]
    except ValueError:
        pass
    p = Path(os.path.expanduser(os.path.expandvars(where)))
    return p if p.is_absolute() else cwd / p


def commits_here(command: str, cwd: Path) -> bool:
    """True if the command has a `git commit` that would run in this repository."""
    command = _HEREDOC.sub(r"\1", command)
    for m in _COMMIT.finditer(command):
        d = _target_dir(command, m, cwd)
        top = _git(["rev-parse", "--show-toplevel"], d) if d.is_dir() else ""
        if top and Path(top).resolve() == ROOT:
            return True
    return False


def stale() -> list[str]:
    """Reasons the page is not current; empty when it is."""
    if not PAGE.exists():
        return ["PROGRESS.html does not exist"]
    written = PAGE.stat().st_mtime
    why = []
    newer = sorted(
        (f for f in STATE.rglob("*.md") if f.stat().st_mtime > written),
        key=lambda f: f.stat().st_mtime, reverse=True)
    if newer:
        names = ", ".join(str(f.relative_to(ROOT)) for f in newer[:3])
        more = f" and {len(newer) - 3} more" if len(newer) > 3 else ""
        why.append(f"changed after the page was written: {names}{more}")
    head = _git(["log", "-1", "--format=%ct %h"], ROOT).split()
    if len(head) == 2 and int(head[0]) > written:
        why.append(f"the page is older than the last commit ({head[1]})")
    return why


def in_commit(command: str) -> bool:
    """True if the commit would carry the page: the index has it, or the command puts it there."""
    command = _HEREDOC.sub(r"\1", command)
    if PAGE.name in command or _ADD_ALL.search(command):
        return True
    if _COMMIT_ALL.search(command) and _git(["ls-files", "--", PAGE.name], ROOT):
        return True
    return bool(_git(["diff", "--cached", "--name-only", "--", PAGE.name], ROOT))


def main(argv: list[str]) -> int:
    if "--status" in argv:
        why = stale()
        print("PROGRESS.html is current" if not why
              else "PROGRESS.html is not current: " + "; ".join(why))
        return 0
    try:
        call = json.load(sys.stdin)
        if call.get("tool_name") != "Bash":
            return 0
        command = (call.get("tool_input") or {}).get("command") or ""
        if "commit" not in command:
            return 0
        cwd = Path(call.get("cwd") or os.getcwd())
        if not commits_here(command, cwd):
            return 0
        why = stale()
        left_out = not why and not in_commit(command)
    except Exception as e:  # a broken check must not stop work
        print(f"progress_check: skipped ({e})", file=sys.stderr)
        return 0
    if why:
        print(
            "Commit stopped: PROGRESS.html is not current (" + "; ".join(why) + ").\n"
            f"Write it as {HOW} says, `git add PROGRESS.html`, then run the commit again.\n"
            "AI session: do this yourself; do not hand it to the user.",
            file=sys.stderr)
        return 2
    if left_out:
        print(
            "Commit stopped: PROGRESS.html is current but is not in this commit.\n"
            "Run `git add PROGRESS.html`, then run the commit again.",
            file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
