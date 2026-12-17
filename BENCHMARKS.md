# CPU benchmark

Measured on a shared Linux host with 9 visible Intel Xeon Platinum 8573C CPUs, 9,967 MiB RAM, Debian 13, Mesa llvmpipe LLVM 19.1.7, FFmpeg 7.1.6, Python 3.12.16 and NumPy 2.3.5. No NVIDIA device was available.

## Same script and encoding target

Principal for Nine Minutes, first supplied script, Flite, CPU, x264 veryfast CRF 17 and AAC. Each run invoked run.render in a new interpreter after imports. Both implementations used the same local files for the original story and cast. New runs used two shot workers. A repeat reused the same job directory. Story generation and queue overhead are excluded. The low-resolution comparison kept the balanced encoder rather than the faster CLI preview preset.

| Measurement | Original | New cold | New repeat |
|---|---:|---:|---:|
| 1080 × 1920, 30 fps wall seconds | 36.649 | 30.894 | 3.354 |
| Frames / output seconds | 997 / 33.23 | 954 / 31.80 | 954 / 31.80 |
| Voice, edit and audio preparation s | 1.617 | 0.522 | 0.095 |
| Inspection s | 1.860 | 1.762 | 1.927 |
| Remaining time including render and encode s | 33.172 | 28.610 | 1.332 |
| Parent plus child CPU seconds | 172.04 | 156.02 | 12.09 |
| Average busy CPU equivalents | 4.69 | 5.05 | 3.60 |
| Largest child max RSS KiB | 412380 | 289004 | 152904 |
| Job disk bytes including local cache | 23899228 | 46585257 | 46585066 |
| Final MP4 bytes | 22254677 | 21416843 | 21416843 |
| 360 × 640, 15 fps wall seconds | 7.305 | 6.337 | 1.803 |
| 360 × 640 final bytes | 5316760 | 5112676 | 5112676 |

A single cold comparison reduced total time by 15.7%. The revised edit contains 4.3% fewer frames. Wall time per output frame fell from 36.76 to 32.38 ms, about 11.9%. The cold target of 30–50% remains unmet. Storing shot files almost doubled job storage. Repeat work reused 12 voices and 12 shots and produced a byte-identical MP4 at each resolution. Independent hard checks passed in each version. The baseline proxy score of 92 has no equivalent human assessment.

The timing wrapper used time.monotonic around render, produce and inspect, resource.getrusage for parent and child CPU and child max RSS, and file sizes under the job directory. Child RSS is not simultaneous process-tree memory. Rendering and encoding overlap. No isolated encoder, GPU, VRAM, energy or billing readings were available. The fixed-script comparisons used zero language-model calls or tokens. Local computation and electricity still have costs. One run per condition gives no confidence interval.

## Reproduction

Run `python run.py --benchmark --device cpu` for the current cold and repeat pair. For comparison in separate, clean baseline and upgraded checkouts, activate matching environments and run this from each root. Use a new output path for a cold run, the same path for a repeat. The following uses a local cache under the experiment directory. Allow for host load and FFmpeg version.

```bash
python - <<'PY'
import resource, time, run
from pathlib import Path
d = Path("output/experiments/full")
d.mkdir(parents=True, exist_ok=True)
cfg = dict(run.read("config/default.json"), device="cpu", width=1080, height=1920, fps=30)
script = run.read("examples/stories.json")[0]
start = time.monotonic()
report = run.render(d, script, cfg)
print(time.monotonic()-start, report)
print(sum(p.stat().st_size for p in d.rglob("*") if p.is_file()))
for who in (0, -1):
    r = resource.getrusage(who)
    print(who, r.ru_utime + r.ru_stime, r.ru_maxrss)
PY
```

A separate CLI preview benchmark used ultrafast CRF 21 and measured 5.791 s cold, 1.719 s repeat. A real three-job Kokoro preview batch took 15.17, 11.86 and 12.17 s including preparation of 9.80, 6.84 and 7.21 s respectively. All three began with zero voice hits. These timings cover a different quality and speech profile. They are excluded from the Flite comparison.

## Alternative renderer trial

The optional comparison script reconstructs the actual sample geometry and camera in Blender. With a reviewed job, run `blender -b -t 4 --factory-startup -P tools/compare_frame.py -- output/JOB`. It writes workbench.png at 0.5 seconds. No Blender dependency is needed for production.

Table for Yesterday at 360 × 640 on CPU, before grading or captions, produced the same jump and restaurant layout. Blender 4.3.2 Workbench with eight AA samples, shadows and cavity took 0.095 s for object setup and 6.345 s for its first PNG. EGL reported a context mismatch before successful output. OpenGL took 0.077 s to start, 0.083 s to draw and 0.103 s for FFmpeg PNG conversion. This is a single cold still with different shading and antialiasing, not a throughput comparison. Workbench softened edges and added contact shading, but muted the costumes and facial features. OpenGL retained stronger color contrast and reuses existing animation code without an extra application. No GPU comparison or Blender episode was run.

## Additional landscape check

A 1920 × 1080, 60 fps ultra render passed technical inspection on CPU with 1,907 frames. New shots with 12 existing voice hits took 67.499 s and a repeat took 4.508 s. This check exposed an issue in the benchmark command. Its initial pass could reuse the production speech cache. The benchmark now isolates both caches in a nested temporary folder. The main before-and-after comparison above already used independent job folders. The 60 fps check covers encoding and the technical gates only.
