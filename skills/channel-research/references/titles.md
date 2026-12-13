# Method: Titles

**Feeds:** the playbook's `references/titles.md`.
**Tool:** `tools/research/fetch_competitor_titles.py`. It scans a channel's whole upload list (no downloads) and compares the all-time top N with the most recent N.

## 1. Run

```bash
uv run tuberunner research titles --url https://www.youtube.com/@<handle>/videos --top-n 100 --recent-n 100 --output-dir research/titles/<handle>
```

Use `/shorts` in the URL for Shorts. Outputs: `manifest.json` (every title with views, date, and per-title features), `top_titles.txt`, and `analysis_report.md` (length, openers, archetypes, connectors, casing, all-time vs recent). Listings are cached in `.cache/titles/`; pass `--refresh` to re-scan.

## 2. What to measure (checklist)

- **Length:** words and characters (median, P10/P90) for all-time top vs recent. For Shorts, measure the core title without hashtags.
- **Structure:** archetypes (premise + stakes, twist with "but" / "only to", consequence, world rule, dramatic irony), the opening word or phrase, beat count, tense, point of view.
- **Connectors:** "but", "after", "when", "unaware", "only to" and so on, as a share of titles.
- **Specificity:** numbers, years, scale words, proper names (does the title name the film?).
- **Formatting:** casing (Title Case vs sentence case vs ALL CAPS words), punctuation (`: ? ! .`), emoji, hashtags inside the title.
- **Change over time:** split the catalog into eras if the style shifted. A recent shift matters more than the all-time average.
- **Pairing:** what the title leaves to the thumbnail and the first spoken line (no repeated words = a curiosity gap). Check this against the thumbnail and script research.
- **Performance lifts:** when the sample allows, compare median views for titles with vs without a feature, within one era, and name the confounds (genre, film popularity).

## 3. Writing it up

Give a short "at a glance" table, the archetypes with formulas and 1–2 labelled example titles each, formatting rules, a draft-and-score workflow, and common mistakes. Never let our titles copy a competitor title.
