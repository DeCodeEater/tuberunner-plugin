"""Competitor research and reference video analysis tools for TubeRunner."""

from __future__ import annotations

from pathlib import Path

from tuberunner.config import load_config


def resolve_research_dir(kind: str, workspace: Path | None = None) -> Path:
    """Resolve the research output directory for a given area (e.g., titles, videos).

    Reads `research_dir` from `channel.yaml` when present in `workspace`; otherwise
    defaults to `<workspace>/research/<kind>`.
    """
    root = (workspace or Path.cwd()).resolve()
    try:
        cfg = load_config(root)
        base = root / cfg.research_dir
    except (FileNotFoundError, ValueError):
        base = root / "research"
    return base / kind


def resolve_cache_dir(kind: str, workspace: Path | None = None) -> Path:
    """Resolve the cache directory for a given research area."""
    root = (workspace or Path.cwd()).resolve()
    try:
        cfg = load_config(root)
        base = root / cfg.cache_dir
    except (FileNotFoundError, ValueError):
        base = root / ".cache"
    return base / kind
