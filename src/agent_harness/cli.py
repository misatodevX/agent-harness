from __future__ import annotations

import argparse
from pathlib import Path

from .core import Harness


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspectable agent control loop")
    parser.add_argument("command", choices=["run", "status"])
    parser.add_argument("--task", required=True, type=Path)
    parser.add_argument("--max-cycles", type=int, default=10)
    args = parser.parse_args()

    harness = Harness(args.task)
    if args.command == "run":
        state = harness.run(args.max_cycles)
    else:
        state = harness.state()

    print(f"{state['task_id']}: {state['status']}")
    for item in state.get("completed", []):
        print(f"- {item}")
