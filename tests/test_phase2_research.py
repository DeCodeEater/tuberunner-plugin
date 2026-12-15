"""Phase 2 tests: reference video analyzer, competitor research tools, and CLI wiring."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from tuberunner.research import (
    audio_bgm,
    gemini_watch,
    metadata,
    reference,
    resolve_research_dir,
    scripts,
    thumbnails,
    titles,
    videos,
)
from tuberunner.config import init_workspace


def test_resolve_research_dir_uses_channel_yaml(tmp_path: Path) -> None:
    init_workspace(tmp_path, name="Test Channel", niche="tech", fmt="shorts")
    assert resolve_research_dir("titles", tmp_path) == (tmp_path / "research" / "titles").resolve()


def test_reference_scdet_and_shot_stats() -> None:
    stderr = (
        "lavfi.scd.score: 14.5, lavfi.scd.time: 1.2\n"
        "lavfi.scd.score: 12.0, lavfi.scd.time: 3.4\n"
    )
    scores = reference.parse_scdet(stderr, duration=6.0)
    assert scores == [[1.2, 14.5], [3.4, 12.0]]

    cuts, windows = reference.detect_cuts(scores, fps=24.0)
    assert cuts == [1.2, 3.4]
    assert windows == []

    stats = reference.shot_stats(cuts, duration=6.0)
    assert stats["shot_count"] == 3
    assert stats["median_s"] == 2.2
    assert stats["cuts_per_min"] == 20.0


def test_reference_ebur128_and_silences() -> None:
    stderr = (
        "t: 0.5   M: -14.0 S: -13.5\n"
        "t: 1.5   M: -15.0 S: -14.5\n"
        "silence_start: 1.0\n"
        "silence_end: 1.5\n"
        "Summary:\n"
        "  I: -14.2 LUFS\n"
        "  LRA: 4.5 LU\n"
        "  True peak:\n"
        "    Peak: -1.3 dBFS\n"
    )
    ebu = reference.parse_ebur128(stderr, duration=2.0)
    assert ebu is not None
    assert ebu["integrated_lufs"] == -14.2
    assert ebu["lra_lu"] == 4.5
    assert ebu["true_peak_dbtp"] == -1.3

    silences = reference.parse_silences(stderr, duration=2.0)
    assert silences == [[1.0, 1.5]]


def test_scripts_json3_and_vtt_parsing() -> None:
    payload = json.dumps(
        {
            "events": [
                {"tStartMs": 0, "segs": [{"utf8": "Hello world", "tOffsetMs": 200}]},
                {"tStartMs": 2500, "segs": [{"utf8": "[Music] Next line!", "tOffsetMs": 300}]},
            ]
        }
    )
    text = scripts.parse_json3_transcript(payload)
    assert "Hello world" in text
    assert "Next line!" in text
    assert "[Music]" not in text

    vtt = "WEBVTT\n\n00:00:00.000 --> 00:00:01.000\nFirst line\n\n00:00:01.000 --> 00:00:02.000\nSecond line\n"
    parsed_vtt = scripts.parse_vtt_transcript(vtt)
    assert "First line" in parsed_vtt
    assert "Second line" in parsed_vtt


def test_thumbnails_and_titles_helpers() -> None:
    assert thumbnails.slugify_title("Top 10 Gadgets (2026)!") == "top-10-gadgets-2026"
    urls = thumbnails.build_thumbnail_candidate_urls("abc123def45")
    assert urls[0].endswith("/abc123def45/maxresdefault.jpg")

    norm = titles.normalize_title("Why THIS Phone Changed Everything")
    assert "Why THIS Phone Changed Everything" == norm
    analysis = titles.analyze_title(norm)
    assert analysis["word_count"] == 5
    assert "THIS" in analysis["all_caps_words"]
    assert analysis["opener_type"] == "question"
    assert analysis["archetype"] == "question_curiosity"

    assert titles.analyze_title("How to Build a Home Lab in 2026")["archetype"] == "how_to_guide"
    assert titles.analyze_title("7 Mistakes Ruining Your Mix")["archetype"] == "listicle_or_ranked"
    assert titles.analyze_title("MacBook Air vs Pro: Which Should You Buy?")["archetype"] == "comparison_vs"
    assert titles.analyze_title("Stop Doing This Before Every Upload")["archetype"] == "warning_or_mistake"
    assert titles.analyze_title("I Tried Editing Without a Mouse for 7 Days")["archetype"] == "challenge_or_experiment"


def test_videos_and_metadata_helpers() -> None:
    assert videos.normalize_channel_base_url("https://www.youtube.com/@Demo/shorts/") == "https://www.youtube.com/@Demo"
    assert videos.build_tab_urls("https://www.youtube.com/@Demo", "shorts") == [
        ("shorts", "https://www.youtube.com/@Demo/shorts")
    ]
    assert videos.derive_channel_slug("https://www.youtube.com/@DemoChannel") == "demochannel"
    assert videos.load_analyze_reference_fn() is reference.analyze_reference

    compacted = metadata.compact_metadata(
        {"id": "xyz", "title": "T", "tags": ["a", "b"], "extra_field": "ignored"}
    )
    assert compacted["id"] == "xyz"
    assert compacted["tags"] == ["a", "b"]
    assert "extra_field" not in compacted


def test_audio_bgm_runs_helper() -> None:
    mask = np.array([False, True, True, False, True])
    assert audio_bgm._runs(mask) == [(1, 3), (4, 5)]


def test_gemini_watch_build_request_and_answer() -> None:
    body = gemini_watch.build_request(
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        "Summarize pacing",
        start=0,
        end=30,
        fps=2,
        resolution="low",
    )
    assert body["contents"][0]["parts"][0]["fileData"]["fileUri"].endswith("dQw4w9WgXcQ")
    assert body["generationConfig"]["mediaResolution"] == "MEDIA_RESOLUTION_LOW"

    ans = gemini_watch.answer_text(
        {"candidates": [{"content": {"parts": [{"text": "Cut at 0:02"}]}}]}
    )
    assert ans == "Cut at 0:02"


@pytest.mark.parametrize(
    "args",
    [
        ["analyze", "--help"],
        ["research", "--help"],
        ["research", "titles", "--help"],
        ["research", "thumbnails", "--help"],
        ["research", "metadata", "--help"],
        ["research", "scripts", "--help"],
        ["research", "videos", "--help"],
        ["research", "audio-bgm", "--help"],
        ["research", "gemini-watch", "--help"],
    ],
)
def test_cli_help_for_phase2_commands(args: list[str]) -> None:
    res = subprocess.run(
        [sys.executable, "-m", "tuberunner.cli", *args],
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 0, res.stderr


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg required")
def test_reference_contact_sheet_uses_fast_input_seek(tmp_path: Path) -> None:
    video = tmp_path / "sample.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            "testsrc2=size=320x180:rate=24:duration=3",
            "-c:v",
            "libx264",
            "-preset",
            "ultrafast",
            "-pix_fmt",
            "yuv420p",
            str(video),
        ],
        check=True,
    )
    out = tmp_path / "sheet.jpg"
    res = reference.render_contact_sheet(video, out, duration=3.0, cols=2, rows=2, cell_width=160)
    assert out.is_file()
    assert res["grid"] == "2x2"
    assert len(res["tile_times_s"]) == 4
