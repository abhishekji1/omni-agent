---
doc: Resources and Quotas
order: 2
title: <Project name>
subtitle: Every service, model, tool and account the project uses, and its limits
version: 0.1.0
date: <YYYY-MM-DD>
author: <Owner name>
status: <success / partial / failed>
---

# 1. At a glance
| Item | Value |
|---|---|
| Paid resources | <none, or the list with monthly cost> |
| Expected monthly cost | <$0 on free tiers, or an estimate with its basis> |
| Resources that keep running (and can cost money) | <Space, EC2 instance, ...; see section 7 to stop them> |
| Nearest limit | <the limit users or CI will hit first, for example "Groq: 1,000 requests a day"> |
| Quotas checked | <date and how: provider pages, API headers, CLI> |

> [!LAYMAN]
> <One sentence on what this document is for: "This is the list of everything the project borrows from outside services, and how much of each it is allowed to use before it has to wait or pay.">

# 2. Component map: what is used for what
| Component | Job | Service, model or tool | Why this one |
|---|---|---|---|
| <Web UI> | <shows the page, sends questions> | <Gradio 5.x on HF Spaces> | <free ZeroGPU hosting> |
| <Answer generation> | <writes the answer> | <LLM priority list, section 3> | <keys already available> |

# 3. LLMs and AI models
<For LLM apps: the priority list in order, as the router uses it. Names of keys only, never values.>

| Priority | Provider | Key name | Models in order | Used for |
|---|---|---|---|---|
| 1 | <Groq> | `LLM_1_Groq_API_KEY` | <model IDs> | <answers> |

## 3.1 Quotas and limits
| Provider or model | Plan | Limit | Resets | What the app does when it is reached | Source, date checked |
|---|---|---|---|---|---|
| <Groq, model> | <free> | <requests per minute / per day, tokens per minute / per day> | <rolling / 00:00 UTC> | <falls back to priority 2, back to 1 after the reset> | <URL, YYYY-MM-DD> |

<Current usage where it could be read (rate-limit headers, the router's /api/llm/status, a provider dashboard), with the time it was read. Write "not readable without the dashboard" otherwise. Never guess a number.>

# 4. Hosting, compute and storage
| Resource | Provider and plan | Created under (key name) | Quota or limit | Current use | Cost | Source, date checked |
|---|---|---|---|---|---|---|
| <HF Space owner/name> | <Hugging Face, ZeroGPU> | <`HF_TOKEN_1`> | <ZeroGPU minutes per day> | <running> | <free> | <URL, date> |
| <EC2 instance> | <AWS, t3.micro free tier> | <aws CLI profile> | <750 hours a month for 12 months> | <running since ...> | <$0 in free tier> | <URL, date> |

# 5. Development, CI and source control
| Resource | Used for | Quota or limit | Current use | Source, date checked |
|---|---|---|---|---|
| <GitHub repo owner/name> | <source, Actions CI> | <Actions minutes per month for private repos> | <minutes used, if readable> | <URL, date> |

# 6. Libraries and frameworks
| Package | Version | Licence | Used for |
|---|---|---|---|

# 7. Accounts, keys and where secrets live
<Names only. Values stay in the key file, the platform's secret store, or ACCESS.md for app logins.>

| Secret or key name | Service | Account it acts as | Stored in (local) | Stored in (deployed) |
|---|---|---|---|---|

# 8. Stop and tear down
<Commands to stop each resource that runs or bills, and to delete it for good. Deleting needs the owner's confirmation.>

```
<commands>
```

# 9. Notes on quota figures
Limits change without notice. Every figure above shows the date it was checked and the page it came from; a figure marked "unverified" could not be checked from this machine and should be confirmed on the provider's page before relying on it.
