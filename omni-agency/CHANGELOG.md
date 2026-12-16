# Changelog

## v4 (2026-12-16)
- Narrowed the skill description so it triggers on end-to-end build requests only, not on every question.
- Added Step 0: a single consolidated intake message (credentials, sign-ins, foreseeable approvals, at most two decisions with defaults), so the owner is asked once.
- Added complexity tiers S / M / L that set roles, ledger use and checkpoints; tier L checks in once after the architecture choice.
- L-tier architecture decisions must compare at least two options with sources.
- Added a fixed final report format (result, location, how to run, tests, decisions, owner actions, sources).
- Added host limits for the Claude app cloud workspace (network allowlist, no GPU, servers stop after the reply) and for Claude Code.
- Guardrail: never type passwords or API keys into web forms; use the host's secure sign-in.
- Preferences: stack scales with tier; credential file is the project `.env` or an owner-named path; no searching other folders for secrets.
- Removed CREATE DEPARTMENT and IMPROVE PROFILE commands; kept EXECUTE, RECRUIT, CREATE PROFILE, AUDIT.

## v3
- Autonomous execution contract, environment preflight, approval gates, department catalog, profile template.
