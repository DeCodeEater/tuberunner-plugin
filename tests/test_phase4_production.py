"""Phase 4 tests: physical editing checks, agents, and core CLI wiring."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from tuberunner.editing import _common, check

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_check_exports_physical_qc_only() -> None:
    assert set(check.__all__) == {"check_media", "main"}
    assert not hasattr(check, "MAX_CLIP_S")
    assert not hasattr(check, "_check_copyright_cuts")


def test_agents_frontmatter_and_limits() -> None:
    agent_files = sorted((REPO_ROOT / "agents").glob("*.md"))
    assert [af.name for af in agent_files] == ["script-reviewer.md", "video-editor.md"]
    for af in agent_files:
        text = af.read_text(encoding="utf-8")
        assert text.startswith("---\n")
        _, fm, body = text.split("---\n", 2)
        meta = yaml.safe_load(fm)
        assert len(meta["name"]) <= 64
        assert len(meta["description"]) <= 1_024
        assert len(body.encode("utf-8")) < 24_000


@pytest.mark.parametrize(
    "args",
    [
        ["edit", "--help"],
        ["edit", "check", "--help"],
        ["edit", "tts", "--help"],
        ["edit", "probe", "--help"],
        ["edit", "frames", "--help"],
        ["edit", "render", "--help"],
    ],
)
def test_cli_help_for_phase4_commands(args: list[str]) -> None:
    res = subprocess.run(
        [sys.executable, "-m", "tuberunner.cli", *args],
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 0, res.stderr


@pytest.mark.parametrize(
    "args",
    [
        ["watch", "--help"],
        ["subtitles", "--help"],
        ["edit", "chatcut-check", "--help"],
        ["edit", "shots", "--help"],
    ],
)
def test_removed_movie_recap_commands_fail(args: list[str]) -> None:
    res = subprocess.run(
        [sys.executable, "-m", "tuberunner.cli", *args],
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode != 0


def test_hwaccel_input_args_and_decode_fallback(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("TUBERUNNER_NO_HWACCEL", raising=False)
    args = _common.hwaccel_input_args()
    assert args in (["-hwaccel", "d3d11va"], ["-hwaccel", "auto"])

    monkeypatch.setenv("TUBERUNNER_NO_HWACCEL", "1")
    assert _common.hwaccel_input_args() == []
    monkeypatch.delenv("TUBERUNNER_NO_HWACCEL", raising=False)

    calls: list[list[str]] = []

    def fake_run(cmd, **_kwargs):
        calls.append(list(cmd))
        rc = 1 if "-hwaccel" in cmd else 0
        return subprocess.CompletedProcess(cmd, rc, stdout="", stderr="hwaccel failed" if rc else "")

    monkeypatch.setattr(_common, "run_cmd", fake_run)
    res = _common.run_ffmpeg_decode(["-version"], check=True)
    assert res.returncode == 0
    assert len(calls) == 2
    assert "-hwaccel" in calls[0]
    assert "-hwaccel" not in calls[1]
