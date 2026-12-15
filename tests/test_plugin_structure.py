"""Plugin manifest, Antigravity limits, ADR, and hygiene tests for tuberunner."""

from __future__ import annotations

import json
import re
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
ALLOWED_PLUGIN_KEYS = {
    "name",
    "displayName",
    "version",
    "description",
    "logo",
    "suggestedPrompts",
    "author",
    "homepage",
    "repository",
    "disabled",
}
EXPECTED_SKILLS = {
    "channel-onboarding",
    "channel-research",
    "reference-video-analysis",
    "channel-analytics",
    "video-production",
}
EXPECTED_AGENTS = ["script-reviewer.md", "video-editor.md"]
EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001FAFF"
    "\u2600-\u27BF"
    "]+"
)


def _parse_frontmatter(text: str) -> tuple[dict, str]:
    match = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n(.*)$", text, flags=re.DOTALL)
    assert match is not None, "Missing YAML frontmatter"
    meta = yaml.safe_load(match.group(1))
    assert isinstance(meta, dict), "Frontmatter must be a mapping"
    return meta, match.group(2)


def test_core_plugin_manifest_and_structure() -> None:
    manifest_path = REPO_ROOT / "plugin.json"
    assert manifest_path.is_file()
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert set(data.keys()).issubset(ALLOWED_PLUGIN_KEYS)
    assert data["name"] == "tuberunner"
    assert (REPO_ROOT / data["logo"]).is_file()

    skill_files = list((REPO_ROOT / "skills").glob("*/SKILL.md"))
    assert {p.parent.name for p in skill_files} == EXPECTED_SKILLS

    agent_files = sorted((REPO_ROOT / "agents").glob("*.md"), key=lambda p: p.name)
    assert [p.name for p in agent_files] == EXPECTED_AGENTS
    for agent_md in agent_files:
        meta, body = _parse_frontmatter(agent_md.read_text(encoding="utf-8"))
        assert len(meta["name"]) <= 64
        assert len(meta["description"]) <= 1_024
        assert len(body.encode("utf-8")) < 24_000

    assert (REPO_ROOT / "docs" / "architecture" / "adr-001-core-plugin-architecture.md").is_file()


def test_no_emoji_characters_in_plugin_files() -> None:
    for folder in ("agents", "rules", "skills", "src", "docs"):
        for path in (REPO_ROOT / folder).rglob("*"):
            if not path.is_file() or "__pycache__" in path.parts:
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            assert not EMOJI_RE.search(text), f"Found emoji/dingbat in {path}"
    readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    assert not EMOJI_RE.search(readme), "Found emoji/dingbat in README.md"
