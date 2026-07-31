"""A small, dependency-free merge gate for AI agent pull requests."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path


def fail(message: str) -> None:
    print(f"::error::{message}")
    print(f"FAILED — {message}")
    raise SystemExit(1)


def run(command: str) -> None:
    print(f"\n$ {command}")
    result = subprocess.run(command, shell=True, text=True)
    if result.returncode:
        fail(f"Required check failed: {command}")


def changed_files(base_ref: str) -> list[str]:
    if not base_ref:
        return []
    result = subprocess.run(
        ["git", "diff", "--name-only", f"{base_ref}...HEAD"],
        check=True,
        capture_output=True,
        text=True,
    )
    return [line.strip() for line in result.stdout.splitlines() if line.strip()]


def allowed(path: str, rules: list[str]) -> bool:
    return any(path == rule or path.startswith(rule.rstrip("/") + "/") for rule in rules)


def main() -> None:
    config_path = Path(os.environ.get("INPUT_CONFIG", ".agent-harness/gate.json"))
    if not config_path.exists():
        fail(f"Missing gate config: {config_path}")

    config = json.loads(config_path.read_text(encoding="utf-8"))
    evidence = Path(config["evidence_file"])
    if not evidence.exists():
        fail(f"Missing agent evidence: {evidence}")

    report = json.loads(evidence.read_text(encoding="utf-8"))
    required_fields = {"task_id", "summary", "tests", "changed_files"}
    missing = required_fields - set(report)
    if missing:
        fail(f"Evidence is incomplete: missing {', '.join(sorted(missing))}")

    base_ref = os.environ.get("INPUT_BASE_REF", "")
    changed = changed_files(base_ref)
    allowed_paths = config.get("allowed_paths", [])
    if changed and allowed_paths:
        violations = [path for path in changed if not allowed(path, allowed_paths)]
        if violations:
            fail("Change escaped the allowed scope: " + ", ".join(violations))

    for command in config.get("required_checks", []):
        run(command)

    print("\nPASS — evidence exists, scope is valid, required checks passed.")


if __name__ == "__main__":
    main()
