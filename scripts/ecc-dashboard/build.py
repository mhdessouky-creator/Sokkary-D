"""Build data.json for the ECC web dashboard from an installed ~/.claude.

Usage: python3 -I scripts/ecc-dashboard/build.py [CLAUDE_DIR] [OUT_JSON]
Defaults: CLAUDE_DIR=~/.claude, OUT_JSON=data.json next to this script (beside index.html).
ECC_DIR (default /opt/ecc) is read only for the ECC version.
"""
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

Record = dict[str, Any]

# Each pattern is matched against a skill name (then its description) at word starts,
# so short tokens such as "ci" or "ios" do not match inside "specific" or "scenarios".
CATEGORIES: list[tuple[str, str]] = [
    ("Python", r"python|django|fastapi|pytorch|perl\b"),
    ("TypeScript & web", r"typescript|react|vue\b|nuxt|next\.?js|angular|frontend|vite\b|bun\b|nestjs|motion|ui\b|css\b|a11y|accessib"),
    ("Go", r"golang|go\b"),
    ("JVM", r"java\b|kotlin|spring|quarkus|jpa\b|mybatis|gradle|ktor"),
    ("Mobile", r"swift|ios\b|android|flutter|dart\b|react-native|compose|harmony|liquid"),
    ("Rust & C++", r"rust\b|cpp\b|c\+\+"),
    ("Data & databases", r"postgres|mysql|clickhouse|redis|prisma|database|sql\b|supabase|migration"),
    ("Security", r"security|owasp|hipaa|phi\b|secret|safety|guard"),
    ("Testing & quality", r"test|tdd\b|e2e\b|qa\b|eval|verification|benchmark|regression|review|quality"),
    ("DevOps & infra", r"docker|kubernetes|deploy|terraform|network|homelab|cisco|ci\b|platform|uncloud"),
    ("Agents & harness", r"agent|loop|harness|orch|council|hook|skill|instinct|mcp\b|claude|ecc\b|context|prompt|token|model|team|devfleet"),
    ("Content & business", r"content|article|marketing|seo\b|investor|brand|social|video|email|crosspost|research|lead\b|market"),
]
BLOCK_SCALARS = {">", ">-", ">+", "|", "|-", "|+"}
SECRET_NAME = re.compile(r"KEY|TOKEN|SECRET|PASS|CRED|AUTH", re.IGNORECASE)
EXCERPT_LIMIT = 1200


def frontmatter(text: str) -> dict[str, str]:
    """Parse top-level `key: value` lines of a leading YAML frontmatter block.

    Folded (`>`) and literal (`|`) block scalars are joined from their indented lines.
    """
    match = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
    if not match:
        return {}
    lines = match.group(1).splitlines()
    data: dict[str, str] = {}
    for i, line in enumerate(lines):
        kv = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if not kv or not kv.group(2):
            continue
        key, value = kv.group(1), kv.group(2).strip()
        if value in BLOCK_SCALARS:
            block = []
            for nxt in lines[i + 1:]:
                if nxt.strip() and not nxt.startswith((" ", "\t")):
                    break
                block.append(nxt.strip())
            sep = "\n" if value.startswith("|") else " "
            value = sep.join(part for part in block if part)
        data[key] = value.strip("\"'")
    return data


def first_heading(text: str) -> str:
    """Return the first `# heading` of a markdown text, or an empty string."""
    found = re.search(r"^#\s+(.+)$", text, re.MULTILINE)
    return found.group(1).strip() if found else ""


def body_excerpt(text: str, limit: int = EXCERPT_LIMIT) -> str:
    """Return the start of a markdown body with its frontmatter removed."""
    body = re.sub(r"^---\s*\n.*?\n---\s*\n", "", text, count=1, flags=re.DOTALL).strip()
    return body[:limit]


def category_for(*texts: str) -> str:
    """Return the first category whose pattern matches any text, trying texts in order."""
    for text in texts:
        for label, pattern in CATEGORIES:
            if re.search(rf"\b(?:{pattern})", text, re.IGNORECASE):
                return label
    return "General"


def read(path: Path) -> str:
    """Read a UTF-8 file, returning an empty string (and a stderr note) when it cannot be read."""
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as err:
        print(f"skip {path}: {err}", file=sys.stderr)
        return ""


