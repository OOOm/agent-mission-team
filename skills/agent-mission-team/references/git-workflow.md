# Git Workflow

## Provider mapping

| Capability | GitLab | GitHub |
|---|---|---|
| Issue | Issue | Issue |
| Change request | Merge Request | Pull Request |
| Team status | Scoped labels | Labels |
| Mission hierarchy | Epic / Issues | Issue / Sub-issues / Projects |
| CI | GitLab CI/CD | GitHub Actions |
| Ownership | CODEOWNERS | CODEOWNERS |
| Protection | Protected Branches | Rulesets |
| Merge queue | Merge Trains | Merge Queue |
| Release | Releases | Releases |

## Object model

One object answers one question. When a single object carries two responsibilities, every audit has to guess, and guessing is exactly why actions become untraceable.

| Concept | Carrier | Authority | Must never carry |
|---|---|---|---|
| Mission | Epic issue plus sub-issues | Scope and acceptance | Status (status lives in the Project) |
| Status | Project `Status` field | The only source of truth for progress | Classification (classification lives in labels) |
| Delivery batch | Milestone | The delivery boundary | The identity of one Mission |
| Classification | Labels, five axes | Search and grouping | Status or progress |
| Decision record | Issue comment (`[TYPE=DECISION]`), optionally a Discussion | The answer to "why this option" | Code evidence |
| Delivery evidence | Pull request | The answer to "what was done and what was verified" | Decision rationale |

**The audit record is the issue comment plus the pull request.** A Mission workspace may be versioned with the repository or kept local; either way, anything that settles an audit conclusion - commit SHAs, CI links, review verdicts, the verbatim approval of a decision - must be copied into a comment or the pull request. Evidence that an auditor cannot fetch is invisible.

### GitHub and GitLab mapping

| Capability | GitHub | GitLab | Notes |
|---|---|---|---|
| Mission hierarchy | Epic issue plus sub-issues | Epic (Premium and above), or a parent issue plus child issues | See downgrade paths below |
| Task | Sub-issue created from `task.yml` | Child issue created from `task.yml` | |
| Status | Project (v2) single-select `Status` | `status::*` issue labels, or board lists | |
| Delivery batch | Milestone | Milestone | Same semantics |
| Classification | Labels (`type/x`) | Scoped labels (`type::x`) | `/` on GitHub, `::` on GitLab |
| Decision record | Issue comment plus optional Discussions | Issue comment plus threads | The issue comment is always the record |
| Delivery evidence | Pull request | Merge request | |
| Audit view | Project views plus issue search | Boards plus issue search | |
| CI | GitHub Actions | GitLab CI/CD | |
| Permissions | Rulesets and CODEOWNERS | Protected branches and CODEOWNERS | |

### Downgrade paths

- GitHub sub-issues unavailable (forks, older plans, cross-repository work): establish the parent/child relation with a task list in the issue body (`- [ ] #123`). Both forms are readable through the API, but a task list does not appear in the sub-issue panel.
- GitLab without Epics (Free): a parent issue plus child issues under one shared Milestone; mark the Mission with the `type::mission` prefix or a `[MISSION=<id>]` comment header.
- No Project available (organization policy can disable Projects even on paid plans): fall back to `status/*` labels on the issue. The Mission issue must then declare, in its own body, that this repository carries status in labels. Without that declaration the audit rules about status do not apply and must not be assumed.

## Branching

Use one branch per Issue unless the approved manifest says otherwise:

```text
mission/<mission-id>/<issue>-<slug>
```

Developer Sub-Agents use isolated worktrees or private branches. The Parent Developer owns the branch that becomes the external MR/PR.

## Comment protocol

```text
[MISSION=<id>][TEAM=<team>][TYPE=<type>][AGENT=<id>]
```

