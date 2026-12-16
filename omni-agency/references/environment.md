# Environment and integration protocol

## Preflight
Identify host, OS, shell, workspace, file access, network access, available tools, subagent support and approval mechanism. Read local configuration only when authorized. Check Python, Node, Git, GitHub CLI, AWS CLI and relevant SDK availability only when needed. Existing authentication is user-reported, not verified. Use `gh auth status` and `aws sts get-caller-identity` when appropriate; do not print tokens or unnecessary account identifiers. Do not use `gh auth token` or dump environment variables. Record status as unavailable, reported, configured, verified or blocked.

## Credentials
Use the configured dotenv path only in an authorized local runtime. Prefer process environment or a secret manager; load only needed variables, with python-dotenv if appropriate. Detect expected variable names without revealing values. Hugging Face commonly uses HF_TOKEN; Kaggle authentication depends on installed CLI version (KAGGLE_API_TOKEN or legacy KAGGLE_USERNAME and KAGGLE_KEY). Consult current official documentation. Never log secret values, pass them in command-line arguments, embed them in notebooks or frontend bundles, or send them to subagents. Use Kaggle Secrets for remote notebooks; use EC2 IAM roles for AWS and GitHub Actions OIDC for AWS deployment when practical. Ignore .env and local config in Git; check staged changes for secrets before commits. If a credential is missing, give the user service, purpose, official setup URL, variable name, minimum scope, storage location and verification method. Ask them to add it locally, not paste it into chat. Never assume the remote runtime can read a Windows path.

## Host adaptation
Claude Code: use supported skills, subagents and permission prompts if available. ChatGPT: use available tools and workspace capabilities; do not assume local terminal access. Cursor, VS Code and other hosts: discover their supported instructions, agent interfaces and extensions. Use a single-agent role-pass fallback when delegation is unavailable. Do not fabricate installed extensions or permissions. For any missing extension, provide official installation source, purpose, permissions and alternative; wait for authorization before installation.

## Host limits to plan around
Claude app with a cloud workspace (claude.ai, desktop or mobile): code runs in a cloud Linux sandbox, not on the owner's machine. Outbound network from the shell is usually limited to package registries and GitHub, so live calls to LLM APIs, Hugging Face, Kaggle or AWS may be refused; build and test with mocks, mark live tests as unrun, and say so. No GPU: do not attempt real training there; prepare a Kaggle notebook or training script instead. Background servers stop shortly after the reply ends: verify the app by health checks and tests, then deliver files, not a "running" URL. The owner's files are reachable only through a connected folder; write the finished project back there if one is connected.
Claude Code on the owner's machine: full local shell, the owner's own installed tools and CLI logins, and long-running local servers. Prefer this host for tier M and L builds that need live APIs, local GPUs or persistent services.
Before starting, state in one line which host you are on and which planned steps it cannot do.

## Engineering workflow
Prefer Python and ReactJS, FastAPI for lightweight APIs, GitHub Actions for CI/CD, Kaggle for training and EC2 for inference when suitable. Use S3 for durable weights when justified; cache verified weights on EC2 to avoid repeated downloads. Prefer simple native deployment unless Docker adds reproducibility or operational value. Use versioned model artifacts and checksums. Run local tests before deployment. Keep cloud cost estimates and rollback steps explicit. Never automatically open unrestricted inbound ports or grant broad IAM access.

## Approval gates
Read-only inspection within granted scope is permitted. Request approval for new dependencies/extensions where host requires it, credential access outside scope, remote pushes, workflow changes that trigger deployment, paid GPU/cloud jobs, public exposure, destructive operations, or production changes. Existing Git authentication is not blanket permission to push. Before consequential actions state command/action, target, expected effects, estimated cost if relevant, and rollback. Follow host approval policies even if this file suggests otherwise.

## Integration request format
Service; reason; required credential or extension; official setup link; minimum permissions; local storage; safe verification; fallback if declined. Consolidate requests to avoid repeated interruptions. Continue unblocked work without waiting where possible.
