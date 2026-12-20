# OmniAgent

OmniAgent is a Claude Code plugin that turns one build request into a project that is built, tested and, if you approve it, deployed. It asks for everything it needs in a single intake message. It then picks a size tier (S, M, L or XL) and runs specialist roles as Claude Code subagents, with a separate reviewer. Large and ML projects get a durable ledger. Deployment goes to Hugging Face Spaces or AWS EC2, with GitHub Actions CI/CD.

This repository is a Claude Code plugin marketplace (`abhi-omni`) that holds one plugin, `omni-agent`. Current version: **7.0.1**.

## Install

From GitHub (inside a Claude Code session):

```
/plugin marketplace add abhishekji1/omni-agent
/plugin install omni-agent@abhi-omni
```

From a local clone (in a terminal):

```
git clone https://github.com/abhishekji1/omni-agent.git
claude plugin marketplace add ./omni-agent
claude plugin install omni-agent@abhi-omni
```

To try it without installing: `claude --plugin-dir ./omni-agent/plugins/omni-agent`

## Use

```
/omni-agent:omni-agent Build a RAG webpage that accepts TXT uploads and answers questions using an LLM API
```

A plain-language request for an end-to-end build also triggers it. The command can start with one of these words:

| Command | What it does |
|---|---|
| `EXECUTE <goal>` | Intake, tier, recruit roles, build, review, deploy, deliver (the default) |
| `DEPLOY <project>` | Deployment only, for an app that already runs locally |
| `PREFLIGHT` | Reports the blueprint, key-file and CLI-account checks without building |
| `DOCS` | Rebuilds the project's Word documentation, the `Documentations/` PDFs, the Description pack and the README text |
| `SHOWCASE <project>` | Records the README demo again from the live app and refreshes the README hero, repo metadata and release |
| `RECRUIT <goal>` | Picks the smallest team and its assignments, without building |
| `CREATE PROFILE <role>` | Writes a reusable role profile |
| `AUDIT <artifact>` | Reviews an artifact and reports prioritized findings |
| `RESUME` | Continues a large project from `.omni/HANDOFF.md` and the ledger |

## Setup

- **Keys:** put API keys in the dotenv file named by the `SECRET_PATH_API_KEYS_AGENT` user environment variable, or in a project `.env`. Never paste keys into chat.
- **LLM priority list:** name LLM keys `LLM_1_Groq_API_KEY`, `LLM_2_OpenAI_API_KEY` and so on. Generated apps try them in number order and go back to number 1 after its limit resets.
- **Several accounts per service:** `NAME_1`, `NAME_2` and so on are treated as separate accounts of one service. When one account is full, a new resource goes on the next account that has room.
- **Blueprint:** to build from a spec, put its files in a `blueprint/` folder inside the project, or name the folder in the request. Without one, OmniAgent works from the request alone and writes its own blueprint.
- **Documentation:** every finished run writes a `Documentations/` folder of PDFs into the project: the Project Blueprint (OmniAgent writes its own when you give none), Resources and Quotas, a User Manual with real sample inputs and outputs, Performance Metrics (response times, load capacity, sleep and cold start, LLM speed, model scores), and a Failure Report when a run fails. Word developer documentation stays in `docs/`.
- **Description pack:** every finished run also writes three files for you, kept out of Git: an architecture diagram (PNG), an Interview Guide and a formal Project Documentation (Word). If a `Description` folder exists next to the project, they go in its `<Project>_Description` folder; otherwise in a gitignored `Description/` inside the project. `OMNI_DESCRIPTION_DIR` can name the folder.
- **README showcase:** every project with a GitHub repo gets a README that opens with a looping demo GIF and a full 60 to 90 s demo video, both recorded from the live app, a live demo link and badges, plus a GitHub release and a weekly check that the live link still answers. The recorder needs `pip install playwright imageio-ffmpeg` and `python -m playwright install chromium` in the project venv; OmniAgent installs them when the host allows it.
- **Deployment:** sign in to the `gh`, `hf` and `aws` CLIs if you want deployment. Nothing is deployed, published or paid for without your approval at intake.

## Repository layout

