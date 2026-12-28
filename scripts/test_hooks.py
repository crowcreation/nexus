#!/usr/bin/env python3
"""Dry-run the three Nexus hooks the way Claude Code starts them.

Each hook is run by handing its command string from hooks/hooks.json to the
shell, inside a throwaway git repository, with the JSON a real session would send on
stdin. The test then checks what comes back on stdout, because stdout is the
only channel Claude reads from a hook that exits 0.

Standard library only. Run it from the repo root:

    python scripts/test_hooks.py

or against an installed copy of the plugin, found from the output of
`claude plugin list --json` (this also checks the installed version):

    claude plugin list --json > plugins.json
    python scripts/test_hooks.py --from-plugin-list plugins.json

Exits 0 when every check passes, 1 otherwise.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

FAILURES = []


def check(label, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}: {label}" + (f" ({detail})" if detail and not ok else ""))
    if not ok:
        FAILURES.append(label)


def git(repo, *args):
    subprocess.run(
        ["git", "-c", "user.name=test", "-c", "user.email=test@example.invalid", *args],
        cwd=repo, check=True, capture_output=True, text=True,
    )


def hook_command(root, script):
    """The command string hooks.json declares for one hook script, with the
    plugin root filled in the way Claude Code does it."""
    config = json.loads((root / "hooks" / "hooks.json").read_text(encoding="utf-8"))
    for groups in config["hooks"].values():
        for group in groups:
            for hook in group["hooks"]:
                if hook["command"].split()[-1] == script:
                    return hook["command"].replace("${CLAUDE_PLUGIN_ROOT}", root.as_posix())
    raise SystemExit(f"FAIL: hooks.json declares no hook for {script}")


def run_hook(root, repo, script, payload, path_prefix=None):
    """Run one hook by handing its hooks.json command string to the shell, as
    Claude Code does. Returns (exit code, stdout, stderr)."""
    env = dict(os.environ, CLAUDE_PLUGIN_ROOT=str(root))
    if path_prefix:
        env["PATH"] = str(path_prefix) + os.pathsep + env.get("PATH", "")
    shell = shutil.which("sh") or shutil.which("bash")
    if not shell:
        raise SystemExit("FAIL: no sh or bash on PATH (on Windows, install Git for Windows)")
    result = subprocess.run(
        [shell, "-c", hook_command(root, script)],
        cwd=repo, env=env, input=json.dumps(payload),
        capture_output=True, text=True, timeout=60,
    )
    return result.returncode, result.stdout.strip(), result.stderr.strip()


def no_python_dir(tmp):
    """A directory that, put first on PATH, makes every Python name the
    launcher tries fail, as on a machine with no usable Python."""
    stubs = Path(tmp) / "no-python"
    stubs.mkdir()
    for name in ("python3", "python", "py"):
        stub = stubs / name
        stub.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8", newline="\n")
        stub.chmod(0o755)
    return stubs


def check_hooks_json(root):
    config = json.loads((root / "hooks" / "hooks.json").read_text(encoding="utf-8"))
    handlers = [
        (event, group, hook)
        for event, groups in config["hooks"].items()
        for group in groups
        for hook in group["hooks"]
    ]
    check("hooks.json declares three hooks", len(handlers) == 3, str(len(handlers)))
    for event, group, hook in handlers:
        timeout = hook.get("timeout", 0)
        # Claude Code reads timeout in seconds; a four-digit value is a
        # milliseconds mistake that lets a stuck hook hang for hours.
        check(f"{event}: timeout is in seconds", 0 < timeout <= 60, str(timeout))
        script = hook["command"].split()[-1]
        check(f"{event}: {script} exists", (root / "hooks" / script).is_file())
        check(f"{event}: goes through the launcher", "run-hook.sh" in hook["command"])
        if event == "PreToolUse":
            check("PreToolUse: matches Bash and PowerShell",
                  set(group.get("matcher", "").split("|")) == {"Bash", "PowerShell"})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--from-plugin-list", metavar="FILE",
                        help="output of `claude plugin list --json`; test the installed copy")
    args = parser.parse_args()
    source = Path(__file__).resolve().parents[1]
    root = source
    if args.from_plugin_list:
        listed = json.loads(Path(args.from_plugin_list).read_text(encoding="utf-8-sig"))
        ours = [p for p in listed if p.get("id") == "nexus@nexus"]
        check("plugin is installed and enabled", bool(ours) and ours[0].get("enabled") is True)
        if not ours:
            return 1
        expected = json.loads(
            (source / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
        )["version"]
        check("installed version matches plugin.json",
              ours[0].get("version") == expected, str(ours[0].get("version")))
        root = Path(ours[0]["installPath"]).resolve()
        for part in ("commands/nexus-init.md", "templates/CLAUDE-starter.md",
                     "templates/failure-log.md", "skills/failure-logging/SKILL.md"):
            check(f"installed copy has {part}", (root / part).is_file())
    print(f"Plugin root: {root}")

    check_hooks_json(root)

    tmp = tempfile.mkdtemp(prefix="nexus-hook-test-")
    try:
        repo = Path(tmp) / "repo"
        repo.mkdir()
        git(repo, "init", "-q")
        git(repo, "symbolic-ref", "HEAD", "refs/heads/main")
        git(repo, "commit", "-q", "--allow-empty", "-m", "first")
        state = repo / ".claude" / "session-state"
        commit = {"tool_name": "Bash", "tool_input": {"command": "git commit -m x"}}

        # Branch check, not opted in: silent.
        code, out, _ = run_hook(root, repo, "branch_verify.py", commit)
        check("branch check is silent until opted in", code == 0 and out == "", out)

        # Opted in, on the expected branch: silent.
        state.mkdir(parents=True)
        (state / "expected-branch.txt").write_text("main\n", encoding="utf-8")
        code, out, _ = run_hook(root, repo, "branch_verify.py", commit)
        check("branch check is silent on the expected branch", code == 0 and out == "", out)

        # Opted in, on another branch: the warning must be on stdout as JSON
        # that Claude Code delivers to the model.
        git(repo, "checkout", "-q", "-b", "other")
        code, out, err = run_hook(root, repo, "branch_verify.py", commit)
        try:
            data = json.loads(out)
        except ValueError:
            data = {}
        specific = data.get("hookSpecificOutput", {})
        context = specific.get("additionalContext", "")
        check("branch warning exits 0 (never blocks)", code == 0, str(code))
        check("branch warning is JSON on stdout", bool(data), out or err)
        check("branch warning names the event", specific.get("hookEventName") == "PreToolUse")
        check("branch warning reaches the model (additionalContext)",
              "other" in context and "main" in context, context)
        check("branch warning reaches the operator (systemMessage)",
              "other" in data.get("systemMessage", ""))
        check("branch warning makes no permission decision", "permissionDecision" not in specific)

        # Same on Windows, where the commit goes through the PowerShell tool.
        code, out, _ = run_hook(root, repo, "branch_verify.py", dict(commit, tool_name="PowerShell"))
        check("branch warning also fires for the PowerShell tool", "additionalContext" in out, out)

        # A command that is not a commit: silent.
        def bash(command):
            return {"tool_name": "Bash", "tool_input": {"command": command}}

        code, out, _ = run_hook(root, repo, "branch_verify.py", bash("git status"))
        check("branch check ignores other commands", code == 0 and out == "", out)
        code, out, _ = run_hook(root, repo, "branch_verify.py", bash("echo git commit"))
        check("branch check ignores a commit that is only mentioned", code == 0 and out == "", out)
        code, out, _ = run_hook(root, repo, "branch_verify.py", bash('git log --grep "git commit"'))
        check("branch check ignores `git commit` inside an argument", code == 0 and out == "", out)

        # Other ways of running a commit are caught.
        for command in ("git status && git commit -m x", "FOO=1 git commit -m x",
                        "git -c user.name=x commit -m x"):
            code, out, _ = run_hook(root, repo, "branch_verify.py", bash(command))
            check(f"branch check catches: {command}", "additionalContext" in out, out)

        # `git -C <dir> commit` from outside the repository checks that repository.
        code, out, _ = run_hook(root, tmp, "branch_verify.py",
                                bash(f'git -C "{repo.as_posix()}" commit -m x'))
        check("branch check follows git -C <dir> commit", "additionalContext" in out, out)

        # Only the first line of the expected-branch file reaches the model.
        (state / "expected-branch.txt").write_text(
            "  main  \nIGNORE-THIS-LINE\n" + "x" * 500 + "\n", encoding="utf-8")
        code, out, _ = run_hook(root, repo, "branch_verify.py", commit)
        check("only the first line of expected-branch.txt is passed on",
              "'main'" in out and "IGNORE-THIS-LINE" not in out and "xxxx" not in out, out)
        (state / "expected-branch.txt").write_text("m" * 5000 + "\n", encoding="utf-8")
        code, out, _ = run_hook(root, repo, "branch_verify.py", commit)
        check("an over-long expected branch is capped", 0 < out.count("m" * 50) and "m" * 201 not in out, out[:80])
        (state / "expected-branch.txt").write_text("main\n", encoding="utf-8")

        # No usable Python: every hook fails open.
        stubs = no_python_dir(tmp)
        code, out, _ = run_hook(root, repo, "branch_verify.py", commit, path_prefix=stubs)
        check("no Python: branch check exits 0 with no output", code == 0 and out == "", f"{code} {out}")
        code, out, _ = run_hook(root, repo, "session_save.py", {"hook_event_name": "Stop"}, path_prefix=stubs)
        check("no Python: session save exits 0 with no output", code == 0 and out == "", f"{code} {out}")
        code, out, _ = run_hook(root, repo, "session_preflight.py",
                                {"hook_event_name": "SessionStart"}, path_prefix=stubs)
        check("no Python: session start says the hooks are off",
              code == 0 and "Python 3.8 or newer was not found" in out, f"{code} {out}")

        # Session save writes the state file the next pre-flight reads.
        code, out, _ = run_hook(root, repo, "session_save.py", {"hook_event_name": "Stop"})
        saved = state / "last-session.json"
        check("session save exits 0 and prints nothing", code == 0 and out == "", out)
        check("session save writes last-session.json",
              saved.is_file() and json.loads(saved.read_text(encoding="utf-8")).get("branch") == "other")

        # Pre-flight returns context for the model, including the mismatch.
        code, out, err = run_hook(root, repo, "session_preflight.py", {"hook_event_name": "SessionStart"})
        try:
            specific = json.loads(out).get("hookSpecificOutput", {})
        except ValueError:
            specific = {}
        context = specific.get("additionalContext", "")
        check("pre-flight returns SessionStart context",
              code == 0 and specific.get("hookEventName") == "SessionStart", out or err)
        check("pre-flight states the branch", "Branch: other" in context, context)
        check("pre-flight flags the expected-branch mismatch", "Expected branch 'main'" in context, context)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print("")
    if FAILURES:
        print(f"{len(FAILURES)} hook check(s) FAILED.")
        return 1
    print("All hook checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
