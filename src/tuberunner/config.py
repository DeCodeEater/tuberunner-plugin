"""Workspace configuration, blank playbook templates, and add-on playbook packs."""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import yaml

PLAYBOOK_AREAS: tuple[str, ...] = (
    "titles",
    "thumbnails",
    "description-tags",
    "scripts",
    "visual-editing",
    "audio-bgm",
)

AREA_TITLES: dict[str, str] = {
    "titles": "Titles",
    "thumbnails": "Thumbnails",
    "description-tags": "Descriptions and Tags",
    "scripts": "Scripts and Narration",
    "visual-editing": "Visual Editing and Pacing",
    "audio-bgm": "Audio and Background Music",
}

ALLOWED_FORMATS = ("shorts", "long-form", "both")
ALLOWED_EDITORS = ("chatcut", "ffmpeg", "manual")
CONFIG_FILENAME = "channel.yaml"


def slugify(text: str) -> str:
    """Convert arbitrary text into a lowercase kebab-case identifier."""
    cleaned = re.sub(r"[^a-z0-9]+", "-", text.strip().lower()).strip("-")
    if not cleaned:
        raise ValueError(f"Cannot derive a valid slug from {text!r}")
    return cleaned


@dataclass(slots=True)
class ChannelConfig:
    """Configuration for a TubeRunner channel workspace."""

    name: str
    slug: str
    niche: str
    format: str
    playbook: str
    language: str = "en"
    editor: str = "chatcut"
    research_dir: str = "research"
    projects_dir: str = "projects"
    analytics_dir: str = "analytics"
    playbooks_dir: str = "playbooks"
    cache_dir: str = ".cache"

    def to_dict(self) -> dict[str, Any]:
        """Serialize config to a plain dictionary."""
        return asdict(self)


def load_config(workspace: Path | None = None) -> ChannelConfig:
    """Load channel.yaml from the given workspace directory (defaults to CWD)."""
    root = (workspace or Path.cwd()).resolve()
    config_path = root / CONFIG_FILENAME
    if not config_path.is_file():
        raise FileNotFoundError(
            f"No {CONFIG_FILENAME} found in {root}. Run `tuberunner init` first."
        )

    raw = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
    if not isinstance(raw, dict):
        raise ValueError(f"Invalid {CONFIG_FILENAME}: expected a YAML mapping.")

    required = ("name", "slug", "niche", "format", "playbook")
    missing = [key for key in required if not raw.get(key)]
    if missing:
        raise ValueError(
            f"Invalid {CONFIG_FILENAME}: missing required keys: {', '.join(missing)}"
        )

    return ChannelConfig(
        name=str(raw["name"]),
        slug=str(raw["slug"]),
        niche=str(raw["niche"]),
        format=str(raw["format"]),
        playbook=str(raw["playbook"]),
        language=str(raw.get("language", "en")),
        editor=str(raw.get("editor", "chatcut")),
        research_dir=str(raw.get("research_dir", "research")),
        projects_dir=str(raw.get("projects_dir", "projects")),
        analytics_dir=str(raw.get("analytics_dir", "analytics")),
        playbooks_dir=str(raw.get("playbooks_dir", "playbooks")),
        cache_dir=str(raw.get("cache_dir", ".cache")),
    )


def resolve_playbook_path(
    config: ChannelConfig, workspace: Path | None = None
) -> tuple[Path | None, str]:
    """Locate the configured playbook in the workspace or report it as external/missing."""
    root = (workspace or Path.cwd()).resolve()
    candidates = [
        (root / config.playbooks_dir / config.playbook, "workspace-playbook"),
        (root / ".agents" / "skills" / config.playbook, "workspace-skill"),
    ]
    for path, source in candidates:
        if path.is_dir() and (path / "SKILL.md").is_file():
            return path, source
    return None, "external-or-missing"


