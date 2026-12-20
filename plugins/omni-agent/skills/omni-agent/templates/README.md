# Deployment templates

Adapted from the TXT RAG reference run (2026-12). Copy them into the project and adapt them; don't rewrite them from memory.

| Template | Copy to | Purpose |
|---|---|---|
| `hf/deploy_space.py` | `scripts/deploy_space.py` | Create a Gradio Space on ZeroGPU, set secrets from the key file, upload an allow-list plus the Space card in one commit, `--dry-run` to list files, `--wait` until it's RUNNING |
| `aws/aws_ec2.sh` | `scripts/aws_ec2.sh` | `up` / `status` / `deploy` / `stop` / `start` / `ci-setup` / `destroy` for a free-tier EC2 Docker host |
| `aws/user-data.sh` | `deploy/ec2/user-data.sh` | First boot: swap, Docker, clone, systemd unit that runs `deploy.sh` at every boot |
| `aws/deploy.sh` | `deploy/ec2/deploy.sh` (commit it executable) | Pull main, load SSM secrets from `/<app>/*`, rebuild, run the app with Caddy HTTPS on `<ip>.sslip.io` |
| `ci/ci.yml` | `.github/workflows/ci.yml` | Test, then deploy to HF (`HF_TOKEN` + `HF_SPACE`) and EC2 (OIDC + SSM) on pushes to main; README and docs commits skip it |
| `app/guard.py` | `app/guard.py` | Per-IP rate limits, a daily LLM budget, an optional access code |
| `app/llm_router.py` | `app/llm_router.py` | LLM priority list from `LLM_<n>_<Name>_API_KEY`: live model lists, fallback on limits, back to #1 after the reset, `/api/llm/status` |
| `app/test_llm_router.py` | `tests/test_llm_router.py` | 19 offline tests for the router (fake providers and clock, one local HTTP server) |
| `app/llm_status.js` | `app/static/llm_status.js` | Calls `/api/llm/status` on every page load and shows the answering model |
| `docs/DOCUMENTATION.template.md` | `docs/DOCUMENTATION.md` | Section layout for the project documentation |
| `docs/build_docx.py` | `scripts/build_docx.py` | Builds the Word file from `docs/DOCUMENTATION.md` (python-docx), with a secret scan; `> [!SAY]`-style callout boxes |
| `docs/build_pdf.py` | `scripts/build_pdf.py` | Builds every `docs/pdf-source/*.md` with a `doc:` field into `Documentations/` (reportlab): title page with status badge, contents, bookmarks, page numbers, tables, code, callouts, includes, secret scan |
| `docs/render_docx.py` | `scripts/render_docx.py` | Word files to page images in a temp folder (LibreOffice or Word, then pdftoppm or PyMuPDF), to look at before delivery |
| `docs/capture_samples.py` | `scripts/capture_samples.py` | Runs `samples.json` against the running app (HTTP, uploads, Gradio API, CLI) and writes the real inputs and outputs for the user manual |
| `docs/pdf/BLUEPRINT.template.md` | `docs/pdf-source/BLUEPRINT.md` | Project Blueprint: models and tools, resources, why chosen, plain-language examples |
| `docs/pdf/RESOURCES.template.md` | `docs/pdf-source/RESOURCES.md` | Resources and Quotas: what is used for which component, limits checked live, teardown |
| `docs/pdf/USER_MANUAL.template.md` | `docs/pdf-source/USER_MANUAL.md` | User Manual and Sample Tests: features, steps, captured samples, messages, FAQ |
| `docs/pdf/FAILURE_REPORT.template.md` | `docs/pdf-source/FAILURE_REPORT.md` | Project Failure Report for failed or partial runs |
| `docs/pdf/samples.template.json` | `docs/pdf-source/samples.json` | Sample cases for `capture_samples.py` |
| `docs/measure_performance.py` | `scripts/measure_performance.py` | Pings (p50/p95/p99), stepped load test, HF Space sleep time and wake-up, LLM provider speed via `probe()`, model metrics from evaluation files |
| `docs/pdf/PERFORMANCE.template.md` | `docs/pdf-source/PERFORMANCE.md` | Performance Metrics: headline numbers, response times, load capacity, sleep and cold start, models, resources |
| `docs/pdf/performance.template.json` | `docs/pdf-source/performance.json` | Configuration for `measure_performance.py` |
| `demo/record_demo.py` | `scripts/record_demo.py` | Plays the `demo.json` journey in Chromium (Playwright) and records it: full MP4, hero GIF within a size budget, poster, 1280×640 social card, report; `--from-video` for vhs or screen recordings; `--check` for tools |
| `demo/demo.template.json` | `docs/media/demo.json` | The demo journey: steps, captions, waits on real results, blur list, hero window, budgets |
| `demo/demo.tape` | `docs/media/demo.tape` | vhs tape for CLI projects |
| `github/README.template.md` | `README.md` | GitHub README: pitch, badges, hero GIF, full-demo link, try it, features, quick start, Mermaid diagram, captured example, stack, docs |
| `hf/SPACE_README.template.md` | `deploy/hf/README.md` | Hugging Face Space card (front matter), uploaded as the Space's README by `deploy_space.py` |
| `description/build_description.py` | `scripts/build_description.py` | Finds the Description folder (`--where`), draws the architecture PNG, builds the Interview Guide and Project Documentation .docx, places all three, gitignores the private sources |
| `description/build_architecture.py` | `scripts/build_architecture.py` | Lane diagram (matplotlib) from `architecture.json`: boxes, arrows, `@lane` arrow ends |
| `description/architecture.template.json` | `.description/architecture.json` | Diagram spec: lanes for data and models, the app, CI/CD |
| `description/INTERVIEW_GUIDE.template.md` | `.description/INTERVIEW_GUIDE.md` | Personal interview guide: pitches, story, steps, HR and technical Q&A, AI-assisted honesty, never overclaim, numbers |
| `description/PROJECT_DOCUMENTATION.template.md` | `.description/PROJECT_DOCUMENTATION.md` | Formal project report: objectives, architecture, phases, results, decisions, limits, appendices |
| `ci/live-check.yml` | `.github/workflows/live-check.yml` | Weekly check of `LIVE_URLS`; opens an issue when one is down, closes it when back |

