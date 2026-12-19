# Decisions

Newest first. Format: `YYYY-MM-DD - decision - reason`

- 2026-12-19 - Keep ECC GateGuard on (ECC_HOOK_PROFILE=standard) - it costs one resend per destructive command but stops unreviewed deletes
- 2026-12-19 - Repo SessionStart hook (scripts/session_start) loads memory and setup status - the container is new each session; memory only helps if it is read automatically
- 2026-12-19 - Keep the full manual ECC install (install.sh --profile full --enable-hooks), not the ecc@ecc plugin - the plugin cannot ship rules and is untested in cloud sessions; the cloud is the only target
- 2026-12-19 - Pin ECC to release v2.2.3 (c05b2d6) - newest release; main has more skills but is unreleased
- 2026-12-19 - Drop ecc2/ecc-tui and the Control Pane from setup - alpha, ~4 min build, local-only web UI the owner cannot open
- 2026-12-19 - pnpm stays the package manager (.claude/package-manager.json) - pnpm, npm and bun are all on the image; the repo has no JS project, so this only sets what ECC suggests
- 2026-12-19 - Project MCP servers: ecc-memory-vault, sequential-thinking, magic, playwright, token-optimizer - context7 comes from the account connector, so the repo copy was a duplicate
- 2026-12-19 - ECC vault root is memory/ecc (ECC_MEMORY_PROJECT_ROOT) - team scope is versioned in git; project scope is git-ignored by ECC and lost with the container
