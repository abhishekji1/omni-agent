---
doc: Performance Metrics
order: 4
title: <Project name>
subtitle: How fast it answers, how much load it takes, when it sleeps, and how well its models score
version: 0.1.0
date: <YYYY-MM-DD>
author: <Owner name>
status: <success / partial / failed>
---

# 1. Headline numbers
<Fill every value from performance_local.json and performance_live.json, or the evaluation files. Write "not measured" with the reason when a figure is missing; never estimate one.>

| Measure | Local | Live | Target |
|---|---|---|---|
| Typical response time (p50, main page or health) | <ms> | <ms> | <for example under 300 ms> |
| Slow response time (p95) | <ms> | <ms> | <under 1,000 ms> |
| Answer time with the LLM (p50) | <s> | <s> | <under 5 s> |
| Concurrent users sustained | <n users at x req/s> | <n users, capped test> | <expected users> |
| First failing load step | <n users: p95 or errors> | <n users, or none up to the cap> | |
| Sleeps after | n/a | <48 h without visitors / never> | |
| Wake-up (cold start) time | n/a | <s, or not measured> | |
| Main model score | <metric = value on the test split> | | <target from the blueprint> |

> [!LAYMAN]
> <The numbers in one paragraph. Example: "On a normal visit a page answers in about a fifth of a second. A question that needs the AI takes about two seconds. The site served 25 people clicking at the same time without slowing down; at 50 it started to lag. If nobody visits for two days it goes to sleep, and the next visitor waits about 40 seconds while it wakes up.">

# 2. How it was measured
| Item | Value |
|---|---|
| Tool | `scripts/measure_performance.py` with `docs/pdf-source/performance.json` |
| When | <date and time, UTC, of each run> |
| From | <the machine the tests ran on; live figures include its internet round trip> |
| Server | <local: this PC; live: Space hardware or EC2 instance type and region> |
| Load test | <endpoint, steps, seconds per step, pass rule (p95 target, error budget)> |
| Not tested | <for example "LLM endpoints are never load tested: that spends provider quota"> |

> [!LAYMAN]
> p50 is the typical wait: half of the requests were faster. p95 is the slow end: 95 out of 100 requests were faster than this, so 1 in 20 users waited longer.

# 3. Response times (pings)
## 3.1 Local
<!-- include: performance_local.md -->

## 3.2 Live deployment
<Keep only when the app is deployed. The live run repeats the pings and a capped load test, and reads the sleep settings.>
<!-- include: performance_live.md -->

# 4. Load handling capacity
<What the load steps above mean for real use: how many people can use it at once, which part slows down first (CPU, the LLM provider's rate limit, the app's own rate limiter, memory), and what was seen at the first failing step. A single test machine shares one IP address, so per-IP limits in `guard.py` cap what one machine can measure on a public deployment; say so when 429s appear.>

| Bottleneck | Seen at | Evidence | Fix if more capacity is needed |
|---|---|---|---|
| <the app's per-IP rate limit> | <10 users> | <429s in the live step> | <raise the limit or add an access code> |

# 5. Sleep, cold start and availability
<For each environment: does it sleep, after how long, how long waking takes, what the visitor sees meanwhile, and what is always on.>

| Environment | Sleeps | After | Wake-up time | What a visitor sees | Keep awake option and cost |
|---|---|---|---|---|---|
| <HF Space, ZeroGPU> | <yes> | <from the runtime API> | <measured or not measured> | <"Space is building / starting"> | <upgrade hardware or set sleep time; cost> |
| <AWS EC2> | <no> | <-> | <boot about x s after a stop> | <-> | <always on while running; free tier hours> |
| <ZeroGPU GPU> | <the GPU is attached per request> | <-> | <first GPU call x s, then y s> | <a short queue at busy times> | <-> |

# 6. Models
## 6.1 LLM providers
<From the llm section of the measurements: latency and speed of every entry in the priority list, called directly so that each one is measured, not just the first. Add what happens on a limit (the fallback order in the Resources and Quotas document).>

## 6.2 Model quality
<For every trained or chosen model whose quality matters: the metrics from the evaluation run, on which split, with the dataset version. Use the metrics that fit the task: accuracy, precision, recall, F1 and the confusion matrix for classification; mAP and IoU for detection; RMSE, MAE and R² for regression; exact match, faithfulness or a judged score for RAG and LLM answers. A metric without its split and dataset is not reported.>

| Model | Task | Split and size | Metric | Value | Baseline or target |
|---|---|---|---|---|---|

> [!LAYMAN]
> <What the main score means in practice, for example: "Out of 100 damaged-car photos it has never seen, it named the damaged part correctly 87 times.">

## 6.3 Inference speed and size
| Model | Hardware | Load time | Time per request (p50) | Memory | File size |
|---|---|---|---|---|---|

# 7. Server resources
<CPU and memory of the app during the load test (psutil, local), container image size, start-up time from launch to the first healthy response.>

| Measure | Value | How measured |
|---|---|---|
| Start-up time | <s> | <launch to first 200 on /api/health> |

# 8. Findings and recommendations
| Finding | Effect | Recommendation | Cost |
|---|---|---|---|

# 9. Re-running the measurements
```
python scripts/measure_performance.py
python scripts/measure_performance.py --base-url <live URL> --environment live --allow-live-load
python scripts/build_pdf.py --only PERFORMANCE.md
```
