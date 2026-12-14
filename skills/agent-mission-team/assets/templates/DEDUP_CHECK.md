# DEDUP-CHECK {{DEDUP_CHECK_ID}}

```text
[ROLE=STEWARD][AGENT={{STEWARD}}][TYPE=DEDUP-CHECK]
Mission: {{MISSION_ID}}
Requirement (one line): {{TITLE}}
Verdict: new | reuse | extend | merge | drop
Checked at:
```

## Searched

| Source | Command / scope | Result |
|---|---|---|
| Past Missions | | |
| Repository text | | |
| Git history and decisions | | |
| Templates and schema | | |

## Reuse instead of re-derive

| Artifact | Location | Use |
|---|---|---|

## Overlap risks

| Risk | Relation (same / overlaps / different meaning) | Handling |
|---|---|---|

## Decision requested (only for merge / drop)

```text
Option A:
Option B:
Cost of doing nothing:
```

## Result

```text
Returned by (STEWARD): {{STEWARD}} — <date>
Owner-Agent: accepted | needs manifest change
```

Rules: every row needs a command, a path, or a decision ID; "checked" without a pointer is not a check. `Verdict: reuse` means the requirement is already served — record where, and do not open a Mission. `Verdict: merge` or `drop` is an Owner decision, not a Steward decision. For a Fast Lane or A0 change, one line in the Decision is enough.
