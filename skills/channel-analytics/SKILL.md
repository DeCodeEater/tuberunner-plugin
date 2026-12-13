---
name: channel-analytics
description: Pull your own YouTube channel's read-only analytics (views, watch time, retention curves, traffic sources, and thumbnail CTR) and generate per-video POSTMORTEM.md reports. Use when setting up YouTube Analytics OAuth, pulling weekly channel stats, linking an uploaded video to a project, or diagnosing retention drops.
---

# Channel Analytics and Post-Mortems

Read-only YouTube Data API v3, YouTube Analytics API, and YouTube Reporting API integration. Secrets and OAuth tokens are stored outside the workspace in `~/.config/tuberunner/` (or `$TUBERUNNER_HOME`).

## One-Time Setup

1. Create a Google Cloud project with **YouTube Data API v3**, **YouTube Analytics API**, and **YouTube Reporting API** enabled, and an OAuth Desktop app client.
2. Save the downloaded `client_secret_*.json` to `~/.config/tuberunner/` (or set `TUBERUNNER_CLIENT_SECRET`).
3. Authenticate your channel (picks up `channel.yaml` slug automatically when run inside a workspace):
   ```bash
   uv run tuberunner analytics auth
   ```
4. Start daily CTR/impressions reach reports once per channel:
   ```bash
   uv run tuberunner analytics reach-job
   ```

## Routine Commands

| When | Command | Output |
|---|---|---|
| After uploading a video | `uv run tuberunner analytics link <project-dir> <video-id-or-url>` | `<project-dir>/youtube.json` |
| Weekly (every 3-4 weeks max) | `uv run tuberunner analytics pull` | `analytics/latest.json`, `analytics/OVERVIEW.md`, `analytics/reach/` |
| 3+ days after publish | `uv run tuberunner analytics postmortem <project-dir>` | `<project-dir>/POSTMORTEM.md` |

## Reading a Post-Mortem

- **Hook kept:** share of viewers still watching at 3 s (Shorts) or 30 s (long-form). Values above 100% on Shorts indicate replays.
- **Steepest drops:** largest retention falls outside the hook window and final 5% outro. Map timestamps against `captions/captions.json` or the timeline, then feed verified `[measured]` findings into your niche playbook.
