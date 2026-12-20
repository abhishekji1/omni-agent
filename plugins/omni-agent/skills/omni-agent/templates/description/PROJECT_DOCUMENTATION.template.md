---
title: <Title>
subtitle: Project documentation - <what it does, in a few words> (v<x.y.z>)
version: <same as docs/DOCUMENTATION.md>
date: <YYYY-MM-DD>
author: <owner's name>
header: Project Documentation
---

<Source code: <GitHub URL> (<public or private>, <licence>). Live demo: <permanent live URL>. A formal report of the project, for reviewers, employers and supervisors. Developer setup lives in docs/DOCUMENTATION.md, not here.>

> [!NOTE] Scope statement
> <What the output is and is not: indicative estimates, a demo, not a certified tool. One or two sentences.>

# 1. Summary
| Item | Value |
|---|---|
| Purpose | <one line> |
| Input / output | <...> |
| Models or methods | <exact names> |
| Headline result | <metric, value, split> |
| Deployment | <host, hardware, URL> |
| Version | <x.y.z, tag date> |
| Repository | <URL, licence> |

# 2. Problem statement and objectives
## 2.1 Problem
## 2.2 Objectives for v<x>
<Numbered, each measurable, each marked met or not met with evidence.>
## 2.3 Out of scope for v<x>

# 3. System architecture
![<Title> architecture](architecture.png)

## 3.1 Components
| Module | Responsibility | Key technology |
|---|---|---|
| <file> | <what it does> | <library, model> |

## 3.2 Request flow
1. <step>
2. <step>

# 4. End-to-end development process
<One sub-heading per phase that really happened, with dates where known, what was done, the decision taken and its evidence. Take it from LEDGER.md, git log, the CHANGELOG and the Failure Report.>
## Phase 1: Requirements and research
## Phase 2: Data acquisition and licensing
## Phase 3: Prototype and experiments
## Phase 4: Model training or core method
## Phase 5: Application development
## Phase 6: Testing and review
## Phase 7: Deployment and CI/CD
## Phase 8: Verification and release

# 5. Evaluation results
<Every figure from a metrics file or the Performance Metrics PDF, with its split and dataset version. Tables per model; a short interpretation that says what the numbers do not show.>
## 5.1 <Model or component> (<split: n items>)
## 5.2 Interpretation

# 6. Key design decisions
| Decision | Chosen | Rejected | Why |
|---|---|---|---|
| <...> | <...> | <...> | <evidence> |

# 7. Privacy, security and licensing
<What is stored and what is not, abuse limits, how secrets are kept, dataset and model licences, the project licence.>

# 8. Limitations
# 9. Future work (v<next>)
# 10. Repository status (as of <date>)
<Version and tag, CI state, live URLs and whether they answered on this date, open issues.>

# Appendix A. Technology stack
| Layer | Technology | Version |
|---|---|---|

# Appendix B. Reproduction
```
<commands to clone, install, evaluate and run, copy-paste ready>
```

# Appendix C. Glossary
| Term | Meaning |
|---|---|
