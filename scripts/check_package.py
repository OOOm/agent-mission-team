#!/usr/bin/env python3
"""Dependency-free package checks for local development and CI."""

from __future__ import annotations

import json
import py_compile
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "agent-mission-team"


def fail(message: str) -> None:
    print(f"ERROR: {message}")
    raise SystemExit(1)


def check_frontmatter() -> None:
    path = SKILL / "SKILL.md"
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        fail("SKILL.md must start with YAML frontmatter")
    end = text.find("\n---\n", 4)
    if end < 0:
        fail("SKILL.md frontmatter is not closed")
    frontmatter = text[4:end]
    if "name: agent-mission-team" not in frontmatter:
        fail("unexpected skill name")
    if "description:" not in frontmatter:
        fail("skill description is missing")
    if "TODO" in text:
        fail("unfinished TODO exists in SKILL.md")


def check_files() -> None:
    required = [
        ROOT / "package.json",
        ROOT / "cordis.patch.yml",
        ROOT / "paths.cjs",
        ROOT / "docs" / "playbook.html",
        SKILL / "SKILL.md",
        SKILL / "references" / "mission.schema.json",
        SKILL / "assets" / "examples" / "minimal-mission.json",
        SKILL / "scripts" / "init_mission.py",
        SKILL / "scripts" / "validate_mission.py",
    ]
    missing = [str(path.relative_to(ROOT)) for path in required if not path.is_file()]
    if missing:
        fail(f"missing required files: {missing}")


def check_manifests() -> None:
    package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    if package.get("dsh", {}).get("bundle", {}).get("patch") != "./cordis.patch.yml":
        fail("package.json does not declare the DSH bundle patch")
    patch = (ROOT / "cordis.patch.yml").read_text(encoding="utf-8")
    for term in ("@deepseek-ai/dsh-skill-filesystem", "customSkillDirs", "paths.cjs"):
        if term not in patch:
            fail(f"cordis.patch.yml missing {term}")
    schema = json.loads(
        (SKILL / "references" / "mission.schema.json").read_text(encoding="utf-8")
    )
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail("unexpected Mission schema version")


def check_python() -> None:
    files = [
        ROOT / "scripts" / "check_package.py",
        SKILL / "scripts" / "init_mission.py",
        SKILL / "scripts" / "validate_mission.py",
    ]
    for path in files:
        py_compile.compile(str(path), doraise=True)
    example = SKILL / "assets" / "examples" / "minimal-mission.json"
    result = subprocess.run(
        [sys.executable, str(SKILL / "scripts" / "validate_mission.py"), str(example)],
        text=True,
        capture_output=True,
    )
    if result.returncode not in (0, 1):
        fail(f"Mission validator crashed: {result.stderr or result.stdout}")
    if result.returncode == 1:
        fail(f"example Mission is invalid: {result.stdout}")


def main() -> int:
    check_frontmatter()
    check_files()
    check_manifests()
    check_python()
    print("OK: package structure, manifests, skill, and example Mission are valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
