#!/usr/bin/env python3
"""Validate a Mission manifest using only the Python standard library."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

TOP_REQUIRED = {
    "schema_version", "mission_id", "title", "objective", "status", "locale",
    "repository", "mission_type", "risk_level", "scope", "team_manifest",
    "approval", "quality_gates", "acceptance",
}
STATUSES = {"draft", "approved", "in-progress", "blocked", "review", "merged", "closed"}
PROVIDERS = {"github", "gitlab", "other"}
TYPES = {"feature", "bugfix", "security", "refactor", "migration", "release", "research"}
RISKS = {"low", "medium", "high", "critical"}


def validate(mission: dict) -> list[str]:
    errors: list[str] = []
    missing = sorted(TOP_REQUIRED - set(mission))
    if missing:
        errors.append(f"missing top-level fields: {missing}")

    if mission.get("schema_version") != 1:
        errors.append("schema_version must be 1")
    if mission.get("status") not in STATUSES:
        errors.append("invalid status")
    if mission.get("mission_type") not in TYPES:
        errors.append("invalid mission_type")
    if mission.get("risk_level") not in RISKS:
        errors.append("invalid risk_level")

    locale = mission.get("locale", {})
    for field in ("user", "artifacts", "code_comments", "protocol_tokens", "timezone"):
        if not isinstance(locale.get(field), str) or not locale.get(field):
            errors.append(f"locale.{field} must be a non-empty string")

    repo = mission.get("repository", {})
    if repo.get("provider") not in PROVIDERS:
        errors.append("repository.provider is invalid")
    for field in ("slug", "base_ref"):
        if not isinstance(repo.get(field), str) or not repo.get(field):
            errors.append(f"repository.{field} must be a non-empty string")

    scope = mission.get("scope", {})
    if not isinstance(scope.get("allowed_paths"), list) or not scope.get("allowed_paths"):
        errors.append("scope.allowed_paths must be a non-empty list")
    for field in ("forbidden_paths", "non_goals"):
        if not isinstance(scope.get(field), list):
            errors.append(f"scope.{field} must be a list")

    team = mission.get("team_manifest", {})
    for field in ("owner_agent", "discovery", "review", "parent_developer"):
        if not isinstance(team.get(field), str) or not team.get(field):
            errors.append(f"team_manifest.{field} must be a non-empty string")
    ids = [team.get("owner_agent"), team.get("discovery"), team.get("review"), team.get("parent_developer")]
    subagents = team.get("developer_subagents")
    if not isinstance(subagents, list):
        errors.append("team_manifest.developer_subagents must be a list")
        subagents = []
    for item in subagents:
        if not isinstance(item, dict) or not item.get("id") or not item.get("role"):
            errors.append("each developer subagent requires id and role")
        else:
            ids.append(item["id"])
    nonempty_ids = [item for item in ids if item]
    if len(nonempty_ids) != len(set(nonempty_ids)):
        errors.append("team agent IDs must be unique")
    if team.get("communication_topology") != "owner-agent-hub":
        errors.append("communication_topology must be owner-agent-hub")
    if team.get("git_bus_required") is not True:
        errors.append("git_bus_required must be true")
    if team.get("subagents_report_to") != "parent-developer":
        errors.append("subagents_report_to must be parent-developer")
    if team.get("max_recursion_depth") not in (0, 1):
        errors.append("max_recursion_depth must be 0 or 1")

    approval = mission.get("approval", {})
    if approval.get("required") is not True:
        errors.append("approval.required must be true")
    if approval.get("state") not in {"pending", "approved", "rejected"}:
        errors.append("approval.state is invalid")
    if mission.get("status") != "draft" and approval.get("state") != "approved":
        errors.append("non-draft Mission requires approved Team Manifest")
    if approval.get("state") == "approved" and not approval.get("approved_by"):
        errors.append("approved Team Manifest requires approved_by")

    gates = mission.get("quality_gates", {})
    for field in ("review_required", "ci_required", "post_merge_required"):
        if not isinstance(gates.get(field), bool):
            errors.append(f"quality_gates.{field} must be boolean")

    if not isinstance(mission.get("acceptance"), list) or not mission.get("acceptance"):
        errors.append("acceptance must be a non-empty list")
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