```
.claude-plugin/marketplace.json        marketplace manifest (abhi-omni)
plugins/omni-agent/
  .claude-plugin/plugin.json           plugin manifest and version
  docs/                                OmniAgent documentation (Markdown and Word)
  skills/omni-agent/
    SKILL.md                           entry point loaded by Claude Code
    references/                        orchestration, deployment, ML, LLM fallback, documentation rules
    config/                            default preferences
    runtime/                           ledger.py (SQLite project ledger), preflight.py
    templates/                         HF Space, AWS EC2, CI and live check, LLM router, Word and PDF builders, sample capture,
                                       performance measurement, demo recorder, GitHub README, Description pack
tests/fixtures/demo/                   page and journey the CI records to test the demo recorder
.github/workflows/validate.yml         CI: manifests, Python tests, PDF pack, demo recording, shell syntax, secret scan
```

## Version history

Each version is a commit with its own tag and GitHub release. The release carries the zip that was distributed at the time. See [CHANGELOG.md](CHANGELOG.md) for the full notes.

| Version | Date | Package | Highlights |
|---|---|---|---|
| [v7.0.1](../../releases/tag/v7.0.1) | 2026-12-20 | Claude Code plugin | Plugin description under the Claude app's 500-character upload limit |
| [v7.0.0](../../releases/tag/v7.0.0) | 2026-12-20 | Claude Code plugin | README showcase (demo video and GIF from the live app, live link, release, live check); Description pack (architecture PNG, interview guide, project documentation) |
| [v6.7.0](../../releases/tag/v6.7.0) | 2026-12-20 | Claude Code plugin | Performance Metrics PDF: pings, load capacity, sleep and cold start, LLM speed, model metrics |
| [v6.6.0](../../releases/tag/v6.6.0) | 2026-12-19 | Claude Code plugin | `Documentations/` PDF pack: blueprint, resources and quotas, user manual with captured samples, failure report |
| [v6.5.0](../../releases/tag/v6.5.0) | 2026-12-18 | Claude Code plugin | LLM priority-list router with fallback; Word documentation for every project |
| [v6.4.2](../../releases/tag/v6.4.2) | 2026-12-18 | Claude Code plugin | Blueprint auto-detection, `preflight.py`, multi-account resource placement (includes v6.4.0 and v6.4.1) |
| [v6.3.0](../../releases/tag/v6.3.0) | 2026-12-18 | Claude Code plugin | Numbered key families, map keys to tool variables at use time |
| [v6.2.0](../../releases/tag/v6.2.0) | 2026-12-17 | Claude Code plugin | Access table in the final report, `ACCESS.md`, app logins |
| [v6.1.1](../../releases/tag/v6.1.1) | 2026-12-17 | Claude Code plugin | Plugin-only zip for upload, plugin-root fallback |
| [v6.1.0](../../releases/tag/v6.1.0) | 2026-12-17 | Claude Code plugin | Ported from Codex to Claude Code; local marketplace; subagent roles |
| [v6.0.2](../../releases/tag/v6.0.2) | 2026-12-16 | Codex plugin | Renamed OmniAgent; XL tier, ML lifecycle, Kaggle runtime, SQLite ledger |
| [v5](../../releases/tag/v5) | 2026-12-16 | Skill (`omni-agency`) | End to end by default: HF Spaces, AWS EC2, GitHub CI/CD templates |
| [v4](../../releases/tag/v4) | 2026-12-16 | Skill (`omni-agency`) | One-shot intake, S/M/L tiers, fixed final report |
| [v3](../../releases/tag/v3) | 2026-12-16 | Skill (`omni-agency`) | Autonomous execution contract, department catalog, profile template |

The folder layout changed twice: `omni-agency/` for v3 to v5, a Codex plugin at the root for v6.0.2, and the Claude Code marketplace from v6.1.0. `git log --follow` traces a file across these moves.

## Releasing a new version

1. Edit files under `plugins/omni-agent/`.
2. Bump `version` in `plugins/omni-agent/.claude-plugin/plugin.json`, and add a section at the top of `plugins/omni-agent/skills/omni-agent/CHANGELOG-v7.md` and of [CHANGELOG.md](CHANGELOG.md).
3. Commit, tag (`git tag -a v7.x.y -m "..."`) and push with `--follow-tags`. CI checks that the manifest version matches the changelog.
4. Optionally run `gh release create v7.x.y` with the plugin zip attached.

Installed copies pick up the change with `/plugin marketplace update abhi-omni`.

## Limits

OmniAgent is a set of instructions plus helper scripts. It grants no filesystem, network, credential or deployment access beyond what Claude Code already allows. It cannot install a scheduler. A review pass by the same model is not independent validation.

## License

[MIT](LICENSE)
