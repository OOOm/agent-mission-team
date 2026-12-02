# Mission Team Operating Model

## Contents

- Team topology
- Authority and approvals
- Mission lifecycle
- Developer Sub-Agent rules
- Specialist lane (temporary hires)
- Agile routing
- Metrics

## Team topology

```text
Human Owner
  |
Owner-Agent
  |
Mission Team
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
| Review | Technical approach, test matrix, security, merge gate | Product tradeoffs |
| Parent Developer | Implementation decomposition and Sub-Agent integration | Unclear contract, blocked design, cross-team changes |
| Specialist (temporary hire) | One timeboxed narrow deliverable inside the hire brief | Everything else to the Owner-Agent |
| Sub-Agent | One narrow implementation task | All blockers and deviations to Parent Developer |

Owner-Agent may execute a merge or direct push only after Review approval, required CI, and post-merge conditions in the approved manifest, and a recorded DOC-SYNC matrix approved by Review.

## Mission lifecycle

1. **Intake** – capture the requirement and repository.
2. **Discover** – define users, value, MVP, non-goals, and alternatives.
3. **Authorize** – user approves scope, team manifest, locale, autonomy, and budgets.
4. **Shape** – Review writes the Implementation Packet and acceptance tests.
5. **Deliver** – Delivery implements; Parent Developer may delegate after approval.
6. **Verify** – Review checks patch, negative paths, CI evidence, and flaky tests.
7. **Integrate** – record DOC-SYNC, merge, and verify the target branch.
8. **Close** – summarize decisions, evidence, residual risk, and deferred work.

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

## Agile routing

| Path | Use | Required artifacts |
|---|---|---|
| Fast | docs, tests, no-behavior refactor | MR/PR + CI + one-line DOC-SYNC |
| Shaped | ordinary feature, bug, security fix | Decision + Implementation Packet |
| Discovery | unclear product or technical direction | time-boxed spike + Review synthesis |
| Governed | release, public repo, credentials, history | Human Owner approval |

A0 and Fast Lane still record one row; Shaped and Governed use the full matrix.

Keep WIP low: Ready <= 3, active Delivery <= 2, active Review <= 2 unless the approved manifest states otherwise.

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
