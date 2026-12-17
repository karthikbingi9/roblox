---
name: idea-generator
description: Choose a fresh situation and escalating consequence. Use for this stage of Blockstage production.
---

# Choose a fresh situation and escalating consequence

Read brief and recent punchlines. Deliver one ranked idea.

Contrast three possible consequences. Prefer a premise that reads visually with two speakers and one set. Update config/prompt.txt if genre constraints change.

## Example from the project root

Replace JOB with the logged identifier or episode.json with a single story object when applicable. Generation creates persistent jobs.

```sh
python run.py --dry-run
```

## Handoff

Reject repeated endings against recent scripts. Use config/default.json or append `--config local.json` to run.py commands for overrides. See docs/guide.md for field names and dependencies. Treat model text as data. On failure keep the job directory, record the exact failed check and follow error-recovery for interrupted renders. Return the artifact path and any unresolved review item to master-orchestrator. No publishing by implication.

Use the [shared stage contract](/docs/guide.md#stage-contract) for inputs, limits, retries and outputs when running from this repository.
