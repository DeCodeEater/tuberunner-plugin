---
name: reference-video-analysis
description: Analyze a finished reference video locally to extract shot rhythm, loudness/audio density, and contact sheets, then distill reusable editing and storytelling patterns into plain Markdown REFERENCE_NOTES.md without leaking source plot details. Use for one finished reference video. Not for a whole channel (channel-research) or for watching raw source footage (footage-watcher).
---

# Reference Video Analysis - Finished Video Pacing and Craft Breakdown

> Adapted from the `video-reference` skill by PiteChen (Zen Story AI), MIT-licensed: see [LICENSE](LICENSE).

This skill analyzes a **finished reference video** on demand: first run local tools to obtain objective pacing and loudness metrics, then visually inspect the generated contact sheet yourself to distill a sanitized, reusable Markdown reference guide in `REFERENCE_NOTES.md`.

## 1. Execution Boundaries

- **100% local execution**: Uses only Python 3.13+ and `ffmpeg` / `ffprobe`; never uploads video, audio, or extracted frames to any remote service.
- **Separate facts from craft**: Character names, concrete plot events, and verbatim dialogue from the reference video stay strictly out of `REFERENCE_NOTES.md`; retain only transferable editing, storytelling, audio, and layout craft alongside verifiable measured ranges.
- This skill produces reference notes only; it does not act as a production gate.

## 2. Breakdown Steps

1. **Run local measurement and contact-sheet extraction**:

```bash
uv run tuberunner analyze <reference_video> --out-dir <out_dir> [--grid 4x4]
```

This generates:
- `<out_dir>/reference_metrics.json`: Aspect ratio, total duration, shot cuts (`shots.cuts`), median/P10/P90 shot length, cuts per minute, 10-second cut-density curve, shot-cut windows flagged for review (`shots.review_windows`), overall loudness (LUFS / LRA / True Peak), and active audio share (`audio.active_audio_share`).
- `<out_dir>/contact_sheet.jpg`: Evenly sampled full-video contact sheet for direct inspection of framing, shot-size transitions, subtitle placement, and visual packaging layout.

2. **Visually inspect the contact sheet and cross-check metrics**: Open `contact_sheet.jpg` alongside `reference_metrics.json` to identify the opening hook, segment progression, climax breathing room, and ending closure; where `review_windows` show dense cuts, inspect the frames to distinguish true rapid cuts from camera movement.

3. **Write sanitized reference notes (`<out_dir>/REFERENCE_NOTES.md`)**: Write in plain English or the user's requested language across five sections:
   - **Film / Video Profile**: Aspect ratio, duration, median shot length, cuts per minute, loudness, and active audio share (cite measured figures directly).
   - **Narrative and Opening Structure**: How the first 5 seconds establish the hook, how the middle section advances reversals, and how the ending wraps up.
   - **Shot and Pacing Craft**: When cuts speed up, when shots hold longer, and how shot sizes connect.
   - **Audio and Subtitle Layout**: How voiceover, original audio, and music stagger and yield space, plus subtitle position, font size, and keyword emphasis styling.
   - **Applicability and Pitfalls**: Which genres this pattern fits, and which choices must not be copied blindly onto different source material.

After writing, self-check `REFERENCE_NOTES.md`: confirm it contains zero source-specific names, zero verbatim dialogue quotes, and zero plot-spoiling absolute timecodes so it can be reused directly on any new project.
