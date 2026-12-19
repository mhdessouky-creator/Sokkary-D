"""Tests for build.py. Run: python3 -m pytest scripts/ecc-dashboard -q"""
import json
import os
import sys
from pathlib import Path

import build


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_frontmatter_reads_simple_keys_and_strips_quotes():
    text = '---\nname: planner\ndescription: "Plans work"\nmodel: opus\n---\n# Body'
    assert build.frontmatter(text) == {"name": "planner", "description": "Plans work", "model": "opus"}


def test_frontmatter_returns_empty_without_block():
    assert build.frontmatter("# Just a heading") == {}


def test_frontmatter_joins_folded_and_literal_block_scalars():
    text = "---\nname: x\ndescription: >-\n  First line\n  second line\nnotes: |\n  a\n  b\nmodel: opus\n---\n"
    meta = build.frontmatter(text)
    assert meta["description"] == "First line second line"
    assert meta["notes"] == "a\nb"
    assert meta["model"] == "opus"


def test_body_excerpt_drops_frontmatter_and_truncates():
    text = "---\nname: x\n---\n" + "a" * 2000
    excerpt = build.body_excerpt(text)
    assert excerpt.startswith("aaa") and len(excerpt) == build.EXCERPT_LIMIT


def test_category_for_matches_name_then_description():
    assert build.category_for("django-patterns") == "Python"
    assert build.category_for("golang-testing") == "Go"
    assert build.category_for("misc", "Security review checklist") == "Security"
    assert build.category_for("zzz") == "General"


def test_category_for_ignores_short_tokens_inside_words():
    assert build.category_for("specific scenarios") == "General"
    assert build.category_for("ci-pipeline") == "DevOps & infra"
    assert build.category_for("ios-icon-gen") == "Mobile"


def test_build_writes_all_sections(tmp_path, monkeypatch):
    root = tmp_path / ".claude"
    write(root / "agents/planner.md", "---\nname: planner\ndescription: Plans\nmodel: opus\n---\nBody")
    write(root / "agents/bare.md", "# Bare agent\ntext")
    write(root / "skills/django-patterns/SKILL.md", "---\nname: django-patterns\ndescription: Django\n---\nBody")
    write(root / "skills/misc/SKILL.md", "---\nname: misc\ndescription: Security review checklist\n---\n")
    (root / "skills/empty").mkdir(parents=True)
    write(root / "commands/plan.md", "---\ndescription: Make a plan\n---\n# Plan")
    write(root / "rules/ecc/common/testing.md", "# Testing Requirements\nline\n")
    hook = {"matcher": "Bash", "id": "pre:bash", "hooks": [{"command": "node scripts/hooks/gate.js"}]}
    write(root / "settings.json", json.dumps({"hooks": {"PreToolUse": [hook]}}))
    ecc_dir = tmp_path / "ecc"
    write(ecc_dir / "package.json", json.dumps({"version": "2.2.3"}))
    out = tmp_path / "nested" / "data.json"
    for name in [k for k in os.environ if k.startswith("ECC_")]:
        monkeypatch.delenv(name)
    monkeypatch.setenv("ECC_DIR", str(ecc_dir))
    monkeypatch.setenv("ECC_HOOK_PROFILE", "standard")
    monkeypatch.setenv("ECC_API_TOKEN", "do-not-leak")
    monkeypatch.setattr(sys, "argv", ["build.py", str(root), str(out)])

    build.main()

    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["version"] == "2.2.3"
    agents = {a["name"]: a for a in data["agents"]}
    assert agents["planner"]["model"] == "opus"
    assert agents["bare"]["description"] == "Bare agent"
    skills = {s["name"]: s["category"] for s in data["skills"]}
    assert skills == {"django-patterns": "Python", "empty": "General", "misc": "Security"}
    assert data["commands"][0] == {"name": "plan", "description": "Make a plan", "body": "# Plan"}
    assert data["rules"][0]["title"] == "Testing Requirements"
    assert data["rules"][0]["lines"] == 2
    assert data["hooks"][0]["script"] == "gate.js"
    assert data["env"] == {"ECC_DIR": str(ecc_dir), "ECC_HOOK_PROFILE": "standard"}


def test_missing_directories_yield_empty_sections(tmp_path):
    assert build.load_skills(tmp_path) == []
    assert build.load_agents(tmp_path) == []
    assert build.load_hooks(tmp_path) == []


def test_load_hooks_survives_invalid_and_malformed_settings(tmp_path):
    write(tmp_path / "settings.json", "{not json")
    assert build.load_hooks(tmp_path) == []
    for bad in ([], {"hooks": None}, {"hooks": {"Stop": [1, {"hooks": [None, "x"]}]}}):
        write(tmp_path / "settings.json", json.dumps(bad))
        assert build.load_hooks(tmp_path) == []


def test_read_returns_empty_for_unreadable_file(tmp_path):
    path = tmp_path / "bad.md"
    path.write_bytes(b"\xff\xfe\x00bad")
    assert build.read(path) == ""


def test_ecc_version_falls_back_to_unknown(tmp_path):
    assert build.ecc_version(tmp_path) == "unknown"


def test_safe_env_drops_secret_looking_names():
    env = {"ECC_HOOK_PROFILE": "standard", "ECC_GITHUB_TOKEN": "t", "ECC_API_KEY": "k", "PATH": "/bin"}
    assert build.safe_env(env) == {"ECC_HOOK_PROFILE": "standard"}
