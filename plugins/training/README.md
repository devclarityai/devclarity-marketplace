# Training Plugin

DevClarity training skills and tooling for Claude Code.

## Skills

| Skill | Use when |
| :---- | :------- |
| [`context-coverage`](./skills/context-coverage) | Auditing how well agent context covers the code — across a folder of clones, a whole GitHub org, or one monorepo scoped to a single team's area. Renders a self-contained HTML report of things worth checking, per-repo metrics, and a folder tree colored by context coverage. `/training:context-coverage` |
| [`context-management`](./skills/context-management) | Sorting the lines in CLAUDE.md, rules, docs or skill files with five questions (lint or CI, a ticket, every session, some files, some tasks) and moving each to where it belongs, with an approval stop before anything changes. `/training:context-management` |
| [`finding-skill-opportunities`](./skills/finding-skill-opportunities) | Auditing a codebase to decide what skills to write — mines git history and existing automation for recurring, multi-step procedures worth capturing. `/training:finding-skill-opportunities` |
| [`skill-improver`](./skills/skill-improver) | Reviewing or improving an existing skill — checks name/scope, description, structure, and leanness, and surfaces concrete references/scripts/determinism opportunities. `/training:skill-improver` |
| [`skill-eval-builder`](./skills/skill-eval-builder) | Setting up evals for a skill — scaffolds an `evals/` folder + scorecard measuring whether it fires, output is valid, is in time budget, or (optional) whether its classification gate labels inputs correctly. `/training:skill-eval-builder` |
| [`reply-format`](./skills/reply-format) | Shaping how Claude Code replies to you, so every reply opens with where the work stands and what it needs from you. Asks two questions, shows the rule, and adds it to your user instructions after you approve. `/training:reply-format` |
| [`hook-suggestions`](./skills/hook-suggestions) | Deciding which hooks fit the repo you are in. Reads the repo, suggests two or three (a guard on files, a check before the agent finishes), and sets up the one you pick in your local settings after you approve. `/training:hook-suggestions` |
| [`setup-audit`](./skills/setup-audit) | Finding what in your personal setup the whole team needs. Sorts your user instructions, personal skills, commands, agents and hooks into personal, team or company, and drafts the move for the most useful team item. Changes nothing. `/training:setup-audit` |
| [`designing-ai-workflows`](./skills/designing-ai-workflows) | Designing a new AI-enabled workflow or skill for a task type (integrations, modernization, maintenance, testing, and so on). Interviews you through context, structure, alignment, verification, and feedback, then scaffolds the skill(s) and a living design-summary HTML with a visual flow map. `/training:designing-ai-workflows` |
| [`configure-home-base`](./skills/configure-home-base) | Admin only: configuring a team's Claude Code home base (a repo made from DevClarity's home-base template). Turns a paste of the team's MCP servers, plugins, marketplaces and connectors into `home-base.json` and the team config, then commits only those files. Nothing from the skill goes into the team's repo. `/training:configure-home-base` |
| [`api-playwright-testing`](./skills/api-playwright-testing) | Writing Playwright API tests for an endpoint or resource — explores the API, drafts a test plan, builds helpers and data factories, then writes and runs the tests, with a check-in at each step. `/training:api-playwright-testing` |
| [`e2e-testing`](./skills/e2e-testing) | Writing Playwright E2E tests for a feature or workflow — drafts a test plan, seeds test data, builds Page Object Models, then writes and runs the tests, with a check-in at each step. `/training:e2e-testing` |
| [`managing-locators`](./skills/managing-locators) | Finding stable locators for a feature (explore mode) or repairing broken locators in failing tests (fix mode), verified in a live browser with Playwright MCP. `/training:managing-locators` |

## Requirements & portability

Most skills here run bundled **bash** scripts (`git`/`awk`/`sed`/`grep`/`find`);
`context-coverage` runs **Python 3** scripts (standard library only — no install; it needs
`git` for local scans and an authenticated `gh` CLI for org scans), and `skill-eval-builder`
runs **Python 3** scripts and calls the **`claude`** CLI. On
**Windows**, install [Git for Windows](https://gitforwindows.org/) so Claude Code can
run the bash scripts via Git Bash (they won't run under bare PowerShell/cmd). macOS,
Linux, and WSL work as-is.

The Playwright skills (`api-playwright-testing`, `e2e-testing`, `managing-locators`)
need **Node.js** and **Playwright** in the project under test. `e2e-testing` and
`managing-locators` also need the **Playwright MCP** server. On first use, `api-playwright-testing`
and `e2e-testing` run a short setup Q&A and save the project's conventions to
`.claude/testing/` in the project, so the team can commit them with the tests. The skills never
ask for or handle credentials: the user signs in in the Playwright MCP browser, and test code
reads credentials from environment variables.

**These scripts may not run on every machine — and that's OK.** They only automate
ordinary commands, and each skill is written to fall back to doing the same steps with
whatever tools your environment provides. A missing interpreter degrades gracefully
instead of blocking the task.

## Adding a skill

Each skill is a folder under `skills/` containing a `SKILL.md` file. The folder
name becomes the skill name, namespaced under the plugin (e.g. a `hello/` folder
is invoked as `/training:hello`).

```
skills/
└── my-skill/
    ├── SKILL.md      # metadata + instructions
    └── scripts/      # optional: deterministic helper scripts
```

A minimal `SKILL.md`:

```markdown
---
description: One-line summary so Claude knows when to use this skill.
---

Instructions for the skill go here.
```

After adding or editing a skill, run `/reload-plugins` to load it.
