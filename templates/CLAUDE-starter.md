<!-- ╔══════════════════════════════════════════════════════════════╗
     ║  OPERATIONAL DISCIPLINE (Nexus CLAUDE-lite)                 ║
     ║  Source: https://gist.github.com/crowcreation/1809ad9f1fdd  ║
     ║  Installed: YYYY-MM-DD                                      ║
     ║  Version: 1.0                                               ║
     ╚══════════════════════════════════════════════════════════════╝ -->

## Operational Discipline

<!-- Failure log: ./failure-log.md | Weekly review: count by root cause -->
<!-- Full guide: https://github.com/crowcreation/nexus -->

### Session Pre-flight
Before ANY work: (1) check current context via git status — not what
you remember, what's true now; (2) check what changed since last
session; (3) verify previous assumptions still hold. (4) If
failure-log.md has PROPOSED rules and the last weekly review is 7+
days old, mention it briefly: "You have N proposed rules pending
review. When you have a moment, paste this into a new session:
`Read failure-log.md and run a weekly review — summarise patterns,
assess proposed rules, recommend which to promote to CLAUDE.md.`"
Do not start the review in this session — just flag it and move on.

### Live-State Check
Before any action depending on external state, query the source now.
Not from cache, not from docs, not from yesterday. When two sources
disagree, the live source wins.

### Failure Log
Append to failure-log.md when something goes wrong. Format: what
happened, root cause, count. Categories are optional — an opt-in
shorthand once failures recur, not a day-one cost: SS (State
Staleness), CF (Context Fragmentation), ID (Instruction Decay),
DF (Discovery Failure), CO (Coordination Failure), FL (Feedback
Loss), UN (Uncategorised). Severity: CONTAINED or EXTERNAL. Don't
filter. Just record.

### Three-Occurrence Rule
Same root cause three times = system bug, not user error. Draft a
proposed rule in the failure log entry (not in this file). The
operator reviews and promotes rules during weekly review.

### Session Close
When the session is ending, scan for friction: wasted effort, stale
assumptions, repeated work, confused context, misunderstood intent,
or anything that felt harder than it should have been. If anything
went wrong, append to failure-log.md. If nothing went wrong, don't
write anything. Ask nothing at close: save and decide housekeeping
yourself, leave rules as PROPOSED for the weekly review, and finish
with one line saying what was saved.

<!-- ── end operational discipline ── -->
