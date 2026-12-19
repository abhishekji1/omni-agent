---
doc: Project Failure Report
order: 0
title: <Project name>
subtitle: <What failed, in one line>
version: 0.1.0
date: <YYYY-MM-DD>
author: <Owner name>
status: failed
---

# 1. Summary
| Item | Value |
|---|---|
| Requested | <the owner's request, one or two lines> |
| Outcome | <failed / partially completed> |
| Failed at | <phase: intake, build, test, local run, deploy, CI, live verification, training> |
| What works now | <for example "the app runs locally and passes 24 tests; the HF deploy did not start"> |
| Resources left running | <none, or each one and whether it can cost money; see section 6> |
| Money spent | <$0, or the amount and on what> |
| To finish | <the one thing most needed, for example "a token with write access to the Space owner's account"> |

> [!LAYMAN]
> <What went wrong in plain words, for example: "The app is built and works on this computer, but the hosting service refused to start it because the free plan does not allow this kind of app.">

# 2. What was attempted
| Step | Result | Evidence |
|---|---|---|
| <Preflight and intake> | <done> | <mode, tier> |
| <Build and tests> | <24 passed> | <pytest output, YYYY-MM-DD> |
| <Deploy to HF Space> | <failed> | <error excerpt, log path> |

# 3. The failure
**Where:** <command, file, service, step>

**Error (excerpt, secrets removed):**

```
<the exact error lines>
```

**Root cause:** <the confirmed cause, with evidence. If it is not confirmed, write "Suspected:" and say what would confirm it.>

# 4. Attempts to fix it
| Attempt | Change | Result |
|---|---|---|
| 1 | <what was changed> | <same error / different error> |

<Retries stop after three per distinct failure, or earlier when nothing changes between attempts.>

# 5. What is usable now
- <partial deliverables with paths and how to run them>
- <documents generated: Project Blueprint (status failed), others if the app runs>

# 6. Resources created and their state
| Resource | Account (key name) | State | Can cost money | Stop or delete with |
|---|---|---|---|---|

# 7. What is needed to finish
| Option | What the owner does | What OmniAgent then does | Cost |
|---|---|---|---|
| <recommended> | <one concrete step> | <deploy again and verify> | <$0> |

# 8. How to resume
<For example: "Say RESUME in this project folder" or "/omni-agent:omni-agent DEPLOY ./app after adding HF_TOKEN_2". Name the state files: LEDGER.md, .omni/HANDOFF.md.>

# 9. Lessons
- <what to check earlier next time, so this failure is caught at intake>

# 10. Resolution
<Empty while the project is failed. When a later run succeeds, set status: resolved in the front matter and write here what fixed it, the version and the date.>
