---
name: analytics-learning
description: Evaluate tracked video performance for a Blockstage production.
---

# Evaluate tracked video performance

Read authorized statistics for up to twenty local upload IDs. Deliver output/feedback.json with title and stats. Require channel authorization. Treat missing data as unknown and counts as weak signals. Never copy the top story or infer audience retention from views. If access fails, stop.

## Example from the project root

```sh
python run.py --config local.json --analytics
```

## Handoff

Follow docs/guide.md for the stage contract, limits and error handling. Return validated paths to master-orchestrator. Never upload from this stage.

Use the [shared stage contract](/docs/guide.md#stage-contract) for inputs, limits, retries and outputs when running from this repository.
