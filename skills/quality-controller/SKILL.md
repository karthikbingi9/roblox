---
name: quality-controller
description: Check technical gates and review weighted proxies. Use for this stage of Blockstage production.
---

# Check technical gates and review weighted proxies

Read finished job ID. Deliver quality.json.

Decode frames and audio again. Read individual checks before scores. Watch beginning, middle and payoff, then review the full master for defects.

## Example from the project root

Replace JOB with the logged identifier or episode.json with a single story object when applicable. Generation creates persistent jobs.

```sh
python run.py --inspect JOB
```

## Handoff

Any failed gate blocks scheduling regardless of score. Follow the stage contract in docs/guide.md from the checkout root.
