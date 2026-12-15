"""Phase 1 tests: plugin manifest, doc limits, workspace init, and playbook-pack contract."""

from __future__ import annotations

import json
import re
from pathlib import Path

import yaml

from tuberunner import cli
from tuberunner.config import (
    PLAYBOOK_AREAS,
    init_workspace,
    load_config,
    resolve_playbook_path,
    resolve_playbook_slug,
)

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


def _parse_frontmatter(text: str) -> tuple[dict, str]:
    match = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n(.*)$", text, flags=re.DOTALL)
    assert match is not None, "Missing YAML frontmatter"
    meta = yaml.safe_load(match.group(1))
    assert isinstance(meta, dict), "Frontmatter must be a mapping"
    return meta, match.group(2)


def test_plugin_manifest_valid() -> None:
    manifest_path = REPO_ROOT / "plugin.json"
    assert manifest_path.is_file()
    data = json.loads(manifest_path.read_text(encoding="utf-8"))

    assert set(data.keys()).issubset(ALLOWED_PLUGIN_KEYS)
    assert re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", data["name"])
    assert isinstance(data["description"], str) and data["description"].strip()

    logo_path = REPO_ROOT / data["logo"]
    assert logo_path.is_file()

    prompts = data["suggestedPrompts"]
    assert isinstance(prompts, list) and len(prompts) == 3
    assert all(isinstance(p, str) and p.strip() for p in prompts)


def test_rules_and_skills_respect_antigravity_limits() -> None:
    agents_md = REPO_ROOT / "rules" / "AGENTS.md"
    assert agents_md.is_file()
    agents_bytes = agents_md.read_bytes()
    assert len(agents_bytes) < 24_000
    assert not agents_md.read_text(encoding="utf-8").lstrip().startswith("---")

    skill_files = list((REPO_ROOT / "skills").glob("*/SKILL.md"))
    assert skill_files, "Expected at least one skill in skills/"
    for skill_md in skill_files:
        text = skill_md.read_text(encoding="utf-8")
        meta, body = _parse_frontmatter(text)
        assert len(meta["name"]) <= 64
        assert len(meta["description"]) <= 1_024
        assert len(body.splitlines()) < 500
        assert len(body.encode("utf-8")) < 24_000


def test_init_workspace_with_blank_playbook(tmp_path: Path) -> None:
    created = init_workspace(
        workspace=tmp_path,
        name="Midnight Tech",
        niche="Tech Reviews",
        fmt="shorts",
    )

    assert created["config"].is_file()
    assert created["brand"].is_file()
    assert created["playbook"].is_dir()

    cfg = load_config(tmp_path)
    assert cfg.name == "Midnight Tech"
    assert cfg.slug == "midnight-tech"
    assert cfg.niche == "tech-reviews"
    assert cfg.format == "shorts"
    assert cfg.playbook == "tech-reviews-shorts"

    pb_path, source = resolve_playbook_path(cfg, tmp_path)
    assert pb_path == created["playbook"]
    assert source == "workspace-playbook"
    assert (pb_path / "playbook.yaml").is_file()
    assert (pb_path / "SKILL.md").is_file()
    for area in PLAYBOOK_AREAS:
        assert (pb_path / "references" / f"{area}.md").is_file()


def test_init_workspace_without_local_playbook(tmp_path: Path) -> None:
    created = init_workspace(
        workspace=tmp_path,
        name="Alpha Finance",
        niche="Personal Finance",
        fmt="long-form",
        create_playbook=False,
    )
    assert "playbook" not in created

    cfg = load_config(tmp_path)
    pb_path, source = resolve_playbook_path(cfg, tmp_path)
    assert pb_path is None
    assert source == "external-or-missing"


def test_cli_init_and_status(tmp_path: Path) -> None:
    rc_init = cli.main(
        [
            "init",
            "--name",
            "Cine Pulse",
            "--niche",
            "film-analysis",
            "--format",
            "shorts",
            "--dir",
            str(tmp_path),
        ]
    )
    assert rc_init == 0
    assert (tmp_path / "channel.yaml").is_file()

    rc_status = cli.main(["status", "--dir", str(tmp_path)])
    assert rc_status == 0


def test_cli_status_missing_workspace_returns_nonzero(tmp_path: Path) -> None:
    assert cli.main(["status", "--dir", str(tmp_path)]) == 1


def test_cli_playbook_pack_init(tmp_path: Path) -> None:
    pack_dir = tmp_path / "pack"
    rc = cli.main(
        [
            "playbook-pack",
            "init",
            "--niche",
            "True Crime",
            "--format",
            "long-form",
            "--out",
            str(pack_dir),
        ]
    )
    assert rc == 0

    manifest = json.loads((pack_dir / "plugin.json").read_text(encoding="utf-8"))
    assert set(manifest.keys()).issubset(ALLOWED_PLUGIN_KEYS)
    assert manifest["name"] == "tuberunner-playbook-true-crime-long-form"

    skill_dir = pack_dir / "skills" / "true-crime-long-form"
    assert (skill_dir / "SKILL.md").is_file()
    assert (skill_dir / "playbook.yaml").is_file()
    for area in PLAYBOOK_AREAS:
        assert (skill_dir / "references" / f"{area}.md").is_file()


def test_init_workspace_both_formats_creates_dual_playbooks(tmp_path: Path) -> None:
    created = init_workspace(
        workspace=tmp_path,
        name="Dual Cinema",
        niche="Movie Recaps",
        fmt="both",
    )
    assert created["playbook_shorts"].is_dir()
    assert created["playbook_long_form"].is_dir()

    cfg = load_config(tmp_path)
    assert cfg.format == "both"
    assert cfg.playbooks == {
        "shorts": "movie-recaps-shorts",
        "long-form": "movie-recaps-long-form",
    }
    assert resolve_playbook_slug(cfg, fmt="shorts") == "movie-recaps-shorts"
    assert resolve_playbook_slug(cfg, fmt="long-form") == "movie-recaps-long-form"

    pb_s, src_s = resolve_playbook_path(cfg, tmp_path, fmt="shorts")
    pb_l, src_l = resolve_playbook_path(cfg, tmp_path, fmt="long-form")
    assert pb_s == created["playbook_shorts"]
    assert src_s == "workspace-playbook"
    assert pb_l == created["playbook_long_form"]
    assert src_l == "workspace-playbook"

    assert cli.main(["status", "--dir", str(tmp_path), "--format", "long-form"]) == 0


def test_resolve_playbook_path_installed_plugin(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    plugins = tmp_path / "plugins"
    skill_dir = plugins / "tuberunner-movie-recaps" / "skills" / "movie-recaps-long-form"
    skill_dir.mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text("---\nname: movie-recaps-long-form\n---\n", encoding="utf-8")

    init_workspace(
        workspace=ws,
        name="Recap Hub",
        niche="movie-recaps",
        fmt="both",
        create_playbook=False,
    )
    cfg = load_config(ws)
    pb_path, source = resolve_playbook_path(cfg, ws, fmt="long-form", plugins_dir=plugins)
    assert pb_path == skill_dir
    assert source == "installed-plugin:tuberunner-movie-recaps"
