# Playbook Pack Contract

TubeRunner separates **workflow tools** (this core plugin) from **niche playbooks and niche extension plugins** (data, craft benchmarks, and niche-specific tools). This lets a channel owner start with a blank playbook or install a pre-built add-on plugin sold or distributed separately.

## Where a Playbook Can Live

1. **Inside a channel workspace:** `playbooks/<slug>/` (created by `tuberunner init`).
2. **As a standalone Antigravity add-on playbook pack:** `tuberunner-playbook-<slug>` (created by `tuberunner playbook-pack init`).
3. **Inside a full Niche Extension Plugin:** e.g. `tuberunner-movie-recaps`, which bundles format-specific niche playbooks (`movie-recaps-shorts` and `movie-recaps-long-form`) together with niche-scoped rules (`rules/AGENTS.md`), niche skills, niche agents, and a standalone CLI (`recap`).

When both exist, `channel.yaml`'s `playbook: <slug>` (or `playbooks: {shorts: <slug>, long-form: <slug>}` for `format: both` channels) points to the active slug(s). `tuberunner status` resolves playbooks across workspace `playbooks/`, `.agents/skills/`, and installed Antigravity plugins (`~/.gemini/config/plugins/*/skills/`).

## Required Files Inside a Playbook

```text
<playbook-slug>/
├── playbook.yaml
├── SKILL.md
└── references/
    ├── titles.md
    ├── thumbnails.md
    ├── description-tags.md
    ├── scripts.md
    ├── visual-editing.md
    └── audio-bgm.md
```

### `playbook.yaml`

```yaml
schema_version: 1
slug: tech-reviews-shorts
niche: tech-reviews
format: shorts
areas:
  - titles
  - thumbnails
  - description-tags
  - scripts
  - visual-editing
  - audio-bgm
corpus:
  competitors: []
  last_updated: null
```

## Packaging a Sellable Add-On Playbook

To scaffold a clean, standalone Antigravity plugin for any niche:

```bash
tuberunner playbook-pack init --niche "<niche>" --format <shorts|long-form|both> --out ../tuberunner-playbook-<slug>
```

Populate `skills/<slug>/references/*.md` using `channel-research` findings (with `[measured]` and `[observed]` tags and no source-specific or channel-private leaks), then distribute the generated plugin directory.