def load_agents(root: Path) -> list[Record]:
    """Load agents/*.md frontmatter."""
    out = []
    for f in sorted((root / "agents").glob("*.md")):
        text = read(f)
        meta = frontmatter(text)
        out.append({
            "name": meta.get("name", f.stem),
            "description": meta.get("description", first_heading(text)),
            "tools": meta.get("tools", ""),
            "model": meta.get("model", "inherit"),
            "body": body_excerpt(text),
        })
    return out


def load_skills(root: Path) -> list[Record]:
    """Load skills/*/SKILL.md frontmatter; a missing skills directory yields no skills."""
    skills_dir = root / "skills"
    if not skills_dir.is_dir():
        return []
    out = []
    for d in sorted(p for p in skills_dir.iterdir() if p.is_dir()):
        skill_file = d / "SKILL.md"
        text = read(skill_file) if skill_file.exists() else ""
        meta = frontmatter(text)
        name = meta.get("name", d.name)
        description = meta.get("description", first_heading(text))
        out.append({
            "name": name,
            "description": description,
            "category": category_for(name, description[:160]),
            "files": sum(1 for p in d.rglob("*") if p.is_file()),
            "body": body_excerpt(text),
        })
    return out


def load_commands(root: Path) -> list[Record]:
    """Load commands/*.md descriptions."""
    out = []
    for f in sorted((root / "commands").glob("*.md")):
        text = read(f)
        meta = frontmatter(text)
        out.append({
            "name": f.stem,
            "description": meta.get("description", first_heading(text)),
            "body": body_excerpt(text),
        })
    return out


def load_rules(root: Path) -> list[Record]:
    """Load rules/ecc/<language>/*.md."""
    out = []
    for f in sorted((root / "rules" / "ecc").glob("*/*.md")):
        text = read(f)
        out.append({
            "language": f.parent.name,
            "file": f.name,
            "title": first_heading(text) or f.stem,
            "lines": len(text.splitlines()),
            "body": body_excerpt(text),
        })
    return out


def load_hooks(root: Path) -> list[Record]:
    """Load hook registrations from settings.json, skipping entries of unexpected shape."""
    try:
        settings = json.loads(read(root / "settings.json") or "{}")
    except json.JSONDecodeError as err:
        print(f"skip settings.json: {err}", file=sys.stderr)
        return []
    hooks = settings.get("hooks") if isinstance(settings, dict) else None
    if not isinstance(hooks, dict):
        return []
    out = []
    for event, groups in hooks.items():
        for group in groups if isinstance(groups, list) else []:
            if not isinstance(group, dict):
                continue
            for hook in group.get("hooks") or []:
                if not isinstance(hook, dict):
                    continue
                cmd = str(hook.get("command", ""))
                scripts = re.findall(r"scripts/hooks/([\w.-]+\.(?:js|mjs|sh|py))", cmd)
                out.append({
                    "event": event,
                    "matcher": group.get("matcher", "*"),
                    "id": group.get("id") or hook.get("id") or "",
                    "script": ", ".join(dict.fromkeys(scripts)) or cmd[:80],
                    "description": group.get("description") or hook.get("description") or "",
                })
    return out


def ecc_version(ecc_dir: Path) -> str:
    """Return the installed ECC version from VERSION or package.json, else 'unknown'."""
    version = read(ecc_dir / "VERSION").strip() if (ecc_dir / "VERSION").exists() else ""
    if not version and (ecc_dir / "package.json").exists():
        try:
            version = json.loads(read(ecc_dir / "package.json") or "{}").get("version", "")
        except json.JSONDecodeError:
            version = ""
    return version or "unknown"


def safe_env(environ: dict[str, str]) -> dict[str, str]:
    """Return ECC_* variables, leaving out any whose name suggests a secret."""
    return {k: v for k, v in sorted(environ.items())
            if k.startswith("ECC_") and not SECRET_NAME.search(k)}


def main() -> None:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/.claude"))
    out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent / "data.json"
    data = {
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "version": ecc_version(Path(os.environ.get("ECC_DIR", "/opt/ecc"))),
        "agents": load_agents(root),
        "skills": load_skills(root),
        "commands": load_commands(root),
        "rules": load_rules(root),
        "hooks": load_hooks(root),
        "env": safe_env(dict(os.environ)),
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    counts = {k: len(v) for k, v in data.items() if isinstance(v, list)}
    print(f"wrote {out_path} ({out_path.stat().st_size // 1024} KB): {counts}")


if __name__ == "__main__":
    main()
