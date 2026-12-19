#!/usr/bin/env python3
"""PreToolUse hook for Bash: guardrails + quality gate.

Claude Code sends the pending tool call as JSON on stdin. Exit code 2 blocks the
call and the stderr text is shown to Claude as the reason. Exit 0 lets it run.

Rules
1. Claude never deploys or runs Databricks resources (the owner does, see /deploy).
2. Never push to or commit on main/master; never force-push.
3. Before `git commit`: ruff + pytest must pass.
"""

from __future__ import annotations

import json
import re
import shlex
import shutil
import subprocess
import sys

PROTECTED = {"main", "master"}

# (group, subcommand) pairs of the Databricks CLI that change or run things in the workspace
BLOCKED_CLI = {
    ("bundle", "deploy"),
    ("bundle", "run"),
    ("bundle", "destroy"),
    ("jobs", "run-now"),
    ("jobs", "submit"),
    ("jobs", "create"),
    ("jobs", "delete"),
    ("jobs", "reset"),
    ("pipelines", "start-update"),
    ("pipelines", "create"),
    ("pipelines", "delete"),
}


def block(reason: str) -> None:
    print(reason, file=sys.stderr)
    sys.exit(2)


def current_branch() -> str:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            capture_output=True,
            text=True,
            check=False,
        )
        return out.stdout.strip()
    except OSError:
        return ""


HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1[^\n]*\n.*?\n\s*\2[ \t]*(?=\n|$)", re.DOTALL)
SEPARATORS = {"&", "|", ";", "\n"}


def split_unquoted(command: str) -> list[str]:
    """Cut a shell line at `&&`, `||`, `&`, `|`, `;` and newlines that are outside quotes."""
    segments, current, quote, i = [], [], "", 0
    while i < len(command):
        ch = command[i]
        if quote:
            current.append(ch)
            if ch == "\\" and quote == '"' and i + 1 < len(command):
                current.append(command[i + 1])
                i += 1
            elif ch == quote:
                quote = ""
        elif ch == "\\" and i + 1 < len(command):
            current.append(ch + command[i + 1])
            i += 1
        elif ch in "'\"":
            quote = ch
            current.append(ch)
        elif ch in SEPARATORS:
            segments.append("".join(current))
            current = []
        else:
            current.append(ch)
        i += 1
    segments.append("".join(current))
    return segments


def simple_commands(command: str) -> list[list[str]]:
    """Tokens of each simple command in a shell line.

    Only the first word of a simple command counts as the program, so text that merely
    *mentions* a command (quoted strings, heredoc bodies, echo) is not mistaken for running it.
    """
    command = HEREDOC.sub("", command)
    result = []
    for segment in split_unquoted(command):
        try:
            tokens = shlex.split(segment)
        except ValueError:
            tokens = segment.split()
        while tokens and re.fullmatch(r"\w+=\S*", tokens[0]):  # skip VAR=value prefixes
            tokens = tokens[1:]
        if tokens:
            result.append(tokens)
    return result


def push_invocations(command: str) -> list[list[str]]:
    """Arguments after `git push` for every push in a (possibly chained) command."""
    return [t[2:] for t in simple_commands(command) if t[:2] == ["git", "push"]]


def is_commit(command: str) -> bool:
    return any(t[:2] == ["git", "commit"] for t in simple_commands(command))


def runs_databricks_change(command: str) -> bool:
    for tokens in simple_commands(command):
        if tokens[0] == "databricks":
            # flags may carry values (`-p myprofile`), so check every adjacent word pair
            words = [t for t in tokens[1:] if not t.startswith("-")]
            if any(pair in BLOCKED_CLI for pair in zip(words, words[1:], strict=False)):
                return True
    return False


def check(command: str, branch: str) -> str | None:
    """Return a block reason, or None if the command may run."""
    if runs_databricks_change(command):
        return (
            "Blocked by hook: Claude does not deploy or run Databricks resources. "
            "Prepare the change, run `databricks bundle validate`, and let the owner run /deploy."
        )
    for args in push_invocations(command):
        if any(a in {"--force", "-f"} or a.startswith("+") for a in args):
            return "Blocked by hook: force-push is not allowed."
        positional = [a for a in args if not a.startswith("-")]
        refspecs = positional[1:]  # first positional is the remote
        dests = {r.lstrip("+").split(":")[-1].removeprefix("refs/heads/") for r in refspecs}
        if not dests:
            dests = {branch}  # bare `git push` pushes the current branch
        dests = {branch if d == "HEAD" else d for d in dests}
        if dests & PROTECTED:
            return (
                "Blocked by hook: never push to main/master. Push a feature branch and open a PR."
            )
    if is_commit(command) and branch in PROTECTED:
        return f"Blocked by hook: do not commit on '{branch}'. Create a branch first."
    return None


def quality_gate() -> str | None:
    steps = [["ruff", "check", "."], ["ruff", "format", "--check", "."], ["pytest", "-q"]]
    for cmd in steps:
        if shutil.which(cmd[0]) is None:
            print(f"quality gate: '{cmd[0]}' not installed, skipped", file=sys.stderr)
            continue
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if res.returncode != 0:
            tail = (res.stdout + res.stderr)[-2000:]
            return f"Blocked by hook: `{' '.join(cmd)}` failed before commit.\n{tail}"
    return None


def main() -> None:
    payload = json.load(sys.stdin)
    command = payload.get("tool_input", {}).get("command", "")
    reason = check(command, current_branch())
    if reason is None and is_commit(command):
        reason = quality_gate()
    if reason:
        block(reason)


if __name__ == "__main__":
    main()
