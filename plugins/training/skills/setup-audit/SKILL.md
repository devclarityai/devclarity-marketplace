---
name: setup-audit
description: "Audits your personal Claude Code setup (user instructions, personal skills, commands, agents and hooks, plus untracked context files in this repo) and sorts each item into personal preference or something every teammate's agent on this repo would need. Drafts the change that would move the second kind into the repo. Changes nothing. Use when the user asks what belongs in the repo, wants to share their setup with the team, asks why their agent does better than a teammate's, or says audit my setup, what should the team have, /setup-audit."
---

# Setup audit

Over time a person builds up context, skills and hooks on their own machine. Some of it is personal preference. Some of it is knowledge about the repo that every teammate's agent needs and never sees. This skill finds the second kind.

It reads and reports. It changes nothing.

## Workflow

```
- [ ] Step 1: List what the personal setup holds
- [ ] Step 2: Sort each item
- [ ] Step 3: Report, with a draft for what should move
```

### Step 1: List what the personal setup holds

The Claude Code config folder is `$CLAUDE_CONFIG_DIR` when it is set, and `~/.claude` otherwise. Read these, and skip what does not exist:

- `CLAUDE.md` in the config folder, and any file it imports
- `skills/`, `commands/` and `agents/` in the config folder (read each item's description, not every file)
- the `hooks` block in the config folder's `settings.json`
- in this repo: `CLAUDE.local.md`, `.claude/settings.local.json`, and any untracked or gitignored context file, skill or rule

The user will see permission prompts for reads outside the repo. Tell them to approve those reads. If a read is refused, say which items you could not see. Do not guess their contents.

Leave out plugins installed from a marketplace. The team can already install those.

### Step 2: Sort each item

Ask one question of each item. Would a teammate's agent, working in this repo, do worse without it?

| Answer | Kind | What happens to it |
|---|---|---|
| No. It is about how I like to work. | **Personal** | Stays where it is. Reply format, tone, editor and shell habits. |
| Yes. It is a fact or a step about this repo. | **Team** | Draft a move into the repo. Commands, conventions, paths, review rules, a skill for a task the team repeats. |
| Yes, and it is true of every repo here. | **Company** | Name it as a candidate for a shared plugin or org-wide standard. Do not draft it. |
| It repeats what the repo already says. | **Duplicate** | Say so. The repo copy wins. |

A long item can hold both kinds. Split it by line.

### Step 3: Report

Keep the report short enough to read in two minutes.

1. One line of totals: how many items, and how many of each kind. The counts must add up, and the table must have one row for each Team and Company item counted.
2. A table of the **Team** and **Company** items only: the item, where it lives today, where it should live in the repo (`CLAUDE.md`, a nested context file, `.claude/skills/`, `.claude/settings.json` for a hook), and one line on why.
3. For the single most useful **Team** item, the draft change: the exact text that would go in the repo, ready for a PR. Prefer a line for a context file over a hook, and keep the draft under 15 lines. If it is a hook, show only the new block.
4. One line naming anything you could not read.

Do not list the personal items one by one. Give the count.

End by asking which item the user wants to bring to their team. Do not make the change in this run, and do not offer to make it or to open a branch. Moving something into a shared repo is a separate change the team reviews.

## Rules

- Read only. No edits, no commits, no moves.
- Do not copy secrets, tokens or personal details into the report or a draft. If a personal file holds one, say that it does and leave the value out.
