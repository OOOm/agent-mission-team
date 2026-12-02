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

Optional metadata: `created_at` as an ISO-8601 timestamp with a timezone offset. `scripts/init_mission.py` writes it automatically.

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
