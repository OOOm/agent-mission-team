#!/usr/bin/env python3
"""Install the Agent Mission Team skill and role agents into a CodeBuddy config directory."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_SRC = ROOT / "skills" / "agent-mission-team"
AGENT_SRC = ROOT / "agents"
MARKER_START = "<!-- agent-mission-team:start -->"
MARKER_END = "<!-- agent-mission-team:end -->"
MEMORY_BLOCK = f"""{MARKER_START}
## Agent Mission Team

Use the `agent-mission-team` skill for requirements that need a multi-agent Mission. Confirm the Team Manifest, locale, and approval boundaries with the user before spawning agents or starting implementation.

- Skill: `agent-mission-team`
- Role agents: `mission-owner`, `mission-reviewer`, `mission-developer`, `mission-subagent`
{MARKER_END}"""


def fail(message: str) -> None:
    print(f"ERROR: {message}")
    raise SystemExit(1)


def resolve_target(scope: str, explicit: str | None) -> Path:
    if explicit:
        return Path(explicit).expanduser().resolve()
    if scope == "user":
        return Path.home() / ".codebuddy"
    return Path.cwd() / ".codebuddy"


def update_memory(target: Path) -> None:
    path = target / "CODEBUDDY.md"
    if path.exists():
        text = path.read_text(encoding="utf-8")
        if MARKER_START in text and MARKER_END in text:
            before, rest = text.split(MARKER_START, 1)
            _, after = rest.split(MARKER_END, 1)
            updated = before + MEMORY_BLOCK + after
        else:
            updated = text.rstrip("\n") + "\n\n" + MEMORY_BLOCK + "\n"
    else:
        updated = "# CodeBuddy memory\n\n" + MEMORY_BLOCK + "\n"
    path.write_text(updated, encoding="utf-8")
    print(f"updated {path}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--scope",
        choices=["project", "user"],
        default="project",
        help="project installs into <cwd>/.codebuddy; user installs into ~/.codebuddy",
    )
    parser.add_argument("--target", help="Explicit .codebuddy directory; overrides --scope")
    parser.add_argument("--force", action="store_true", help="Replace existing skill or agent files")
    parser.add_argument("--dry-run", action="store_true", help="Print actions without writing")
    args = parser.parse_args()

    target = resolve_target(args.scope, args.target)
    skill_dest = target / "skills" / "agent-mission-team"
    agents = sorted(AGENT_SRC.glob("*.md"))
    if not agents:
        fail(f"no agent definitions found in {AGENT_SRC}")

    conflicts: list[Path] = []
    if skill_dest.exists():
        conflicts.append(skill_dest)
    conflicts.extend(
        target / "agents" / source.name for source in agents if (target / "agents" / source.name).exists()
    )
    if conflicts and not args.force:
        fail(
            "destination already exists; pass --force to replace:\n  "
            + "\n  ".join(str(path) for path in conflicts)
        )

    print(f"CodeBuddy target: {target}")
    if args.dry_run:
        print(f"would copy {SKILL_SRC} -> {skill_dest}")
        for source in agents:
            print(f"would copy {source.name} -> {target / 'agents' / source.name}")
        print(f"would update {target / 'CODEBUDDY.md'}")
        return 0

    if skill_dest.exists():
        shutil.rmtree(skill_dest)
    skill_dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(
        SKILL_SRC,
        skill_dest,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
    )
    print(f"copied {SKILL_SRC} -> {skill_dest}")

    agent_dest = target / "agents"
    agent_dest.mkdir(parents=True, exist_ok=True)
    for source in agents:
        shutil.copy2(source, agent_dest / source.name)
        print(f"copied {source.name} -> {agent_dest / source.name}")

    update_memory(target)
    print("Next: start a CodeBuddy session and run /agents to confirm the role agents are available.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
