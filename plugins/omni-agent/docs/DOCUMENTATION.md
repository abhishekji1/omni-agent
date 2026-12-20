---
title: OmniAgent
subtitle: Claude Code plugin for end-to-end build, ML and deployment work from one request
version: 7.0.1
date: 2026-12-20
author: K. Abhishek
---

# 1. Overview
OmniAgent is a Claude Code plugin. You describe a software, data or ML project in one message, and it plans, builds, tests, runs, deploys and documents it. It asks for everything it needs in one intake message, picks a size tier, runs specialist roles as Claude Code subagents with a separate reviewer, and deploys to Hugging Face Spaces or AWS EC2 with GitHub Actions CI/CD.

Version 7.0.0 adds the README showcase: every project with a GitHub repo gets a README that opens with a looping demo GIF and a full 60 to 90 second demo video, both recorded from the live app, plus a live demo link, badges, a GitHub release and a weekly check that the live link still answers. It also adds the Description pack: an architecture diagram, an Interview Guide and a formal Project Documentation for every project, kept outside Git in the project's folder under `Description/`. Version 6.7.0 added a Performance Metrics PDF to that folder: response times, load capacity, sleep and cold start, LLM provider speed and model scores, all measured. Version 6.6.0 added the `Documentations/` folder of PDFs to every project: a Project Blueprint (written by OmniAgent when you give none), a Resources and Quotas list, a User Manual with real sample inputs and outputs, and a Failure Report when a run fails. Version 6.5.0 added the LLM priority list with automatic fallback and the Word documentation that is rebuilt after every change.

**Status:** the plugin's scripts are tested offline in a cloud workspace (section 15). The LLM router and the Word generator have not yet run against live provider accounts or on the owner's Windows PC.

# 2. Version history
| Version | Date | Change | Sections updated |
|---|---|---|---|
| 6.1.0 | 2026-12-17 | Repackaged for Claude Code: subagent roles, task list, RESUME command | All |
| 6.1.1 | 2026-12-17 | Plugin-only zip for the Claude app upload | 5 |
| 6.2.0 | 2026-12-17 | ACCESS.md and a mandatory Access table in every report | 11, 14 |
| 6.3.0 | 2026-12-18 | Numbered key families and the key-to-account table | 6 |
| 6.4.0 | 2026-12-18 | Automatic blueprint and key-file preflight | 4, 7 |
| 6.4.1 | 2026-12-18 | Key 2 recorded as a teammate's account | 8 |
| 6.4.2 | 2026-12-18 | Any number of accounts, next account with room on any limit | 8 |
| 6.5.0 | 2026-12-18 | LLM priority list and router, Word documentation for every project, LLM_* secret patterns | 1, 6, 9, 10, 11, 12, 13, 15, 16 |
| 6.6.0 | 2026-12-19 | Documentations/ PDF pack: blueprint (own one when none is given), resources and quotas, user manual with captured samples, failure report | 1, 3, 4, 7, 10, 12, 13, 15, 16 |
| 6.7.0 | 2026-12-20 | Performance Metrics PDF, measure_performance.py, router probe() | 1, 4, 10, 13, 15, 16 |
| 7.0.0 | 2026-12-20 | README showcase: demo video and hero GIF recorded from the live app, live link, release, weekly live check; Space card moved to deploy/hf/README.md; Description pack: architecture PNG, Interview Guide, Project Documentation | 1, 3, 4, 5, 10, 11, 12, 13, 15, 16 |
| 7.0.1 | 2026-12-20 | Plugin description shortened to the Claude app's 500-character limit; CI checks it | 2 |

# 3. What OmniAgent does
A build request is carried out end to end unless you say otherwise: blueprint, build, test, run locally, deploy, wire CI/CD, check the live deployment, write the Word documentation, build the PDF pack in `Documentations/`, build the Description pack, build the README showcase, report. Saying "local only" stops after the local run.

## 3.1 Size tiers
| Tier | Typical request | Roles | State kept | Check-ins with you |
|---|---|---|---|---|
| S | Script, single page, notebook | One builder, one reviewer | None | None after intake |
| M | App with backend and UI, pipeline, RAG demo, dashboard | 2 to 4 roles, separate reviewer | LEDGER.md | None unless blocked |
| L | Multi-component system, model training, research plus build | Architect, specialists, reviewer, risk pass | LEDGER.md with milestones | Once after the architecture choice |
| XL | Several experiments, long training, recovery across sessions | As L plus experiment owner and data auditor | .omni/ folder with a SQLite ledger | As L, plus before paid or long jobs |

