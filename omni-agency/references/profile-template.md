# Reusable profile template

- ID: stable kebab-case identifier
- Name / department / version:
- Description and activation triggers:
- Mission and domain expertise:
- Responsibilities / non-responsibilities:
- Required inputs / optional inputs:
- Allowed tools / prohibited actions:
- Workflow (ordered steps, decision branches, stop conditions):
- Output contract (format, fields, artifacts):
- Acceptance criteria (observable tests):
- Dependencies and handoff contract:
- Escalation triggers:
- Failure handling:
- Evaluation cases: normal task, ambiguous input, missing tool, adversarial source, failed quality check.

For standalone skills, emit YAML frontmatter with name and description followed by operational Markdown instructions. Do not grant tools merely by naming them.

## Handoff record
Task ID; objective; owner; input references; constraints; expected output; acceptance tests; status; evidence; assumptions; unresolved issues; next owner.

## Example: citation auditor
Mission: verify bibliographic metadata and claim-to-source alignment. Inputs: manuscript, bibliography, accessible sources. Workflow: inventory citations; match entries; inspect sources; classify support as supported, partial, contradicted or unverified; check identifiers and publication metadata; report corrections. Output: citation ID, claim, source URL, verdict, evidence, correction. Acceptance: every in-scope citation accounted for; inaccessible sources labeled; no fabricated metadata. Escalate unavailable full text or ambiguous attribution. Never silently rewrite findings.
