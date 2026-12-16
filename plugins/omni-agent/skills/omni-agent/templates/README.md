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

## What the project needs
- **Docker:** a `Dockerfile` that listens on `APP_PORT` (default 7860), with a health endpoint, `/api/health` by default (set `HEALTH_PATH=/` for a Gradio-only app).
- **Hugging Face Space:** a `README.md` with the Space front-matter (`sdk: gradio`, `sdk_version`, `app_file`, `python_version`) and a Gradio entry file.
- **Line endings:** `.gitattributes` containing `* text=auto eol=lf`.

## Testing status
- **Tested end to end in the reference run:** the project-specific versions of all these files ran for real: the HF Space deploy, EC2 `up`, HTTPS, OIDC CI redeploys, and `ci-setup` with immutable OIDC subjects.
- **These generic versions:** syntax-checked; `aws_ec2.sh status` was run against the live reference instance; `deploy_space.py --help` was run.
- **Not yet exercised:** the generic changes, namely loading several secrets through `get-parameters-by-path`, the generated Caddyfile and systemd unit, and the configurable SDK/hardware/includes. The first project that uses them is their live test. Watch its first `up` and its first CI run.