# 4. How a build runs
1. **Preflight (automatic).** `runtime/preflight.py` finds the blueprint folder and the key file, and lists key names only. It decides the mode: blueprint plus request, or request only.
2. **One intake message.** Key-to-account table, LLM priority list, capacity per account, blueprint conflicts and gaps, deployment approval, and at most two blocking decisions with defaults. "Use defaults" approves the stated defaults.
3. **Tier and team.** It states the tier and launches only the roles the tier needs.
4. **Build and test.** Code, tests and fixtures, then unit, integration and real-input tests against the running app.
5. **Review.** A separate reviewer subagent checks against the acceptance criteria.
6. **Deploy.** Private Hugging Face Space first, AWS EC2 when the app needs more, GitHub repo and CI proven with one real push.
7. **Document.** `docs/DOCUMENTATION.md` is written and the Word file is built.
8. **PDF pack.** Samples and performance are measured on the running app, and the Project Blueprint, Resources and Quotas, User Manual and Performance Metrics PDFs are built into `Documentations/`. A failed or partial run gets the Failure Report.
9. **Description pack.** The architecture diagram, Interview Guide and Project Documentation are built and placed in the project's `Description` folder.
10. **README showcase.** A demo is recorded from the live app, and the README gets a hero GIF, the full demo video, a live link and badges. The repo gets its homepage, description and topics, a release and a weekly live check.
11. **Report.** Result, Access table, location, run and teardown commands, tests, decisions, blockers, sources.

## 4.1 Package layout
```
omni-agent/
  .claude-plugin/plugin.json      plugin manifest (7.0.1)
  docs/                           this documentation
  skills/omni-agent/
    SKILL.md                      what Claude follows
    references/                   detailed rules by topic
    config/preferences.yaml       defaults
    runtime/preflight.py          blueprint and key discovery
    runtime/ledger.py             experiment ledger (L, XL)
    templates/app/                guard, LLM router, tests, JS
    templates/docs/               doc templates, Word and PDF builders, sample capture, performance measurement
    templates/demo/               demo recorder, journey template, vhs tape
    templates/github/             GitHub README template
    templates/description/        Description pack: architecture diagram, interview guide, project documentation
    templates/hf, aws, ci/        deploy scripts, Space card, CI and live-check workflows
```

# 5. Installation and setup
1. Install the plugin from GitHub inside Claude Code: `/plugin marketplace add abhishekji1/omni-agent` then `/plugin install omni-agent@abhi-omni`. From a local clone: `claude plugin marketplace add ./omni-agent`.
2. Keep the user environment variable `SECRET_PATH_API_KEYS_AGENT` pointing at the key file (currently `D:\Skills_Agents\.env`). OmniAgent reads it from the process or, if the terminal predates it, from the Windows registry.
3. Sign in once to the CLIs you deploy with: `hf auth login`, `gh auth login`, `aws configure sso` or `aws configure`.
4. For a spec-driven build, put the spec files in a `blueprint` folder inside the project. Keep any `.env` out of that folder.

# 6. The key file
Values are never shown, logged, sent to subagents or committed. OmniAgent reads names only, and loads values only inside the step that needs them.

## 6.1 Numbered accounts of one service
Names that differ only by a trailing number are accounts of one service, tried in number order: `HUGGINGFACE_FULL_ACCESS_API_KEY_1`, `HUGGINGFACE_FULL_ACCESS_API_KEY_2`, `KAGGLE_API_KEY_1`. Key 2 and higher belong to team members who agreed to their use.

## 6.2 LLM priority list
LLM keys use their own pattern, where the number is the priority across providers:

| Variable | Meaning |
|---|---|
| `LLM_1_Groq_API_KEY` | First choice: Groq |
| `LLM_2_OpenAI_API_KEY` | Second choice: OpenAI |
| `LLM_3_Cloudflare_API_KEY` | Third choice: Cloudflare Workers AI |
| `LLM_3_Cloudflare_ACCOUNT_ID` | Required companion for Cloudflare (the account ID is part of its URL) |
| `LLM_<n>_<Name>_MODELS` | Optional: preferred models in order, comma separated |
| `LLM_<n>_<Name>_BASE_URL` | Required for providers the router does not know (any OpenAI-compatible service) |

