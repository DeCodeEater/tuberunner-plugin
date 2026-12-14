---
name: video-production
description: Production and editing toolbox for YouTube videos. Covers physical media QC (check), TTS synthesis and duration measurement (tts), media probing (probe), contact sheets and frame grabs (frames), and optional ffmpeg rendering (render). Use when preparing, checking, or rendering a video cut.
---

# Video Production Toolbox

> Editing scripts adapted from the `video-recap` skill by PiteChen (Zen Story AI), MIT-licensed: see [LICENSE](LICENSE).

## CLI Tools

All tools run from your workspace root via `uv run tuberunner ...` (requires `ffmpeg` / `ffprobe` on `PATH`):

| Command | Purpose |
|---|---|
| `tuberunner edit check <final.mp4> --timeline timeline.json` | Physical QC on a `timeline.json` render (container, decode, geometry/CFR, A/V sync, loudness, black frames, freezes, silence, captions). |
| `tuberunner edit tts --timeline timeline.json --out-dir media/vo` | Synthesize narration and measure exact line durations (`--engine local\|fish\|openai\|indextts`). |
| `tuberunner edit probe <media> [--scenes] [--silence]` | Probe source specs, scene cuts, and silences. |
| `tuberunner edit frames <video> (--grid 4x4 \| --at t1,t2 \| --interval 5)` | Extract JPG contact sheets or targeted frame grabs. |
| `tuberunner edit render <timeline.json> --out out/final.mp4` | Optional ffmpeg render of a `timeline.json` (CFR cutting, overlays, ducking, -14 LUFS / -1.5 dBTP). |

## References

- [Timeline Schema](references/timeline-schema.md): `timeline.json` contract for `check` and `render`.
- [Remote Services](references/remote-services.md): what `tts --engine fish|openai|indextts` sends over the network.

## Working Safely in ChatCut

1. Read the current ChatCut timeline before making changes and diff against your last placement so manual user edits are never overwritten.
2. After removing or trimming a clip, verify later clips remain aligned with their narration lines.
3. Review a single lightweight 480p-540p proxy of the finished export before upload.
