# README showcase (every project with a GitHub repo)

The GitHub README is the project's front page. It opens with a looping demo clip recorded from the real app and a link to the live deployment, so a visitor sees the project working before reading anything. Build it after the live deployment is verified, CI is green (`references/deployment.md` sections 7 and 8) and the `Documentations/` pack is built: the demo then shows the deployed version, and the README can link the PDFs and quote a captured sample and the measured sleep time.

## What the top of the README shows, in order
1. Title and a one-sentence pitch (also the repo description and the Space's `short_description`).
2. Badges: **Live demo** (to the permanent live URL), CI status, live check, licence.
3. **Hero GIF**, 10 to 20 s, looping, at most 5 MB, linked to the live app. It shows the main action and its result (upload, ask, cited answer), not a menu tour.
4. One line under it: **▶ Watch the full 60 to 90 s demo** (the MP4), where it was recorded from, the date and the app version.

Then the sections of `templates/github/README.template.md`: Try it (every live URL with what a first visit is like), What it does, Quick start, How it works (a Mermaid diagram, which GitHub renders), Example (one captured sample), Tech stack, Tests and quality, Documentation (the `Documentations/` PDFs), Project layout, Deployment and costs, License.

A 60 to 90 s GIF would be tens of MB and slow to load, so the full length goes in the MP4 and only the hero clip is a GIF.

## The Space card is not the README
A Hugging Face Space reads YAML front matter from its `README.md`; GitHub renders that front matter as a table above everything else. Keep them apart:
- the GitHub `README.md` has no front matter;
- the Space card lives in `deploy/hf/README.md` (from `templates/hf/SPACE_README.template.md`), and `deploy_space.py` uploads it as the Space's `README.md`. `python scripts/deploy_space.py --dry-run` lists what will be uploaded.

An older project whose root `README.md` carries the front matter: move it to `deploy/hf/README.md` in the same change that adds the showcase.

## Recording the demo
Copy `templates/demo/record_demo.py` to `scripts/` and `templates/demo/demo.template.json` to `docs/media/demo.json`. Dev dependencies only: `pip install playwright imageio-ffmpeg` and `python -m playwright install chromium` in the project venv. `python scripts/record_demo.py --check` reports what is missing.

**Which recorder:**

| Project | Recorder |
|---|---|
| Web UI (FastAPI page, Gradio, React, Streamlit) | `record_demo.py`: Playwright drives the journey in `demo.json` and records it |
| API only | `record_demo.py` on the `/docs` page: open an endpoint, "Try it out", execute, show the response |
| CLI tool | `vhs` with `templates/demo/demo.tape`, then `record_demo.py --from-video docs/media/demo.mp4` |
| Notebook, training job or library with no UI | No video. Use the key result figure (a PNG chart or confusion matrix) as the hero image, and say so in the report |

**Writing the journey (`docs/media/demo.json`):**
- One real user journey of 60 to 90 s: open, the main feature with a realistic input, its result, one or two more features, the outro caption with the live URL. `target_seconds` warns when the recording falls outside that range.
- Inputs come from `docs/pdf-source/samples.json`, so the demo and the User Manual show the same cases.
- Every result is awaited with a `wait_for` on content the real answer contains (a citation marker, a table row). A `wait_for` that times out fails the recording: a demo never shows a result the app did not produce.
- Short captions (under 8 words) on the steps that matter. Typing is visible, at about 45 ms per key.
- `hero.from` names the step where the GIF starts (usually the main input); `hero.seconds` 10 to 20.
- `screenshot` steps save PNGs to `docs/pdf-source/images/` for the User Manual.
- Prefer role, label and placeholder targets (`{"role": "button", "name": "Ask"}`) to CSS: they survive UI changes. Inspect the page once to pick them.

**Where to record from:**
- **Live first.** After the deployment is verified, run `python scripts/record_demo.py --base-url <live app URL> --environment live`. For a Space use the app's own host `https://<owner>-<space>.hf.space`, not the `huggingface.co/spaces/...` page, which wraps the app in an iframe. A private Space needs `"headers": {"Authorization": "Bearer $env:HF_TOKEN"}`.
- **Local** only when nothing is deployed (the owner chose local only, or the deploy failed); the line under the GIF then says "recorded from the local app".
- An LLM app spends a few real LLM calls on each recording. That is covered by the intake approval; do not re-record in a loop.

**Safety, before anything is committed:**
- Record with a demo account. A password is typed only from `$env:NAME` into a password field (the script refuses anything else), so it shows as dots.
- Blur anything personal with `blur` (signed-in email, account names). Never open settings, key or admin pages in the journey.
- The script prints four frames; look at each with the Read tool, plus `demo-poster.png`. Check for keys, personal data, error banners and broken layout. Re-record after any fix.
- Nothing the secret scan would catch may be visible. The scan cannot read pixels, so this visual check is the only guard.

**Outputs, all in `docs/media/`:** `demo.mp4` (H.264, full length), `demo.gif` (hero, shrunk until it fits the budget), `demo-poster.png` (final frame, the result), `social-preview.png` (1280×640), `demo_report.json` (date, environment, duration, sizes, warnings) and `demo.json`.

## Where the files go
- Commit `docs/media/demo.gif`, `demo-poster.png`, `social-preview.png`, `demo.json` and `demo_report.json`.
- `demo.mp4` goes on the GitHub release (below) and the README links to the release asset. Commit it to `docs/media/` only when there is no release, and then keep it under 20 MB.
- *(volatile)* GitHub plays a video inline in a README only when the file was uploaded through the GitHub web editor (a `user-attachments` URL), which the CLI cannot do. The owner may drag `demo.mp4` into the README editor once for an inline player; list it as optional in the report. Check this again when GitHub changes it.
- Re-recording replaces the files in Git history. Re-record when the UI or the main flow changes visibly, not on every run.

## Live demo link
- The README links the **permanent** URL. A Space URL is permanent. An EC2 sslip.io URL is not: it changes when the instance is stopped and started, so label it "changes if the server is stopped" or put the Space first.
- Say what a first visit is like, from the Performance Metrics run: Space sleep time and wake-up time, ZeroGPU queueing, or "always on".
- Set the repo homepage to the same URL: `gh repo edit --homepage <URL>`.

## Repo metadata
- `gh repo edit --description "<pitch>" --homepage <live URL> --add-topic <topic>` with up to 8 relevant lowercase topics (`rag`, `fastapi`, `gradio`, `huggingface-spaces`).
- *(volatile)* The social preview image can only be set in the web settings (Settings → General → Social preview). Give the owner `docs/media/social-preview.png` and that path in the report as an optional step.
- **Licence:** `LICENSE` with MIT for public repos unless the owner picked another at intake; private repos get none unless asked, and the README says "All rights reserved".

## GitHub release
- On the first verified deployment and on every minor or major version bump (`references/documentation.md`), run `gh release create v<version> --title "<Title> v<version>" --notes-file <notes.md> docs/media/demo.mp4 Documentations/*.pdf`. Patch versions need no release; their re-recorded MP4 replaces the asset with `gh release upload v<version> docs/media/demo.mp4 --clobber`.
- The notes say what changed, the live URL and the test result. The release is public exactly when the repo is. Its assets are the MP4 and the `Documentations/` PDFs only, never anything from the Description pack (`references/description-pack.md`).
- Point the README's "Watch the full demo" link at `https://github.com/<owner>/<repo>/releases/download/v<version>/demo.mp4`, and check that it answers (`gh release view v<version> --json assets`).

## Live check
- Copy `templates/ci/live-check.yml` to `.github/workflows/`. Set `gh variable set LIVE_URLS --body "<URL> <URL>"` with each deployment's health URL on its own host. Run it once with `gh workflow run live-check.yml` and watch it go green.
- It runs weekly, retries for a few minutes so a sleeping Space can wake, opens one "Live demo is down" issue when a URL fails, and closes it when all answer again. Each run wakes a sleeping Space once a week.
- *(volatile)* GitHub disables scheduled workflows in public repos after 60 days without repo activity. The report tells the owner to re-enable it in the Actions tab if that happens.

## Keeping it current
- Any change that alters what the README says (features, quick start, keys, URLs, stack) updates those sections in the same turn, with the Word documentation.
- **SHOWCASE** re-records the demo, rebuilds the GIF, poster and card, refreshes badges, homepage, description and topics, and uploads the MP4 to the current release.
- **DOCS** refreshes the README text, but re-records only when the UI changed visibly.

## Checklist
- [ ] README starts with title, pitch, badges, hero GIF and the full-demo link, with no front matter.
- [ ] The GIF is 10 to 20 s and at most 5 MB, the MP4 is 60 to 90 s, and both were recorded from the live app (or the README says local).
- [ ] Four frames and the poster were viewed: no keys, personal data or errors on screen.
- [ ] Every link in the README opens: the live URL, the MP4, the PDFs, the badges.
- [ ] The Space card is `deploy/hf/README.md`, and the Space still builds after the change.
- [ ] Homepage, description and topics are set, and the licence matches the intake.
- [ ] The release exists with the MP4 and PDFs (when due), and `live-check` ran green once.

## Final report
In the Access table add the README (repo URL), the release URL and the live-check runs page. Under **Where it is locally** list `docs/media/`. Under **Blockers and next actions** list only the optional web-only steps: the social preview upload and, if wanted, the inline video.
