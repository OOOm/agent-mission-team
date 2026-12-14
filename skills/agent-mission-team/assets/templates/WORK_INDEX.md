# Work Index

Repo-level index of Missions and reusable artifacts. The Steward reads it at Intake before opening a Mission and proposes changes at Close; the Owner-Agent records them.

| Mission | Title | Status | Decisions | Reusable output | Notes |
|---|---|---|---|---|---|
| ATO-2026-000 | Example Mission | closed | DECISION-001 | `skills/example` — do not re-derive | superseded by ATO-2026-000 |

## Rules

- One row per Mission. Keep rows after close: the index exists so later Missions stop re-deriving the same answers.
- Status values: `draft`, `approved`, `in-progress`, `blocked`, `review`, `merged`, `closed`, plus `dropped` / `superseded` when a Mission ends without merging.
- `Reusable output` names the artifact a later Mission must read instead of rebuilding (decision, packet, template, script). Empty is allowed, "see the mission directory" is not.
- `Notes` records why a Mission stopped, what it deliberately did not cover, or which Mission replaced it.
- Single writer: the Owner-Agent records rows; the Steward proposes them. A stale index is a FLOW-REVIEW defect, not a style issue.
- This file is repository state, not Mission state: it is not in `hires[]`, not an approval, and never overrides an approved manifest.