## What the project needs
- **Docker:** a `Dockerfile` that listens on `APP_PORT` (default 7860), with a health endpoint, `/api/health` by default (set `HEALTH_PATH=/` for a Gradio-only app).
- **Hugging Face Space:** a Space card `deploy/hf/README.md` with the front matter (`sdk: gradio`, `sdk_version`, `app_file`, `python_version`) and a Gradio entry file. The GitHub `README.md` has no front matter.
- **Line endings:** `.gitattributes` containing `* text=auto eol=lf`.

## Testing status
- **Tested end to end in the reference run:** the project-specific versions of all these files ran for real: the HF Space deploy, EC2 `up`, HTTPS, OIDC CI redeploys, and `ci-setup` with immutable OIDC subjects.
- **These generic versions:** syntax-checked; `aws_ec2.sh status` was run against the live reference instance; `deploy_space.py --help` was run.
- **v7 showcase templates (2026-12-20):** `record_demo.py` recorded a fixture page on Windows (caption, cursor, blur, password field, upload, screenshot, GIF budget, `--from-video`, refusals for `$env:` in a visible field and for a timed-out wait); the `live-check.yml` script ran against a live and a dead local URL; `deploy_space.py --dry-run` was run with and without a Space card. Not yet run: a real Gradio Space recording, `vhs`, the issue steps of `live-check.yml` on GitHub, and a real Space deploy through `create_commit`.
- **Description pack (2026-12-20):** `build_description.py --where` was run against the owner's real projects (it found the existing `AutoClaim_Description` for AutoClaimAI); full builds ran in a scratch workspace with an existing Description folder (other files left alone) and without one (pack inside the project, `/Description/` and `/.description/` gitignored); the diagram was viewed. The Word files were checked by structure, not rendered (no Word or LibreOffice on the host).
- **Not yet exercised:** the generic changes, namely loading several secrets through `get-parameters-by-path`, the generated Caddyfile and systemd unit, and the configurable SDK/hardware/includes. The first project that uses them is their live test. Watch its first `up` and its first CI run.
