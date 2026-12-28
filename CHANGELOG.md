# Changelog

All notable changes to the Nexus plugin are recorded here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and
the plugin aims to follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).
The version here matches `.claude-plugin/plugin.json` and
`.claude-plugin/marketplace.json`. Every command, hook, or structure change bumps
the version and adds an entry below.

## [0.11.0] - 2026-12-28

Makes what the plugin promises true. An outside read of the repo found that the
branch warning never reached anyone, that the hooks could not start on Windows,
and that `/nexus-init` seeded a `CLAUDE.md` that opened with paste instructions.
The plugin section is marked experimental until a live session has been run
with this version.

### Fixed

- **Branch check**: the warning was printed to stderr with exit 0, which Claude
  never reads. `hooks/branch_verify.py` now prints JSON on stdout, so the
  warning reaches Claude (`additionalContext`) and the operator
  (`systemMessage`). It still never blocks a commit. It also fires when the
  commit goes through the PowerShell tool. It matches `git commit` run as a
  command (including `git -C <dir> commit`), not the words inside another
  command, and passes only the first line of the expected-branch file, trimmed
  and capped, to the model. A branch switched in the same command line as the
  commit is not caught.
- **Hook timeouts** were written as 10000 and 5000, which Claude Code reads as
  seconds. They are now 10.
- **Hook launcher**: `hooks/hooks.json` called `python3`, which Windows does
  not have under that name. Hooks now start through `hooks/run-hook.sh`, which
  finds `python3`, `python` or `py -3` and runs under Git Bash on Windows. With
  no Python the hooks stay off and the session is told once at start.
  `.gitattributes` keeps the launcher's line endings as LF.
- **`/nexus-init`** seeds `CLAUDE.md` from the new
  `templates/CLAUDE-starter.md` (the rules block only) at a real path under
  `${CLAUDE_PLUGIN_ROOT}`, and no longer from `templates/CLAUDE-lite.md`, whose
  first screen is instructions for a person.

### Changed

- README and Getting Started: the branch check is described as what it is
  (opt-in, flags a commit after it lands, never blocks); Python and the GitHub
  CLI are listed as prerequisites; the claim that everything works the same on
  every platform is replaced by what has been tested; "three ways in" and the
  list of what the plugin gives now count correctly; the plugin is optional
  automation on top of the discipline in every place that describes it.
- `setup-prompt.md` gives the steps for putting the command files in by hand,
  and says to skip them when the plugin is installed.
- `docs/cowork-setup.md`: the unverified click-by-click desktop steps are
  replaced by what is known and what is not. The manifests no longer say the
  plugin works in the desktop app.
- `ROADMAP.md` lists `CLAUDE.md` among what `/nexus-init` creates. Two dead
  links to the README's plugin section are repaired.

### Added

- `scripts/test_hooks.py` runs each hook through the launcher in a throwaway
  git repository and checks its output. A new CI workflow runs it on Linux,
  macOS and Windows, then installs the plugin for real with the Claude Code
  CLI and runs the same test against the installed copy.
- The coherence check now also asserts one version across both manifests and
  the changelog, and that the starter `CLAUDE.md` matches the reference block.

## [0.10.1] - 2026-09-29

The paste layer now says what `/done` does: session close asks nothing.

### Changed

- `templates/CLAUDE-lite.md`: both Session Close sections now say to ask
  nothing at close. Save notes and make housekeeping calls without asking,
  leave three-occurrence rules as PROPOSED for the weekly review, and finish with
  one line. An operator's own Claude had grown its close into a four-question
  decision round, which the old wording did not forbid.
- `setup-prompt.md` and `learn/03`: `/done` "captures" and "updates" rather than
  "offers to".

## [0.10.0] - 2026-09-29

`/done` becomes ambient: it captures in the background and asks nothing. Field
report from a dev-session user: session close asked four questions at once
(approve a rule, fix a tag, save two notes) and pulled them out of flow.

### Changed

- `/done` writes the daily note, failure log, project state, knowledge notes and
  `universe.md` nudges without offering or asking. Housekeeping calls (which tag
  spelling to use) are the AI's to make. Output is one line.
- A three-occurrence rule is no longer put to the operator at session close. It
  is appended to the failure log as `**Status:** PROPOSED`, matching what
  CLAUDE-lite already said ("rules stay as proposals until the weekly review").
  `/done` never writes to `CLAUDE.md`.
