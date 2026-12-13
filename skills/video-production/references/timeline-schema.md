# `timeline.json` v3 & `check.json` v1 Contract

`timeline.json` is the contract read by `check.py`, `render.py` and `tts.py` (the cut itself lives in ChatCut, which `chatcut_check.py` reads directly); all fields other than `schema_version`, `canvas`, `sources`, and `video` are optional.

```json
{
  "schema_version": 3,
  "meta": {"title": "Demo", "voice": {"engine": "local", "voice_id": "default", "consent": "synthetic"}},
  "canvas": {"width": 1080, "height": 1920, "fps": "30000/1001", "backdrop": {"kind": "blur", "color": "#000000", "blur_sigma": 20}, "viewport": {"x": 0.0, "y": 0.18, "w": 1.0, "h": 0.56, "fit": "cover"}},
  "sources": {"s1": "raw/ep1.mp4", "bgm1": "assets/bgm.mp3", "sfx1": "assets/hit.wav", "p1": "work/overlay.mov"},
  "video": [{"id": "v1", "source": "s1", "in": 12.4, "out": 18.2, "crop": {"x": 420, "y": 0, "w": 608, "h": 1080}, "focus": [0.5, 0.35], "audio": "keep", "audio_gain": 1.0, "keep_windows": [[13.1, 15.0]]}],
  "audio": {
    "narration": [{"id": "n1", "at": 0.3, "file": "media/vo/n1.wav", "text": "2026 Opening", "spoken_text": "Twenty twenty-six opening", "gain": 1.0, "duration": 2.75}],
    "bgm": [{"id": "b1", "source": "bgm1", "in": 0.0, "at": 0.0, "out": 42.0, "loop": true, "gain": 0.25, "fade_in": 0.3, "fade_out": 1.5}],
    "sfx": [{"id": "x1", "source": "sfx1", "at": 5.8, "gain": 0.7}]
  },
  "overlays": [{"id": "o1", "source": "p1", "start": 0.0, "end": 4.0, "rect": {"x": 0.0, "y": 0.0, "w": 1.0, "h": 1.0}, "fade_in": 0.0, "fade_out": 0.0, "motion": "none"}],
  "subtitles": [{"start": 0.3, "end": 3.05, "text": "2026 Opening", "style": "narration"}],
  "subtitle_style": {"font_name": "PingFang SC", "font_file": null, "font_size": 46, "primary_color": "#FFFFFF", "outline_color": "#000000", "outline": 2.5, "shadow": 1.0, "glow": 0.0, "max_chars": 16, "safe_y": [0.74, 0.88], "strip_trailing_punct": true},
  "mix": {"target_lufs": -14.0, "true_peak_dbtp": -1.5, "duck": {"under_narration": 0.18, "bgm_under_narration": 0.12, "fade_s": 0.25, "bridge_s": 0.5}}
}
```

## Conventions & `check.json`

- `in/out` and `keep_windows` use source-video seconds, while all other timestamps use output-timeline seconds; `spoken_text` goes to TTS while subtitles display `text`; `strip_trailing_punct` defaults to `true`; `font_file`'s directory is passed to libass, and `font_name` must match its font family name; `overlays[].motion` supports `none|slide_up`; clip `speed` `0.5–2` is allowed only on muted segments. `crop` uses source pixels, while `viewport`/`rect`/`focus`/`safe_y` are normalized `[0,1]`; `fit` supports `contain|cover`; `overlays[]` supports PNG and transparent `.mov`/`.webm`.
- Optional `post_vf` (string): an ffmpeg filter chain applied once to the joined picture, after clips are concatenated and before overlays and subtitles, using output-timeline seconds (e.g. a grade). Don't put `enable=` on `tmix`: it drops frames; for timed smears use `split[a][b];[b]tmix=frames=4[m];[a][m]overlay=enable='between(t,12.40,12.50)'`. Optional `mix.pre_master_af` (string): an audio chain on the full mix before loudness measurement and `loudnorm` (e.g. `acompressor=...` for a dense Shorts master). Optional `subtitles_ass` (path): a pre-built ASS file burned as-is instead of generating one from `subtitles[]` (use it for animated captions such as feathered wipes; `subtitle_style.font_file` still sets the fonts directory).
- `check.json` v1 contains 7 check keys (`container_valid`/`decode_integrity`/`geometry_and_cfr`/`av_sync`/`audio_health`/`visual_health`/`subtitle_and_timing`, with `status`: `pass|warn|fail|skip`), plus `review_hints: []`, `telemetry`, and `limitations`: only 100% deterministic corruption triggers `fail` (`ok: false`); black screens, freeze holds, dead silence, edge-clipped audio, and overlaps emit `warn` + `review_hints`.
