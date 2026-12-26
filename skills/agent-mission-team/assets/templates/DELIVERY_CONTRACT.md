# Delivery Contract — {{MISSION_ID}}

> Show this page to the user **once**. Do not write code, open remote artifacts, or start Loop 1 until the user explicitly approves it.

## Deliverable

- Title: {{TITLE}}
- Objective: {{OBJECTIVE}}
- Done when: {{ACCEPTANCE}}

## Scope

- Allowed paths:
{{ALLOWED_PATHS}}
- Forbidden paths and actions:
{{FORBIDDEN_PATHS}}
- Non-goals:
{{NON_GOALS}}

## Language and time

- User language: {{USER_LOCALE}}
- Git artifact language: {{ARTIFACT_LOCALE}}
- Code comments: {{CODE_COMMENT_LOCALE}}
- Protocol tokens: {{PROTOCOL_TOKENS}}
- Timezone: {{TIMEZONE}} · Date format: {{DATE_FORMAT}}

## Autonomy and stop rules

- Autonomy: {{AUTONOMY}}
- Timebox: {{TIMEBOX_MINUTES}} minutes · Max attempts per Loop: {{MAX_ATTEMPTS}}
- Stop and ask only when: the work needs a scope change; an irreversible, public, or credential-touching action is needed; the timebox is reached; the same acceptance check has failed {{MAX_ATTEMPTS}} times.
- Any other uncertainty: choose the smallest safe change, record the assumption, and continue.

## Loop plan

| # | Goal | Done when |
|---|---|---|
| 1 | | |

## Approval

- [ ] The user approved this contract (write `approved_by` and `approval.state: approved` in `mission.json`).
