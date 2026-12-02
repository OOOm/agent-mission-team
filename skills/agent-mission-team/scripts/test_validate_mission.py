"""Unit tests for the optional assignments section of a Mission manifest."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import validate_mission  # noqa: E402

EXAMPLE_PATH = Path(__file__).resolve().parents[1] / "assets" / "examples" / "minimal-mission.json"


def base_mission() -> dict:
    mission = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
    mission.pop("assignments", None)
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


class AssignmentValidationTest(unittest.TestCase):
    def assert_error(self, mission: dict, *fragments: str) -> None:
        errors = validate_mission.validate(mission)
        self.assertTrue(errors, "expected validation errors")
        self.assertTrue(
            any(all(fragment in error for fragment in fragments) for error in errors),
            f"no error contained {fragments}: {errors}",
        )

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


if __name__ == "__main__":
    unittest.main()
