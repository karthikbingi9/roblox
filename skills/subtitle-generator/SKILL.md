---
name: subtitle-generator
description: Create and check animated phrase captions. Use for this stage of Blockstage production.
---

# Create and check animated phrase captions

Read spoken words and timestamps. Deliver edit.ass.

Group short phrases at measured line boundaries. Keep the highlighted final word legible and within mobile margins. Check the longest group.

## Example from the project root

Replace JOB with the logged identifier or episode.json with a single story object when applicable. Generation creates persistent jobs.

```sh
python run.py --inspect JOB
```

## Handoff

Compare normalized caption text and line edges with the script. Follow the stage contract in docs/guide.md from the checkout root.
