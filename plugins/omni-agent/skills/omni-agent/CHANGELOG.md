# Changelog

## v5 (2026-12-16)
Learned from a real end-to-end run (TXT RAG: local, then HF ZeroGPU Space, then AWS EC2, then GitHub Actions to both).
- **End to end by default:** build, local, deploy, CI/CD, live verification. "local only" opts out. v4 stopped after local hosting.
- **New `references/deployment.md`:**
  - HF-first decision table with AWS escalation criteria;
  - HF facts (cpu-basic Docker/Gradio = 402 PRO only; Gradio on ZeroGPU is free; no `@spaces.GPU` needed);
  - one core with two front-ends (FastAPI/Docker and Gradio);
  - public-demo hardening;
  - secrets handling per platform;
  - EC2 recipe (free-tier type, IMDSv2, 80/443 only, SSM instead of SSH, Parameter Store, Caddy + sslip.io HTTPS, boot-time redeploy);
  - GitHub CI/CD with OIDC, including the immutable-subject fix;
  - live verification checklist.
- **New `templates/`:** generic `deploy_space.py`, `aws_ec2.sh`, `user-data.sh`, `deploy.sh`, `ci.yml` and `guard.py`.
- **Intake:** lists existing key names and signed-in CLI accounts (and flags account mismatches); asks once for deployment and public-exposure approval.
- **Providers:** choose ones whose keys already exist (Groq first). Check the provider's deprecation page before picking a model.
- **Procedure:** verify volatile facts live with side-effect-free probes, and test the owner's claims instead of arguing. Exercise the running app with real inputs (live bugs escaped the unit tests). Add a regression test per live bug.
- **Windows host section:**
  - cp1252 default encoding (always use `encoding="utf-8"`);
  - `MSYS_NO_PATHCONV=1`; `cygpath -m` for `aws.exe file://`;
  - `trap ... EXIT` for secret temp files;
  - LF via `.gitattributes`;
  - CLIs and user env vars missing from the session PATH/env (check install dirs and the registry).
- **Guardrails:** deletions always confirmed and verified; secrets passed by stdin or mode-600 temp files; staged-diff secret scan before commits.
- **Completion gate:** requires a live request answered, CI green on a real push, and teardown commands.
- **Report format:** gains a **Live** section (URLs, permanence, CI status) and stop/destroy commands.
- **Preferences:** credential file via `SECRET_PATH_API_KEYS_AGENT`; LLM provider order; deployment block (primary HF ZeroGPU, escalate to AWS EC2 in ap-southeast-2, public, approve once at intake).
- **New command:** `DEPLOY <project>`.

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
