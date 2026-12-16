# OmniAgency v3 — Autonomous execution
Install the `omni-agency` skill once in a compatible execution host. For Claude Code, use the personal skills directory `~/.claude/skills/omni-agency/` or the project's `.claude/skills/omni-agency/`. A host with authorized filesystem and terminal tools is needed for local development. Invoke `/omni-agency` with your request if automatic skill selection does not occur. No per-project setup by the user is intended.

Example: Build a RAG webpage that accepts TXT uploads and answers questions using simple embeddings and an LLM API.

The skill creates workspaces, implements, tests and starts applications where supported. It requests only essential access, credentials and consequential-action approvals. It is an instruction package, not a standalone execution engine. Local private paths should be supplied through authorized local configuration, not uploaded in a cloud skill. Existing preferences are defaults. No live host execution has been tested.
