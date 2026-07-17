# Agent Safety Guardrail

A safety guardrail system that constrains and validates AI agent actions to prevent unsafe or unintended behavior.

## What it does
- Intercepts and validates actions an AI agent attempts to take before execution
- Applies rule-based checks to catch unsafe, out-of-scope, or unintended agent behavior
- Designed to sit as a safety layer around tool-using AI agents

## Tech stack
Python

## Usage
```bash
python guardrail.py --agent-config config.json
```

## Notes
Built as part of a broader exploration of safe, reliable AI agent design — see also `agent-trace-debugger` for related debugging tooling.
