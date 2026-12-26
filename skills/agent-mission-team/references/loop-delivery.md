# Loop Delivery

A Mission may run for hours. The user must be able to tell, at any moment, **what is done, what is left, and roughly how long it will take** — without being asked to make decisions. Loop delivery is that contract.

## 1. What a Loop is

A Loop is the smallest delivery unit that can PASS or FAIL. It is **not a stage, not a role, and not a subagent**.

Every Loop has exactly:

- **one goal** — a testable outcome, not an activity;
- **one `Done when`** — a command, a test result, a file, or an evidence pointer that anyone can check;
- **a status** — `pending` → `active` → `PASS` | `FAIL`;
- **evidence** — the output or the pointer that proves the check;
- **attempts + time used** — so the user can judge pace.

Good Done-when values:

- `python3 -m pytest tests/test_retry.py -q exits 0 and the full suite still passes`
- `DELIVERY_CONTRACT.md approval.state == approved with approved_by set`
- `docs changed since main have a complete DOC-SYNC row (path:line or falsifiable reason)`

Bad Done-when values: "finish the feature", "look good", "write tests" (without a command), "investigate" (without an output or timebox).

A Loop may cross stages: one Loop can shape → implement → verify → evidence as long as its Done when is checkable. When one Loop closes, the next one starts **without asking the user**.

## 2. Loop plan

After the Delivery Contract is approved, before Loop 1:

1. Write the Loop list in `DELIVERY_CONTRACT.md` (or a Loop section of the Decision) and in `LOOP-LOG.md` (`assets/templates/LOOP_LOG.md`).
2. Each row: `Loop` · `goal` · `Done when` · `status` · `attempts` · `evidence` · `time`.
3. Typical order for a code change:
   - `L1 — reproduce: Done when the new failing test is red for the reported reason`
   - `L2 — fix: Done when the new test is green and the existing suite still passes`
   - `L3 — evidence and docs: Done when evidence is recorded and DOC-SYNC is complete`
4. The list may be shortened/added to if reality differs; record the change. Do not silently drop a Loop.
5. One plain sentence announces the plan: `Loop 计划：L1 … / L2 … / L3 …，共 3 个 Loop。`

## 3. Progress contract (broadcast, not a question)

Progress is a **notification**. The user does not have to reply to keep you going.

### Loop start

```text
[Loop 2/3] 修复重试竞态 — Done when: pytest tests/test_retry.py -q 通过且全量不回归 — 预计 10 分钟
```

### Checkpoint (every time something checkable changed)

```text
[Loop 2/3] 检查点：新测试已变绿 → 正在跑全量回归（还剩 1 个检查点，已用 4 分钟）
```

Rules:

- **Persist first, broadcast second.** On every Loop status change write `LOOP-LOG.md` (status / attempts / evidence / time) **before** sending the broadcast. Issue comments are a mirror; never leave `LOOP-LOG.md` stale. If a checkpoint is >5 minutes old, it is missing.
- One line, **facts only**: what was run, what it returned, what remains. No private reasoning.
- At least one update per checkable step and before any silent stretch longer than about five minutes or a handful of tool calls. If a single command runs long, say so before it starts.
- Do not announce a checkpoint you did not verify.

### Loop end

```text
[Loop 2/3] PASS — 证据：tests/test_retry.py::test_retry_waits（pytest 输出见 EVIDENCE-001）— 用时 8 分钟 — 下一个：Loop 3/3 证据与 DOC-SYNC
```

or

```text
[Loop 2/3] FAIL（第 2/2 次）— 失败：… — 已停下：可换方案 A（预计 5 分钟）/ B（预计 10 分钟），等你选
```

## 4. ETA and timebox

- Give an **estimate or range**, never fake precision. First estimate comes from the plan; afterwards derive it from the Loops actually completed.
- State elapsed time as well; the user can then compare.
- `execution.timebox_minutes` in the manifest is the hard stop. When it is reached, **stop immediately** and report:
  1. what is done (with evidence),
  2. where it is blocked,
  3. concrete next options with rough cost.
- A Loop that exceeds its expected pace is not a reason to fine-tune your prose; it is a reason to say so and, if needed, stop.

## 5. PASS, FAIL, retry

- A Loop is `PASS` only when its Done when has actually been checked and the evidence recorded.
- `FAIL` → try again, at most `execution.max_attempts` total attempts for the same Done when. Do not count a typo fix as a new attempt.
- After the last failed attempt: **stop**. Do not keep grinding. Return done / blocked at / options.
- Never claim done while a Loop is FAIL or pending. Never edit a FAIL away: keep it in the row with the reason and what changed.

## 6. When to stop and ask

Only these cases justify interrupting the user:

1. **Scope change** — the work needs a path, file, or outcome outside the approved contract.
2. **Irreversible / public / credential-touching action** — release, force push, history rewrite, external posting, secrets.
3. **Timebox reached**.
4. **The same acceptance check has failed `max_attempts` times**.
5. A question whose two answers have **materially different cost or scope** and cannot be resolved by choosing the smallest safe default.

Everything else: pick the smallest safe option, record the assumption in the Decision, and keep going. Do not ask "shall I continue?" — continuing is the default until the contract changes, a gate blocks you, or the Mission is done.

When you do ask, ask **once**, with: the decision needed, the options and their costs, and what you will do if there is no reply (only safe defaults).

## 7. Delegation Gate (subagents are the exception)

Before opening a subagent, all three must be true:

1. **Context isolation** — the work is better done in a separate context: a large read-only exploration whose details would pollute the main context; an independent implementation stream; or a fresh-context reviewer for A2/A3 or a large diff.
2. **Independent and checkable** — one goal, one `done_when`, disjoint files/state, no need for your private context.
3. **Net time saved** — saved wall-clock clearly exceeds spawn + handoff + integration cost.

Allowed purposes and their output contract:

| purpose | may write | returns |
|---|---|---|
| `explore` | no | summary + `path:line` pointers |
| `implement` | only its declared paths | changed files, commands run, evidence |
| `review` | no | verdict + evidence pointers |

Hard limits: default **zero**; depth ≤ 1 (never recursive); never approvals, merges, pushes, or remote PR/MR; never widen scope; main Agent integrates, runs the final checks, and owns the result. Record the delegation in `execution.delegations[]` (`id`, `purpose`, `done_when`, optional `paths`).

Do not spawn a subagent because the work "looks like" several roles, because the Mission says "team", or because it might be faster. A role name is not a reason.

## 8. Completion

The Mission is complete only when:

- every Loop is `PASS` with evidence recorded in `LOOP-LOG.md` and the Evidence file;
- the acceptance commands and required CI passed on the integrated branch;
- the DOC-SYNC matrix is recorded for changed reader-facing docs;
- the evidence lists residual risk and any scope deviation;
- `python3 skills/agent-mission-team/scripts/check_delivery.py missions/<id>/mission.json` exits 0 and its output is recorded. A non-zero exit blocks closing.

Then deliver: what changed, the evidence, residual risk, and the next useful step. Do not re-ask for approval of something already approved. After Loop 4, stop with next candidates unless the user already named the next item; if an approved queue exists, say the next item once and continue.

## 9. Anti-patterns

- Reporting a long internal plan at the start and going silent.
- Turning progress into a question ("I've done X; shall I do Y?").
- Counting re-reads of your own output as progress.
- Inventing an ETA or promising a precise finish time.
- Making "Done when" a feeling instead of a checkable result.
- Delegating to subagents because they exist.
- Marking a Loop PASS without running its check.
- Writing the Issue comment but leaving `LOOP-LOG.md` stale.
