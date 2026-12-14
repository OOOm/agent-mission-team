# Delivery Loop Profile

A preflight that only asks "is there CI?" is incomplete. The same change costs five pipeline runs or one, depending on facts nobody recorded: which events start a run, how expensive a run is, what must be green, how a change reaches the main branch, how it ships, and whether docs-only work pays the full cost.

The Delivery Loop Profile records those facts once per repository, before the first Mission, and every later Mission reads it instead of re-deriving it.

## The six facts

| # | Fact | Why it changes the decision | Where to read it |
|---|---|---|---|
| 1 | Triggers | A branch push may start both `push` and `pull_request` runs; a path filter may make docs free | `on:` block of every workflow file, read literally |
| 2 | Cost per run | Decides whether batching fixes is worth waiting for | Recent run durations and job breakdown; local timing of the same command |
| 3 | Required checks | Tells you which run is the gate and which is just noise | Branch protection / rulesets; if unreadable, mark `unverified` |
| 4 | How a change lands | PR mandatory? squash or rebase? who merges? direct push allowed? | Repository settings, CONTRIBUTING, recent history |
| 5 | How it ships | Tag, Release, auto-deploy, rollback; what "merged" means for users | Release workflow, tags, deploy config |
| 6 | Docs and small changes | Whether a docs-only change pays the full pipeline | Path filters, separate docs job, package `files` |

With these six, the batching plan (how many change-request runs, whether to merge once) is derived, not guessed.

## Where it lives

- Repository root: `DELIVERY-PROFILE.md`, versioned with the code. It is repository state, so it belongs in the repository, not inside a Mission's working directory.
- Not in the Mission Manifest. It is not per-Mission, it is not an approval, and it grants nothing. Putting it in `flow` would copy the same table into every Mission.
- Single writer: the Owner-Agent records it; the Steward reports missing or stale facts at Intake.

## Who reads it, and when

| Actor | When | What they do with it |
|---|---|---|
| Steward | Intake, before the DEDUP-CHECK | Read it. If missing, report it so the Owner-Agent records it from `assets/templates/DELIVERY_PROFILE.md`; mark unknown facts `unverified`. |
| Owner-Agent | Before approving the sequence | Derive the batching plan: expected change-request runs, main runs, merge count. |
| Review | At merge | Compare `CI runs (MR/PR / main)` in the FLOW-REVIEW with the profile's expectation. |
| Everyone | Whenever reality differs | Reality wins. Update the profile in the same change. |

## How to read triggers without guessing

The workflow file is the source of truth; memory is not.

```bash
# GitHub Actions: the on: block of every workflow
grep -n -A6 '^on:' .github/workflows/*.yml

# GitLab CI: workflow rules and job rules
grep -n -A8 '^workflow:\|^  rules:' .gitlab-ci.yml
```

Two traps worth checking explicitly:

- `on: push:` with no branch filter means every branch push starts a run, so an open PR pays two runs per push.
- `concurrency` cancels a stale run; it does not prevent the next push from starting a new one.

## When it expires

Pipeline triggers, branch protection, release steps, or path filters change → the profile is updated in that same change, with a DOC-SYNC row. A stale profile is a FLOW-REVIEW defect, not a documentation style issue.

## What it prevents

| Failure | Missing fact | Symptom |
|---|---|---|
| PR opened early, every review fix pushed | 1, 2 | five full runs for one docs change |
| Fixes pushed to `main` after merge | 4, 5 | duplicate runs, untraceable history |
| Docs-only change pays the code pipeline | 6 | slow docs delivery |
| "Who merges, with what button?" argued during review | 4 | stalled merge, ad-hoc exceptions |

## Example (this repository)

| Fact | Value | Status |
|---|---|---|
| Triggers | `pull_request`; `push` only `main`; nightly `schedule` | verified from `.github/workflows/validate.yml` |
| Cost per run | one `package` job (checkout, Python, Node, `check_package.py`, `unittest discover`, `npm pack`); about 4–5 s locally plus setup | verified locally; CI wall time not measured |
| Required checks | `validate` | unverified (branch protection not read) |
| How a change lands | direct commits to `main` for Missions; PRs optional | verified from history |
| How it ships | annotated tag plus GitHub Release | verified from `docs/releasing.md` |
| Docs and small changes | selected `docs/` files ship in the package; no path filter, so docs-only runs the full job | verified from `package.json` and the workflow |
