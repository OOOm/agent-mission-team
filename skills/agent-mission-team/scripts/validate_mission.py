#!/usr/bin/env python3
"""Validate a Mission manifest using only the Python standard library."""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any

TOP_REQUIRED = {
    "schema_version", "mission_id", "title", "objective", "status", "locale",
    "repository", "mission_type", "risk_level", "autonomy", "scope",
    "team_manifest", "approval", "quality_gates", "acceptance",
}
TOP_ALLOWED = TOP_REQUIRED | {"created_at", "assignments"}
STATUSES = {"draft", "approved", "in-progress", "blocked", "review", "merged", "closed"}
PROVIDERS = {"github", "gitlab", "other"}
TYPES = {"feature", "bugfix", "security", "refactor", "migration", "release", "research"}
RISKS = {"low", "medium", "high", "critical"}
AUTONOMIES = {"A0", "A1", "A2", "A3"}

LOCALE_REQUIRED = {"user", "artifacts", "code_comments", "protocol_tokens", "timezone"}
LOCALE_ALLOWED = LOCALE_REQUIRED | {"date_format"}
REPOSITORY_ALLOWED = {"provider", "slug", "base_ref"}
SCOPE_ALLOWED = {"allowed_paths", "forbidden_paths", "non_goals"}
TEAM_ALLOWED = {
    "owner_agent", "discovery", "review", "parent_developer",
    "developer_subagents", "max_concurrent_agents", "max_recursion_depth",
    "communication_topology", "git_bus_required", "subagents_report_to",
    "branch_policy",
}
APPROVAL_ALLOWED = {"required", "state", "approved_by"}
GATES_ALLOWED = {"review_required", "ci_required", "post_merge_required", "commands"}
SUBAGENT_ALLOWED = {"id", "role"}
ASSIGNMENT_ALLOWED = {"id", "title", "owner", "skills"}
SKILL_ASSIGNMENT_ALLOWED = {"path", "mode", "reason"}
SKILL_MODES = {"read", "write"}
MAX_ASSIGNMENTS = 20
MAX_SKILLS_PER_ASSIGNMENT = 10


def is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def is_str_list(value: Any) -> bool:
    return isinstance(value, list) and all(isinstance(item, str) for item in value)


def check_dict(value: Any, where: str, errors: list[str]) -> dict:
    if isinstance(value, dict):
        return value
    errors.append(f"{where} must be an object")
    return {}


def check_unknown(value: Any, allowed: set[str], where: str, errors: list[str]) -> None:
    if isinstance(value, dict):
        unknown = sorted(set(value) - allowed)
        if unknown:
            errors.append(f"{where} has unknown fields: {unknown}")


def check_string(value: Any, where: str, errors: list[str]) -> None:
    if not isinstance(value, str) or not value:
        errors.append(f"{where} must be a non-empty string")


def check_created_at(value: Any, errors: list[str]) -> None:
    if value is None:
        return
    check_string(value, "created_at", errors)
    if not isinstance(value, str) or not value:
        return
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        errors.append("created_at must be an ISO-8601 timestamp")
        return
    if parsed.tzinfo is None:
        errors.append("created_at must include a timezone offset")


def check_skill_path(value: Any, where: str, errors: list[str]) -> None:
    if not isinstance(value, str) or not value:
        errors.append(f"{where} must be a non-empty string")
        return
    if value.startswith("/"):
        errors.append(f"{where} must be a repository-relative path, not an absolute path: {value!r}")
    elif "\\" in value:
        errors.append(f"{where} must be a repository-relative path without backslashes: {value!r}")
    elif ".." in value.split("/"):
        errors.append(f"{where} must be a repository-relative path without '..' segments: {value!r}")


