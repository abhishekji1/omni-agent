# Autonomous execution playbook
1. **Detect the host.** Find the actual host tools, writable workspace, shell, network, installed software, CLI logins (and their accounts) and permissions. If no local execution exists, use the available artifact tools and explain the missing capability; request access rather than inventing actions.
2. **Set up the project folder.** Use the selected project folder if appropriate; otherwise choose a unique descriptive child folder in an authorized workspace and create it with tools. Never overwrite unrelated files. For existing projects, inspect Git status and preserve the owner's changes. Initialize Git with `.gitignore` (secrets, venvs, caches) and `.gitattributes` (`* text=auto eol=lf`).
3. **Choose the stack and team.** Pick the simplest stack that meets the request and the tier, and recruit only the specialists you need. Research official current documentation where needed. For tiers M and L, keep `LEDGER.md` in the project root (dependencies, tests, blockers, decisions, review findings); never store secrets in it. For tier L, stop once after the architecture choice: show the chosen design, the rejected alternative and why, and the cost if any; continue on approval or on "use defaults".
4. **Build.** Execute the plan immediately: create source, configuration, fixtures and tests. Install dependencies in isolated project environments (`.venv`), with host approval where required. Verify package sources and inspect installed SDK signatures before writing calls. Do not run untrusted downloaded scripts. If a tool or extension is missing, use a safe available alternative or request permission to install it, then install it yourself if the host supports that.
5. **Credentials.** Check credential availability by key names only (see `environment.md`). Use authorized local secret configuration, or ask for the specific missing key with its official setup link. Load only the required secrets, and only into backend processes; never into frontend, chat, logs, Git or subagents. Do not search unrelated directories for secrets. Use synthetic fixtures until permission to transmit real data is granted.
6. **Test.** Run builds, unit tests, integration tests and relevant end-to-end tests. Inspect failures, correct root causes and rerun. Use bounded retries (normally three per distinct failure), and escalate persistent blockers with evidence. Distinguish mocks from live API tests, keep tests offline by default, and do not weaken tests to claim success. Add a regression test for every bug found in live use.
7. **Run locally.** Start local services if supported, choose free ports, check health, and exercise the UI or API with real requests (including one live LLM or API call if keys exist). Bind locally by default. Record process ownership, the actual URL and the stop/restart method in `ACCESS.md` (see below). Do not claim a service remains running if the host lifecycle cannot guarantee it.
8. **Deploy.** Unless the owner said "local only", follow `references/deployment.md`:
   - choose HF or AWS and harden the app for public use;
   - deploy and verify the live URL with a real request;
   - create the GitHub repo and CI/CD, then prove it with a real push;
   - after the documentation (step 9), build the README showcase (`references/readme-showcase.md`): demo recorded from the live app, README hero and live link, repo metadata, release, live check.

   Use the Step 0 approvals. Ask again only for actions the intake did not cover, such as paid resources or deletions. Verify each outcome and record its rollback or teardown.
9. **Document.** Write `docs/DOCUMENTATION.md` from `templates/docs/DOCUMENTATION.template.md` with what was built and verified, and build the Word file with `scripts/build_docx.py` (`references/documentation.md`). On every later change to the project, update it and rebuild it in the same turn. Then build the `Documentations/` PDF pack (`references/documentations-pack.md`): the Project Blueprint (drafted after intake when the owner gave none), Resources and Quotas, the User Manual and Sample Tests with samples captured from the running app, and Performance Metrics measured with `scripts/measure_performance.py`; on a failed or partial run, the Project Failure Report. A run that cannot finish still writes its Failure Report before the final report. Then build the Description pack (architecture PNG, Interview Guide, Project Documentation; `references/description-pack.md`) and, when there is a GitHub repo, the README showcase (`references/readme-showcase.md`).
10. **Report.** Deliver using the final report format below. Give manual instructions only for actions that genuinely require the owner, such as creating a token on their account or signing in, or that the host cannot perform. Never claim unattended continuation unless the host supports it.

