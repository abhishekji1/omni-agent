# OmniAgent v6

One request in, a built, tested and (if approved) deployed project out. OmniAgent asks for everything it needs in one intake message, picks a tier (S, M, L or XL), runs specialist roles as Claude Code subagents with a separate reviewer, keeps a durable ledger for large and ML projects, and deploys to Hugging Face Spaces or AWS EC2 with GitHub Actions CI/CD.

Install: `claude plugin marketplace add ./omni-agent-marketplace` then `claude plugin install omni-agent@abhi-omni`.

Use: `/omni-agent:omni-agent <your request>`, or describe an end-to-end build in plain language.

Setup: put API keys in the dotenv file named by the `SECRET_PATH_API_KEYS_AGENT` user environment variable (or a project `.env`). To build from a spec, put its files in a `blueprint/` folder inside the project (or name the folder in the request); OmniAgent picks it up automatically and builds to it, and without one it works from the request alone. LLM keys go in as `LLM_1_Groq_API_KEY`, `LLM_2_OpenAI_API_KEY` and so on: apps try them in order and return to number 1 after its limit resets. Every project gets Word documentation in `docs/`, rebuilt after each change. Every finished run also writes a `Documentations/` folder of PDFs: the Project Blueprint (OmniAgent writes one when you give none), Resources and Quotas, a User Manual with real sample inputs and outputs, Performance Metrics measured on the running app, and a Failure Report if the run fails. Sign in to `gh`, `hf` and `aws` CLIs if you want deployment. Nothing is deployed, published or paid for without your approval at intake.

Details: `skills/omni-agent/SKILL.md`.
