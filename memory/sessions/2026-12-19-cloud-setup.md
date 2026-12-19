# Session: 2026-12-19 - Cloud environment and ECC setup

## Goal

Make every new cloud session ready to work at full capacity: ECC installed by the setup script,
repo settings, MCP servers and memory loaded at start, without manual steps.

## Done

- Setup script rewritten: pinned ECC v2.2.3, each step skips what is in place, installs ECC
  dependencies so ecc-memory-mcp starts, verifies at the end (~7 s on a fresh container).
- Removed ecc2 / ecc-tui, the Control Pane, contexts and aliases from setup and docs.
- `.mcp.json` trimmed to 5 servers; ecc-memory-vault fixed (harness slug, exec bit, deps).
- ECC vault rooted at `memory/ecc` (`ECC_MEMORY_PROJECT_ROOT` on the environment).
- pnpm set from the repo (`.claude/package-manager.json`).
- SessionStart hook `scripts/session_start/session_start.py` briefs each session on setup status
  and memory; feature matrix in `.claude/README.md`.
- PR #5 merged; old branches deleted by the owner on GitHub.

## Decisions

- See `memory/decisions.md` (2026-12-19 entries).

## Learnings

- See `memory/learnings.md` (2026-12-19 entries).

## Still open

- First fresh session: confirm the briefing shows `Setup: ecc=ok` and that ecc-memory-vault connects.
- Merge PR #6 (setup, memory hook) so this memory reaches the next session.
- Start the real work: first brief in `briefs/`, generate its workflow.
