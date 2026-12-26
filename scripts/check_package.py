#!/usr/bin/env python3
"""Dependency-free package checks for local development and CI."""

from __future__ import annotations

import json
import os
import py_compile
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "agent-mission-team"
SCHEMA_PATH = SKILL / "references" / "mission.schema.json"
EXAMPLE_PATH = SKILL / "assets" / "examples" / "minimal-mission.json"
INIT_SCRIPT = SKILL / "scripts" / "init_mission.py"
VALIDATE_SCRIPT = SKILL / "scripts" / "validate_mission.py"
MAX_ICON_BYTES = 256 * 1024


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


SCHEMA_KEYWORDS = frozenset({
    "$schema", "$id", "title", "description",
    "type", "required", "properties", "additionalProperties", "items",
    "const", "enum", "minLength", "maxLength", "pattern",
    "minItems", "maxItems", "uniqueItems", "minimum", "maximum", "format",
})
SUPPORTED_FORMATS = frozenset({"date-time"})


def assert_supported_schema(schema: Any, path: str = "$") -> None:
    """Fail closed when the schema uses a keyword the checker cannot enforce."""
    if not isinstance(schema, dict):
        fail(f"{path}: schema node must be an object")
    unknown = sorted(set(schema) - SCHEMA_KEYWORDS)
    if unknown:
        fail(f"{path}: schema uses keywords this checker does not implement: {unknown}")
    fmt = schema.get("format")
    if fmt is not None and fmt not in SUPPORTED_FORMATS:
        fail(f"{path}: schema uses an unsupported format: {fmt!r}")
    if isinstance(schema.get("items"), list):
        fail(f"{path}: tuple-form items is not supported")
    for key, child in schema.get("properties", {}).items():
        assert_supported_schema(child, f"{path}.properties.{key}")
    if isinstance(schema.get("items"), dict):
        assert_supported_schema(schema["items"], f"{path}.items")


def json_same(left: Any, right: Any) -> bool:
    """JSON value equality: true != 1, numbers compare by value."""
    if isinstance(left, bool) or isinstance(right, bool):
        return isinstance(left, bool) and isinstance(right, bool) and left is right
    if isinstance(left, (int, float)) and isinstance(right, (int, float)):
        return left == right
    if isinstance(left, list) and isinstance(right, list):
        return len(left) == len(right) and all(
            json_same(left_item, right_item)
            for left_item, right_item in zip(left, right)
        )
    if isinstance(left, dict) and isinstance(right, dict):
        return set(left) == set(right) and all(
            json_same(left[key], right[key]) for key in left
        )
    return type(left) is type(right) and left == right


def check_datetime_format(value: str) -> bool:
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    return True


def schema_errors(schema: Any, document: Any, path: str = "") -> list[str]:
    """Validate a JSON document against the schema keywords implemented here."""
    errors: list[str] = []
    if not isinstance(schema, dict):
        return errors
    where = path or "$"

    expected = schema.get("type")
    if expected is not None:
        types = expected if isinstance(expected, list) else [expected]
        if not any(type_matches(item, document) for item in types):
            errors.append(f"{where}: expected {types}, got {type(document).__name__}")
            return errors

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
        min_items = schema.get("minItems")
        if min_items is not None and len(document) < min_items:
            errors.append(f"{where}: fewer items than minItems ({min_items})")
        max_items = schema.get("maxItems")
        if max_items is not None and len(document) > max_items:
            errors.append(f"{where}: more items than maxItems ({max_items})")
        if schema.get("uniqueItems") is True:
            duplicates = [
                index
                for index, item in enumerate(document)
                if any(json_same(item, earlier) for earlier in document[:index])
            ]
            if duplicates:
                errors.append(f"{where}: duplicate items at indexes {duplicates}")
        items = schema.get("items")
        if isinstance(items, dict):
            for index, item in enumerate(document):
                errors.extend(schema_errors(items, item, f"{path}[{index}]"))
        return errors

    if "const" in schema and not json_same(document, schema["const"]):
        errors.append(f"{where}: must equal {schema['const']!r}")
    if "enum" in schema and not any(
        json_same(document, option) for option in schema["enum"]
    ):
        errors.append(f"{where}: must be one of {schema['enum']}")

    if isinstance(document, str):
        min_length = schema.get("minLength")
        if min_length is not None and len(document) < min_length:
            errors.append(f"{where}: string shorter than minLength ({min_length})")
        max_length = schema.get("maxLength")
        if max_length is not None and len(document) > max_length:
            errors.append(f"{where}: string longer than maxLength ({max_length})")
        pattern = schema.get("pattern")
        if pattern is not None:
            try:
                regex = re.compile(pattern)
            except re.error as exc:
                fail(f"{where}: schema pattern is not a valid regular expression: {exc}")
            if pattern.startswith("^") and pattern.endswith("$"):
                # ``$`` also matches before a trailing newline; fullmatch does not.
                matched = regex.fullmatch(document) is not None
            else:
                matched = regex.search(document) is not None
            if not matched:
                errors.append(f"{where}: does not match {pattern!r}")
        if schema.get("format") == "date-time" and not check_datetime_format(document):
            errors.append(f"{where}: is not an RFC 3339 date-time")

    if isinstance(document, (int, float)) and not isinstance(document, bool):
        minimum = schema.get("minimum")
        if minimum is not None and document < minimum:
            errors.append(f"{where}: below minimum {minimum}")
        maximum = schema.get("maximum")
        if maximum is not None and document > maximum:
            errors.append(f"{where}: above maximum {maximum}")
    return errors


def run(command: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, text=True, capture_output=True, **kwargs)


