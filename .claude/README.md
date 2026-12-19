# What Claude Code loads, and from where

A cloud session reads two places at start. Keep each file in one of them only.

## From the repo (versioned here)

| File | Purpose |
|---|---|
| `CLAUDE.md`, `AGENTS.md` | Project instructions |
| `.claude/settings.json` | Model and session env (`model`, `CLAUDE_CODE_*`) |
| `.mcp.json` | Project MCP servers (approved per session) |
| `.claude/package-manager.json` | pnpm for ECC hooks and commands (overrides the global preference) |
| `memory/` | Session memory and the ECC vault (`memory/ecc/team` is versioned) |

## From the cloud computer (written by the environment setup script)

These exist once the setup script has run in a fresh container; check `~/.claude/logs/ecc-setup.log` for `done: ecc=ok`.

| Path | Purpose |
|---|---|
| `~/.claude/skills`, `agents`, `commands` | ECC v2.2.3 full profile |
| `~/.claude/rules/ecc/<language>/` | All rule packs. Not copied into the repo: ECC cannot install without them, so a repo copy would load twice |
| `~/.claude/scripts/hooks`, hooks in `~/.claude/settings.json` | Hook runtime. The registration embeds the `~/.claude` path, so it cannot live in the repo |
| `/opt/ecc`, `ecc`, `ecc-memory-mcp` | ECC source and CLIs |

Environment variables (`ECC_HOOK_PROFILE`, `ECC_MEMORY_PROJECT_ROOT`, other `ECC_*`) are set on the cloud
environment, not in either place.

## Web UIs

- Catalog dashboard: `python3 -I scripts/ecc-dashboard/build.py`, then serve `scripts/ecc-dashboard/`.