Types: `ASSIGN`, `ACK`, `PRODUCT-BRIEF`, `DEDUP-CHECK`, `PACKET-READY`, `DECISION`, `VERIFY-PLAN`, `BLOCKED`, `IMPLEMENTATION`, `RESULT`, `EVIDENCE`, `MISSION-EVIDENCE`, `REVIEW`, `OWNER-APPROVAL`, `MERGE`, `DOC-SYNC`, `FLOW-REVIEW`, `DONE`. Use the same hyphenated spellings in templates, comments, and labels.

The type vocabulary is closed for the duration of a Mission. `AGENT=` always names one actor; `team`, `we`, and `everyone` are not actors. Mission-level events omit the task reference; task-level events carry the issue number or the task ID.

## Required links

Every implementation should link:

- Mission issue
- Issue being solved
- Decision ID
- Implementation Packet
- MR/PR
- CI evidence
- DOC-SYNC record (matrix or MR/PR summary)
- Decision Brief (for every decision that shaped the change)
- `MISSION-EVIDENCE` comment (required before the Mission issue is closed)

## Merge conditions

- scope matches the Mission;
- dedup check recorded when the Mission declares a Steward (`flow.dedup_check`); the gate itself fires when the Mission leaves `draft` — the single definition is in `operating-model.md`;
- Review approved;
- required checks passed;
- no unresolved blocking comment;
- approval envelope permits merge;
- DOC-SYNC recorded (for direct pushes, the change set counts as the MR/PR), and every matrix row has a link or a falsifiable reason;
- post-merge verification command is defined.
- every row of the Audit checklist that applies to the change passes;
- No Mission Issue is closed before a MISSION-EVIDENCE comment is posted.

After merge, verify the integrated target branch. Do not infer success from PR checks alone.

## Batching and CI budget

A pipeline run is a cost, and the unit that pays it is the change request. Design the sequence, not just the change:

- Pushing to an open MR/PR re-runs its pipeline. `concurrency` cancels a stale run; it does not stop a new run from starting.
- Accumulate commits on the branch before the review request. If the pipeline triggers on every branch push, fix the trigger first (main-only, or path-filtered); otherwise the branch is the cheap place to iterate.
- Open the MR/PR once, after the lane's own checks pass and the review findings are folded in. The MR/PR is a review request, not a status board.
- Merge once. Do not push follow-up fixes to `main` after the merge; fold them into the MR/PR before it merges, or open a new Mission.
- When the full pipeline is expensive, split it by path (docs job / code job) so a docs-only change does not pay the code cost.
- Record `CI runs (MR/PR / main)` in the FLOW-REVIEW. The target is one run per stage, not zero runs.

This is the Steward's flow guard: five runs for one docs change is a process defect, not a tooling defect.

## Mission state machine

Seven states, in order:

`Triage → Discovery → Ready → In Progress → Review → Verify → Done`

Only the Owner-Agent writes Status. Every other lane advances it by producing an artifact.

| State | Entry condition | Who advances | Artifact or comment required | Stale signal (suggested) |
|---|---|---|---|---|
| `Triage` | The issue is created, normally from a template | Owner-Agent | `[TYPE=ACK]`: classify as Mission, Task, duplicate, or decline, and name the next state | no comment for more than 3 days |
| `Discovery` | Classified as a Mission; Discovery takes it | Owner-Agent, based on Discovery output | `[TYPE=PRODUCT-BRIEF]`: users, value, MVP, non-goals, rejected alternatives | no comment for more than 7 days |
| `Ready` | Manifest approved, a `DECISION` is ACCEPT, the VERIFY-PLAN is APPROVE with `May implementation start: yes`, and (when a Steward is declared) `flow.dedup_check` is recorded | Owner-Agent, based on the Review VERIFY-PLAN | `[TYPE=PACKET-READY]`: Packet link, Decision IDs, acceptance commands | no ASSIGN for more than 7 days |
| `In Progress` | An `[TYPE=ASSIGN]` names one agent and the branch exists | Owner-Agent, based on the first `[TYPE=IMPLEMENTATION]` | `[TYPE=IMPLEMENTATION]`: branch name, first commit, planned files | no comment for more than 5 days |
| `Review` | The pull request is open and `[TYPE=RESULT]` is posted | Owner-Agent, based on the pull request opening | `[TYPE=RESULT]` plus a PR link, self-check commands, and exit codes | no REVIEW for more than 3 days |
| `Verify` | Review returns `APPROVE` | Owner-Agent, based on the review verdict | `[TYPE=REVIEW]` (APPROVE, REVISE, or REJECT) plus a CI link | no merge for more than 2 days |
| `Done` | Merged, post-merge regression passed, and `MISSION-EVIDENCE` is posted | Owner-Agent, based on evidence completeness | `[TYPE=MISSION-EVIDENCE]` (see Audit model) | none |

