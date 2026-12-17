---
name: lip-sync
description: Check dialogue-driven mouth envelopes. Use for this stage of Blockstage production.
---

# Check dialogue-driven mouth envelopes

Read voice samples and board.json. Deliver 50 Hz mouth track.

Compare each envelope to the mix at the line start. Only the speaker should open their mouth rhythmically. Keep the listener reaction independent.

## Example from the project root

Replace JOB with the logged identifier or episode.json with a single story object when applicable. Generation creates persistent jobs.

```sh
python run.py --inspect JOB
```

## Handoff

Reject correlation below 0.60. Inspect closures manually. Follow the stage contract in docs/guide.md from the checkout root.
