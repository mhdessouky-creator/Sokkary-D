"""Build data.json for the ECC web dashboard from an installed ~/.claude.

Usage: python3 -I scripts/ecc-dashboard/build.py [CLAUDE_DIR] [OUT_JSON]
Defaults: CLAUDE_DIR=~/.claude, OUT_JSON=data.json next to this script (beside index.html).
"""
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

CATEGORIES = [
    ("Python", r"python|django|fastapi|pytorch|perl"),
    ("TypeScript & web", r"typescript|react|vue|nuxt|next|angular|frontend|vite|bun|nestjs|motion|ui-|css|a11y|accessib"),
    ("Go", r"golang|^go-"),
    ("JVM", r"java|kotlin|spring|quarkus|jpa|mybatis|gradle|ktor"),
    ("Mobile", r"swift|ios|android|flutter|dart|react-native|compose|harmony|liquid"),
    ("Rust & C++", r"rust|cpp|c\+\+"),
    ("Data & databases", r"postgres|mysql|clickhouse|redis|prisma|database|sql|supabase|migration"),
    ("Security", r"security|owasp|hipaa|phi|secret|safety|guard"),
    ("Testing & quality", r"test|tdd|e2e|qa|eval|verification|benchmark|regression|review|quality"),
    ("DevOps & infra", r"docker|kubernetes|deploy|terraform|network|homelab|cisco|ci|platform|uncloud"),
    ("Agents & harness", r"agent|loop|harness|orch|council|hook|skill|instinct|mcp|claude|ecc|context|prompt|token|model|team|devfleet"),
    ("Content & business", r"content|article|marketing|seo|investor|brand|social|video|email|crosspost|research|lead|market"),
]


def frontmatter(text: str) -> dict:
    """Parse the simple `key: value` lines of a leading YAML frontmatter block."""
    match = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
    if not match:
        return {}
    data = {}
    for line in match.group(1).splitlines():
        kv = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if kv and kv.group(2):
            data[kv.group(1)] = kv.group(2).strip().strip("\"'")
    return data


def first_heading(text: str) -> str:
    found = re.search(r"^#\s+(.+)$", text, re.MULTILINE)
    return found.group(1).strip() if found else ""


def body_excerpt(text: str, limit: int = 1200) -> str:
    body = re.sub(r"^---\s*\n.*?\n---\s*\n", "", text, count=1, flags=re.DOTALL).strip()
    return body[:limit]


def category_for(name: str) -> str:
    for label, pattern in CATEGORIES:
        if re.search(pattern, name, re.IGNORECASE):
            return label
    return "General"


def read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as err:
        print(f"skip {path}: {err}", file=sys.stderr)
        return ""


def load_agents(root: Path) -> list:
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


def load_skills(root: Path) -> list:
    out = []
    for d in sorted(p for p in (root / "skills").iterdir() if p.is_dir()):
        skill_file = d / "SKILL.md"
        text = read(skill_file) if skill_file.exists() else ""
        meta = frontmatter(text)
        name = meta.get("name", d.name)
        out.append({
            "name": name,
            "description": meta.get("description", first_heading(text)),
            "category": category_for(name) if category_for(name) != "General"
            else category_for(meta.get("description", "")[:160]),
            "files": sum(1 for _ in d.rglob("*") if _.is_file()),
            "body": body_excerpt(text),
        })
    return out


def load_commands(root: Path) -> list:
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


def load_rules(root: Path) -> list:
    out = []
    base = root / "rules" / "ecc"
    for f in sorted(base.glob("*/*.md")):
        text = read(f)
        out.append({
            "language": f.parent.name,
            "file": f.name,
            "title": first_heading(text) or f.stem,
            "lines": text.count("\n") + 1,
            "body": body_excerpt(text),
        })
    return out


def load_hooks(root: Path) -> list:
    try:
        settings = json.loads(read(root / "settings.json") or "{}")
    except json.JSONDecodeError:
        return []
    out = []
    for event, groups in settings.get("hooks", {}).items():
        for group in groups:
            for hook in group.get("hooks", []):
                cmd = hook.get("command", "")
                script = re.findall(r"scripts/hooks/([\w.-]+\.(?:js|mjs|sh|py))", cmd)
                out.append({
                    "event": event,
                    "matcher": group.get("matcher", "*"),
                    "id": group.get("id") or hook.get("id") or "",
                    "script": ", ".join(dict.fromkeys(script)) or cmd[:80],
                    "description": group.get("description") or hook.get("description") or "",
                })
    return out


def main() -> None:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/.claude"))
    out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent / "data.json"
    data = {
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "version": read(Path("/opt/ecc/VERSION")).strip() or "v2.2.3",
        "agents": load_agents(root),
        "skills": load_skills(root),
        "commands": load_commands(root),
        "rules": load_rules(root),
        "hooks": load_hooks(root),
        "env": {k: v for k, v in sorted(os.environ.items()) if k.startswith("ECC_")},
    }
    out_path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    counts = {k: len(v) for k, v in data.items() if isinstance(v, list)}
    print(f"wrote {out_path} ({out_path.stat().st_size // 1024} KB): {counts}")


if __name__ == "__main__":
    main()
