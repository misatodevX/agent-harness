from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any


class HarnessError(RuntimeError):
    pass


def _read(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write(path: Path, value: dict[str, Any]) -> None:
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


class Trace:
    def __init__(self, task_dir: Path) -> None:
        self.path = task_dir / "traces" / "run.jsonl"
        self.path.parent.mkdir(exist_ok=True)

    def record(self, **event: Any) -> None:
        event["timestamp"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(event) + "\n")


class Policy:
    def __init__(self, task_dir: Path) -> None:
        self.data = _read(task_dir / "permissions.json")

    def require(self, capability: str) -> None:
        if capability not in self.data["allow"]:
            raise HarnessError(f"Denied by policy: {capability}")


class DemoWorker:
    """A deterministic stand-in for an LLM worker.

    The important part is not its intelligence: it never writes state,
    grants permission or declares DONE.
    """

    def act(self, status: str, task_dir: Path, policy: Policy) -> tuple[str, str]:
        if status == "PLANNING":
            policy.require("repository_read")
            return "REPAIRING", "reproduced duplicate charge"
        if status == "REPAIRING":
            policy.require("worktree_write")
            worktree = task_dir / "worktree"
            (worktree / "payments").mkdir(parents=True, exist_ok=True)
            (worktree / "tests").mkdir(exist_ok=True)
            (worktree / "payments" / "retry.py").write_text(
                "# Check idempotency before creating a charge.\n", encoding="utf-8"
            )
            (worktree / "tests" / "duplicate_charge_regression.passed").write_text("PASS\n")
            (worktree / "tests" / "payment_regression.passed").write_text("PASS\n")
            return "VERIFYING", "created scoped patch and regression evidence"
        if status == "VERIFYING":
            policy.require("test_runner")
            return "VERIFYING", "requested mechanical completion check"
        raise HarnessError(f"No action for state {status}")


class Harness:
    def __init__(self, task_dir: Path) -> None:
        self.task_dir = task_dir
        self.state_path = task_dir / "state.json"
        self.task = _read(task_dir / "task.json")
        self.policy = Policy(task_dir)
        self.trace = Trace(task_dir)

    def state(self) -> dict[str, Any]:
        return _read(self.state_path)

    def _save(self, state: dict[str, Any]) -> None:
        _write(self.state_path, state)

    def _completion_gates(self) -> list[dict[str, Any]]:
        checks = _read(self.task_dir / "checks.json")["checks"]
        return [
            {"name": check["name"], "passed": (self.task_dir / check["path"]).exists()}
            for check in checks
        ]

    def run(self, max_cycles: int = 10) -> dict[str, Any]:
        state = self.state()
        worker = DemoWorker()

        for _ in range(max_cycles):
            if state["status"] in {"DONE", "ESCALATED", "STOPPED"}:
                return state

            before = state["status"]
            after, result = worker.act(before, self.task_dir, self.policy)
            state["status"] = after
            state["completed"].append(result)
            self.trace.record(task_id=state["task_id"], state_before=before,
                              action="worker_cycle", result=result, state_after=after)

            if after == "VERIFYING":
                gates = self._completion_gates()
                self.trace.record(task_id=state["task_id"], action="completion_gates", results=gates)
                if all(gate["passed"] for gate in gates):
                    state["status"] = "DONE"
                    state["completion_evidence"] = gates
                    self.trace.record(task_id=state["task_id"], action="accept_completion", result="DONE")

            self._save(state)

        state["status"] = "ESCALATED"
        state["blocked_by"] = "cycle_budget_exceeded"
        self._save(state)
        self.trace.record(task_id=state["task_id"], action="escalate", reason=state["blocked_by"])
        return state
