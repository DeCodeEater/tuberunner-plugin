"""Phase 4 tests: editing checks, ChatCut checker, watch joiner, agents, and CLI wiring."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from tuberunner.editing import chatcut_check, check
from tuberunner.watch import join as watch_join

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_duplicate_and_rewind_checks() -> None:
    clips = [
        {"id": "c1", "source": "film.mp4", "in": 10.0, "out": 12.0, "tl_in": 0.0, "tl_out": 2.0},
        {"id": "c2", "source": "film.mp4", "in": 11.0, "out": 13.0, "tl_in": 2.0, "tl_out": 4.0},
    ]
    dups = check._check_duplicate_clips(clips)
    assert dups, "Expected overlapping source intervals to be flagged as DUP"

    rewind_clips = [
        {"id": "c1", "source": "film.mp4", "in": 20.0, "out": 22.0, "tl_in": 0.0, "tl_out": 2.0},
        {"id": "c2", "source": "film.mp4", "in": 18.0, "out": 19.8, "tl_in": 2.0, "tl_out": 3.8},
    ]
    rewinds = check._check_rewinds(rewind_clips)
    assert rewinds, "Expected later-then-earlier source intervals to be flagged as REWIND"


def test_chatcut_check_clean_project(tmp_path: Path) -> None:
    proj = tmp_path / "demo.chatcutproject"
    (proj / "assets" / "video").mkdir(parents=True)
    (proj / "timelines").mkdir(parents=True)

    asset_file = tmp_path / "source_movie.mp4"
    asset_file.write_bytes(b"")
    (proj / "assets" / "video" / "v1.json").write_text(
        json.dumps({"id": "v1", "path": str(asset_file)}),
        encoding="utf-8",
    )

    timeline = {
        "id": "tl1",
        "fps": 30,
        "videoItems": [
            {
                "id": "item1",
                "assetId": "v1",
                "trackId": "V1",
                "startFrame": 0,
                "durationFrames": 60,
                "sourceIn": 1_000_000,
            },
            {
                "id": "item2",
                "assetId": "v1",
                "trackId": "V1",
                "startFrame": 60,
                "durationFrames": 60,
                "sourceIn": 5_000_000,
            },
        ],
    }
    (proj / "timelines" / "tl1.json").write_text(json.dumps(timeline), encoding="utf-8")

    rc = chatcut_check.main([str(proj), "--json"])
    assert rc == 0


def test_watch_join_cells() -> None:
    row = "| 0.0 | 5.5 | Hero enters | Hero | \"Hello\" | 1.2s wide | Establishes scene | [observed] |"
    parsed = watch_join.cells(row)
    assert parsed[0] == "0.0"
    assert parsed[2] == "Hero enters"
    assert parsed[-1] == "[observed]"


def test_agents_frontmatter_and_limits() -> None:
    agent_files = sorted((REPO_ROOT / "agents").glob("*.md"))
    assert len(agent_files) == 3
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
        ["edit", "chatcut-check", "--help"],
        ["edit", "check", "--help"],
        ["edit", "tts", "--help"],
        ["edit", "probe", "--help"],
        ["edit", "frames", "--help"],
        ["edit", "shots", "--help"],
        ["edit", "render", "--help"],
        ["watch", "--help"],
        ["subtitles", "--help"],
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
