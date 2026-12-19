# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repository is

Sokkary-D is a **workflow generator** built entirely from Markdown. There is no source code, build, lint or test step. The "product" is the files themselves: a brief goes in, a reusable step-by-step workflow comes out, and a shared memory folder carries context between sessions (the cloud container is temporary; `memory/` is what survives).

`AGENTS.md` is the authoritative rulebook for any agent here. Read it, together with `README.md`, before doing anything. This file summarises it; if they disagree, `AGENTS.md` wins.

## Pipeline

```
briefs/<name>.md  ->  workflows/<name>/{workflow.md, uses.md, README.md}  ->  one row in catalog.md
                  \-> memory/ (session log, decisions, learnings)
```

Every new file is copied from `templates/`:

| Template | Produces |
|----------|----------|
| `brief-template.md` | `briefs/<name>.md` (input) |
| `workflow-template.md` | `workflows/<name>/workflow.md` (frontmatter: name, description, version, status, tags) |
| `agent-template.md` | a new agent definition (purpose, inputs, outputs, rules, hand-off, done-when) |
| `session-log-template.md` | `memory/sessions/YYYY-MM-DD-short-topic.md` |

## Required session routine

1. **Start:** read `memory/decisions.md`, `memory/learnings.md`, the newest file in `memory/sessions/`, and `catalog.md`.
2. **Generating a workflow:**
   - If the brief is ambiguous, ask the owner with lettered options (A, B, C) before writing.
   - Check `catalog.md` first; improve an existing workflow rather than creating a duplicate.
   - Fill every section of the template; list relied-on agents/skills/tools in `uses.md`; add a short human `README.md`; add one row to `catalog.md`.
3. **End:** write a session log in `memory/sessions/`. Copy owner-confirmed decisions to `memory/decisions.md` and lessons to `memory/learnings.md` (both newest first, format `YYYY-MM-DD - ... - ...`).

## Conventions

- File and folder names: lowercase, hyphen-separated (`daily-report`).
- Output should be simple and beginner-friendly: explain steps, not theory.
- Do not change the project structure or touch config files unless the owner asks.
- Conventional commits (`feat:`, `fix:`, `docs:`), small and focused.

## Config files to be aware of

- `.claude/settings.json` pins the project model to `sonnet`, subagents to `haiku`, and auto-compact at 50%.
- `.mcp. json` (note the space in the filename) is a copied template of MCP servers. Because of the space, Claude Code does not load it, and it is also invalid JSON (an entry near line 92 is missing its key). Treat it as reference only; do not "fix" it unless asked.

## Current state

Skeleton only: `catalog.md` has no workflows yet, and `memory/` has no entries.
