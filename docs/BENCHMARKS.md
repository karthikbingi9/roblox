# CPU measurements

Debian 13, Python 3.12.16, NumPy 2.3.5, Mesa llvmpipe LLVM 19.1.7. One fresh output directory per comparison, first bundled story, CPU device, default x264 settings. Wall time came from a monotonic clock around the CLI. Memory is Linux RUSAGE_CHILDREN ru_maxrss in KiB, the largest child peak rather than aggregate process-tree RAM.

| Run | Before | Updated | Change |
|---|---:|---:|---:|
| 1080 × 1920, 30 fps | 48.280 s | 47.923 s | 0.74% faster |
| Master peak | 438964 | 410192 | 6.55% lower |
| Master job directory including MP4 | 23899228 bytes | 24341945 bytes | 1.85% larger |
| 360 × 640, 15 fps | 9.211 s | 9.048 s | 1.77% faster |
| Preview peak | 148568 | 149816 | 0.84% higher |

The master changed from 33.23 to 33.70 seconds due to voice tails. Both scored 92. These single runs include startup, synthesis, render, encode and QA. They do not establish statistical significance. Measurements preceded the final profile selector and metadata wiring. No isolated render timing, peak temporary storage or GPU figures were collected. The requested speed and RAM targets were missed.

To reproduce on Linux use separate fresh checkouts and run `/usr/bin/time -v python run.py --generate --device cpu` in each. Add `--preview` in separate clean checkouts. Avoid deleting production history.