## Access details (ACCESS.md)
Every project that produces something the owner opens (a site, app, API, dashboard, notebook, model repo) gets an `ACCESS.md` in the project root, listed in `.gitignore` before the first commit. Update it whenever a URL, account or credential changes. It holds:
- **Links:** local URL(s) with the start command, live URL(s) with permanence, admin or dashboard URL, API docs URL (for example `/docs`), GitHub repo (its README is the showcase), the release with the demo video, CI and live-check runs pages, HF Space or model repo, cloud console pages for created resources.
- **App logins:** every account the app needs to be used (admin, demo user, test user): role, username or email, and password.
  - Generate passwords randomly (at least 16 characters). Never use guessable samples such as `admin123`, even locally.
  - Public deployments get their own password, set through the host's secret store, never the local one.
  - Seed accounts through config or a one-time setup command, never hard-coded in Git.
- **Where secrets live:** the names (not values) of provider keys the app uses and which store holds them (local key file, HF Space secrets, SSM, GitHub secrets).
- **Which account owns what:** for each created resource, the key name and account it was created under, and why (key 1 by default; a later key when the earlier ones were full, with the reason).

## Final report format
Keep it short. Use these headings; skip a heading only if it is truly empty, except **Access**, which is always present:
1. **Result**: one or two sentences on what was built and deployed, and whether acceptance criteria passed. On blueprint runs add **Blueprint coverage**: MUSTs met / total, and each unmet or partly met requirement with the reason. On a failed or partial run, say what failed and name the Failure Report PDF.
2. **Access** (mandatory, as a table): every link from `ACCESS.md` with its status (live and verified, local and running, local and stopped with its start command, not deployed and why), then each app login with role and username. Show login passwords in the report when the owner asked for them at intake or later, or when the account exists only on the owner's machine; otherwise give the path to `ACCESS.md`. Never show provider API keys or tokens; name them and where they are stored.
3. **Where it is locally**: project path, main entry point, the Word documentation file with its version, the `Documentations/` folder with each PDF in it, `docs/media/` with the demo video and GIF, their length and size, and the Description pack folder with its three files.
4. **How to run / operate**: minimal commands, including stop and destroy for anything that can cost money.
5. **Tests**: what ran, pass/fail counts, what was mocked vs live, what was not run and why.
6. **Decisions and assumptions**: key choices, especially defaults taken without asking and facts verified live.
7. **Blockers and next actions for the owner**: only items that genuinely need the owner (credentials, sign-ins, approvals), each with one concrete step. Web-only showcase steps (the social preview upload, an inline README video) are listed as optional.
8. **Sources**: links used for architecture, hosting or model choices.

## Example: TXT RAG webpage (reference run)
**Prompt:** "Build a RAG webpage that accepts TXT uploads and answers questions using simple embeddings and an LLM API." This was tier M.

**Build:**
- **Stack:** FastAPI with a plain HTML/JS page (no Node on the host), plus a Gradio UI over the same core.
- **Embeddings:** hashed TF-IDF in NumPy, so no model download.
- **LLM:** Groq `openai/gpt-oss-120b`, because the owner's key file had `GROQ_API_KEY`. The Llama models in Groq's own examples had already been shut down.
- **Answers:** `[n]` citations with clickable chips, and an extractive fallback when no key is set.
- **Protection:** per-session isolation, prompt-injection escaping, a no-LLM path when nothing matches, rate limits, a daily budget and memory caps.

**Bugs found only by running it live** (each now has a regression test):
- hash-sign collisions;
- lost paragraph breaks;
- the extractive mode picking the wrong sentence;
- 【n】 citations from gpt-oss.

**Deployment:**
- **Hugging Face:** Docker on `cpu-basic` returned a 402 (PRO required). A Gradio Space on ZeroGPU worked for free.
- **AWS:** EC2 `t3.micro` with Caddy and sslip.io for HTTPS, SSM instead of SSH, and the secret in Parameter Store.
- **CI/CD:** GitHub Actions running tests, then deploying to HF (with an `HF_TOKEN` from the Space owner's account) and to EC2 (through OIDC, using the immutable subject prefix).
