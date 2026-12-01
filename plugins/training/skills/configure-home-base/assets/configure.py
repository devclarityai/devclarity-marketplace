#!/usr/bin/env python3
"""configure.py - admin-only: write a home base's team config from home-base.json.

Part of the training plugin's configure-home-base skill (admin only). It runs
from the plugin and is never copied into the team's repo.

Run from inside the team's home base repo:
  validate              Check home-base.json (uses the repo's own validator).
  apply [--dry-run]     Write .mcp.json (project-scope servers), the marketplace and
                        plugin entries in .claude/settings.json, the org name into
                        CLAUDE.md, and the generated table in 00-context/tools.md.
                        Merges; never drops keys it did not write.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path

MANIFEST = "home-base.json"
REPO_SCRIPT = ".claude/skills/home-base-setup/scripts/home_base.py"
GEN_START = "<!-- home-base:generated:start -->"
GEN_END = "<!-- home-base:generated:end -->"


def find_root() -> Path:
    here = Path.cwd().resolve()
    for p in [here, *here.parents]:
        if (p / MANIFEST).is_file() and (p / REPO_SCRIPT).is_file():
            return p
    sys.exit("error: run this from inside the team's home base repo (no home-base.json with the home-base-setup skill found).")


def repo_module(root: Path):
    """Import the repo's own home_base.py so validation has one source of truth."""
    spec = importlib.util.spec_from_file_location("home_base", root / REPO_SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def write_json(path: Path, data, dry: bool, changes: list[str]):
    text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    old = path.read_text(encoding="utf-8") if path.exists() else None
    if old == text:
        return
    changes.append(f"{'would write' if dry else 'wrote'} {path.name if path.parent.name != '.claude' else '.claude/' + path.name}")
    if not dry:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def write_text(path: Path, text: str, root: Path, dry: bool, changes: list[str]):
    old = path.read_text(encoding="utf-8") if path.exists() else None
    if old == text:
        return
    changes.append(f"{'would write' if dry else 'wrote'} {path.relative_to(root).as_posix()}")
    if not dry:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


# ---------------------------------------------------------------- apply

def mcp_entry(s: dict) -> dict:
    t = s["transport"]
    if t in ("http", "sse"):
        e = {"type": t, "url": s["url"]}
        if s.get("headers"):
            # Header values come from each user's environment: ${NAME}.
            e["headers"] = {h: "${" + env_name(h) + "}" for h in s["headers"]}
        return e
    e = {"type": "stdio", "command": s["command"], "args": list(s.get("args", []))}
    if s.get("env"):
        e["env"] = {k: "${" + k + "}" for k in s["env"]}
    return e


def env_name(header: str) -> str:
    return re.sub(r"[^A-Z0-9]+", "_", header.upper()).strip("_")


def marketplace_source(src: str) -> dict:
    if re.match(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$", src):
        return {"source": "github", "repo": src}
    if src.startswith(("http://", "https://", "git@")):
        return {"source": "git", "url": src}
    return {"source": "directory", "path": src}


def tools_block(m: dict) -> str:
    rows = ["| Kind | Name | Scope | Required | What it's for |", "|---|---|---|---|---|"]
    for c in m.get("connectors", []):
        rows.append(f"| claude.ai connector | {c['name']} | user | {yn(c)} | {c.get('notes', '')} |")
    for s in m.get("mcpServers", []):
        rows.append(f"| MCP server ({s['transport']}) | `{s['name']}` | {s.get('scope', 'project')} | {yn(s)} | {s.get('notes', '')} |")
    for mk in m.get("marketplaces", []):
        rows.append(f"| Plugin marketplace | `{mk['name']}` ({mk['source']}) | user | yes | {mk.get('notes', '')} |")
    for p in m.get("plugins", []):
        rows.append(f"| Plugin | `{p['name']}@{p['marketplace']}` | user | {yn(p)} | {p.get('notes', '')} |")
    if len(rows) == 2:
        rows.append("| - | nothing configured yet | - | - | run the home-base-setup skill |")
    return "\n".join([GEN_START, "", *rows, "", GEN_END])


def yn(x: dict) -> str:
    return "yes" if x.get("required", True) else "optional"


def apply(root: Path, m: dict, dry: bool) -> list[str]:
    changes: list[str] = []

    # .mcp.json - project-scope servers only. Keep servers we did not write.
    mcp_path = root / ".mcp.json"
    mcp = load_json(mcp_path, {"mcpServers": {}})
    servers = mcp.setdefault("mcpServers", {})
    for s in m.get("mcpServers", []):
        if s.get("scope", "project") == "project":
            servers[s["name"]] = mcp_entry(s)
    write_json(mcp_path, mcp, dry, changes)

    # .claude/settings.json - marketplaces and enabled plugins. Merge.
    set_path = root / ".claude" / "settings.json"
    st = load_json(set_path, {})
    if m.get("marketplaces"):
        km = st.setdefault("extraKnownMarketplaces", {})
        for mk in m["marketplaces"]:
            km[mk["name"]] = {"source": marketplace_source(mk["source"])}
    if m.get("plugins"):
        ep = st.setdefault("enabledPlugins", {})
        for p in m["plugins"]:
            ep[f"{p['name']}@{p['marketplace']}"] = True
    write_json(set_path, st, dry, changes)

    # CLAUDE.md placeholders.
    org = m["org"]
    cm = root / "CLAUDE.md"
    if cm.exists():
        text = cm.read_text(encoding="utf-8")
        new = (text.replace("{{ORG_NAME}}", org["name"])
                   .replace("{{ORG_SLUG}}", org["slug"])
                   .replace("{{ORG_DESCRIPTION}}", org.get("description", "")))
        write_text(cm, new, root, dry, changes)

    # 00-context/tools.md generated block.
    tp = root / "00-context" / "tools.md"
    text = tp.read_text(encoding="utf-8") if tp.exists() else "# Tools\n\n" + GEN_START + "\n" + GEN_END + "\n"
    block = tools_block(m)
    if GEN_START in text and GEN_END in text:
        text = re.sub(re.escape(GEN_START) + r".*?" + re.escape(GEN_END), lambda _: block, text, flags=re.S)
    else:
        text = text.rstrip() + "\n\n" + block + "\n"
    write_text(tp, text, root, dry, changes)
    return changes




def load_json(path: Path, default=None):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        sys.exit(f"error: {path} is not valid JSON: {e}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate")
    a = sub.add_parser("apply"); a.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    root = find_root()
    hb = repo_module(root)
    m = load_json(root / MANIFEST, {})
    errs = hb.validate(m)
    if args.cmd == "validate" or errs:
        print("\n".join(f"- {e}" for e in errs) if errs else "home-base.json is valid")
        return 1 if errs else 0
    ch = apply(root, m, args.dry_run)
    print("\n".join(ch) if ch else "nothing to change")
    return 0


if __name__ == "__main__":
    sys.exit(main())
