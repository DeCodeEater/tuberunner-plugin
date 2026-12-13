---
name: video-production
description: Production and editing toolbox for YouTube videos. Covers timeline copyright/duplicate checks (chatcut-check, check), TTS synthesis and duration measurement (tts), media probing (probe), contact sheets and frame grabs (frames, shots), beat-log joining (watch join), subtitle lookup (subtitles), and optional ffmpeg rendering (render). Use when preparing, checking, or rendering a video cut.
---

# Video Production Toolbox

> Editing scripts adapted from the `video-recap` skill by PiteChen (Zen Story AI), MIT-licensed: see [LICENSE](LICENSE).

## CLI Tools

All tools run from your workspace root via `uv run tuberunner ...` (requires `ffmpeg` / `ffprobe` on `PATH`):

| Command | Purpose |
|---|---|
| `tuberunner edit chatcut-check <projectId>` | **Duplicate & cut check on ChatCut timelines.** Fails on `DUP` (reused footage), reports shot spread, `HOLD` runs, `REWIND?` warnings, and transitions. |
| `tuberunner edit check <final.mp4> --timeline timeline.json` | Duplicate & physical QC on a `timeline.json` render (geometry, A/V sync, loudness, black frames, freezes, silence). |
| `tuberunner edit tts --timeline timeline.json --out-dir media/vo` | Synthesize narration and measure exact line durations (`--engine local\|fish\|openai\|indextts`). |
| `tuberunner edit probe <media> [--scenes] [--silence]` | Probe source specs, scene cuts, and silences. |
| `tuberunner edit frames <video> (--grid 4x4 \| --at t1,t2 \| --interval 5)` | Extract JPG contact sheets or targeted frame grabs. |
| `tuberunner edit shots <film> --start <s> --end <e> --out <prefix>` | Generate shot lists and labelled contact sheets for `footage-watcher`. |
| `tuberunner edit render <timeline.json> --out out/final.mp4` | Optional ffmpeg render of a `timeline.json` (CFR cutting, overlays, ducking, -14 LUFS / -1.5 dBTP). |
| `tuberunner watch join <project-dir> [--film <video>]` | Join `footage-watcher` part files into `WATCH.md` and `cuts.csv`. |
| `tuberunner subtitles search\|download ...` | Search and download `.srt` subtitles from OpenSubtitles. |

## References

- [Timeline Schema](references/timeline-schema.md): `timeline.json` contract for `check` and `render`.
- [Editorial Craft](references/editorial-craft.md): universal cutting craft and rewind avoidance.
- [Remote Services](references/remote-services.md): what `tts --engine fish|openai|indextts` sends over the network.

## Working Safely in ChatCut

1. Read the current ChatCut timeline before making changes and diff against your last placement so manual user edits are never overwritten.
2. Import third-party source footage with `skipTranscription: true`.
3. After removing or trimming a clip, verify later clips remain aligned with their narration lines.
4. Run `uv run tuberunner edit chatcut-check <projectId>` after every round of edits, including manual user passes.
