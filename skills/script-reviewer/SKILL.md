---
name: script-reviewer
description: Validate a script before expensive media work. Use for this stage of Blockstage production.
---

# Validate a script before expensive media work

Read episode.json. Deliver script findings.

Check each pronoun against the last speaker. Remove filler. Verify the first line can finish within two seconds using the generated board.

## Example from the project root

Replace JOB with the logged identifier or episode.json with a single story object when applicable. Generation creates persistent jobs.

```sh
python -c "from studio.story import *; check(read('episode.json'))"
```

## Handoff

Reject unsafe markup or invalid roles. Return failed lines to the writer. Follow the stage contract in docs/guide.md from the checkout root.
