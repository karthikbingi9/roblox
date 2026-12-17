---
name: asset-manager
description: Audit reusable meshes and sound assets. Use for this stage of Blockstage production.
---

# Audit reusable meshes and sound assets

Read studio/gl.py and studio/audio.py. Deliver asset provenance record.

Keep procedural assets in source. Record creator, terms and source before adding third-party data. Cache only static local meshes.

## Example from the project root

Replace JOB with the logged identifier or episode.json with a single story object when applicable. Generation creates persistent jobs.

```sh
python run.py --doctor
```

## Handoff

Exclude unlicensed models, ripped game files and unknown voice rights. Follow the stage contract in docs/guide.md from the checkout root.
