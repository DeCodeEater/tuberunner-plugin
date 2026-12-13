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


class _FakeClient:
    def __init__(self, responses: list[dict] | None = None) -> None:
        self.calls: list[tuple[str, dict | None]] = []
        self._responses = list(responses or [])

    def get_json(self, url: str, params: dict | None = None) -> dict:
        self.calls.append((url, params))
        if self._responses:
            return self._responses.pop(0)
        return {}

    def post_json(self, url: str, body: dict) -> dict:
        raise AssertionError("unexpected post_json")

    def get_text(self, url: str) -> str:
        raise AssertionError("unexpected get_text")


def test_list_authenticated_channels(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("TUBERUNNER_HOME", str(tmp_path))
    assert youtube.list_authenticated_channels() == []
    tokens = tmp_path / "tokens"
    tokens.mkdir(parents=True)
    (tokens / "bravo.json").write_text("{}", encoding="utf-8")
    (tokens / "alpha.json").write_text("{}", encoding="utf-8")
    (tokens / "readme.txt").write_text("ignore", encoding="utf-8")
    assert youtube.list_authenticated_channels() == ["alpha", "bravo"]


def test_fetch_channel_overview_and_comparison() -> None:
    channel_resp = {
        "items": [
            {
                "id": "UC123",
                "snippet": {"title": "Test", "publishedAt": "2024-01-01T00:00:00Z"},
                "contentDetails": {"relatedPlaylists": {"uploads": "UU123"}},
                "statistics": {"subscriberCount": "100", "viewCount": "5000"},
            }
        ]
    }
    analytics_resp = {
        "columnHeaders": [{"name": "views"}, {"name": "likes"}],
        "rows": [[200, 10]],
    }
    client = _FakeClient([channel_resp, analytics_resp])
    ov = youtube.fetch_channel_overview(client, "2026-11-01", "2026-11-28")
    assert ov["channel"]["id"] == "UC123"
    assert ov["metrics"] == {"views": 200, "likes": 10}

    p1 = {"columnHeaders": [{"name": "views"}, {"name": "likes"}], "rows": [[0, 10]]}
    p2 = {"columnHeaders": [{"name": "views"}, {"name": "likes"}], "rows": [[100, 15]]}
    comp_client = _FakeClient([p1, p2])
    comp = youtube.fetch_period_comparison(comp_client, "2026-10-01", "2026-10-28", "2026-11-01", "2026-11-28")
    assert comp["changes"]["views"] == {"delta": 100.0, "pct_change": None}
    assert comp["changes"]["likes"] == {"delta": 5.0, "pct_change": 50.0}


def test_fetch_demographics_geography_subscribers_search_and_engagement() -> None:
    demo_resp = {
        "columnHeaders": [{"name": "ageGroup"}, {"name": "gender"}, {"name": "viewerPercentage"}],
        "rows": [["age25-34", "male", 62.5]],
    }
    geo_resp = {
        "columnHeaders": [{"name": "country"}, {"name": "views"}],
        "rows": [["US", 400]],
    }
    sub_resp = {
        "columnHeaders": [{"name": "subscribedStatus"}, {"name": "views"}],
        "rows": [["SUBSCRIBED", 150], ["UNSUBSCRIBED", 250]],
    }
    search_resp = {
        "columnHeaders": [{"name": "insightTrafficSourceDetail"}, {"name": "views"}],
        "rows": [["ancient egypt", 90]],
    }
    eng_zero = {
        "columnHeaders": [{"name": "views"}, {"name": "likes"}, {"name": "comments"}, {"name": "shares"}, {"name": "subscribersGained"}, {"name": "subscribersLost"}],
        "rows": [[0, 0, 0, 0, 2, 1]],
    }
    eng_nonzero = {
        "columnHeaders": [{"name": "views"}, {"name": "likes"}, {"name": "comments"}, {"name": "shares"}, {"name": "subscribersGained"}, {"name": "subscribersLost"}],
        "rows": [[1000, 50, 10, 5, 12, 2]],
    }

    client = _FakeClient([demo_resp, geo_resp, sub_resp, search_resp, eng_zero, eng_nonzero])
    assert youtube.fetch_demographics(client, "2026-11-01", "2026-11-28") == [
        {"ageGroup": "age25-34", "gender": "male", "viewerPercentage": 62.5}
    ]
    assert client.calls[0][1]["dimensions"] == "ageGroup,gender"
    assert "filters" not in client.calls[0][1]

    assert youtube.fetch_geography(client, "2026-11-01", "2026-11-28", video_id="dQw4w9WgXcQ", limit=10) == [
        {"country": "US", "views": 400}
    ]
    assert client.calls[1][1]["filters"] == "video==dQw4w9WgXcQ"
    assert client.calls[1][1]["maxResults"] == 10

    assert len(youtube.fetch_subscriber_analytics(client, "2026-11-01", "2026-11-28", video_id="https://youtu.be/dQw4w9WgXcQ")) == 2
    assert client.calls[2][1]["filters"] == "video==dQw4w9WgXcQ"

    assert youtube.fetch_search_terms(client, "2026-11-01", "2026-11-28", video_id="dQw4w9WgXcQ", limit=5) == [
        {"insightTrafficSourceDetail": "ancient egypt", "views": 90}
    ]
    assert client.calls[3][1]["filters"] == "video==dQw4w9WgXcQ;insightTrafficSourceType==YT_SEARCH"

    z = youtube.fetch_engagement_metrics(client, "2026-11-01", "2026-11-28")
    assert z["rates"] == {"like_rate": 0.0, "comment_rate": 0.0, "share_rate": 0.0, "net_subscribers": 1}

    nz = youtube.fetch_engagement_metrics(client, "2026-11-01", "2026-11-28", video_id="dQw4w9WgXcQ")
    assert nz["video_id"] == "dQw4w9WgXcQ"
    assert nz["rates"] == {"like_rate": 0.05, "comment_rate": 0.01, "share_rate": 0.005, "net_subscribers": 10}
