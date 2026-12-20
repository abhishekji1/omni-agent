<!-- Copy to <project>/README.md and fill every <placeholder> from what was built and verified (references/readme-showcase.md).
     No YAML front matter here: GitHub would show it as a table above the demo. The HF Space card is deploy/hf/README.md.
     Delete this comment, and any line that does not apply (no live check, no release, no licence). -->
# <Title>

<One sentence: what it does and for whom. The same sentence is the repo description and the Space's short description.>

[![Live demo](https://img.shields.io/badge/live%20demo-open-2ea44f)](<permanent live URL>)
[![CI](https://github.com/<owner>/<repo>/actions/workflows/ci.yml/badge.svg)](https://github.com/<owner>/<repo>/actions/workflows/ci.yml)
[![Live check](https://github.com/<owner>/<repo>/actions/workflows/live-check.yml/badge.svg)](https://github.com/<owner>/<repo>/actions/workflows/live-check.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

<p align="center">
  <a href="<permanent live URL>"><img src="docs/media/demo.gif" width="900" alt="<What the clip shows, in one sentence: upload a TXT file, ask a question, get a cited answer>"></a>
</p>
<p align="center">
  <a href="<release asset URL of demo.mp4, or docs/media/demo.mp4>"><b>▶ Watch the full <NN>-second demo</b></a>
  · recorded from the <live | local> app on <YYYY-MM-DD> (version <x.y.z>)
</p>

## Try it

| | |
|---|---|
| **Live app** | <permanent live URL> (<what a first visit is like, for example: "free Hugging Face Space; after 48 h without visitors it sleeps and the first visit takes about 1 minute">) |
| **Second deployment** | <EC2 URL, with "changes if the server is stopped and started", or remove> |
| **API docs** | <live URL>/docs <or remove> |
| **Login** | <"none needed", or "demo account on request"; never a password here> |

## What it does

- **<Feature>:** <one line, as a user would say it>.
- **<Feature>:** <one line>.
- **<Feature>:** <one line>.

## Quick start

Windows (PowerShell):

```powershell
git clone https://github.com/<owner>/<repo>.git
cd <repo>
python -m venv .venv; .venv\Scripts\Activate.ps1
pip install -r requirements.txt
<start command>        # then open http://127.0.0.1:<port>
```

macOS or Linux:

```bash
git clone https://github.com/<owner>/<repo>.git && cd <repo>
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
<start command>        # then open http://127.0.0.1:<port>
```

Keys it reads (names only; put the values in `.env`, never in Git): `<LLM_1_Groq_API_KEY>`, `<...>`. Without them it <runs in its offline mode | refuses to start, saying which key is missing>.

## How it works

```mermaid
flowchart LR
  U[Browser] --> A[<front-end>]
  A --> B[<core: retrieval, model, rules>]
  B --> C[(<data or index>)]
  B --> D[<LLM router: provider 1, then 2, then 3>]
```

<Two or three sentences on the flow, in plain words.>

## Example

<One real input and its real output, copied from docs/pdf-source/samples_live.md (or samples_local.md). Never typed by hand.>

| Input | Output |
|---|---|
| <real input> | <real output, trimmed> |

## Tech stack

| Part | Choice | Why |
|---|---|---|
| <Front-end> | <Gradio 5 / plain HTML> | <one reason> |
| <Back-end> | <FastAPI> | <one reason> |
| <Model or LLM> | <exact model ID> | <one reason> |
| <Hosting> | <HF Space on ZeroGPU> | <one reason> |

## Tests and quality

<n> tests (`<test command>`), run by CI on every push. <One headline figure from Documentations/04_..._Performance_Metrics.pdf, for example "p95 response 180 ms on the live app">.

## Documentation

- [Project Blueprint](Documentations/01_<Title>_Project_Blueprint.pdf): design, models and why they were chosen
- [Resources and Quotas](Documentations/02_<Title>_Resources_and_Quotas.pdf): services used, limits and costs
- [User Manual and Sample Tests](Documentations/03_<Title>_User_Manual_and_Sample_Tests.pdf)
- [Performance Metrics](Documentations/04_<Title>_Performance_Metrics.pdf)
- Developer documentation: [docs/DOCUMENTATION.md](docs/DOCUMENTATION.md) (Word copy in `docs/`)

## Project layout

```
<top-level folders and the files that matter, one line each>
```

## Deployment and costs

<Where it runs, what it costs (or "free tier"), how CI deploys it on every push to main, and the stop and delete commands for anything that bills.>

## License

<MIT, see [LICENSE](LICENSE). | All rights reserved (private project).>