def frontmatter_scalar(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        return value[1:-1]
    return value


def check_scalar_frontmatter(frontmatter: str) -> None:
    """Reject YAML constructs that this lightweight checker cannot measure safely."""
    current = ""
    for line in frontmatter.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[0] in " \t":
            if current != "metadata":
                fail(
                    "SKILL.md frontmatter scalar fields must be single-line plain scalars; "
                    "only metadata may use an indented mapping"
                )
            continue
        if ":" not in line:
            fail("SKILL.md frontmatter must use key: value lines")
        key, _, value = line.partition(":")
        current = key.strip()
        raw_value = value.strip()
        if raw_value.startswith((">", "|", "{", "[", "&", "*", "!")):
            fail(
                "SKILL.md frontmatter uses a YAML construct this checker cannot measure; "
                "use a single-line plain scalar"
            )
        # A plain scalar cannot contain ": " or end with ":"; this specific case
        # makes the whole frontmatter invalid and causes DSH to ignore the skill.
        if raw_value and raw_value[0] not in ("'", '"') and (": " in raw_value or raw_value.endswith(":")):
            fail("SKILL.md frontmatter plain scalars cannot contain ': '; quote the value")


def check_frontmatter() -> None:
    path = SKILL / "SKILL.md"
    fields, _ = read_frontmatter(path)
    text = path.read_text(encoding="utf-8")
    end = text.find("\n---\n", 4)
    if end < 0:
        fail("SKILL.md frontmatter is not closed")
    check_scalar_frontmatter(text[4:end])
    name = frontmatter_scalar(fields.get("name", ""))
    if name != "agent-mission-team":
        fail("unexpected skill name")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 64:
        fail("skill name must be kebab-case and at most 64 characters")
    if SKILL.name != name:
        fail("skill directory name must match the frontmatter name")
    description = frontmatter_scalar(fields.get("description", ""))
    if not description:
        fail("skill description is missing")
    # DSH normalizes whitespace, clips at 500 UTF-16 units by default, and the Agent Skills cap is 1024.
    normalized_description = re.sub(r"\s+", " ", description).strip()
    if len(normalized_description.encode("utf-16-le")) // 2 > 500:
        fail("skill description exceeds the 500-character DSH catalog limit")
    package_license = load_json(ROOT / "package.json").get("license")
    if not isinstance(package_license, str) or frontmatter_scalar(fields.get("license", "")) != package_license:
        fail("skill license must match package.json")
    compatibility = frontmatter_scalar(fields.get("compatibility", ""))
    if not compatibility:
        fail("skill compatibility is missing")
    if len(compatibility) > 500:
        fail("skill compatibility exceeds the 500-character Agent Skills limit")
    if "TODO" in text:
        fail("unfinished TODO exists in SKILL.md")


def check_files() -> None:
    required = [
        ROOT / "AGENTS.md",
        ROOT / "package.json",
        ROOT / "cordis.patch.yml",
        ROOT / "paths.cjs",
        ROOT / "icon.svg",
        ROOT / "locale" / "en.json",
        ROOT / "locale" / "zh.json",
        ROOT / ".codebuddy-plugin" / "plugin.json",
        ROOT / ".codebuddy-plugin" / "marketplace.json",
        ROOT / "agents" / "mission-reviewer.md",
        SKILL / "assets" / "templates" / "DEDUP_CHECK.md",
        SKILL / "assets" / "templates" / "FLOW_REVIEW.md",
        SKILL / "assets" / "templates" / "WORK_INDEX.md",
        SKILL / "assets" / "templates" / "DELIVERY_CONTRACT.md",
        SKILL / "assets" / "templates" / "LOOP_LOG.md",
        SKILL / "references" / "loop-delivery.md",
        SKILL / "references" / "issue-memory.md",
        SKILL / "assets" / "templates" / "ISSUE_CONTRACT.md",
        SKILL / "assets" / "examples" / "solo-mission.json",
        ROOT / "scripts" / "install_codebuddy.py",
        ROOT / "bin" / "dsh-agent-mission-team.mjs",
        ROOT / "docs" / "playbook.html",
        SKILL / "SKILL.md",
        SKILL / "evals" / "evals.json",
        SKILL / "evals" / "eval_queries.json",
        SKILL / "evals" / "README.md",
        SCHEMA_PATH,
        EXAMPLE_PATH,
        INIT_SCRIPT,
        VALIDATE_SCRIPT,
        SKILL / "scripts" / "check_delivery.py",
    ]
    missing = [str(path.relative_to(ROOT)) for path in required if not path.is_file()]
    if missing:
        fail(f"missing required files: {missing}")


def check_manifests() -> None:
    package = load_json(ROOT / "package.json")
    if package.get("dsh", {}).get("bundle", {}).get("patch") != "./cordis.patch.yml":
        fail("package.json does not declare the DSH bundle patch")
    patch = (ROOT / "cordis.patch.yml").read_text(encoding="utf-8")
    for term in (
        "@deepseek-ai/dsh-skill-filesystem",
        "customSkillDirs",
        "baseUrl",
        "paths.cjs",
        "agent-mission-team",
    ):
        if term not in patch:
            fail(f"cordis.patch.yml missing {term}")
    schema = load_json(SCHEMA_PATH)
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail("unexpected Mission schema version")


def check_version_docs() -> None:
    package = load_json(ROOT / "package.json")
    version = package.get("version")
    if not isinstance(version, str) or not re.match(r"^\d+\.\d+\.\d+", version):
        fail("package.json version must be SemVer")
    if "-nightly." in version:
        # CI 盖章的 nightly 提交只改版本号，不在 README 里维护 tarball 名。
        return
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    tarball = f"dsh-agent-mission-team-{version}.tgz"
    if tarball not in readme:
        fail(f"README.md must reference the current tarball name {tarball}")


class PlaybookParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: set[str] = set()
        self.anchors: list[str] = []
        self.title = ""
        self._in_title = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if values.get("id"):
            self.ids.add(values["id"])
        if tag == "a" and (values.get("href") or "").startswith("#"):
            self.anchors.append((values["href"] or "")[1:])
        if tag == "title":
            self._in_title = True

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data


def check_playbook() -> None:
    path = ROOT / "docs" / "playbook.html"
    text = path.read_text(encoding="utf-8")
    if "<!doctype html>" not in text.lower():
        fail("docs/playbook.html must be a complete HTML document")
    parser = PlaybookParser()
    parser.feed(text)
    parser.close()
    if not parser.title.strip():
        fail("docs/playbook.html is missing a title")
    broken = sorted({anchor for anchor in parser.anchors if anchor not in parser.ids})
    if broken:
        fail(f"docs/playbook.html has links without targets: {broken}")


def check_dsh_bundle() -> None:
    package = load_json(ROOT / "package.json")
    engines = package.get("engines")
    if not isinstance(engines, dict) or not isinstance(engines.get("dsh"), str) or not engines["dsh"].strip():
        fail("package.json must declare engines.dsh for version gating")
    if not re.match(r"^(?:\^|>=)\s?\d+\.\d+\.\d+", engines["dsh"]):
        fail("package.json engines.dsh must be a SemVer range")
    exports = package.get("exports")
    if not isinstance(exports, dict):
        fail("package.json must declare exports")
    for key in ("./locale/*.json", "./icon"):
        if key not in exports:
            fail(f"package.json exports missing {key}")
    files = package.get("files")
    if not isinstance(files, list):
        fail("package.json must declare files")
    for entry in ("locale/*.json", "icon.svg"):
        if entry not in files:
            fail(f"package.json files missing {entry}")

    for name in ("en", "zh"):
        path = ROOT / "locale" / f"{name}.json"
        data = load_json(path)
        meta = data.get("meta")
        if not isinstance(meta, dict):
            fail(f"locale/{name}.json must contain a meta object")
        for field in ("title", "description"):
            value = meta.get(field)
            if not isinstance(value, str) or not value.strip():
                fail(f"locale/{name}.json meta.{field} must be a non-empty string")

    icon = ROOT / "icon.svg"
    if icon.stat().st_size > MAX_ICON_BYTES:
        fail(f"icon.svg exceeds {MAX_ICON_BYTES // 1024} KiB")
    text = icon.read_text(encoding="utf-8")
    if "<svg" not in text or 'viewBox="0 0 36 36"' not in text:
        fail("icon.svg must be a 36x36 SVG")
    for term in ("<script", "<style", "<image", "foreignObject", "onload="):
        if term in text:
            fail(f"icon.svg must be self-contained; found {term}")
    try:
        ET.fromstring(text)
    except ET.ParseError as exc:
        fail(f"icon.svg is not well-formed XML: {exc}")


def check_paths_module() -> None:
    node = shutil.which("node")
    if node is None:
        fail("node is required to verify paths.cjs")
    script = (
        "const { paths } = require(process.argv[1]);"
        "process.stdout.write(paths().skillsDir)"
    )
    result = run([node, "-e", script, str(ROOT / "paths.cjs")])
    if result.returncode != 0:
        fail(f"paths.cjs failed to load: {result.stderr.strip()}")
    skills_dir = Path(result.stdout.strip()).resolve()
    expected = (ROOT / "skills").resolve()
    if skills_dir != expected:
        fail(f"paths.cjs resolved skillsDir to {skills_dir}, expected {expected}")
    if not (expected / "agent-mission-team" / "SKILL.md").is_file():
        fail("skills/agent-mission-team/SKILL.md is missing from skillsDir")


def check_dsh_expression() -> None:
    """Execute the patch's !!js expression with the Loader's ctx/baseUrl semantics."""
    node = shutil.which("node")
    if node is None:
        fail("node is required to verify the DSH skill-dir expression")
    patch = (ROOT / "cordis.patch.yml").read_text(encoding="utf-8")
    match = re.search(r"^\s*-\s*!!js\s+(.+?)\s*$", patch, re.MULTILINE)
    if match is None:
        fail("cordis.patch.yml does not contain a !!js expression")
    expression = match.group(1)
    with tempfile.TemporaryDirectory() as tmp:
        profile = Path(tmp) / "profile"
        modules = profile / "node_modules"
        modules.mkdir(parents=True)
        (modules / "dsh-agent-mission-team").symlink_to(ROOT, target_is_directory=True)
        base_url = profile.resolve().as_uri() + "/"
        script = (
            "const ctx = { baseUrl: process.argv[1] };"
            "const evaluate = new Function('ctx', 'expr', 'with (ctx) { return eval(expr) }');"
            "process.stdout.write(String(evaluate(ctx, process.argv[2])));"
        )
        result = run([node, "-e", script, base_url, expression])
        if result.returncode != 0:
            fail(f"DSH skill-dir expression failed: {result.stderr.strip()}")
        resolved = Path(result.stdout.strip()).resolve()
        expected = (ROOT / "skills").resolve()
        if resolved != expected:
            fail(f"DSH skill-dir expression resolved {resolved}, expected {expected}")


def read_frontmatter(path: Path) -> tuple[dict[str, str], str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        fail(f"{path.relative_to(ROOT)} must start with YAML frontmatter")
    end = text.find("\n---\n", 4)
    if end < 0:
        fail(f"{path.relative_to(ROOT)} frontmatter is not closed")
    fields: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if not line.strip() or line.startswith((" ", "\t")):
            continue
        key, separator, value = line.partition(":")
        if separator:
            fields[key.strip()] = value.strip()
    return fields, text[end + 5:]


def check_codebuddy() -> None:
    package = load_json(ROOT / "package.json")
    version = package.get("version")
    plugin = load_json(ROOT / ".codebuddy-plugin" / "plugin.json")
    if plugin.get("name") != "agent-mission-team":
        fail("CodeBuddy plugin name must be agent-mission-team")
    if not re.match(r"^[a-z0-9]+(?:-[a-z0-9]+)*$", str(plugin.get("name", ""))):
        fail("CodeBuddy plugin name must be kebab-case")
    if plugin.get("version") != version:
        fail("CodeBuddy plugin.json version must match package.json")
    for field in ("description", "license"):
        if not isinstance(plugin.get(field), str) or not plugin[field].strip():
            fail(f"CodeBuddy plugin.json must declare {field}")
    for field in ("skills", "agents"):
        value = plugin.get(field)
        if not isinstance(value, str) or not value.startswith("./"):
            fail(f"CodeBuddy plugin.json {field} must be a ./ path")
        if not (ROOT / value[2:]).is_dir():
            fail(f"CodeBuddy plugin.json {field} points to a missing directory: {value}")

    marketplace = load_json(ROOT / ".codebuddy-plugin" / "marketplace.json")
    if marketplace.get("name") != "agent-mission-team":
        fail("CodeBuddy marketplace name must be agent-mission-team")
    if not isinstance(marketplace.get("owner"), dict):
        fail("CodeBuddy marketplace requires an owner object")
    entries = marketplace.get("plugins")
    if not isinstance(entries, list) or len(entries) != 1:
        fail("CodeBuddy marketplace must declare exactly one plugin")
    entry = entries[0]
    if entry.get("name") != "agent-mission-team":
        fail("CodeBuddy marketplace plugin name must be agent-mission-team")
    if entry.get("source") != "./":
        fail("CodeBuddy marketplace plugin source must be ./")
    if entry.get("version") != version:
        fail("CodeBuddy marketplace plugin version must match package.json")
    if not isinstance(entry.get("description"), str) or not entry["description"].strip():
        fail("CodeBuddy marketplace plugin requires a description")

    expected_agents = {"mission-reviewer"}
    found_agents = {path.stem for path in (ROOT / "agents").glob("*.md")}
    if found_agents != expected_agents:
        fail(f"CodeBuddy agents must be {sorted(expected_agents)}, found {sorted(found_agents)}")
    disallowed = {"hooks", "mcpServers", "permissionMode"}
    for name in sorted(expected_agents):
        fields, body = read_frontmatter(ROOT / "agents" / f"{name}.md")
        if fields.get("name") != name:
            fail(f"agents/{name}.md frontmatter name must be {name}")
        if not fields.get("description"):
            fail(f"agents/{name}.md frontmatter description is missing")
        if len(body.strip()) < 40:
            fail(f"agents/{name}.md body is too short")
        if disallowed & set(fields):
            fail(f"agents/{name}.md uses unsupported fields: {sorted(disallowed & set(fields))}")
        if "isolation" in fields and fields["isolation"] != "worktree":
            fail(f"agents/{name}.md isolation must be worktree")
        disallowed_tools = {
            tool.strip()
            for tool in fields.get("disallowedTools", "").split(",")
            if tool.strip()
        }
        if name == "mission-reviewer":
            if not {"Write", "Edit"} <= disallowed_tools:
                fail("agents/mission-reviewer.md must stay read-only (disallowedTools: Write, Edit)")
        elif {"Write", "Edit"} & disallowed_tools:
            fail(f"agents/{name}.md must allow Write/Edit for its Mission artifacts")

    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / ".codebuddy"
        command = [
            sys.executable,
            str(ROOT / "scripts" / "install_codebuddy.py"),
            "--target", str(target),
            "--force",
        ]
        result = run(command)
        if result.returncode != 0:
            fail(f"CodeBuddy installer failed: {result.stdout}{result.stderr}")
        if not (target / "skills" / "agent-mission-team" / "SKILL.md").is_file():
            fail("CodeBuddy installer did not copy the skill")
        installed_agents = {path.stem for path in (target / "agents").glob("*.md")}
        if installed_agents != expected_agents:
            fail(f"CodeBuddy installer produced agents {sorted(installed_agents)}")
        memory = (target / "CODEBUDDY.md").read_text(encoding="utf-8")
        if "<!-- agent-mission-team:start -->" not in memory or "<!-- agent-mission-team:end -->" not in memory:
            fail("CodeBuddy installer did not write the memory markers")
        result = run(command)
        updated_memory = (target / "CODEBUDDY.md").read_text(encoding="utf-8")
        if result.returncode != 0 or updated_memory.count("<!-- agent-mission-team:start -->") != 1:
            fail("CodeBuddy installer is not idempotent")
        result = run(command[:-1])
        if result.returncode == 0:
            fail("CodeBuddy installer overwrote existing files without --force")
        dry_target = Path(tmp) / "dry"
        result = run([sys.executable, str(ROOT / "scripts" / "install_codebuddy.py"), "--target", str(dry_target), "--dry-run"])
        if result.returncode != 0 or dry_target.exists():
            fail("CodeBuddy installer --dry-run wrote files or failed")

    # installer 回归（P0-5）：破坏性场景只在 `git archive HEAD` 的临时副本里跑，绝不在工作区执行。
    # 副本用工作区的新版安装器覆盖，确保验证的是当前实现而不是 HEAD 里的旧实现。
    git = shutil.which("git")
    if git is None:
        fail("git is required to sandbox the CodeBuddy installer regressions")
    installer = ROOT / "scripts" / "install_codebuddy.py"

    def sandboxed_repository(workdir: Path) -> Path:
        archive = workdir / "repo.tar"
        result = run([git, "-C", str(ROOT), "archive", "--format=tar", "-o", str(archive), "HEAD"])
        if result.returncode != 0:
            fail(f"cannot archive HEAD for the installer sandbox: {result.stderr.strip()}")
        repository = workdir / "repo"
        repository.mkdir()
        import tarfile

        with tarfile.open(archive) as bundle:
            try:
                bundle.extractall(repository, filter="data")
            except TypeError:  # Python < 3.11.4 has no tar extraction filters
                bundle.extractall(repository)
        shutil.copy2(installer, repository / "scripts" / "install_codebuddy.py")
        return repository

    def assert_source_intact(repository: Path, case: str, result: Any) -> None:
        if result.returncode == 0:
            fail(f"CodeBuddy installer must reject {case}: {result.stdout}{result.stderr}")
        if not (repository / "skills" / "agent-mission-team" / "SKILL.md").is_file():
            fail(f"CodeBuddy installer deleted the repository skill source for {case}")

    with tempfile.TemporaryDirectory() as tmp:
        repository = sandboxed_repository(Path(tmp))
        result = run(
            [sys.executable, str(repository / "scripts" / "install_codebuddy.py"), "--target", ".", "--force"],
            cwd=repository,
        )
        assert_source_intact(repository, "--target . --force", result)
        if (repository / "CODEBUDDY.md").exists():
            fail("CodeBuddy installer wrote files into the repository root for --target .")
        if "repository root" not in result.stdout:
            fail(f"CodeBuddy installer must explain why --target . is refused: {result.stdout}")

    with tempfile.TemporaryDirectory() as tmp:
        repository = sandboxed_repository(Path(tmp))
        target = repository / "build" / ".codebuddy"
        outside = repository / "outside"
        outside.mkdir(parents=True)
        target.mkdir(parents=True)
        try:
            (target / "skills").symlink_to(outside, target_is_directory=True)
        except OSError as exc:
            fail(f"cannot create the symlink fixture for the installer regression: {exc}")
        result = run(
            [sys.executable, str(repository / "scripts" / "install_codebuddy.py"), "--target", str(target), "--force"],
            cwd=repository,
        )
        assert_source_intact(repository, "a skills directory that is a symlink", result)
        if (outside / "agent-mission-team").exists():
            fail("CodeBuddy installer followed a symlink and wrote outside the target directory")
        if "outside the target directory" not in result.stdout:
            fail(f"CodeBuddy installer must explain the symlink refusal: {result.stdout}")

    with tempfile.TemporaryDirectory() as tmp:
        repository = sandboxed_repository(Path(tmp))
        target = repository / "build" / ".codebuddy"
        (target / "CODEBUDDY.md").mkdir(parents=True)
        result = run(
            [sys.executable, str(repository / "scripts" / "install_codebuddy.py"), "--target", str(target), "--force"],
            cwd=repository,
        )
        assert_source_intact(repository, "CODEBUDDY.md being a directory", result)
        if (target / "skills").exists():
            fail("CodeBuddy installer wrote the skill before rejecting CODEBUDDY.md")
        if "not a regular file" not in result.stdout:
            fail(f"CodeBuddy installer must explain the CODEBUDDY.md type conflict: {result.stdout}")


def tracked_files() -> set[str]:
    git = shutil.which("git")
    if git is None:
        fail("git is required to compare the packed file list with git ls-files")
    result = run([git, "ls-files", "-z"], cwd=ROOT)
    if result.returncode != 0:
        fail(f"git ls-files failed: {result.stderr.strip()}")
    return {entry for entry in result.stdout.split("\0") if entry}


def check_packed_files() -> None:
    npm = shutil.which("npm")
    if npm is None:
        fail("npm is required to verify the packed file list")
    result = run([npm, "pack", "--dry-run", "--json"])
    if result.returncode != 0:
        fail(f"npm pack failed: {result.stderr.strip()}")
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        fail(f"npm pack did not return JSON: {exc}")
    if not payload:
        fail("npm pack returned no package metadata")
    packed = {item["path"] for item in payload[0].get("files", [])}
    required = {
        "package.json",
        "cordis.patch.yml",
        "paths.cjs",
        "icon.svg",
        "locale/en.json",
        "locale/zh.json",
        ".codebuddy-plugin/plugin.json",
        ".codebuddy-plugin/marketplace.json",
        "agents/mission-reviewer.md",
        "scripts/install_codebuddy.py",
        "README.md",
        "docs/playbook.html",
        "skills/agent-mission-team/SKILL.md",
        "skills/agent-mission-team/evals/evals.json",
        "skills/agent-mission-team/evals/eval_queries.json",
        "skills/agent-mission-team/references/mission.schema.json",
    }
    missing = sorted(required - packed)
    if missing:
        fail(f"packed tarball is missing: {missing}")
    if "bin/dsh-agent-mission-team.mjs" not in packed:
        fail("packed tarball is missing the npx entry bin/dsh-agent-mission-team.mjs")

    untracked = sorted(packed - tracked_files())
    if untracked:
        fail(f"packed tarball contains files that are not tracked by git: {untracked}")

    forbidden = sorted(
        path
        for path in packed
        if "__pycache__" in path or path.endswith(".tgz") or path.startswith(("missions/", ".dsh-home/"))
    )
    if forbidden:
        fail(f"packed tarball contains generated files: {forbidden}")


def check_cli() -> None:
    node = shutil.which("node")
    if node is None:
        fail("node is required to verify the npx entry")

    cli = ROOT / "bin" / "dsh-agent-mission-team.mjs"
    package = load_json(ROOT / "package.json")
    if package.get("bin") != {"dsh-agent-mission-team": "./bin/dsh-agent-mission-team.mjs"}:
        fail("package.json must map the dsh-agent-mission-team bin")
    if "bin/" not in package.get("files", []):
        fail("package.json files must include bin/")

    text = cli.read_text(encoding="utf-8")
    if not text.startswith("#!/usr/bin/env node\n"):
        fail("bin/dsh-agent-mission-team.mjs must start with a node shebang")
    if "dsh" not in text or "'plugin'" not in text:
        fail("npx entry must delegate to dsh plugin")

    result = run([node, "--check", str(cli)])
    if result.returncode != 0:
        fail(f"npx entry has a syntax error: {result.stderr.strip()}")

    result = run([node, str(cli), "--help"])
    if result.returncode != 0:
        fail(f"npx entry --help failed: {result.stderr.strip()}")
    for term in ("install", "update", "uninstall", "status", "npx", "github:OOOm/agent-mission-team"):
        if term not in result.stdout:
            fail(f"npx entry --help must mention {term}")

    result = run([node, str(cli), "no-such-command"])
    if result.returncode == 0 or "无法识别的命令" not in result.stderr:
        fail("npx entry must reject unknown commands")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for term in ("npx -y github:OOOm/agent-mission-team install", "npx -y github:OOOm/agent-mission-team update"):
        if term not in readme:
            fail(f"README.md must document: {term}")

    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, DSH_HOME=tmp)
        env.pop("DSH_PROFILE", None)
        result = run([node, str(cli), "status"], env=env)
        if result.returncode != 0 or "未在任何 profile 中检测到" not in result.stdout:
            fail(f"npx entry status failed on an empty DSH_HOME: {result.stdout}{result.stderr}")

        profile = Path(tmp) / "profiles" / "demo"
        profile.mkdir(parents=True)
        (profile / "package.json").write_text(json.dumps({
            "name": "dsh-profile-demo",
            "dependencies": {"dsh-agent-mission-team": "link:/tmp/agent-mission-team"},
            "dsh": {"profile": {"bundles": ["dsh-agent-mission-team"]}},
        }), encoding="utf-8")

        result = run([node, str(cli), "status", "--profile", "demo"], env=env)
        if result.returncode != 0 or "link:/tmp/agent-mission-team" not in result.stdout:
            fail(f"npx entry status did not report the local link: {result.stdout}{result.stderr}")

        result = run([node, str(cli), "update", "--profile", "demo"], env=env)
        if result.returncode == 0 or "本地目录安装" not in result.stderr:
            fail("npx entry must refuse to replace a local link install without --force")

        result = run([node, str(cli), "update", "--profile", "missing"], env=env)
        if result.returncode == 0 or "尚未安装" not in result.stderr:
            fail("npx entry must fail update when the bundle is not installed")

    if os.name == "nt":
        return

    # 用假的 dsh 记录转发参数，验证相对 --source 解析和 update 的刷新方式。
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        record = root / "args.json"
        fake = root / "bin" / "dsh"
        fake.parent.mkdir()
        fake.write_text(
            "#!/usr/bin/env python3\n"
            "import json, os, sys\n"
            "open(os.environ['DSH_FAKE_RECORD'], 'w', encoding='utf-8').write(json.dumps(sys.argv[1:]))\n",
            encoding="utf-8",
        )
        fake.chmod(0o755)
        env = dict(
            os.environ,
            DSH_HOME=str(root / "home"),
            DSH_FAKE_RECORD=str(record),
            PATH=str(fake.parent) + os.pathsep + os.environ.get("PATH", ""),
        )
        env.pop("DSH_PROFILE", None)

        result = run([node, str(cli), "install", "--profile", "demo", "--source", "."], env=env, cwd=ROOT)
        if result.returncode != 0:
            fail(f"npx entry install failed: {result.stdout}{result.stderr}")
        argv = json.loads(record.read_text(encoding="utf-8"))
        if "add" not in argv or "--save-exact" not in argv or str(ROOT.resolve()) not in argv:
            fail(f"npx entry must resolve a relative --source against the caller cwd, got {argv}")

        profile = root / "home" / "profiles" / "demo"
        profile.mkdir(parents=True)
        (profile / "package.json").write_text(json.dumps({
            "dependencies": {"dsh-agent-mission-team": "github:OOOm/agent-mission-team"},
            "dsh": {"profile": {"bundles": ["dsh-agent-mission-team"]}},
        }), encoding="utf-8")
        result = run([node, str(cli), "update", "--profile", "demo"], env=env, cwd=ROOT)
        if result.returncode != 0:
            fail(f"npx entry update failed: {result.stdout}{result.stderr}")
        argv = json.loads(record.read_text(encoding="utf-8"))
        if "update" not in argv or "--latest" not in argv or "--save-exact" not in argv:
            fail(f"npx entry must refresh installs with pnpm update --latest, got {argv}")

        (profile / "package.json").write_text(json.dumps({
            "dependencies": {"dsh-agent-mission-team": "dsh-agent-mission-team@^0.3.0"},
            "dsh": {"profile": {"bundles": ["dsh-agent-mission-team"]}},
        }), encoding="utf-8")
        result = run([node, str(cli), "install", "--profile", "demo"], env=env, cwd=ROOT)
        if result.returncode != 0:
            fail(f"npx entry install failed: {result.stdout}{result.stderr}")
        argv = json.loads(record.read_text(encoding="utf-8"))
        if "update" not in argv:
            fail(f"npx entry install must keep an existing npm install on its channel, got {argv}")

        result = run([node, str(cli), "install", "--profile", "demo", "--source", "github:OOOm/agent-mission-team"], env=env, cwd=ROOT)
        if result.returncode != 0:
            fail(f"npx entry install --source failed: {result.stdout}{result.stderr}")
        argv = json.loads(record.read_text(encoding="utf-8"))
        if "add" not in argv or "github:OOOm/agent-mission-team" not in argv:
            fail(f"npx entry must switch channels when --source is explicit, got {argv}")

        # P0-4：本地 link 安装的 update --force 必须真正切源（add 默认源），不是 update --latest。
        env.pop("AGENT_MISSION_TEAM_SOURCE", None)
        local_manifest = {
            "dependencies": {"dsh-agent-mission-team": "link:/tmp/agent-mission-team"},
            "dsh": {"profile": {"bundles": ["dsh-agent-mission-team"]}},
        }
        (profile / "package.json").write_text(json.dumps(local_manifest), encoding="utf-8")
        result = run([node, str(cli), "update", "--profile", "demo", "--force"], env=env, cwd=ROOT)
        if result.returncode != 0:
            fail(f"npx entry update --force failed: {result.stdout}{result.stderr}")
        argv = json.loads(record.read_text(encoding="utf-8"))
        if "add" not in argv or "github:OOOm/agent-mission-team" not in argv:
            fail(f"npx entry update --force must add the default source, got {argv}")
        if "update" in argv or "--latest" in argv:
            fail(f"npx entry update --force must not refresh a local link install, got {argv}")

        # install --force 是本地安装换渠道的许可：给了 --source 就必须 add。
        result = run(
            [node, str(cli), "install", "--profile", "demo", "--source", "github:OOOm/agent-mission-team", "--force"],
            env=env,
            cwd=ROOT,
        )
        if result.returncode != 0:
            fail(f"npx entry install --force --source failed: {result.stdout}{result.stderr}")
        argv = json.loads(record.read_text(encoding="utf-8"))
        if "add" not in argv or "github:OOOm/agent-mission-team" not in argv:
            fail(f"npx entry install --force must add the requested source, got {argv}")

        # Packet 不变量：install() 未改，不带 --source 时仍「保持渠道」。
        (profile / "package.json").write_text(json.dumps(local_manifest), encoding="utf-8")
        result = run([node, str(cli), "install", "--profile", "demo", "--force"], env=env, cwd=ROOT)
        if result.returncode != 0:
            fail(f"npx entry install --force without --source failed: {result.stdout}{result.stderr}")
        argv = json.loads(record.read_text(encoding="utf-8"))
        if "add" in argv or "update" not in argv or "--latest" not in argv:
            fail(f"npx entry install --force without --source must keep the current channel, got {argv}")


def check_example() -> None:
    schema = load_json(SCHEMA_PATH)
    assert_supported_schema(schema)
    for name in ("minimal-mission.json", "solo-mission.json"):
        example = load_json(SKILL / "assets" / "examples" / name)
        errors = schema_errors(schema, example)
        if errors:
            fail(f"{name} violates mission.schema.json: {errors}")
        # Validate in the standard missions/<id>/ layout; a team example with
        # `flow` also needs its dedup gate file to exist.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            mission_dir = root / "missions" / example["mission_id"]
            mission_dir.mkdir(parents=True)
            manifest = mission_dir / "mission.json"
            manifest.write_text(json.dumps(example, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            if "flow" in example:
                gate = root / example["flow"]["dedup_check"]
                gate.parent.mkdir(parents=True, exist_ok=True)
                gate.write_text("# DEDUP-CHECK\n\nDraft gate file.\n", encoding="utf-8")
            result = run(
                [
                    sys.executable,
                    str(VALIDATE_SCRIPT),
                    str(manifest),
                    "--root",
                    str(root),
                ]
            )
            if result.returncode != 0:
                fail(f"{name} is invalid: {result.stdout}{result.stderr}")


def check_init() -> None:
    schema = load_json(SCHEMA_PATH)
    assert_supported_schema(schema)
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "missions" / "SMOKE-M-001"
        command = [
            sys.executable, str(INIT_SCRIPT),
            "--out", str(out),
            "--mission-id", "SMOKE-M-001",
            "--title", "Smoke Mission",
            "--objective", "Prove that {{TIMEZONE}} stays literal.",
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
            "DELIVERY_CONTRACT.md",
            "LOOP-LOG.md",
            "decisions/DECISION-001.md",
            "evidence/EVIDENCE-001.md",
        ):
            if not (out / relative).is_file():
                fail(f"init_mission.py did not render {relative}")
        for legacy in ("TEAM_CHARTER.md", "flow/DEDUP-CHECK-001.md"):
            if (out / legacy).exists():
                fail(f"solo init must not render legacy artifact {legacy}")
        contract = (out / "DELIVERY_CONTRACT.md").read_text(encoding="utf-8")
        if "{{TIMEZONE}} stays literal" not in contract:
            fail("init_mission.py expanded user text through a second template pass")
        if "Asia/Shanghai" not in contract:
            fail("init_mission.py did not render the timezone into DELIVERY_CONTRACT.md")

        mission = load_json(manifest)
        if mission.get("execution", {}).get("mode") != "solo":
            fail("default init_mission.py must produce execution.mode solo")
        if "team_manifest" in mission:
            fail("default init_mission.py must not require a team_manifest")
        if mission["execution"].get("loop_log") != "missions/SMOKE-M-001/LOOP-LOG.md":
            fail("init_mission.py did not emit execution.loop_log")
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

        rejected = list(command)
        rejected[rejected.index("--out") + 1] = str(Path(tmp) / "mission-bad-attempts")
        rejected += ["--max-attempts", "0"]
        result = run(rejected)
        if result.returncode == 0:
            fail("init_mission.py accepted an invalid max-attempts limit")

        # --team must keep producing the legacy team shape.
        team_command = [token.replace("SMOKE-M-001", "SMOKE-T-001") for token in command] + ["--team"]
        team_out = Path(tmp) / "missions" / "SMOKE-T-001"
        result = run(team_command)
        if result.returncode != 0:
            fail(f"init_mission.py --team failed: {result.stdout}{result.stderr}")
        team_mission = load_json(team_out / "mission.json")
        if team_mission.get("team_manifest", {}).get("steward") != "FLOW-01":
            fail("init_mission.py --team did not declare the resident steward")
        if team_mission.get("flow", {}).get("wip", {}).get("ready") != 3:
            fail("init_mission.py --team did not emit flow.wip defaults")
        errors = schema_errors(schema, team_mission)
        if errors:
            fail(f"init_mission.py --team produced a schema-invalid Mission: {errors}")
        result = run([sys.executable, str(VALIDATE_SCRIPT), str(team_out / "mission.json")])
        if result.returncode != 0:
            fail(f"init_mission.py --team produced an invalid Mission: {result.stdout}{result.stderr}")


def check_missions() -> None:
    """Run the schema checker and the CLI validator over every local Mission."""
    schema = load_json(SCHEMA_PATH)
    assert_supported_schema(schema)
    manifests = sorted((ROOT / "missions").glob("*/mission.json"))
    if not manifests:
        return
    for manifest in manifests:
        relative = manifest.relative_to(ROOT)
        mission = load_json(manifest)
        errors = schema_errors(schema, mission)
        if errors:
            fail(f"{relative} violates mission.schema.json: {errors}")
        result = run([sys.executable, str(VALIDATE_SCRIPT), str(manifest)])
        if result.returncode != 0:
            fail(f"{relative} is invalid: {result.stdout}{result.stderr}")


def check_evals() -> None:
    """Validate the prompt-based evaluation fixtures without running a model."""
    evals = load_json(SKILL / "evals" / "evals.json")
    if not isinstance(evals, dict) or evals.get("skill_name") != "agent-mission-team":
        fail("evals/evals.json must name the agent-mission-team Skill")
    cases = evals.get("evals")
    if not isinstance(cases, list) or len(cases) < 3:
        fail("evals/evals.json must contain at least three output cases")
    case_ids: set[int] = set()
    case_prompts: set[str] = set()
    for case in cases:
        if not isinstance(case, dict):
            fail("each evals/evals.json case must be an object")
        case_id = case.get("id")
        if not isinstance(case_id, int) or isinstance(case_id, bool):
            fail("each evals/evals.json case needs an integer id")
        if case_id in case_ids:
            fail(f"duplicate eval case id: {case_id}")
        case_ids.add(case_id)
        prompt = case.get("prompt")
        if not isinstance(prompt, str) or not prompt.strip():
            fail(f"eval case {case_id} must have a non-empty prompt")
        if prompt in case_prompts:
            fail(f"duplicate eval prompt in case {case_id}")
        case_prompts.add(prompt)
        expected = case.get("expected_output")
        if not isinstance(expected, str) or not expected.strip():
            fail(f"eval case {case_id} must have a non-empty expected_output")

    queries = load_json(SKILL / "evals" / "eval_queries.json")
    if not isinstance(queries, list):
        fail("evals/eval_queries.json must be an array")
    seen_queries: set[str] = set()
    counts = {True: 0, False: 0}
    for item in queries:
        if not isinstance(item, dict):
            fail("each eval query must be an object")
        query = item.get("query")
        should_trigger = item.get("should_trigger")
        if not isinstance(query, str) or not query.strip():
            fail("each eval query must have a non-empty query")
        if query in seen_queries:
            fail(f"duplicate eval query: {query!r}")
        seen_queries.add(query)
        if not isinstance(should_trigger, bool):
            fail("each eval query must have a boolean should_trigger")
        counts[should_trigger] += 1
    if counts[True] < 8 or counts[False] < 8:
        fail(
            "evals/eval_queries.json needs at least eight should-trigger "
            "and eight should-not-trigger queries"
        )


def check_python() -> None:
    files = [ROOT / "scripts" / "check_package.py", INIT_SCRIPT, VALIDATE_SCRIPT, SKILL / "scripts" / "check_delivery.py"]
    for path in files:
        py_compile.compile(str(path), doraise=True)


def main() -> int:
    check_frontmatter()
    check_files()
    check_evals()
    check_manifests()
    check_version_docs()
    check_playbook()
    check_dsh_bundle()
    check_codebuddy()
    check_paths_module()
    check_dsh_expression()
    check_cli()
    check_example()
    check_python()
    check_init()
    check_missions()
    check_packed_files()
    print("OK: package, docs, DSH bundle, npx entry, CodeBuddy plugin/marketplace, skill, evals, example Mission, initializer, and packed files are valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