Rollback edges:

- `Review → In Progress` when Review returns REVISE.
- `Verify → In Progress` when the post-merge regression fails.
- `Done →` is not permitted. A problem discovered after `Done` opens a new issue that references the original Mission; history is not rewritten.

Blocked is a condition, not a state: keep the current Status and post a BLOCKED event. The event states what is blocking, who can unblock it, and when it will be checked again. When the blocker is a pending human decision, also apply `decision/needed` and open a Decision Brief. The stale view lists "In Progress for more than 5 days with BLOCKED as the last comment" as its own bucket.

### States and the eight-stage lifecycle

The eight-stage lifecycle in `operating-model.md` and the seven-state board are not synonyms. The lifecycle is process narrative; the state machine is a board field. Do not make the counts match: 8 is not 7, and no check may require them to agree.

| Lifecycle stage | Board state | Note |
|---|---|---|
| 1 Intake | `Triage` | |
| 2 Discover | `Discovery` | |
| 3 Authorize | `Ready` (first half) | Approval happens before the move into Ready |
| 4 Shape | `Ready` (second half) | Packet and VERIFY-PLAN finish before Ready |
| 5 Deliver | `In Progress` | |
| 6 Verify | `Review` plus `Verify` (first half) | |
| 7 Integrate | `Verify` (second half) | Merge, DOC-SYNC, post-merge regression |
| 8 Close | `Done` | |

## Definition of Ready

The gate into `Ready`:

1. The manifest is approved. The user must confirm the team configuration and locale for every Mission; autonomy then sets what further review is required (A0: CI + Review; A1: Review; A2: Review + CI + Owner-Agent scope check; A3: per-action Human Owner approval).
2. At least one `DECISION` record is `ACCEPT` and states the rejected alternatives.
3. The `VERIFY-PLAN` says `Result: APPROVE` and `May implementation start: yes`.
4. Every acceptance item in the Packet is executable: command, expected output, usable environment.
5. `allowed_paths` and `forbidden_paths` are filled and contain no "to be decided" entry.
6. The target Milestone is named and the reviewer (REV id) is assigned.
7. No `decision/needed` label is open.

## Definition of Done

The gate for `Done`:

1. The pull request is merged and the main branch passes regression afterwards; PR checks alone are not enough.
2. The final patch carries a Review `APPROVE`, and the approver is not the author.
3. `EVIDENCE` contains commit SHA, command plus exit code, CI link, and residual risk.
4. `MISSION-EVIDENCE` is posted to the Mission issue (see Audit model) with the evidence summary and commit, PR, and CI links.
5. Unfinished follow-up work exists as new issues, not as "later".
6. Project `Status=Done`, `Target milestone` is set, and the issue is closed.
7. The branch is deleted or its retention reason is recorded; no orphan commit remains.

## Labels

Five axes, one value per axis per issue. `.github/labels.yml` is the source manifest for the values below.

