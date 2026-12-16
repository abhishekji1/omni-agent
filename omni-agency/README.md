# OmniAgency v4: autonomous project execution
Install the `omni-agency` skill once in a compatible host. For Claude Code, use `~/.claude/skills/omni-agency/` or the project's `.claude/skills/omni-agency/`. In the Claude app, upload the zip as a skill. Invoke `/omni-agency` with your request if the skill is not picked up automatically.

How it runs: one consolidated intake message up front (credentials, sign-ins, approvals, at most two decisions), then it picks a tier (S, M or L), builds, tests, reviews and returns a fixed-format final report. Tier L adds one checkpoint after the architecture choice.

Example: Build a RAG webpage that accepts TXT uploads and answers questions using simple embeddings and an LLM API.

Credentials: put keys in a `.env` in the project root (or a path you name). Never paste them into chat.

It is an instruction package, not an execution engine: it cannot grant permissions the host does not allow. Best results come from Claude Code on your own machine; the Claude app's cloud workspace has network, GPU and long-running-server limits (see `references/environment.md`). No live host execution has been tested.

See `CHANGELOG.md` for version history.
