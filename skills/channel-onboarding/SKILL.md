---
name: channel-onboarding
description: Set up a new TubeRunner YouTube channel workspace from scratch. Asks the user for their channel name, niche, format, and playbook choice, runs tuberunner init, and helps populate brand/brand.md. Use when channel.yaml is missing or when starting a new channel.
---

# Channel Onboarding

Use this skill when a user wants to set up a new YouTube channel workspace or when `channel.yaml` is missing.

## Workflow

1. **Check the workspace first.**
   Run `uv run tuberunner status` (or check if `channel.yaml` exists). If `channel.yaml` already exists, summarize it and ask if the user wants to reconfigure or create a new directory.

2. **Ask 4 quick setup questions** (combine into one concise prompt or `ask_question` call):
   - **Channel name** (e.g., `Midnight Tech`)
   - **Niche** (e.g., `tech-reviews`, `finance`, `movie-recaps`, `gaming`)
   - **Primary format** (`shorts`, `long-form`, or `both`)
   - **Playbook source**:
     - Start with a **blank playbook template** (recommended if building from your own competitor research)
     - Use an **installed add-on playbook pack** (pass `--no-playbook` and set `--playbook <slug>`)

3. **Scaffold the workspace.**
   Run:
   ```bash
   uv run tuberunner init --name "<Name>" --niche "<niche>" --format <shorts|long-form|both>
   ```
   Add `--no-playbook --playbook <slug>` if the user already has a standalone add-on playbook plugin installed.

4. **Draft `brand/brand.md` with the user.**
   Help the user fill in their Voice and Tone, Visual Style, Audio and Music, Formatting, and Hard Rules so every downstream skill respects their channel identity.

5. **Verify.**
   Run `uv run tuberunner status` and confirm `channel.yaml`, `brand/brand.md`, and the playbook resolve cleanly.

## Reference

- [Playbook Pack Contract](references/playbook-contract.md): how blank playbooks and standalone sellable add-on playbook plugins are structured.
