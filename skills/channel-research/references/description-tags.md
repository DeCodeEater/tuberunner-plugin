# Method: Description & Tags

**Feeds:** the playbook's `references/description-tags.md`.
**Tool:** `tools/research/fetch_competitor_metadata.py`. It uses the same top/recent selection as the video fetcher but reads metadata only (no download), so 50+ videos are cheap.

## 1. Run

```bash
uv run tuberunner research metadata https://www.youtube.com/@<handle> --content-type videos --top-n 25 --recent-n 25
```

Use `--content-type shorts` for Shorts and `--max-scan N` to restrict "top" to the last N uploads. Outputs in `research/metadata/<slug>/`:

- `report.md`: description length, first-line length (the part shown above "...more"), template lines reused across videos, links and domains, call-to-action and policy keywords, tags per video, tag-field length (YouTube's limit is 500 characters), tags that repeat the title, hashtags, chapters, categories, and a per-video table.
- `descriptions.txt`: every description in full, with its tags, for reading.
- `manifest.json`: everything above per video, plus the corpus summary.

Per-video metadata is cached in `.cache/metadata/`; pass `--refresh-metadata` to re-fetch.

## 2. What to measure (checklist)

- **Structure:** how many lines, what the first line does (premise? film name? hook?), and what follows (links, credits, disclaimers, hashtags).
- **Template text:** lines reused in at least half the videos. That's the channel's footer.
- **Links:** where they point (second channel, socials, Patreon, merch, sponsors).
- **Hashtags:** count, which ones, and where (description vs title). YouTube shows the first three above the title.
- **Tags:** do they use them at all, how many, how long, and do they repeat the title? Tags are hidden on the watch page but exposed in metadata. Many big channels leave them empty, and YouTube says they matter little, so don't over-interpret them.
- **Chapters:** present or not (timestamps in the description or YouTube's chapter list).
- **Top vs recent:** has the format changed?

## 3. Writing it up

Give a short description template (with a labelled competitor example), rules for links, hashtags, tags and chapters, and anything the copyright rulebook requires there (e.g., no piracy keywords, G1.8).