def write_blank_playbook(
    target_dir: Path, slug: str, niche: str, fmt: str
) -> list[Path]:
    """Create a blank playbook skill directory with playbook.yaml, SKILL.md, and 6 area files."""
    if fmt not in ALLOWED_FORMATS:
        raise ValueError(f"Unsupported format {fmt!r}; expected one of {ALLOWED_FORMATS}")

    target_dir.mkdir(parents=True, exist_ok=True)
    refs_dir = target_dir / "references"
    refs_dir.mkdir(parents=True, exist_ok=True)

    written: list[Path] = []

    manifest = {
        "schema_version": 1,
        "slug": slug,
        "niche": niche,
        "format": fmt,
        "areas": list(PLAYBOOK_AREAS),
        "corpus": {
            "competitors": [],
            "last_updated": None,
        },
    }
    manifest_path = target_dir / "playbook.yaml"
    manifest_path.write_text(
        yaml.safe_dump(manifest, sort_keys=False), encoding="utf-8"
    )
    written.append(manifest_path)

    skill_description = (
        f"Niche playbook for {niche} ({fmt}). Stores measured competitor benchmarks, "
        "patterns, and pitfalls across titles, thumbnails, descriptions, scripts, "
        "visual editing, and audio/BGM."
    )
    area_links = "\n".join(
        f"- [{AREA_TITLES[area]}](references/{area}.md)" for area in PLAYBOOK_AREAS
    )
    skill_md = f"""---
name: {slug}
description: {skill_description}
---

# {niche} ({fmt}) Playbook

This playbook holds transferable craft and measured ranges for the **{niche}** niche ({fmt}).
Populate each area below using the `channel-research` skill, or install a pre-built playbook pack.

## Areas

{area_links}

## Rules

- Tag every claim as `[measured]`, `[observed]`, or `[inferred]`.
- Keep source-specific or channel-private details out of the playbook; put channel choices in `brand/brand.md`.
"""
    skill_path = target_dir / "SKILL.md"
    skill_path.write_text(skill_md, encoding="utf-8")
    written.append(skill_path)

    for area in PLAYBOOK_AREAS:
        title = AREA_TITLES[area]
        ref_path = refs_dir / f"{area}.md"
        ref_content = f"""# {title}

## Corpus

- Competitors: not yet researched
- Sample size: 0
- Date range: n/a
- Last updated: n/a

## Measured Ranges

- Not yet measured.

## Patterns

- No patterns recorded yet.

## Pitfalls

- No pitfalls recorded yet.
"""
        ref_path.write_text(ref_content, encoding="utf-8")
        written.append(ref_path)

    return written


def _brand_template(name: str, niche: str, fmt: str, editor: str) -> str:
    return f"""# {name} Brand Guide

- **Niche:** {niche}
- **Format:** {fmt}
- **Primary Editor:** {editor}

This file records your channel's own creative choices. Where this file adds to or departs from the niche playbook, this file wins. Copyright and originality rules always take precedence.

## Voice and Tone

- Narrator persona, pacing, and vocabulary preferences:

## Visual Style

- Aspect ratio, framing, typography, color treatment, and on-screen text rules:

## Audio and Music

- Target loudness (e.g., -14 LUFS / -1.5 dBTP), voice-to-BGM balance, and music mood:

## Formatting and Packaging

- Title style, thumbnail conventions, description template, and hashtags:

## Hard Rules

- Things this channel never does:
"""


