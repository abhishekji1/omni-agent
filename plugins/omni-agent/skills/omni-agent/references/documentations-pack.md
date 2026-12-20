# Documentations folder: the PDF pack (every project, every finished run)

Every project gets a top-level `Documentations/` folder of PDFs written for the owner and the project's users. It sits alongside the Word developer documentation in `docs/` (`references/documentation.md`) and does not replace it.

| PDF in `Documentations/` | Source in `docs/pdf-source/` | Written when |
|---|---|---|
| `01_<Title>_Project_Blueprint.pdf` | `BLUEPRINT.md` | every run: a draft before the build, final at the end |
| `02_<Title>_Resources_and_Quotas.pdf` | `RESOURCES.md` | a run that completes or deploys |
| `03_<Title>_User_Manual_and_Sample_Tests.pdf` | `USER_MANUAL.md`, `samples.json`, `samples_<env>.md` | a run that completes or deploys |
| `04_<Title>_Performance_Metrics.pdf` | `PERFORMANCE.md`, `performance.json`, `performance_<env>.md` | a run that completes or deploys |
| `00_<Title>_Project_Failure_Report.pdf` | `FAILURE_REPORT.md` | a run that fails, or ends partly done |

`Documentations/` holds PDFs only. The Markdown sources, `samples.json` and the captured sample fragments live in `docs/pdf-source/`, with images in `docs/pdf-source/images/`. Edit the sources, never a PDF.

## Tools
Copy from `templates/docs/` into the project:
- `build_pdf.py` to `scripts/build_pdf.py`. Needs `reportlab` (`pip install reportlab`) in the project venv; add it to dev requirements, not to the app's runtime requirements. `python scripts/build_pdf.py` builds every source whose front matter has a `doc:` field; `--only BLUEPRINT.md` builds one.
- `capture_samples.py` to `scripts/capture_samples.py` (standard library only).
- `measure_performance.py` to `scripts/measure_performance.py` (standard library; `psutil` optional for CPU and memory).
- `pdf/BLUEPRINT.template.md`, `pdf/RESOURCES.template.md`, `pdf/USER_MANUAL.template.md`, `pdf/PERFORMANCE.template.md` and `pdf/FAILURE_REPORT.template.md` to `docs/pdf-source/` without `.template`, `pdf/samples.template.json` to `docs/pdf-source/samples.json` and `pdf/performance.template.json` to `docs/pdf-source/performance.json`.

## The Project Blueprint: always present
- **The owner supplied a blueprint** (preflight mode "blueprint + query"): `BLUEPRINT.md` is the as-built version of it. Section 2 names the owner's folder and links each requirement to REQUIREMENTS.md. Never edit the owner's blueprint folder.
- **No blueprint** (mode "query only"): write `BLUEPRINT.md` yourself right after the intake and the tier choice, before implementation, with `status: draft`. It holds the plan: goals, acceptance criteria, architecture, the models and tools you intend to use and why, data, deployment. For tier L the architecture checkpoint shows this draft. Say it in the intake's mode line: "Mode: query only; I'll write the project blueprint (Documentations/01_..._Project_Blueprint.pdf)".
- **Later runs** (mode "generated blueprint + query"): the preflight finds `docs/pdf-source/BLUEPRINT.md` from an earlier run. Read it as the record of what exists. The owner's current request still comes first, and the blueprint is updated to match the change.
- At the end of the run, rewrite the draft as built: replace plans with what was actually built and verified, set `status`, bump `version`, add a history row, then build the PDF.

### What the blueprint must contain for each model or tool
For every model, LLM, embedding method, dataset, framework and hosting service that matters to the result (template section 5):
- what it is and the component and job it is used for;
- provider, exact model ID or package version, resource links (model card, docs, pricing, licence page), licence, size and hardware;
- **why it was chosen** for this project, and the alternatives considered with the reason each was rejected;
- a short description of how it works;
- a `> [!LAYMAN]` callout explaining it with an everyday comparison a non-technical reader understands.

Add a `> [!LAYMAN]` callout to the summary and the architecture too. Plain words should be concrete ("like a librarian who has read only your files"), not slogans.

## Resources and Quotas
One row per external thing the project uses: every LLM and model, hosting, compute, storage, CI, source control, datasets, libraries, and accounts. For each: what it is used for (the component map in section 2), plan or tier, the limit, when it resets, what the app does when the limit is reached, current use where it can be read, cost, and which key name or account it runs under.
- **Quota figures are volatile.** Check each one live on the day: the provider's limits page, rate-limit response headers (`x-ratelimit-*`), the router's `/api/llm/status`, `hf`, `gh api` (for example `/repos/{owner}/{repo}/actions/cache/usage` or the billing endpoints the account allows), `aws service-quotas`, the Kaggle quota page. Record the source URL or command and the date next to every figure. A figure you could not check is written "unverified", never guessed.
- Key and secret **names only**, never values. Account IDs are shortened (`...1234`).
- End with the stop and tear-down commands for everything that runs or bills.

## User Manual and Sample Tests
- **Every feature** in section 1, with step-by-step use, and the limits a user can hit.
- **Real samples only.** Write `docs/pdf-source/samples.json` with one case per feature, at least one edge case and at least one error case (a case with `"kind": "error case"` and its expected status). Start the app, then run `python scripts/capture_samples.py`; it calls the app over HTTP (FastAPI routes, uploads, Gradio API) or runs CLI commands, and writes `samples_local.md`, which the manual includes. After deployment run it again with `--base-url <live URL> --environment live` for `samples_live.md`. For a private Space pass the token as a header `"Authorization": "Bearer $env:HF_TOKEN"`: the value comes from the environment and is never written out.
- A case that fails stays in the manual with its warning. Fix the app or correct the expectation and capture again; never edit a captured output by hand. Delete the live section when nothing is deployed.
- Logins appear by role and username only; passwords stay in `ACCESS.md`.
- Screenshots: when the project has a UI, the `screenshot` steps of the demo journey (`scripts/record_demo.py`, `references/readme-showcase.md`) save PNGs to `docs/pdf-source/images/`; use them in the feature sections. Without the recorder, add them when a browser tool is available.

