"""Unit tests for the optional assignments and hiring sections of a Mission manifest."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import validate_mission  # noqa: E402

EXAMPLE_PATH = Path(__file__).resolve().parents[1] / "assets" / "examples" / "minimal-mission.json"
SCHEMA_PATH = Path(__file__).resolve().parents[1] / "references" / "mission.schema.json"


def base_mission() -> dict:
    mission = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
    mission.pop("assignments", None)
    mission.pop("hires", None)
    mission.pop("hiring_policy", None)
    return mission


def mission_with(assignments) -> dict:
    mission = base_mission()
    mission["assignments"] = assignments
    return mission


def task(skills, task_id="TASK-001", title="提取需求", owner=None) -> dict:
    item = {"id": task_id, "title": title, "skills": skills}
    if owner is not None:
        item["owner"] = owner
    return item


def skill(path="skills/jira-reader", mode="read", reason="只读拉取需求") -> dict:
    return {"path": path, "mode": mode, "reason": reason}


def hiring_policy(**overrides) -> dict:
    """Owner-approved default policy: D4 numbers, owner-agent reporting."""
    policy = {
        "enabled": True,
        "report_to": "owner-agent",
        "max_active": 2,
        "max_per_mission": 5,
        "roles_allowed": ["ui", "architect", "dba"],
        "read_only_roles": ["architect", "dba"],
        "write_allowlist": ["src/ui/**"],
        "default_timebox_hours": 8,
        "require_owner_for_exceptions": True,
    }
    policy.update(overrides)
    return policy


def hire(hire_id="UI-SPEC-01", role="ui", status="active", **overrides) -> dict:
    """One valid hire; overrides replace individual fields."""
    item = {
        "id": hire_id,
        "role": role,
        "brief": "missions/DEMO-M-001/hires/HIRE-001.md",
        "acceptance": "pytest -q web/tests",
        "read": ["src/ui/**"],
        "write": ["src/ui/**"],
        "timebox_hours": 8,
        "status": status,
        "evidence": None,
        "dismissed_at": None,
    }
    item.update(overrides)
    return item


def mission_with_hiring(policy=None, hires=None, assignments=None) -> dict:
    """Base mission + optional hiring blocks; None means 'omit the key'."""
    mission = base_mission()
    if policy is not None:
        mission["hiring_policy"] = policy
    if hires is not None:
        mission["hires"] = hires
    if assignments is not None:
        mission["assignments"] = assignments
    return mission


def flow_block(**overrides) -> dict:
    """One valid flow record; overrides replace individual fields."""
    flow = {
        "dedup_check": "missions/DEMO-M-001/flow/DEDUP-CHECK-001.md",
        "work_index": "missions/WORK-INDEX.md",
        "wip": {"ready": 3, "delivery": 2, "review": 2},
    }
    flow.update(overrides)
    return flow


class _MissionTestCase(unittest.TestCase):
    def assert_error(self, mission: dict, *fragments: str) -> None:
        errors = validate_mission.validate(mission)
        self.assertTrue(errors, "expected validation errors")
        self.assertTrue(
            any(all(fragment in error for fragment in fragments) for error in errors),
            f"no error contained {fragments}: {errors}",
        )


class AssignmentValidationTest(_MissionTestCase):
    def test_accepts_valid_assignments_and_legacy_manifest(self) -> None:
        self.assertEqual(validate_mission.validate(base_mission()), [])
        assignments = [
            task([skill()], owner="DEV-01-SUB-1"),
            task([], task_id="TASK-002", title="写单测", owner="DEV-01"),
        ]
        self.assertEqual(validate_mission.validate(mission_with(assignments)), [])
        self.assertEqual(
            validate_mission.validate(json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))),
            [],
        )

    def test_rejects_invalid_mode(self) -> None:
        self.assert_error(
            mission_with([task([skill(mode="admin")])]),
            "assignments[0].skills[0].mode",
            "'read' or 'write'",
        )

    def test_rejects_absolute_path(self) -> None:
        self.assert_error(
            mission_with([task([skill(path="/etc/passwd")])]),
            "assignments[0].skills[0].path",
            "absolute",
        )

    def test_rejects_parent_directory_segment(self) -> None:
        self.assert_error(
            mission_with([task([skill(path="../../.ssh/id_rsa")])]),
            "assignments[0].skills[0].path",
            "'..'",
        )

    def test_rejects_missing_mode_or_reason(self) -> None:
        self.assert_error(
            mission_with([task([{"path": "skills/x"}])]),
            "assignments[0].skills[0].mode",
        )
        self.assert_error(
            mission_with([task([{"path": "skills/x", "mode": "read"}])]),
            "assignments[0].skills[0].reason",
        )
        self.assert_error(
            mission_with([task([{"path": "skills/x", "mode": ["read"]}])]),
            "assignments[0].skills[0].mode",
        )

    def test_rejects_duplicate_skill_path(self) -> None:
        self.assert_error(
            mission_with(
                [task([skill(), skill(mode="write", reason="需要写入")])]
            ),
            "assignments[0].skills[1].path",
            "duplicates",
        )

    def test_rejects_duplicate_task_id(self) -> None:
        self.assert_error(
            mission_with([task([skill()]), task([], title="另一个任务")]),
            "assignments[1].id",
            "duplicates",
        )

    def test_rejects_unknown_skill_field(self) -> None:
        extra = skill()
        extra["perm"] = "rw"
        self.assert_error(
            mission_with([task([extra])]),
            "assignments[0].skills[0]",
            "unknown fields",
        )

    def test_rejects_more_than_ten_skills(self) -> None:
        eleven = [skill(path=f"skills/s{index}") for index in range(11)]
        self.assert_error(
            mission_with([task(eleven)]),
            "assignments[0].skills",
            "at most 10",
        )


class HiringValidationTest(_MissionTestCase):
    def test_accepts_legacy_manifest_without_hiring(self) -> None:
        self.assertEqual(validate_mission.validate(base_mission()), [])

    def test_accepts_policy_without_hires(self) -> None:
        self.assertEqual(
            validate_mission.validate(
                mission_with_hiring(policy=hiring_policy(), hires=None)
            ),
            [],
        )

    def test_accepts_hire_with_owner_hire_id(self) -> None:
        mission = mission_with_hiring(
            policy=hiring_policy(),
            hires=[hire()],
            assignments=[task([], owner="UI-SPEC-01")],
        )
        self.assertEqual(validate_mission.validate(mission), [])

    def test_rejects_hires_without_policy(self) -> None:
        self.assert_error(
            mission_with_hiring(policy=None, hires=[hire()]),
            "hires",
            "hiring_policy",
        )

    def test_rejects_hires_when_policy_disabled(self) -> None:
        self.assert_error(
            mission_with_hiring(policy=hiring_policy(enabled=False), hires=[hire()]),
            "hiring_policy.enabled",
            "false",
        )
        self.assert_error(
            mission_with_hiring(policy=hiring_policy(enabled="false"), hires=[hire()]),
            "hiring_policy.enabled",
        )

    def test_rejects_unsupported_role_in_policy(self) -> None:
        self.assert_error(
            mission_with_hiring(policy=hiring_policy(roles_allowed=["ui", "qa"])),
            "hiring_policy.roles_allowed",
            "not a supported role",
        )

    def test_rejects_role_outside_roles_allowed(self) -> None:
        self.assert_error(
            mission_with_hiring(
                policy=hiring_policy(roles_allowed=["ui"]),
                hires=[hire(role="dba")],
            ),
            "hires[0].role",
            "roles_allowed",
        )

    def test_rejects_report_to_parent_developer(self) -> None:
        self.assert_error(
            mission_with_hiring(policy=hiring_policy(report_to="parent-developer")),
            "hiring_policy.report_to",
            "owner-agent",
        )

    def test_rejects_read_only_roles_not_subset(self) -> None:
        self.assert_error(
            mission_with_hiring(policy=hiring_policy(read_only_roles=["qa"])),
            "hiring_policy.read_only_roles",
            "subset",
        )

    def test_rejects_max_active_above_max_per_mission(self) -> None:
        self.assert_error(
            mission_with_hiring(policy=hiring_policy(max_active=4, max_per_mission=2)),
            "hiring_policy.max_active",
            "max_per_mission",
        )

    def test_rejects_policy_bad_timebox(self) -> None:
        self.assert_error(
            mission_with_hiring(policy=hiring_policy(default_timebox_hours=0)),
            "hiring_policy.default_timebox_hours",
            "1",
        )

    def test_rejects_allowlist_absolute_path(self) -> None:
        self.assert_error(
            mission_with_hiring(policy=hiring_policy(write_allowlist=["/etc"])),
            "hiring_policy.write_allowlist",
            "absolute",
        )
        too_many = [f"src/ui/{index}/**" for index in range(21)]
        self.assert_error(
            mission_with_hiring(policy=hiring_policy(write_allowlist=too_many)),
            "hiring_policy.write_allowlist",
            "at most 20",
        )

    def test_rejects_missing_required_and_unknown_fields(self) -> None:
        self.assert_error(
            mission_with_hiring(policy=hiring_policy(max_hires=5)),
            "hiring_policy",
            "unknown fields",
        )
        missing_enabled = {
            key: value for key, value in hiring_policy().items() if key != "enabled"
        }
        self.assert_error(
            mission_with_hiring(policy=missing_enabled),
            "hiring_policy",
            "missing required",
        )
        no_acceptance = hire()
        no_acceptance.pop("acceptance")
        self.assert_error(
            mission_with_hiring(policy=hiring_policy(), hires=[no_acceptance]),
            "hires[0]",
            "missing required",
        )

    def test_rejects_duplicate_hire_id(self) -> None:
        self.assert_error(
            mission_with_hiring(policy=hiring_policy(), hires=[hire(), hire()]),
            "hires[1].id",
            "duplicates",
        )

    def test_rejects_hire_id_colliding_with_team_agent(self) -> None:
        mission = mission_with_hiring(
            policy=hiring_policy(), hires=[hire(hire_id="DEV-04")]
        )
        mission["team_manifest"]["parent_developer"] = "DEV-04"
        self.assert_error(mission, "hires[0].id", "team agent")

    def test_rejects_invalid_hire_id_token(self) -> None:
        self.assert_error(
            mission_with_hiring(
                policy=hiring_policy(), hires=[hire(hire_id="ui spec 1")]
            ),
            "hires[0].id",
            "uppercase",
        )
        self.assert_error(
            mission_with_hiring(
                policy=hiring_policy(), hires=[hire(hire_id="A")]
            ),
            "hires[0].id",
            "uppercase",
        )

    def test_rejects_absolute_brief_path(self) -> None:
        self.assert_error(
            mission_with_hiring(
                policy=hiring_policy(), hires=[hire(brief="/etc/brief.md")]
            ),
            "hires[0].brief",
            "absolute",
        )

    def test_rejects_brief_parent_segment(self) -> None:
        self.assert_error(
            mission_with_hiring(
                policy=hiring_policy(), hires=[hire(brief="../brief.md")]
            ),
            "hires[0].brief",
            "'..'",
        )

    def test_rejects_brief_outside_mission_hires(self) -> None:
        self.assert_error(
            mission_with_hiring(
                policy=hiring_policy(), hires=[hire(brief="docs/brief.md")]
            ),
            "hires[0].brief",
            "missions/",
        )

    def test_rejects_invalid_status(self) -> None:
        self.assert_error(
            mission_with_hiring(
                policy=hiring_policy(), hires=[hire(status="paused")]
            ),
            "hires[0].status",
            "'active'",
        )

    def test_rejects_more_active_than_max_active(self) -> None:
        hires = [
            hire(hire_id=f"UI-SPEC-0{index}") for index in (1, 2, 3)
        ]
        self.assert_error(
            mission_with_hiring(policy=hiring_policy(max_active=2), hires=hires),
            "hiring_policy.max_active",
            "active",
        )

    def test_rejects_more_than_max_per_mission(self) -> None:
        hires = [
            hire(hire_id="UI-SPEC-01"),
            hire(hire_id="UI-SPEC-02"),
            hire(
                hire_id="UI-SPEC-03",
                status="dismissed",
                dismissed_at="2026-12-02T08:00:00+08:00",
            ),
        ]
        self.assert_error(
            mission_with_hiring(policy=hiring_policy(max_per_mission=2), hires=hires),
            "hiring_policy.max_per_mission",
        )

    def test_rejects_write_for_read_only_role(self) -> None:
        self.assert_error(
            mission_with_hiring(
                policy=hiring_policy(),
                hires=[hire(role="architect", write=["src/ui/**"])],
            ),
            "hires[0].write",
            "read_only_roles",
        )
        # read_only_roles omitted falls back to the built-in default {architect, dba}.
        defaulted_policy = {
            key: value
            for key, value in hiring_policy().items()
            if key != "read_only_roles"
        }
        self.assert_error(
            mission_with_hiring(
                policy=defaulted_policy,
                hires=[hire(role="architect", write=["src/ui/**"])],
            ),
            "hires[0].write",
            "read_only_roles",
        )

    def test_rejects_write_outside_allowlist(self) -> None:
        self.assert_error(
            mission_with_hiring(
                policy=hiring_policy(), hires=[hire(write=["src/server/**"])]
            ),
            "hires[0].write[0]",
            "write_allowlist",
        )

    def test_accepts_write_inside_allowlist_prefix(self) -> None:
        mission = mission_with_hiring(
            policy=hiring_policy(),
            hires=[hire(write=["src/ui/pages/a.tsx"])],
        )
        self.assertEqual(validate_mission.validate(mission), [])

    def test_rejects_dismissed_without_dismissed_at(self) -> None:
        self.assert_error(
            mission_with_hiring(
                policy=hiring_policy(),
                hires=[hire(status="dismissed", dismissed_at=None)],
            ),
            "hires[0].dismissed_at",
            "dismissed",
        )

    def test_rejects_dismissed_at_on_active_hire(self) -> None:
        self.assert_error(
            mission_with_hiring(
                policy=hiring_policy(),
                hires=[hire(dismissed_at="2026-12-02T08:00:00+08:00")],
            ),
            "hires[0].dismissed_at",
            "unless",
        )

    def test_rejects_delivered_without_evidence(self) -> None:
        self.assert_error(
            mission_with_hiring(
                policy=hiring_policy(),
                hires=[hire(status="delivered", evidence=None)],
            ),
            "hires[0].evidence",
            "delivered",
        )

    def test_rejects_assignment_reference_to_unknown_task(self) -> None:
        self.assert_error(
            mission_with_hiring(
                policy=hiring_policy(),
                hires=[hire(assignment="TASK-999")],
                assignments=[task([])],
            ),
            "hires[0].assignment",
            "TASK-999",
        )

    def test_rejects_assignment_reference_without_assignments(self) -> None:
        self.assert_error(
            mission_with_hiring(
                policy=hiring_policy(), hires=[hire(assignment="TASK-001")]
            ),
            "hires[0].assignment",
            "assignments",
        )

    def test_rejects_owner_not_in_team_or_hires(self) -> None:
        self.assert_error(
            mission_with_hiring(
                policy=hiring_policy(),
                hires=[hire()],
                assignments=[task([], owner="UI-SPEC-99")],
            ),
            "assignments[0].owner",
            "UI-SPEC-99",
        )

    def test_rejects_nested_hiring_fields(self) -> None:
        nested_hires = hire()
        nested_hires["hires"] = []
        self.assert_error(
            mission_with_hiring(policy=hiring_policy(), hires=[nested_hires]),
            "hires[0]",
            "nested",
        )
        nested_subagent = hire()
        nested_subagent["subagents"] = []
        self.assert_error(
            mission_with_hiring(policy=hiring_policy(), hires=[nested_subagent]),
            "hires[0]",
            "nested",
            "subagents",
        )

    def test_schema_matches_validator_contract(self) -> None:
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        properties = schema["properties"]
        hire_schema = properties["hires"]["items"]
        policy_schema = properties["hiring_policy"]
        self.assertEqual(
            set(hire_schema["required"]),
            validate_mission.HIRE_REQUIRED,
            "schema and validator disagree",
        )
        self.assertIs(
            hire_schema["additionalProperties"],
            False,
            "schema and validator disagree",
        )
        self.assertEqual(
            set(policy_schema["required"]),
            validate_mission.HIRING_POLICY_REQUIRED,
            "schema and validator disagree",
        )
        self.assertIs(
            policy_schema["additionalProperties"],
            False,
            "schema and validator disagree",
        )


class FlowStewardValidationTest(_MissionTestCase):
    def test_accepts_manifest_with_steward_and_flow(self) -> None:
        self.assertEqual(validate_mission.validate(base_mission()), [])

    def test_accepts_legacy_manifest_without_steward(self) -> None:
        mission = base_mission()
        mission["team_manifest"].pop("steward")
        mission.pop("flow")
        self.assertEqual(validate_mission.validate(mission), [])

    def test_rejects_flow_without_steward(self) -> None:
        mission = base_mission()
        mission["team_manifest"].pop("steward")
        self.assert_error(mission, "flow requires team_manifest.steward")

    def test_rejects_approved_mission_with_steward_but_no_flow(self) -> None:
        mission = base_mission()
        mission.pop("flow")
        mission["status"] = "approved"
        mission["approval"] = {
            "required": True,
            "state": "approved",
            "approved_by": "human-owner",
        }
        self.assert_error(mission, "flow.dedup_check", "missing")

    def test_allows_draft_with_steward_and_no_flow(self) -> None:
        mission = base_mission()
        mission.pop("flow")
        self.assertEqual(validate_mission.validate(mission), [])

    def test_rejects_dedup_path_of_another_mission(self) -> None:
        mission = base_mission()
        mission["flow"] = flow_block(
            dedup_check="missions/OTHER-M-001/flow/DEDUP-CHECK-001.md"
        )
        self.assert_error(mission, "flow.dedup_check", "missions/DEMO-M-001/flow/")

    def test_rejects_absolute_dedup_path(self) -> None:
        mission = base_mission()
        mission["flow"] = flow_block(dedup_check="/tmp/DEDUP-CHECK-001.md")
        self.assert_error(mission, "flow.dedup_check", "absolute")

    def test_rejects_work_index_without_expected_name(self) -> None:
        mission = base_mission()
        mission["flow"] = flow_block(work_index="missions/index.md")
        self.assert_error(mission, "flow.work_index", "WORK-INDEX.md")

    def test_rejects_wip_out_of_range(self) -> None:
        mission = base_mission()
        mission["flow"] = flow_block(wip={"ready": 0, "delivery": 2, "review": 10})
        self.assert_error(mission, "flow.wip.ready", "between 1 and 9")
        self.assert_error(mission, "flow.wip.review", "between 1 and 9")

    def test_rejects_missing_wip_field(self) -> None:
        mission = base_mission()
        mission["flow"] = flow_block(wip={"ready": 3, "delivery": 2})
        self.assert_error(mission, "flow.wip.review", "between 1 and 9")

    def test_rejects_unknown_flow_field(self) -> None:
        mission = base_mission()
        mission["flow"] = flow_block(owner="ORCH-01")
        self.assert_error(mission, "flow", "unknown fields")

    def test_rejects_steward_id_collision(self) -> None:
        mission = base_mission()
        mission["team_manifest"]["review"] = "FLOW-01"
        self.assert_error(mission, "team agent IDs must be unique")

    def test_schema_matches_flow_contract(self) -> None:
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        properties = schema["properties"]
        flow_schema = properties["flow"]
        team_schema = properties["team_manifest"]
        self.assertEqual(
            set(flow_schema["required"]), validate_mission.FLOW_REQUIRED, "schema and validator disagree"
        )
        self.assertIs(flow_schema["additionalProperties"], False, "schema and validator disagree")
        self.assertEqual(
            set(flow_schema["properties"]["wip"]["required"]),
            set(validate_mission.WIP_REQUIRED),
            "schema and validator disagree",
        )
        self.assertEqual(
            set(flow_schema["properties"]["wip"]["properties"]),
            validate_mission.WIP_ALLOWED,
            "schema and validator disagree",
        )
        self.assertIn("steward", team_schema["properties"])
        self.assertNotIn("steward", team_schema["required"])


if __name__ == "__main__":
    unittest.main()