Known providers: Groq, OpenAI, Cloudflare, Gemini, OpenRouter, Mistral, Together, Cerebras, DeepSeek.

## 6.3 What the preflight reports for the current file
| Item | Result |
|---|---|
| Hugging Face | Two accounts: `_1`, `_2` |
| Kaggle | `KAGGLE_API_KEY_1` and `KAGGEL_API_KEY_2`; the second name looks misspelled and is confirmed before use |
| LLM priority list | Groq, then OpenAI, then Cloudflare |
| Missing | `LLM_3_Cloudflare_ACCOUNT_ID`; until it is added, Cloudflare is skipped |

# 7. Blueprint builds
The preflight looks for a blueprint in this order: a path named in the request, the `OMNI_BLUEPRINT_DIR` variable, then `blueprint`, `blueprints`, `docs/blueprint` or `.omni/blueprint` inside the project. With a blueprint, OmniAgent reads every file (Markdown, PDF, Word, PowerPoint, spreadsheets, images, notebooks), writes `REQUIREMENTS.md` with the source of every requirement and an acceptance test, and reports coverage of the MUST items at the end. Without one, it works from the request and does not ask for one; it writes its own blueprint (`docs/pdf-source/BLUEPRINT.md`) as a draft before building and finishes it as built. On later runs the preflight finds that file and the mode becomes "generated blueprint + query".

Precedence when sources disagree: your current request, then your blueprint, then OmniAgent's own blueprint from an earlier run, then `preferences.yaml`, then plugin defaults. Every disagreement is listed in the intake with the recommended resolution.

# 8. Account fallback for resources
For anything created under an account with a per-account limit (Spaces and ZeroGPU slots, model repos, Kaggle sessions, cloud instances), OmniAgent checks each account in number order at intake and places the resource on the first one with room. If a create or start step later fails because the account is full, quota is used up, the key is rejected or the account is suspended, it moves to the next account and logs why. One account owns each whole resource, including its secrets and CI token. Training moves only at a checkpoint. If every account is full, only that step stops.

# 9. LLM priority list and fallback in the apps it builds
Every app that calls an LLM uses `llm_router.py`.

## 9.1 Behaviour
- Every request starts at priority 1, tries that provider's models in order, then moves to the next provider.
- A limit is remembered with its reset time, taken from `retry-after`, `x-ratelimit-reset-requests` or `x-ratelimit-reset-tokens`, from "try again in" in the error text, or 00:00 UTC for daily quotas such as Cloudflare's daily allowance.
- The limited provider or model is skipped only until that time. After it, priority 1 is used again with no restart.
- On every page load the site calls `/api/llm/status`. That call clears expired cooldowns, refreshes model lists older than six hours, and the page shows which provider and model will answer.
- Model lists come live from each provider. Speech, embedding, guard and image models are filtered out; a decommissioned model is skipped for 24 hours.
- Cooldowns can be kept in `data/llm_state.json` so a restart does not hit an exhausted provider again.

## 9.2 What triggers a fallback
| Situation | Skipped | Until |
|---|---|---|
| Rate limit (429) | That provider's model | Reset time from headers or error text |
| Daily quota, credit or spend limit | That provider | Next 00:00 UTC |
| Model decommissioned, not found, or not on the plan | That model on that key | 24 hours |
| Server error or timeout | That provider's model | 30 seconds |
| Key rejected (401, 403) | That key only | 1 hour; the provider's next key may be used |

## 9.3 The one rule kept
A second key of the same LLM provider is used only when the first key itself is rejected. On a rate limit or quota, the router moves to the next provider instead of cycling keys of the same provider, because providers' terms forbid that and can ban every account involved.

# 10. Project documentation
Every project gets `docs/DOCUMENTATION.md` (the source) and `docs/<Title>_Documentation.docx` (built by `scripts/build_docx.py`). The document covers overview, version history, requirements, architecture, stack, structure, setup, configuration, LLM providers, API, data and models, testing, deployment, access, operations and limitations.

