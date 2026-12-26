"""Unit tests for the optional assignments and hiring sections of a Mission manifest."""

from __future__ import annotations

import contextlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import check_delivery  # noqa: E402
import check_package  # noqa: E402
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


def approved_mission() -> dict:
    mission = base_mission()
    mission["status"] = "approved"
    mission["approval"] = {
        "required": True,
        "state": "approved",
        "approved_by": "human-owner",
    }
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

    def assert_error_under(self, mission: dict, root: Path, *fragments: str) -> None:
        errors = validate_mission.validate(mission, root)
        self.assertTrue(errors, "expected validation errors")
        self.assertTrue(
            any(all(fragment in error for fragment in fragments) for error in errors),
            f"no error contained {fragments}: {errors}",
        )


class EnumGuardTest(_MissionTestCase):
    def test_non_string_status_reports_an_error_instead_of_raising(self) -> None:
        mission = base_mission()
        mission["status"] = ["draft"]
        self.assert_error(mission, "status", "must be a string")

    def test_non_string_enum_fields_are_reported(self) -> None:
        cases = {
            "mission_type": {"type": "bugfix"},
            "risk_level": 3,
            "autonomy": ["A1"],
        }
        for field, value in cases.items():
            with self.subTest(field=field):
                mission = base_mission()
                mission[field] = value
                self.assert_error(mission, field, "must be a string")

    def test_non_string_repository_provider_is_reported(self) -> None:
        mission = base_mission()
        mission["repository"]["provider"] = ["github"]
        self.assert_error(mission, "repository.provider", "must be a string")

    def test_non_string_approval_state_is_reported(self) -> None:
        mission = base_mission()
        mission["approval"]["state"] = {"state": "approved"}
        self.assert_error(mission, "approval.state", "must be a string")

    def test_non_string_hire_status_is_reported(self) -> None:
        mission = mission_with_hiring(
            policy=hiring_policy(), hires=[hire(status=["active"])]
        )
        self.assert_error(mission, "hires[0].status", "must be a string")

    def test_boolean_and_float_schema_version_are_rejected(self) -> None:
        for value in (True, 1.0, 0.0, "1"):
            with self.subTest(value=value):
                mission = base_mission()
                mission["schema_version"] = value
                self.assert_error(mission, "schema_version", "integer 1")

    def test_boolean_and_float_recursion_depth_are_rejected(self) -> None:
        for value in (True, 0.0, 0.5, "1"):
            with self.subTest(value=value):
                mission = base_mission()
                mission["team_manifest"]["max_recursion_depth"] = value
                self.assert_error(mission, "max_recursion_depth")


