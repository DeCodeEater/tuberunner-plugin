# Method: Scripts

**Feeds:** the playbook's `references/scripts.md`.
**Tool:** `tools/research/fetch_competitor_scripts.py`. It pulls caption transcripts (manual if available, otherwise auto) for a channel's most-viewed videos into one text file.

## 1. Run

```bash
uv run tuberunner research scripts --url https://www.youtube.com/@<handle>/videos --limit 50 --output research/scripts/<handle>-top-50.txt
```

Use `/shorts` in the URL for Shorts. The file has a header per video (rank, views, duration, words, date, title, URL, caption track) followed by the transcript. Per-video results are cached in `.cache/`.

**Limitation:** the tool ranks by views across the whole channel. To study "top 50 of the last 150 uploads", select the videos first (e.g. with `fetch_competitor_videos.py --max-scan 150 --skip-analysis` or the metadata tool's manifest) and fetch those. Auto-captions have machine punctuation, so sentence-length numbers are approximate. Word counts and durations are reliable.

## 2. What to measure (checklist)

- **Budget:** duration, word count, words per minute; split by format if the runtimes are bimodal.
- **Opening:** the first 1–3 sentences (formula, time to the first hook), the first 60–90 s.
- **Structure:** the beat map (setup, rule or stakes, escalation, reveal, climax, exit), flashbacks, how TV seasons are condensed.
- **Prose:** sentence length distribution, sentence-initial transitions ("Meanwhile", "Suddenly"), causal connectors (", but", ", so"), tense and point of view, direct vs reported speech.
- **Characters:** how and when they are named and introduced.
- **Safety language:** euphemisms for violence, sex, self-harm and drugs (monetization), and words they avoid.
- **Endings and CTAs:** how videos end, and whether they ask for a like, subscribe, or comment.
- **Commentary:** share of opinion or analysis vs pure retelling. Our rulebook (Gate 1) requires commentary even when the competitor has none.
- **Original audio:** speaker-change `>>` markers show film dialogue clips.

## 3. Writing it up

Give the budget and pacing numbers, the opening formula, the beat map, a phrase bank of transferable building blocks (no plot-specific sentences), the safety lexicon, the Gate 1 commentary overrides, a workflow, an output format, and a quality rubric. Never let a script reuse competitor sentences.
