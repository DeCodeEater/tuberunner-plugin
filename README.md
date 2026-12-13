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

## Blank Playbooks & Add-On Playbook Packs

Every workspace starts with a clean `brand/brand.md` and a blank 6-area niche playbook (`titles`, `thumbnails`, `description-tags`, `scripts`, `visual-editing`, `audio-bgm`) ready to populate from your own competitor research.

To package a niche playbook as a standalone sellable Antigravity add-on plugin:

```bash
uv run tuberunner playbook-pack init --niche "tech-reviews" --format shorts --out ../tuberunner-playbook-tech-reviews-shorts
```

Buyers using a pre-built add-on playbook plugin can initialize their workspace with `--no-playbook`:

```bash
uv run tuberunner init --name "My Channel" --niche "tech-reviews" --format shorts --no-playbook
```

## Architecture

- `plugin.json` — Antigravity plugin manifest
- `rules/AGENTS.md` — Always-on workspace, copyright/originality, and media-proxy rules
- `skills/channel-onboarding/` — Guided channel setup and playbook pack contract
- `src/tuberunner/` — Unified Python package and `tuberunner` CLI