class MissionIdTest(_MissionTestCase):
    def mission_with_id(self, mission_id: str) -> dict:
        mission = base_mission()
        mission["mission_id"] = mission_id
        mission["flow"]["dedup_check"] = (
            f"missions/{mission_id}/flow/DEDUP-CHECK-001.md"
        )
        return mission

    def test_accepts_safe_ids(self) -> None:
        for value in ("ATO-2026-014", "abc", "A1_2", "x" * 64):
            with self.subTest(value=value):
                self.assertEqual(
                    validate_mission.validate(self.mission_with_id(value)), []
                )

    def test_rejects_traversal_and_invalid_tokens(self) -> None:
        for value in (
            "../../tmp/pwn",
            "a/b",
            "A B",
            "C:\\x",
            "-bad",
            "..",
            "a",
            "a" * 65,
        ):
            with self.subTest(value=value):
                self.assert_error(self.mission_with_id(value), "mission_id")

    def test_init_refuses_invalid_mission_id_without_writing(self) -> None:
        init = Path(__file__).resolve().parent / "init_mission.py"
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "mission"
            command = [
                sys.executable,
                str(init),
                "--out", str(out),
                "--mission-id", "../../tmp/pwn",
                "--title", "Smoke Mission",
                "--objective", "Prove the initializer refuses unsafe ids.",
                "--repository", "example/project",
                "--platform", "github",
                "--mission-type", "feature",
                "--allowed-path", "src",
                "--acceptance", "the initializer refuses to write",
                "--user-locale", "zh-CN",
                "--timezone", "Asia/Shanghai",
            ]
            result = subprocess.run(command, text=True, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("refusing to write an invalid Mission manifest", result.stderr)
            self.assertFalse(out.exists(), "init must not create the output directory")
            self.assertEqual(sorted(Path(tmp).iterdir()), [])

    def test_cli_rejects_manifest_in_mismatched_directory(self) -> None:
        validate = Path(__file__).resolve().parent / "validate_mission.py"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = root / "missions" / "OTHER-M-001" / "mission.json"
            manifest.parent.mkdir(parents=True)
            manifest.write_text(
                EXAMPLE_PATH.read_text(encoding="utf-8"), encoding="utf-8"
            )
            gate = root / "missions" / "DEMO-M-001" / "flow" / "DEDUP-CHECK-001.md"
            gate.parent.mkdir(parents=True)
            gate.write_text("Draft gate file.\n", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(validate), str(manifest), "--root", str(root)],
                text=True,
                capture_output=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("must match its directory name", result.stdout)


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


class GateFileTest(_MissionTestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)

    def write(self, relative: str, text: str) -> Path:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def approved_mission(self) -> dict:
        mission = base_mission()
        mission["status"] = "approved"
        mission["approval"] = {
            "required": True,
            "state": "approved",
            "approved_by": "human-owner",
        }
        return mission

    def filled_gate(self, verdict: str = "new", checked_at: str = "2026-12-03T14:41:50+08:00") -> str:
        return (
            "[ROLE=STEWARD][TYPE=DEDUP-CHECK]\n"
            "Mission: DEMO-M-001\n"
            f"Verdict: {verdict}\n"
            f"Checked at: {checked_at}\n"
        )

    def gate_path(self) -> str:
        return "missions/DEMO-M-001/flow/DEDUP-CHECK-001.md"

    def test_structural_validation_stays_gate_free_by_default(self) -> None:
        self.assertEqual(validate_mission.validate(base_mission()), [])

    def test_missing_dedup_file_is_reported(self) -> None:
        self.assert_error_under(
            base_mission(), self.root, "flow.dedup_check", "existing file"
        )

    def test_draft_mission_with_empty_template_is_allowed(self) -> None:
        self.write(self.gate_path(), "# DEDUP-CHECK\n\n```text\nMission: DEMO-M-001\n```\n")
        self.assertEqual(validate_mission.validate(base_mission(), self.root), [])

    def test_approved_mission_with_empty_template_is_rejected(self) -> None:
        self.write(self.gate_path(), "# DEDUP-CHECK\n")
        self.assert_error_under(
            self.approved_mission(), self.root, "flow.dedup_check", "Verdict"
        )

    def test_approved_mission_with_filled_verdict_passes(self) -> None:
        self.write(self.gate_path(), self.filled_gate())
        self.assertEqual(
            validate_mission.validate(self.approved_mission(), self.root), []
        )

    def test_unknown_verdict_is_rejected(self) -> None:
        self.write(self.gate_path(), self.filled_gate(verdict="maybe"))
        self.assert_error_under(
            self.approved_mission(), self.root, "flow.dedup_check", "unknown Verdict"
        )

    def test_missing_checked_at_is_rejected(self) -> None:
        self.write(
            self.gate_path(),
            "[TYPE=DEDUP-CHECK]\nMission: DEMO-M-001\nVerdict: new\n",
        )
        self.assert_error_under(
            self.approved_mission(), self.root, "flow.dedup_check", "Checked at"
        )

    def test_invalid_checked_at_is_rejected(self) -> None:
        self.write(self.gate_path(), self.filled_gate(checked_at="last tuesday"))
        self.assert_error_under(
            self.approved_mission(), self.root, "flow.dedup_check", "invalid 'Checked at:'"
        )

    def test_gate_mission_line_must_match(self) -> None:
        self.write(
            self.gate_path(),
            "Mission: OTHER-M-001\nVerdict: new\nChecked at: 2026-12-03\n",
        )
        self.assert_error_under(
            self.approved_mission(), self.root, "flow.dedup_check", "records Mission"
        )

    def test_missing_hire_brief_is_reported(self) -> None:
        mission = mission_with_hiring(policy=hiring_policy(), hires=[hire()])
        self.assert_error_under(
            mission, self.root, "hires[0].brief", "existing file"
        )

    def test_delivered_hire_evidence_must_exist(self) -> None:
        self.write("missions/DEMO-M-001/hires/HIRE-001.md", "# HIRE-001\n")
        mission = mission_with_hiring(
            policy=hiring_policy(),
            hires=[
                hire(
                    status="delivered",
                    evidence="missions/DEMO-M-001/evidence/EVIDENCE-001.md",
                )
            ],
        )
        self.assert_error_under(
            mission, self.root, "hires[0].evidence", "existing file"
        )

    def test_repo_path_refuses_escapes(self) -> None:
        errors: list[str] = []
        self.assertIsNone(
            validate_mission.repo_path("../outside", "flow.dedup_check", self.root, errors)
        )
        self.assertIn("outside the repository root", errors[0])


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


class SchemaCheckerTest(unittest.TestCase):
    def setUp(self) -> None:
        self.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        self.example = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))

    def errors_for(self, mutate) -> list[str]:
        document = json.loads(json.dumps(self.example))
        mutate(document)
        return check_package.schema_errors(self.schema, document)

    def assert_schema_error(self, mutate, *fragments: str) -> None:
        errors = self.errors_for(mutate)
        self.assertTrue(errors, "expected schema errors")
        self.assertTrue(
            any(all(fragment in error for fragment in fragments) for error in errors),
            f"no error contained {fragments}: {errors}",
        )

    def test_example_matches_schema(self) -> None:
        self.assertEqual(check_package.schema_errors(self.schema, self.example), [])

    def test_boolean_schema_version_is_rejected(self) -> None:
        self.assert_schema_error(
            lambda mission: mission.update(schema_version=True), "schema_version"
        )

    def test_mission_id_pattern_and_length(self) -> None:
        self.assert_schema_error(
            lambda mission: mission.update(mission_id="a/b"), "mission_id"
        )
        self.assert_schema_error(
            lambda mission: mission.update(mission_id="a" * 65), "mission_id"
        )

    def test_scope_paths_reject_drive_letters_and_absolute_paths(self) -> None:
        self.assert_schema_error(
            lambda mission: mission["scope"].update(
                allowed_paths=["C:/Windows/x.dll"]
            ),
            "scope.allowed_paths[0]",
        )
        self.assert_schema_error(
            lambda mission: mission["scope"].update(forbidden_paths=["/etc/passwd"]),
            "scope.forbidden_paths[0]",
        )

    def test_duplicate_roles_are_rejected(self) -> None:
        self.assert_schema_error(
            lambda mission: mission.update(
                hiring_policy=hiring_policy(roles_allowed=["ui", "ui"])
            ),
            "roles_allowed",
            "duplicate",
        )

    def test_assignment_count_bound(self) -> None:
        self.assert_schema_error(
            lambda mission: mission.update(
                assignments=[
                    task([], task_id=f"TASK-{index:03d}", title="task")
                    for index in range(21)
                ]
            ),
            "assignments",
            "maxItems",
        )

    def test_wip_upper_bound(self) -> None:
        self.assert_schema_error(
            lambda mission: mission["flow"]["wip"].update(ready=10),
            "flow.wip.ready",
            "maximum",
        )

    def test_date_time_format(self) -> None:
        self.assert_schema_error(
            lambda mission: mission.update(created_at="yesterday"), "created_at"
        )

    def test_unknown_schema_keyword_fails_closed(self) -> None:
        schema = {"type": "object", "properties": {}, "$ref": "#/$defs/x"}
        with contextlib.redirect_stdout(io.StringIO()) as output:
            with self.assertRaises(SystemExit):
                check_package.assert_supported_schema(schema)
        self.assertIn("does not implement", output.getvalue())

    def test_invalid_pattern_fails_closed(self) -> None:
        schema = {"type": "string", "pattern": "("}
        with contextlib.redirect_stdout(io.StringIO()) as output:
            with self.assertRaises(SystemExit):
                check_package.schema_errors(schema, "any value")
        self.assertIn("not a valid regular expression", output.getvalue())


