"""Tests for the ECC settings snapshot tool."""

import base64
import importlib.util
import json
import sys
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "ecc_snapshot_tool", Path(__file__).resolve().parent / "snapshot.py"
)
snapshot = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = snapshot  # dataclasses look the module up by name
SPEC.loader.exec_module(snapshot)

B64_FAKE = base64.b64encode(b"/tmp/fake/.claude").decode()
B64_ROOT = base64.b64encode(b"/root/.claude").decode()
BOOT = f"node -e \"const e=Buffer.from('{B64_FAKE}','base64');require(s)\" "
PINNED_STATE = {"source": {"repoCommit": snapshot.PINNED_COMMIT + "6d478f9"}}


def settings(hooks: dict) -> dict:
    return {"includeCoAuthoredBy": False, "hooks": hooks}


SAMPLE = settings(
    {
        "PreToolUse": [
            {
                "id": "pre:bash:dispatcher",
                "matcher": "Bash",
                "description": "Bash preflight | quality",
                "hooks": [
                    {
                        "type": "command",
                        "command": BOOT + "node scripts/hooks/pre-bash-dispatcher.js",
                    }
                ],
            },
            {
                "id": "pre:observe",
                "matcher": ".*",
                "description": "Capture observations",
                "hooks": [
                    {
                        "type": "command",
                        "command": BOOT
                        + "node scripts/hooks/run-with-flags.js pre:observe "
                        "scripts/hooks/observe-runner.js standard,strict",
                        "timeout": 30,
                        "async": True,
                    }
                ],
            },
        ],
        "Stop": [
            {
                "description": "Python hook",
                "hooks": [{"type": "command", "command": "python3 /x/tool.py --run"}],
            }
        ],
    }
)


def write_json(path: Path, data: object) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return path


def make_install(root: Path, data: object = SAMPLE, state: object = PINNED_STATE) -> Path:
    claude = root / ".claude"
    write_json(claude / "settings.json", data)
    if state is not None:
        write_json(claude / "ecc" / "install-state.json", state)
    return claude


# --- parsing -------------------------------------------------------------


def test_hook_script_takes_last_hook_script_in_command():
    cmd = SAMPLE["hooks"]["PreToolUse"][1]["hooks"][0]["command"]
    assert snapshot.hook_script(cmd) == "observe-runner.js"


def test_hook_script_falls_back_to_program_and_argument():
    assert snapshot.hook_script("python3 /x/tool.py --run") == "python3 /x/tool.py"
    assert snapshot.hook_script("") == "-"


def test_hook_profiles_reads_trailing_profile_list():
    cmd = SAMPLE["hooks"]["PreToolUse"][1]["hooks"][0]["command"]
    assert snapshot.hook_profiles(cmd) == "standard,strict"
    assert snapshot.hook_profiles("node scripts/hooks/pre-bash-dispatcher.js") == "all"


def test_hook_rows_lists_every_hook_in_order():
    rows = snapshot.hook_rows(SAMPLE)
    assert [r.event for r in rows] == ["PreToolUse", "PreToolUse", "Stop"]
    assert rows[1].matcher == ".*"
    assert rows[1].timeout == "30"
    assert rows[1].is_async is True
    assert rows[2].matcher == "*"
    assert rows[2].hook_id == "-"


def test_hook_rows_skips_entries_of_wrong_shape():
    odd = {"hooks": {"A": "not a list", "B": ["not a dict", {"hooks": ["x", {"command": "c"}]}]}}
    assert [r.event for r in snapshot.hook_rows(odd)] == ["B"]
    assert snapshot.hook_rows({"hooks": []}) == []


def test_render_markdown_escapes_pipes_counts_hooks_and_shortens():
    rows = snapshot.hook_rows(SAMPLE)
    long_row = rows[0].__class__(**{**rows[0].__dict__, "description": snapshot.shorten("w " * 80)})
    text = snapshot.render_markdown([*rows, long_row], "c05b2d6614f6")
    assert "4 hooks" in text
    assert "c05b2d6614f6" in text
    assert "Bash preflight \\| quality" in text
    assert long_row.description.endswith("...")
    assert len(long_row.description) <= snapshot.MAX_DESCRIPTION
    assert text.endswith("\n")


# --- path rewrite --------------------------------------------------------


def test_normalize_claude_dir_rewrites_plain_and_base64_paths():
    raw = f"x /tmp/fake/.claude/scripts y '{B64_FAKE}' z"
    out, count = snapshot.normalize_claude_dir(raw, "/tmp/fake/.claude", "/root/.claude")
    assert count == 2
    assert "/tmp/fake" not in out
    assert B64_ROOT in out
    assert "/root/.claude/scripts" in out


def test_normalize_claude_dir_leaves_longer_paths_and_tokens_alone():
    raw = f"/tmp/fake/.claude.json /tmp/fake/.claude-x {B64_FAKE}QQ"
    out, count = snapshot.normalize_claude_dir(raw, "/tmp/fake/.claude", "/root/.claude")
    assert (out, count) == (raw, 0)


