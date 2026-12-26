#!/usr/bin/env python3
"""Install the Agent Mission Team skill and its optional reviewer into a CodeBuddy config directory."""

from __future__ import annotations

import argparse
import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_SRC = ROOT / "skills" / "agent-mission-team"
AGENT_SRC = ROOT / "agents"
MARKER_START = "<!-- agent-mission-team:start -->"
MARKER_END = "<!-- agent-mission-team:end -->"
MEMORY_BLOCK = f"""{MARKER_START}
## Agent Mission Team

Use the `agent-mission-team` skill to deliver one approved Mission as visible Loops. One main Agent owns the work; confirm the delivery contract once, then run Loop by Loop without re-asking. Do not start implementation before the user approves the contract.

- Skill: `agent-mission-team`
- Optional reviewer: `mission-reviewer` (read-only, fresh context; A2/A3 or large diffs only)
{MARKER_END}"""


def fail(message: str) -> None:
    print(f"ERROR: {message}")
    raise SystemExit(1)


def resolve_target(scope: str, explicit: str | None) -> Path:
    if explicit:
        return Path(explicit).expanduser().resolve()
    if scope == "user":
        return (Path.home() / ".codebuddy").resolve()
    return (Path.cwd() / ".codebuddy").resolve()


def is_within(child: Path, parent: Path) -> bool:
    try:
        child.relative_to(parent)
        return True
    except ValueError:
        return False


def plan(target: Path) -> dict[str, Path]:
    """Validate every destination before touching the filesystem."""
    skill_dest = target / "skills" / "agent-mission-team"
    agent_dest = target / "agents"
    memory = target / "CODEBUDDY.md"

    if target == ROOT.resolve():
        fail("target must not be the repository root; pass the .codebuddy directory instead")
    if target.exists() and not target.is_dir():
        fail(f"target exists but is not a directory: {target}")

    for path in (skill_dest, agent_dest, memory):
        if path.is_symlink():
            fail(f"refusing to write through a symbolic link: {path}")

    skill_resolved = skill_dest.resolve()
    if skill_resolved == SKILL_SRC or is_within(skill_resolved, SKILL_SRC) or is_within(SKILL_SRC, skill_resolved):
        fail(
            "skill destination overlaps the source skill directory "
            f"({skill_dest} -> {skill_resolved}); choose a target outside the repository"
        )

    agent_resolved = agent_dest.resolve()
    if agent_resolved == AGENT_SRC or is_within(agent_resolved, AGENT_SRC) or is_within(AGENT_SRC, agent_resolved):
        fail(f"agents destination overlaps the source agents directory: {agent_dest}")

    for path, label in (
        (skill_dest, "skill destination"),
        (agent_dest, "agents destination"),
        (memory, "CODEBUDDY.md"),
    ):
        resolved = path.resolve()
        if resolved != target and not is_within(resolved, target):
            fail(f"{label} would be written outside the target directory: {path} -> {resolved}")

    if skill_dest.exists() and not skill_dest.is_dir():
        fail(f"skill destination exists but is not a directory: {skill_dest}")
    if agent_dest.exists() and not agent_dest.is_dir():
        fail(f"agents destination exists but is not a directory: {agent_dest}")
    if memory.exists() and not memory.is_file():
        fail(f"CODEBUDDY.md exists but is not a regular file: {memory}")

    return {"skill": skill_dest, "agents": agent_dest, "memory": memory}


def install_skill(skill_src: Path, skill_dest: Path) -> None:
    """Copy to a staging directory first, then swap; never delete the source."""
    staging = skill_dest.parent / f".{skill_dest.name}.tmp-{os.getpid()}"
    backup = skill_dest.parent / f".{skill_dest.name}.bak-{os.getpid()}"
    if staging.exists():
        shutil.rmtree(staging)
    if backup.exists():
        if skill_dest.exists():
            shutil.rmtree(backup)
        else:
            backup.rename(skill_dest)  # recover the previous copy after a crashed swap
    try:
        staging.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(
            skill_src,
            staging,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
        if skill_dest.exists():
            skill_dest.rename(backup)
        try:
            staging.rename(skill_dest)
        except OSError:
            if backup.exists():
                backup.rename(skill_dest)  # roll back instead of leaving a half install
            raise
        if backup.exists():
            shutil.rmtree(backup)
    except OSError as exc:
        if staging.exists():
            shutil.rmtree(staging, ignore_errors=True)
        fail(f"cannot install the skill: {exc}")


def update_memory(path: Path) -> None:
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
    path.parent.mkdir(parents=True, exist_ok=True)
    staging = path.with_name(f"{path.name}.tmp")
    try:
        staging.write_text(updated, encoding="utf-8")
        os.replace(staging, path)
    except OSError as exc:
        if staging.exists():
            staging.unlink()
        fail(f"cannot update {path}: {exc}")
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
    agents = sorted(AGENT_SRC.glob("*.md"))
    if not agents:
        fail(f"no agent definitions found in {AGENT_SRC}")

    destinations = plan(target)

    conflicts: list[Path] = []
    if destinations["skill"].exists():
        conflicts.append(destinations["skill"])
    for source in agents:
        dest = destinations["agents"] / source.name
        if dest.is_symlink():
            fail(f"refusing to write through a symbolic link: {dest}")
        if dest.exists() and not dest.is_file():
            fail(f"agent destination exists but is not a regular file: {dest}")
        if dest.exists():
            conflicts.append(dest)
    if conflicts and not args.force:
        fail(
            "destination already exists; pass --force to replace:\n  "
            + "\n  ".join(str(path) for path in conflicts)
        )

    print(f"CodeBuddy target: {target}")
    if args.dry_run:
        print(f"would copy {SKILL_SRC} -> {destinations['skill']}")
        for source in agents:
            print(f"would copy {source.name} -> {destinations['agents'] / source.name}")
        print(f"would update {destinations['memory']}")
        return 0

    install_skill(SKILL_SRC, destinations["skill"])
    print(f"copied {SKILL_SRC} -> {destinations['skill']}")

    destinations["agents"].mkdir(parents=True, exist_ok=True)
    for source in agents:
        shutil.copy2(source, destinations["agents"] / source.name)
        print(f"copied {source.name} -> {destinations['agents'] / source.name}")

    update_memory(destinations["memory"])
    print("Next: start a CodeBuddy session; /agents shows the optional read-only mission-reviewer.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
