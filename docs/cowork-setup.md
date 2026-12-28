# Using Nexus in Cowork

Cowork is the desktop app. You can run Nexus there instead of, or alongside, the terminal. This is the single source for the desktop story: what is known about installing there, what the commands look like once installed, and how to refresh a stale plugin. The desktop route has not been verified end to end; the sections below say which parts are known.

> Why this matters: running the discipline layer on top of Cowork is the point. Nexus is a harness that sits on Anthropic's own infrastructure rather than beside it. The terminal is the primary home today, but the desktop app is where an operator with no command line can still get the same rituals.

---

## What changes in the desktop app

Two things are different from the terminal:

- **Cowork loads plugin commands, not loose command files.** The `done.md`, `status.md`, and `idea.md` files copied into a project's `.claude/commands/` folder are invisible in Cowork. To get the commands in the desktop app, you install the Nexus plugin.
- **Commands appear namespaced.** Once the plugin is installed, the commands show up as `nexus:done`, `nexus:status`, `nexus:idea`, and `nexus:failure`, not as bare `/done`. They hit the same root structure (the root `failure-log.md`, the `KB/` folders) as the terminal commands do.

One thing that does not work in the desktop app:

- **`/plugin` is CLI-only.** The `/plugin` command (and `/plugin marketplace add`, `/plugin install`) works in the terminal. It does **not** work in the desktop Chat, Cowork, or Code tabs. In the desktop app, plugins are managed through the Customize panel, not by typing `/plugin`.

---

## Installing for the desktop app

**Not verified yet.** Nobody has walked a desktop install of this plugin end to end on a clean machine, so there are no click-by-click steps here. What is known:

- The desktop plugin directory searches the "Anthropic & Partners" catalogue and the marketplaces you have already added under "Personal". A search there for `crowcreation/nexus` found nothing, so this marketplace cannot be added from the desktop app alone today.
- The route to try is therefore one terminal step first, in the Claude Code CLI:
  ```
  /plugin marketplace add https://github.com/crowcreation/nexus
  /plugin install nexus@nexus
  ```
  then open the desktop app, point Cowork at your Nexus folder (the one with the root `failure-log.md` and the `KB/` folders), type `/` and look for `nexus:done`.
- If you have no terminal at all, there is no confirmed route yet. [Getting Started](../GETTING-STARTED.md) is the terminal route.

If you try the desktop route, please [say how it went](https://github.com/crowcreation/nexus/discussions), whether it worked or not.

### Refreshing a stale plugin

Desktop plugins do not auto-update, and the install can go stale or grey out. If a command stops appearing or looks greyed in Customize, **remove the plugin and re-add it** in the Customize panel. A reinstall picks up the latest version.

---

## The maintainer's own setup (the cockpit)

This is the maintainer's setup, useful as a worked example. Cowork runs as a desktop cockpit on top of a Nexus that is already CLI-primary:

- Point Cowork at the folder that holds the live Nexus (the repository root).
- The same namespaced commands (`nexus:done`, `nexus:status`, `nexus:idea`, `nexus:failure`) are available in the desktop app.
- This gives one place to demo the plugin live to a new operator, the desktop view over a working Nexus, which pairs with the kickoff cockpit walkthrough.

The terminal stays primary; the desktop app is a window onto the same files, not a separate state.

---

## Quick reference

| Question | Answer |
|---|---|
| How do I install in the desktop app? | Not verified yet. Install once from the CLI (`/plugin marketplace add https://github.com/crowcreation/nexus`, then `/plugin install nexus@nexus`), then open your Nexus folder in the desktop app. |
| Why don't my `/done` files show up? | Cowork loads plugin commands, not loose `.claude/commands/` files. Install the plugin. |
| What are the commands called? | Namespaced: `nexus:done`, `nexus:status`, `nexus:idea`, `nexus:failure`. |
| Does `/plugin` work in Cowork? | No. `/plugin` is CLI-only. Use the Customize panel in the desktop app. |
| The plugin looks greyed or stale. | Remove it and re-add it in the Customize panel. |