| Axis | Label | Colour | Meaning | When applied or removed |
|---|---|---|---|---|
| `type/` | `type/feature` | `5C2D91` | New capability or protocol extension | Set at issue creation, never changes |
| | `type/bugfix` | `5C2D91` | Fix of incorrect behaviour | Same |
| | `type/security` | `5C2D91` | Security-related change | Same; always at least `risk/high` |
| | `type/refactor` | `5C2D91` | Refactor that does not change behaviour | Same |
| | `type/research` | `5C2D91` | Research whose output is a conclusion, not code | Same |
| | `type/release` | `5C2D91` | Release, packaging, or any externally visible action | Same; always A3 |
| `lane/` | `lane/discovery` | `1D76DB` | Requirements, value, non-goals | Current work lane; replaced when the lane changes |
| | `lane/review` | `1D76DB` | Packet, threat model, acceptance | Same |
| | `lane/delivery` | `1D76DB` | Implementation, tests, evidence | Same |
| | `lane/specialist` | `1D76DB` | Delivery by a temporary specialist while hired | Exists only while the hire is active |
| `risk/` | `risk/low` | `2E7D32` | Reversible, local, covered by tests | Set at creation; an upgrade requires a recorded reason |
| | `risk/medium` | `E4A11B` | Cross-module, or needs a migration | Same |
| | `risk/high` | `D64545` | Security, data, or external behaviour | Same; Human Owner must be involved |
| | `risk/critical` | `8B0000` | Irreversible: release, data deletion, permission or history changes | Same; A3, approved per action |
| `hire/` | `hire/ui` | `795548` | Temporary UI specialist on duty | Removed when the hire closes as delivered or dismissed |
| | `hire/architect` | `795548` | Temporary architecture specialist on duty | Same |
| | `hire/dba` | `795548` | Temporary database specialist on duty | Same |
| `decision/` | `decision/needed` | `FBCA04` | Waiting for a human decision, not closed | Removed once the Decision Brief answer is posted as `[TYPE=DECISION]` |
| | `decision/approved` | `0E8A16` | Approved, work may continue | Removed when the decision lands, or when the issue closes |
| | `decision/rejected` | `B60205` | Rejected, do not proceed | Kept until the issue closes so the rejection reason stays searchable |

Rules:

1. Status is never a label. The Project Status field is the only source of truth for progress. On GitHub, any `status/...`, `s/...`, or `Status: ...` label is a violation and is deleted during migration. The only exception is the GitLab `status::*` fallback in the downgrade paths above, and it must be declared on the Mission issue.
2. At most one value per axis per issue. `type/` has exactly one value, `lane/` exactly one, `risk/` exactly one, `hire/` at most one while a specialist is on duty, and `decision/` at most one open value at any time.
3. A label is a classification, not a permission. Holding `risk/high` does not mean the change is approved; holding `decision/approved` does not widen `allowed_paths`.
4. A new value is a protocol change: it needs a Mission and a Decision. Labels are not created ad hoc during delivery.
5. Label names are lowercase, use a slash between axis and value, and stay under 50 characters. Colour hints at the axis or heat; it carries no meaning.
6. If the repository already has historical labels, compare with `gh label list` first. A same-named label with a different meaning is renamed, not reused.

`labels.yml` is a source manifest, not an import file: GitHub has no native `labels.yml` semantics. Creating labels is an externally visible action and needs its own approval. Issue forms ship with `labels: []` and no `projects:` block on purpose; the Owner-Agent applies labels and Project fields after the issue exists.

## Milestones

A Milestone is a delivery batch, not a Mission.

- A delivery batch is a set of issues that only make sense delivered together.
- One Milestone may contain several Missions. One Mission splits across Milestones only in rare cases, and the reason is recorded.
- The Project `Target milestone` field and the issue Milestone share one source: the Project field only displays the issue Milestone and is not maintained separately.

### Naming

```text
<batch> <one line>
M0 Protocol and templates
M1 Client integration
v0.7.0
```

- Batch numbers `M<number>` increase and are never reused. A version batch uses the version number directly.
- Rejected names: `Mission ATO-2026-009`, `Q1`, `Sprint 3` (a time box is not a delivery boundary), `TODO`.

### Creating and closing

