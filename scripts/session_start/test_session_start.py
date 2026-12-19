"""Tests for the SessionStart hook that loads repo memory and setup status."""

import importlib.util
import sys
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "session_start", Path(__file__).resolve().parent / "session_start.py"
)
session_start = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(session_start)


def write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_setup_status_reads_last_done_and_verify_lines(tmp_path):
    log = write(
        tmp_path / "ecc-setup.log",
        "[ecc-setup 10:00:00] done: ecc=fail (clone)\n"
        "[ecc-setup 11:00:00] verify: skills=293 agents=68 commands=94\n"
        "[ecc-setup 11:00:01] done: ecc=ok\n",
    )
    assert session_start.setup_status(log) == "ecc=ok (skills=293 agents=68 commands=94)"


def test_setup_status_reports_missing_log(tmp_path):
    assert "no setup log" in session_start.setup_status(tmp_path / "absent.log")


def test_entries_skip_placeholders_and_keep_newest_first(tmp_path):
    md = write(
        tmp_path / "decisions.md",
        "# Decisions\n\nNewest first.\n\n- 2026-12-19 - b - why\n- 2026-12-18 - a - why\n- _none yet_\n",
    )
    assert session_start.entries(md, limit=1) == ["- 2026-12-19 - b - why"]
    assert session_start.entries(md, limit=5) == [
        "- 2026-12-19 - b - why",
        "- 2026-12-18 - a - why",
    ]


def test_entries_missing_file_is_empty(tmp_path):
    assert session_start.entries(tmp_path / "nope.md") == []


def test_latest_session_ignores_readme_and_picks_newest_name(tmp_path):
    sessions = tmp_path / "sessions"
    write(sessions / "README.md", "x")
    write(sessions / "2026-12-18-old.md", "x")
    newest = write(sessions / "2026-12-19-new.md", "x")
    assert session_start.latest_session(sessions) == newest
    assert session_start.latest_session(tmp_path / "none") is None


def test_open_items_reads_only_the_open_section(tmp_path):
    log = write(
        tmp_path / "s.md",
        "# Session\n\n## Done\n\n- done item\n\n## Open\n\n- open one\n- open two\n\n## Next\n\n- later\n",
    )
    assert session_start.open_items(log) == ["- open one", "- open two"]


def test_build_context_full_repo(tmp_path):
    root = tmp_path / "repo"
    write(root / "memory/decisions.md", "- 2026-12-19 - keep manual ECC install - rules\n")
    write(root / "memory/learnings.md", "- 2026-12-19 - npm -g only links - run npm ci\n")
    write(root / "memory/sessions/2026-12-19-setup.md", "## Open\n\n- verify fresh session\n")
    write(root / "memory/ecc/team/notes/mem_1.md", "x")
    log = write(tmp_path / "ecc-setup.log", "[x] done: ecc=ok\n")

    text = session_start.build_context(root, log)

    assert "ecc=ok" in text
    assert "keep manual ECC install" in text
    assert "npm -g only links" in text
    assert "2026-12-19-setup.md" in text
    assert "verify fresh session" in text
    assert "team notes: 1" in text
    assert len(text) <= session_start.MAX_CHARS


def test_build_context_empty_repo_still_explains(tmp_path):
    text = session_start.build_context(tmp_path, tmp_path / "missing.log")
    assert "no setup log" in text
    assert "none recorded" in text


def test_build_context_is_capped_and_keeps_footer(tmp_path):
    root = tmp_path / "repo"
    write(root / "memory/decisions.md", "- 2026-12-19 - x\n" * 200)
    write(root / "memory/learnings.md", ("- 2026-12-19 - " + "y" * 230 + "\n") * 5)
    sessions = root / "memory/sessions"
    write(sessions / "2026-12-19-a.md", "## Still open\n\n" + ("- " + "z" * 230 + "\n") * 8)
    text = session_start.build_context(root, tmp_path / "missing.log")
    assert len(text) <= session_start.MAX_CHARS
    assert text.endswith(session_start.FOOTER[-1])


def test_main_prints_context(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(tmp_path))
    monkeypatch.setenv("HOME", str(tmp_path))
    assert session_start.main() == 0
    assert "Sokkary-D session start" in capsys.readouterr().out


def test_main_never_fails_when_context_breaks(tmp_path, monkeypatch, capsys):
    def boom(*_args):
        raise RuntimeError("broken memory file")

    monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(tmp_path))
    monkeypatch.setattr(session_start, "build_context", boom)
    assert session_start.main() == 0
    out = capsys.readouterr().out
    assert "context unavailable" in out and "broken memory file" in out


def test_open_items_matches_template_heading(tmp_path):
    log = write(tmp_path / "s.md", "## Learnings\n\n- l\n\n## Still open\n\n- next step\n")
    assert session_start.open_items(log) == ["- next step"]


def test_read_text_skips_symlinks_and_directories(tmp_path):
    secret = write(tmp_path / "outside.txt", "- leaked line\n")
    link = tmp_path / "decisions.md"
    link.symlink_to(secret)
    (tmp_path / "dir.md").mkdir()
    assert session_start.entries(link) == []
    assert session_start.read_text(tmp_path / "dir.md") == ""


def test_read_text_is_bounded_and_tail_reads_end(tmp_path):
    big = write(tmp_path / "big.log", "x" * (session_start.MAX_READ_BYTES * 2) + "\nEND")
    assert len(session_start.read_text(big)) == session_start.MAX_READ_BYTES
    assert session_start.read_text(big, tail=True).endswith("END")


def test_read_text_replaces_invalid_utf8(tmp_path):
    path = tmp_path / "bin.md"
    path.write_bytes(b"- ok \xff\xfe\n")
    assert session_start.entries(path) == ["- ok \ufffd\ufffd"]


def test_latest_session_ignores_undated_names(tmp_path):
    sessions = tmp_path / "sessions"
    dated = write(sessions / "2026-12-19-real.md", "x")
    write(sessions / "notes.md", "x")
    assert session_start.latest_session(sessions) == dated


def test_open_items_does_not_match_other_headings(tmp_path):
    log = write(tmp_path / "s.md", "## Developer notes\n\n- no\n\n## Open questions\n\n- yes\n")
    assert session_start.open_items(log) == ["- yes"]


def test_hook_runs_as_a_process_and_exits_zero(tmp_path):
    import os
    import subprocess

    script = Path(session_start.__file__)
    env = {**os.environ, "CLAUDE_PROJECT_DIR": str(tmp_path), "HOME": str(tmp_path)}
    result = subprocess.run(
        [sys.executable, str(script)], env=env, capture_output=True, text=True, timeout=10, check=False
    )
    assert result.returncode == 0
    assert "Sokkary-D session start" in result.stdout
    assert len(result.stdout) <= session_start.MAX_CHARS
