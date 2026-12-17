"""One GL context per render process, one independently reusable clip per beat."""

import hashlib
import json
import math
import os
import subprocess as sp
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from . import gl, scene
from .story import read, write


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def initialize(w, h, device):
    os.environ.setdefault("LP_NUM_THREADS", "3")
    print(gl.start(w, h, device), flush=True)


def encode(task):
    folder, job, index, first, last, key = task
    w, h, fps, _ = job["format"]
    target = folder / f"shot-{index:02}.mp4"
    temp = target.with_suffix(".part.mp4")
    preset, crf = job["encode"]
    # Use absolute frame time while painting captions, local PTS for concatenation.
    vf = f"vflip,eq=saturation=1.07:gamma=1.04,setpts=PTS+{first},ass=edit.ass,setpts=PTS-STARTPTS,format=yuv420p"
    cmd = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-filter_threads",
        "1",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{w}x{h}",
        "-r",
        str(fps),
        "-i",
        "-",
        "-vf",
        vf,
        "-c:v",
        "libx264",
        "-threads",
        "2",
        "-preset",
        preset,
        "-crf",
        str(crf),
        "-video_track_timescale",
        str(fps * 1000),
        temp.name,
    ]
    start = time.monotonic()
    draw = 0.0
    with sp.Popen(cmd, cwd=folder, stdin=sp.PIPE) as proc:
        for i in range(first, last):
            before = time.monotonic()
            pixels = scene.frame(job["lines"], job["cast"], job["place"], i / fps, w, h)
            draw += time.monotonic() - before
            proc.stdin.write(pixels)
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("encode failed")
    temp.replace(target)
    write(
        target.with_suffix(".json"),
        dict(
            key=key,
            sha=digest(target),
            frames=last - first,
            wall=time.monotonic() - start,
            draw=draw,
        ),
    )


def render(folder):
    job = read(folder / "board.json")
    w, h, fps, n = job["format"]
    workers = job["workers"]
    tasks = []
    files = []
    first = 0
    code = [digest(Path(p)) for p in (__file__, scene.__file__, gl.__file__)]
    for i, line in enumerate(job["lines"]):
        last = math.ceil(line["end"] * fps)
        if not first < last <= n:
            raise ValueError("invalid shot interval")
        target = folder / f"shot-{i:02}.mp4"
        files.append(f"file '{target.name}'\nduration {(last - first) / fps:.10f}\n")
        data = [
            code,
            job["cast"],
            job["place"],
            job["device"],
            job["encode"],
            w,
            h,
            fps,
            first,
            last,
            job["margin"],
            {k: v for k, v in line.items() if k != "cacheHit"},
            any("phone" in a["text"].lower() for a in job["lines"]),
            job["captionVersion"],
        ]
        key = hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()
        try:
            meta = read(target.with_suffix(".json"))
            if meta["key"] == key and digest(target) == meta["sha"]:
                first = last
                continue
        except (OSError, ValueError, KeyError, TypeError):
            pass
        tasks.append((folder, job, i, first, last, key))
        first = last
    if first != n:
        raise ValueError("missing frames")
    if tasks:
        with ProcessPoolExecutor(
            max_workers=workers, initializer=initialize, initargs=(w, h, job["device"])
        ) as pool:
            list(pool.map(encode, tasks))
    (folder / "shots.txt").write_text("".join(files), encoding="ascii")
    start = time.monotonic()
    sp.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-y",
            "-f",
            "concat",
            "-safe",
            "1",
            "-i",
            "shots.txt",
            "-i",
            "mix.wav",
            "-c:v",
            "copy",
            "-af",
            f"loudnorm=I={job['lufs']}:TP={job['peak']}:LRA=9",
            "-ar",
            "48000",
            "-c:a",
            "aac",
            "-b:a",
            "160k",
            "-movflags",
            "+faststart",
            "draft.mp4",
        ],
        cwd=folder,
        check=True,
        timeout=120,
    )
    write(
        folder / "render.json",
        dict(
            rendered=[t[2] for t in tasks],
            reused=len(files) - len(tasks),
            mux=time.monotonic() - start,
        ),
    )


if __name__ == "__main__":
    render(Path(sys.argv[1]).resolve())
