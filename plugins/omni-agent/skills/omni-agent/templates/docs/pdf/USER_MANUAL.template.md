---
doc: User Manual and Sample Tests
order: 3
title: <Project name>
subtitle: How to use every feature, with real sample inputs and outputs
version: 0.1.0
date: <YYYY-MM-DD>
author: <Owner name>
status: <success / partial / failed>
---

# 1. What you can do with it
<Two sentences for a first-time user.>

| Feature | What it does | Where (page, endpoint or command) | Status |
|---|---|---|---|
| <Upload a TXT file> | <adds a document the app can answer from> | <Upload button / POST /api/upload> | <working, verified YYYY-MM-DD> |

> [!LAYMAN]
> <How a user would describe the app to a friend, in one sentence.>

# 2. Getting started
| What | Link or command | Notes |
|---|---|---|
| Live app | <URL> | <private: sign in with ...> |
| Local app | `<start command>` then <http://127.0.0.1:7860> | <stop with Ctrl+C> |
| API docs | <URL/docs> | |

**Logins:** <roles and usernames; passwords are in the project's ACCESS.md, never in this document. Or "No login needed.">

# 3. Using each feature
## 3.1 <Feature name>
1. <step>
2. <step>
3. <what you see when it worked>

**Good to know:** <limits, accepted file types and sizes, how long it takes>.

<Add a screenshot on its own line where it helps: ![Upload page](images/upload.png)>

# 4. Sample tests: real inputs and outputs
<The cases in samples.json cover every feature in section 1, at least one edge case and at least one error case. capture_samples.py runs them against the running app and writes the fragments included below. Never type outputs by hand.>

## 4.1 Local run
<!-- include: samples_local.md -->

## 4.2 Live deployment
<Keep this section only when the app is deployed.>
<!-- include: samples_live.md -->

# 5. More inputs to try
| Try this input | What you should see |
|---|---|
| <a typical question> | <the kind of answer, with a source chip> |
| <an empty or oversized input> | <the friendly error message> |

# 6. Messages you may see
| Message | What it means | What to do |
|---|---|---|
| <"AI is at its daily limit, back at 05:30"> | <every LLM in the priority list is cooling down> | <wait until the time shown; non-AI features still work> |

# 7. Limits for users
- <requests per minute per user, file size, daily budget>

# 8. Troubleshooting and FAQ
**<Question>**
<Answer.>

# 9. Getting help
<Who to contact or where to open an issue.>
