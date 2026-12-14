# Method: Scripts

**Feeds:** the playbook's `references/scripts.md`.
**Tool:** `uv run tuberunner research scripts`. It pulls caption transcripts (manual if available, otherwise auto) for a channel's most-viewed videos into one text file.

## 1. Run

```bash
uv run tuberunner research scripts --url https://www.youtube.com/@<handle>/videos --limit 50 --output research/scripts/<handle>-top-50.txt
```

Use `/shorts` in the URL for Shorts. The file has a header per video (rank, views, duration, words, date, title, URL, caption track) followed by the transcript. Per-video results are cached in `.cache/`.

**Limitation:** the tool ranks by views across the whole channel. To study "top 50 of the last 150 uploads", select the videos first (e.g. with `tuberunner research videos --max-scan 150 --skip-analysis` or the metadata tool's manifest) and fetch those. Auto-captions have machine punctuation, so sentence-length numbers are approximate. Word counts and durations are reliable.

## 2. What to measure (checklist)

- **Budget:** duration, word count, words per minute; split by format if the runtimes are bimodal.
- **Opening:** the first 1–3 sentences (formula, time to the first hook), the first 60–90 s.
- **Structure:** the beat map (hook, setup, escalation, payoff/reveal, climax, exit), pacing shifts, and how multi-part topics are condensed.
- **Prose:** sentence length distribution, sentence-initial transitions ("Meanwhile", "Suddenly"), causal connectors (", but", ", so"), tense and point of view, direct vs reported speech.
- **Entities and clarity:** how and when people, products, or key concepts are named and introduced.
- **Safety language:** euphemisms for sensitive topics (monetization), and words they avoid.
- **Endings and CTAs:** how videos end, and whether they ask for a like, subscribe, or comment.
- **Commentary:** share of opinion or analysis vs pure summary/description.
- **Original audio:** speaker-change `>>` markers show inserted source/interview clips.

## 3. Writing it up

Give the budget and pacing numbers, the opening formula, the beat map, a phrase bank of transferable building blocks (no source-specific sentences), the safety lexicon, commentary requirements, a workflow, an output format, and a quality rubric. Never let a script reuse competitor sentences.
