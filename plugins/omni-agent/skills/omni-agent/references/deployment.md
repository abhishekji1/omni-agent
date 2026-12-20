# Deployment playbook (Hugging Face first, AWS when needed)

Use this after the app runs and passes tests locally. Every step below worked in a real end-to-end run (TXT RAG demo, 2026-12): local, then an HF ZeroGPU Space, then AWS EC2, with GitHub Actions deploying to both. Hosting rules change; re-verify the facts marked *(volatile)*.

## 1. Choose the target

| Need | Target |
|---|---|
| Demo, portfolio, small app; LLM via API; CPU-light work (NumPy, small models) | **HF Space, Gradio SDK on ZeroGPU** (free) |
| Needs a GPU for short bursts (inference with torch) | **HF ZeroGPU** with `@spaces.GPU` on the GPU functions |
| Static site only, no backend | **HF static Space** (free) |
| Custom backend that must be FastAPI/Docker, background workers, persistent processes, more RAM/CPU than a free Space, a database, scheduled jobs, long GPU jobs, own domain | **AWS EC2** (free-tier instance first; larger types only with cost stated and approved) |
| Both requested | HF as the public portfolio link, EC2 as the always-on/custom backend |

Escalate from HF to AWS when the app hits Space limits (memory, build time, needs non-Gradio serving, runs out of GPU quota) or when the owner asks for it. Say why in one line.

### HF hosting facts *(volatile; re-check at https://huggingface.co/docs/hub/spaces-zerogpu)*
- **Free accounts:** Docker and Gradio Spaces on `cpu-basic` returned **402 Payment Required ("requires a PRO subscription")**. Static Spaces are free.
- **ZeroGPU** works **only with the Gradio SDK** and is free for accounts in good standing (verified email, account older than 30 days), up to 2 ZeroGPU Spaces; PRO accounts get 10.
- **No GPU use needed:** a Gradio app that never uses the GPU ran fine on `zero-a10g`, with no `@spaces.GPU` function.
- **Probe, don't guess:** `create_repo(..., space_sdk=..., space_hardware=...)` either succeeds or fails with 402 and creates nothing. Use it to settle hosting questions.

## 2. Architect for both targets
Keep one core (retrieval, LLM calls, validation, guards) and two thin front-ends:
- `app/` for the FastAPI app and static page, packaged with a `Dockerfile` (used for EC2 or any Docker host);
- `gradio_app.py` for the Gradio UI that imports the same core (used for the HF Space).

The Gradio app must reuse the core's validation, rate limits and budget, not copies of them. Use `gr.State` for per-visitor isolation, `gr.Request` headers for the client IP (first `X-Forwarded-For` hop), and `raise gr.Error(...)` for user-facing errors.

## 3. Harden anything public
Copy `templates/app/guard.py` and wire it into every request path, in both front-ends.

**Abuse limits:**
- per-IP rate limits on expensive endpoints (for example, 30 per hour);
- a daily LLM-call budget that degrades to a non-LLM answer instead of failing;
- an optional shared access code, off by default for portfolio demos;
- memory caps (file size, documents and chunks per session, number of sessions).

**Untrusted content:**
- escape document text before putting it in prompts or rendering it;
- the system prompt treats document contents as data, never as instructions;
- render model output with DOM text nodes or escaped Markdown, never raw HTML.

**Cost control:** skip the LLM call when retrieval finds nothing relevant.

## 4. Secrets
- **LLM keys:** pass the pattern `LLM_*` (`--secret-keys "LLM_*"` for HF, `SECRET_KEYS="LLM_*"` for EC2) so every key in the priority list and its companions (`_ACCOUNT_ID`, `_MODELS`, `_BASE_URL`) reach the deployment.
- **Source:** the credential file from preferences. Load only the keys the app needs.
- **HF Space:** `HfApi().add_space_secret(space, KEY, value)`, read straight from the dotenv file and never printed (see `templates/hf/deploy_space.py --secrets-from`).
- **AWS:** SSM Parameter Store `SecureString` under `/<app>/<KEY>`. The instance role gets `ssm:GetParameter` on that path only. On the instance, write the values to a root-only env file with mode 600 and pass it with `docker run --env-file`.
- **GitHub:** `<cmd printing the value> | gh secret set NAME --repo owner/repo` (stdin, so the value never appears in output).
- **Account check:** before storing an HF token for CI, run `HfApi(token=...).whoami()` and confirm that its namespace, or its fine-grained scope, covers the Space owner. A token from a different account cannot deploy, and the CI step only fails later.

