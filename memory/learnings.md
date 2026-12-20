# Learnings

Newest first. Format: `YYYY-MM-DD - what happened - what to do next time`

- 2026-12-20 - This container's ~/.claude came from ECC main (794513a, 24+ extra hooks), not the pinned v2.2.3 - snapshot or compare ECC files only from a pinned install (fresh session, or install.sh into a scratch HOME)
- 2026-12-20 - ECC hook commands embed the config dir in base64 (Buffer.from('L3Jvb3QvLmNsYXVkZQ==')) - a copy made in another HOME must rewrite that path (snapshot.py --as /root/.claude)
- 2026-12-19 - Memory written in a session reaches the next session only after its PR is merged to main (new sessions branch from main) - merge the session PR, or the memory is lost
- 2026-12-19 - npm install -g <dir> only links; ecc-memory-mcp then failed on 'ajv' - run npm ci --omit=dev in /opt/ecc (setup script step deps)
- 2026-12-19 - git stores memory-mcp.mjs as 644; Claude Code reported "Executable not found" - chmod 755 after install (setup script)
- 2026-12-19 - install.sh and npm ci rewrite yarn.lock in /opt/ecc - restore it, or the clean-checkout check re-clones every run
- 2026-12-19 - ECC_MEMORY_HARNESS was left as the template placeholder; the vault refuses non-lowercase slugs - set it to claude in .mcp.json
- 2026-12-19 - The cloud git proxy only allows pushing to the session branch; deleting other branches must be done on GitHub - ask the owner, do not retry
- 2026-12-19 - ECC Tools "ECC manifest missing (CLAUDE.md)" appears on every PR because ECC is installed manually, not as a plugin - neutral, ignore
- 2026-12-19 - No session log was written for most of the day although AGENTS.md asks for one - the SessionStart hook now reminds at start; write the log before the final commit
