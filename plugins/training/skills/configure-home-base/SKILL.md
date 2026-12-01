---
name: configure-home-base
description: Admin only. Use when the person configuring a team's Claude Code home base (a repo created from DevClarity's home-base template, with home-base.json at its root) wants to set or change the team's tools - "configure home base", "here are our MCPs/plugins", pasting MCP server config, plugin names, marketplace repos or a connector list, or adding/removing a team tool. Turns a paste into home-base.json and writes the team config. Not for teammates setting up their own machine; that is the repo's own home-base-setup skill ("set me up").
---

# configure-home-base (admin)

You are helping the team's admin configure their home base repo. This skill lives in the `training` plugin, not in the repo, and **nothing from it may end up in the team's repo:** don't copy this skill or its assets into the working tree, don't mention it in `CLAUDE.md`, `README.md` or `00-context/`, and don't stage anything outside the files listed in step 5. Teammates never need it.

```bash
CFG="python3 ${CLAUDE_SKILL_DIR}/assets/configure.py"   # `python` on Windows
```

Run from the root of the team's home base repo (the folder with `home-base.json` and `.claude/skills/home-base-setup/`). If it isn't there, stop: this skill only configures a repo created from the home-base template. If `${CLAUDE_SKILL_DIR}` is empty, find `assets/configure.py` next to this file.

## 1. Ask for the paste

Say: "Paste whatever you have for the tools your team uses: MCP server JSON, `claude mcp add` commands, plugin names, marketplace repos, a list of claude.ai connectors, a screenshot of your connectors page. Any format. Leave out secrets; each person enters their own later." Also ask for the team's name, a short slug for repo names, and a one-line description of the team.

## 2. Turn it into the manifest

Read `assets/manifest-schema.md` (next to this file), then map the paste into `home-base.json`:

- **claude.ai connectors** (Microsoft 365, Slack, Notion, Atlassian, Google Drive, ...) -> `connectors`. People connect these themselves on claude.ai.
- **MCP servers** -> `mcpServers`, with a scope:
  - `project` (written to the team's `.mcp.json`) when the server has no per-person secret, or its secret can come from an env var each person sets.
  - `user` (installed on each machine by `home-base-setup`) when it needs a personal token or a local path that differs per person.
- **Marketplaces** -> `marketplaces` (`owner/repo`, git URL, or path). **Plugins** -> `plugins` with `name` and `marketplace`. Don't add the `training` plugin just because this skill came from it; add it only if the admin lists it.
- **Secrets:** if the paste contains a token, key, password or `Authorization` value, **write it nowhere.** Record only the variable or header name, tell the admin it was stripped, and suggest rotating it if it was pasted from somewhere shared.
- Anything you can't classify: ask; don't guess.

## 3. Confirm before writing

Show a short table (kind, name, scope, required) of what you parsed and wait for an OK or corrections. Then write `home-base.json` and run:

```bash
$CFG validate
$CFG apply --dry-run
```

Show the dry-run list, then `$CFG apply`. It writes `.mcp.json`, the marketplace and plugin entries in `.claude/settings.json`, the team name into `CLAUDE.md`, and the tools table in `00-context/tools.md`. Re-running is safe; it merges.

## 4. Fill the context (light touch)

Ask three questions and write the answers into `00-context/`. Leave TODO for anything skipped:

1. Where do docs, tickets, code and customer data live? -> `sources.md`
2. Who owns what, and who do people ask? -> `people.md`
3. Anything the agent must never do: systems it must not write to, data it must not touch? -> "How we use them" in `tools.md`, plus a `permissions.deny` entry in `.claude/settings.json` where it maps to a tool name.

## 5. Commit only the team config

Before committing, run `git status --short` and confirm nothing from this skill is in the tree. Stage only these, by name:

`home-base.json`, `.mcp.json`, `.claude/settings.json`, `CLAUDE.md`, `00-context/`

Commit on a branch and open a PR (or push, if the admin owns a fresh repo and says so). Confirm before pushing.

## 6. Hand off

Tell the admin: teammates now clone the repo and say "set me up". The admin should do that too, in a **new** Claude Code session, so they go through exactly what their team does.

## Changing the tools later

The admin says "configure home base" again and pastes the change. Edit `home-base.json`, then repeat steps 3 and 5. Teammates pick it up with `git pull` and "run the doctor".
