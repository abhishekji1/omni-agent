---
title: <Project name>
subtitle: <One line: what it does and for whom>
version: 0.1.0
date: <YYYY-MM-DD>
author: <Owner name>
---

# 1. Overview
<Two or three sentences: the problem, what the project does, who uses it, current status (local, deployed, live URL).>

# 2. Version history
| Version | Date | Change | Sections updated |
|---|---|---|---|
| 0.1.0 | <YYYY-MM-DD> | First build | All |

# 3. Requirements and scope
<On blueprint runs: summary of REQUIREMENTS.md with coverage (MUSTs met / total) and every unmet item with its reason. Otherwise: the request, acceptance criteria and non-goals.>

# 4. Architecture
<Components and how a request flows through them. If a diagram exists, put it on its own line as `![Architecture](images/architecture.png)`.>

## 4.1 Key decisions
| Decision | Chosen | Rejected alternative | Why |
|---|---|---|---|

# 5. Tech stack
| Layer | Technology | Version |
|---|---|---|

# 6. Project structure
```
<tree of the main folders and files, one comment per line>
```

# 7. Setup and running locally
1. <Prerequisites>
2. <Create the environment and install dependencies>
3. <Set environment variables (names only, see section 8)>
4. <Start command and local URL>

# 8. Configuration and environment variables
Names only. Values live in the key file named by `SECRET_PATH_API_KEYS_AGENT`, the project `.env`, or the deployment's secret store; never in this document.

| Variable | Purpose | Required | Where it is stored when deployed |
|---|---|---|---|

# 9. LLM providers and fallback
<Only for projects that call an LLM. The priority list (LLM_1_..., LLM_2_...), the models tried per provider, what happens when one is limited, how the site returns to option 1 after the reset, and where the status badge shows the active model.>

| Priority | Provider | Models (in order) | Limit behaviour |
|---|---|---|---|

# 10. API reference
| Method | Path | Purpose | Request | Response |
|---|---|---|---|---|

# 11. Data and models
<Datasets with source, license and version; models with source, license and checksum; train/validation/test split; key metrics.>

# 12. Testing
| Suite | What it covers | Result (date) | Mocked or live |
|---|---|---|---|

# 13. Deployment and CI/CD
<Where it runs, which account owns each resource, how CI deploys, how to roll back.>

# 14. Access
<Links with status. App logins by role and username only; passwords are in the gitignored ACCESS.md, never here.>

| What | Link | Status |
|---|---|---|

# 15. Operations: stop, restart, tear down
```
<commands>
```

# 16. Known limitations and next steps
- <limitation and its workaround>
