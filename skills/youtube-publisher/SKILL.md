---
name: youtube-publisher
description: Schedule an explicitly authorized reviewed master via OAuth. Use for this stage of Blockstage production.
---

# Schedule an explicitly authorized reviewed master via OAuth

Read approved file hash and channel settings. Deliver video ID and reserved slot.

Follow docs/guide.md. Verify channel, consent, audience and synthetic settings. Only invoke publish with explicit approval of the actual video and timing.

## Example from the project root

Replace JOB with the logged identifier or episode.json with a single story object when applicable. Generation creates persistent jobs.

```sh
python run.py --inspect JOB
```

## Handoff

Never retry an uncertain upload until reconciled in Studio. Follow the stage contract in docs/guide.md from the checkout root.