- Create the Milestone before the batch starts, and write its exit criteria, not the list of issues it contains.
- Close it when three conditions hold: no open issue remains under it; every closed issue has `MISSION-EVIDENCE` or an explicit "not doing" reason; every exit criterion is checked off.
- Never delete a Milestone: deleting it destroys the record of what was promised. Void one by renaming it `M<number> [void] <reason>` and closing it.
- Set a due date only for a real external deadline. Do not invent dates to drive pace.

### Relation to issues

- A Mission issue always carries `Target milestone`, both in the Project field and in the issue Milestone.
- A Task issue inherits the parent Mission Milestone. A different Milestone requires a written reason on the Task.
- Moving a Milestone is a scope decision and needs a `[TYPE=DECISION]` record. Silent slippage is not allowed.

## Project fields and views

### Fields

| Field | Type | Values | Maintained by | Purpose |
|---|---|---|---|---|
| `Status` | built-in single select | `Triage` / `Discovery` / `Ready` / `In Progress` / `Review` / `Verify` / `Done` | Owner-Agent only | The single source of truth for progress |
| `Lane` | single select | `discovery` / `review` / `delivery` / `specialist` | Owner-Agent | Current work lane, same source as `lane/` |
| `Mission` | text | Mission ID (`ATO-YYYY-NNN`) | Owner-Agent | Groups tasks under one Mission; empty while in Triage |
| `Owner` | text | Agent ID (`ORCH-01`, `DEV-05`, `REV-07`) | Owner-Agent | Current responsible agent, not the creator |
| `Risk` | single select | `low` / `medium` / `high` / `critical` | Owner-Agent | Same source as `risk/`; filters what needs a human |
| `Human-touch` | number | `0`-`3` | Owner-Agent | Human decisions spent on the issue; `3` or more triggers a review |
| `Target milestone` | built-in | Milestone name | Owner-Agent | Delivery batch |

`Human-touch` counts: one human answer to a Decision Brief is 1; one human approval of an A3 action is 1; one human confirmation of Mission direction is 1. Above 3 means the work is sliced too finely or decisions are not being delegated; stop and merge the questions.

### Views

Phase 0 records the suggested views only; creating them is a separate, human step.

| View | Type | Filter or grouping | Question answered |
|---|---|---|---|
| `Board` | Board | Columns by `Status` | Where is work stuck now |
| `Missions` | Table | Group by `Mission`, hide empty | What is left in each Mission |
| `Needs human` | Table | `Status` is not `Done` and (`Risk` is high or critical, or `Human-touch` >= 1) | What a human must do |
| `Audit` | Table | `Status = Done` and no `MISSION-EVIDENCE` comment | Which "done" items have no evidence |
| `Stale` | Table | `In Progress` with no update for 5 days; `Review` with no REVIEW for 3 days | Who stopped |
| `Batch` | Roadmap | Group by `Target milestone` | When this batch ships |

The `Audit` view is the manual prototype of the Phase 2 audit script: run the human rules first, automate later.

### Creation order

labels, then Project fields, then views, then Milestones, then the first Mission issue. Any other order produces a filled-in form with an empty board.

## Decision Brief

### When a Decision Brief is required

Any one of these triggers it:

1. At least two options are defensible and choosing wrong is expensive.
2. The action is irreversible (release, data deletion, permission or history change, anything externally visible).
3. Scope changes: new `allowed_paths`, a new role, exceeding the timebox.
4. Risk rises to `high` or `critical`.
5. Two consecutive REVISE reviews with the same reason, which means the problem is a missing decision, not an implementation defect.

Not required: implementation details, naming, test organisation, documentation wording. Those are the agent's authority; turning them into decisions spends human attention for nothing.

### Template

```text
[MISSION=<id>][TEAM=<team>][TYPE=DECISION][AGENT=<drafter-id>]
Drafted by: <drafter-id> (never the approver)
Decision: <one line: what must be decided>
Issue / PR: <url or #n>
Options:
  A. <option> — cost: <cost>, risk: <risk>
  B. <option> — cost: <cost>, risk: <risk>
  (default) do nothing — cost: <cost>
Evidence: <links, commands, data; no evidence = opinion>
Recommendation: <option A | B | none>
Confidence: high | medium | low (<reason for the level>)
Reversibility: reversible | costly | irreversible
Human action: <one sentence; what the human must do>
Deadline: <ISO-8601 with offset>
On timeout: <default option; must be "do nothing" unless irreversible>
Affects: <paths / issues / milestones>
```

