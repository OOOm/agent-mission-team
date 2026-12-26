# Stage Checklists (v0.8)

Use these with one main Agent in one context. They are not agent-role definitions.

## Intake

- Read `<repo>/DELIVERY-PROFILE.md`, `<repo>/missions/WORK-INDEX.md`, branch, dirty files, CI trigger and merge path.
- Write a one-line dedup verdict (`reuse` / `extend` / `new`) with a pointer. If the profile is missing, record it from the template and mark unknown facts `unverified`.
- Write the Delivery Contract draft: deliverable and checkable Done when, allowed/forbidden paths, non-goals, acceptance commands, language, autonomy, `timebox_minutes`, `max_attempts`, stop-and-ask conditions.

## Authorize

- Show the contract once, in the user's language.
- Wait for explicit approval; record `approval.state: approved`, `approved_by`. Do not implement before it.
- One approval covers scope, language, execution policy and timebox.

## Shape

- Turn acceptance into Loops with a checkable `Done when` each; put them in `LOOP-LOG.md`.
- Name what would require a contract change. Pick the smallest safe default for anything routine — do not ask.
- For A2/A3 or a large diff, plan one optional read-only fresh-context review after the diff exists (`purpose: review`).

## Deliver

- One primary writer per file. Stay inside `allowed_paths`, never touch `forbidden_paths`.
- Record assumptions in the Decision; make the smallest safe change.
- Broadcast Loop start, each checkable checkpoint, and Loop end with facts only. Progress needs no reply.
- If something blocks a Loop, try at most `max_attempts` total attempts and then stop to report.

## Verify

- Run the acceptance commands; run required CI. Evidence goes in the Evidence file and the Loop row.
- Re-derive the DOC-SYNC matrix from the diff whenever reader-facing docs changed; a missing row or unfalsifiable reason blocks the merge.
- List residual risk and any scope deviation.

## Close

- All Loops PASS with evidence, acceptance commands and required CI green on the integrated branch.
- Record WORK-INDEX row; report what changed, evidence, residual risk, next useful step.
- On stop conditions/timebox: say done / blocked at / options. Never claim incomplete work as done.

## Optional fresh-context reviewer prompt (purpose: review, read-only)

```text
You did not implement this change. Read the approved Delivery Contract, the diff, the acceptance commands and their actual output, and DOC-SYNC.
Try to falsify the claim that the Mission is done: changed paths vs allowed/forbidden scope, commands actually ran, negative paths, security, residual risk, DOC-SYNC rows.
Reply APPROVE, REVISE, or REJECT with evidence pointers. Do not edit files and do not speak for the human Owner.
```

## Legacy team prompts

Only for `execution.mode: team`. They are in git history at `a493bbd:skills/agent-mission-team/references/agent-prompts.md`; do not use them for a default solo Mission.
