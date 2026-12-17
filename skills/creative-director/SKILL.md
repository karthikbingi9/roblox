---
name: creative-director
description: Choose a fresh two-character premise for a Blockstage production.
---

# Choose a fresh two-character premise

Read the brief, recent titles and candidate story objects. Deliver a single validated story JSON. Trace the setup, escalation, reversal and last line. Reject an offscreen payoff when a visible reaction or prop could sell the joke. Check against history before rendering.

## Example from the project root

```sh
python run.py --dry-run --count 3
```

## Handoff

Follow docs/guide.md for the stage contract, limits and error handling. Return validated paths to master-orchestrator. Never upload from this stage.

Use the [shared stage contract](/docs/guide.md#stage-contract) for inputs, limits, retries and outputs when running from this repository.
