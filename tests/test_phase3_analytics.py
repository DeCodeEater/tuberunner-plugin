"""Phase 3 tests: YouTube analytics workspace resolution, retention analysis, and post-mortems."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from tuberunner.analytics import youtube
from tuberunner.config import init_workspace


def test_parse_video_id_formats() -> None:
    assert youtube.parse_video_id("https://www.youtube.com/watch?v=dQw4w9WgXcQ") == "dQw4w9WgXcQ"
    assert youtube.parse_video_id("https://youtube.com/shorts/abc123XYZ_-") == "abc123XYZ_-"
    assert youtube.parse_video_id("https://youtu.be/dQw4w9WgXcQ") == "dQw4w9WgXcQ"
    assert youtube.parse_video_id("dQw4w9WgXcQ") == "dQw4w9WgXcQ"


def test_project_context_from_workspace(tmp_path: Path) -> None:
    init_workspace(tmp_path, name="Test Channel", niche="tech", fmt="shorts")
    proj = tmp_path / "projects" / "my-short"
    proj.mkdir(parents=True)
    ctx = youtube.project_context(proj)
    assert ctx["channel"] == "test-channel"
    assert ctx["format"] == "short"
    assert ctx["name"] == "my-short"
    assert ctx["channel_dir"] == tmp_path.resolve()


def test_link_and_postmortem_offline(tmp_path: Path) -> None:
    init_workspace(tmp_path, name="Test Channel", niche="tech", fmt="shorts")
    proj = tmp_path / "projects" / "my-short"
    proj.mkdir(parents=True)

    assert youtube.main(["link", str(proj), "https://youtu.be/dQw4w9WgXcQ"]) == 0
    linked = json.loads((proj / "youtube.json").read_text(encoding="utf-8"))
    assert linked["video_id"] == "dQw4w9WgXcQ"

    # Write a fake analytics/latest.json snapshot
    analytics_dir = tmp_path / "analytics"
    analytics_dir.mkdir(parents=True, exist_ok=True)
    retention = [
        {"ratio": 0.0, "watch": 1.0, "rel": 1.0},
        {"ratio": 0.05, "watch": 0.95, "rel": 0.95},
        {"ratio": 0.25, "watch": 0.80, "rel": 0.80},
        {"ratio": 0.50, "watch": 0.60, "rel": 0.60},
        {"ratio": 0.90, "watch": 0.55, "rel": 0.55},
    ]
    snap = {
        "pulled": "2026-12-13",
        "channel": {"id": "UC123", "title": "Test Channel"},
        "videos": [
            {
                "id": "dQw4w9WgXcQ",
                "title": "Sample Short",
                "published": "2026-12-10T12:00:00Z",
                "privacy": "public",
                "duration": 45,
                "analytics": {
                    "views": 1200,
                    "estimatedMinutesWatched": 750,
                    "averageViewDuration": 37,
                    "averageViewPercentage": 82.0,
                    "likes": 90,
                    "comments": 12,
                    "shares": 8,
                    "subscribersGained": 15,
                    "subscribersLost": 1,
                },
                "retention": retention,
                "traffic": {"SHORTS": {"views": 1100, "estimatedMinutesWatched": 700}},
            }
        ],
    }
    (analytics_dir / "latest.json").write_text(json.dumps(snap), encoding="utf-8")

    assert youtube.main(["postmortem", str(proj)]) == 0
    pm = proj / "POSTMORTEM.md"
    assert pm.is_file()
    content = pm.read_text(encoding="utf-8")
    assert "Sample Short" in content
    assert youtube.GEN_START in content
    assert youtube.GEN_END in content


def test_cli_analytics_help() -> None:
    res = subprocess.run(
        [sys.executable, "-m", "tuberunner.cli", "analytics", "--help"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 0, res.stderr
