---
name: reply-format
description: "Sets how Claude Code replies to you, so every reply opens with where the work stands and what it needs from you. Asks two short questions, shows the rule it will add to your user instructions, and writes it only after you approve. Use when replies are long or bury the ask, when you run more than one agent and need to tell at a glance which one needs you, or when the user says shape my replies, status first, reply format, how Claude talks to me, /reply-format."
---

# Reply format

Adds a short reply rule to the user's own instructions, so every session in every repo reports back the same way. This is a personal standard. It does not go in a repo.

The goal: the user can read the first line of a reply and know where the work stands and whether the agent needs them.

## Workflow

```
- [ ] Step 1: Find the user instructions file and read it
- [ ] Step 2: Ask two questions
- [ ] Step 3: Show the rule and wait for a yes
- [ ] Step 4: Write it and say how to check it
```

### Step 1: Find the file

The user instructions file is `CLAUDE.md` in the Claude Code config folder. That folder is `$CLAUDE_CONFIG_DIR` when it is set, and `~/.claude` otherwise. Read the file if it exists. The user may see a permission prompt for the read, because the file is outside the repo. Tell them to approve it.

If the file already has a rule about how to reply, say so, quote it, and offer to adjust it. Do not add a second rule beside it.

### Step 2: Ask two questions

Ask both in one message. Give each a default so the user can answer "defaults".

1. **What should the first line tell you?** Default: one bold sentence that says where the work stands and anything the agent needs from you.
2. **What should follow it?** Default: three short groups, in this order, each left out when empty, with one-line bullets: what was done, what the agent needs from you, what is next.

When the user answers "defaults", write exactly the default rule shown in step 3.

### Step 3: Show the rule and wait

Write the rule in plain sentences, at most five lines, under a `## How to reply to me` heading. Place it at the top level of the file or under a general section, never under a heading about one project. Show it as the exact text that will be added, and where. Then stop and wait for a yes.

The default rule, when the user takes both defaults:

```markdown
## How to reply to me

- Start every reply with one bold sentence that says where the work stands and anything you need from me.
- After that, use `Done`, `Needs you` and `Next` groups, in that order. Leave out a group that is empty.
- Keep each bullet to one line.
```

### Step 4: Write it and say how to check it

After the yes, add the rule to the file (create the file if it is missing). Do not change any other line in it.

Then tell the user:

- The rule loads when a session starts, so their own sessions use it from the next one. This reply may already look like the rule, because you just wrote it.
- To check it, start a new session, ask for any small change, and read the first line of the reply.
- To remove it, delete those lines from the file.

## Rules

- Write nothing before the user says yes.
- Keep the rule about how to reply. Leave out project facts, coding standards and anything a teammate's agent would need. Those belong in the repo.
