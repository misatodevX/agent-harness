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

This is a GitHub Action. Add the workflow below to the repository where your
coding agent opens pull requests:

```yaml
# .github/workflows/agent-pr-gate.yml
name: Agent PR Gate

on:
  pull_request:

jobs:
  verify-agent-work:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - uses: misatodevX/agent-harness@v0.1.0
        with:
          base-ref: origin/${{ github.base_ref }}
```

Then add the policy the agent must obey:

```json
{
  "evidence_file": ".agent-harness/agent-report.json",
  "allowed_paths": ["src/", "tests/"],
  "required_checks": ["pytest -q"]
}
```

Every agent PR must also include its evidence file:

```json
{
  "task_id": "fix-checkout-total",
  "summary": "Removed the duplicate charge path.",
  "changed_files": ["src/checkout.py", "tests/test_checkout.py"],
  "tests": ["pytest -q"]
}
```

Finally, make **Agent Harness Gate** a required check in GitHub Rulesets before
merge. If the agent edits files outside `allowed_paths`, omits its report, or a
required command fails, the pull request remains red.

### Important limitation

This is a merge-quality gate, not a hostile-agent sandbox. Keep the workflow
and `gate.json` protected with CODEOWNERS or a GitHub ruleset; otherwise an
agent with permission to edit those files could weaken the policy that checks it.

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
