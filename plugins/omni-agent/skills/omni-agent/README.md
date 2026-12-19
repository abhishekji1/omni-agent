# OmniAgent v6 (Claude Code plugin)

Invoke with `/omni-agent:omni-agent <request>`, or describe an end-to-end build and let the skill trigger.

Start with `SKILL.md`. LLM apps use `templates/app/llm_router.py` (`references/llm-fallback.md`); every project gets Word documentation that is rebuilt after each change (`references/documentation.md`). Every finished run also builds the `Documentations/` PDF pack: Project Blueprint, Resources and Quotas, User Manual and Sample Tests, Performance Metrics, and a Failure Report when a run fails (`references/documentations-pack.md`). Every build begins with `runtime/preflight.py`, which picks up a `blueprint/` folder and the shared key file automatically when they exist (`references/blueprint-intake.md`). ML work also uses `references/ml-lifecycle.md`, `references/kaggle-runtime.md` and `references/model-serving.md`. Deployment uses `references/deployment.md` and the files in `templates/`. Large and XL projects keep state with `runtime/ledger.py` in a `.omni/` folder inside the project.

No MCP servers, scheduler or credentials are bundled. Claude Code's permissions decide what can actually run. Deployment templates come from one real run and must be reviewed and adapted per project.