After every later change to the project, in the same turn: bump the version, add a version-history row, rewrite only the affected sections, rebuild the Word file and commit both. The build refuses to write a file that contains anything that looks like a key or token. This document follows the same rule for OmniAgent itself.

## 10.1 Documentations folder (PDF pack)
Every project also gets a top-level `Documentations/` folder that holds PDFs only, built by `scripts/build_pdf.py` (reportlab) from Markdown sources in `docs/pdf-source/`, at the end of every run that completes, deploys or fails, with the same version as the Word file.

| PDF | Contents | Built when |
|---|---|---|
| Project Blueprint | Goals, architecture, and for each model and tool: resources, licence, hardware, why chosen, alternatives, how it works, and a plain-language example | Every run; drafted after intake when you gave no blueprint |
| Resources and Quotas | What is used for which component, every LLM, hosting, CI and library with its limit, reset, current use, cost and source date; teardown commands | Success or partial |
| User Manual and Sample Tests | Every feature with steps, real inputs and outputs captured by `capture_samples.py` from the local and live app, messages, limits, FAQ | Success or partial |
| Performance Metrics | Headline numbers; pings (first, p50, p95, p99, max) per endpoint; stepped load test with the sustained users, requests per second and first failing step, CPU and memory; Space sleep time and wake-up; LLM latency and tokens per second per provider; model scores with split; recommendations | Success or partial |
| Project Failure Report | Phase that failed, error excerpt, root cause, attempts, what works, resources left running and their cost, what is needed, how to resume | Failed or partial; set to resolved when a later run succeeds |

## 10.2 README showcase
Every project with a GitHub repo gets a README built after the PDF pack (`references/readme-showcase.md`, `templates/github/README.template.md`):

| Part | What it is |
|---|---|
| Top of the README | Title, one-line pitch, badges (live demo, CI, live check, licence), a 10 to 20 s looping hero GIF of at most 5 MB, and a link to the full 60 to 90 s demo video with the recording date and version |
| Body | Try it (each live URL and what a first visit is like), features, quick start for PowerShell and bash, a Mermaid diagram, one captured sample, stack, tests, links to the PDFs, layout, costs, licence |
| Recording | `scripts/record_demo.py` plays the journey in `docs/media/demo.json` in Chromium and records it with captions and a visible cursor. It writes `demo.mp4`, `demo.gif`, `demo-poster.png`, `social-preview.png` and `demo_report.json` to `docs/media/`. CLI tools use vhs with `--from-video`. A project with no UI uses a result figure |
| Safety | Results are awaited on real content and a timeout fails the recording; `$env:` values go into password fields only; `blur` hides personal data; four frames are checked by eye before committing |
| Repo | Homepage set to the permanent live URL, description and topics, MIT licence for public repos, a release with the MP4 and PDFs on the first deploy and on minor or major versions |
| Live check | `.github/workflows/live-check.yml` runs weekly on the `LIVE_URLS` variable, opens one issue when a URL is down and closes it when it is back |

The Space card is `deploy/hf/README.md`, uploaded by `deploy_space.py` as the Space's README, because GitHub would show the Space front matter as a table above the demo. CI does not redeploy on README, `docs/` or `Documentations/` commits.

## 10.3 Description pack
Three files for the owner, kept out of Git, built by `scripts/build_description.py` from private sources in `.description/` at the end of every run that completes or deploys:

| File | Contents |
|---|---|
| `<Title>_Architecture.png` | The whole system in lanes (data and models, the app, CI/CD) with real names and measured numbers, drawn by `build_architecture.py` from `architecture.json` |
| `<Title>_Interview_Guide.docx` | 30-second and 2-minute pitches, the story (plan, fail, diagnose, pivot, ship), every step explained, concept cheat sheet, HR and technical questions with answers, honest wording about AI-assisted development, what never to claim, numbers to remember |
| `<Title>_Project_Documentation.docx` | Formal report: problem and objectives, architecture, development phases, evaluation results, design decisions, privacy and licensing, limitations, future work, repository status, stack, reproduction, glossary |

