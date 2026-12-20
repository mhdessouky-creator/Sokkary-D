#!/bin/bash
# Sokkary-D: installs ECC into ~/.claude and /opt/ecc (ecc, ecc-memory-mcp), pnpm default. Repo files and
# ECC_* env vars load on their own. Each step skips what is in place. Always exits 0.
# Log: ~/.claude/logs/ecc-setup.log
set -u
HOME="${HOME:-/root}"
TAG="v2.2.3"
SHA="c05b2d6614f62f6db0047669aa4eefb223d478f9"
D="/opt/ecc"
REPO="Sokkary-D"
C="$HOME/.claude"
mkdir -p "$C/logs"
exec > >(tee -a "$C/logs/ecc-setup.log") 2>&1
log() { echo "[ecc-setup $(date -u +%H:%M:%S)] $*"; }
step() { local n="$1"; shift; if "$@"; then log "ok: $n"; else log "FAIL: $n"; FAILED="$FAILED $n"; fi; }
FAILED=""
log "start (ECC $TAG @ ${SHA:0:12})"

# 1. Source at the pinned commit, tracked files unedited (mode ignored: step 3 chmods)
if [ "$(git -C "$D" rev-parse HEAD 2>/dev/null)" = "$SHA" ] \
  && [ -z "$(git -C "$D" -c core.fileMode=false status --porcelain -uno 2>/dev/null)" ]; then
  log "skip: clone"
else
  rm -rf "$D.new"
  clone() { timeout 300 git clone --depth 1 --branch "$TAG" https://github.com/affaan-m/ECC.git "$D.new"; }
  if ! { clone || { sleep 3; rm -rf "$D.new"; clone; }; }; then log "done: ecc=fail (clone)"; exit 0; fi
  if [ "$(git -C "$D.new" rev-parse HEAD)" != "$SHA" ]; then
    log "done: ecc=fail ($TAG is not $SHA)"; rm -rf "$D.new"; exit 0
  fi
  rm -rf "$D" && mv "$D.new" "$D"
fi

# 2. Skills, agents, commands, rules, hooks into ~/.claude
if grep -q "\"repoCommit\": *\"$SHA\"" "$C/ecc/install-state.json" 2>/dev/null \
  && [ -d "$C/skills" ] && [ -d "$C/agents" ] && [ -d "$C/commands" ] \
  && [ -d "$C/rules/ecc/common" ] && [ -d "$C/scripts/hooks" ] \
  && grep -q "scripts/hooks" "$C/settings.json" 2>/dev/null; then
  log "skip: install"
else
  step install bash -c 'cd "$1" && timeout 600 ./install.sh --profile full --enable-hooks' _ "$D"
  git -C "$D" checkout -q -- yarn.lock 2>/dev/null || true  # npm rewrites it
fi

# 3. CLI: deps in $D/node_modules (npm -g only links), global link, exec bit for the MCP
deps_ok() { (cd "$D" && node -e 'for (const d of Object.keys(require("./package.json").dependencies||{})) require.resolve(d)') 2>/dev/null; }
if deps_ok; then
  log "skip: deps"
else
  step deps bash -c 'cd "$1" && timeout 600 npm ci --omit=dev --ignore-scripts --no-audit --no-fund && git checkout -- yarn.lock' _ "$D"
fi
if [ "$(readlink -f "$(command -v ecc-memory-mcp 2>/dev/null)" 2>/dev/null)" = "$D/scripts/memory-mcp.mjs" ]; then
  log "skip: cli"
else
  step cli timeout 600 npm install -g --ignore-scripts "$D"
fi
step memory-mcp-exec chmod 755 "$D/scripts/memory-mcp.mjs"

# 3b. pnpm as the global package manager (the repo's .claude/package-manager.json wins inside it)
if grep -q '"packageManager": *"pnpm"' "$C/package-manager.json" 2>/dev/null; then
  log "skip: package-manager"
else
  step package-manager node "$D/scripts/setup-package-manager.js" --global pnpm
fi

# 4. Memory vault in the repo: memory/ecc (team versioned, project git-ignored)
if [ -d "$REPO" ]; then
  V="$(cd "$REPO" && pwd)/memory/ecc"
  step memory-init bash -c 'cd "$1" && export ECC_MEMORY_PROJECT_ROOT="$2" && ecc memory init --scope team && ecc memory init --scope project' _ "$REPO" "$V"
  step memory-doctor bash -c 'cd "$1" && ECC_MEMORY_PROJECT_ROOT="$2" timeout 60 ecc memory doctor' _ "$REPO" "$V"
else
  log "skip: memory ($REPO not checked out)"
fi

# 5. Verify
verify() {
  local s a c
  s=$(find "$C/skills" -mindepth 1 -maxdepth 1 -type d | wc -l)
  a=$(find "$C/agents" -maxdepth 1 -name '*.md' | wc -l)
  c=$(find "$C/commands" -maxdepth 1 -name '*.md' | wc -l)
  log "verify: skills=$s agents=$a commands=$c"
  [ "$s" -gt 0 ] && [ "$a" -gt 0 ] && [ "$c" -gt 0 ] && deps_ok \
    && timeout 30 ecc --help >/dev/null 2>&1 && [ -x "$(command -v ecc-memory-mcp)" ]
}
step verify verify

if [ -z "$FAILED" ]; then log "done: ecc=ok"; else log "done: ecc=partial, failed:$FAILED"; fi
exit 0
