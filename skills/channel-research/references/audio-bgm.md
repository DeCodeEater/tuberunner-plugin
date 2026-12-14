# Method: Audio & BGM

**Feeds:** the playbook's `references/audio-bgm.md`.
**Tools:** `uv run tuberunner research videos` (downloads, plus loudness via `uv run tuberunner analyze`), then `uv run tuberunner research audio-bgm` (music bed).

## 1. Run

```bash
# 1. Download the corpus (skip if research/videos/<slug>/ already exists)
uv run tuberunner research videos <channel_url> --content-type videos --top-n 5 --recent-n 5

# 2. Measure the music bed for every downloaded video
uv run tuberunner research audio-bgm research/videos/<slug>
```

Step 2 writes `analysis/<video_id>/audio_bgm.json` and `audio_bgm.png` (MID = white, SIDE = orange, 1 s resolution) per video, plus `audio_bgm_summary.md` with a per-video table and medians. Single file: `uv run tuberunner research audio-bgm <video.mp4> --out result.json`.

## 2. How the BGM analyzer works

Narration is mixed dead-centre, so it lives in **MID** `(L+R)/2` and cancels out of **SIDE** `(L−R)/2`. Most beds are stereo, so SIDE is a proxy for the music. Most beds are also partly mono, so the tool learns the bed's MID/SIDE balance from moments of music without voice. It uses that balance to (a) detect voice as MID rising clearly above what the music alone would put there, and (b) correct the bed level for the music hidden in MID.

| Field | Meaning |
|---|---|
| `voice_share`, `music_share` | Share of runtime with narration / with a music bed |
| `bed_under_voice_db` | How far the whole bed (stereo + mono part) sits under the voice while narrating. **The headline number.** Trust it when `bed_estimate_reliable` is true (at least 5% music-only time) |
| `side_gap_db` | Raw MID−SIDE gap under voice; an upper bound before correction |
| `stereo_width_db` | Overall SIDE vs MID. Older audits' "N dB above the bed" figures are often this |
| `ducking_db` | Bed level in music-only stretches minus under voice. Shows the bed rising when nobody talks; it does **not** prove fast sidechain ducking on every pause |
| `music_segments`, `music_starts_s`, `music_stops_s` | Continuous music runs (gaps under 1.5 s bridged). Track changes inside a run are not detected |
| `tempo_bpm_median`, `tempo_by_segment` | Rough BPM per 15 s+ segment. Unreliable on ambient drones; check `confidence` (above ~2 is decent) |
| `mono_mix` | True means no SIDE signal, so the bed can't be separated. Say so in the playbook instead of guessing |

## 3. What to measure (checklist)

- **Loudness** (from `reference_metrics.json`): integrated LUFS, loudness range (LRA), true peak.
- **Narration:** voice share, pause length between phrases (inspect a transcript's word timings or the MID curve), words per minute (transcript words ÷ duration).
- **Music bed:** `bed_under_voice_db`, ducking, number of segments (one loop vs track changes), where music drops out, tempo if confident. Add character by ear (genre, percussive or not) and label it [observed].
- **Same loop reused?** Identical tempo and bed level across many videos suggests one loop. Label it [inferred].
- **SFX:** whooshes or hits on cuts (listen to 3–4 videos, and look at spikes on the SIDE curve that line up with cuts), risers, stings.
- **Original source audio:** whether source/clip dialogue or sound effects are heard, how often, and for how long (transcripts with `>>` markers help).

## 4. Writing it up

Give medians with ranges, the tool and the run date. Put the practical target in plain words (e.g. "bed ~12–14 dB under the voice, raised ~6 dB in non-narrated beats, no pumping"). If an older audit used a different method, explain the difference rather than overwriting its numbers.