Field expectations:

- One line that a human can answer with yes, no, or "choose A".
- At least two options, each with its cost; "do nothing" is always listed.
- Evidence is links, command output, or data. A recommendation without evidence is an opinion.
- Exactly one recommendation. "Either works" is not a recommendation.
- Confidence is `high`, `medium`, or `low`, plus one sentence on why the level is what it is.
- Reversibility sets the strength of the guardrails: `irreversible` always goes to a human and is frozen on timeout.
- Human action is one line. A human must not need to read the whole brief to act.
- Deadline is ISO-8601 with an offset; the default is 24 hours.
- On timeout must be "do nothing" unless the action is irreversible.

### Guardrails

1. Drafters never approve their own Decision Brief. The Owner-Agent drafts, the Human Owner approves. An agent may not set the timeout default to the option it prefers.
2. High risk and A3 actions are human-only. For `risk/high`, `risk/critical`, and any A3 action, the approver must be `human-owner`; Review can only give technical input.
3. At most two Decision Briefs per Mission per day. Anything beyond is merged into one brief or downgraded to an internal Discovery judgement with a note on why no human was needed.
4. Timeout defaults to safety: at the deadline with no reply, "do nothing" applies. An `irreversible` brief is frozen instead (keep the current state, keep `decision/needed`, no default approval).
5. One brief, one decision. Split multiple decisions; otherwise the approval cannot be attributed.
6. Verbal approval does not count. A chat "ok" is not an approval; only the recorded approval line counts.

### Approval format and recording

A human replies in one issue comment:

```text
DECISION: DECISION-002 — ACCEPT A (condition: add CI first)
DECISION: DECISION-003 — REJECT (reason: scope too large)
DECISION: DECISION-004 — DEFER to M1
```

Recording steps:

1. The Owner-Agent reposts the approval verbatim as a `[TYPE=DECISION]` comment and sets `approval_ref` to the approval comment URL.
2. Project `Status` advances; `decision/needed` is removed and `decision/approved` or `decision/rejected` is applied.
3. `Human-touch` increases by one.
4. The decision lands in `missions/<id>/decisions/DECISION-00x.md` locally and is referenced by ID from Evidence.

## Audit model

### The five audit questions

Every auditable action must answer all five:

| Question | Field | Counter-example |
|---|---|---|
| Who did it | `actor` | "the team decided" |
| When | `timestamp` | "last week" |
| Why | `input_ref` / `approval_ref` | delivered directly, no reason |
| What was done | `action` plus `output_ref` | "changed a few things" |
| Where is the evidence | `evidence_ref` | "it ran fine" |

If one answer is missing, the action does not exist for audit purposes.

### Event schema

In Phase 0 and Phase 1 an event is a comment header plus fixed fields; no new database is introduced. Using one schema now means Phase 2 can parse the comments directly.

| Field | Type | Required | Source | Note |
|---|---|---|---|---|
| `event_id` | string | yes | `<mission>-E<three digits>` | Unique and increasing within one Mission |
| `timestamp` | string | yes | ISO-8601 with offset | The comment time is the timestamp; never typed by hand |
| `mission` | string | yes | `ATO-YYYY-NNN` | |
| `task` | string or null | no | issue number or `TASK-00x` | null for Mission-level events |
| `actor` | string | yes | agent ID or `human-owner` | "team" is not accepted |
| `action` | string | yes | the action vocabulary below | Uppercase and hyphenated |
| `input_ref` | string or null | no | link, `DECISION-00x`, or commit | What triggered the action |
| `output_ref` | string or null | no | link, commit, or branch | What it produced |
| `evidence_ref` | string or null | no | command output, CI, or PR | How it was verified |
| `approval_ref` | string or null | no | approval comment URL or `OWNER-APPROVAL` | Who approved it |
| `result` | string | yes | `success`, `failed`, `blocked`, `rejected` | Outcome |
| `prev_hash` | string | no | reserved for Phase 3 | Not implemented in this phase; never pre-filled |

