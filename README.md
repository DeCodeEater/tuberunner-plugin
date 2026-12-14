# TubeRunner

An end-to-end **Antigravity plugin** and CLI for running any YouTube channel: workspace onboarding, competitor research, reference video analysis, custom niche playbooks, production checks, and analytics post-mortems.

## Prerequisites

- **Python 3.13+** and **[uv](https://docs.astral.sh/uv/)**
- **ffmpeg + ffprobe** on `PATH` (for video/audio probing, proxies, contact sheets, and checks)
- **Git**

## Quickstart

1. Install dependencies in the plugin directory:
   ```bash
   uv sync
   ```
2. Initialize a new channel workspace:
   ```bash
   uv run tuberunner init --name "My Channel" --niche "tech-reviews" --format shorts
   ```
3. Check workspace status:
   ```bash
   uv run tuberunner status
   ```

## CLI Command Reference

| Command | Purpose |
|---|---|
| `tuberunner init` | Scaffold a clean channel workspace (`channel.yaml`, `brand/brand.md`, blank 6-area playbook) |
| `tuberunner status` | Inspect the active workspace, brand guide, and resolved playbook |
| `tuberunner playbook-pack init` | Scaffold a standalone sellable Antigravity add-on playbook plugin (`tuberunner-playbook-<slug>`) |
| `tuberunner analyze <video> --out-dir <dir>` | Local reference-video analyzer (shot rhythm, LUFS loudness, contact sheet) |
| `tuberunner research titles\|thumbnails\|metadata\|scripts\|videos\|audio-bgm\|gemini-watch` | Competitor channel research tools |
| `tuberunner analytics auth\|reach-job\|pull\|link\|postmortem\|mcp` | Read-only YouTube Analytics, retention post-mortems, and stdio MCP server |
| `tuberunner edit chatcut-check\|check\|tts\|probe\|frames\|shots\|render\|split-movie` | Timeline duplicate/copyright checks, TTS, probing, contact sheets, ffmpeg render, and movie splitting |
| `tuberunner split-movie <video>` | Split a movie into N dialogue-free parts (default 10) with time-shifted `.srt` subtitles |
| `tuberunner watch join <project>` | Join `footage-watcher` part beat logs into `WATCH.md` and `cuts.csv` |
| `tuberunner subtitles search\|download` | Search and download `.srt` subtitles from OpenSubtitles |

## Blank Playbooks and Add-On Playbook Packs

Every workspace starts with a clean `brand/brand.md` and a blank 6-area niche playbook (`titles`, `thumbnails`, `description-tags`, `scripts`, `visual-editing`, `audio-bgm`) ready to populate from your own competitor research.

To package a niche playbook as a standalone sellable Antigravity add-on plugin:

```bash
uv run tuberunner playbook-pack init --niche "tech-reviews" --format shorts --out ../tuberunner-playbook-tech-reviews-shorts
```

Buyers using a pre-built add-on playbook plugin can initialize their workspace with `--no-playbook`:

```bash
uv run tuberunner init --name "My Channel" --niche "tech-reviews" --format shorts --no-playbook
```

## Plugin Layout

- `plugin.json` — Antigravity plugin manifest
- `mcp_config.json` — Bundled `tuberunner-youtube-analytics` read-only stdio MCP server (`tuberunner-analytics-mcp`)
- `rules/AGENTS.md` — Always-on workspace, copyright/originality, and media-proxy rules
- `skills/` — `channel-onboarding`, `channel-research`, `reference-video-analysis`, `channel-analytics`, `video-production`, `movie-splitter`
- `agents/` — `footage-watcher`, `video-editor`, `script-reviewer`
- `src/tuberunner/` — Installable Python package and `tuberunner` CLI
- `extras/after-effects/` — Optional generic wipe-captions JSX template
