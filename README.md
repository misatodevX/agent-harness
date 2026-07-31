# Agent Harness

**A GitHub merge gate for AI agent pull requests.**

An agent can claim it fixed the bug. This action asks for receipts before the
pull request is allowed through.

It turns the article's ideas into working primitives:

- task contracts defined before work begins;
- persistent state outside the chat;
- explicit permissions;
- bounded execution cycles;
- mechanical completion gates;
- append-only traces.

The model may propose a result. **Only the harness can accept `DONE`.**

## What it blocks

- an agent editing files outside its assigned scope;
- a "done" claim without a machine-readable evidence file;
- a PR whose required checks do not actually pass.

The gate is deliberately boring: JSON evidence, path rules, and commands that
can be replayed by CI. That is the point. The model is not its own auditor.

## Use it in a repository

```yaml
# .github/workflows/agent-pr-gate.yml
jobs:
  verify-agent-work:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      - uses: your-org/agent-harness@v0
        with:
          base-ref: origin/${{ github.base_ref }}
```

Add `.agent-harness/gate.json` to define allowed paths and checks, then require
the workflow before merge.

## Run the demo

Requires Python 3.11+ and no dependencies.

```text
Double-click run.cmd

Or run from a terminal:
run.cmd run --task examples/checkout
run.cmd status --task examples/checkout
```

No installation is required for the demo. The launcher uses your local Python,
or the Codex bundled runtime when it is available.


The demo repairs a synthetic duplicate-charge bug inside an isolated worktree. Completion is accepted only after three independent file-based checks pass.

## Why this exists

Long-running agents fail when their state, goal, permissions and proof of success live inside one conversation. This project keeps all four outside the model:

```text
examples/checkout/
├── task.json          # objective, constraints, definition of success
├── state.json         # resumable state
├── permissions.json   # capabilities the worker can use
├── checks.json        # completion gates
├── traces/run.jsonl   # action history
└── worktree/          # isolated files the worker may change
```

The worker is deliberately boring. Swap it for an LLM integration later; do not hand that integration authority over state, policy or completion.

## Production note

This is a starter, not a security sandbox. A real deployment should connect deterministic checks to CI, scope credentials, isolate execution, add approval workflows, and preserve traces in durable storage.