class SchemaValidatorParityTest(unittest.TestCase):
    def setUp(self) -> None:
        self.properties = json.loads(
            SCHEMA_PATH.read_text(encoding="utf-8")
        )["properties"]

    def test_enum_sets_match_validator_constants(self) -> None:
        self.assertEqual(
            set(self.properties["status"]["enum"]), validate_mission.STATUSES
        )
        self.assertEqual(
            set(self.properties["mission_type"]["enum"]), validate_mission.TYPES
        )
        self.assertEqual(
            set(self.properties["risk_level"]["enum"]), validate_mission.RISKS
        )
        self.assertEqual(
            set(self.properties["autonomy"]["enum"]), validate_mission.AUTONOMIES
        )
        self.assertEqual(
            set(self.properties["repository"]["properties"]["provider"]["enum"]),
            validate_mission.PROVIDERS,
        )
        self.assertEqual(
            set(
                self.properties["hires"]["items"]["properties"]["status"]["enum"]
            ),
            validate_mission.HIRE_STATUSES,
        )
        self.assertEqual(
            set(
                self.properties["assignments"]["items"]["properties"]["skills"][
                    "items"
                ]["properties"]["mode"]["enum"]
            ),
            validate_mission.SKILL_MODES,
        )
        self.assertEqual(
            set(
                self.properties["hiring_policy"]["properties"]["roles_allowed"][
                    "items"
                ]["enum"]
            ),
            validate_mission.ROLE_VOCABULARY,
        )
        self.assertEqual(
            set(self.properties["approval"]["properties"]["state"]["enum"]),
            {"pending", "approved", "rejected"},
        )

    def test_mission_id_pattern_matches_validator(self) -> None:
        mission_id = self.properties["mission_id"]
        self.assertEqual(mission_id["pattern"], validate_mission.MISSION_ID_RE.pattern)
        self.assertEqual(
            mission_id["minLength"], validate_mission.MIN_MISSION_ID_LENGTH
        )
        self.assertEqual(
            mission_id["maxLength"], validate_mission.MAX_MISSION_ID_LENGTH
        )


