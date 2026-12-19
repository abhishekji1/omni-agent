# v6.7.0 (2026-12-20)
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

# v6.6.0 (2026-12-19)
- Every project gets a top-level `Documentations/` folder holding PDFs only, built at the end of every run that completes, deploys or fails, including later update runs (`references/documentations-pack.md`):
  - **Project Blueprint**: goals, acceptance criteria, architecture, and for each model and tool its resources, licence, hardware, why it was chosen, alternatives rejected, how it works, and a `[!LAYMAN]` plain-language example;
  - **Resources and Quotas**: what is used for which component, every LLM, hosting, CI and library with its limit, reset, current use, cost and the date and source each figure was checked; teardown commands;
  - **User Manual and Sample Tests**: every feature with steps, and real inputs and outputs captured from the running app (local, then live);
  - **Project Failure Report** on failed or partial runs: failed phase, error excerpt, root cause, fix attempts, what works, resources left running and their cost, what is needed, how to resume; set to resolved by a later successful run.
- No owner blueprint: OmniAgent writes its own (`docs/pdf-source/BLUEPRINT.md`) as a draft after intake and finishes it as built. Preflight reports the new mode "generated blueprint + query" on later runs, lists the PDF pack, and warns about an open failure report.
- New templates: `templates/docs/build_pdf.py` (reportlab; title page with status badge, contents page, PDF bookmarks, page n of N, tables, code, callouts, includes, Unicode fonts with ASCII fallback, secret scan), `templates/docs/capture_samples.py` (standard library; HTTP JSON, multipart uploads, Gradio 5/4 API, CLI commands; secrets from `$env:` placeholders, outputs scrubbed), and `templates/docs/pdf/` source templates plus `samples.template.json`.
- Completion gate, final report, DOCS command and preferences updated. CI builds the PDF templates and runs the sample capture.

# v6.5.0 (2026-12-18)
- LLM priority list: keys named `LLM_<n>_<Name>_API_KEY` (for example `LLM_1_Groq_API_KEY`, `LLM_2_OpenAI_API_KEY`, `LLM_3_Cloudflare_API_KEY`) are tried in number order across providers. Companions `_ACCOUNT_ID` (Cloudflare), `_MODELS`, `_BASE_URL`.
- New `templates/app/llm_router.py` (standard library): live model lists per provider, model then provider fallback on rate limits, daily quotas, spend limits, 5xx, timeouts, gone models and rejected keys; cooldowns from `retry-after` and `x-ratelimit-reset-*` headers or 00:00 UTC; back to priority 1 automatically after the reset; `/api/llm/status` and `llm_status.js` check on every page load; optional state file; never cycles keys of one provider on a limit. 18 offline tests.
- New `references/llm-fallback.md`. Preflight shows the LLM priority list and flags a Cloudflare key without its account ID.
- Word documentation for every project: `templates/docs/DOCUMENTATION.template.md` and `build_docx.py` (python-docx, A4, title page, contents filled at build time, header, page numbers, tables, code, links, images, secret scan). Updated, versioned and rebuilt in the same turn as every change to the project (`references/documentation.md`). New DOCS command.
- Deploy scripts accept patterns: `--secret-keys "LLM_*"` (HF) and `SECRET_KEYS="LLM_*"` (EC2); EC2 destroy removes every parameter under `/<app>/`.

# v6.4.2 (2026-12-18)
- Any number of keys per service. When the current account cannot take a resource for any reason (full slots, used-up quota, limit or payment error, invalid or revoked key, suspended account), OmniAgent places it on the next numbered key with room: planned at intake, and automatically mid-run with a log of key tried, reason and key used. All keys full stops only that step.
- One account owns each whole resource (creation, secrets, CI token); training moves accounts only at a checkpoint.
- Exception kept: inference API rate limits and token quotas are handled by backoff, caching or another provider, never by cycling same-provider keys.
- Preflight warns when two keys share a number and when numbering has gaps.

# v6.4.1 (2026-12-18)
- Key 2 of each family is recorded as a teammate's account used with consent (`secondary_keys_owner`). When key 1's account is full, placing the new resource on key 2 is the stated intake default instead of a question; the resource, its secrets and its CI token all come from key 2's account. Rate limits are still never handled by cycling keys.

# v6.4.0 (2026-12-18)
- Blueprint auto-detection: every build runs `runtime/preflight.py` first. A blueprint named in the request, the `OMNI_BLUEPRINT_DIR` variable, or a `blueprint/` folder in the project switches the run to "blueprint + query"; otherwise it goes with the request alone and never asks for a blueprint.
- New `references/blueprint-intake.md`: how to read every blueprint file type, REQUIREMENTS.md with sources and acceptance tests, precedence (request, blueprint, preferences, defaults), conflicts and infeasible MUSTs raised at intake, Blueprint coverage in the final report.
- Preflight resolves `SECRET_PATH_API_KEYS_AGENT` (process env, then Windows registry, quotes stripped, folder value means its `.env`), lists key names only grouped into numbered families, flags empty, duplicate and misspelled keys. No key file means an offline-first build with the needed key names listed at intake.
- Occupied resources: per-key read-only capacity check at intake (ZeroGPU Space slots, running Kaggle sessions). If key 1 is full, the placement choice goes into the single intake message instead of stopping mid-run; the choice is recorded in `ACCESS.md`. Rate limits use backoff, caching or another provider, never same-provider key cycling.
- New PREFLIGHT command. Completion gate checks blueprint MUSTs.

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
