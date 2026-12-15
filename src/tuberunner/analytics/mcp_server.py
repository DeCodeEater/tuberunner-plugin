"""Read-only YouTube Analytics MCP server for TubeRunner."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any, Callable

from mcp.server.mcpserver import MCPServer

from tuberunner.analytics import youtube
from tuberunner.config import load_config

mcp = MCPServer("tuberunner-youtube-analytics")


def _json_text(data: Any) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False)


def _resolve_channel(
    channel: str | None = None,
    workspace_dir: str | None = None,
) -> str:
    if channel:
        return channel
    if workspace_dir:
        ws = youtube._find_workspace_root(Path(workspace_dir))
        if ws is not None:
            return load_config(ws).slug
    env_ch = os.environ.get("TUBERUNNER_CHANNEL")
    if env_ch:
        return env_ch
    ws = youtube._find_workspace_root(Path.cwd())
    if ws is not None:
        return load_config(ws).slug
    channels = youtube.list_authenticated_channels()
    if len(channels) == 1:
        return channels[0]
    if not channels:
        raise ValueError(
            "No authenticated YouTube channels found. "
            "Run `tuberunner analytics auth --channel <slug>` first."
        )
    raise ValueError(
        f"Multiple authenticated channels found ({', '.join(channels)}). "
        "Pass `channel`, `workspace_dir`, or set TUBERUNNER_CHANNEL."
    )


def _get_client(
    channel: str | None = None,
    workspace_dir: str | None = None,
) -> tuple[str, youtube.GoogleClient]:
    slug = _resolve_channel(channel, workspace_dir=workspace_dir)
    creds = youtube.load_credentials(slug, interactive=False)
    return slug, youtube.GoogleClient(creds)


def _resolve_range(
    start_date: str | None, end_date: str | None, days: int
) -> tuple[str, str]:
    default_start, default_end = youtube.default_date_range(days=days)
    return start_date or default_start, end_date or default_end


def _run_tool(fn: Callable[[], Any]) -> str:
    try:
        return _json_text(fn())
    except (Exception, SystemExit) as exc:
        msg = str(exc) if str(exc) else type(exc).__name__
        return _json_text({"error": msg})


@mcp.tool()
def check_auth_status(
    channel: str | None = None,
    workspace_dir: str | None = None,
) -> str:
    """Check whether TubeRunner has valid read-only YouTube Analytics OAuth tokens."""

    def _op() -> dict[str, Any]:
        channels = youtube.list_authenticated_channels()
        config_path = str(youtube.config_dir())
        if not channels and not channel:
            return {
                "authenticated": False,
                "config_dir": config_path,
                "channels": [],
                "message": "No authenticated channels. Run `tuberunner analytics auth --channel <slug>`.",
            }
        slug = _resolve_channel(channel, workspace_dir=workspace_dir)
        creds = youtube.load_credentials(slug, interactive=False)
        info = youtube.fetch_channel(youtube.GoogleClient(creds))
        return {
            "authenticated": True,
            "channel_slug": slug,
            "channel": info,
            "available_channels": channels,
            "config_dir": config_path,
        }

    return _run_tool(_op)


@mcp.tool()
def get_channel_info(
    channel: str | None = None,
    workspace_dir: str | None = None,
) -> str:
    """Get basic channel metadata, subscriber count, and lifetime view count."""

    def _op() -> dict[str, Any]:
        slug, client = _get_client(channel) if workspace_dir is None else _get_client(channel, workspace_dir)
        return {"channel_slug": slug, "channel": youtube.fetch_channel(client)}

    return _run_tool(_op)


@mcp.tool()
def get_channel_videos(
    limit: int = 20,
    channel: str | None = None,
    workspace_dir: str | None = None,
) -> str:
    """List recent uploaded videos for the channel with duration and public statistics."""

    def _op() -> dict[str, Any]:
        slug, client = _get_client(channel) if workspace_dir is None else _get_client(channel, workspace_dir)
        info = youtube.fetch_channel(client)
        videos = youtube.fetch_videos(client, info["uploads"])
        capped = max(1, min(limit, 200))
        return {
            "channel_slug": slug,
            "total_uploads": len(videos),
            "videos": videos[:capped],
        }

    return _run_tool(_op)


@mcp.tool()
def get_channel_overview(
    start_date: str | None = None,
    end_date: str | None = None,
    days: int = 28,
    channel: str | None = None,
    workspace_dir: str | None = None,
) -> str:
    """Get channel overview and aggregate analytics metrics for a date range."""

    def _op() -> dict[str, Any]:
        slug, client = _get_client(channel) if workspace_dir is None else _get_client(channel, workspace_dir)
        start, end = _resolve_range(start_date, end_date, days)
        res = youtube.fetch_channel_overview(client, start, end)
        res["channel_slug"] = slug
        return res

    return _run_tool(_op)


@mcp.tool()
def get_comparison_metrics(
    period1_start: str,
    period1_end: str,
    period2_start: str,
    period2_end: str,
    channel: str | None = None,
    workspace_dir: str | None = None,
) -> str:
    """Compare channel analytics metrics between two date ranges (YYYY-MM-DD)."""

    def _op() -> dict[str, Any]:
        slug, client = _get_client(channel) if workspace_dir is None else _get_client(channel, workspace_dir)
        res = youtube.fetch_period_comparison(
            client, period1_start, period1_end, period2_start, period2_end
        )
        res["channel_slug"] = slug
        return res

    return _run_tool(_op)


@mcp.tool()
def get_video_demographics(
    start_date: str | None = None,
    end_date: str | None = None,
    days: int = 28,
    video_id: str | None = None,
    channel: str | None = None,
    workspace_dir: str | None = None,
) -> str:
    """Get viewer age and gender breakdown for the channel or a specific video."""

    def _op() -> dict[str, Any]:
        slug, client = _get_client(channel) if workspace_dir is None else _get_client(channel, workspace_dir)
        start, end = _resolve_range(start_date, end_date, days)
        rows = youtube.fetch_demographics(client, start, end, video_id=video_id)
        return {
            "channel_slug": slug,
            "range": [start, end],
            "video_id": youtube.parse_video_id(video_id) if video_id else None,
            "demographics": rows,
        }

    return _run_tool(_op)


@mcp.tool()
def get_geographic_distribution(
    start_date: str | None = None,
    end_date: str | None = None,
    days: int = 28,
    video_id: str | None = None,
    limit: int = 25,
    channel: str | None = None,
    workspace_dir: str | None = None,
) -> str:
    """Get top viewer countries by views and watch time for the channel or a video."""

    def _op() -> dict[str, Any]:
        slug, client = _get_client(channel) if workspace_dir is None else _get_client(channel, workspace_dir)
        start, end = _resolve_range(start_date, end_date, days)
        rows = youtube.fetch_geography(
            client, start, end, video_id=video_id, limit=limit
        )
        return {
            "channel_slug": slug,
            "range": [start, end],
            "video_id": youtube.parse_video_id(video_id) if video_id else None,
            "countries": rows,
        }

    return _run_tool(_op)


@mcp.tool()
def get_subscriber_analytics(
    start_date: str | None = None,
    end_date: str | None = None,
    days: int = 28,
    video_id: str | None = None,
    channel: str | None = None,
    workspace_dir: str | None = None,
) -> str:
    """Get views and watch time split between subscribed and unsubscribed viewers."""

    def _op() -> dict[str, Any]:
        slug, client = _get_client(channel) if workspace_dir is None else _get_client(channel, workspace_dir)
        start, end = _resolve_range(start_date, end_date, days)
        rows = youtube.fetch_subscriber_analytics(client, start, end, video_id=video_id)
        return {
            "channel_slug": slug,
            "range": [start, end],
            "video_id": youtube.parse_video_id(video_id) if video_id else None,
            "subscriber_breakdown": rows,
        }

    return _run_tool(_op)


@mcp.tool()
def get_traffic_sources(
    video_id: str,
    start_date: str | None = None,
    end_date: str | None = None,
    days: int = 28,
    channel: str | None = None,
    workspace_dir: str | None = None,
) -> str:
    """Get traffic source breakdown (e.g., Shorts feed, Browse, Search) for a video."""

    def _op() -> dict[str, Any]:
        slug, client = _get_client(channel) if workspace_dir is None else _get_client(channel, workspace_dir)
        vid = youtube.parse_video_id(video_id)
        start, end = _resolve_range(start_date, end_date, days)
        sources = youtube.fetch_traffic(client, vid, start, end)
        return {
            "channel_slug": slug,
            "range": [start, end],
            "video_id": vid,
            "traffic_sources": sources,
        }

    return _run_tool(_op)


@mcp.tool()
def get_search_terms(
    start_date: str | None = None,
    end_date: str | None = None,
    days: int = 28,
    video_id: str | None = None,
    limit: int = 25,
    channel: str | None = None,
    workspace_dir: str | None = None,
) -> str:
    """Get top YouTube search terms driving views for the channel or a specific video."""

    def _op() -> dict[str, Any]:
        slug, client = _get_client(channel) if workspace_dir is None else _get_client(channel, workspace_dir)
        start, end = _resolve_range(start_date, end_date, days)
        terms = youtube.fetch_search_terms(
            client, start, end, video_id=video_id, limit=limit
        )
        return {
            "channel_slug": slug,
            "range": [start, end],
            "video_id": youtube.parse_video_id(video_id) if video_id else None,
            "search_terms": terms,
        }

    return _run_tool(_op)


@mcp.tool()
def get_audience_retention(
    video_id: str,
    format: str = "long",
    start_date: str | None = None,
    end_date: str | None = None,
    days: int = 28,
    duration_seconds: float | None = None,
    channel: str | None = None,
    workspace_dir: str | None = None,
) -> str:
    """Get retention curve and hook/drop-off/spike summary for a specific video."""

    def _op() -> dict[str, Any]:
        slug, client = _get_client(channel) if workspace_dir is None else _get_client(channel, workspace_dir)
        vid = youtube.parse_video_id(video_id)
        start, end = _resolve_range(start_date, end_date, days)
        dur = duration_seconds
        if dur is None:
            resp = client.get_json(
                f"{youtube.DATA_API}/videos",
                {"part": "contentDetails", "id": vid},
            )
            items = resp.get("items") or []
            if items:
                dur = youtube.parse_iso_duration(
                    items[0].get("contentDetails", {}).get("duration", "")
                )
            else:
                dur = 0.0
        fmt = "short" if format.lower() in ("short", "shorts") else "long"
        curve = youtube.fetch_retention(client, vid, start, end)
        summary = youtube.analyze_retention(curve, dur, fmt) if dur > 0 else None
        return {
            "channel_slug": slug,
            "range": [start, end],
            "video_id": vid,
            "duration_seconds": dur,
            "format": fmt,
            "summary": summary,
            "curve": curve,
        }

    return _run_tool(_op)


@mcp.tool()
def get_engagement_metrics(
    start_date: str | None = None,
    end_date: str | None = None,
    days: int = 28,
    video_id: str | None = None,
    channel: str | None = None,
    workspace_dir: str | None = None,
) -> str:
    """Get likes, comments, shares, subscriber net gain, and engagement rates."""

    def _op() -> dict[str, Any]:
        slug, client = _get_client(channel) if workspace_dir is None else _get_client(channel, workspace_dir)
        start, end = _resolve_range(start_date, end_date, days)
        res = youtube.fetch_engagement_metrics(client, start, end, video_id=video_id)
        res["channel_slug"] = slug
        return res

    return _run_tool(_op)


def main() -> int:
    """Run the TubeRunner YouTube Analytics MCP server over stdio."""
    print("Starting tuberunner-youtube-analytics MCP server...", file=sys.stderr)
    mcp.run(transport="stdio")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
