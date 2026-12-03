# FLOW-REVIEW {{FLOW_REVIEW_ID}}

```text
[ROLE=STEWARD][AGENT={{STEWARD}}][TYPE=FLOW-REVIEW]
Mission: {{MISSION_ID}}
Status at close:
Dedup check: <path> (Verdict: ...)
Rework rounds:
Duplicates caught:
Stalls:
Handoffs:
CI runs (MR/PR / main): expected <profile> / actual
Process change: none | DECISION-00x
```

## Duplicates caught

| What would have been duplicated | Existing artifact | Where it was stopped |
|---|---|---|

## Stalls and actions

| Stall (lane / task) | Choice offered (continue / split / cut / merge) | Owner decision |
|---|---|---|

## Reusable output

| Artifact | Location | Next Mission should reuse it instead of |
|---|---|---|

## Carry-over and stop-doing

- Deferred:
- Dropped (and why):

## Process change (at most one)

```text
DECISION-00x:
Change:
Effective from:
```

Rules: CI runs are compared with the repository's DELIVERY-PROFILE, counted per stage; one change-request run plus one main run is the target. Do not re-run a pipeline just to "check again". Count only what is checkable (rounds, pointers, decisions); never write "saved N hours" or "N% faster" — there is no reliable time source. At most one process change per Mission; more than one is a sign the Mission should have been split. A duplicate that reached implementation is a defect and must name the Mission or commit that should have been reused.
