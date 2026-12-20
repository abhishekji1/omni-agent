# Environment and integration protocol

## Preflight
Identify host, OS, shell, workspace, file access, network access, available tools, subagent support and approval mechanism. Check Python, Node, Git, Docker, and the deploy CLIs (`hf`, `gh`, `aws`) **only when needed**.

Existing authentication is user-reported until verified. Verify it with read-only identity calls:
- `hf auth whoami`
- `gh auth status`
- `aws sts get-caller-identity --query Arn`

Never print tokens, `gh auth token`, or a dump of environment variables. Mask account IDs in output you show (`sed -E 's/[0-9]{12}/<acct>/g'`). Record each tool's status as unavailable, reported, configured, verified or blocked, together with **which account it acts as**.

**CLI discovery:** a CLI installed after the session started is often missing from the session's PATH. Check standard install locations before reporting "not installed", then prepend that directory to PATH for your commands:
- AWS CLI v2 per-user install: `%LOCALAPPDATA%\Programs\Amazon\AWSCLIV2\`
- GitHub CLI: `C:\Program Files\GitHub CLI\gh.exe`
- Document rendering: Microsoft Word (Office16, 32-bit) through PowerShell COM, and `pdftoppm` from MiKTeX at `D:\Program_Files_D\MiKTeX\miktex\bin\x64\pdftoppm.exe`; no LibreOffice. `scripts/render_docx.py` uses both.

## Credentials
- **Where keys live:** use the credential file from `config/preferences.yaml`. It may be named by an environment variable. If that variable is set at user level but missing from this process (set after the session started), read it on Windows with `[Environment]::GetEnvironmentVariable('<NAME>','User')`. Strip surrounding quotes from the value.
- **Inspect safely:** run `runtime/preflight.py`, which resolves the path (including the registry fallback) and lists key **names** only, grouped into families. Without Python, `sed -E 's/=.*//'` gives names only. Never `cat` the file.
- **Load only what's needed:** in app code, load the project `.env` first, then the shared file, copying **only** the needed keys (for example with `python-dotenv`'s `dotenv_values`) and never overriding already-set env vars. Prefer process environment or a secret manager.
- **Never expose secret values:** never log them, pass them as command-line arguments, embed them in notebooks or frontend bundles, or send them to subagents.
- **Remote and CI runtimes:** use Kaggle Secrets for remote notebooks, EC2 IAM roles plus SSM Parameter Store on AWS, and GitHub Actions OIDC for AWS deployment. Hugging Face commonly uses `HF_TOKEN`; Kaggle auth depends on the CLI version (`KAGGLE_API_TOKEN`, or legacy `KAGGLE_USERNAME` and `KAGGLE_KEY`). Never assume a remote runtime can read a Windows path.
- **Before committing:** ignore `.env` and local config in Git, and scan staged changes for key patterns (`gsk_`, `hf_`, `sk-`, `AKIA`, 12-digit account IDs).
- **Missing credential:** tell the owner the service, purpose, official setup URL, variable name, minimum scope, storage location and verification method. Ask them to add it locally, not paste it into chat.
- **Numbered keys (several accounts per service, any number):**
  - **Recognize families:** names that differ only by a trailing `_<n>` belong to one service; an unsuffixed name counts as number 1. Example: `HUGGINGFACE_FULL_ACCESS_API_KEY_1` to `_5`. Identify the service from the name (`HUGGINGFACE` or `HF`, `KAGGLE`, `GROQ`, and so on). If a name looks like a misspelling of a family (`KAGGEL_API_KEY_2`), report it at intake instead of guessing. Gaps in numbering (`_1`, `_3`) are fine; order is by number.
  - **Who owns the keys:** with `secondary_keys_owner: teammate_with_consent` in preferences, key 2 and higher are team members' accounts used with their agreement. The owner keeps that true; if a member withdraws, their keys come out of the file.
  - **Map at use time:** copy the chosen key into the variable the tool expects (`HF_TOKEN`, `KAGGLE_API_TOKEN`, `GROQ_API_KEY`) only inside the subprocess or deploy step that needs it. Never rename or rewrite the owner's key file.
  - **Know the accounts:** at intake, run a read-only identity check per key (for example `HfApi(token=...).whoami()` with the token from the environment) and show a table of key name to account name, never values. Two keys that resolve to the same account count as one; skip the duplicate.
  - **Order:** key 1 first, then 2, 3, 4 and so on.
- **Fallback to the next account (`when_key_full: next_available_key`):**
  - **Resources this applies to:** anything the project creates or runs under an account that has a per-account limit: Hugging Face Spaces (ZeroGPU slots, Space count), Hugging Face model or dataset repos, Kaggle notebooks and GPU or TPU sessions, cloud instances, storage buckets, and similar.
  - **"Full" means any reason the current account cannot take it:** no free slot, quota or GPU hours used up for the period, the provider returns a limit or payment error (402, 403 on quota, "too many Spaces"), the key is invalid, expired, revoked or lacks a needed permission, or the account is suspended.
  - **At intake:** check capacity read-only for every key in order (list the account's Spaces and their hardware, its running Kaggle sessions, and so on; verify current limits live). Pick the first key with room for each resource and state the plan in one line per resource ("Space: key 1 full (2/2), key 2 full (2/2), placing on key 3, <account>"). "Use defaults" approves it.
  - **Mid-run:** if a create, start or submit step fails because the account is full, move to the next key in order without stopping, and log it (key tried, reason, key used). Before retrying on another account, check that the failed attempt created nothing (no half-made Space, no queued notebook); if it did, record it and leave it for the report rather than deleting it.
  - **One account per resource:** everything for a resource comes from the account that owns it: the calls that create it, its secrets, and the GitHub `HF_TOKEN` for its CI. Never split one Space or one training job across accounts.
  - **Running jobs:** a training run that hits its account's limit stops at its checkpoint (see `kaggle-runtime.md`); the next session may resume on the next account, which then owns the remaining run. Record the move in the ledger.
  - **All keys full:** stop that step only, finish the unblocked work, and give the options in the report: free a slot (deletion needs its own confirmation), a paid tier (cost approval), or another host (AWS for serving).
  - **Tell the owner:** the report lists every resource with the key and account that owns it and why (`ACCESS.md` too), and notes once that a member's account owns what was placed on it and that member can see, change or delete it.
- **LLM priority list (`LLM_<n>_<Name>_API_KEY`):** the owner's LLM keys are numbered by priority across providers, not accounts of one provider. Falling back from one provider to the next on a limit is the intended design; the router in `templates/app/llm_router.py` does it and returns to priority 1 after the reset (`references/llm-fallback.md`).
- **LLM and API call limits are the exception:** per-minute or per-day request and token limits on an inference API (Groq, OpenAI, Gemini and similar) are not handled by moving to another key of the same provider; those providers' terms forbid getting around rate limits that way, and accounts get banned for it. Back off and retry, queue, cache, lower the request volume, or switch to another provider or model that has a key. One project may still be set up from the start to run entirely on one member's key; that is a placement choice at intake, not rotation during the run.
- **Choosing providers:** for LLMs, use the `LLM_<n>_<Name>` priority list as given. For other services, use providers whose keys already exist. If several fit, recommend one at intake; do not silently default to a provider the owner has no key for. Check the provider's model and deprecation pages before picking a model ID; listed example models can already be shut down.

## Windows hosts (Claude Code on the owner's PC)
These broke a real run; handle them up front.
- **Encoding:** Python's default text encoding is cp1252. Always pass `encoding="utf-8"` to `open`, `read_text` and `write_text`. A cp1252 write emptied a README (it truncated the file and then failed) and mixed encodings in a JS file. After scripted edits, check every tracked file with `iconv -f utf-8 -t utf-8`. Set `PYTHONIOENCODING=utf-8` when printing non-ASCII.
- **Git Bash path rewriting:**
  - Set `MSYS_NO_PATHCONV=1` before calling `aws` with arguments like `/app/KEY`; Git Bash rewrites them into Windows paths otherwise.
  - Windows `aws.exe` can't open `/tmp/...`. Convert paths with `cygpath -m` for `file://` arguments.
