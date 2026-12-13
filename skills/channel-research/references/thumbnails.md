# Method: Thumbnails

**Feeds:** the playbook's `references/thumbnails.md`.
**Tools:** `tools/research/fetch_competitor_thumbnails.py` (top N by views, numbered contact sheets) or `fetch_competitor_videos.py --with-thumbnails` (the thumbnails of exactly the videos you analyzed, so you can match each one to its frame).

## 1. Run

```bash
# Top 50 by views, with contact sheets
uv run tuberunner research thumbnails --url https://www.youtube.com/@<handle>/videos --limit 50

# Or alongside the video corpus
uv run tuberunner research videos <channel_url> --top-n 5 --recent-n 5 --with-thumbnails
```

Outputs: ranked full-resolution JPGs, `manifest.json`, `index.txt`, and numbered `contact_sheet_*.jpg` grids. Open the contact sheets and individual files with your image viewer and describe what you see.

## 2. What to measure (checklist)

- **Designed or raw?** Is it a frame from the video (match it to the video by eye or by mean absolute difference against sampled frames; note where in the video it comes from) or a made/AI image?
- **Text:** present or not, word count, font, size, colour, stroke, position. Diegetic text vs overlaid text.
- **Subject:** how many people, scale (face close-up / chest-up / full body), expression, gaze (at camera or away), cutout treatment (strokes, glows).
- **Composition:** archetype (character vs threat, aerial spectacle, standoff), thirds placement, eye path (1st, 2nd, 3rd), safe zones (bottom-right timestamp).
- **Colour and exposure:** mean luma, contrast (P5/P95), base palette and accent hex values with their pixel share, warm vs cool.
- **Graphics:** arrows, circles, emoji, borders, logos, badges, split screens.
- **Pairing:** what the thumbnail shows that the title doesn't say.
- **Shorts:** YouTube renders a Shorts frame as a 9:16 crop over a blurred copy. Don't mistake that for a design choice.

## 3. Writing it up

Give the non-negotiables (what 10/10 do), the composition archetypes, colour targets with hex values, production paths (real frame / enhanced / AI concept that depicts something true to the film), a deliverable format, and a checklist. Never copy, trace, or re-upload a competitor thumbnail.
