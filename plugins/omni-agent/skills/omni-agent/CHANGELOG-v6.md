# v6.3.0 (2026-12-18)
- Numbered key families: `NAME_1`, `NAME_2` (unsuffixed = 1) are treated as separate accounts of one service; intake shows a key-to-account table and flags misspelled or duplicate keys.
- Keys are mapped to the variable each tool expects only at use time; the owner's key file is never rewritten.
- Automatic fallback to the next key only when a key is invalid, expired or lacks a needed permission. Plan limits and usage quotas stop and ask the owner; keys are never rotated to stretch quotas. Kaggle second keys only for a different, consenting person.

# v6.2.0 (2026-12-17)
- Final report gains a mandatory **Access** table: local, live, admin, API docs, GitHub, CI and model links with status, plus app logins.
- New gitignored `ACCESS.md` in every project holding links, app logins and where provider secrets are stored.
- Split secret handling: provider keys and tokens are never shown; credentials for accounts the project creates are deliverables, shown in the report when the owner asks or when the account is local-only.
- Intake asks whether the app needs logins and whether passwords should be printed in the report. Random passwords only; no `admin123`-style samples.
- Completion gate and live checklist require every link and login to be opened once.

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
