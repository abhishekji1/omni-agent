# Changelog

Newest first. Every version listed with a date has a git tag and a GitHub release. v6.4.0 and v6.4.1 were never packaged on their own; their changes ship in the v6.4.2 commit.

## v7.0.1 (2026-12-20)
- Shorter plugin description (621 to 409 characters): the Claude app's plugin upload refuses descriptions over 500 characters. CI now checks the limit.

## v7.0.0 (2026-12-20)
- **Description pack** for every finished run, kept out of Git (`references/description-pack.md`, SKILL.md step 11): `<Title>_Architecture.png` (lane diagram from `architecture.json`), `<Title>_Interview_Guide.docx` (30-second and 2-minute pitches, the story, every step explained, concept cheat sheet, HR and technical Q&A, honest wording about AI-assisted development, never overclaim, numbers to remember) and `<Title>_Project_Documentation.docx` (formal report). If a `Description` folder exists next to the project (or `OMNI_DESCRIPTION_DIR` names one), they go in its `<Project>_Description` folder, reusing the project's existing one (matched loosely: `AutoClaim_Description` for `AutoClaimAI`); otherwise into a gitignored `Description/` inside the project. Only those three files are replaced. New `templates/description/`: `build_description.py` (`--where`, `--dest`), `build_architecture.py` (matplotlib), `architecture.template.json`, `INTERVIEW_GUIDE.template.md`, `PROJECT_DOCUMENTATION.template.md`. The PNG is also copied to `docs/images/` and `docs/pdf-source/images/` for the Word documentation and the Blueprint. `build_docx.py` gains callout boxes (`> [!SAY]`, `[!READ]`, `[!TIP]`, `[!WARNING]`, `[!NOTE]`, `[!LAYMAN]`).
- The Description pack is local only: `build_description.py` gitignores the sources and in-project pack (also inside a larger repo) and refuses a destination a Git repo would pick up; `deploy_space.py` never uploads `Description` or `.description`; SKILL.md guardrail checks staged paths before every commit. New `templates/docs/render_docx.py` renders Word files to page images (LibreOffice, else Word on Windows; pdftoppm or PyMuPDF). `build_docx.py` takes an optional `header:` label.
- **README showcase** for every project with a GitHub repo, built after the PDF pack and the Description pack (`references/readme-showcase.md`, SKILL.md step 12):
  - the README opens with the pitch, badges (live demo, CI, live check, licence), a 10 to 20 s looping **hero GIF** (at most 5 MB) and a link to the **full 60 to 90 s demo video**, both recorded from the live app;
  - then Try it (each live URL and what a first visit is like), features, quick start for Windows and bash, a Mermaid diagram, one captured sample, stack, tests, the `Documentations/` PDFs, layout, costs and licence (`templates/github/README.template.md`);
  - repo homepage, description and topics; a GitHub release with the MP4 and PDFs on the first deploy and on minor or major bumps; MIT licence for public repos by default;
  - a weekly `live-check` workflow (`templates/ci/live-check.yml`) that opens an issue when a live URL stops answering and closes it when it is back.
