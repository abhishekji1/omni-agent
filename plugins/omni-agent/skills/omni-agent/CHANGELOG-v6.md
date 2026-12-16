# v6.1.1 (2026-12-17)
- Plugin-only zip for the Claude app's plugin upload (manifest at the zip root folder).
- SKILL.md falls back to its own folder when `${CLAUDE_PLUGIN_ROOT}` is not substituted.

# v6.1.0 (2026-12-17): Claude Code plugin
- Repackaged from the Codex layout (`.codex-plugin/`) to Claude Code: `.claude-plugin/plugin.json`, inside a local marketplace (`abhi-omni`) for one-command install.
- Replaced the ChatGPT/Codex runtime adapter with a Claude Code adapter: paths from `${CLAUDE_PLUGIN_ROOT}`, roles as real Agent-tool subagents for tier M and above, a separate reviewer subagent, task-list progress, background Bash for long processes.
- Added the XL tier to the SKILL.md tier table (it existed only in `v6-orchestration.md`).
- Made visibility consistent with the v6 rule: private repo and Space by default, public only on opt-in. `deployment.md` notes that a private repo needs an authenticated EC2 clone.
- Added the RESUME command; removed ChatGPT/Codex host sections.

# v6
Adds XL tier, blueprint intake, durable handoff, ML experiment protocol, Kaggle recovery and multi-account policy, model registry and serving, local SQLite helper. V6 precedence overrides legacy public defaults. Legacy deployment templates retained but must be reviewed and adapted before execution. No live provider integration claimed.
