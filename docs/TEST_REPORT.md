# Test report

Baseline 10 tests passed. Updated 15 tests passed with python -m unittest discover -s tests -v. The invalid MP4 error is expected in the corruption test. New cases cover exclusive access, checkpoint reuse and tampering, disk reserve, model repair and fallback, plus simulated scheduled upload and duplicate rejection.

| Bundled episode | Seconds | Proxy score | Gates passed | Minimum voice envelope correlation |
|---|---:|---:|---:|---:|
| Principal for Nine Minutes | 33.70 | 92 | 10/10 | 0.975 |
| The Ocean Wants a Refund | 32.17 | 93 | 10/10 | 0.985 |
| My Shadow Has a Job | 31.40 | 92 | 10/10 | 0.983 |

All three CPU masters used 1080 × 1920, 30 fps, H.264 and AAC. Recomputed SHA-256 matched each report. A frame at five seconds was sampled per episode. No full subjective viewing or listening panel was conducted. No video was published.

Low, performance and quality each passed a first-story render at 360 × 640 and 15 fps. Preview and balanced also ran locally. CLI doctor, dry run, bash syntax, compileall, selected Ruff checks and mypy on the new test module passed. See SECURITY_AUDIT.md for dependency findings.

Live OAuth, live Ollama, Windows rendering, Ubuntu versions, hardware acceleration, clean installs, service startup and multi-day endurance still need validation. The workflow adds a Windows recovery suite and Linux render jobs. A local run does not establish a hosted CI pass.