class RootResolutionTest(_MissionTestCase):
    def test_layout_beats_a_stray_git_directory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            mission_dir = root / "missions" / "SYN-001"
            (mission_dir / ".git").mkdir(parents=True)
            manifest = mission_dir / "mission.json"
            manifest.write_text("{}", encoding="utf-8")
            self.assertEqual(
                validate_mission.detect_root(manifest, None), root.resolve()
            )

    def test_stray_git_cannot_hide_an_empty_real_gate(self) -> None:
        validate = Path(__file__).resolve().parent / "validate_mission.py"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            mission_dir = root / "missions" / "SYN-001"
            (mission_dir / ".git").mkdir(parents=True)
            mission = approved_mission()
            mission["mission_id"] = "SYN-001"
            mission["flow"] = {
                "dedup_check": "missions/SYN-001/flow/DEDUP-CHECK-001.md",
                "wip": {"ready": 3, "delivery": 2, "review": 2},
            }
            manifest = mission_dir / "mission.json"
            manifest.write_text(json.dumps(mission), encoding="utf-8")
            real_gate = mission_dir / "flow" / "DEDUP-CHECK-001.md"
            real_gate.parent.mkdir(parents=True)
            real_gate.write_text(
                "# DEDUP-CHECK\n\n```text\nMission: SYN-001\n```\n", encoding="utf-8"
            )
            shadow = mission_dir / "missions" / "SYN-001" / "flow" / "DEDUP-CHECK-001.md"
            shadow.parent.mkdir(parents=True)
            shadow.write_text(
                "Mission: SYN-001\nVerdict: new\nChecked at: 2026-12-03\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [sys.executable, str(validate), str(manifest)],
                text=True,
                capture_output=True,
            )
            self.assertEqual(
                result.returncode, 1, result.stdout + result.stderr
            )
            self.assertIn("Verdict", result.stdout)
            self.assertNotIn("Traceback", result.stdout + result.stderr)
            self.assert_error_under(mission, root, "flow.dedup_check", "Verdict")


