# Deployment templates

Adapted from the TXT RAG reference run (2026-12). Copy them into the project and adapt them; don't rewrite them from memory.

| Template | Copy to | Purpose |
|---|---|---|
| `hf/deploy_space.py` | `scripts/deploy_space.py` | Create a Gradio Space on ZeroGPU, set secrets from the key file, upload an allow-list, `--wait` until it's RUNNING |
| `aws/aws_ec2.sh` | `scripts/aws_ec2.sh` | `up` / `status` / `deploy` / `stop` / `start` / `ci-setup` / `destroy` for a free-tier EC2 Docker host |
| `aws/user-data.sh` | `deploy/ec2/user-data.sh` | First boot: swap, Docker, clone, systemd unit that runs `deploy.sh` at every boot |
| `aws/deploy.sh` | `deploy/ec2/deploy.sh` (commit it executable) | Pull main, load SSM secrets from `/<app>/*`, rebuild, run the app with Caddy HTTPS on `<ip>.sslip.io` |
| `ci/ci.yml` | `.github/workflows/ci.yml` | Test, then deploy to HF (`HF_TOKEN` + `HF_SPACE`) and EC2 (OIDC + SSM) on pushes to main |
| `app/guard.py` | `app/guard.py` | Per-IP rate limits, a daily LLM budget, an optional access code |
| `app/llm_router.py` | `app/llm_router.py` | LLM priority list from `LLM_<n>_<Name>_API_KEY`: live model lists, fallback on limits, back to #1 after the reset, `/api/llm/status` |
| `app/test_llm_router.py` | `tests/test_llm_router.py` | 19 offline tests for the router (fake providers and clock, one local HTTP server) |
| `app/llm_status.js` | `app/static/llm_status.js` | Calls `/api/llm/status` on every page load and shows the answering model |
| `docs/DOCUMENTATION.template.md` | `docs/DOCUMENTATION.md` | Section layout for the project documentation |
| `docs/build_docx.py` | `scripts/build_docx.py` | Builds the Word file from `docs/DOCUMENTATION.md` (python-docx), with a secret scan |
| `docs/build_pdf.py` | `scripts/build_pdf.py` | Builds every `docs/pdf-source/*.md` with a `doc:` field into `Documentations/` (reportlab): title page with status badge, contents, bookmarks, page numbers, tables, code, callouts, includes, secret scan |
| `docs/capture_samples.py` | `scripts/capture_samples.py` | Runs `samples.json` against the running app (HTTP, uploads, Gradio API, CLI) and writes the real inputs and outputs for the user manual |
| `docs/pdf/BLUEPRINT.template.md` | `docs/pdf-source/BLUEPRINT.md` | Project Blueprint: models and tools, resources, why chosen, plain-language examples |
| `docs/pdf/RESOURCES.template.md` | `docs/pdf-source/RESOURCES.md` | Resources and Quotas: what is used for which component, limits checked live, teardown |
| `docs/pdf/USER_MANUAL.template.md` | `docs/pdf-source/USER_MANUAL.md` | User Manual and Sample Tests: features, steps, captured samples, messages, FAQ |
| `docs/pdf/FAILURE_REPORT.template.md` | `docs/pdf-source/FAILURE_REPORT.md` | Project Failure Report for failed or partial runs |
| `docs/pdf/samples.template.json` | `docs/pdf-source/samples.json` | Sample cases for `capture_samples.py` |
| `docs/measure_performance.py` | `scripts/measure_performance.py` | Pings (p50/p95/p99), stepped load test, HF Space sleep time and wake-up, LLM provider speed via `probe()`, model metrics from evaluation files |
| `docs/pdf/PERFORMANCE.template.md` | `docs/pdf-source/PERFORMANCE.md` | Performance Metrics: headline numbers, response times, load capacity, sleep and cold start, models, resources |
| `docs/pdf/performance.template.json` | `docs/pdf-source/performance.json` | Configuration for `measure_performance.py` |

## What the project needs
- **Docker:** a `Dockerfile` that listens on `APP_PORT` (default 7860), with a health endpoint, `/api/health` by default (set `HEALTH_PATH=/` for a Gradio-only app).
- **Hugging Face Space:** a `README.md` with the Space front-matter (`sdk: gradio`, `sdk_version`, `app_file`, `python_version`) and a Gradio entry file.
- **Line endings:** `.gitattributes` containing `* text=auto eol=lf`.

## Testing status
- **Tested end to end in the reference run:** the project-specific versions of all these files ran for real: the HF Space deploy, EC2 `up`, HTTPS, OIDC CI redeploys, and `ci-setup` with immutable OIDC subjects.
- **These generic versions:** syntax-checked; `aws_ec2.sh status` was run against the live reference instance; `deploy_space.py --help` was run.
- **Not yet exercised:** the generic changes, namely loading several secrets through `get-parameters-by-path`, the generated Caddyfile and systemd unit, and the configurable SDK/hardware/includes. The first project that uses them is their live test. Watch its first `up` and its first CI run.
