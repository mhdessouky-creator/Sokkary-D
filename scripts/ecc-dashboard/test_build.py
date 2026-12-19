"""Tests for build.py. Run: python3 -m pytest scripts/ecc-dashboard -q"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_frontmatter_reads_simple_keys_and_strips_quotes():
    text = '---\nname: planner\ndescription: "Plans work"\nmodel: opus\n---\n# Body'
    assert build.frontmatter(text) == {"name": "planner", "description": "Plans work", "model": "opus"}


def test_frontmatter_returns_empty_without_block():
    assert build.frontmatter("# Just a heading") == {}


def test_body_excerpt_drops_frontmatter_and_truncates():
    text = "---\nname: x\n---\n" + "a" * 2000
    excerpt = build.body_excerpt(text)
    assert excerpt.startswith("aaa") and len(excerpt) == 1200


def test_category_for_matches_name_and_falls_back_to_general():
    assert build.category_for("django-patterns") == "Python"
    assert build.category_for("golang-testing") == "Go"
    assert build.category_for("zzz") == "General"


def test_build_writes_all_sections(tmp_path, monkeypatch):
    root = tmp_path / ".claude"
    write(root / "agents/planner.md", "---\nname: planner\ndescription: Plans\nmodel: opus\n---\nBody")
    write(root / "skills/django-patterns/SKILL.md", "---\nname: django-patterns\ndescription: Django\n---\nBody")
    write(root / "skills/misc/SKILL.md", "---\nname: misc\ndescription: Security review checklist\n---\n")
    write(root / "commands/plan.md", "---\ndescription: Make a plan\n---\n# Plan")
    write(root / "rules/ecc/common/testing.md", "# Testing Requirements\nline")
    hook = {"matcher": "Bash", "id": "pre:bash", "hooks": [{"command": "node scripts/hooks/gate.js"}]}
    write(root / "settings.json", json.dumps({"hooks": {"PreToolUse": [hook]}}))
    out = tmp_path / "data.json"
    monkeypatch.setenv("ECC_HOOK_PROFILE", "standard")
    monkeypatch.setattr(sys, "argv", ["build.py", str(root), str(out)])

    build.main()

    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["agents"][0]["model"] == "opus"
    skills = {s["name"]: s["category"] for s in data["skills"]}
    assert skills == {"django-patterns": "Python", "misc": "Security"}
    assert data["commands"][0] == {"name": "plan", "description": "Make a plan", "body": "# Plan"}
    assert data["rules"][0]["title"] == "Testing Requirements"
    assert data["hooks"][0]["script"] == "gate.js"
    assert data["env"] == {"ECC_HOOK_PROFILE": "standard"}


def test_load_hooks_survives_invalid_settings(tmp_path):
    write(tmp_path / "settings.json", "{not json")
    assert build.load_hooks(tmp_path) == []
