# {{TITLE}} — Delivery Contract

<!-- Paste as the GitHub/GitLab Issue body. The Issue is the primary memory. Do not start work before the user approves this text. -->

## Objective

{{OBJECTIVE}}

## Deliverable — Done when

{{ACCEPTANCE}}

## Scope

- Allowed paths:
{{ALLOWED_PATHS}}
- Forbidden paths and actions:
{{FORBIDDEN_PATHS}}
- Non-goals:
{{NON_GOALS}}

## Language and time

- User language: {{USER_LOCALE}} · Artifact language: {{ARTIFACT_LOCALE}}
- Code comments: {{CODE_COMMENT_LOCALE}} · Protocol tokens: {{PROTOCOL_TOKENS}}
- Timezone: {{TIMEZONE}} · Date format: {{DATE_FORMAT}}

## Autonomy, timebox, stop rules

- Autonomy: {{AUTONOMY}}
- Timebox: {{TIMEBOX_MINUTES}} minutes · Max attempts per Loop: {{MAX_ATTEMPTS}}
- Stop and ask only for: scope change; irreversible/public/credential action; timebox reached; the same acceptance check failed {{MAX_ATTEMPTS}} times.

## Loop plan

| # | Goal | Done when |
|---|---|---|
| 1 | | |

## Approval

- [ ] The user approved this contract (`approval.state: approved`, `approved_by` recorded).
- Memory: `memory.backend = github|gitlab`; `memory.issue` = this Issue number after it exists.

## Loop log (append as comments)

Each Loop comment: `[Loop N/M] start — goal — Done when — ETA` / checkpoints with facts / `[Loop N/M] PASS|FAIL — evidence — time — next`.
