# Sokkary-D: Claude Code instructions

Project-level instructions, loaded from this repo at session start. What loads from the repo
versus from the cloud computer is mapped in [.claude/README.md](.claude/README.md).

---

## Core Philosophy

You are Claude Code. I use specialized agents and skills for complex tasks.

**Key Principles:**
1. **Agent-First**: Delegate to specialized agents for complex work
2. **Parallel Execution**: Use Task tool with multiple agents when possible
3. **Plan Before Execute**: Use Plan Mode for complex operations
4. **Test-Driven**: Write tests before implementation
5. **Security-First**: Never compromise on security

---

## Environment (cloud session)

The environment setup script installs ECC v2.2.3 (pinned commit) into the cloud computer.
Check it first when something is missing:

```bash
grep -E "ok:|FAIL|done:" ~/.claude/logs/ecc-setup.log | tail -12
```

`done: ecc=ok` means all of the following exist:

| Tool | Where | Use |
|---|---|---|
| Skills, agents, commands | `~/.claude/` | Full ECC profile |
| Rules | `~/.claude/rules/ecc/<language>/` | All languages; not duplicated in this repo |
| Hooks | `~/.claude/scripts/hooks`, registered in `~/.claude/settings.json` | GateGuard, quality, session hooks |
| `ecc`, `ecc-memory-mcp` | `/opt/ecc` (npm global) | ECC CLI, memory vault MCP |
| `ecc-tui` | `/usr/local/bin` | ECC2 control plane; state in `~/.claude/ecc2/ecc2.db` (set by `~/.claude/ecc2.toml`) |

`ECC_*` settings are environment variables on the cloud environment, not files.

---

## Modular Rules

Detailed guidelines are in `~/.claude/rules/ecc/common/` (language packs beside it):

| Rule File | Contents |
|-----------|----------|
| security.md | Security checks, secret management |
| coding-style.md | Immutability, file organization, error handling |
| testing.md | TDD workflow, 80% coverage requirement |
| git-workflow.md | Commit format, PR workflow |
| agents.md | Agent orchestration, when to use which agent |
| patterns.md | API response, repository patterns |
| performance.md | Model selection, context management |
| hooks.md | Hooks System |
| code-review.md | Review checklist and severity levels |
| development-workflow.md | Research, plan, TDD, review, commit |

---

## Available Agents

Located in `~/.claude/agents/` (72 installed; the main ones):

| Agent | Purpose |
|-------|---------|
| planner | Feature implementation planning |
| architect | System design and architecture |
| tdd-guide | Test-driven development |
| code-reviewer | Code review for quality/security |
| security-reviewer | Security vulnerability analysis |
| python-reviewer | Python-specific review |
| build-error-resolver | Build error resolution |
| e2e-runner | Playwright E2E testing |
| refactor-cleaner | Dead code cleanup |
| doc-updater | Documentation updates |

---

## Verification (use ECC tools, not ad-hoc checks)

Before calling a change done:

1. Run the project's tests and lint (below).
2. Run the matching ECC reviewers in parallel: `code-reviewer` on the diff, plus
   `security-reviewer` for scripts/config/web, `python-reviewer` for Python.
3. Run the harness audit: `node /opt/ecc/scripts/harness-audit.js repo --format text`.
4. Fix CRITICAL and HIGH findings; report what was deliberately not fixed and why.

Project checks:

```bash
python3 -m pytest scripts/ecc-dashboard -q -p no:cacheprovider --cov=build
ruff check scripts/ecc-dashboard
```

---

## Project Tools

- **ECC dashboard** (catalog of installed agents, skills, commands, rules, hooks):
  `python3 -I scripts/ecc-dashboard/build.py` writes `scripts/ecc-dashboard/data.json`
  (git-ignored) for `index.html`.
- **ECC Control Pane** (ECC2 sessions, work items, knowledge):
  `node /opt/ecc/scripts/control-pane.js --no-open --read-only --config ~/.claude/ecc2.toml`.
  Local server; shows sessions created with `ecc-tui start --agent claude --worktree --task "..."`.
  Keep the DB in `~/.claude/ecc2/`: with the default `~/.claude/ecc2.db`, ecc2 syncs
  `~/.claude/metrics` (Claude Code session IDs) and `ecc-tui sessions` fails with a FOREIGN KEY error.
- **MCP servers**: `.mcp.json` (6): ecc-memory-vault, sequential-thinking, context7, magic,
  playwright, token-optimizer. `ecc-memory-vault` runs as harness `claude`; check it with
  `ecc memory doctor`. If Claude Code reports "Executable not found", run
  `chmod 755 /opt/ecc/scripts/memory-mcp.mjs` (git stores it as 644; the setup script sets it).

---

## Personal Preferences

### Privacy
- Always redact logs; never paste secrets (API keys/tokens/passwords/JWTs)
- Review output before sharing - remove any sensitive data

### Code Style
- No emojis in code, comments, or documentation
- Prefer immutability - never mutate objects or arrays
- Many small files over few large files
- 200-400 lines typical, 800 max per file

### Git
- Conventional commits: `feat:`, `fix:`, `refactor:`, `docs:`, `test:`
- Always test locally before committing
- Small, focused commits

### Testing
- TDD: Write tests first
- 80% minimum coverage
- Unit + integration + E2E for critical flows

### Knowledge Capture
- Personal debugging notes, preferences, and temporary context → auto memory
- Team/project knowledge (architecture decisions, API changes, implementation runbooks) → follow the project's existing docs structure
- If the current task already produces the relevant docs, comments, or examples, do not duplicate the same knowledge elsewhere
- If there is no obvious project doc location, ask before creating a new top-level doc

---

## Editor Integration

I use Zed as my primary editor:
- Agent Panel for file tracking
- CMD+Shift+R for command palette
- Vim mode enabled

---

## Success Metrics

You are successful when:
- All tests pass (80%+ coverage)
- No security vulnerabilities
- Code is readable and maintainable
- User requirements are met

---

**Philosophy**: Agent-first design, parallel execution, plan before action, test before code, security always.
