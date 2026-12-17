---
name: performance-optimizer
description: Profile rendering and cache reuse for a Blockstage production.
---

# Profile rendering and cache reuse

Read hardware diagnostics and benchmark metrics. Deliver a comparison of seconds, shot indices and cache hits in JSON. Match device, preset, text and frame count, then compare cold and repeat wall times. Investigate any unchanged shots that rebuilt. Keep one checkout per worker.

## Example from the project root

```sh
python run.py --benchmark --preview --device cpu
```

## Handoff

Follow docs/guide.md for the stage contract, limits and error handling. Return validated paths to master-orchestrator. Never upload from this stage.

Use the [shared stage contract](/docs/guide.md#stage-contract) for inputs, limits, retries and outputs when running from this repository.
