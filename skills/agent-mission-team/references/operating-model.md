# Mission Team Operating Model

> **v0.8 default is solo.** This file documents the legacy `execution.mode: team` model. The default single-agent Loop workflow is in `../SKILL.md` and `loop-delivery.md`.

## Contents

- Team topology
- Authority and approvals
- Mission lifecycle
- Developer Sub-Agent rules
- Specialist lane (temporary hires)
- Flow Steward rules (resident)
- Agile routing
- Metrics

## Team topology

```text
Human Owner
  |
Owner-Agent
  |
Mission Team
  |-- Steward (resident, read-only, reports to Owner-Agent)
  |-- Discovery lane
  |-- Review lane
  |-- Delivery lane
  |     |
  |   Parent Developer
  |     `-- Developer Sub-Agents (0..N, one level)
  `-- Specialist lane (0..N temporary hires, one level)
        `-- report_to: owner-agent
```

One requirement maps to one Mission. The Mission Team may be implemented by separate agents or by sequential roles in one agent.

## Authority and approvals

| Actor | Owns | Must escalate |
|---|---|---|
| Human Owner | Product scope, releases, credentials, history, irreversible actions | Nothing above human authority |
| Owner-Agent | Mission scope enforcement, routing, staffing, batch state | Product changes, new agents, manifest changes, hiring outside the approved `hiring_policy` |
| Flow Steward | Dedup verdict at Intake, WIP and one-writer guard, stall escalation, close-out flow review | Scope, staffing, approvals, merges, and product tradeoffs (all to the Owner-Agent) |
| Review | Technical approach, test matrix, security, merge gate | Product tradeoffs |
| Parent Developer | Implementation decomposition and Sub-Agent integration | Unclear contract, blocked design, cross-team changes |
| Specialist (temporary hire) | One timeboxed narrow deliverable inside the hire brief | Everything else to the Owner-Agent |
| Sub-Agent | One narrow implementation task | All blockers and deviations to Parent Developer |

Owner-Agent may execute a merge or direct push only after Review approval, required CI, and post-merge conditions in the approved manifest, and a recorded DOC-SYNC matrix approved by Review.

## Mission lifecycle

1. **Intake** – capture the requirement and repository; the Steward checks whether the work already exists before a Mission is opened.
2. **Discover** – define users, value, MVP, non-goals, and alternatives.
3. **Authorize** – user approves scope, team manifest, locale, autonomy, and budgets.
4. **Shape** – Review writes the Implementation Packet and acceptance tests.
5. **Deliver** – Delivery implements; Parent Developer may delegate after approval.
6. **Verify** – Review checks patch, negative paths, CI evidence, and flaky tests.
7. **Integrate** – record DOC-SYNC, merge, and verify the target branch.
8. **Close** – summarize decisions, evidence, residual risk, and deferred work; the Steward returns a FLOW-REVIEW and proposes the WORK-INDEX row, and the Owner-Agent records them.

## Developer Sub-Agent rules

These rules cover Developer Sub-Agents only; specialists follow the Specialist lane below.

- Create Sub-Agents only after the implementation packet is fixed.
- Default maximum recursion depth is one.
- Each Sub-Agent gets an isolated worktree or private branch.
- No two Sub-Agents primarily edit the same file or state model.
- Sub-Agents send `ACK`, `BLOCKED`, `RESULT`, and `EVIDENCE` to the Parent Developer.
- Parent Developer integrates outputs, resolves conflicts, runs final tests, and owns the public MR/PR.
- Sub-Agent work is not externally complete until the Parent Developer verifies it.

## Specialist lane (temporary hires)

A specialist is a temporary, timeboxed hire declared in `hires[]`. It is not a Sub-Agent: it lives in its own namespace, reports to the Owner-Agent, and disappears when the hire closes. The field-level contract is in `mission-reference.md`.

- **When to hire.** First ask whether an existing lane covers the work. A small task is not a hire. Hire when the Mission needs a narrow, genuine cross-discipline contribution (UI refresh, architecture ADR, DB migration plan) that no current role owns.
- **Authority.** Inside an approved `hiring_policy` the Owner-Agent hires autonomously. Exceeding a quota, hiring a role outside `roles_allowed`, writing outside `write_allowlist`, or exceeding the timebox is an Owner escalation, never a runtime exception: the policy is re-approved, there is no switch to flip.
- **Reporting.** `hiring_policy.report_to` is always `owner-agent`. A specialist does not report to the Parent Developer, to Review, to another specialist, or to the user. The side-by-side comparison with a Developer Sub-Agent is in `mission-reference.md`.
- **Permission model.** Read-only by default. Write is limited to paths covered by `write_allowlist` and declared in the brief; `architect` and `dba` are read-only roles by default. `hires[].write` is a declaration, not a grant: real permissions come from `autonomy`, `scope.allowed_paths`, and the host sandbox. Specialists never push, merge, or open a remote MR/PR and never hold production credentials.
- **Dismissal and delivery.** Close a hire with `status: delivered` plus `evidence`, or `status: dismissed` plus `dismissed_at` and a handover note (who receives what remains, and where the evidence is). Statuses are terminal and hire IDs are never reused.
- **Timebox.** A hire that runs past `hiring_policy.default_timebox_hours` needs an Owner-Agent exception recorded as a DECISION; the manifest has no field for it.

## Flow Steward rules (resident)

The Steward is the only role whose job is the shape of the work rather than its content. It is resident in every Mission: one logical role, not a temporary hire and not a Developer Sub-Agent. It has no entry in `hires[]`, does not consume the subagent recursion budget, and reports only to the Owner-Agent.

- **Intake dedup.** Before a Mission leaves `draft`, the Steward returns a DEDUP-CHECK with one verdict: `new`, `reuse`, `extend`, `merge`, or `drop`. The record is `flow.dedup_check`; a declared Steward without it blocks leaving draft. `reuse` means the requirement is already served and no Mission should open.
- **Delivery profile.** Before the dedup check the Steward reads the repository's `DELIVERY-PROFILE.md`: six facts about triggers, run cost, required checks, how a change lands, how it ships, and whether docs pay the full cost. If it is missing the Steward reports it and the Owner-Agent records it from `assets/templates/DELIVERY_PROFILE.md`; unknown facts are marked `unverified`. It is repository state, not a manifest field, and it is updated in the same change that alters triggers, checks, or the release path.
- **Flow guard.** During the Mission the Steward names the single primary writer per file or state model, keeps WIP inside the approved limits, and sends excess work back to the backlog instead of opening a parallel lane. It also batches review requests: fixes accumulate on the branch and the change request opens once, because every push to an open MR/PR re-runs its pipeline.
- **Stall handling.** A stalled lane or a growing task gets a concrete choice: continue with a named unblock, split, cut scope, or merge. "Please hurry" is not a Steward output.
- **Close-out.** The Steward returns a FLOW-REVIEW for the Owner-Agent to record, with checkable counts (rework rounds, duplicates caught with pointers, stalls and resolutions, reusable output) and at most one process change. It never reports hours or percentages saved: there is no reliable time source.
- **Read-only.** The Steward does not write any files, does not fill DOC-SYNC rows, does not approve a DECISION, VERIFY-PLAN, Implementation Packet, or merge, and does not spawn or hire. `merge` and `drop` verdicts are Owner decisions; the Steward supplies the options and the cost of each.
- **Fast Lane.** For an A0 or Fast Lane change the dedup verdict is one line inside the Decision, not a separate form.

## Agile routing

| Path | Use | Required artifacts |
|---|---|---|
| Fast | docs, tests, no-behavior refactor | MR/PR + CI + one-line DOC-SYNC |
| Shaped | ordinary feature, bug, security fix | Decision + Implementation Packet |
| Discovery | unclear product or technical direction | time-boxed spike + Review synthesis |
| Governed | release, public repo, credentials, history | Human Owner approval |

A0 and Fast Lane still record one row; Shaped and Governed use the full matrix.

Keep WIP low: Ready <= 3, active Delivery <= 2, active Review <= 2 unless the approved manifest states otherwise. The Steward enforces these limits and returns excess work to the backlog.

## Metrics

- Ready to first MR/PR time
- first-pass review rate
- rework caused by unclear specifications
- review queue and cycle time
- post-merge regression failures
- flaky tests and escaped defects
- approved decisions actually delivered
- owner approvals per Mission
- hires per Mission
- write-boundary violations (target 0)
- timebox hit, or escalated on time
- doc-impact rows missed at merge review (target 0)
- CI runs per Mission (change request + main merge); the target is one per stage, not zero
- duplicate work caught before implementation
- existing artifacts reused instead of re-derived
- rework rounds per Mission and their stated causes
- stalls and the decision that ended each one
- WORK-INDEX rows missing at Intake (target 0)