def check_assignments(value: Any, approved_ids: set[str], errors: list[str]) -> None:
    if not isinstance(value, list):
        errors.append("assignments must be a list")
        return
    if not value:
        errors.append("assignments must be a non-empty array")
        return
    if len(value) > MAX_ASSIGNMENTS:
        errors.append(f"assignments must contain at most {MAX_ASSIGNMENTS} tasks (got {len(value)})")
    seen_ids: dict[str, int] = {}
    for index, task in enumerate(value):
        where = f"assignments[{index}]"
        if not isinstance(task, dict):
            errors.append(f"{where} must be an object")
            continue
        check_unknown(task, ASSIGNMENT_ALLOWED, where, errors)
        check_string(task.get("id"), f"{where}.id", errors)
        task_id = task.get("id")
        if isinstance(task_id, str) and task_id:
            if task_id in seen_ids:
                errors.append(f"{where}.id duplicates an earlier task id: {task_id!r}")
            else:
                seen_ids[task_id] = index
        check_string(task.get("title"), f"{where}.title", errors)
        if "owner" in task:
            owner = task.get("owner")
            check_string(owner, f"{where}.owner", errors)
            if isinstance(owner, str) and owner and owner not in approved_ids:
                errors.append(f"{where}.owner is not an approved team agent ID: {owner!r}")
        skills = task.get("skills")
        if not isinstance(skills, list):
            errors.append(f"{where}.skills must be a list")
            continue
        if len(skills) > MAX_SKILLS_PER_ASSIGNMENT:
            errors.append(f"{where}.skills must contain at most {MAX_SKILLS_PER_ASSIGNMENT} skills (got {len(skills)})")
        seen_paths: dict[str, int] = {}
        for skill_index, skill in enumerate(skills):
            skill_where = f"{where}.skills[{skill_index}]"
            if not isinstance(skill, dict):
                errors.append(f"{skill_where} must be an object")
                continue
            check_unknown(skill, SKILL_ASSIGNMENT_ALLOWED, skill_where, errors)
            check_skill_path(skill.get("path"), f"{skill_where}.path", errors)
            path = skill.get("path")
            if isinstance(path, str) and path:
                if path in seen_paths:
                    errors.append(f"{skill_where}.path duplicates an earlier skill in the same task: {path!r}")
                else:
                    seen_paths[path] = skill_index
            mode = skill.get("mode")
            if not isinstance(mode, str) or mode not in SKILL_MODES:
                errors.append(f"{skill_where}.mode must be 'read' or 'write'")
            check_string(skill.get("reason"), f"{skill_where}.reason", errors)


