# OmniAgent v7

One request in, a built, tested and (if approved) deployed project out. OmniAgent asks for everything it needs in one intake message, picks a tier (S, M, L or XL), runs specialist roles as Claude Code subagents with a separate reviewer, keeps a durable ledger for large and ML projects, and deploys to Hugging Face Spaces or AWS EC2 with GitHub Actions CI/CD.

Install: `/plugin marketplace add abhishekji1/omni-agent` then `/plugin install omni-agent@abhi-omni` (or `claude plugin marketplace add ./omni-agent` from a local clone).

Use: `/omni-agent:omni-agent <your request>`, or describe an end-to-end build in plain language.

Setup: put API keys in the dotenv file named by the `SECRET_PATH_API_KEYS_AGENT` user environment variable (or a project `.env`). To build from a spec, put its files in a `blueprint/` folder inside the project (or name the folder in the request); OmniAgent picks it up automatically and builds to it, and without one it works from the request alone. LLM keys go in as `LLM_1_Groq_API_KEY`, `LLM_2_OpenAI_API_KEY` and so on: apps try them in order and return to number 1 after its limit resets. Every project gets Word documentation in `docs/`, rebuilt after each change. Every finished run also writes a `Documentations/` folder of PDFs: the Project Blueprint (OmniAgent writes one when you give none), Resources and Quotas, a User Manual with real sample inputs and outputs, Performance Metrics measured on the running app, and a Failure Report if the run fails. It also writes a Description pack outside Git: an architecture diagram, an Interview Guide and a Project Documentation, in the project's folder under a `Description` folder next to the project when one exists. Every project with a GitHub repo gets a README that opens with a demo GIF and a full 60 to 90 s demo video recorded from the live app, a live demo link, a release and a weekly live-link check. Sign in to `gh`, `hf` and `aws` CLIs if you want deployment. Nothing is deployed, published or paid for without your approval at intake.

Details: `skills/omni-agent/SKILL.md`.
