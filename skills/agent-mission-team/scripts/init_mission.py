#!/usr/bin/env python3
"""Create a local draft Mission workspace without remote side effects."""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from validate_mission import validate

SKILL_ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_DIR = SKILL_ROOT / "assets" / "templates"

TEAM_TEMPLATES = {
    "MISSION.md": "MISSION.md",
    "TEAM_CHARTER.md": "TEAM_CHARTER.md",
    "ASSIGNMENT.md": "assignments/ASSIGNMENT-001.md",
    "DECISION.md": "decisions/DECISION-001.md",
    "VERIFY_PLAN.md": "reviews/VERIFY-PLAN-001.md",
    "EVIDENCE.md": "evidence/EVIDENCE-001.md",
    "SUBAGENT_ASSIGNMENT.md": "assignments/SUBAGENT-001.md",
    "DEDUP_CHECK.md": "flow/DEDUP-CHECK-001.md",
    "FLOW_REVIEW.md": "flow/FLOW-REVIEW-001.md",
}

SOLO_TEMPLATES = {
    "DELIVERY_CONTRACT.md": "DELIVERY_CONTRACT.md",
    "LOOP_LOG.md": "LOOP-LOG.md",
    "DECISION.md": "decisions/DECISION-001.md",
    "EVIDENCE.md": "evidence/EVIDENCE-001.md",
}


def csv_values(items: list[str], *, bullet: bool = False) -> str:
    if not items:
        return "none" if not bullet else "- None"
    if bullet:
        return "\n".join(f"- {value}" for value in items)
    return ", ".join(items)


def positive_int(raw: str) -> int:
    value = int(raw)
    if value < 1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return value


