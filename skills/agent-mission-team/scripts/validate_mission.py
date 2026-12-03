#!/usr/bin/env python3
"""Validate a Mission manifest using only the Python standard library."""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any

TOP_REQUIRED = {
    "schema_version", "mission_id", "title", "objective", "status", "locale",
    "repository", "mission_type", "risk_level", "autonomy", "scope",
    "team_manifest", "approval", "quality_gates", "acceptance",
}
TOP_ALLOWED = TOP_REQUIRED | {"created_at", "assignments", "hiring_policy", "hires", "flow"}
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
    "owner_agent", "steward", "discovery", "review", "parent_developer",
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
ROLE_VOCABULARY = {"ui", "architect", "dba"}
DEFAULT_READ_ONLY_ROLES = {"architect", "dba"}
HIRE_STATUSES = {"active", "delivered", "dismissed"}
HIRING_POLICY_REQUIRED = {
    "enabled", "report_to", "max_active", "max_per_mission",
    "roles_allowed", "write_allowlist", "default_timebox_hours",
    "require_owner_for_exceptions",
}
HIRING_POLICY_ALLOWED = HIRING_POLICY_REQUIRED | {"read_only_roles"}
HIRE_REQUIRED = {"id", "role", "brief", "acceptance", "timebox_hours", "status"}
HIRE_ALLOWED = HIRE_REQUIRED | {"assignment", "read", "write", "evidence", "dismissed_at"}
NESTED_HIRING_FIELDS = {
    "hires", "hiring_policy", "subagents", "developer_subagents",
    "team_manifest", "assignments",
}
MAX_HIRES = 20
MAX_HIRE_PATHS = 10
MAX_WRITE_ALLOWLIST_PATHS = 20
MAX_POLICY_QUOTA = 20
MIN_HIRE_ID_LENGTH = 3
MAX_HIRE_ID_LENGTH = 32
MIN_TIMEBOX_HOURS = 1
MAX_TIMEBOX_HOURS = 40
HIRE_ID_RE = re.compile(r"^[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*$")
BRIEF_PATH_RE = re.compile(r"^missions/([A-Za-z0-9][A-Za-z0-9_-]*)/hires/HIRE-[0-9]{3}\.md$")
DEDUP_PATH_RE = re.compile(r"^missions/([A-Za-z0-9][A-Za-z0-9_-]*)/flow/DEDUP-CHECK-[0-9]{3}\.md$")
FLOW_ALLOWED = {"dedup_check", "work_index", "wip"}
FLOW_REQUIRED = {"dedup_check", "wip"}
WIP_ALLOWED = {"ready", "delivery", "review"}
WIP_REQUIRED = ("ready", "delivery", "review")
MAX_WIP = 9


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


def check_timestamp(value: Any, where: str, errors: list[str]) -> None:
    """Generalize the existing created_at timestamp check."""
    if value is None:
        return
    check_string(value, where, errors)
    if not isinstance(value, str) or not value:
        return
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        errors.append(f"{where} must be an ISO-8601 timestamp")
        return
    if parsed.tzinfo is None:
        errors.append(f"{where} must include a timezone offset")


def check_created_at(value: Any, errors: list[str]) -> None:
    check_timestamp(value, "created_at", errors)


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


def collect_assignment_ids(value: Any) -> set[str]:
    """Best-effort task-id set; tolerant of malformed assignments."""
    ids: set[str] = set()
    if isinstance(value, list):
        for item in value:
            if isinstance(item, dict):
                task_id = item.get("id")
                if isinstance(task_id, str) and task_id:
                    ids.add(task_id)
    return ids


def covered_by_allowlist(path: str, allowlist: list[str]) -> bool:
    """Conservative coverage: exact path, or a literal ``dir/**`` prefix.

    Patterns such as ``src/*/ui`` or ``**/ui/**`` never match. Rejecting too much
    is the safe direction for a write boundary.
    """
    for entry in allowlist:
        if path == entry:
            return True
        if entry.endswith("/**"):
            prefix = entry[:-3]
            if path == prefix or path.startswith(prefix + "/"):
                return True
    return False


