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

## Credentials
- **Where keys live:** use the credential file from `config/preferences.yaml`. It may be named by an environment variable. If that variable is set at user level but missing from this process (set after the session started), read it on Windows with `[Environment]::GetEnvironmentVariable('<NAME>','User')`. Strip surrounding quotes from the value.
- **Inspect safely:** list key **names** only (`sed -E 's/=.*//'`). Never `cat` the file.
- **Load only what's needed:** in app code, load the project `.env` first, then the shared file, copying **only** the needed keys (for example with `python-dotenv`'s `dotenv_values`) and never overriding already-set env vars. Prefer process environment or a secret manager.
- **Never expose secret values:** never log them, pass them as command-line arguments, embed them in notebooks or frontend bundles, or send them to subagents.
- **Remote and CI runtimes:** use Kaggle Secrets for remote notebooks, EC2 IAM roles plus SSM Parameter Store on AWS, and GitHub Actions OIDC for AWS deployment. Hugging Face commonly uses `HF_TOKEN`; Kaggle auth depends on the CLI version (`KAGGLE_API_TOKEN`, or legacy `KAGGLE_USERNAME` and `KAGGLE_KEY`). Never assume a remote runtime can read a Windows path.
- **Before committing:** ignore `.env` and local config in Git, and scan staged changes for key patterns (`gsk_`, `hf_`, `sk-`, `AKIA`, 12-digit account IDs).
- **Missing credential:** tell the owner the service, purpose, official setup URL, variable name, minimum scope, storage location and verification method. Ask them to add it locally, not paste it into chat.
- **Numbered keys (several accounts per service):**
  - **Recognize families:** names that differ only by a trailing `_<n>` belong to one service; an unsuffixed name counts as number 1. Example: `HUGGINGFACE_FULL_ACCESS_API_KEY_1` and `_2`. Identify the service from the name (`HUGGINGFACE` or `HF`, `KAGGLE`, `GROQ`, and so on). If a name looks like a misspelling of a family (`KAGGEL_API_KEY_2`), report it at intake instead of guessing.
  - **Map at use time:** copy the chosen key into the variable the tool expects (`HF_TOKEN`, `KAGGLE_API_TOKEN`, `GROQ_API_KEY`) only inside the subprocess or deploy step that needs it. Never rename or rewrite the owner's key file.
  - **Know the accounts:** at intake, run a read-only identity check per key (for example `HfApi(token=...).whoami()` with the token from the environment) and show a table of key name to account name, never values. Flag two keys that resolve to the same account.
  - **Default:** use key 1. Record which key and account own each created resource in `ACCESS.md`. A GitHub `HF_TOKEN` secret must come from the account that owns the Space.
  - **Automatic fallback to the next key** only when the provider rejects the current key itself: invalid, expired or revoked, or missing a permission the step needs (for example a read-only token used for a write). Say in the report which key was used and why.
  - **No automatic switching for limits.** When an account reaches a plan limit or usage quota (Hugging Face ZeroGPU Space slots or GPU minutes, Kaggle GPU hours, LLM rate limits), stop that step and give the owner the options: free a slot (deleting needs confirmation), a paid tier (cost approval), another host, or putting this resource under a different account. Use a different account only if the owner explicitly picks it and it is a genuinely separate account the provider's terms allow. Never rotate keys to stretch rate limits or usage quotas.
  - **Kaggle:** Kaggle allows one account per person. Use a second Kaggle key only if it belongs to a different person who agreed to it, for work run under that person's account, never to extend one person's GPU quota (see `kaggle-runtime.md`).
- **Choosing providers:** use providers whose keys already exist. If several fit, recommend one at intake; do not silently default to a provider the owner has no key for. Check the provider's model and deprecation pages before picking a model ID; listed example models can already be shut down.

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