def test_normalize_claude_dir_is_noop_when_dirs_match():
    raw = f"{B64_FAKE} /tmp/fake/.claude"
    assert snapshot.normalize_claude_dir(raw, "/tmp/fake/.claude", "/tmp/fake/.claude") == (raw, 0)


def test_install_commit_handles_missing_and_malformed_state(tmp_path):
    assert snapshot.install_commit(tmp_path) == "unknown"
    write_json(tmp_path / "ecc" / "install-state.json", ["not", "a", "dict"])
    assert snapshot.install_commit(tmp_path) == "unknown"


# --- main ----------------------------------------------------------------


def test_main_writes_copy_and_hook_list(tmp_path):
    claude = tmp_path / "home" / ".claude"
    b64_real = base64.b64encode(str(claude).encode()).decode()
    make_install(tmp_path / "home", json.loads(json.dumps(SAMPLE).replace(B64_FAKE, b64_real)))
    out = tmp_path / "repo" / ".claude" / "ecc-snapshot"
    rc = snapshot.main(["--claude-dir", str(claude), "--out", str(out), "--as", "/root/.claude"])
    assert rc == 0
    copied = (out / "user-settings.json").read_text(encoding="utf-8")
    assert len(json.loads(copied)["hooks"]["PreToolUse"]) == 2
    assert b64_real not in copied
    assert B64_ROOT in copied
    hooks_md = (out / "hooks.md").read_text(encoding="utf-8")
    assert "observe-runner.js" in hooks_md
    assert snapshot.PINNED_COMMIT in hooks_md
    assert not [p for p in out.iterdir() if p.name.startswith(".")]  # no temp files left


def test_main_warns_when_as_rewrites_nothing(tmp_path, capsys):
    claude = make_install(tmp_path)
    rc = snapshot.main(["--claude-dir", str(claude), "--out", str(tmp_path / "o"), "--as", "/x"])
    assert rc == 0
    assert "nothing rewritten" in capsys.readouterr().err


def test_main_refuses_unpinned_install_unless_forced(tmp_path, capsys):
    claude = make_install(tmp_path, state={"source": {"repoCommit": "794513ac4b18"}})
    args = ["--claude-dir", str(claude), "--out", str(tmp_path / "o")]
    assert snapshot.main(args) == 2
    assert "not the pinned" in capsys.readouterr().err
    assert not (tmp_path / "o").exists()
    assert snapshot.main([*args, "--force"]) == 0


def test_main_check_reports_missing_drift_and_match(tmp_path, capsys):
    claude = make_install(tmp_path)
    out = tmp_path / "snap"
    args = ["--claude-dir", str(claude), "--out", str(out)]
    assert snapshot.main([*args, "--check"]) == 1
    assert "differs: user-settings.json, hooks.md" in capsys.readouterr().out
    assert snapshot.main(args) == 0
    assert snapshot.main([*args, "--check"]) == 0
    write_json(claude / "settings.json", settings({}))
    assert snapshot.main([*args, "--check"]) == 1


def test_main_refuses_keys_that_may_hold_secrets(tmp_path, capsys):
    data = {**SAMPLE, "env": {"API_TOKEN": "fake-value-123"}}
    claude = make_install(tmp_path, data)
    out = tmp_path / "o"
    assert snapshot.main(["--claude-dir", str(claude), "--out", str(out)]) == 2
    err = capsys.readouterr().err
    assert "env" in err
    assert "fake-value-123" not in err
    assert not out.exists()


def test_main_refuses_to_write_through_symlink(tmp_path, capsys):
    claude = make_install(tmp_path)
    out = tmp_path / "o"
    out.mkdir()
    victim = tmp_path / "victim.txt"
    victim.write_text("keep", encoding="utf-8")
    (out / "user-settings.json").symlink_to(victim)
    assert snapshot.main(["--claude-dir", str(claude), "--out", str(out)]) == 2
    assert "symlink" in capsys.readouterr().err
    assert victim.read_text(encoding="utf-8") == "keep"


def test_main_fails_cleanly_without_settings(tmp_path, capsys):
    rc = snapshot.main(["--claude-dir", str(tmp_path / "none"), "--out", str(tmp_path / "o")])
    assert rc == 2
    assert "not found" in capsys.readouterr().err


def test_main_rejects_invalid_or_non_object_json(tmp_path, capsys):
    claude = tmp_path / ".claude"
    claude.mkdir()
    args = ["--claude-dir", str(claude), "--out", str(tmp_path / "o")]
    (claude / "settings.json").write_text("{not json", encoding="utf-8")
    assert snapshot.main(args) == 2
    assert "invalid JSON" in capsys.readouterr().err
    (claude / "settings.json").write_text("[]", encoding="utf-8")
    assert snapshot.main(args) == 2
    assert "expected a JSON object" in capsys.readouterr().err
    (claude / "settings.json").write_bytes(b"\xff\xfe{}")
    assert snapshot.main(args) == 2


def test_main_reports_unwritable_output_as_exit_2(tmp_path, capsys):
    claude = make_install(tmp_path)
    blocker = tmp_path / "file"
    blocker.write_text("x", encoding="utf-8")
    assert snapshot.main(["--claude-dir", str(claude), "--out", str(blocker / "sub")]) == 2
    assert "cannot write" in capsys.readouterr().err