`prev_hash` is a reserved field only. Do not invent values for it now: a fabricated link would poison the Phase 3 chain.

### Actions that must leave evidence

| Action | Event type | Minimum evidence |
|---|---|---|
| Assign work | `ASSIGN` | Task, owner, `allowed_paths`, acceptance commands |
| Accept work | `ACK` | Agreement on scope plus the first action |
| Start work | `IMPLEMENTATION` | Branch name, first commit, planned files |
| Blocked | `BLOCKED` | What blocks it, who can unblock, next check time |
| Deliver | `RESULT` | Commit, commands and exit codes, CI |
| Review | `REVIEW` | APPROVE, REVISE, or REJECT plus the checked items |
| Decide | `DECISION` | Options, recommendation, verbatim approval, `approval_ref` |
| Merge | `MERGE` | Merge commit, CI, review link, DOC-SYNC row |
| Hire or dismiss | `HIRE` | HIRE brief, timebox, acceptance, evidence or `dismissed_at` |
| Close out | `MISSION-EVIDENCE` | The template below |

No evidence is needed for reading files, running read-only commands, or internal reasoning. The threshold is "changed externally visible state".

### MISSION-EVIDENCE

No Mission Issue is closed before a MISSION-EVIDENCE comment is posted.

```text
[MISSION=<id>][TEAM=<team>][TYPE=MISSION-EVIDENCE][AGENT=<owner-agent-id>]
Mission: ATO-YYYY-NNN
Issue: #<n>
Result: Done | Partially done | Abandoned
Commits: <first>..<last>
PR: <url>
CI: <run url> (<job> = success)
Review: <REV id> APPROVE — <comment url>
Decisions: <DECISION-00x: ACCEPT|REJECT|DEFER>, ...
Evidence: <EVIDENCE-00x path or PR summary url>
Scope: <n> files, all inside allowed_paths
Human touches: <n> (<what they were>)
Residual risk: <what is still risky>
Deferred: <follow-up issues or "none">
Audit checklist: <n>/6 (see git-workflow.md §Audit checklist)
```

Hard requirements:

- `Result` is never empty. Partial completion names the issue that owns the remainder.
- At least one of `Commits` and `PR` is present; `CI` and `Review` are mandatory.
- The `Audit checklist` count matches what was actually run below, not what is remembered.
- This comment is a precondition for closing the issue, not an optional follow-up after merge.

### Audit checklist

Run the six checks on every close, merge, and hire:

| # | Check | Command or action | Violation test |
|---|---|---|---|
| A1 | Closing has evidence | Read the last comment on the issue | Not `MISSION-EVIDENCE`; missing commit, PR, or CI; contains "to be added" |
| A2 | Merge is traceable | `gh pr view <n> --json reviews,statusCheckRollup` | No APPROVE, CI not green, no Decision ID, merger equals author |
| A3 | Hire has all five parts | Compare `mission.json` `hires[]` with the HIRE brief | `delivered` with no `evidence`; over timebox with no DECISION; `dismissed` with no `dismissed_at` |
| A4 | No orphan branch or commit | `git branch -r --no-merged main`; `git log main..<branch>` | A branch or commit that maps to no issue |
| A5 | Status is consistent | Items with `Status=Done` in the Project | Issue still open, no evidence comment, or empty Milestone |
| A6 | No self-approval | Compare `AGENT=` and `DRAFTER=` across comments | Approver equals drafter; A3 approver is not `human-owner` |

A5 is the filter behind the `Audit` view. A4 is still manual and is the check that drifts first; both are the Phase 2 automation priority.
