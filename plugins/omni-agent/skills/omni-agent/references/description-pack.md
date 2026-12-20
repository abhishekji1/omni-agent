# Description pack (every project, every finished run)

Three files that describe the project for the owner, kept outside the repo:

| File | What it is | Source in `.description/` |
|---|---|---|
| `<Title>_Architecture.png` | One diagram of the whole system in lanes (offline data and models, the online app, CI/CD), with the real names, versions and measured numbers | `architecture.json` |
| `<Title>_Interview_Guide.docx` | The owner's personal preparation: the 30-second and 2-minute pitch, the story, every step explained, HR and technical questions with answers, honest wording about AI-assisted development, what never to claim, numbers to remember | `INTERVIEW_GUIDE.md` |
| `<Title>_Project_Documentation.docx` | A formal report: problem and objectives, architecture, the development process phase by phase, evaluation results, design decisions, privacy and licensing, limitations, future work, repository status, stack, reproduction, glossary | `PROJECT_DOCUMENTATION.md` |

`<Title>` is the project title with spaces as underscores (`AutoClaim AI` → `AutoClaim_AI_Interview_Guide.docx`). The Project Documentation is the formal report; the developer documentation stays `docs/DOCUMENTATION.md` and its Word file (`references/documentation.md`).

## Where it goes
`python scripts/build_description.py --where` prints the destination and the reason. State it in the intake's mode line ("Description pack: ../Description/AutoClaim_Description"). The rule, first match wins:
1. `--dest <folder>` when the owner names one.
2. A `Description` folder named by the `OMNI_DESCRIPTION_DIR` environment variable.
3. A `Description` folder next to the project (in its parent folder, or one level higher). Inside it:
   - the folder that already belongs to this project, matched loosely by name (`AutoClaim_Description` belongs to the project `AutoClaimAI`);
   - otherwise a new `<Title>_Description` folder.
4. No `Description` folder anywhere: `<project>/Description/<Title>_Description/`, and the script adds `/Description/` to `.gitignore`.

Example layout the owner uses:

```
Project Implementations/
  AutoClaimAI/                         the project (Git repo)
  SolarScope/
  Description/
    AutoClaim_Description/
      AutoClaim_AI_Architecture.png
      AutoClaim_AI_Interview_Guide.docx
      AutoClaim_AI_Project_Documentation.docx
```

The script replaces only these three files. It never deletes, renames or moves anything else in the folder, and never writes into another project's folder. If two folders could belong to the project it stops and asks for `--dest`.

## Local only, never uploaded
The whole pack is for the owner alone, on this machine. It never leaves it: not to GitHub (repo, release asset, issue, Actions artifact), not to a Hugging Face Space or model repo, not to an artifact page or share link, not into the `Documentations/` PDFs or the README.
- The script adds `/.description/` to the project's `.gitignore` (and `/Description/` when the pack is inside the project), also when the project sits inside a larger repo.
- It refuses to write into a folder that a Git repo would pick up (a `Description` folder inside a repo that does not ignore it), and says why.
- `deploy_space.py` never uploads a `Description` or `.description` folder, whatever `--include` says.
- Before every commit, check the staged paths (`git diff --cached --name-only`) for `Description/` and `.description/`; if one appears, unstage it and fix `.gitignore` before going on.
- No key values, tokens or passwords (`build_docx.py` refuses a source that looks like one). App logins stay in `ACCESS.md`.

## Writing the sources
Copy `templates/description/architecture.template.json`, `INTERVIEW_GUIDE.template.md` and `PROJECT_DOCUMENTATION.template.md` into `.description/` (without `.template`) when the project starts, and the scripts `build_description.py`, `build_architecture.py` to `scripts/` (`build_docx.py` is already there). Fill them at the end of the run, from what was built and verified:
- **Facts only.** The story, phases and failures come from `LEDGER.md`, `git log`, the CHANGELOG and the Failure Report; numbers from the metrics files and the Performance Metrics run, each with its split or environment. Never invent a step, a problem that did not happen, or a figure.
- **Architecture:** one box per real component with its file name, model ID or service, and one measured number where it helps (dataset size, test metric, rows in a catalogue). Use `@<lane>` arrow ends for arrows between lanes that would cross boxes. Drop lanes that do not apply (no training lane for an app without a model).
- **Interview Guide:** first person, plain English. The 30-second pitch has no jargon; the 2-minute pitch names the exact models and the headline number with its split. Each step says what was done, why, the alternative rejected and one fact to quote. HR answers are 3 to 5 sentences with one concrete detail. Part 7 states honestly what the AI agent did and what the owner decided and checked; Part 8 lists claims the project does not support. Use `> [!SAY]`, `> [!READ]` and `> [!WARNING]` boxes as the template does.
- **Project Documentation:** formal third person or "the project". Objectives marked met or not met with evidence. Section 3 includes `![...](architecture.png)`.
- Keep the version and date equal to `docs/DOCUMENTATION.md`.

## Building
`python scripts/build_description.py` draws the PNG, builds both Word files, writes the three files to the destination, and copies the PNG to `docs/images/architecture.png` and `docs/pdf-source/images/architecture.png`, where the Word documentation and the Project Blueprint include it. Needs `matplotlib` and `python-docx` (dev dependencies).

Look at the PNG with the Read tool: no overlapping text, no arrow through a box, every box real. Then render a few pages of each .docx with `python scripts/render_docx.py "<folder>/*.docx" --pages 2-4` and look at them. The images go to a temporary folder, never into the Description folder.

## When
- At the end of every run that completes or deploys, after the `Documentations/` PDF pack (it reuses its figures) and before the README showcase. Later runs that change the project rebuild it in the same turn, like the Word documentation.
- A failed run updates it only when the owner asks: the Failure Report is the record of a failed run.

## Final report
Under **Where it is locally**, list the Description pack folder and its three files with the version. Do not put it in the Access table's public links.