def check_hiring_policy(policy: dict, errors: list[str]) -> dict:
    """Validate hiring_policy and return the values the hire rules depend on."""
    check_unknown(policy, HIRING_POLICY_ALLOWED, "hiring_policy", errors)
    missing = sorted(HIRING_POLICY_REQUIRED - set(policy))
    if missing:
        errors.append(f"hiring_policy is missing required fields: {missing}")

    if "enabled" in policy and not isinstance(policy.get("enabled"), bool):
        errors.append("hiring_policy.enabled must be a boolean")
    if policy.get("report_to") != "owner-agent":
        errors.append("hiring_policy.report_to must be 'owner-agent'")
    if policy.get("require_owner_for_exceptions") is not True:
        errors.append("hiring_policy.require_owner_for_exceptions must be true")

    max_active = policy.get("max_active")
    if not is_int(max_active) or not (1 <= max_active <= MAX_POLICY_QUOTA):
        errors.append("hiring_policy.max_active must be a positive integer")
        max_active = None
    max_per_mission = policy.get("max_per_mission")
    if not is_int(max_per_mission) or not (1 <= max_per_mission <= MAX_POLICY_QUOTA):
        errors.append("hiring_policy.max_per_mission must be a positive integer")
        max_per_mission = None
    if max_active is not None and max_per_mission is not None and max_active > max_per_mission:
        errors.append(
            f"hiring_policy.max_active ({max_active}) must not exceed "
            f"hiring_policy.max_per_mission ({max_per_mission})"
        )

    declared_roles = policy.get("roles_allowed")
    roles: list[str] = []
    if (
        not isinstance(declared_roles, list)
        or not declared_roles
        or not all(isinstance(item, str) and item for item in declared_roles)
        or len(set(declared_roles)) != len(declared_roles)
    ):
        errors.append("hiring_policy.roles_allowed must be a non-empty list of unique role tokens")
    if isinstance(declared_roles, list):
        supported = sorted(ROLE_VOCABULARY)
        for index, role in enumerate(declared_roles):
            if not isinstance(role, str) or not role:
                continue
            roles.append(role)
            if role not in ROLE_VOCABULARY:
                errors.append(
                    f"hiring_policy.roles_allowed[{index}] is not a supported role: "
                    f"{role!r} (supported: {supported})"
                )

    if "read_only_roles" not in policy:
        read_only_roles = set(DEFAULT_READ_ONLY_ROLES)
    else:
        declared_read_only = policy.get("read_only_roles")
        if (
            not isinstance(declared_read_only, list)
            or not all(isinstance(item, str) and item for item in declared_read_only)
            or len(set(declared_read_only)) != len(declared_read_only)
        ):
            errors.append("hiring_policy.read_only_roles must be a list of unique role tokens")
            read_only_roles = set()
        else:
            read_only_roles = set(declared_read_only)
            outside = sorted(read_only_roles - set(roles))
            if outside:
                errors.append(
                    "hiring_policy.read_only_roles must be a subset of "
                    f"hiring_policy.roles_allowed: {outside}"
                )

    declared_allowlist = policy.get("write_allowlist")
    allowlist: list[str] = []
    if not isinstance(declared_allowlist, list):
        errors.append("hiring_policy.write_allowlist must be a list of repository-relative paths")
    else:
        if len(declared_allowlist) > MAX_WRITE_ALLOWLIST_PATHS:
            errors.append(
                f"hiring_policy.write_allowlist must contain at most "
                f"{MAX_WRITE_ALLOWLIST_PATHS} paths (got {len(declared_allowlist)})"
            )
        for index, entry in enumerate(declared_allowlist):
            check_skill_path(entry, f"hiring_policy.write_allowlist[{index}]", errors)
            if isinstance(entry, str) and entry:
                allowlist.append(entry)

    default_timebox = policy.get("default_timebox_hours")
    if not is_int(default_timebox) or not (MIN_TIMEBOX_HOURS <= default_timebox <= MAX_TIMEBOX_HOURS):
        errors.append(
            f"hiring_policy.default_timebox_hours must be an integer between "
            f"{MIN_TIMEBOX_HOURS} and {MAX_TIMEBOX_HOURS}"
        )

    return {
        "enabled": policy.get("enabled"),
        "max_active": max_active,
        "max_per_mission": max_per_mission,
        "roles_allowed": roles,
        "read_only_roles": read_only_roles,
        "write_allowlist": allowlist,
    }