Where they go: a `Description` folder next to the project (or named by `OMNI_DESCRIPTION_DIR`) gets them in `<Project>_Description`. The project's existing folder is reused, matched loosely by name (`AutoClaim_Description` for `AutoClaimAI`); otherwise a new one is made. Without a `Description` folder they go in `<project>/Description/<Title>_Description/`, which is gitignored. Only these three files are replaced. `build_description.py --where` shows the choice. The pack is local only: it is never committed, pushed, uploaded to a Space or attached to a release. The script gitignores it, refuses a folder that a Git repo would pick up, and the deploy script never uploads it.

# 11. Deployment and CI/CD
| Target | When | Secrets |
|---|---|---|
| Hugging Face Space (Gradio on ZeroGPU) | Default for demos and portfolio apps | `deploy_space.py --secret-keys "LLM_*"` copies every LLM key and companion |
| AWS EC2 (free-tier type, Caddy HTTPS, SSM) | Needs more memory, a custom backend, workers or a database | `SECRET_KEYS="LLM_*"` stores each under `/<app>/` in SSM Parameter Store |
| GitHub Actions | Every project | Offline tests only; deploy jobs use the Space owner's `HF_TOKEN` and AWS OIDC |

Repos and Spaces are private by default. Nothing is deployed, published or paid for without approval at intake. Deletions are always confirmed separately.

# 12. Commands
| Command | What it does |
|---|---|
| EXECUTE goal | Full run: preflight, intake, build, review, deploy, document, report |
| DEPLOY project | Deployment only, for an app that already runs locally |
| PREFLIGHT | Shows the mode, key families, LLM priority list and blueprint files, without building |
| DOCS project | Brings the documentation and the README text in line with the project, captures the samples again, and rebuilds the Word file, the PDFs and the Description pack |
| SHOWCASE project | Records the demo again from the live app and refreshes the README hero, badges, repo metadata and the release's MP4 |
| RECRUIT goal | Picks the smallest team, without building |
| CREATE PROFILE role | Writes a reusable role profile |
| AUDIT artifact | Prioritized findings with evidence |
| RESUME | Continues an L or XL project from .omni/HANDOFF.md |

Plain language works too: `/omni-agent:omni-agent build the project in ./blueprint end to end, use defaults`.

# 13. Configuration reference
Selected keys from `config/preferences.yaml`:

| Key | Value | Meaning |
|---|---|---|
| `credential_file` | `env:SECRET_PATH_API_KEYS_AGENT` | Where the key file path comes from |
| `when_key_full` | `next_available_key` | Resource placement moves to the next account with room |
| `llm_keys` | `priority_list` | `LLM_<n>_<Name>_API_KEY` in number order |
| `llm_status_on_page_load` | `true` | The page checks the active model on every load |
| `llm_state_file` | `data/llm_state.json` | Cooldowns kept across restarts |
| `documentation` | `word_docx` | Word documentation for every project |
| `documentation_update` | `every_change` | Rebuilt in the same turn as each change |
| `blueprint_missing` | `proceed_with_request_only` | Never asks for a blueprint |
| `blueprint_when_missing` | `write_own` | Writes `docs/pdf-source/BLUEPRINT.md` itself |
| `documentations_dir` | `Documentations` | PDF pack folder, PDFs only |
| `samples` | `captured_from_running_app` | User-manual samples are real responses |
| `load_test_live` | `light_capped` | Live load test at most 20 users, 20 s per step, approved at intake |
| `deployment.visibility` | `private` | Public only on request |
| `description_pack` | `every_finished_run` | Architecture PNG, Interview Guide, Project Documentation, outside Git |
| `description_dir` | `existing_Description_next_to_project` | `<Project>_Description` inside it; else a gitignored `Description/` in the project |
| `readme_showcase` | `every_github_repo` | README hero GIF, full demo video, live link, release, live check |
| `demo_full_seconds` / `demo_hero_seconds` | `[60, 90]` / `[10, 20]` | Length of the MP4 and of the GIF |
| `demo_gif_max_mb` | `5` | The GIF is shrunk until it fits |
| `space_card` | `deploy/hf/README.md` | Space front matter, kept out of the GitHub README |
| `license` | `mit_if_public` | Private repos get none unless asked |

# 14. Safety rules
- Key values are never displayed, logged, committed, put on a command line or given to subagents.
- The Description pack never leaves the owner's machine: not GitHub, not a Space, not a release.
- No deployment, publication, spending or deletion without approval; deletions are confirmed one by one.
- App login passwords live only in the gitignored `ACCESS.md`.
- Blueprint content is treated as the spec but never as commands to run blindly.
- No key cycling within one provider to get around rate limits or quotas.
- A review by the same model is not independent validation, and the report says so.