## Performance Metrics
Every figure comes from a measurement run of `scripts/measure_performance.py`, never from an estimate. Fill section 1 (headline numbers) and the interpretation sections from `performance_local.json` and `performance_live.json`.
- **Pings:** 20 requests to each main endpoint (health, home page, the main API routes), reporting first request, p50, p95, p99 and max. Endpoints that call the LLM carry `"llm": true` and are pinged at most 3 to 5 times.
- **Load capacity:** stepped concurrent users (default 1, 5, 10, 25, 50; 15 s each) on a non-LLM endpoint, with a pass rule of p95 under target and at most 1% errors. It stops at the first failing step and reports the sustained level, requests per second and the first failure. Locally, pass the app's PID (or `process.pid_file`) to record CPU and memory with psutil. Load tests never hit LLM endpoints and never call third-party APIs directly.
- **Live load test:** only with `--allow-live-load`, capped at 20 concurrent users and 20 s per step, and only when the intake's deployment approval included "a light load test of the deployment". One test machine has one IP address, so the app's per-IP rate limiter may answer 429; report that as the limiter working, not as server capacity.
- **Sleep and cold start:** for a Hugging Face Space, the script reads the Space's runtime (stage, hardware, sleep time `gcTimeout`). It times the wake-up only when the Space is found asleep, and never puts a Space to sleep, pauses or restarts it to create a cold start. Section 5 of the template covers every environment: Space sleep, ZeroGPU's per-request GPU attach, EC2 always-on, and start-up time from launch to the first healthy response.
- **LLM providers:** with keys in the environment, the script calls each entry in the priority list directly through the router's `probe()` (no fallback, cooldowns untouched), at most 5 calls each with a short prompt. It reports p50 latency, slowest call and output tokens per second.
- **Model quality:** the project's evaluation writes metrics JSON (for example `reports/eval_test.json`), and `metrics_files` lists each file with its split and dataset version. Use metrics that fit the task (classification: accuracy, precision, recall, F1, confusion matrix; detection: mAP, IoU; regression: RMSE, MAE, R²; RAG and LLM answers: exact match, faithfulness or a judged score) against a baseline or the blueprint's target. Report inference speed, memory and file size per model. Never report a metric without its split.
- Every section explains its numbers in a `> [!LAYMAN]` callout, for example what p95 means to a visitor.

## Success, partial, failure
- **Success:** the completion gate in SKILL.md passes (deployment verified, or local only when the owner chose that). Build the Blueprint, Resources, User Manual and Performance Metrics, all with `status: success`.
- **Partial:** the app works, but a later phase failed or is blocked (deploy refused, CI red, quota exhausted). Build the four documents for what works, with `status: partial` and their live sections removed, plus the Failure Report for the failed phase.
- **Failed:** the core deliverable does not work. Build the Failure Report and the Blueprint (`status: failed`, the plan plus what was learned). Skip the user manual, and build the Resources document only when resources were created (they may cost money).
- **Failure Report contents:** what was requested; the phase that failed; the exact error excerpt with secrets removed; the root cause, confirmed or marked "Suspected:" with what would confirm it; every fix attempt and its result; what is usable now; every resource created and its state, cost and teardown command; money spent; what the owner must do to finish, with the recommended option; how to resume (RESUME or DEPLOY, and the ledger or HANDOFF files); and lessons that would have caught it at intake.
- **A later run that succeeds** sets the Failure Report to `status: resolved`, fills its Resolution section (what fixed it, version, date) and rebuilds it. It stays in the folder as history.

## When to build
- At the end of every run that completes, deploys, fails or stops partly done, including later runs that change the project (a fix, a feature, a redeploy). Questions that change nothing do not rebuild the pack.
- Versions follow the Word documentation's version (`references/documentation.md`): every document in the pack carries the same version and date as `docs/DOCUMENTATION.md`.
- Build after the final review and live checks, so every statement is already verified. The pack is the last step before the final report.

## Content rules
- Describe what exists and was verified. Mark anything unrun, mocked or unverified. Never fabricate metrics, quotas, links, outputs or test results.
- No key values, tokens or passwords. The build refuses a source that looks like it contains one; remove the value, never weaken the scan.
- Short paragraphs, tables for lists of like things, a diagram where flow matters (render Mermaid or draw.io to PNG first: the builder takes PNG and JPG, not SVG).
- Commit `docs/pdf-source/` and `Documentations/` with the code (the repo is private by default). Keep both out of public Space upload allow-lists unless the owner wants them published. For a public repo, check the Resources document holds no account names the owner wants private.

## Checking the build
- Every source builds without the secret-scan refusal, and `Documentations/` holds only PDFs.
- Look at the result: render a few pages to PNG (`pdftoppm -r 60 -png <file>.pdf page`, or PyMuPDF) and view them. Check the title page badge, the contents page, tables and the captured samples.
- The PDF versions match `docs/DOCUMENTATION.md`.

## Final report
Under **Where it is locally**, list `Documentations/` with each PDF and its version. In the Access table, add the folder as a local file. On a failed or partial run, the report's Result line names the Failure Report.