def check_hires(
    mission: dict,
    values: Any,
    team_ids: set[str],
    assignment_ids: set[str],
    policy: dict,
    errors: list[str],
) -> set[str]:
    """Validate hires and return the set of valid hire IDs."""
    hire_ids: set[str] = set()
    if not isinstance(values, list):
        errors.append("hires must be a list")
        return hire_ids
    if not values:
        errors.append("hires must be a non-empty array")
        return hire_ids
    if len(values) > MAX_HIRES:
        errors.append(f"hires must contain at most {MAX_HIRES} specialists (got {len(values)})")

    mission_id = mission.get("mission_id")
    if not isinstance(mission_id, str) or not mission_id:
        mission_id = ""
    roles_allowed = policy.get("roles_allowed") or []
    read_only_roles = policy.get("read_only_roles") or set()
    allowlist = policy.get("write_allowlist") or []

    seen_ids: dict[str, int] = {}
    active_count = 0
    for index, item in enumerate(values):
        where = f"hires[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{where} must be an object")
            continue

        nested = sorted(set(item) & NESTED_HIRING_FIELDS)
        if nested:
            errors.append(
                f"{where} must not contain nested hiring or subagent fields {nested}; "
                "specialists cannot hire or manage agents"
            )
        check_unknown(item, HIRE_ALLOWED | NESTED_HIRING_FIELDS, where, errors)
        missing = sorted(HIRE_REQUIRED - set(item))
        if missing:
            errors.append(f"{where} is missing required fields: {missing}")

        hire_id = item.get("id")
        check_string(hire_id, f"{where}.id", errors)
        if isinstance(hire_id, str) and hire_id:
            if HIRE_ID_RE.match(hire_id) and MIN_HIRE_ID_LENGTH <= len(hire_id) <= MAX_HIRE_ID_LENGTH:
                hire_ids.add(hire_id)
            else:
                errors.append(
                    f"{where}.id must be an uppercase token like 'UI-SPEC-01': {hire_id!r}"
                )
            if hire_id in seen_ids:
                errors.append(f"{where}.id duplicates an earlier hire id: {hire_id!r}")
            else:
                seen_ids[hire_id] = index
            if hire_id in team_ids:
                errors.append(
                    f"{where}.id collides with a team agent ID declared in "
                    f"team_manifest: {hire_id!r}"
                )

        role = item.get("role")
        check_string(role, f"{where}.role", errors)
        if isinstance(role, str) and role and roles_allowed and role not in roles_allowed:
            errors.append(f"{where}.role is not in hiring_policy.roles_allowed: {role!r}")

        brief = item.get("brief")
        check_skill_path(brief, f"{where}.brief", errors)
        if isinstance(brief, str) and brief:
            match = BRIEF_PATH_RE.match(brief)
            if match is None or match.group(1) != mission_id:
                errors.append(
                    f"{where}.brief must live under missions/{mission_id}/hires/ "
                    f"as HIRE-00x.md (got {brief!r})"
                )

        check_string(item.get("acceptance"), f"{where}.acceptance", errors)
        if "assignment" in item:
            check_string(item.get("assignment"), f"{where}.assignment", errors)

        for field in ("read", "write"):
            if field not in item:
                continue
            paths = item.get(field)
            if not isinstance(paths, list) or not all(isinstance(entry, str) for entry in paths):
                errors.append(f"{where}.{field} must be a list of repository-relative paths")
                continue
            if len(paths) > MAX_HIRE_PATHS:
                errors.append(
                    f"{where}.{field} must contain at most {MAX_HIRE_PATHS} paths (got {len(paths)})"
                )
            for path_index, path in enumerate(paths):
                check_skill_path(path, f"{where}.{field}[{path_index}]", errors)

        write_paths = item.get("write")
        if not isinstance(write_paths, list):
            write_paths = []
        if isinstance(role, str) and role in read_only_roles and write_paths:
            errors.append(
                f"{where}.write must be empty because role {role!r} is listed in "
                "hiring_policy.read_only_roles"
            )
        for path_index, path in enumerate(write_paths):
            if isinstance(path, str) and path and not covered_by_allowlist(path, allowlist):
                errors.append(
                    f"{where}.write[{path_index}] is not covered by "
                    f"hiring_policy.write_allowlist: {path!r}"
                )

        timebox = item.get("timebox_hours")
        if not is_int(timebox) or not (MIN_TIMEBOX_HOURS <= timebox <= MAX_TIMEBOX_HOURS):
            errors.append(
                f"{where}.timebox_hours must be an integer between "
                f"{MIN_TIMEBOX_HOURS} and {MAX_TIMEBOX_HOURS}"
            )

        status = item.get("status")
        if status not in HIRE_STATUSES:
            options = ", ".join(repr(option) for option in sorted(HIRE_STATUSES))
            errors.append(f"{where}.status must be one of {options}: {status!r}")
        if status == "active":
            active_count += 1

        dismissed_at = item.get("dismissed_at")
        if status == "dismissed":
            if dismissed_at is None:
                errors.append(
                    f"{where}.dismissed_at must be an ISO-8601 timestamp when "
                    "status is 'dismissed'"
                )
            else:
                check_timestamp(dismissed_at, f"{where}.dismissed_at", errors)
        elif dismissed_at is not None:
            errors.append(f"{where}.dismissed_at must be null unless status is 'dismissed'")

        evidence = item.get("evidence")
        if status == "delivered":
            if evidence is None:
                errors.append(
                    f"{where}.evidence must be a repository-relative path when "
                    "status is 'delivered'"
                )
            else:
                check_skill_path(evidence, f"{where}.evidence", errors)
        elif evidence is not None:
            errors.append(f"{where}.evidence must be null unless status is 'delivered'")

        assignment = item.get("assignment")
        if isinstance(assignment, str) and assignment:
            if "assignments" not in mission:
                errors.append(
                    f"{where}.assignment requires assignments to be declared in "
                    "the same manifest"
                )
            elif assignment not in assignment_ids:
                errors.append(
                    f"{where}.assignment does not reference a declared assignment id: "
                    f"{assignment!r}"
                )

    max_active = policy.get("max_active")
    if isinstance(max_active, int) and active_count > max_active:
        errors.append(
            f"hires has {active_count} active specialists, exceeding "
            f"hiring_policy.max_active ({max_active})"
        )
    max_per_mission = policy.get("max_per_mission")
    if isinstance(max_per_mission, int) and len(values) > max_per_mission:
        errors.append(
            f"hires has {len(values)} entries, exceeding "
            f"hiring_policy.max_per_mission ({max_per_mission})"
        )
    return hire_ids