def validate(mission: dict) -> list[str]:
    errors: list[str] = []
    if not isinstance(mission, dict):
        return ["manifest must be a JSON object"]

    missing = sorted(TOP_REQUIRED - set(mission))
    if missing:
        errors.append(f"missing top-level fields: {missing}")
    check_unknown(mission, TOP_ALLOWED, "manifest", errors)

    if mission.get("schema_version") != 1:
        errors.append("schema_version must be 1")
    check_string(mission.get("mission_id"), "mission_id", errors)
    if isinstance(mission.get("mission_id"), str) and len(mission["mission_id"]) < 3:
        errors.append("mission_id must be at least 3 characters")
    check_string(mission.get("title"), "title", errors)
    check_string(mission.get("objective"), "objective", errors)
    if mission.get("status") not in STATUSES:
        errors.append("invalid status")
    if mission.get("mission_type") not in TYPES:
        errors.append("invalid mission_type")
    if mission.get("risk_level") not in RISKS:
        errors.append("invalid risk_level")
    if mission.get("autonomy") not in AUTONOMIES:
        errors.append("autonomy must be one of A0, A1, A2, A3")
    check_created_at(mission.get("created_at"), errors)

    locale = check_dict(mission.get("locale"), "locale", errors)
    check_unknown(locale, LOCALE_ALLOWED, "locale", errors)
    for field in sorted(LOCALE_REQUIRED):
        check_string(locale.get(field), f"locale.{field}", errors)
    if "date_format" in locale:
        check_string(locale.get("date_format"), "locale.date_format", errors)

    repo = check_dict(mission.get("repository"), "repository", errors)
    check_unknown(repo, REPOSITORY_ALLOWED, "repository", errors)
    if repo.get("provider") not in PROVIDERS:
        errors.append("repository.provider is invalid")
    for field in ("slug", "base_ref"):
        check_string(repo.get(field), f"repository.{field}", errors)

    scope = check_dict(mission.get("scope"), "scope", errors)
    check_unknown(scope, SCOPE_ALLOWED, "scope", errors)
    allowed_paths = scope.get("allowed_paths")
    if not isinstance(allowed_paths, list) or not allowed_paths:
        errors.append("scope.allowed_paths must be a non-empty list")
    elif not is_str_list(allowed_paths):
        errors.append("scope.allowed_paths must contain only strings")
    for field in ("forbidden_paths", "non_goals"):
        if not isinstance(scope.get(field), list):
            errors.append(f"scope.{field} must be a list")
        elif not is_str_list(scope.get(field)):
            errors.append(f"scope.{field} must contain only strings")

    team = check_dict(mission.get("team_manifest"), "team_manifest", errors)
    check_unknown(team, TEAM_ALLOWED, "team_manifest", errors)
    for field in ("owner_agent", "discovery", "review", "parent_developer"):
        check_string(team.get(field), f"team_manifest.{field}", errors)
    ids = [team.get("owner_agent"), team.get("discovery"), team.get("review"), team.get("parent_developer")]
    subagents = team.get("developer_subagents")
    if not isinstance(subagents, list):
        errors.append("team_manifest.developer_subagents must be a list")
        subagents = []
    for index, item in enumerate(subagents):
        where = f"team_manifest.developer_subagents[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{where} must be an object")
            continue
        check_unknown(item, SUBAGENT_ALLOWED, where, errors)
        check_string(item.get("id"), f"{where}.id", errors)
        check_string(item.get("role"), f"{where}.role", errors)
        if item.get("id"):
            ids.append(item["id"])
    nonempty_ids = [item for item in ids if isinstance(item, str) and item]
    if len(nonempty_ids) != len(set(nonempty_ids)):
        errors.append("team agent IDs must be unique")
    max_concurrent = team.get("max_concurrent_agents")
    if not is_int(max_concurrent) or max_concurrent < 1:
        errors.append("team_manifest.max_concurrent_agents must be a positive integer")
    if team.get("max_recursion_depth") not in (0, 1):
        errors.append("max_recursion_depth must be 0 or 1")
    if team.get("communication_topology") != "owner-agent-hub":
        errors.append("communication_topology must be owner-agent-hub")
    if team.get("git_bus_required") is not True:
        errors.append("git_bus_required must be true")
    if team.get("subagents_report_to") != "parent-developer":
        errors.append("subagents_report_to must be parent-developer")
    check_string(team.get("branch_policy"), "team_manifest.branch_policy", errors)

    approved_ids = set(nonempty_ids)
    if "assignments" in mission:
        check_assignments(mission["assignments"], approved_ids, errors)

    approval = check_dict(mission.get("approval"), "approval", errors)
    check_unknown(approval, APPROVAL_ALLOWED, "approval", errors)
    if approval.get("required") is not True:
        errors.append("approval.required must be true")
    if approval.get("state") not in {"pending", "approved", "rejected"}:
        errors.append("approval.state is invalid")
    approved_by = approval.get("approved_by")
    if approved_by is not None and (not isinstance(approved_by, str) or not approved_by):
        errors.append("approval.approved_by must be a non-empty string or null")
    if mission.get("status") != "draft" and approval.get("state") != "approved":
        errors.append("non-draft Mission requires approved Team Manifest")
    if approval.get("state") == "approved" and not approved_by:
        errors.append("approved Team Manifest requires approved_by")

    gates = check_dict(mission.get("quality_gates"), "quality_gates", errors)
    check_unknown(gates, GATES_ALLOWED, "quality_gates", errors)
    for field in ("review_required", "ci_required", "post_merge_required"):
        if not isinstance(gates.get(field), bool):
            errors.append(f"quality_gates.{field} must be boolean")
    commands = gates.get("commands")
    if commands is not None and not is_str_list(commands):
        errors.append("quality_gates.commands must be a list of strings")

    acceptance = mission.get("acceptance")
    if not isinstance(acceptance, list) or not acceptance:
        errors.append("acceptance must be a non-empty list")
    elif not all(isinstance(item, str) and item for item in acceptance):
        errors.append("acceptance must contain only non-empty strings")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", help="Path to mission.json")
    args = parser.parse_args()

    path = Path(args.manifest)
    try:
        mission = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}")
        return 2

    errors = validate(mission)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print(f"OK: {path}")
    print("Locale and Team Manifest are structurally valid.")
    if mission["approval"]["state"] != "approved":
        print("NOTE: Team Manifest is still pending user approval; do not spawn agents.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
