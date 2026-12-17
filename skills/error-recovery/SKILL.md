---
name: error-recovery
description: Recover a failed render without duplicate generation. Use for this stage of Blockstage production.
---

# Recover a failed render without duplicate generation

Read events.jsonl and pending job. Deliver rechecked master.

Find the first error. Repair dependencies or disk space. Stop other workers and resume the oldest unfinished job. Keep upload reservations separate.

## Example from the project root

Replace JOB with the logged identifier or episode.json with a single story object when applicable. Generation creates persistent jobs.

```sh
python run.py --resume
```

## Handoff

Confirm the same job ID reaches ready and has a passing hash. Follow the stage contract in docs/guide.md from the checkout root.