- New `templates/demo/record_demo.py`: plays a `demo.json` journey in Chromium with Playwright and records it, with captions, a visible cursor and blurred selectors. It writes `demo.mp4` (H.264), `demo.gif` (palette GIF shrunk to the budget), `demo-poster.png`, a 1280×640 `social-preview.png` and `demo_report.json`, and prints four frames to check by eye. Every result is awaited on real content, and a timeout fails the recording. `$env:` values can be typed into password fields only. `--from-video` handles vhs or screen recordings, `--check` reports the tools, and ffmpeg falls back to `imageio-ffmpeg`. Also `demo.template.json` and `demo.tape` (vhs, for CLI tools).
- The HF Space card moves to `deploy/hf/README.md` (`templates/hf/SPACE_README.template.md`), so the GitHub README has no front matter. `deploy_space.py` uploads it as the Space's README in a single `create_commit`, never uploads `.env`, `.venv` or `__pycache__`, gains `--dry-run`, and warns when neither card exists.
- `ci.yml` no longer redeploys on README, `docs/`, `Documentations/` or LICENSE commits.
- Intake approval covers the demo recording, the release, the live check and the licence ("no demo" opts out). New SHOWCASE command; DOCS also refreshes the README text. Completion gate, final report, preferences (`readme_showcase`, `demo_*`, `space_card`, `github_release`, `live_check`, `license`) and the User Manual screenshots (from the recorder's `screenshot` steps) updated.
- CI records a fixture page and checks the outputs, the refusals, the Space-card upload plan and the workflow YAML, and builds the Description pack into an existing and a missing Description folder. Repo validation now reads `CHANGELOG-v7.md`.

## v6.7.0 (2026-12-20)
- New **Performance Metrics** PDF in every project's `Documentations/` pack (`04_<Title>_Performance_Metrics.pdf`), built on every run that completes or deploys:
  - headline numbers (local and live) with a plain-language summary;
  - response times per endpoint: first request, p50, p95, p99, max;
  - load handling capacity: stepped concurrent users with requests per second, latency percentiles, error rate and 429s, the sustained level and the first failing step, plus CPU and memory of the app during the test;
  - sleep and cold start: Hugging Face Space stage, hardware and sleep time from the runtime API, wake-up time when the Space is found asleep, and every environment's availability;
  - LLM providers: latency and output tokens per second of every entry in the priority list;
  - model quality from the project's evaluation files (with split and dataset), inference speed and size;
  - findings, recommendations and the commands to measure again.
- New `templates/docs/measure_performance.py` (standard library, psutil optional) with `pdf/PERFORMANCE.template.md` and `pdf/performance.template.json`. Safety caps: live load tests need `--allow-live-load` and intake approval, at most 20 users and 20 s per step; LLM endpoints are never load tested; benchmark calls are capped at 5 per provider; `$env:` header values are never written out.
- `llm_router.py` gains `probe(priority)`: one timed call to one entry, no fallback, cooldowns untouched (19 offline tests).
- Preflight lists `PERFORMANCE.md` in the pack. `build_pdf.py` keeps included fragments in their own paragraphs. CI measures a local test server and builds all five PDFs.

## v6.6.0 (2026-12-19)
- Every project gets a top-level `Documentations/` folder holding PDFs only, built at the end of every run that completes, deploys or fails, including later update runs (`references/documentations-pack.md`):
  - **Project Blueprint**: goals, acceptance criteria, architecture, and for each model and tool its resources, licence, hardware, why it was chosen, alternatives rejected, how it works, and a `[!LAYMAN]` plain-language example;
  - **Resources and Quotas**: what is used for which component, every LLM, hosting, CI and library with its limit, reset, current use, cost and the date and source each figure was checked; teardown commands;
  - **User Manual and Sample Tests**: every feature with steps, and real inputs and outputs captured from the running app (local, then live);
  - **Project Failure Report** on failed or partial runs: failed phase, error excerpt, root cause, fix attempts, what works, resources left running and their cost, what is needed, how to resume; set to resolved by a later successful run.
- No owner blueprint: OmniAgent writes its own (`docs/pdf-source/BLUEPRINT.md`) as a draft after intake and finishes it as built. Preflight reports the new mode "generated blueprint + query" on later runs, lists the PDF pack, and warns about an open failure report.
- New templates: `templates/docs/build_pdf.py` (reportlab; title page with status badge, contents page, PDF bookmarks, page n of N, tables, code, callouts, includes, Unicode fonts with ASCII fallback, secret scan), `templates/docs/capture_samples.py` (standard library; HTTP JSON, multipart uploads, Gradio 5/4 API, CLI commands; secrets from `$env:` placeholders, outputs scrubbed), and `templates/docs/pdf/` source templates plus `samples.template.json`.
- Completion gate, final report, DOCS command and preferences updated. CI builds the PDF templates and runs the sample capture.

## v6.5.0 (2026-12-18)
- LLM priority list: keys named `LLM_<n>_<Name>_API_KEY` (for example `LLM_1_Groq_API_KEY`, `LLM_2_OpenAI_API_KEY`, `LLM_3_Cloudflare_API_KEY`) are tried in number order across providers. Companions `_ACCOUNT_ID` (Cloudflare), `_MODELS`, `_BASE_URL`.
- New `templates/app/llm_router.py` (standard library): live model lists per provider, model then provider fallback on rate limits, daily quotas, spend limits, 5xx, timeouts, gone models and rejected keys; cooldowns from `retry-after` and `x-ratelimit-reset-*` headers or 00:00 UTC; back to priority 1 automatically after the reset; `/api/llm/status` and `llm_status.js` check on every page load; optional state file; never cycles keys of one provider on a limit. 18 offline tests.
- New `references/llm-fallback.md`. Preflight shows the LLM priority list and flags a Cloudflare key without its account ID.
- Word documentation for every project: `templates/docs/DOCUMENTATION.template.md` and `build_docx.py` (python-docx, A4, title page, contents filled at build time, header, page numbers, tables, code, links, images, secret scan). Updated, versioned and rebuilt in the same turn as every change to the project (`references/documentation.md`). New DOCS command.
- Deploy scripts accept patterns: `--secret-keys "LLM_*"` (HF) and `SECRET_KEYS="LLM_*"` (EC2); EC2 destroy removes every parameter under `/<app>/`.

## v6.4.2 (2026-12-18)
- Any number of keys per service. When the current account cannot take a resource for any reason (full slots, used-up quota, limit or payment error, invalid or revoked key, suspended account), OmniAgent places it on the next numbered key with room: planned at intake, and automatically mid-run with a log of key tried, reason and key used. All keys full stops only that step.
- One account owns each whole resource (creation, secrets, CI token); training moves accounts only at a checkpoint.
- Exception kept: inference API rate limits and token quotas are handled by backoff, caching or another provider, never by cycling same-provider keys.
- Preflight warns when two keys share a number and when numbering has gaps.

## v6.4.1 (2026-12-18)
- Key 2 of each family is recorded as a teammate's account used with consent (`secondary_keys_owner`). When key 1's account is full, placing the new resource on key 2 is the stated intake default instead of a question; the resource, its secrets and its CI token all come from key 2's account. Rate limits are still never handled by cycling keys.

## v6.4.0 (2026-12-18)
- Blueprint auto-detection: every build runs `runtime/preflight.py` first. A blueprint named in the request, the `OMNI_BLUEPRINT_DIR` variable, or a `blueprint/` folder in the project switches the run to "blueprint + query"; otherwise it goes with the request alone and never asks for a blueprint.
- New `references/blueprint-intake.md`: how to read every blueprint file type, REQUIREMENTS.md with sources and acceptance tests, precedence (request, blueprint, preferences, defaults), conflicts and infeasible MUSTs raised at intake, Blueprint coverage in the final report.
- Preflight resolves `SECRET_PATH_API_KEYS_AGENT` (process env, then Windows registry, quotes stripped, folder value means its `.env`), lists key names only grouped into numbered families, flags empty, duplicate and misspelled keys. No key file means an offline-first build with the needed key names listed at intake.
- Occupied resources: per-key read-only capacity check at intake (ZeroGPU Space slots, running Kaggle sessions). If key 1 is full, the placement choice goes into the single intake message instead of stopping mid-run; the choice is recorded in `ACCESS.md`. Rate limits use backoff, caching or another provider, never same-provider key cycling.
- New PREFLIGHT command. Completion gate checks blueprint MUSTs.

## v6.3.0 (2026-12-18)
- Numbered key families: `NAME_1`, `NAME_2` (unsuffixed = 1) are treated as separate accounts of one service; intake shows a key-to-account table and flags misspelled or duplicate keys.
- Keys are mapped to the variable each tool expects only at use time; the owner's key file is never rewritten.
- Automatic fallback to the next key only when a key is invalid, expired or lacks a needed permission. Plan limits and usage quotas stop and ask the owner; keys are never rotated to stretch quotas. Kaggle second keys only for a different, consenting person.

## v6.2.0 (2026-12-17)
- Final report gains a mandatory **Access** table: local, live, admin, API docs, GitHub, CI and model links with status, plus app logins.
- New gitignored `ACCESS.md` in every project holding links, app logins and where provider secrets are stored.
- Split secret handling: provider keys and tokens are never shown; credentials for accounts the project creates are deliverables, shown in the report when the owner asks or when the account is local-only.
- Intake asks whether the app needs logins and whether passwords should be printed in the report. Random passwords only; no `admin123`-style samples.
- Completion gate and live checklist require every link and login to be opened once.

## v6.1.1 (2026-12-17)
- Plugin-only zip for the Claude app's plugin upload (manifest at the zip root folder).
- SKILL.md falls back to its own folder when `${CLAUDE_PLUGIN_ROOT}` is not substituted.

## v6.1.0 (2026-12-17): Claude Code plugin
- Repackaged from the Codex layout (`.codex-plugin/`) to Claude Code: `.claude-plugin/plugin.json`, inside a local marketplace (`abhi-omni`) for one-command install.
- Replaced the ChatGPT/Codex runtime adapter with a Claude Code adapter: paths from `${CLAUDE_PLUGIN_ROOT}`, roles as real Agent-tool subagents for tier M and above, a separate reviewer subagent, task-list progress, background Bash for long processes.
- Added the XL tier to the SKILL.md tier table (it existed only in `v6-orchestration.md`).
- Made visibility consistent with the v6 rule: private repo and Space by default, public only on opt-in. `deployment.md` notes that a private repo needs an authenticated EC2 clone.
- Added the RESUME command; removed ChatGPT/Codex host sections.

## v6.0.2 (2026-12-16): Codex plugin, renamed OmniAgent
Adds XL tier, blueprint intake, durable handoff, ML experiment protocol, Kaggle recovery and multi-account policy, model registry and serving, local SQLite helper. V6 precedence overrides legacy public defaults. Legacy deployment templates retained but must be reviewed and adapted before execution. No live provider integration claimed.

## v5 (2026-12-16): omni-agency skill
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

## v4 (2026-12-16): omni-agency skill
- Narrowed the skill description so it triggers on end-to-end build requests only, not on every question.
- Added Step 0: a single consolidated intake message (credentials, sign-ins, foreseeable approvals, at most two decisions with defaults), so the owner is asked once.
- Added complexity tiers S / M / L that set roles, ledger use and checkpoints; tier L checks in once after the architecture choice.
- L-tier architecture decisions must compare at least two options with sources.
- Added a fixed final report format (result, location, how to run, tests, decisions, owner actions, sources).
- Added host limits for the Claude app cloud workspace (network allowlist, no GPU, servers stop after the reply) and for Claude Code.
- Guardrail: never type passwords or API keys into web forms; use the host's secure sign-in.
- Preferences: stack scales with tier; credential file is the project `.env` or an owner-named path; no searching other folders for secrets.
- Removed CREATE DEPARTMENT and IMPROVE PROFILE commands; kept EXECUTE, RECRUIT, CREATE PROFILE, AUDIT.

## v3 (2026-12-16): omni-agency skill
- Autonomous execution contract, environment preflight, approval gates, department catalog, profile template.
