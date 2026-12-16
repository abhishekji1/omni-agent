# OmniAgency v5: build and deploy a project from one prompt
Install the `omni-agency` skill once in a compatible host:
- **Claude Code:** put it in `~/.claude/skills/omni-agency/` or in the project's `.claude/skills/omni-agency/`.
- **Claude app:** upload the zip as a skill.

Invoke `/omni-agency` with your request if the skill is not picked up automatically.

## How it runs
1. **One intake message.** It lists which keys exist (names only), checks which CLI accounts are signed in, and asks once for approval to deploy publicly and store deploy secrets.
2. **Tier.** It picks S, M or L.
3. **Build and test.** It builds, tests and runs the app locally, exercising it with real requests.
4. **Deploy.** It deploys to **Hugging Face Spaces** first (Gradio on free ZeroGPU), or to **AWS EC2** when the app needs more (free-tier instance, HTTPS through Caddy and sslip.io, no SSH, secrets in SSM).
5. **Wire CI/CD.** It sets up GitHub Actions (tests, then deploys to HF and to EC2 through OIDC) and proves it with a real push.
6. **Report.** It verifies the live URLs and returns a fixed-format report with stop and teardown commands.

Say "local only" to skip deployment. Tier L adds one checkpoint after the architecture choice.

Example: *Build a RAG webpage that accepts TXT uploads and answers questions using simple embeddings and an LLM API.*

## Prerequisites (owner, once)
- **Keys:** a dotenv key file named by the environment variable in `config/preferences.yaml` (`SECRET_PATH_API_KEYS_AGENT`), or a project `.env`. Never paste keys into chat.
- **Hugging Face:** `hf auth login`, or a token in the key file from the account that will own the Space.
- **GitHub:** `gh auth login`.
- **AWS (only for the EC2 path):** AWS CLI v2 signed in (`aws login` or `aws configure`), with permissions for EC2, IAM and SSM.

## Contents
- `SKILL.md`: the contract, intake, tiers, procedure, guardrails and completion gate.
- `references/`:
  - `deployment.md`: HF vs AWS decision, recipes, hardening, CI/CD, live checks;
  - `environment.md`: host and Windows pitfalls, credentials;
  - `autonomous-execution.md`: the execution loop and report format;
  - `departments.md` and `profile-template.md`: roles and profiles.
- `templates/`: deployment files adapted from the reference run (see `templates/README.md`).
- `config/preferences.yaml`: the owner's defaults.

This skill is an instruction package, not an execution engine, and it cannot grant permissions the host does not allow. The full flow needs Claude Code on your own machine. The Claude app's cloud workspace can build and test, but usually can't reach the HF, AWS or LLM APIs.

See `CHANGELOG.md` for version history.
