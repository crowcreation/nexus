# Contributing

Nexus is currently a collection of operational patterns, failure records,
and coordination heuristics extracted from real daily use.

The most valuable contributions are not features. They are lessons earned
through operation.

## What belongs here

- Failure patterns with clear root causes
- Drift incidents and coherence failures
- Operational heuristics that survived repeated use
- CLAUDE.md patterns that prevented coordination problems
- Narrow-contract examples
- Session pre-flight checklists
- Improvements to clarity, diagnosis, and operational discipline

When possible, include:
- what broke
- why it broke
- how it was detected
- what changed afterward
- which drift mode it maps to

Concrete incidents are more valuable than abstract opinions.

## What does not belong here (yet)

- Large architectural rewrites
- Framework proposals
- General-purpose AI tooling
- Feature requests without operational grounding
- Abstractions disconnected from real use

Nexus is intentionally narrow.

## Keeping the plugin coherent

Two rules keep the plugin honest with itself and current for the people who
install it:

- **Structure lives in one place.** Paths, the command set, and the drift
  vocabulary are declared once in [`nexus.structure.json`](./nexus.structure.json).
  Every consumer restates them in its own prose or code, so when you change one,
  change it everywhere and run `python scripts/check_plugin_coherence.py`. The
  check runs on commit (pre-commit) and in CI; it fails with a precise diff if a
  consumer drifts.
- **Every command, hook, or structure change bumps the version and adds a
  changelog entry.** Update `version` in both `.claude-plugin/plugin.json` and
  `.claude-plugin/marketplace.json`, and add an entry to
  [`CHANGELOG.md`](./CHANGELOG.md). This is how an installed plugin can tell it is
  behind its source.
- **Hooks are tested the way Claude Code runs them.** After any change under
  `hooks/`, run `python scripts/test_hooks.py`. It starts each hook through the
  launcher in a throwaway git repository and checks what comes back on stdout.
  CI runs it on Linux, macOS and Windows, and also installs the plugin for real.
- **The gist is a copy of `templates/CLAUDE-lite.md`.** The landing page and the
  README link to it. When that file changes on `main`, update the gist to match.
  When its reference block changes, change `templates/CLAUDE-starter.md` too; the
  coherence check fails if the two differ.

---

The goal is not to build the biggest system.
The goal is to understand how coherence degrades in real workflows,
and which disciplines prevent it.

Restraint is part of the project.
