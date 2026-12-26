#!/usr/bin/env python3
"""Deterministic delivery checks for a solo Mission: scope, approval gate, Loop completion.

This is the executable companion to the prose Delivery Contract. It never approves
anything; it exits non-zero when a machine-checkable gate fails.

Usage:
  python3 check_delivery.py missions/<id>/mission.json [--root <repo>] [--base <git-ref>]
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from validate_mission import validate  # noqa: E402

CLOSED_STATUSES = {"closed", "merged"}
BOOKKEEPING_PREFIX = "missions/"


def covers(path: str, patterns: list[str]) -> bool:
    """A pattern covers a path when it equals it, prefixes a directory, or fnmatches it."""
    for pattern in patterns:
        clean = pattern.rstrip("/")
        if path == clean or path.startswith(clean + "/") or fnmatch.fnmatch(path, pattern):
            return True
    return False


def git_output(root: Path, args: list[str]) -> tuple[int, str, str]:
    result = subprocess.run(
        ["git", "-C", str(root), *args], text=True, capture_output=True
    )
    return result.returncode, result.stdout, result.stderr


def git_ref_exists(root: Path, ref: str) -> bool:
    code, _, _ = git_output(root, ["rev-parse", "--verify", "--quiet", ref])
    return code == 0


def pick_base(root: Path, manifest: dict[str, Any], explicit: str | None) -> str:
    if explicit:
        return explicit
    base_ref = str(manifest.get("repository", {}).get("base_ref") or "HEAD")
    remote = f"origin/{base_ref}"
    return remote if git_ref_exists(root, remote) else base_ref


def changed_paths(root: Path, base: str) -> tuple[list[str], list[str]]:
    """Paths changed since ``base`` (committed or not) plus untracked files."""
    errors: list[str] = []
    changed: set[str] = set()
    code, out, err = git_output(root, ["diff", "--name-only", "-z", base])
    if code != 0:
        errors.append(f"cannot diff against base {base!r}: {err.strip() or out.strip()}")
    else:
        changed.update(p for p in out.split("\0") if p)
    code, out, err = git_output(root, ["ls-files", "--others", "--exclude-standard", "-z"])
    if code != 0:
        errors.append(f"cannot list untracked files: {err.strip() or out.strip()}")
    else:
        changed.update(p for p in out.split("\0") if p)
    return sorted(changed), errors


def parse_loop_rows(text: str) -> list[dict[str, str]]:
    """Parse the LOOP-LOG.md pipe table into rows keyed by the lower-cased header names."""
    rows: list[dict[str, str]] = []
    header: list[str] | None = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line.startswith("|") or not line.endswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if header is None:
            if any(cell.lower() == "loop" for cell in cells) and any(
                cell.lower() == "status" for cell in cells
            ):
                header = [cell.lower() for cell in cells]
            continue
        if all(set(cell) <= set("-: ") for cell in cells):
            continue
        if len(cells) != len(header):
            continue
        rows.append(dict(zip(header, cells)))
    return rows


def check_delivery(manifest: dict[str, Any], root: Path, base: str | None = None) -> list[str]:
    errors = list(validate(manifest, root))
    if errors:
        return errors

    approval = manifest.get("approval", {})
    scope = manifest.get("scope", {})
    allowed = list(scope.get("allowed_paths", []))
    forbidden = list(scope.get("forbidden_paths", []))
    execution = manifest.get("execution", {}) if isinstance(manifest.get("execution"), dict) else {}
    mission_id = manifest.get("mission_id", "")

    selected_base = pick_base(root, manifest, base)
    changed, diff_errors = changed_paths(root, selected_base)
    errors.extend(diff_errors)

    # Mission records are evidence bookkeeping, not product scope.
    product_changes = [p for p in changed if not p.startswith(BOOKKEEPING_PREFIX)]

    if approval.get("state") != "approved":
        if product_changes:
            errors.append(
                "contract is not approved but product files changed since "
                f"{selected_base}: {product_changes[:5]} (see allowed/forbidden scope)"
            )
    else:
        for path in product_changes:
            if covers(path, forbidden):
                errors.append(f"changed path is forbidden by scope.forbidden_paths: {path}")
            elif not covers(path, allowed):
                errors.append(
                    f"changed path is outside scope.allowed_paths: {path} "
                    f"(allowed: {allowed})"
                )

    if manifest.get("status") in CLOSED_STATUSES:
        loop_log = execution.get("loop_log") if isinstance(execution, dict) else None
        if not isinstance(loop_log, str) or not loop_log:
            loop_log = f"missions/{mission_id}/LOOP-LOG.md"
        log_path = root / loop_log
        if not log_path.is_file():
            errors.append(
                f"closed Mission needs its Loop log at {loop_log} (statuses and evidence)"
            )
        else:
            rows = parse_loop_rows(log_path.read_text(encoding="utf-8"))
            if not rows:
                errors.append(f"{loop_log} has no Loop rows")
            for row in rows:
                loop = row.get("loop", "?")
                status = row.get("status", "")
                if status != "PASS":
                    errors.append(f"Loop {loop} is {status or 'empty'}, not PASS; a Mission cannot close")
                if not row.get("evidence / next", ""):
                    errors.append(f"Loop {loop} PASS has no evidence")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", help="Path to mission.json")
    parser.add_argument("--root", help="Repository root (default: nearest git ancestor of the manifest)")
    parser.add_argument("--base", help="Git ref to diff against (default: origin/<base_ref> when it exists)")
    args = parser.parse_args()

    path = Path(args.manifest).expanduser().resolve()
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}")
        return 2
    if args.root:
        root = Path(args.root).expanduser().resolve()
    else:
        root = path.parent
        while root != root.parent and not (root / ".git").exists():
            root = root.parent
    errors = check_delivery(manifest, root, args.base)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print(f"OK: {path} — scope, approval gate and Loop completion checks pass")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
