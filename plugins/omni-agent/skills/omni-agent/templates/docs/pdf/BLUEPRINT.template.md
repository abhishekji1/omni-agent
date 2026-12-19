---
doc: Project Blueprint
order: 1
title: <Project name>
subtitle: <One line: what it does and for whom>
version: 0.1.0
date: <YYYY-MM-DD>
author: <Owner name>
status: <draft while building; success, partial or failed at the end>
---

# 1. Summary
<Three or four sentences a non-technical reader can follow: the problem, what was built, who uses it, and where it runs now (local URL, live URL).>

> [!LAYMAN]
> <The whole project in one everyday comparison. Example: "It works like a librarian who has read only the files you hand over: you ask a question, it finds the right page and answers in its own words, pointing to where it found it.">

# 2. Source of this blueprint
<One of: "Written by OmniAgent from the request on <date>; no owner blueprint was supplied." or "Based on the owner's blueprint in <folder> (<n> files); see REQUIREMENTS.md for each requirement and its source.">

| Item | Value |
|---|---|
| Request | <the owner's request, one or two lines> |
| Tier | <S / M / L / XL and why> |
| Blueprint coverage | <MUSTs met / total, or "not a blueprint run"> |
| Current status | <success / partial / failed, with the date of the last verified run> |

# 3. Goals, scope and acceptance criteria
## 3.1 Goals
- <goal>

## 3.2 Acceptance criteria
| ID | Criterion | How it was checked | Result |
|---|---|---|---|
| A1 | <criterion> | <test name, live request, metric> | <met / not met / not run> |

## 3.3 Out of scope
- <non-goal>

# 4. Architecture
<How a request flows through the system, step by step. Put a diagram on its own line: ![Architecture](images/architecture.png)>

> [!LAYMAN]
> <The flow as an everyday process, for example a restaurant: the waiter (web page) takes the order, the kitchen (API) prepares it, the recipe book (model) says how.>

## 4.1 Components
| Component | What it does | Technology | Runs on |
|---|---|---|---|

# 5. Models and tools chosen
<One subsection per model, LLM, embedding method, dataset, framework or hosting service that matters to the result. Every fact here is checked live on the date shown; mark anything not checked as "unverified".>

## 5.1 <Model or tool name>
| Field | Detail |
|---|---|
| What it is | <type: LLM, embedding model, classifier, framework, hosting service> |
| Used for | <the component and the job it does there> |
| Provider and exact ID | <provider, model ID or package and version> |
| Resource links | <model card, docs, pricing page, licence> |
| Licence | <licence, and whether commercial use is allowed> |
| Size and hardware | <parameters, memory, GPU or CPU, latency seen> |
| Cost and limits | <free tier or price; rate limits; see the Resources and Quotas document> |
| Verified | <date and source URL> |

**Why this one:** <the reason tied to this project: keys already available, free tier, quality on our test, licence, speed>.

**Alternatives considered:**

| Alternative | Why not chosen |
|---|---|

> [!LAYMAN]
> <What this model or tool does, in one or two sentences with an everyday example. For an embedding model: "It turns each paragraph into a list of numbers so that paragraphs about the same thing get similar numbers, the way a library shelves books on one topic together.">

# 6. Data
| Dataset or input | Source | Licence | Size | How it is used |
|---|---|---|---|---|

<Splits, cleaning, privacy notes. Write "No datasets: the app works on files the user uploads" when that is the case.>

# 7. Key decisions
| Decision | Chosen | Rejected alternative | Why | Evidence |
|---|---|---|---|---|

# 8. Deployment
<Where it runs, which account owns each resource (key names, not values), how CI deploys, and how to roll back.>

| Environment | URL | Hosting | Owner account (key name) | Status |
|---|---|---|---|---|

# 9. Risks and limitations
| Risk or limitation | Effect | Mitigation |
|---|---|---|

# 10. Version history
| Version | Date | Change |
|---|---|---|
| 0.1.0 | <YYYY-MM-DD> | First build |

# 11. Sources
- [<title>](<url>), checked <YYYY-MM-DD>