def render(template: str, values: dict[str, str]) -> str:
    return re.sub(
        r"\{\{([A-Z0-9_]+)\}\}",
        lambda match: values.get(match.group(1), match.group(0)),
        template,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, help="Mission workspace directory")
    parser.add_argument("--mission-id", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--objective", required=True)
    parser.add_argument(
        "--team",
        action="store_true",
        help="Generate the legacy team-shaped Mission (team_manifest, flow, team templates)",
    )
    parser.add_argument("--timebox-minutes", type=positive_int, default=60)
    parser.add_argument("--max-attempts", type=positive_int, default=2)
    parser.add_argument("--repository", required=True, help="owner/repo or namespace/project")
    parser.add_argument("--platform", choices=["github", "gitlab", "other"], required=True)
    parser.add_argument("--base-ref", default="main")
    parser.add_argument(
        "--mission-type",
        choices=["feature", "bugfix", "security", "refactor", "migration", "release", "research"],
        required=True,
    )
    parser.add_argument("--risk-level", choices=["low", "medium", "high", "critical"], default="medium")
    parser.add_argument("--autonomy", choices=["A0", "A1", "A2", "A3"], default="A1")
    parser.add_argument("--allowed-path", action="append", default=[])
    parser.add_argument("--forbidden-path", action="append", default=[])
    parser.add_argument("--non-goal", action="append", default=[])
    parser.add_argument("--acceptance", action="append", default=[])
    parser.add_argument("--owner-agent", default="ORCH-01")
    parser.add_argument(
        "--steward",
        default="FLOW-01",
        help="Resident Flow Steward agent ID; the flow block is generated from it",
    )
    parser.add_argument(
        "--no-steward",
        action="store_true",
        help="Omit the resident Steward and its flow block (legacy shape only)",
    )
    parser.add_argument("--discovery", default="DISC-01")
    parser.add_argument("--reviewer", default="REV-01")
    parser.add_argument("--developer", default="DEV-01")
    parser.add_argument(
        "--developer-subagent",
        action="append",
        default=[],
        help="Approved Developer Sub-Agent role; repeat for more than one",
    )
    parser.add_argument("--max-concurrent-agents", type=positive_int, default=None)
    parser.add_argument("--max-recursion-depth", type=int, choices=[0, 1], default=1)
    parser.add_argument("--branch-policy", default="isolated-worktrees")
    parser.add_argument("--user-locale", required=True, help="Language preference confirmed by the user")
    parser.add_argument("--artifact-locale", default="")
    parser.add_argument("--code-comment-locale", default="match-file")
    parser.add_argument("--protocol-token-locale", default="en")
    parser.add_argument("--timezone", required=True, help="IANA timezone confirmed by the user")
    parser.add_argument("--date-format", default="ISO-8601")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    if not args.allowed_path:
        parser.error("at least one --allowed-path is required")
    if not args.acceptance:
        parser.error("at least one --acceptance is required")

    out = Path(args.out).resolve()
    if out.exists() and out.is_file():
        parser.error(f"output path is a file: {out}")
    if out.exists() and any(out.iterdir()) and not args.force:
        parser.error(f"output directory is not empty: {out}; pass --force to overwrite templates")

    artifact_locale = args.artifact_locale or args.user_locale
    subagents = [
        {"id": f"{args.developer}-SUB-{index}", "role": role}
        for index, role in enumerate(args.developer_subagent, 1)
    ]
    max_concurrent = args.max_concurrent_agents or max(3, 3 + len(subagents))

    mission = {
        "schema_version": 1,
        "mission_id": args.mission_id,
        "title": args.title,
        "objective": args.objective,
        "status": "draft",
        "locale": {
            "user": args.user_locale,
            "artifacts": artifact_locale,
            "code_comments": args.code_comment_locale,
            "protocol_tokens": args.protocol_token_locale,
            "timezone": args.timezone,
            "date_format": args.date_format,
        },
        "repository": {
            "provider": args.platform,
            "slug": args.repository,
            "base_ref": args.base_ref,
        },
        "mission_type": args.mission_type,
        "risk_level": args.risk_level,
        "autonomy": args.autonomy,
        "scope": {
            "allowed_paths": args.allowed_path,
            "forbidden_paths": args.forbidden_path,
            "non_goals": args.non_goal,
        },
        "approval": {
            "required": True,
            "state": "pending",
            "approved_by": None,
        },
        "quality_gates": {
            "review_required": True,
            "ci_required": True,
            "post_merge_required": True,
            "commands": [],
        },
        "acceptance": args.acceptance,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    if args.team:
        mission["team_manifest"] = {
            "owner_agent": args.owner_agent,
            **({"steward": args.steward} if not args.no_steward else {}),
            "discovery": args.discovery,
            "review": args.reviewer,
            "parent_developer": args.developer,
            "developer_subagents": subagents,
            "max_concurrent_agents": max_concurrent,
            "max_recursion_depth": args.max_recursion_depth,
            "communication_topology": "owner-agent-hub",
            "git_bus_required": True,
            "subagents_report_to": "parent-developer",
            "branch_policy": args.branch_policy,
        }
        if not args.no_steward:
            mission["flow"] = {
                "dedup_check": f"missions/{args.mission_id}/flow/DEDUP-CHECK-001.md",
                "work_index": "missions/WORK-INDEX.md",
                "wip": {"ready": 3, "delivery": 2, "review": 2},
            }
    else:
        mission["execution"] = {
            "mode": "solo",
            "timebox_minutes": args.timebox_minutes,
            "max_attempts": args.max_attempts,
            "loop_log": f"missions/{args.mission_id}/LOOP-LOG.md",
        }

    errors = validate(mission)
    if errors:
        parser.error(
            "refusing to write an invalid Mission manifest:\n  " + "\n  ".join(errors)
        )

    out.mkdir(parents=True, exist_ok=True)
    (out / "mission.json").write_text(
        json.dumps(mission, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    values = {
        "MISSION_ID": args.mission_id,
        "TITLE": args.title,
        "OBJECTIVE": args.objective,
        "PROVIDER": args.platform,
        "REPOSITORY": args.repository,
        "BASE_REF": args.base_ref,
        "MISSION_TYPE": args.mission_type,
        "RISK_LEVEL": args.risk_level,
        "AUTONOMY": args.autonomy,
        "USER_LOCALE": args.user_locale,
        "ARTIFACT_LOCALE": artifact_locale,
        "CODE_COMMENT_LOCALE": args.code_comment_locale,
        "PROTOCOL_TOKENS": args.protocol_token_locale,
        "TIMEZONE": args.timezone,
        "DATE_FORMAT": args.date_format,
        "ALLOWED_PATHS": csv_values(args.allowed_path, bullet=True),
        "FORBIDDEN_PATHS": csv_values(args.forbidden_path, bullet=True),
        "NON_GOALS": csv_values(args.non_goal, bullet=True),
        "OWNER_AGENT": args.owner_agent,
        "STEWARD": "none (legacy shape)" if args.no_steward else args.steward,
        "DEDUP_CHECK_ID": "DEDUP-CHECK-001",
        "FLOW_REVIEW_ID": "FLOW-REVIEW-001",
        "DISCOVERY": args.discovery,
        "REVIEW": args.reviewer,
        "PARENT_DEVELOPER": args.developer,
        "DEVELOPER_SUBAGENTS": csv_values(
            [f"{item['id']} ({item['role']})" for item in subagents]
        ),
        "TOPOLOGY": "owner-agent-hub",
        "MAX_RECURSION": str(args.max_recursion_depth),
        "TIMEBOX_MINUTES": str(args.timebox_minutes),
        "MAX_ATTEMPTS": str(args.max_attempts),
        "ACCEPTANCE": csv_values(args.acceptance, bullet=True),
        "TASK_ID": "TASK-001",
        "DECISION_ID": "DECISION-001",
    }

    if args.team:
        templates = (
            {
                source_name: target
                for source_name, target in TEAM_TEMPLATES.items()
                if source_name not in {"DEDUP_CHECK.md", "FLOW_REVIEW.md"}
            }
            if args.no_steward
            else TEAM_TEMPLATES
        )
    else:
        templates = SOLO_TEMPLATES
    for source_name, relative_target in templates.items():
        source = TEMPLATE_DIR / source_name
        target = out / relative_target
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render(source.read_text(encoding="utf-8"), values), encoding="utf-8")

    print(f"Created draft Mission at {out}")
    if args.team:
        print(
            "Next (legacy team shape): have the Steward run the dedup check and return it for the Owner-Agent to record in flow/DEDUP-CHECK-001.md, review mission.json, "
            "confirm locale and Team Manifest, then set approval state."
        )
    else:
        print(
            "Next: review DELIVERY_CONTRACT.md with the user once; after approval set approval.state/approved_by, "
            "then run Loop 1 and record it in LOOP-LOG.md."
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
