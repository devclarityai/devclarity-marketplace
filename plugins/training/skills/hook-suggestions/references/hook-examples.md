# Hook examples

Both examples ran on Claude Code 2.1 in a Rails repo on macOS. Adapt the paths and the check command to the repo. Merge into an existing `hooks` object, do not replace it.

A hook command reads a JSON object on stdin. Exit code 2 blocks the action, and whatever the command wrote to stderr goes back to the agent as the reason.

## A guard on edits (PreToolUse)

Blocks the edit tools from changing `.env` files and database migrations. Needs `jq`.

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Edit|MultiEdit|Write|NotebookEdit",
        "hooks": [
          {
            "type": "command",
            "command": "f=$(jq -r '.tool_input.file_path // .tool_input.notebook_path // empty'); case \"$f\" in .env|.env.*|*/.env|*/.env.*) echo \"Blocked by repo hook: '$f' is a .env file and may contain secrets. Ask the user to edit it by hand.\" >&2; exit 2;; db/migrate/*|*/db/migrate/*) echo \"Blocked by repo hook: '$f' is a database migration. Ask the user first.\" >&2; exit 2;; esac; exit 0"
          }
        ]
      }
    ]
  }
}
```

What it does not catch: a shell command that writes the same file (`echo X >> .env`). It also blocks `.env.example`, which matches `.env.*`. Narrow the pattern if the repo edits that file often.

## A check before the agent finishes (Stop)

Runs the linter when the agent tries to stop. On failure it sends the output back so the agent keeps working. After two failed tries it lets the agent stop and shows a message. Replace `bin/rubocop` with the repo's own fast check.

```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "timeout": 120,
            "command": "sid=$(sed -n 's/.*\"session_id\" *: *\"\\([^\"]*\\)\".*/\\1/p'); f=\"${TMPDIR:-/tmp}/claude-stop-lint-${sid:-default}\"; cd \"$CLAUDE_PROJECT_DIR\" || exit 0; if out=$(bin/rubocop 2>&1); then rm -f \"$f\"; exit 0; fi; n=$(( $(cat \"$f\" 2>/dev/null || echo 0) + 1 )); if [ \"$n\" -gt 2 ]; then rm -f \"$f\"; echo '{\"systemMessage\":\"bin/rubocop still failing after 2 fix attempts; letting Claude stop.\"}'; exit 0; fi; echo \"$n\" > \"$f\"; printf 'bin/rubocop failed (attempt %s of 2). Fix these offenses before finishing:\\n%s\\n' \"$n\" \"$out\" >&2; exit 2"
          }
        ]
      }
    ]
  }
}
```

Things to know:

- It checks the whole repo. If the repo already fails the check, every finish is blocked twice. Scope the command to changed files (`git diff --name-only`) in that case.
- A passing check prints nothing, so the user will not see it run.
- The check's dependencies must be installed, or it fails every time.
