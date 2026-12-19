# What Claude Code loads, and from where

A cloud session reads two places at start. Keep each file in one of them only.

## From the repo (versioned here)

| File | Purpose |
|---|---|
| `CLAUDE.md`, `AGENTS.md` | Project instructions |
| `.claude/settings.json` | Model and session env (`model`, `CLAUDE_CODE_*`) |
| `.mcp.json` | Project MCP servers (approved per session) |

## From the cloud computer (written by the environment setup script)

These exist once the setup script has run in a fresh container; check `~/.claude/logs/ecc-setup.log` for `done: ecc=ok`.

| Path | Purpose |
|---|---|
| `~/.claude/skills`, `agents`, `commands` | ECC v2.2.3 full profile |
| `~/.claude/rules/ecc/<language>/` | All rule packs. Not copied into the repo: ECC cannot install without them, so a repo copy would load twice |
| `~/.claude/scripts/hooks`, hooks in `~/.claude/settings.json` | Hook runtime. The registration embeds the `~/.claude` path, so it cannot live in the repo |
| `~/.claude/contexts`, `package-manager.json` | Aliases' contexts, pnpm |
| `/opt/ecc`, `ecc`, `ecc-memory-mcp`, `ecc-tui` | ECC source, CLIs, ecc2 binary and `~/.claude/ecc2.db` |
| `Sokkary-D/.ecc/memory/project` | Memory vault; git-ignored, lost with the container |

Environment variables (`ECC_HOOK_PROFILE`, `ECC_*`) are set on the cloud environment, not in either place.

## Web UIs

- ECC Control Pane: `node /opt/ecc/scripts/control-pane.js --no-open --read-only` (local server; empty until `ecc-tui start` creates sessions).
- Catalog dashboard: `python3 -I scripts/ecc-dashboard/build.py`, then serve `scripts/ecc-dashboard/`.
