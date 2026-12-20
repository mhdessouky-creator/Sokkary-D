# Session: 2026-12-20 - pnpm in the setup script, ECC settings snapshot

## Goal

Make the setup script set pnpm on the computer, and keep a copy of the ECC-written Claude
settings and hooks in the repo's `.claude` folder.

## Done

- Setup script step 3b: `setup-package-manager.js --global pnpm` (skips when already pnpm).
  Saved on the `sokkar-n` environment; tested twice in an empty HOME (run 1 `ok: package-manager`,
  run 2 `skip`, both `done: ecc=ok`, 293/68/94).
- `scripts/ecc_snapshot/snapshot.py` (+ 19 tests, 96% coverage; reviewed by code, python and security reviewers): copies `~/.claude/settings.json`
  to `.claude/ecc-snapshot/user-settings.json`, writes `hooks.md` (readable hook table), `--check`
  for drift, `--as` to rewrite the embedded config dir; refuses non-ECC keys (secrets), symlinked outputs and non-pinned installs (`--force` overrides).
- `.claude/ecc-snapshot/`: generated from a fresh pinned install (v2.2.3, 24 hooks), plus
  `setup-script.sh` (copy of the environment script).
- `.claude/settings.json`: deny `sudo`, `chmod 777`, `ssh`.
- `CLAUDE.md`, `.claude/README.md`: package manager in two places, snapshot section, project checks.
- `.mcp.json`: reviewed with ECC `mcp-dependency-review` (4 unpinned npx servers); kept
  ecc-memory-vault and playwright, pinned `@playwright/mcp@0.0.88` (Microsoft, the version that
  ran in this session; `--help` checked).

## Decisions

- MCP servers: ecc-memory-vault and playwright only; sequential-thinking, magic, token-optimizer removed.

- pnpm set in both places (repo file and global file); Claude Code reads neither, ECC reads both.
- Snapshot is reference only, not registered as live hooks.
- Deny rules for sudo, chmod 777, ssh.

## Learnings

- This container's `~/.claude` is from ECC main, not v2.2.3; compare only against a pinned install.
- ECC hook commands embed the config dir in base64; a copy from another HOME must rewrite it.

## Still open

- First fresh session: confirm `Setup: ecc=ok`, `ok: package-manager` in the setup log, and `snapshot.py --check` up to date.
- Start the real work: first brief in `briefs/`, generate its workflow.
