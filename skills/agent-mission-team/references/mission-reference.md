# Mission Manifest Reference

The machine-readable schema is `mission.schema.json`. A draft example is in `assets/examples/minimal-mission.json`.

## Required fields

- `schema_version`
- `mission_id`
- `title`
- `objective`
- `status`
- `locale`
- `repository`
- `mission_type`
- `risk_level`
- `autonomy`
- `scope`
- `team_manifest`
- `approval`
- `quality_gates`
- `acceptance`

Optional metadata: `created_at` as an ISO-8601 timestamp with a timezone offset, and `assignments` for per-task Skill declarations. `hiring_policy` and `hires` are also optional; manifests without them stay valid. `scripts/init_mission.py` writes `created_at` automatically.

## Autonomy

Every manifest records the approved envelope. Agents must not exceed it:

```json
{
  "autonomy": "A1"
}
```

- `A0`: docs, tests, or other non-behavioral work;
- `A1`: ordinary bugfix or module-local change;
- `A2`: approved security or architecture change with Review and CI;
- `A3`: release, public visibility, credentials, history rewrite, or scope change; Human Owner approval required.

## Locale fields

```json
{
  "locale": {
    "user": "zh-CN",
    "artifacts": "zh-CN",
    "code_comments": "match-file",
    "protocol_tokens": "en",
    "timezone": "Asia/Shanghai",
    "date_format": "ISO-8601"
  }
}
```

Ask the user to confirm the locale at Mission preflight. Parent Developers pass user/artifact language to Sub-Agents. A change after approval updates the manifest and is announced through Git.

## Team manifest

```json
{
  "team_manifest": {
    "owner_agent": "ORCH-01",
    "discovery": "DISC-01",
    "review": "REV-01",
    "parent_developer": "DEV-01",
    "developer_subagents": [
      {"id": "DEV-01-A", "role": "implementer"}
    ],
    "max_concurrent_agents": 3,
    "max_recursion_depth": 1,
    "communication_topology": "owner-agent-hub",
    "git_bus_required": true,
    "subagents_report_to": "parent-developer",
    "branch_policy": "isolated-worktrees"
  }
}
```

Two kinds of temporary worker exist, and they are not the same namespace:

| | Developer Sub-Agent | Specialist (temporary hire) |
|---|---|---|
| Declared in | `team_manifest.developer_subagents` | `hires[]` |
| Reports to | `subagents_report_to` -> `parent-developer` (const) | `hiring_policy.report_to` -> `owner-agent` (const) |
| Lifetime | Standing for the Mission | One hire; ends on delivery or dismissal, the ID is never reused |
| Hiring authority | Parent Developer, inside the approved Team Manifest | Owner-Agent, inside the approved `hiring_policy` quotas |
| Typical work | Implementation tasks (writing code) | Narrow cross-discipline work (UI refresh, architecture ADR, DB migration plan) |

Specialists are never written into `team_manifest`, and `team_manifest` never lists them.

## Approval

The manifest is a draft until the user confirms team configuration and locale. Agents must not spawn before:

```json
{
  "approval": {
    "required": true,
    "state": "approved",
    "approved_by": "human-owner"
  }
}
```

An increase in agent count, recursion depth, scope, risk, or external permissions requires a new approval.

## Assignments (optional)

`assignments` records, per task, which Skills are needed, whether they are read-only or write, and why. It is a declaration, not a permission grant.

```json
{
  "assignments": [
    {
      "id": "TASK-001",
      "title": "Extract requirements",
      "owner": "DEV-01-SUB-1",
      "skills": [
        {"path": "skills/jira-reader", "mode": "read", "reason": "Read JIRA issues only; never change status"}
      ]
    },
    {"id": "TASK-002", "title": "Write unit tests", "owner": "DEV-01", "skills": []}
  ]
}
```

Rules:

- Optional. When present it must be a non-empty array of at most 20 tasks; omitting it keeps older manifests valid.
- `id` and `title` are required non-empty strings; `id` is unique within the Mission.
- `owner` is optional. When set it must be an Agent ID declared in `team_manifest` (owner, discovery, review, parent developer, or a Developer Sub-Agent) or a hire ID declared in `hires`.
- `skills` is required and may be empty. At most 10 Skills per task.
- Each Skill object accepts only `path`, `mode`, and `reason`.
- `path` is a repository-relative path: no absolute paths, no backslashes, no `..` segments.
- `mode` is required and must be `read` or `write`. Consumers that meet historical data without `mode` must treat it as `read`, never as `write`.
- `reason` is required and non-empty. State the purpose and the data the Skill may touch.
- The same `path` must not appear twice in one task.
- `mode: write` only declares intent. Actual permissions still come from `autonomy`, `scope.allowed_paths`, and the host sandbox.
- The validator does not check whether a Skill directory exists.

## Hiring policy and hires (optional)

`hiring_policy` pre-authorizes a small number of temporary specialists for one Mission; `hires` records each individual hire. Both keys are optional and independent of `team_manifest`. A manifest with neither key keeps its previous meaning. Declaring `hires` without `hiring_policy` is an error.

```json
{
  "hiring_policy": {
    "enabled": true,
    "report_to": "owner-agent",
    "max_active": 2,
    "max_per_mission": 5,
    "roles_allowed": ["ui", "architect", "dba"],
    "read_only_roles": ["architect", "dba"],
    "write_allowlist": ["src/ui/**"],
    "default_timebox_hours": 8,
    "require_owner_for_exceptions": true
  }
}
```

