# DevClarity Marketplace

A [Claude Code plugin marketplace](https://code.claude.com/docs/en/plugin-marketplaces) for DevClarity's plugins.

## Plugins

| Plugin | Description |
| :----- | :---------- |
| [`dc-specs`](./plugins/dc-specs) | Spec-driven development: six skills that take a ticket to an approved spec with acceptance criteria, build it the repo's way with evidence for each criterion, and verify the PR in a fresh session. Specs stay in Jira, Linear, Azure DevOps, GitHub Issues or markdown. |
| [`training`](./plugins/training) | Skills for building skills (finding what to write, designing new workflows, improving and evaluating what you have), plus `context-coverage`, which audits how well your agent context (CLAUDE.md, AGENTS.md, Copilot instructions, rules, skills) covers your code, and Playwright testing skills for API tests, E2E tests, and locators. |

### What's in `training`

| Skill | Does |
| :---- | :--- |
| `context-coverage` | Audits agent-context coverage across your repos — or across one monorepo, scoped to just the areas your team owns — and renders a self-contained HTML report: things worth checking, per-repo metrics, and a folder tree colored by whether a context file governs it. |
| `context-management` | Sorts the lines in your CLAUDE.md, rules, docs and skill files with five questions and moves each one to lint, a ticket, CLAUDE.md, a path-scoped rule, a doc, or nowhere, stopping for approval before it changes anything. |
| `finding-skill-opportunities` | Mines git history, existing automation and session transcripts for recurring procedures worth turning into a skill. |
| `skill-improver` | Reviews an existing skill for scope, description, structure and leanness. |
| `skill-eval-builder` | Scaffolds an `evals/` folder and scorecard for a skill. |
| `designing-ai-workflows` | Interviews you through the design of a new AI-enabled workflow, drafting a skeleton early and refining it phase by phase, then scaffolds the result as one or more skills plus a design-summary HTML with a visual flow map. |
| `configure-home-base` | Admin only: turns a paste of a team's MCP servers, plugins, marketplaces and connectors into the config for their Claude Code home base repo, and commits only the team config. |
| `api-playwright-testing` | Guides Playwright API tests from API discovery through a test plan, helpers and data factories, to passing tests, with a check-in at each step. |
| `e2e-testing` | Guides Playwright E2E tests from a test plan through data seeding and Page Object Models, to passing tests, with a check-in at each step. |
| `managing-locators` | Discovers stable locators for a feature, or repairs broken ones in failing tests, using live browser interaction. |

## Install

```shell
/plugin marketplace add devclarityai/devclarity-marketplace
/plugin install training@devclarity-marketplace
/plugin install dc-specs@devclarity-marketplace
```

Then run a skill by name, e.g.:

```shell
/training:context-coverage
```

Refresh later with `/plugin marketplace update`.

## Requirements & portability

- **macOS / Linux / WSL:** works out of the box.
- **Windows:** bundled **bash** scripts need **[Git for Windows](https://gitforwindows.org/)**
  so Claude Code can run them via Git Bash (not bare PowerShell/cmd). `.sh` files are
  pinned to LF line endings (see `.gitattributes`) so shebangs survive Windows clones.
- **Tooling varies:** some skills use bash + POSIX utilities; some use **Python 3** and
  the **`claude`** CLI. These scripts may not run on every setup — and that's fine: each
  skill is written to **fall back** to performing the same steps with whatever tools your
  environment provides, so a missing interpreter degrades gracefully rather than blocking.
- **dc-specs:** needs **Python 3.9+** and **git**, plus `gh`, `az`, or the Atlassian or Linear MCP server for your tracker. `spec-setup` checks each one and walks you through installing what's missing.
- **Playwright skills:** need **Node.js** and **Playwright** in the project under test.
  `e2e-testing` and `managing-locators` also need the **Playwright MCP** server. The API and
  E2E skills save project conventions to `.claude/testing/` in the project on first use.

## Develop

Test a plugin directly without installing:

```shell
claude --plugin-dir ./plugins/training
```

After editing plugin files, run `/reload-plugins` to pick up changes.

## Structure

```
devclarity-marketplace/
├── .claude-plugin/
│   └── marketplace.json     # marketplace catalog
├── .gitattributes           # LF line endings for *.sh (Windows safety)
├── LICENSE                  # MIT
└── plugins/
    ├── dc-specs/
    │   ├── .claude-plugin/plugin.json
    │   ├── hooks/, scripts/, skills/, references/, templates/, tests/
    └── training/
        ├── .claude-plugin/plugin.json
        └── skills/<skill>/{SKILL.md, scripts/, references/}
```

## License

[MIT](./LICENSE) © DevClarity
