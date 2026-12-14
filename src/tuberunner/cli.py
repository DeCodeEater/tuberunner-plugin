"""Unified command-line interface for TubeRunner."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from tuberunner import __version__
from tuberunner.config import (
    ALLOWED_EDITORS,
    ALLOWED_FORMATS,
    init_playbook_pack,
    init_workspace,
    load_config,
    resolve_playbook_path,
)


def _cmd_init(args: argparse.Namespace) -> int:
    workspace = Path(args.dir)
    created = init_workspace(
        workspace=workspace,
        name=args.name,
        niche=args.niche,
        fmt=args.format,
        playbook=args.playbook,
        editor=args.editor,
        language=args.language,
        create_playbook=not args.no_playbook,
    )
    print(f"Initialized TubeRunner workspace in {workspace.resolve()}")
    print(f"  config:   {created['config']}")
    print(f"  brand:    {created['brand']}")
    if "playbook" in created:
        print(f"  playbook: {created['playbook']}")
    else:
        print("  playbook: skipped local template (--no-playbook)")
    return 0


def _cmd_status(args: argparse.Namespace) -> int:
    workspace = Path(args.dir).resolve()
    try:
        cfg = load_config(workspace)
    except (FileNotFoundError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    pb_path, pb_source = resolve_playbook_path(cfg, workspace)
    brand_ok = (workspace / "brand" / "brand.md").is_file()

    print(f"Channel:  {cfg.name} ({cfg.slug})")
    print(f"Niche:    {cfg.niche} | Format: {cfg.format} | Editor: {cfg.editor}")
    print(f"Language: {cfg.language}")
    print(f"Brand:    {'present' if brand_ok else 'missing (brand/brand.md)'}")
    if pb_path is not None:
        print(f"Playbook: {cfg.playbook} ({pb_source}: {pb_path})")
    else:
        print(f"Playbook: {cfg.playbook} (not in workspace; expects installed add-on plugin)")
    return 0


def _cmd_playbook_pack_init(args: argparse.Namespace) -> int:
    out_dir = Path(args.out)
    created = init_playbook_pack(
        out_dir=out_dir,
        niche=args.niche,
        fmt=args.format,
        display_name=args.display_name,
    )
    print(f"Created TubeRunner add-on playbook pack in {out_dir.resolve()}")
    print(f"  manifest: {created['plugin_manifest']}")
    print(f"  skill:    {created['skill_dir']}")
    return 0


_RESEARCH_TOOLS: dict[str, str] = {
    "titles": "tuberunner.research.titles",
    "thumbnails": "tuberunner.research.thumbnails",
    "metadata": "tuberunner.research.metadata",
    "scripts": "tuberunner.research.scripts",
    "videos": "tuberunner.research.videos",
    "audio-bgm": "tuberunner.research.audio_bgm",
    "gemini-watch": "tuberunner.research.gemini_watch",
}

_EDIT_TOOLS: dict[str, str] = {
    "chatcut-check": "tuberunner.editing.chatcut_check",
    "check": "tuberunner.editing.check",
    "tts": "tuberunner.editing.tts",
    "probe": "tuberunner.editing.probe",
    "frames": "tuberunner.editing.frames",
    "shots": "tuberunner.editing.shots",
    "render": "tuberunner.editing.render",
    "split-movie": "tuberunner.editing.split_movie",
}


def _cmd_analyze_raw(rest: list[str]) -> int:
    from tuberunner.research.reference import main as analyze_main

    return int(analyze_main(rest))


def _cmd_research_raw(tool: str, rest: list[str]) -> int:
    import importlib

    mod = importlib.import_module(_RESEARCH_TOOLS[tool])
    return int(mod.main(rest))


def _cmd_analyze(args: argparse.Namespace) -> int:
    return _cmd_analyze_raw(list(args.rest))


def _cmd_research(args: argparse.Namespace) -> int:
    return _cmd_research_raw(args.tool, list(args.rest))


def _cmd_analytics_raw(rest: list[str]) -> int:
    from tuberunner.analytics.youtube import main as analytics_main

    return int(analytics_main(rest))


def _cmd_analytics(args: argparse.Namespace) -> int:
    return _cmd_analytics_raw(list(args.rest))


def _cmd_edit_raw(tool: str, rest: list[str]) -> int:
    import importlib

    mod = importlib.import_module(_EDIT_TOOLS[tool])
    return int(mod.main(rest))


def _cmd_edit(args: argparse.Namespace) -> int:
    return _cmd_edit_raw(args.tool, list(args.rest))


def _cmd_watch_raw(rest: list[str]) -> int:
    from tuberunner.watch.join import main as watch_join_main

    args = rest[1:] if rest and rest[0] == "join" else rest
    return int(watch_join_main(args))


def _cmd_watch(args: argparse.Namespace) -> int:
    return _cmd_watch_raw(list(args.rest))


def _cmd_subtitles_raw(rest: list[str]) -> int:
    from tuberunner.subtitles.opensubtitles import main as subs_main

    return int(subs_main(rest))


def _cmd_subtitles(args: argparse.Namespace) -> int:
    return _cmd_subtitles_raw(list(args.rest))


def _cmd_split_movie_raw(rest: list[str]) -> int:
    from tuberunner.editing.split_movie import main as split_movie_main

    return int(split_movie_main(rest))


def _cmd_split_movie(args: argparse.Namespace) -> int:
    return _cmd_split_movie_raw(list(args.rest))


def build_parser() -> argparse.ArgumentParser:
    """Build the top-level ArgumentParser for TubeRunner."""
    parser = argparse.ArgumentParser(
        prog="tuberunner",
        description="TubeRunner: YouTube channel operating system CLI",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # init
    p_init = subparsers.add_parser(
        "init",
        help="Scaffold a clean TubeRunner channel workspace",
    )
    p_init.add_argument("--name", required=True, help="Channel display name")
    p_init.add_argument("--niche", required=True, help="Channel niche (e.g., tech-reviews)")
    p_init.add_argument(
        "--format",
        choices=ALLOWED_FORMATS,
        default="shorts",
        help="Primary content format (default: shorts)",
    )
    p_init.add_argument(
        "--playbook",
        default=None,
        help="Playbook slug (defaults to <niche>-<format>)",
    )
    p_init.add_argument(
        "--editor",
        choices=ALLOWED_EDITORS,
        default="chatcut",
        help="Primary video editor (default: chatcut)",
    )
    p_init.add_argument(
        "--language",
        default="en",
        help="Primary channel language code (default: en)",
    )
    p_init.add_argument(
        "--no-playbook",
        action="store_true",
        help="Skip creating a local blank playbook (use an installed add-on playbook pack)",
    )
    p_init.add_argument(
        "--dir",
        default=".",
        help="Target workspace directory (default: current directory)",
    )
    p_init.set_defaults(func=_cmd_init)

    # status
    p_status = subparsers.add_parser(
        "status",
        help="Inspect the current TubeRunner channel workspace",
    )
    p_status.add_argument(
        "--dir",
        default=".",
        help="Target workspace directory (default: current directory)",
    )
    p_status.set_defaults(func=_cmd_status)

    # playbook-pack
    p_pack = subparsers.add_parser(
        "playbook-pack",
        help="Manage standalone sellable add-on playbook plugins",
    )
    pack_sub = p_pack.add_subparsers(dest="pack_command", required=True)
    p_pack_init = pack_sub.add_parser(
        "init",
        help="Scaffold a standalone Antigravity add-on playbook plugin",
    )
    p_pack_init.add_argument("--niche", required=True, help="Target niche name")
    p_pack_init.add_argument(
        "--format",
        choices=ALLOWED_FORMATS,
        default="shorts",
        help="Content format (default: shorts)",
    )
    p_pack_init.add_argument("--out", required=True, help="Output plugin directory")
    p_pack_init.add_argument(
        "--display-name",
        default=None,
        help="Optional human-readable display name for plugin.json",
    )
    p_pack_init.set_defaults(func=_cmd_playbook_pack_init)

    # analyze (delegates to reference.main)
    p_analyze = subparsers.add_parser(
        "analyze",
        add_help=False,
        help="Analyze a finished reference video locally (shot rhythm, loudness, contact sheet)",
    )
    p_analyze.add_argument("rest", nargs=argparse.REMAINDER)
    p_analyze.set_defaults(func=_cmd_analyze)

    # research (delegates to tuberunner.research.<tool>.main)
    p_research = subparsers.add_parser(
        "research",
        help="Run competitor YouTube research tools (titles, thumbnails, metadata, scripts, videos, audio-bgm, gemini-watch)",
    )
    p_research.add_argument(
        "tool",
        choices=sorted(_RESEARCH_TOOLS),
        help="Research tool to run",
    )
    p_research.add_argument("rest", nargs=argparse.REMAINDER)
    p_research.set_defaults(func=_cmd_research)

    # analytics (delegates to tuberunner.analytics.youtube.main)
    p_analytics = subparsers.add_parser(
        "analytics",
        add_help=False,
        help="Pull YouTube Analytics, link uploads, and generate retention post-mortems",
    )
    p_analytics.add_argument("rest", nargs=argparse.REMAINDER)
    p_analytics.set_defaults(func=_cmd_analytics)

    # edit (delegates to tuberunner.editing.<tool>.main)
    p_edit = subparsers.add_parser(
        "edit",
        help="Run video production & editing tools (chatcut-check, check, tts, probe, frames, shots, render, split-movie)",
    )
    p_edit.add_argument("tool", choices=sorted(_EDIT_TOOLS), help="Editing tool to run")
    p_edit.add_argument("rest", nargs=argparse.REMAINDER)
    p_edit.set_defaults(func=_cmd_edit)

    # watch (delegates to tuberunner.watch.join.main)
    p_watch = subparsers.add_parser(
        "watch",
        add_help=False,
        help="Join footage-watcher part files into WATCH.md and cuts.csv",
    )
    p_watch.add_argument("rest", nargs=argparse.REMAINDER)
    p_watch.set_defaults(func=_cmd_watch)

    # subtitles (delegates to tuberunner.subtitles.opensubtitles.main)
    p_subs = subparsers.add_parser(
        "subtitles",
        add_help=False,
        help="Search and download film/video subtitles from OpenSubtitles",
    )
    p_subs.add_argument("rest", nargs=argparse.REMAINDER)
    p_subs.set_defaults(func=_cmd_subtitles)

    # split-movie (delegates to tuberunner.editing.split_movie.main)
    p_split = subparsers.add_parser(
        "split-movie",
        add_help=False,
        help="Split a movie into N parts at dialogue-free pauses with per-part subtitles",
    )
    p_split.add_argument("rest", nargs=argparse.REMAINDER)
    p_split.set_defaults(func=_cmd_split_movie)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point."""
    raw = list(argv) if argv is not None else sys.argv[1:]
    if raw and raw[0] == "analyze":
        return _cmd_analyze_raw(raw[1:])
    if raw and raw[0] == "analytics":
        return _cmd_analytics_raw(raw[1:])
    if raw and raw[0] == "watch":
        return _cmd_watch_raw(raw[1:])
    if raw and raw[0] == "subtitles":
        return _cmd_subtitles_raw(raw[1:])
    if raw and raw[0] == "split-movie":
        return _cmd_split_movie_raw(raw[1:])
    if len(raw) >= 2 and raw[0] == "research" and raw[1] in _RESEARCH_TOOLS:
        return _cmd_research_raw(raw[1], raw[2:])
    if len(raw) >= 2 and raw[0] == "edit" and raw[1] in _EDIT_TOOLS:
        return _cmd_edit_raw(raw[1], raw[2:])

    parser = build_parser()
    args = parser.parse_args(raw)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
