# Playbook Pack Contract

TubeRunner separates **workflow tools** (this core plugin) from **niche playbooks** (data and craft benchmarks). This lets a channel owner start with a blank playbook or install a pre-built add-on playbook plugin sold separately.

## Where a Playbook Can Live

1. **Inside a channel workspace:** `playbooks/<slug>/` (created by `tuberunner init`).
2. **As a standalone Antigravity add-on plugin:** `tuberunner-playbook-<slug>` (created by `tuberunner playbook-pack init`).

When both exist, `channel.yaml`'s `playbook: <slug>` points to the active slug.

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
uv run tuberunner playbook-pack init --niche "<niche>" --format <shorts|long-form|both> --out ../tuberunner-playbook-<slug>
```

Populate `skills/<slug>/references/*.md` using `channel-research` findings (with `[measured]` and `[observed]` tags and no plot/channel-private leaks), then distribute the generated plugin directory.