## 5. Hugging Face deploy
1. Write the Space card `deploy/hf/README.md` from `templates/hf/SPACE_README.template.md` (`deploy_space.py` uploads it as the Space's `README.md`; the GitHub `README.md` stays free of front matter, `references/readme-showcase.md`). Its front matter:
   ```yaml
   ---
   title: <Name>
   emoji: 📄
   colorFrom: blue
   colorTo: gray
   sdk: gradio
   sdk_version: <installed gradio version>
   app_file: gradio_app.py
   python_version: "3.12"
   pinned: false
   short_description: <max ~60 chars>
   ---
   ```
2. Run `python templates/hf/deploy_space.py --space OWNER/NAME --secrets-from <keys.env> --secret-keys "LLM_*" --include "app/*.py" --include "gradio_app.py" ...`. It creates the Space on ZeroGPU (`exist_ok`), sets the secrets, and uploads an **explicit allow-list** of files in one commit, so `.env`, `.venv` and `.git` never leave the machine. Run it with `--dry-run` first to see the file list.
3. Poll `get_space_runtime(space).stage` until it reaches `RUNNING`. On a `*_ERROR` stage, read `runtime.raw["errorMessage"]`.
4. Verify end to end with `gradio_client.Client(space).predict(..., api_name="/<fn>")` and check the answer content, not just HTTP 200. Also `curl https://<owner>-<name>.hf.space/`.

## 6. AWS EC2 deploy (escalation path)
Use `templates/aws/`; `aws_ec2.sh` drives the AWS CLI v2 from bash. It builds:
- **Instance:** an AL2023 x86_64 AMI (from the SSM public parameter) on a free-tier-eligible type, picked with `describe-instance-types --filters Name=free-tier-eligible,Values=true`. `t3.micro` has 1 GB RAM, so `user-data` adds 1 GB of swap.
- **Disk and metadata:** IMDSv2 required; encrypted 8 GB gp3 root volume.
- **Firewall and access:** the security group allows **80 and 443 only**. There's no SSH and no keypair; admin access goes through **SSM** (`AmazonSSMManagedInstanceCore`).
- **Boot:** `user-data` installs docker and git, clones the repo, and enables a systemd oneshot unit that runs `deploy.sh` on every boot.
- **Deploy:** `deploy.sh` pulls `main`, reads the secrets from SSM, runs `docker build`, then starts the app container and a **Caddy** container.
- **HTTPS:** Caddy gets a real certificate for `https://<ip-dashed>.sslip.io` and also serves plain HTTP on the bare IP. Re-running at boot means the hostname follows the new IP after a stop/start, so no Elastic IP is needed.
- **Commands:** `up`, `status`, `deploy`, `stop`, `start`, `ci-setup` and `destroy`. Always give the owner `stop` and `destroy`.

Larger instances, GPU instances (g4dn and similar) or an Elastic IP need the cost stated and approval, even if the owner says billing is fine. Record what was approved.

S3 and databases: add them only when the app needs persistent data. Do not create storage just because it's available.

## 7. GitHub repo and CI/CD
- Create the repo with `gh repo create <name> --private --source . --remote origin --push` (use `--public` only if the owner opted in at intake). Its homepage, description, topics, README, release and live check come in the README showcase step (`references/readme-showcase.md`).
- A private repo means the EC2 `user-data` clone must authenticate. Either the owner opts into a public repo, or you store a read-only deploy key or fine-grained token in SSM and adapt `user-data.sh` to use it. The shipped template assumes a public repo.
- Add a `.gitattributes` with `* text=auto eol=lf` *before* the first commit. Shell scripts with CRLF line endings break on Linux.
- Mark scripts executable with `git update-index --chmod=+x`.
- Copy `templates/ci/ci.yml`. It has three jobs:
  - `test`: runs on every push and PR;
  - `deploy-hf`: on `main`, using the `HF_TOKEN` secret and the `HF_SPACE` variable;
  - `deploy-ec2`: on `main`, authenticating with **GitHub OIDC** (no AWS keys in GitHub), then running `ssm send-command` against the instance tagged `App=<name>`, and skipping cleanly if it's stopped.
- Before writing the workflow, look up current action majors with `gh api repos/actions/checkout/releases/latest -q .tag_name`, and do the same for `actions/setup-python` and `aws-actions/configure-aws-credentials`. Old majors produce Node deprecation warnings.
- **OIDC trust:** newer repos use the **immutable subject** format `repo:owner@<id>/name@<id>`. Read the real prefix with `gh api repos/OWNER/REPO/actions/oidc/customization/sub -q .sub_claim_prefix` and build the `sub` condition from it. `aws_ec2.sh ci-setup` does this. A trust policy built on `repo:owner/name` fails with "Not authorized to perform sts:AssumeRoleWithWebIdentity".
- **Proof:** make one real push that touches a deployed file (README, `docs/` and `Documentations/` changes do not trigger CI, by `paths-ignore`) and watch it (`gh run watch <id> --exit-status`). Then confirm the deployed commit on each target: for HF, `list_repo_commits(space, repo_type="space")[0].title`; for EC2, a read-only `ssm send-command` running `git -C /opt/<app> log -1`.

## 8. Live verification checklist
- [ ] Health endpoint, or the Space stage is `RUNNING`.
- [ ] One real question or request gives a correct, cited or expected answer through the live URL.
- [ ] HTTPS certificate is valid (`curl -w %{ssl_verify_result}` gives 0); HTTP redirects to HTTPS.
- [ ] Port 22 is closed on EC2.
- [ ] Secrets are not in the repo (scan the staged diff), not in logs, and the secret file on the server is root-only.
- [ ] CI is green on a real push, and each target runs that commit.
- [ ] Every URL and app login in `ACCESS.md` was opened or signed into once on the live deployment.
- [ ] After the README showcase: the README's live link, full-demo link and badges open, and `live-check` ran green once.
- [ ] Teardown commands are given (`aws_ec2.sh stop|destroy`, or deleting the Space).

## 9. Report additions
Update `ACCESS.md` and the report's Access table (`references/autonomous-execution.md`). Include live URLs (marking which are permanent), GitHub URL, the CI status, what was created in each cloud (names, region, instance type), what each costs or that it is free, how to stop/destroy, and anything left for the owner (tokens to create, sign-ins).