- `/status` collects PROPOSED rules and lists each under **Rules waiting** with
  a promote / refine / drop recommendation and a reason. The operator answers
  yes or no in review mode, not mid-build.

## [0.9.0] - 2026-06-21

`/nexus-init` hardening from the cold third-party walkthrough: a location guard
and a simpler branch-verification prompt.

### Changed

- `/nexus-init` pre-flight now sanity-checks the location and warns before
  scaffolding into a directory that looks like a parent/container of other
  projects (catches the common "forgot to `cd` into the new folder" mistake).
- `/nexus-init` branch-verification step now recommends Skip on a fresh setup and
  explains it in one line, instead of presenting a master-vs-main menu on day one.

## [0.8.0] - 2026-06-20

`/nexus-init` now seeds a `CLAUDE.md` of operating rules, so the quick scaffold
path is no longer rule-less. Getting Started spells out the three onboarding paths.

### Changed

- `/nexus-init` also creates a `CLAUDE.md` (from `templates/CLAUDE-lite.md`) when
  absent, alongside the failure log, KB skeleton, and hygiene files. The quick path
  now includes the operating rules; the setup-prompt remains the guided path that
  additionally seeds your goal and `universe.md`.
- `GETTING-STARTED.md` clarifies the three ways in: CLAUDE-lite paste (no install),
  plugin + `/nexus-init` (quick), plugin + setup-prompt (guided).

## [0.7.0] - 2026-06-20

Phase B: mechanical sync so the plugin cannot silently drift from its own source
again — on the plugin-to-repo axis and the plugin-to-user axis.

### Added

- `nexus.structure.json` — single machine-readable source of structural truth
  (failure-log path, session-state dir, universe path, PARA folders, frontmatter
  fields, command set, optional drift vocabulary), narrated by a thin
  `STRUCTURE.md`.
- `scripts/check_plugin_coherence.py` — zero-dependency coherence check that
  asserts every consumer agrees with `nexus.structure.json`: no stale state paths
  under an old `.nexus` directory, one failure-log path everywhere, the command
  set matching, and the drift vocabulary consistent wherever it appears.
- `.pre-commit-config.yaml` and `.github/workflows/coherence.yml` — run the
  coherence check on commit and in CI.
- `CHANGELOG.md` (this file) and a contributing rule: every command, hook, or
  structure change bumps the version and adds a changelog entry.
- `docs/updating.md` — how to keep an installed plugin current (CLI update versus
  desktop Customize panel; remove-and-re-add when greyed), linked from the README.
- Offline staleness surface: `session_preflight.py` prints the installed plugin
  version (read from the plugin manifest). No network call.

### Changed

- Drift categories are now consistently an **optional, emergent vocabulary**,
  never imposed on a day-one log. The seed template (`templates/failure-log.md`)
  is category-free; `/nexus-init` now seeds the same category-free log the setup
  prompt does; the seven codes remain only as an opt-in reference in the
  failure-logging skill, CLAUDE-lite, and `/failure`. This resolves the earlier
  inconsistency where a `/nexus-init` repo got a categorised log and a
  setup-prompt repo got a category-free one.

## [0.6.0] - 2026-06-20

Phase A: reconcile the plugin onto the KB-root state model, so install, scaffold,
and the session ritual all operate on one structure.

### Changed

- `/failure`, `/field-report`, and the three hooks now read and write the root
  `failure-log.md` and `.claude/session-state/`, replacing the old `.nexus`
  directory model. `/failure` is format-tolerant — it matches the log shape
  already in use rather than imposing one.
- `/nexus-init` repurposed to scaffold the KB-root foundations (root
  `failure-log.md`, the `KB/` PARA skeleton, day-one hygiene files), idempotently.
- README, ROADMAP, manifests, and `templates/universe.md` updated to the
  reconciled command set and KB-root framing.

### Removed

- `/nexus-onboard` — the one-shot universe-mapping interview. Universe mapping is
  now seeded by the setup prompt and kept living by `/done` and the weekly review.
- `templates/config.json` — dead under the KB-root model (nothing read it).

### Added

- `docs/cowork-setup.md` — the single desktop story (no-terminal install via the
  Customize panel, namespaced `nexus:` commands, refreshing a stale plugin).