class RootOptionTest(_MissionTestCase):
    def test_root_must_contain_the_manifest(self) -> None:
        validate = Path(__file__).resolve().parent / "validate_mission.py"
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as other:
            root = Path(tmp)
            manifest = root / "fixtures" / "ROOT-M-001" / "mission.json"
            manifest.parent.mkdir(parents=True)
            mission = base_mission()
            mission["mission_id"] = "ROOT-M-001"
            mission.pop("flow")
            mission["team_manifest"].pop("steward")
            manifest.write_text(json.dumps(mission), encoding="utf-8")

            result = subprocess.run(
                [sys.executable, str(validate), str(manifest), "--root", other],
                text=True,
                capture_output=True,
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("does not contain the manifest", result.stdout)

            result = subprocess.run(
                [sys.executable, str(validate), str(manifest), "--root", str(root)],
                text=True,
                capture_output=True,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


class StandardLayoutRootTest(_MissionTestCase):
    def test_root_pointing_inside_the_layout_is_refused(self) -> None:
        validate = Path(__file__).resolve().parent / "validate_mission.py"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            mission_dir = root / "missions" / "SYN-002"
            mission = approved_mission()
            mission["mission_id"] = "SYN-002"
            mission["flow"] = {
                "dedup_check": "missions/SYN-002/flow/DEDUP-CHECK-001.md",
                "wip": {"ready": 3, "delivery": 2, "review": 2},
            }
            manifest = mission_dir / "mission.json"
            mission_dir.mkdir(parents=True)
            manifest.write_text(json.dumps(mission), encoding="utf-8")
            real_gate = mission_dir / "flow" / "DEDUP-CHECK-001.md"
            real_gate.parent.mkdir(parents=True)
            real_gate.write_text(
                "# DEDUP-CHECK\n\n```text\nMission: SYN-002\n```\n", encoding="utf-8"
            )
            shadow = mission_dir / "missions" / "SYN-002" / "flow" / "DEDUP-CHECK-001.md"
            shadow.parent.mkdir(parents=True)
            shadow.write_text(
                "Mission: SYN-002\nVerdict: new\nChecked at: 2026-12-03\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [sys.executable, str(validate), str(manifest), "--root", str(mission_dir)],
                text=True,
                capture_output=True,
            )
            self.assertEqual(
                result.returncode, 2, result.stdout + result.stderr
            )
            self.assertIn(
                "must be the repository root that contains missions/", result.stdout
            )

            for extra in (["--root", str(root)], []):
                with self.subTest(args=extra):
                    result = subprocess.run(
                        [sys.executable, str(validate), str(manifest), *extra],
                        text=True,
                        capture_output=True,
                    )
                    self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                    self.assertIn("Verdict", result.stdout)

    def test_root_equal_to_layout_root_matches_the_default(self) -> None:
        validate = Path(__file__).resolve().parent / "validate_mission.py"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            mission = base_mission()
            mission["mission_id"] = "ROOT-M-002"
            mission["flow"]["dedup_check"] = "missions/ROOT-M-002/flow/DEDUP-CHECK-001.md"
            manifest = root / "missions" / "ROOT-M-002" / "mission.json"
            manifest.parent.mkdir(parents=True)
            manifest.write_text(json.dumps(mission), encoding="utf-8")
            gate = root / "missions" / "ROOT-M-002" / "flow" / "DEDUP-CHECK-001.md"
            gate.parent.mkdir(parents=True)
            gate.write_text("# DEDUP-CHECK\n", encoding="utf-8")

            for extra in (["--root", str(root)], []):
                with self.subTest(args=extra):
                    result = subprocess.run(
                        [sys.executable, str(validate), str(manifest), *extra],
                        text=True,
                        capture_output=True,
                    )
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    self.assertNotIn("gate checks skipped", result.stdout)


class TrailingNewlineTest(_MissionTestCase):
    def test_validator_rejects_trailing_newline_in_mission_id(self) -> None:
        mission = base_mission()
        mission["mission_id"] = "DEMO-M-001\n"
        self.assert_error(mission, "mission_id")

    def test_schema_rejects_trailing_newline_in_mission_id(self) -> None:
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        example = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
        example["mission_id"] = example["mission_id"] + "\n"
        errors = check_package.schema_errors(schema, example)
        self.assertTrue(any("mission_id" in error for error in errors), errors)

    def test_init_rejects_trailing_newline_in_mission_id(self) -> None:
        init = Path(__file__).resolve().parent / "init_mission.py"
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "mission"
            command = [
                sys.executable,
                str(init),
                "--out", str(out),
                "--mission-id", "ATO-2026-014\n",
                "--title", "Smoke",
                "--objective", "O",
                "--repository", "example/project",
                "--platform", "github",
                "--mission-type", "feature",
                "--allowed-path", "src",
                "--acceptance", "ok",
                "--user-locale", "zh-CN",
                "--timezone", "Asia/Shanghai",
                "--no-steward",
            ]
            result = subprocess.run(command, text=True, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("refusing to write an invalid Mission manifest", result.stderr)
            self.assertFalse(out.exists())

    def test_path_and_hire_regexes_reject_trailing_newline(self) -> None:
        mission = base_mission()
        mission["flow"] = flow_block(
            dedup_check="missions/DEMO-M-001/flow/DEDUP-CHECK-001.md\n"
        )
        self.assert_error(mission, "flow.dedup_check", "missions/DEMO-M-001/flow/")

        mission = mission_with_hiring(
            policy=hiring_policy(),
            hires=[hire(brief="missions/DEMO-M-001/hires/HIRE-001.md\n")],
        )
        self.assert_error(mission, "hires[0].brief", "missions/DEMO-M-001/hires/")

        mission = mission_with_hiring(
            policy=hiring_policy(), hires=[hire(hire_id="UI-SPEC-01\n")]
        )
        self.assert_error(mission, "hires[0].id", "uppercase")


class GateDecodingTest(_MissionTestCase):
    def test_binary_gate_file_is_an_error_not_a_traceback(self) -> None:
        validate = Path(__file__).resolve().parent / "validate_mission.py"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            mission = approved_mission()
            manifest = root / "missions" / "DEMO-M-001" / "mission.json"
            manifest.parent.mkdir(parents=True)
            manifest.write_text(json.dumps(mission), encoding="utf-8")
            gate = root / "missions" / "DEMO-M-001" / "flow" / "DEDUP-CHECK-001.md"
            gate.parent.mkdir(parents=True)
            gate.write_bytes(b"\xff\xfe\x00binary")

            errors = validate_mission.validate(mission, root)
            self.assertTrue(
                any("cannot be read as UTF-8" in error for error in errors), errors
            )
            result = subprocess.run(
                [sys.executable, str(validate), str(manifest)],
                text=True,
                capture_output=True,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("cannot be read as UTF-8", result.stdout)
            self.assertNotIn("Traceback", result.stdout + result.stderr)

    def test_nul_in_evidence_path_is_an_error_not_a_traceback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            mission = mission_with_hiring(
                policy=hiring_policy(),
                hires=[
                    hire(
                        status="delivered",
                        evidence="missions/DEMO-M-001/evidence/EVIDENCE-001.md\u0000",
                    )
                ],
            )
            brief = root / "missions/DEMO-M-001/hires/HIRE-001.md"
            brief.parent.mkdir(parents=True)
            brief.write_text("# HIRE-001\n", encoding="utf-8")
            errors = validate_mission.validate(mission, root)
            self.assertTrue(
                any(
                    "hires[0].evidence" in error and "cannot be resolved" in error
                    for error in errors
                ),
                errors,
            )


class ScopePathTest(_MissionTestCase):
    def test_rejects_absolute_and_drive_letter_scope_paths(self) -> None:
        for field, value in (
            ("allowed_paths", ["/"]),
            ("allowed_paths", ["C:/Windows/x"]),
            ("forbidden_paths", ["/etc/passwd"]),
        ):
            with self.subTest(field=field, value=value):
                mission = base_mission()
                mission["scope"][field] = value
                self.assert_error(mission, f"scope.{field}[0]")


class IssueP03ReproTest(_MissionTestCase):
    def test_issue_repro_missing_gate_is_red(self) -> None:
        """逐字复刻 issue #2 的 P0-3 复现（init --out <tmp>/m，非标准布局）。"""
        init = Path(__file__).resolve().parent / "init_mission.py"
        validate = Path(__file__).resolve().parent / "validate_mission.py"
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "m"
            command = [
                sys.executable,
                str(init),
                "--out", str(out),
                "--mission-id", "GATE-TEST-001",
                "--title", "T",
                "--objective", "O",
                "--repository", "a/b",
                "--platform", "github",
                "--mission-type", "feature",
                "--allowed-path", "src",
                "--acceptance", "ok",
                "--user-locale", "zh-CN",
                "--timezone", "Asia/Shanghai",
                "--team",
            ]
            result = subprocess.run(
                command, text=True, capture_output=True, cwd=tmp
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            shutil.rmtree(out / "flow")
            manifest = out / "mission.json"
            mission = json.loads(manifest.read_text(encoding="utf-8"))
            mission["flow"]["dedup_check"] = (
                "missions/GATE-TEST-001/flow/DEDUP-CHECK-999.md"
            )
            manifest.write_text(json.dumps(mission), encoding="utf-8")

            result = subprocess.run(
                [sys.executable, str(validate), str(manifest)],
                text=True,
                capture_output=True,
                cwd=tmp,
            )
            self.assertEqual(
                result.returncode, 1, result.stdout + result.stderr
            )
            self.assertIn("existing file", result.stdout)
            self.assertNotIn("Traceback", result.stdout + result.stderr)

    def test_init_output_in_standard_layout_passes_immediately(self) -> None:
        """防误伤：标准布局下 init 的产物带自有 gate，应立即通过。"""
        init = Path(__file__).resolve().parent / "init_mission.py"
        validate = Path(__file__).resolve().parent / "validate_mission.py"
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "missions" / "INIT-M-001"
            command = [
                sys.executable,
                str(init),
                "--out", str(out),
                "--mission-id", "INIT-M-001",
                "--title", "T",
                "--objective", "O",
                "--repository", "a/b",
                "--platform", "github",
                "--mission-type", "feature",
                "--allowed-path", "src",
                "--acceptance", "ok",
                "--user-locale", "zh-CN",
                "--timezone", "Asia/Shanghai",
                "--team",
            ]
            result = subprocess.run(
                command, text=True, capture_output=True, cwd=tmp
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertTrue((out / "flow" / "DEDUP-CHECK-001.md").is_file())

            result = subprocess.run(
                [sys.executable, str(validate), str(out / "mission.json")],
                text=True,
                capture_output=True,
                cwd=tmp,
            )
            self.assertEqual(
                result.returncode, 0, result.stdout + result.stderr
            )
            self.assertIn("OK:", result.stdout)
            self.assertNotIn("gate checks skipped", result.stdout)


def solo_mission() -> dict:
    """A v0.8 default-shape Mission: no team_manifest, solo execution with one loop log."""
    mission = base_mission()
    mission.pop("flow", None)
    mission.pop("team_manifest", None)
    mission["execution"] = {
        "mode": "solo",
        "timebox_minutes": 60,
        "max_attempts": 2,
        "loop_log": "missions/DEMO-M-001/LOOP-LOG.md",
        "delegations": [
            {"id": "EXPLORE-01", "purpose": "explore", "done_when": "list all call sites"}
        ],
    }
    return mission


class SoloExecutionTest(_MissionTestCase):
    def test_solo_manifest_without_team_manifest_is_valid(self) -> None:
        self.assertEqual(validate_mission.validate(solo_mission()), [])

    def test_team_manifest_is_optional_without_execution_block(self) -> None:
        mission = base_mission()
        mission.pop("team_manifest", None)
        mission.pop("flow", None)
        self.assertEqual(validate_mission.validate(mission), [])

    def test_team_mode_requires_team_manifest(self) -> None:
        mission = solo_mission()
        mission["execution"]["mode"] = "team"
        self.assert_error(mission, "execution.mode team requires team_manifest")

    def test_execution_mode_enum(self) -> None:
        mission = solo_mission()
        mission["execution"]["mode"] = "swarm"
        self.assert_error(mission, "execution.mode")

    def test_execution_timebox_and_attempt_bounds(self) -> None:
        for field, value in (("timebox_minutes", 0), ("timebox_minutes", 481), ("timebox_minutes", True), ("max_attempts", 0), ("max_attempts", 6)):
            with self.subTest(field=field, value=value):
                mission = solo_mission()
                mission["execution"][field] = value
                self.assert_error(mission, f"execution.{field}")

    def test_execution_loop_log_must_match_mission_id(self) -> None:
        for value in ("missions/OTHER/LOOP-LOG.md", "/tmp/LOOP-LOG.md", "missions/DEMO-M-001/loop-log.md"):
            with self.subTest(value=value):
                mission = solo_mission()
                mission["execution"]["loop_log"] = value
                self.assert_error(mission, "execution.loop_log")

    def test_delegation_shape_and_purpose(self) -> None:
        mission = solo_mission()
        mission["execution"]["delegations"][0]["purpose"] = "chat"
        self.assert_error(mission, "execution.delegations[0].purpose")

        mission = solo_mission()
        mission["execution"]["delegations"][0].pop("done_when")
        self.assert_error(mission, "execution.delegations[0].done_when")

    def test_delegation_ids_unique_and_paths_relative(self) -> None:
        mission = solo_mission()
        mission["execution"]["delegations"].append(dict(mission["execution"]["delegations"][0]))
        self.assert_error(mission, "duplicates an earlier delegation id")

        mission = solo_mission()
        mission["execution"]["delegations"][0]["paths"] = ["../outside"]
        self.assert_error(mission, "execution.delegations[0].paths[0]")

    def test_delegations_capped_at_eight(self) -> None:
        mission = solo_mission()
        mission["execution"]["delegations"] = [
            {"id": f"EXPLORE-{index}", "purpose": "explore", "done_when": "summary"}
            for index in range(9)
        ]
        self.assert_error(mission, "execution.delegations", "at most")

    def test_unknown_execution_fields_are_rejected(self) -> None:
        mission = solo_mission()
        mission["execution"]["parallel"] = True
        self.assert_error(mission, "execution", "unknown fields")

    def test_schema_matches_execution_contract(self) -> None:
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        self.assertNotIn("team_manifest", schema["required"])
        self.assertIn("team_manifest", schema["properties"])
        execution = schema["properties"]["execution"]["properties"]
        self.assertEqual(set(execution), validate_mission.EXECUTION_ALLOWED)
        self.assertEqual(
            set(execution["delegations"]["items"]["properties"]["purpose"]["enum"]),
            validate_mission.DELEGATION_PURPOSES,
        )
        self.assertEqual(
            set(execution["delegations"]["items"]["properties"]),
            validate_mission.DELEGATION_ALLOWED,
        )
        self.assertEqual(
            set(execution["delegations"]["items"]["required"]),
            {"id", "purpose", "done_when"},
        )
        self.assertEqual(execution["max_attempts"]["maximum"], validate_mission.MAX_ATTEMPTS)
        self.assertEqual(execution["timebox_minutes"]["maximum"], validate_mission.MAX_TIMEBOX_MINUTES)


class DeliveryCheckTest(_MissionTestCase):
    def test_covers_directory_prefix_and_glob(self) -> None:
        self.assertTrue(check_delivery.covers("src/a.py", ["src"]))
        self.assertTrue(check_delivery.covers("src/a.py", ["src/**"]))
        self.assertFalse(check_delivery.covers("srcx/a.py", ["src"]))

    def test_parse_loop_rows_reads_status_and_evidence(self) -> None:
        text = (
            "# Loop Log\n\n"
            "| Loop | Goal | Done when | Status | Attempts | Evidence / next | Time used |\n"
            "|---|---|---|---|---|---|---|\n"
            "| 1 | fix | pytest passes | PASS | 1 | EVIDENCE-001 | 8m |\n"
        )
        rows = check_delivery.parse_loop_rows(text)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["status"], "PASS")
        self.assertEqual(rows[0]["evidence / next"], "EVIDENCE-001")

    def test_closed_mission_with_pending_loop_is_rejected(self) -> None:
        import tempfile

        mission = solo_mission()
        mission["status"] = "closed"
        mission["approval"] = {"required": True, "state": "approved", "approved_by": "human-owner"}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "missions" / "DEMO-M-001").mkdir(parents=True)
            (root / "missions" / "DEMO-M-001" / "LOOP-LOG.md").write_text(
                "| Loop | Goal | Done when | Status | Attempts | Evidence / next | Time used |\n"
                "|---|---|---|---|---|---|---|\n"
                "| 1 | fix | pytest passes | FAIL | 2 | failed | 8m |\n",
                encoding="utf-8",
            )
            (root / "src").mkdir()
            (root / "src" / "a.py").write_text("x = 1\n", encoding="utf-8")
            errors = check_delivery.check_delivery(mission, root, base="HEAD")
            self.assertTrue(any("not PASS" in e for e in errors), errors)


class MemoryBackendTest(_MissionTestCase):
    def test_valid_hosted_and_local_memory(self) -> None:
        mission = solo_mission()
        mission["memory"] = {"backend": "github", "issue": 42}
        self.assertEqual(validate_mission.validate(approved := {**mission, "status": "approved", "approval": {"required": True, "state": "approved", "approved_by": "human-owner"}}), [])
        mission = solo_mission()
        mission["memory"] = {"backend": "local"}
        self.assertEqual(validate_mission.validate(mission), [])

    def test_hosted_requires_issue_once_approved(self) -> None:
        mission = solo_mission()
        mission["memory"] = {"backend": "github"}
        self.assertEqual(validate_mission.validate(mission), [])
        mission["status"] = "approved"
        mission["approval"] = {"required": True, "state": "approved", "approved_by": "human-owner"}
        self.assert_error(mission, "memory.issue")

    def test_backend_must_match_provider(self) -> None:
        mission = solo_mission()
        mission["memory"] = {"backend": "gitlab", "issue": 7}
        self.assert_error(mission, "memory.backend", "repository.provider")

    def test_local_forbids_issue(self) -> None:
        mission = solo_mission()
        mission["memory"] = {"backend": "local", "issue": 3}
        self.assert_error(mission, "memory.issue")

    def test_unknown_backend_and_field(self) -> None:
        mission = solo_mission()
        mission["memory"] = {"backend": "gitee"}
        self.assert_error(mission, "memory.backend")
        mission = solo_mission()
        mission["memory"] = {"backend": "local", "extra": 1}
        self.assert_error(mission, "memory", "unknown fields")

    def test_schema_matches_memory_contract(self) -> None:
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        memory = schema["properties"]["memory"]
        self.assertEqual(set(memory["properties"]), validate_mission.MEMORY_ALLOWED)
        self.assertEqual(set(memory["properties"]["backend"]["enum"]), validate_mission.MEMORY_BACKENDS)
        self.assertEqual(memory["required"], ["backend"])


if __name__ == "__main__":
    unittest.main()