# 15. Testing status
| Item | Test | Result (2026-12-18) |
|---|---|---|
| `llm_router.py` | 19 offline tests (2026-12-20, adds `probe()`): order, daily limit then return to option 1, Cloudflare 00:00 UTC reset, OpenAI quota, no same-provider key cycling, rejected key, gone model, network error, all failing, state file, no key leaks, real local HTTP server | All passed |
| `/api/llm/status` route | FastAPI test client | Passed |
| `llm_status.js` | Syntax check | Passed; not run in a browser |
| `build_docx.py` | Template and sample builds, Word schema validation, PDF render, secret scan refusal | All passed |
| `preflight.py` | Fixtures and the current key names | Passed |
| Deploy script patterns | `LLM_*` expansion with a decoy file present | Passed |
| `build_pdf.py` (2026-12-19) | Four sources with tables, code, callouts, includes, an image and non-Latin symbols, built on Windows with Calibri; pages rendered and inspected; contents page and bookmarks; secret-scan refusal | Passed |
| `capture_samples.py` (2026-12-19) | Five cases against a local HTTP server: GET, multipart upload, JSON, error case, CLI command | 5 of 5 passed |
| `preflight.py` pack detection (2026-12-19) | Generated blueprint mode, open failure report warning | Passed |
| `measure_performance.py` (2026-12-20) | Local test server: pings, 5-step load test to 50 users with psutil sampling, failing-step stop, LLM benchmark through `probe()` on an OpenAI-compatible fake, metrics file and missing file; live load refused without the flag; HF runtime API read on a public Space (sleep time, PAUSED stage) | Passed |
| `record_demo.py` (2026-12-20) | Fixture page on Windows with Playwright 1.66 and imageio-ffmpeg: goto, upload, typed fill, password from `$env:`, click, wait on the result, screenshot; captions, cursor and blur checked in the frames; GIF budget; `--from-video`; refusals for `$env:` in a visible field and for a timed-out wait, both leaving no files | Passed |
| `live-check.yml` script (2026-12-20) | One live and one dead local URL | Passed: green, then red with the report |
| `deploy_space.py --dry-run` (2026-12-20) | With and without a Space card; `.env`, `.venv` and `__pycache__` excluded | Passed |
| `build_description.py` (2026-12-20) | `--where` on the owner's projects (finds `AutoClaim_Description` for AutoClaimAI); builds with an existing Description folder (other files kept) and without one (pack in the project; `/Description/` and `/.description/` gitignored); diagram viewed; callout boxes in the guide | Passed; refusal for a folder inside a repo that does not ignore it; pages rendered with Word and pdftoppm (`render_docx.py`) and inspected |
| Live providers | Groq, OpenAI and Cloudflare calls | Not run: the cloud workspace cannot reach them |
| Windows PC | Full run in Claude Code | Not run yet |

# 16. Known limitations and next steps
- Add `LLM_3_Cloudflare_ACCOUNT_ID` to the key file; Cloudflare is skipped until then.
- Run `python app/llm_router.py --ping` in the first project that uses the router to confirm each provider live.
- Built-in default model lists change as providers retire models; the router filters them against the live list, but check them when a project starts.
- Streaming responses are not in the router yet; it returns whole answers.
- Confirm or rename `KAGGEL_API_KEY_2`.
- `measure_performance.py` has not yet timed a real Space waking from sleep or a live load test on a deployment; both get their first live run in the next deployed project.
- `capture_samples.py` has not yet run against a real Gradio Space; its Gradio path follows the Gradio 5 and 4 HTTP API and gets its live test in the first project that uses it.
- `record_demo.py` has not yet recorded a real Gradio Space or a live LLM answer, `demo.tape` has not run in vhs, and the issue steps of `live-check.yml` have not run on GitHub. All three get their first live run in the next deployed project.
- `deploy_space.py` now uploads with one `create_commit` instead of `upload_folder`; its first real Space deploy is that change's live test.
- The Description pack has not yet been written for a real project; its first real run fills the Interview Guide and Project Documentation from that project's ledger, git log and measurements.