- **Temp files holding secrets:** use `mktemp`, `chmod 600`, and a `trap cleanup EXIT`. A `RETURN` trap does not fire when `set -e` aborts the script, so a secret file was left behind once.
- **Line endings:** add `.gitattributes` with `* text=auto eol=lf` so shell scripts and Dockerfiles stay LF.
- **Shells:** in PowerShell 5.1, avoid `&&`, and pass multi-line commit messages through a here-string. Bash heredocs are more reliable.
- **Long servers:** start them with the shell tool's background mode, and stop only the processes you started, by task ID.

## Host adaptation
- **Claude Code (primary host for this plugin):** use the Agent tool for role subagents, the task list for progress, background Bash for long processes, and the permission prompts. Plugin paths come from `${CLAUDE_PLUGIN_ROOT}`; that variable is not set inside Bash commands, so use the resolved path.
- **Cursor, VS Code and other hosts:** discover their supported instructions, agent interfaces and extensions.
- **No delegation available:** use a single-agent role-pass fallback.

Do not fabricate installed extensions or permissions. For any missing extension, give its official installation source, purpose, permissions and an alternative, and wait for authorization before installing it.

## Host limits to plan around
**Claude app with a cloud workspace (claude.ai, desktop or mobile):**
- **Where code runs:** in a cloud Linux sandbox, not on the owner's machine.
- **Network:** outbound access from the shell is usually limited to package registries and GitHub, so live calls to LLM APIs, Hugging Face, Kaggle or AWS may be refused. Build and test with mocks, mark live tests and deployments as unrun, and hand over ready-to-run deploy scripts.
- **No GPU:** don't attempt real training there; prepare a Kaggle notebook or training script instead.
- **Servers stop:** background servers stop shortly after the reply ends. Verify the app with health checks and tests, then deliver files, not a "running" URL.
- **Owner's files:** reachable only through a connected folder; write the finished project back there if one is connected.

