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
import subprocess
import sys
from pathlib import Path


def git(args):
    try:
        result = subprocess.run(
            ["git", *args],
            capture_output=True, text=True, timeout=5, check=False,
        )
        if result.returncode == 0:
            return result.stdout.strip()
    except Exception:
        pass
    return ""


def find_state_dir():
    toplevel = git(["rev-parse", "--show-toplevel"])
    if toplevel:
        return Path(toplevel) / ".claude" / "session-state"
    return Path.cwd() / ".claude" / "session-state"


def main():
    try:
        data = json.loads(sys.stdin.read())
        tool_name = data.get("tool_name", "")
        tool_input = data.get("tool_input", {})

        if tool_name not in ("Bash", "PowerShell"):
            return

        command = tool_input.get("command", "")
        if not re.search(r"git\s+commit", command):
            return

        state_dir = find_state_dir()
        expected_file = state_dir / "expected-branch.txt"

        if not expected_file.exists():
            return

        expected = expected_file.read_text(encoding="utf-8").strip()
        if not expected:
            return

        current = git(["rev-parse", "--abbrev-ref", "HEAD"])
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
