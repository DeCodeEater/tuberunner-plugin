# TubeRunner

An end-to-end **Antigravity plugin** and CLI for running any YouTube channel: workspace onboarding, competitor research, reference video analysis, custom niche playbooks, production checks, and analytics post-mortems.

## Prerequisites

- **Python 3.13+** and **[uv](https://docs.astral.sh/uv/)**
- **ffmpeg + ffprobe** on `PATH` (for video/audio probing, proxies, contact sheets, and checks)
- **Git**

## Quickstart

### 1. Install as an Antigravity Plugin + Global CLI

Clone the repository directly into your Antigravity plugins directory (or clone it elsewhere and create a symlink / Windows junction at that path):

- **macOS / Linux:** `~/.gemini/config/plugins/tuberunner`
- **Windows:** `%USERPROFILE%\.gemini\config\plugins\tuberunner`

Then install `tuberunner` and `tuberunner-analytics-mcp` globally in editable mode so every channel workspace and the bundled MCP server can run directly:

```bash
cd ~/.gemini/config/plugins/tuberunner
uv sync
uv tool install --editable . --force
tuberunner --version
```

Enable **tuberunner** in Antigravity's **Plugins** panel (restart Antigravity if the newly added plugin directory is not listed yet).

### 2. Initialize and Inspect a Channel Workspace

```bash
tuberunner init --name "My Channel" --niche "tech-reviews" --format shorts
tuberunner status
```

## CLI Command Reference

| Command | Purpose |
|---|---|
| `tuberunner init` | Scaffold a clean channel workspace (`channel.yaml`, `brand/brand.md`, blank 6-area playbook, or dual `shorts` + `long-form` playbooks for `--format both`) |
| `tuberunner status [--format shorts\|long-form]` | Inspect the active workspace, brand guide, and resolved playbook(s) |
| `tuberunner playbook-pack init` | Scaffold a standalone sellable Antigravity add-on playbook plugin (`tuberunner-playbook-<slug>`) |
| `tuberunner analyze <video> --out-dir <dir>` | Local reference-video analyzer (shot rhythm, LUFS loudness, contact sheet) |
| `tuberunner research titles\|thumbnails\|metadata\|scripts\|videos\|audio-bgm\|gemini-watch` | Competitor channel research tools |
| `tuberunner analytics auth\|reach-job\|pull\|link\|postmortem\|mcp` | Read-only YouTube Analytics, retention post-mortems, and stdio MCP server |
| `tuberunner edit check\|tts\|probe\|frames\|render` | Physical media QC, TTS synthesis, probing, contact sheets, and ffmpeg render |

## Blank Playbooks and Add-On Playbook Packs

Every workspace starts with a clean `brand/brand.md` and a blank 6-area niche playbook (`titles`, `thumbnails`, `description-tags`, `scripts`, `visual-editing`, `audio-bgm`) ready to populate from your own competitor research. Dual-format channels (`--format both`) scaffold both `<niche>-shorts` and `<niche>-long-form`.

To package a niche playbook as a standalone sellable Antigravity add-on plugin:

```bash
tuberunner playbook-pack init --niche "tech-reviews" --format shorts --out ../tuberunner-playbook-tech-reviews-shorts
```

Buyers using a pre-built add-on playbook pack or niche extension plugin (such as `tuberunner-movie-recaps` for movie recap channels) can initialize their workspace with `--no-playbook`:

```bash
tuberunner init --name "My Channel" --niche "tech-reviews" --format shorts --no-playbook
```

## Plugin Layout

- `plugin.json` — Antigravity plugin manifest
- `mcp_config.json` — Bundled `tuberunner-youtube-analytics` read-only stdio MCP server (`tuberunner-analytics-mcp`)
- `rules/AGENTS.md` — Scoped workspace, format-resolution, copyright/originality, and media-proxy rules
- `skills/` — `channel-onboarding`, `channel-research`, `reference-video-analysis`, `channel-analytics`, `video-production`
- `agents/` — `video-editor`, `script-reviewer`
- `src/tuberunner/` — Installable Python package and `tuberunner` CLI
- `docs/architecture/` — Core plugin architecture decision records ([ADR-001](docs/architecture/adr-001-core-plugin-architecture.md))
- `extras/after-effects/` — Optional generic wipe-captions JSX template