**Claude Code on the owner's machine:** full local shell, the owner's own installed tools and CLI logins, and long-running local servers. It can run the full deployment flow in `references/deployment.md`; prefer this host for any request that includes deployment.

Before starting, state in one line which host you are on and which planned steps it cannot do.

## Engineering workflow
- **Stack:** prefer Python and ReactJS, scaling the stack to the tier: a single static page with FastAPI is enough for a demo. Use Gradio for HF Spaces.
- **Hosting order:** HF Spaces first; then EC2 for inference or when more compute is needed; Kaggle for training.
- **CI/CD:** GitHub Actions.
- **Model artifacts:** use S3 for durable weights only when justified, cache verified weights on EC2 to avoid repeated downloads, and keep versioned model artifacts with checksums.
- **Docker:** use it when it adds reproducibility; it's required for the EC2 recipe.
- **Before deploying:** run local tests.
- **Cloud safety:** keep cost estimates and rollback or teardown steps explicit. Never open SSH or unrestricted inbound ports beyond 80/443, and never grant broad IAM access; scope roles to exact resources or tags.

## Approval gates
Read-only inspection within the granted scope is permitted.

Get approval at Step 0, once, for:
- remote pushes and public repos;
- deployments and public exposure;
- storing secrets in third-party secret stores;
- paid compute;
- destructive operations.

The preferences may pre-authorize the defaults, but a "go ahead" from the owner covers only the actions that were stated. Deletions need their own confirmation.

Before any consequential action not covered by an approval, state the command or action, target, expected effects, estimated cost and rollback. Follow host approval policies even if this file suggests otherwise.

## Integration request format
Service; reason; required credential or extension; official setup link; minimum permissions; local storage; safe verification; fallback if declined. Consolidate requests to avoid repeated interruptions. Continue unblocked work without waiting where possible.
