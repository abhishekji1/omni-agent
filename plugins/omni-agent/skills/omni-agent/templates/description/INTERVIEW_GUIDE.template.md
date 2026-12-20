---
title: <Title>
subtitle: The plain-English guide - what I built, why each step exists, and how to explain it in HR and technical interviews
version: <same as docs/DOCUMENTATION.md>
date: <YYYY-MM-DD>
author: <owner's name>
header: Interview Guide
---

<For: my own interview preparation. Project: <GitHub URL> | live demo: <live URL>. Private: this file never goes into the repo.>

# How to use this guide
> [!READ] Read this first
> Part 1 gives you the pitch: a 30-second version for HR and a 2-minute version for engineers.
> Part 2 is the story interviewers remember: plan, fail, diagnose, pivot, ship.
> Part 3 explains every step, so you can answer "why did you do it that way?".
> Parts 5 and 6 are practice questions with answers. Part 8 lists what you must never claim.

# Part 1. The project in one breath
## The 30-second version (HR, recruiters, non-technical people)
> [!SAY]
> "<What it does for whom, in everyday words, one result, where it runs.>"

## The 2-minute version (technical interviewers)
> [!SAY]
> "<Problem, architecture in one sentence, the models or methods with exact names, the headline measured number with its split, how it is deployed and tested, the honest limitation.>"

## The one analogy that explains the whole project
<An everyday comparison that maps each part of the system to something familiar. Same idea as the blueprint's [!LAYMAN] callouts.>

# Part 2. The story: plan, fail, diagnose, pivot, ship
<What was planned, what failed first and how it was noticed, the diagnosis with evidence, the pivot, what shipped. Only what really happened: take it from LEDGER.md, the Failure Report, git log and the CHANGELOG.>

# Part 3. Every step explained
<One sub-heading per real step of the build, in order. For each: what was done, why that way, the alternative rejected and why, and one number or fact to quote. Example headings follow.>

## Step 1. Research and the blueprint
## Step 2. Choosing data and checking licences
## Step 3. <The first attempt, and why it failed>
## Step 4. <The model or method that shipped>
## Step 5. Reading the results honestly
## Step 6. <The core logic: rules, ranking, pricing, retrieval>
## Step 7. The app, its limits and privacy
## Step 8. Testing
## Step 9. CI/CD and deployment
## Step 10. Documentation and the demo

# Part 4. Concept cheat sheet
| Concept | What it means in one line | Where it is in this project |
|---|---|---|
| <mAP50, RAG, cross-validation...> | <plain definition> | <file or step> |

# Part 5. HR interview: questions and answers
<8 to 12 questions: why this project, hardest problem, a failure, teamwork or working alone, what you would do differently, what you learned. Each answer 3 to 5 sentences in the first person, with one concrete detail.>

**Q: <question>**

<answer>

# Part 6. Technical interview: questions and answers
<12 to 20 questions an engineer would ask about this exact stack: data leakage, metric choice, why this model, scaling, failure modes, security, cost, testing. Answers give the number, the file and the trade-off.>

**Q: <question>**

<answer>

# Part 7. Talking honestly about AI-assisted development
<How the project was built with AI assistance (OmniAgent in Claude Code), what the owner decided, checked and fixed personally.>

## A template answer (edit it to match what you actually did)
> [!SAY]
> "<I used an AI coding agent for <parts>. I chose <decisions>, checked <evidence>, and fixed <issues> myself. I can walk you through any file.>"

## Prove you understand it
<Five things the owner should be able to do without help: explain a named file, rerun the evaluation, change a threshold and predict the effect, read a CI failure, tear down the deployment.>

# Part 8. Never overclaim
> [!WARNING] Do not say
> - <a claim the project does not support, and the accurate version>
> - <numbers without their split, "production-ready", "accurate" without a metric>

# Part 9. Numbers to remember
| Number | Value | Source |
|---|---|---|
| <dataset size, split> | <value> | <file or PDF> |
| <headline metric> | <value> | <metrics file, split> |
| <latency p95, live> | <value> | Performance Metrics PDF |
| <tests> | <count> | CI run |

# Before every interview
- Open the live demo once (it may be asleep), and have the GitHub README ready to share.
- Reread Parts 1, 8 and 9.
- Be ready to draw the architecture diagram from memory.