def init_workspace(
    workspace: Path,
    name: str,
    niche: str,
    fmt: str = "shorts",
    playbook: str | None = None,
    editor: str = "chatcut",
    language: str = "en",
    create_playbook: bool = True,
) -> dict[str, Path]:
    """Scaffold a clean TubeRunner channel workspace."""
    if fmt not in ALLOWED_FORMATS:
        raise ValueError(f"Unsupported format {fmt!r}; expected one of {ALLOWED_FORMATS}")
    if editor not in ALLOWED_EDITORS:
        raise ValueError(f"Unsupported editor {editor!r}; expected one of {ALLOWED_EDITORS}")

    root = workspace.resolve()
    root.mkdir(parents=True, exist_ok=True)

    channel_slug = slugify(name)
    niche_slug = slugify(niche)
    playbook_slug = slugify(playbook) if playbook else f"{niche_slug}-{fmt}"

    config = ChannelConfig(
        name=name.strip(),
        slug=channel_slug,
        niche=niche_slug,
        format=fmt,
        playbook=playbook_slug,
        language=language.strip() or "en",
        editor=editor,
    )

    config_path = root / CONFIG_FILENAME
    config_path.write_text(
        yaml.safe_dump(config.to_dict(), sort_keys=False), encoding="utf-8"
    )

    brand_dir = root / "brand"
    brand_dir.mkdir(parents=True, exist_ok=True)
    brand_path = brand_dir / "brand.md"
    if not brand_path.exists():
        brand_path.write_text(
            _brand_template(config.name, niche.strip(), fmt, editor),
            encoding="utf-8",
        )

    for rel in (
        config.projects_dir,
        config.research_dir,
        config.analytics_dir,
        config.playbooks_dir,
    ):
        (root / rel).mkdir(parents=True, exist_ok=True)

    result: dict[str, Path] = {
        "config": config_path,
        "brand": brand_path,
        "projects": root / config.projects_dir,
        "research": root / config.research_dir,
        "analytics": root / config.analytics_dir,
    }

    if create_playbook:
        pb_dir = root / config.playbooks_dir / playbook_slug
        write_blank_playbook(pb_dir, slug=playbook_slug, niche=niche.strip(), fmt=fmt)
        result["playbook"] = pb_dir

    return result


def init_playbook_pack(
    out_dir: Path,
    niche: str,
    fmt: str = "shorts",
    display_name: str | None = None,
) -> dict[str, Path]:
    """Scaffold a standalone sellable Antigravity add-on playbook plugin."""
    if fmt not in ALLOWED_FORMATS:
        raise ValueError(f"Unsupported format {fmt!r}; expected one of {ALLOWED_FORMATS}")

    root = out_dir.resolve()
    root.mkdir(parents=True, exist_ok=True)

    niche_slug = slugify(niche)
    skill_slug = f"{niche_slug}-{fmt}"
    plugin_name = f"tuberunner-playbook-{skill_slug}"
    human_title = display_name.strip() if display_name else f"TubeRunner Playbook: {niche.strip()} ({fmt})"

    manifest = {
        "name": plugin_name,
        "displayName": human_title,
        "version": "0.1.0",
        "description": f"Pre-built TubeRunner niche playbook for {niche.strip()} ({fmt}) YouTube channels.",
        "suggestedPrompts": [
            f"Use the {skill_slug} playbook to plan my next {fmt} video",
            f"Audit my script against the {skill_slug} playbook",
            f"Refresh the {skill_slug} playbook with new competitor research",
        ],
    }
    manifest_path = root / "plugin.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    skill_dir = root / "skills" / skill_slug
    write_blank_playbook(skill_dir, slug=skill_slug, niche=niche.strip(), fmt=fmt)

    readme_path = root / "README.md"
    readme_path.write_text(
        f"""# {human_title}

Add-on playbook package for **TubeRunner**.

## Contents

- `skills/{skill_slug}/SKILL.md`: Playbook entry point
- `skills/{skill_slug}/playbook.yaml`: Playbook metadata and corpus tracking
- `skills/{skill_slug}/references/*.md`: Area benchmarks (titles, thumbnails, descriptions/tags, scripts, visual editing, audio/BGM)

## Usage

Install this plugin alongside TubeRunner, then configure your channel workspace's `channel.yaml` with:

```yaml
playbook: {skill_slug}
```
""",
        encoding="utf-8",
    )

    return {
        "plugin_manifest": manifest_path,
        "skill_dir": skill_dir,
        "readme": readme_path,
    }
