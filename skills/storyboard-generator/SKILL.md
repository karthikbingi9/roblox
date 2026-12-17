---
name: storyboard-generator
description: Time shots and acting against voice tracks. Use for this stage of Blockstage production.
---

# Time shots and acting against voice tracks

Read story and measured dialogue. Deliver board.json.

Read the generated line starts and stops. Match each beat to a single focal point. Edit the shot selector in studio/audio.py for custom blocking.

## Example from the project root

Replace JOB with the logged identifier or episode.json with a single story object when applicable. Generation creates persistent jobs.

```sh
python run.py --generate --preview
```

## Handoff

Every frame must belong to a beat and the last end must fit sixty seconds. Follow the stage contract in docs/guide.md from the checkout root.
