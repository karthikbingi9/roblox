---
name: script-writer
description: Format speakable alternating English lines for synthesis. Use for this stage of Blockstage production.
---

# Format speakable alternating English lines for synthesis

Read story outline. Deliver episode.json.

Copy one object from examples/stories.json. Alternate cast indices starting with zero. Follow config/prompt.txt and spell out numbers.

## Example from the project root

Replace JOB with the logged identifier or episode.json with a single story object when applicable. Generation creates persistent jobs.

```sh
python run.py --script episode.json --preview
```

## Handoff

Run studio.story.check and fix word counts before rendering. Follow the stage contract in docs/guide.md from the checkout root.
