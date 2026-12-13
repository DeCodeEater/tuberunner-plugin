---
name: channel-research
description: Research a YouTube channel (usually a competitor in your niche) across titles, thumbnails, descriptions and tags, scripts, visual editing, and audio/BGM, then write the findings into your channel's niche playbook. Use when asked to study, audit, reverse-engineer, benchmark, or refresh research on a channel or niche, or to fill a gap in a playbook.
---

# Channel Research

This is the **method** skill: how to study a competitor channel and write reusable craft findings into your niche playbook. It works for any YouTube niche.

## Where Results Go (Three Layers)

| Layer | Answers | Lives in | Who changes it |
|---|---|---|---|
| **Method** | *How* do we study a channel? | this skill | plugin updates |
| **Playbook** | *What works* in a niche, per format? | `playbooks/<slug>/references/<area>.md` (or add-on playbook pack) | **research writes here** |
| **Brand** | What does *your channel* choose? | `brand/brand.md` | **the user decides.** Research never edits brand files; flag conflicts instead |

Raw downloads go to `research/` (gitignored in your workspace). Never commit raw competitor downloads.

## Areas, Tools, and Files

All tools run from your workspace root via `uv run tuberunner research <tool> ...`:

| Area | Command | Raw output (`research/...`) | Method guide | Playbook file |
|---|---|---|---|---|
| Titles | `tuberunner research titles` | `titles/<slug>/` | [references/titles.md](references/titles.md) | `references/titles.md` |
| Thumbnails | `tuberunner research thumbnails` (or `videos --with-thumbnails`) | `thumbnails/<slug>/` | [references/thumbnails.md](references/thumbnails.md) | `references/thumbnails.md` |
| Description & tags | `tuberunner research metadata` | `metadata/<slug>/` | [references/description-tags.md](references/description-tags.md) | `references/description-tags.md` |
| Scripts | `tuberunner research scripts` | `scripts/<file>.txt` | [references/scripts.md](references/scripts.md) | `references/scripts.md` |
| Visual editing | `tuberunner research videos` | `videos/<slug>/` | [references/visual-editing.md](references/visual-editing.md) | `references/visual-editing.md` |
| Audio & BGM | `tuberunner research videos`, then `tuberunner research audio-bgm` | `videos/<slug>/analysis/<id>/audio_bgm.json` | [references/audio-bgm.md](references/audio-bgm.md) | `references/audio-bgm.md` |
| Optional URL watch | `uv run --env-file .env tuberunner research gemini-watch` | custom `--out` | — | spot-check `[observed]` claims |

## Workflow

1. **Scope.** Check `channel.yaml` for the active format (`shorts` vs `long-form`) and playbook slug. Read the playbook first: note what is already measured, the corpus dates, and any gaps marked "not yet researched".
2. **Sample.** Compare **top-watched vs most-recent** so you can separate what made the hits from what the channel does now. Defaults: 5 + 5 for heavy downloads (video, audio, visual), 25 + 25 for light metadata, the full catalog for titles, 50 transcripts for scripts. Use `--max-scan N` to restrict "top-watched" to the last N uploads when a channel's style has changed.
3. **Fetch and measure** with the area's command (see its method guide).
4. **Inspect.** Read the generated summaries, look at contact sheets and level plots, and spot-check numbers against the footage. Label every claim **[measured]** (tool output), **[observed]** (seen or heard by you), or **[inferred]** (a reasonable reading, not proven).
5. **Write into the playbook's area file.** Start with a `Corpus` block (competitor, n, date range, tool, run date). Give medians with ranges. Keep `SKILL.md` summary in sync if a headline number changes.
6. **Flag brand impacts.** If a finding contradicts `brand/brand.md`, tell the user and quote both numbers. Do not edit `brand/brand.md`.
7. **Report back:** what changed, the confidence, and the remaining gaps.

## Rules

- **Analysis only.** Competitor footage, audio, titles, and thumbnails are for measurement. Never reuse them in published videos. Quote competitor titles or lines only as short, labelled pattern examples.
- **Transferable craft.** Playbooks hold reusable patterns (rhythm, structure, levels, layouts), not source-specific plot summaries or private channel details.
- **Be gentle with YouTube.** 360p downloads, modest samples, and built-in caches (`.cache/`). Re-fetch only with `--refresh-*` flags.
