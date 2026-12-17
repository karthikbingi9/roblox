# Optimization report

The renderer compiles indoor scenery after its first draw so nested mesh lists already exist. Every GL initialization clears context-specific handles. The synchronous encoder consumes a view of the RGB buffer before the next frame overwrites it. Callers outside the encoder still receive independent bytes.

Voice generation uses ordered thread-pool results. Each line gets a private workspace, a longer tail and a short fade. Music is mixed in float32. Smoothed camera travel, eye movement, blink phase, thumb geometry and elbow motion vary the performance. The mouth remains amplitude-driven.

A completed encode moves atomically from encoding.mp4 to draft.mp4. A technical failure blocks promotion. The original proxy threshold remains 85 for compatibility.  The JSON field technicalScore awards ten points per gate. The checks cover format, duration and frame count, brightness and contrast, motion, signal level and gaps, envelope correlation, caption text and boundaries, cast, hook duration and script match. Every gate is required. A pass cannot certify entertainment value.

See [benchmarks](BENCHMARKS.md) before choosing a profile. Timing differences are small. Profile GPU readback and raw RGB transfer separately on target hardware before pursuing a hardware encoder.