```json
{
  "hires": [
    {
      "id": "UI-SPEC-01",
      "role": "ui",
      "brief": "missions/ATO-2026-005/hires/HIRE-001.md",
      "acceptance": "npm run build && npm run test:visual",
      "assignment": "TASK-003",
      "read": ["src/ui/**"],
      "write": ["src/ui/**"],
      "timebox_hours": 8,
      "status": "active"
    },
    {
      "id": "ARCH-SPEC-01",
      "role": "architect",
      "brief": "missions/ATO-2026-005/hires/HIRE-002.md",
      "acceptance": "Review accepts ADR-002",
      "read": ["src"],
      "write": [],
      "timebox_hours": 8,
      "status": "delivered",
      "evidence": "missions/ATO-2026-005/evidence/EVIDENCE-002.md"
    }
  ]
}
```

### `hiring_policy` fields

| Field | Type | Required | Constraint | Meaning |
|---|---|---|---|---|
| `enabled` | boolean | yes | `true` before any hire is declared | Turns the capability on for this Mission. |
| `report_to` | string | yes | always `owner-agent` | Specialists report to the Owner-Agent, never to a Parent Developer. |
| `max_active` | integer | yes | 1..20, and `<= max_per_mission` | Maximum number of simultaneously `active` hires. |
| `max_per_mission` | integer | yes | 1..20 | Maximum number of hire entries in the whole Mission, including closed ones. |
| `roles_allowed` | array | yes | 1..10 unique tokens from `ui`, `architect`, `dba` | Closed role vocabulary; adding a role is an approval event, not a config change. |
| `read_only_roles` | array | no | subset of `roles_allowed`; defaults to `["architect", "dba"]` | Roles whose `write` must be empty. |
| `write_allowlist` | array | yes | at most 20 repository-relative paths | The only paths a hire may declare as write. An empty array means the Mission is globally read-only. |
| `default_timebox_hours` | integer | yes | 1..40 | Default timebox for a hire. |
| `require_owner_for_exceptions` | boolean | yes | always `true` | The protocol has no "skip approval" switch; a new exception is a re-approval of the policy. |

### `hires[]` fields

| Field | Type | Required | Constraint | Meaning |
|---|---|---|---|---|
| `id` | string | yes | 3..32 chars, uppercase token such as `UI-SPEC-01`, unique in the Mission, never reused, never equal to a team agent ID | Identifies the hire in `assignments[].owner`. |
| `role` | string | yes | must appear in `hiring_policy.roles_allowed` | Job template under `assets/roles/`. |
| `brief` | string | yes | `missions/<mission_id>/hires/HIRE-00x.md` | The one-page hire brief. |
| `acceptance` | string | yes | non-empty | The executable acceptance command or criterion. |
| `assignment` | string | no | must reference a declared `assignments[].id` | Links the hire to a Manifest task. |
| `read` | array | no | at most 10 repository-relative paths | Declared read scope. |
| `write` | array | no | at most 10 repository-relative paths, each covered by `write_allowlist`; empty for read-only roles | Declaration only, never authorization. |
| `timebox_hours` | integer | yes | 1..40 | The hire's own timebox. |
| `status` | string | yes | `active`, `delivered`, or `dismissed` | Lifecycle state. |
| `evidence` | string or null | no | required when `delivered`, null otherwise | Where the delivered evidence lives. |
| `dismissed_at` | string or null | no | required when `dismissed`, null otherwise; ISO-8601 with an offset | When the hire ended early. |

### Rules

- Both blocks are optional. `hires` requires an approved `hiring_policy` in the same manifest, and `hiring_policy.enabled` must be `true` before any hire is declared.
- `report_to` is only `owner-agent`. A specialist never reports to the Parent Developer, Review, another specialist, or the user.
- `max_active` counts `active` entries; `max_per_mission` counts every entry, including closed ones. Both are capped at 20.
- The role vocabulary is closed: `ui`, `architect`, `dba`. A hire whose `role` is not in `roles_allowed` is an error.
- `read_only_roles` defaults to `["architect", "dba"]` when the key is omitted. A role listed there must have an empty `write`; read-only deliverables are recorded by the Owner-Agent.
- Every `write` path must be covered by `write_allowlist`. Coverage is exact match or a literal `dir/**` prefix; see below.
- Hire IDs are uppercase tokens, unique within the Mission, and are never reused. A hire ID must not collide with a team agent ID declared in `team_manifest`, so `assignments[].owner` stays unambiguous.
- `brief` must be a repository-relative path under `missions/<mission_id>/hires/`, named `HIRE-00x.md`. The validator does not check that the file exists.
- `dismissed` requires `dismissed_at`; `delivered` requires `evidence`; neither field may be set in any other state.
- Production credentials are never represented in the manifest and cannot be granted by a policy. Specialists never hold or request them.
- Specialists are flat. A `hires[]` entry cannot carry `hires`, `hiring_policy`, `subagents`, `developer_subagents`, `team_manifest`, or `assignments`; a specialist never hires or spawns agents.
- `assignments[].owner` may name a team agent ID or a hire ID.

### `write_allowlist` coverage

Only two forms match. This is deliberately conservative: rejecting too much is the safe direction.

```text
entry "src/ui/**" covers "src/ui/**" and "src/ui/pages/a.tsx"
entry "src/ui/**" does NOT cover "src/ui", "src/*/ui", or "**/ui/**"
```

`src/*/ui` and `**/ui/**` are rejected even though they look narrower. Write the literal directory prefix in the policy instead.

### Lifecycle

```text
active --delivered--> delivered (terminal, evidence required)
active --dismissed--> dismissed (terminal, dismissed_at required)
```

A hire that runs past its timebox needs an Owner-Agent exception recorded as a DECISION; the manifest has no field for it. Hire IDs are never reused, so a replacement hire gets a new ID.

`hires[].write` only declares intent. Actual permissions still come from `autonomy`, `scope.allowed_paths`, and the host sandbox. Specialists never push, merge, or hold production credentials.
