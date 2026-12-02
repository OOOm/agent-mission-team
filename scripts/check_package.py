#!/usr/bin/env python3
"""Dependency-free package checks for local development and CI."""

from __future__ import annotations

import json
import py_compile
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "agent-mission-team"
SCHEMA_PATH = SKILL / "references" / "mission.schema.json"
EXAMPLE_PATH = SKILL / "assets" / "examples" / "minimal-mission.json"
INIT_SCRIPT = SKILL / "scripts" / "init_mission.py"
VALIDATE_SCRIPT = SKILL / "scripts" / "validate_mission.py"


def fail(message: str) -> None:
    print(f"ERROR: {message}")
    raise SystemExit(1)


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"cannot load {path.relative_to(ROOT)}: {exc}")


def type_matches(expected: str, value: Any) -> bool:
    if expected == "object":
        return isinstance(value, dict)
    if expected == "array":
        return isinstance(value, list)
    if expected == "string":
        return isinstance(value, str)
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if expected == "boolean":
        return isinstance(value, bool)
    if expected == "null":
        return value is None
    return True


def schema_errors(schema: Any, document: Any, path: str = "") -> list[str]:
    """Check required keys, unknown keys, types, enums, and bounds only."""
    errors: list[str] = []
    if not isinstance(schema, dict):
        return errors
    where = path or "$"

    if isinstance(document, dict):
        for key in schema.get("required", []):
            if key not in document:
                errors.append(f"{where}: missing {key}")
        if schema.get("additionalProperties") is False:
            unknown = sorted(set(document) - set(schema.get("properties", {})))
            if unknown:
                errors.append(f"{where}: unexpected fields {unknown}")
        for key, child in schema.get("properties", {}).items():
            if key in document:
                errors.extend(schema_errors(child, document[key], f"{path}.{key}" if path else key))
        return errors

    if isinstance(document, list):
        if len(document) < schema.get("minItems", 0):
            errors.append(f"{where}: fewer items than minItems")
        items = schema.get("items")
        if isinstance(items, dict):
            for index, item in enumerate(document):
                errors.extend(schema_errors(items, item, f"{path}[{index}]"))
        return errors

    expected = schema.get("type")
    if expected is not None:
        types = expected if isinstance(expected, list) else [expected]
        if not any(type_matches(item, document) for item in types):
            errors.append(f"{where}: expected {types}, got {type(document).__name__}")
    if "const" in schema and document != schema["const"]:
        errors.append(f"{where}: must equal {schema['const']!r}")
    if "enum" in schema and document not in schema["enum"]:
        errors.append(f"{where}: must be one of {schema['enum']}")
    if "minLength" in schema and isinstance(document, str) and len(document) < schema["minLength"]:
        errors.append(f"{where}: string too short")
    if "minimum" in schema and type_matches("integer", document) and document < schema["minimum"]:
        errors.append(f"{where}: below minimum {schema['minimum']}")
    return errors


def run(command: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, text=True, capture_output=True, **kwargs)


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
    package = load_json(ROOT / "package.json")
    if package.get("dsh", {}).get("bundle", {}).get("patch") != "./cordis.patch.yml":
        fail("package.json does not declare the DSH bundle patch")
    patch = (ROOT / "cordis.patch.yml").read_text(encoding="utf-8")
    for term in ("@deepseek-ai/dsh-skill-filesystem", "customSkillDirs", "paths.cjs"):
        if term not in patch:
            fail(f"cordis.patch.yml missing {term}")
    schema = load_json(SCHEMA_PATH)
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail("unexpected Mission schema version")


def check_example() -> None:
    schema = load_json(SCHEMA_PATH)
    example = load_json(EXAMPLE_PATH)
    errors = schema_errors(schema, example)
    if errors:
        fail(f"example Mission violates mission.schema.json: {errors}")
    result = run([sys.executable, str(VALIDATE_SCRIPT), str(EXAMPLE_PATH)])
    if result.returncode != 0:
        fail(f"example Mission is invalid: {result.stdout}{result.stderr}")


def check_init() -> None:
    schema = load_json(SCHEMA_PATH)
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "mission"
        command = [
            sys.executable, str(INIT_SCRIPT),
            "--out", str(out),
            "--mission-id", "SMOKE-M-001",
            "--title", "Smoke Mission",
            "--objective", "Prove the initializer emits a valid Mission.",
            "--repository", "example/project",
            "--platform", "github",
            "--mission-type", "feature",
            "--allowed-path", "src",
            "--acceptance", "the generated Mission validates",
            "--user-locale", "zh-CN",
            "--timezone", "Asia/Shanghai",
        ]
        result = run(command)
        if result.returncode != 0:
            fail(f"init_mission.py failed: {result.stdout}{result.stderr}")

        manifest = out / "mission.json"
        if not manifest.is_file():
            fail("init_mission.py did not write mission.json")
        for relative in (
            "MISSION.md",
            "TEAM_CHARTER.md",
            "assignments/ASSIGNMENT-001.md",
            "decisions/DECISION-001.md",
            "reviews/VERIFY-PLAN-001.md",
            "evidence/EVIDENCE-001.md",
        ):
            if not (out / relative).is_file():
                fail(f"init_mission.py did not render {relative}")

        mission = load_json(manifest)
        errors = schema_errors(schema, mission)
        if errors:
            fail(f"init_mission.py produced a schema-invalid Mission: {errors}")

        result = run([sys.executable, str(VALIDATE_SCRIPT), str(manifest)])
        if result.returncode != 0:
            fail(f"init_mission.py produced an invalid Mission: {result.stdout}{result.stderr}")

        bad = dict(mission)
        bad.pop("autonomy")
        bad_path = out / "bad-mission.json"
        bad_path.write_text(json.dumps(bad, ensure_ascii=False), encoding="utf-8")
        result = run([sys.executable, str(VALIDATE_SCRIPT), str(bad_path)])
        if result.returncode != 1:
            fail("validator accepted a Mission without autonomy")

        rejected = list(command)
        rejected[rejected.index("--out") + 1] = str(Path(tmp) / "mission-bad")
        rejected += ["--max-concurrent-agents", "0"]
        result = run(rejected)
        if result.returncode == 0:
            fail("init_mission.py accepted an invalid concurrency limit")


def check_python() -> None:
    files = [ROOT / "scripts" / "check_package.py", INIT_SCRIPT, VALIDATE_SCRIPT]
    for path in files:
        py_compile.compile(str(path), doraise=True)


def main() -> int:
    check_frontmatter()
    check_files()
    check_manifests()
    check_example()
    check_python()
    check_init()
    print("OK: package structure, manifests, skill, example Mission, and initializer are valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
