# ADR-001: Core Plugin Architecture, Dual-Format Playbooks, and Local Execution

## Status
Accepted

## Context
TubeRunner serves as the core operating system plugin for YouTube channel workspaces, while niche extension plugins (such as `tuberunner-movie-recaps`) layer domain-specific workflows, playbooks, subagents, and checks on top. Five structural gaps emerged when running both plugins together across real workspaces:
1. Core `rules/AGENTS.md` had no scope guard, causing `channel-onboarding` instructions to fire in non-YouTube repositories.
2. `tuberunner` was documented as `uv run tuberunner ...` from inside the plugin repo rather than a global editable `uv tool`, and the bundled analytics MCP server only checked `Path.cwd()` instead of accepting an explicit `workspace_dir`.
3. `channel.yaml` only supported a single `playbook: <slug>` string, which could not route `format: both` channels cleanly between separate `shorts` and `long-form` playbooks, and `resolve_playbook_path()` did not inspect installed Antigravity plugins.
4. Core `video-editor` and `script-reviewer` agents lacked explicit per-project format resolution and niche-subagent handoff contracts.
5. Core FFmpeg helpers decoded on the CPU (`i5-7200U`) instead of offloading to Windows D3D11VA/Quick Sync and fast `-ss` input seeking.

## Decision
1. **Scoped Workspace Rules:** Guard `rules/AGENTS.md` so it activates automatically when `channel.yaml` is present or when the user asks for a TubeRunner/YouTube task.
2. **Global Editable CLI + Directory Junction + MCP `workspace_dir`:** Install `tuberunner` and `tuberunner-analytics-mcp` globally via `uv tool install --editable . --force`, link `~/.gemini/config/plugins/tuberunner` via a Windows Directory Junction to the repository, and add an optional `workspace_dir` parameter to all `tuberunner-youtube-analytics` MCP tools.
3. **Multi-Format Playbook Contract:** Support optional `playbooks: {shorts: <slug>, long-form: <slug>}` in `channel.yaml` alongside backwards-compatible `playbook: <slug>`, scaffold both playbooks when `tuberunner init --format both` is used, and resolve playbooks across `playbooks/`, `.agents/skills/`, and installed plugins (`~/.gemini/config/plugins/*/skills/`).
4. **Core-to-Niche Agent Handshake:** Require `script-reviewer` and `video-editor` to resolve per-project format (`BRIEF.md` -> `channel.yaml`) before loading playbooks, and document how niche subagents (`footage-watcher`, `shot-director`) plug into Stages 1-4.
5. **Windows iGPU Offload & Fast Seeking:** Centralize `-hwaccel d3d11va` decode (with automatic software fallback) in `tuberunner.editing._common.run_ffmpeg_decode`, use `h264_qsv` for `--preview` renders on Windows, and use `-ss` input-seek contact sheets in `tuberunner.research.reference.render_contact_sheet`.

## Trade-offs
- **Accepted:** Linking `~/.gemini/config/plugins/tuberunner` via a Directory Junction couples the live Antigravity runtime to the checked-out Git branch.
- **Mitigation:** All changes land on dedicated feature branches with `pytest` gates (including `tests/test_plugin_structure.py`) passing before pushing.
