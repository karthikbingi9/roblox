# Repository audit

Base 14031a0 on main. The review used a GitHub file snapshot reconstructed from the available commit list after HTTPS clone failed certificate verification. It covered the CLI, renderer, model and upload adapters, installers, tests, configuration, example data, documentation, agent handoffs and workflow. This was a targeted review, not a proof of complete historical coverage.

| Finding | Change | Residual risk |
|---|---|---|
| Retry erased board after encoder failure | SHA-256 checkpoint over inputs and assets | A damaged component rebuilds the whole audio stage |
| Two resume processes could select the same job | OS lock across the local CLI operation | No distributed lease |
| Whole-film frame differences allocated large arrays | Overlapping 64-transition batches | Downscaled frames and PCM still reside in memory |
| Sequential speech used one shared text path | Isolated temporary folders and bounded concurrency | FFmpeg can start its own threads |
| Fixed gesture and reaction timing | Style variation and measured speech endpoint | No collision solver |
| Model emitted loosely shaped JSON | Schema, bounded body and repair feedback | Needs a compatible local model |
| Upload response accepted without checking schedule | Read back private status and scheduled instant | Reconcile ambiguous responses manually |
| Repeated directions across 25 skill files | One shared handoff contract | Agent host discovery untested |
