#!/bin/sh
# Launcher for the Nexus hooks.
#
# hooks.json calls this with the name of one hook script. It finds a working
# Python 3.8+ under whichever name this machine uses (python3 on macOS and
# Linux, usually python or the py launcher on Windows) and runs the script
# with it. The hook's stdin and stdout pass straight through.
#
# It never blocks anything: if no Python is found it exits 0, and at session
# start it says so once, so the operator knows the hooks are not running.
#
# Runs under sh on macOS and Linux and under Git Bash on Windows.

script="$1"
dir=$(dirname "$0")

for py in python3 python "py -3"; do
  # Word-splitting of $py is intended ("py -3"). The probe reads no stdin, so
  # the hook's own input is left for the real script.
  if $py -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' </dev/null >/dev/null 2>&1; then
    exec $py "$dir/$script"
  fi
done

if [ "$script" = "session_preflight.py" ]; then
  printf '%s\n' '{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"[nexus] Python 3.8 or newer was not found on PATH, so the Nexus hooks (pre-flight, branch check, session save) are not running. Tell the operator: install Python, then start a new session."}}'
fi
exit 0
