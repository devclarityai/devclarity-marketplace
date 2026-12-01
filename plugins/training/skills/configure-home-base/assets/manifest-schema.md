# home-base.json schema

```jsonc
{
  "org": {
    "name": "Acme Global Services",        // shown in CLAUDE.md
    "slug": "acme-gs",                      // lowercase, used in repo names
    "description": "One line on what this team does."
  },

  // claude.ai connectors. Each user connects them on claude.ai; no secrets here.
  // `name` must match how `claude mcp list` shows it, minus the "claude.ai " prefix.
  "connectors": [
    { "name": "Microsoft 365", "required": true, "notes": "Mail, calendar, SharePoint (read-only)" }
  ],

  "mcpServers": [
    // Remote server, no per-user secret -> project scope (goes in .mcp.json)
    { "name": "docs", "transport": "http", "url": "https://mcp.example.com/mcp", "scope": "project", "required": true, "notes": "" },

    // Remote server that needs a personal header -> user scope; the header NAME only
    { "name": "tickets", "transport": "http", "url": "https://tickets.example.com/mcp",
      "headers": ["Authorization"], "scope": "user", "required": false },

    // Local command with a token -> user scope; env var NAMES only
    { "name": "warehouse", "transport": "stdio", "command": "npx", "args": ["-y", "@example/warehouse-mcp"],
      "env": ["WAREHOUSE_TOKEN"], "scope": "user", "required": false }
  ],

  // Plugin marketplaces: GitHub owner/repo, a git URL, or a local path.
  "marketplaces": [
    { "name": "acme-plugins", "source": "acme/claude-plugins", "notes": "" }
  ],

  // Plugins: `marketplace` must be listed above (or be claude-plugins-official).
  "plugins": [
    { "name": "contract-tools", "marketplace": "acme-plugins", "required": true, "notes": "" }
  ]
}
```

## Rules

- `required` defaults to `true`. Optional items show as warnings in the doctor, not failures.
- `scope` defaults to `project`.
- `env` and `headers` are lists of **names**. A value (anything with `=` or `:`) fails validation.
- In `.mcp.json`, project-scope env vars and headers are written as `${NAME}`, so each user sets the value in their own environment. A header name maps to an env var by uppercasing and replacing non-alphanumerics with `_` (`Authorization` -> `${AUTHORIZATION}`, `X-Api-Key` -> `${X_API_KEY}`).

## Mapping common pastes

| Paste looks like | Becomes |
|---|---|
| `"mcpServers": { "x": { "type": "http", "url": "..." } }` (Claude Desktop / `.mcp.json`) | one `mcpServers` entry per key; `type` -> `transport` (`command` present and no `type` -> `stdio`) |
| `claude mcp add --transport http x https://...` | `{name: x, transport: http, url}`; `--scope user` in the command -> `scope: user` |
| `claude mcp add x -e KEY=abc -- npx pkg` | `{name: x, transport: stdio, command: npx, args: [pkg], env: [KEY]}` (value dropped) |
| `/plugin marketplace add owner/repo` | `marketplaces` entry; name = the repo's marketplace name (ask, or use the repo name) |
| `/plugin install foo@bar` | `plugins: {name: foo, marketplace: bar}` |
| A list or screenshot of claude.ai connectors | `connectors` entries |
