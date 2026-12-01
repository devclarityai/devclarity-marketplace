---
name: hook-suggestions
description: "Reads the repo you are in and suggests two or three Claude Code hooks that fit it, such as a guard on files the agent should not edit or a check that runs before the agent can finish. You pick one, it shows the exact change, and it writes the hook to your local settings only after you approve. Use when the user wants an agent to run longer without them, asks what hooks to add, wants a guard or a check the agent cannot skip, or says suggest hooks, add a hook, /hook-suggestions."
---

# Hook suggestions

A prompt can ask the agent to follow a rule. A hook enforces it. This skill finds the rules in this repo that are worth enforcing and sets up one of them.

Hooks go in `.claude/settings.local.json` in this repo, which is personal to the user. Do not write to the shared `.claude/settings.json` or the user's global settings. A hook the whole team should run is a team decision, so name it as a follow-up and leave it out of this run.

## Workflow

```
- [ ] Step 1: Read the repo
- [ ] Step 2: Suggest two or three hooks
- [ ] Step 3: Show the change for the one they pick, and wait for a yes
- [ ] Step 4: Write it, then say how to test and remove it
```

### Step 1: Read the repo

Look for what a hook could guard or check. Read, do not run anything slow.

- **Files the agent should not edit.** `.env` files, secrets and credentials, database migrations, generated code, lockfiles, vendored code, CI and deploy config.
- **Checks the repo already has.** The lint, format, type check and test commands, from the context files (`CLAUDE.md`, `AGENTS.md`), the package scripts, the Makefile and the CI config. Note how long each is likely to take.
- **Rules written down but not enforced.** Lines in the context files that say "never" or "always", which nothing checks today. A rule in the user's own instructions counts. Say which file each rule came from, the repo's or the user's own.
- **Hooks already present** in `.claude/settings.json` and `.claude/settings.local.json`. Do not suggest one that exists.
- **The platform.** Hook commands are shell commands. On Windows without Git Bash, write the command for PowerShell, or as a small script file the hook calls.

### Step 2: Suggest two or three hooks

Give each suggestion as one short block: what it does, the rule or risk in this repo it comes from (name the file), and what the user will see when it fires. Put the one you would pick first and say why.

Suggest from these two kinds. Offer at least one of each when the repo supports it.

- **A guard** (`PreToolUse`): blocks an edit to named paths and tells the agent why. Fast, and it cannot annoy anyone on a normal change.
- **A check before done** (`Stop`): runs a fast check when the agent tries to finish and sends a failure back so it keeps working. Only suggest a check that takes a few seconds. Cap it at two failed tries. If the repo already fails that check, scope it to the files the agent changed.

Then ask which one to set up. One hook per run.

### Step 3: Show the change and wait

Show the exact JSON that will be added to `.claude/settings.local.json`, merged with anything already in that file. Say what it does not catch (for example, a guard on the edit tools does not stop a shell command that writes the same file). Then stop and wait for a yes.

Working examples of both kinds are in [references/hook-examples.md](references/hook-examples.md). Start from them and adapt the paths and the command to this repo.

Before showing a command that depends on a tool (such as `jq`), check that the tool is installed. If it is missing, write the command without it.

### Step 4: Write it, then say how to test and remove it

After the yes, write the file. Claude Code asks for permission to write a settings file even when edits are otherwise auto-approved. Tell the user to approve it.

Check that `.claude/settings.local.json` is ignored by git. If it is not, say so. Do not edit `.gitignore` without asking.

Then tell the user:

- **To test it**, start a new session. For a guard, ask the agent to change a guarded file and check that it refuses and says why. For a check, break the check on purpose (for a linter, two spaces at the end of a line), ask for an unrelated small change, and watch the agent get sent back to fix it. A passing check shows nothing. Afterward, fix or revert the line you broke. A check before done runs in every session in this repo, so a leftover failure pulls the next session into fixing it first.
- **To remove it**, delete the hook's block from the file, or delete the file if the hook is all it holds.
- **What to bring to the team**, if this hook would help every agent on the repo.
- **To add another**, run `/training:hook-suggestions` again in a new session.

The file applies to this repo on this machine only. Do not say it reaches other repos.

## Rules

- Write nothing before the user says yes.
- One hook per run, in `.claude/settings.local.json` only. If the user asks for a second, finish this one and tell them to start a new run.
- A hook that takes more than a few seconds, or fails on code the agent did not touch, gets turned off. Suggest only hooks the user will keep.