def check_hiring(
    mission: dict,
    team_ids: set[str],
    assignment_ids: set[str],
    errors: list[str],
) -> set[str]:
    """Dispatch the hiring rules; both blocks stay optional."""
    has_hires = "hires" in mission
    has_policy = "hiring_policy" in mission
    if has_hires and not has_policy:
        errors.append("hires requires an approved hiring_policy in the same manifest")
        return set()
    if not has_hires and not has_policy:
        return set()

    raw_policy = mission.get("hiring_policy")
    if not isinstance(raw_policy, dict):
        errors.append("hiring_policy must be an object")
        return set()
    policy = check_hiring_policy(raw_policy, errors)

    if not has_hires:
        return set()
    if policy.get("enabled") is not True:
        errors.append(
            "hiring_policy.enabled is false but hires are declared; "
            "remove hires or enable the policy"
        )
    return check_hires(mission, mission.get("hires"), team_ids, assignment_ids, policy, errors)


def check_flow(mission: dict, team: dict, errors: list[str]) -> None:
    """Validate the optional resident Steward and its flow record."""
    steward = team.get("steward")
    declared = isinstance(steward, str) and bool(steward)
    if "flow" not in mission:
        if declared and mission.get("status") != "draft":
            errors.append(
                "team_manifest.steward is declared but flow.dedup_check is missing; "
                "record the dedup check before the Mission leaves draft"
            )
        return

    if not declared:
        errors.append("flow requires team_manifest.steward; declare the resident Steward first")

    flow = mission.get("flow")
    if not isinstance(flow, dict):
        errors.append("flow must be an object")
        return
    check_unknown(flow, FLOW_ALLOWED, "flow", errors)
    missing = sorted(FLOW_REQUIRED - set(flow))
    if missing:
        errors.append(f"flow is missing required fields: {missing}")

    mission_id = mission.get("mission_id")
    if not isinstance(mission_id, str) or not mission_id:
        mission_id = ""

    if "dedup_check" in flow:
        dedup = flow.get("dedup_check")
        check_skill_path(dedup, "flow.dedup_check", errors)
        if isinstance(dedup, str) and dedup:
            match = DEDUP_PATH_RE.match(dedup)
            if match is None or match.group(1) != mission_id:
                errors.append(
                    f"flow.dedup_check must live under missions/{mission_id}/flow/ "
                    f"as DEDUP-CHECK-00x.md (got {dedup!r})"
                )

    if "work_index" in flow:
        work_index = flow.get("work_index")
        check_skill_path(work_index, "flow.work_index", errors)
        if isinstance(work_index, str) and work_index and not work_index.endswith("WORK-INDEX.md"):
            errors.append(
                f"flow.work_index must point at a WORK-INDEX.md file (got {work_index!r})"
            )

    wip = flow.get("wip")
    if not isinstance(wip, dict):
        errors.append("flow.wip must be an object")
        return
    check_unknown(wip, WIP_ALLOWED, "flow.wip", errors)
    for field in WIP_REQUIRED:
        value = wip.get(field)
        if not is_int(value) or not (1 <= value <= MAX_WIP):
            errors.append(f"flow.wip.{field} must be an integer between 1 and {MAX_WIP}")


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
                errors.append(f"{where}.owner is not an approved team agent or hire ID: {owner!r}")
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
    if "steward" in team:
        check_string(team.get("steward"), "team_manifest.steward", errors)
    ids = [
        team.get("owner_agent"),
        team.get("steward"),
        team.get("discovery"),
        team.get("review"),
        team.get("parent_developer"),
    ]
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
    check_flow(mission, team, errors)
    assignment_ids = collect_assignment_ids(mission.get("assignments"))
    hire_ids = check_hiring(mission, approved_ids, assignment_ids, errors)
    if "assignments" in mission:
        check_assignments(mission["assignments"], approved_ids | hire_ids, errors)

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
