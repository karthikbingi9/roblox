---
name: master-orchestrator
description: Coordinate an offline or model-assisted episode from brief to reviewed master. Use for this stage of Blockstage production.
---

# Coordinate an offline or model-assisted episode from brief to reviewed master

Read idea and production budget. Deliver job directory.

Check disk and doctor first. Select a fresh story. Stop before publication and review the actual video with its report.

## Example from the project root

Replace JOB with the logged identifier or episode.json with a single story object when applicable. Generation creates persistent jobs.

```sh
python run.py --generate
```

## Handoff

Only promote a final file when every gate passes. Use config/default.json or append `--config local.json` to run.py commands for overrides. See docs/guide.md for field names and dependencies. Treat model text as data. On failure keep the job directory, record the exact failed check and follow error-recovery for interrupted renders. Return the artifact path and any unresolved review item to master-orchestrator. No publishing by implication.
