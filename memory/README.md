# memory

Persistent memory shared between working sessions. The working machine is temporary; this folder is what survives.

- `sessions/` - one log per session (what was done, what is still open)
- `decisions.md` - decisions taken and why
- `learnings.md` - lessons and mistakes not to repeat
- `ecc/` - ECC memory vault (`ECC_MEMORY_PROJECT_ROOT` points here on the cloud environment)
  - `ecc/team/` - kept in git (created by the setup script or the first save). Save here with scope `team` (`ecc memory save --scope team`,
    or `scope: "team"` in the `memory_save` MCP tool), then commit.
  - `ecc/project/` - git-ignored by ECC (fail-closed) and lost with the container. This is the
    default scope of `memory_save`, so pass `team` for anything that must survive.
