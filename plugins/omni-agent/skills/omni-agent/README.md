# OmniAgent v6 (Claude Code plugin)

Invoke with `/omni-agent:omni-agent <request>`, or describe an end-to-end build and let the skill trigger.

Start with `SKILL.md`. ML work also uses `references/ml-lifecycle.md`, `references/kaggle-runtime.md` and `references/model-serving.md`. Deployment uses `references/deployment.md` and the files in `templates/`. Large and XL projects keep state with `runtime/ledger.py` in a `.omni/` folder inside the project.

No MCP servers, scheduler or credentials are bundled. Claude Code's permissions decide what can actually run. Deployment templates come from one real run and must be reviewed and adapted per project.
