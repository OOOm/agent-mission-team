# Delivery Profile

Repository: <owner/repo>
Recorded by: <owner-agent-id>
Last verified: <ISO date>
Next review: when triggers, branch protection, release steps, or path filters change

## Facts

| # | Fact | Value | Status | Evidence |
|---|---|---|---|---|
| 1 | Triggers | e.g. `pull_request` + `push` on `main` only | verified / unverified | path or command |
| 2 | Cost per run | e.g. one job, ~2 min; docs-only job ~30 s | verified / unverified | run link or local timing |
| 3 | Required checks | e.g. `validate` (required), `docs` (informational) | verified / unverified | branch protection or "not readable" |
| 4 | How a change lands | e.g. PR required, squash, Owner-Agent merges; direct push only for docs | verified / unverified | settings, CONTRIBUTING, history |
| 5 | How it ships | e.g. tag + Release, then `dsh plugin update`; rollback by reverting the tag | verified / unverified | release doc or workflow |
| 6 | Docs and small changes | e.g. `docs/**` has its own job; docs-only does not run the code job | verified / unverified | path filters |

## Batching plan derived from the profile

```text
Expected runs per reviewable change: <n> change-request + <n> main
Rule: <e.g. one MR/PR opened after review fixes are folded in; no post-merge fixes>
Path-aware job: yes | no (why)
```

## Unverified

- <fact> — <why it could not be read> — <who can confirm it>

## Rules

- This file is repository state. It is not a Mission Manifest, not an approval, and it grants nothing.
- Every fact needs evidence (a path, a command, or a run link). "unverified" is a valid value; a guess is not.
- Update it in the same change that alters triggers, branch protection, release steps, or path filters.
- The Steward reads it at Intake; the Owner-Agent records it; Review compares it with the FLOW-REVIEW CI counts.
