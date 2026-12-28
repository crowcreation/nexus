#!/usr/bin/env python3
"""PreToolUse hook: flag a commit made on an unexpected branch.

Compares the current git branch with the expected branch recorded in
.claude/session-state/expected-branch.txt. If they differ, it prints one JSON
object on stdout:

- hookSpecificOutput.additionalContext, which Claude reads next to the result
  of the commit command, so it can tell the operator and offer to move the
  commit before anything is pushed;
- systemMessage, which the operator sees in the session.

A warning on stderr with exit 0 is never shown to Claude, which is why this
hook writes JSON to stdout. It does not block the commit: exit 0 always, and
no permission decision.

The expected-branch file is opt-in. If it does not exist, the hook does
nothing. Set it with /nexus-init or by writing the branch name to the file.
"""

import json
import re
import shlex
import subprocess
import sys
from pathlib import Path


def git(args, cwd=None):
    try:
        result = subprocess.run(
            ["git", *args], cwd=cwd,
            capture_output=True, text=True, timeout=5, check=False,
        )
        if result.returncode == 0:
            return result.stdout.strip()
    except Exception:
        pass
    return ""


def find_state_dir(cwd=None):
    toplevel = git(["rev-parse", "--show-toplevel"], cwd)
    if toplevel:
        return Path(toplevel) / ".claude" / "session-state"
    return Path(cwd or Path.cwd()) / ".claude" / "session-state"


# git options that take their value as the next word.
_GIT_VALUE_OPTIONS = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path"}
_SEPARATORS = re.compile(r"&&|\|\||[;|&\n]")
_ASSIGNMENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
MAX_BRANCH_CHARS = 200


def commit_dirs(command):
    """Find `git commit` run as a command, not merely mentioned.

    Returns one entry per commit found: the directory given with `git -C`, or
    None for the current directory. `echo git commit` finds nothing;
    `git -C repo commit` and `FOO=1 git commit` are found.
    """
    found = []
    for part in _SEPARATORS.split(command):
        try:
            words = shlex.split(part, posix=False)
        except ValueError:
            words = part.split()
        words = [w.strip("'\"") for w in words]
        while words and _ASSIGNMENT.match(words[0]):
            words.pop(0)
        if not words or Path(words[0].replace("\\", "/")).name.lower() not in ("git", "git.exe"):
            continue
        directory = None
        i = 1
        while i < len(words) and words[i].startswith("-"):
            if words[i] == "-C" and i + 1 < len(words):
                directory = words[i + 1]
            i += 2 if words[i] in _GIT_VALUE_OPTIONS else 1
        if i < len(words) and words[i] == "commit":
            found.append(directory)
    return found


def read_expected(path):
    """First line of the expected-branch file, trimmed and length-capped.

    The value is shown to the model, so only a single short line of printable
    characters is passed on; anything else in the file is ignored.
    """
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    first = lines[0].strip() if lines else ""
    first = "".join(ch for ch in first if ch.isprintable())
    return first[:MAX_BRANCH_CHARS]


def main():
    try:
        data = json.loads(sys.stdin.read())
        tool_name = data.get("tool_name", "")
        tool_input = data.get("tool_input", {})

        if tool_name not in ("Bash", "PowerShell"):
            return

        commits = commit_dirs(tool_input.get("command", ""))
        if not commits:
            return
        # Check the repository the commit runs in (`git -C <dir> commit`).
        cwd = commits[0]
        if cwd and not Path(cwd).is_dir():
            cwd = None

        state_dir = find_state_dir(cwd)
        expected_file = state_dir / "expected-branch.txt"

        if not expected_file.exists():
            return

        expected = read_expected(expected_file)
        if not expected:
            return

        current = git(["rev-parse", "--abbrev-ref", "HEAD"], cwd)
        if not current:
            return

        if current.lower() != expected.lower():
            warning = (
                f"[nexus] Branch check: this commit is on '{current}', but "
                f"the expected branch is '{expected}'. Tell the operator now, "
                "before any push. If the commit belongs on the expected "
                "branch, offer to move it. If the change of branch was "
                f"intended, write '{current}' to "
                ".claude/session-state/expected-branch.txt."
            )
            print(json.dumps({
                "systemMessage": (
                    f"[nexus] Branch check: commit on '{current}', "
                    f"expected '{expected}'."
                ),
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "additionalContext": warning,
                },
            }))
    except Exception:
        pass


if __name__ == "__main__":
    main()
    sys.exit(0)
