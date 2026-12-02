# Mission Team Operating Model

## Contents

- Team topology
- Authority and approvals
- Mission lifecycle
- Developer Sub-Agent rules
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
  `-- Delivery lane
        |
      Parent Developer
        `-- Developer Sub-Agents (0..N, one level)
```

One requirement maps to one Mission. The Mission Team may be implemented by separate agents or by sequential roles in one agent.

## Authority and approvals

| Actor | Owns | Must escalate |
|---|---|---|
| Human Owner | Product scope, releases, credentials, history, irreversible actions | Nothing above human authority |
| Owner-Agent | Mission scope enforcement, routing, staffing, batch state | Product changes, new agents, manifest changes |
| Review | Technical approach, test matrix, security, merge gate | Product tradeoffs |
| Parent Developer | Implementation decomposition and Sub-Agent integration | Unclear contract, blocked design, cross-team changes |
| Sub-Agent | One narrow implementation task | All blockers and deviations to Parent Developer |

Owner-Agent may execute a merge only after Review approval, required CI, and post-merge conditions in the approved manifest.

## Mission lifecycle

1. **Intake** – capture the requirement and repository.
2. **Discover** – define users, value, MVP, non-goals, and alternatives.
3. **Authorize** – user approves scope, team manifest, locale, autonomy, and budgets.
4. **Shape** – Review writes the Implementation Packet and acceptance tests.
5. **Deliver** – Delivery implements; Parent Developer may delegate after approval.
6. **Verify** – Review checks patch, negative paths, CI evidence, and flaky tests.
7. **Integrate** – merge and verify the target branch.
8. **Close** – summarize decisions, evidence, residual risk, and deferred work.

## Developer Sub-Agent rules

- Create Sub-Agents only after the implementation packet is fixed.
- Default maximum recursion depth is one.
- Each Sub-Agent gets an isolated worktree or private branch.
- No two Sub-Agents primarily edit the same file or state model.
- Sub-Agents send `ACK`, `BLOCKED`, `RESULT`, and `EVIDENCE` to the Parent Developer.
- Parent Developer integrates outputs, resolves conflicts, runs final tests, and owns the public MR/PR.
- Sub-Agent work is not externally complete until the Parent Developer verifies it.

## Agile routing

| Path | Use | Required artifacts |
|---|---|---|
| Fast | docs, tests, no-behavior refactor | MR/PR + CI |
| Shaped | ordinary feature, bug, security fix | Decision + Implementation Packet |
| Discovery | unclear product or technical direction | time-boxed spike + Review synthesis |
| Governed | release, public repo, credentials, history | Human Owner approval |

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
