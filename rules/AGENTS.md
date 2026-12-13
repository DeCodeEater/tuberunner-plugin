# TubeRunner Workspace Rules

This workspace is managed by **TubeRunner**, an end-to-end YouTube channel operating system organized into three layers:

| Layer | Purpose | Location | Who edits it |
|---|---|---|---|
| **Method** | *How* to research, analyze, produce, and audit | TubeRunner plugin skills | Plugin updates |
| **Playbook** | *What works* in a niche (measured ranges and patterns) | `playbooks/<slug>/` or an installed add-on playbook plugin | Research updates it |
| **Brand** | *What your channel chooses* (voice, look, audio, hard rules) | `brand/brand.md` | **Only the user decides** |

**Precedence:** Copyright and originality safety > `brand/brand.md` > Playbook.

## Identify the Channel First

Before any research, script, edit, thumbnail, title, or analytics task:

1. Check for `channel.yaml` and `brand/brand.md` in the current workspace.
2. If `channel.yaml` is missing, run the `channel-onboarding` skill to scaffold the workspace first.
3. Read `brand/brand.md` and resolve the configured `playbook` (either in `playbooks/<slug>/` or via an installed add-on playbook plugin).

## Copyright and Originality Safety

- **Analysis only for competitors:** Competitor videos, audio, thumbnails, and scripts are for measurement only. Never reuse competitor footage, audio, or verbatim scripts in published videos.
- **No reused footage inside a cut:** Never show the same source moment twice or play the later half of a shot before its earlier half (`DUP` checks must pass before export).
- **Private test upload first:** Upload every finished export as Private and verify YouTube Studio Checks before publishing.

## Media Size and Context Limits

- **Never read raw 1080p MP4s or uncompressed WAVs directly into agent context.** Transcode a lightweight review proxy (`480p`-`540p`, `15`-`24 fps`, H.264 `crf 30`-`32`, AAC `64k`) or MP3/M4A audio snippet first.
- **Keep total attached media per conversation under 15-20 MB.** Use JPG contact sheets (< 1 MB) for framing, darkness, and repeat checks; reserve video proxies for motion, pacing, and audio sync.
- **Isolate multi-clip reviews in subagents** that return text findings only so raw media does not accumulate in the main thread.
