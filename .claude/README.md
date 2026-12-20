# What Claude Code loads, and from where

Each cloud session is a new computer. Three sources build it, in this order:

1. **Environment** (`sokkar-n`, saved on claude.ai): network, `ECC_*` variables, the setup script.
2. **Setup script** (runs as root before Claude starts): installs ECC into the computer.
3. **Repo checkout** (read by Claude Code at session start): instructions, settings, MCP, hooks, memory.

Rule: a file is loaded from one place only. Anything that must survive the container is in the repo.
The one exception is `.claude/ecc-snapshot/`: a reference copy of what the setup script writes,
kept in git for history and review. Claude Code does not load it.

Cells marked (env) depend on the environment or its setup script, which live on claude.ai, not in git.

## Feature matrix

| Feature | Comes from | Loaded how | Needs to work | Survives the container? |
|---|---|---|---|---|
| Project instructions | `CLAUDE.md` (imports `AGENTS.md`) | Read at start | Nothing | Yes (git) |
| Model, effort, subagent model | `.claude/settings.json` | Read at start | Nothing | Yes |
| Memory briefing | `scripts/session_start/session_start.py`, registered in `.claude/settings.json` | SessionStart hook prints setup status, decisions, learnings, open items | `python3` (env image) | Yes |
| Session memory | `memory/` (decisions, learnings, sessions) | Briefing above; full files on demand | A session log and a merged PR | Only after the PR is merged to main |
| ECC vault (MCP) | `.mcp.json` `ecc-memory-vault` + `ECC_MEMORY_PROJECT_ROOT=memory/ecc` (env) | MCP server at start | Script steps deps, cli, memory-mcp-exec (env) | `team` scope yes (git); `project` scope no |
| Skills, agents, commands | Setup script, `~/.claude` | Discovered at start | Script step install | No; reinstalled each container |
| Rules (all languages) | Setup script, `~/.claude/rules/ecc` | Loaded by path | Script step install | No; reinstalled |
| ECC hooks (GateGuard, quality, session) | Setup script, `~/.claude/settings.json` | Run on tool events | Script step install; `ECC_HOOK_PROFILE=standard` (env) | No; reinstalled |
| `ecc` CLI | Setup script, `/opt/ecc` | On `PATH` | Script steps deps, cli | No; reinstalled |
| Package manager (in the repo) | `.claude/package-manager.json` (pnpm) | Read by ECC hooks and commands, not by Claude Code | pnpm (env image) | Yes |
| Package manager (outside the repo) | Setup script step 3b, `~/.claude/package-manager.json` | Same; used when the project has no own file | pnpm (env image) | No; rewritten each container |
| ECC snapshot (reference only) | `.claude/ecc-snapshot/`: `user-settings.json`, `hooks.md`, `setup-script.sh` | Not loaded | `scripts/ecc_snapshot/snapshot.py` to refresh | Yes (git) |
| MCP: sequential-thinking, magic, playwright, token-optimizer | `.mcp.json` | `npx` at start | Network; Chrome for playwright (env image) | Yes (config) |
| Context7, Notion, Drive, Supabase, browser-use | claude.ai account connectors and plugins | Synced by claude.ai | Account settings | Account-level, not repo |
| Project checks | `pytest`, `pytest-cov`, `ruff` | Run by hand | env image | n/a |

Not set up on purpose: ecc2 / `ecc-tui` and the ECC Control Pane (alpha, local web UI the owner
cannot reach), the `ecc@ecc` plugin (cannot ship rules; would duplicate the manual install).

## Checks at the start of a session

The SessionStart briefing shows the setup line. If it is not `ecc=ok`:

```bash
grep -E "ok:|skip:|FAIL|done:" ~/.claude/logs/ecc-setup.log | tail -14
```

## ECC snapshot

What the pinned ECC install writes into `~/.claude/settings.json` (24 hooks), copied so that a
change shows up in a diff. The hook commands embed `/root/.claude`, and they need the hook scripts
the setup script installs, so the copy cannot run from the repo; it is not registered in
`.claude/settings.json` on purpose (that would run or break every hook twice).

```bash
python3 -I scripts/ecc_snapshot/snapshot.py --check   # does the live install match the copy?
python3 -I scripts/ecc_snapshot/snapshot.py           # refresh after an ECC update
```

The tool refuses to write unless the install is the pinned commit (`--force` overrides), and
refuses settings keys other than `hooks` and `includeCoAuthoredBy`, which may hold secrets. `setup-script.sh` is copied by hand from the
environment whenever the script changes.

## Web UIs

- Catalog dashboard: `python3 -I scripts/ecc-dashboard/build.py`, then serve `scripts/ecc-dashboard/`.
