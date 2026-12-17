---
name: voice-generator
description: Synthesize character-specific English speech. Use for this stage of Blockstage production.
---

# Synthesize character-specific English speech

Read cast and dialogue. Deliver timed voice samples.

Choose Flite voice, base pitch and emotion. Listen for difficult words. Change the written pronunciation before changing overall speed.

## Example from the project root

Replace JOB with the logged identifier or episode.json with a single story object when applicable. Generation creates persistent jobs.

```sh
python run.py --doctor
```

## Handoff

Reject silent or clipped phrases and overly long hooks. Follow the stage contract in docs/guide.md from the checkout root.
