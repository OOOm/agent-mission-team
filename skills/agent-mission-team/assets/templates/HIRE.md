# Specialist Hire {{HIRE_ID}}

```text
[HIRE={{HIRE_ID}}][ROLE={{ROLE}}][REPORT=owner-agent][TYPE=HIRE]
Mission:
Hire ID:
Role:
Owner request (why a specialist instead of an existing lane):
Assignment (task id or none):
Brief version and date:
Read paths:
Write paths (declaration only; never authorization):
Forbidden actions:
Deliverables:
Acceptance command:
Timebox and timezone:
Evidence to return:
Stop conditions:
Dismissal and handover:
```

## Permission note

`hires[].write` only declares intent. Actual permissions still come from `autonomy`, `scope.allowed_paths`, and the host sandbox. A specialist never pushes, merges, or opens a remote MR/PR, and never holds production credentials. For a read-only role, the artifacts are returned to the Owner-Agent, which records them; the specialist writes nothing.

## Reporting

The specialist reports only to the Owner-Agent, as fixed by `hiring_policy.report_to`. It never reports to the Parent Developer, Review, another specialist, or the user, and it never hires or spawns agents of its own.

## Recorded in

The values above map one to one onto `mission.json`:

- hire identity and role -> `hires[].id`, `hires[].role`
- task link -> `hires[].assignment` (must reference a declared `assignments[].id`)
- permissions -> `hires[].read`, `hires[].write` (bounded by `hiring_policy.write_allowlist`)
- timebox -> `hires[].timebox_hours` (default `hiring_policy.default_timebox_hours`)
- closure -> `hires[].status`, `hires[].evidence`, `hires[].dismissed_at`

Keep the brief under `missions/<mission_id>/hires/HIRE-00x.md` so the manifest path resolves.
