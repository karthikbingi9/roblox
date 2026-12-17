"""Independent decoded media checks. Human criteria never override failed gates."""

import json
import subprocess as sp
from pathlib import Path

import numpy as np

from .audio import caption_text
from .render import digest as digest
from .story import check, read, write

WEIGHTS = {
    "story": 20,
    "voice": 20,
    "visual": 15,
    "animation": 15,
    "lipSync": 10,
    "audio": 5,
    "subtitles": 5,
    "camera": 5,
    "originality": 5,
}


def review(folder: Path, sha: str, minimum: int) -> tuple[int | None, bool]:
    metadata = digest(folder / "metadata.json")
    path = folder / "review.json"
    if not path.exists():
        write(
            folder / "review-template.json",
            dict(
                sha256=sha,
                metadataSha256=metadata,
                assetsApproved=False,
                scores=dict.fromkeys(WEIGHTS),
            ),
        )
        return None, False
    record = read(path)
    if (
        not isinstance(record, dict)
        or record.get("sha256") != sha
        or record.get("metadataSha256") != metadata
    ):
        return None, False
    scores = record.get("scores", {})
    if (
        not isinstance(scores, dict)
        or set(scores) != set(WEIGHTS)
        or not all(
            type(scores[k]) is int and 0 <= scores[k] <= limit for k, limit in WEIGHTS.items()
        )
    ):
        return None, False
    return sum(scores.values()), record.get("assetsApproved") is True and sum(
        scores.values()
    ) >= max(90, minimum)


def inspect(folder: Path, minimum: int = 90, filename: str = "draft.mp4") -> dict:
    path = folder / filename
    job = read(folder / "board.json")
    story = read(folder / "story.json")
    cast = check(story)
    lines = job["lines"]
    w, h, fps, n = job["format"]
    info = json.loads(
        sp.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)], timeout=30
        )
    )
    v, a = info["streams"]
    duration = float(v["duration"])
    num, den = map(int, v["avg_frame_rate"].split("/"))
    if not 1 <= duration <= 181 or not 1 <= n <= 10801:
        raise ValueError("invalid duration")
    raw = sp.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-i",
            str(path),
            "-vf",
            "scale=64:64:flags=fast_bilinear",
            "-fps_mode",
            "passthrough",
            "-frames:v",
            str(n + 1),
            "-pix_fmt",
            "gray",
            "-f",
            "rawvideo",
            "-",
        ],
        timeout=300,
    )
    frames = np.frombuffer(raw, np.uint8).reshape(-1, 4096)
    delta = np.abs(np.diff(frames.astype("f"), axis=0)).mean(axis=1)
    pcm = np.frombuffer(
        sp.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-xerror",
                "-i",
                str(path),
                "-vn",
                "-t",
                "181",
                "-ar",
                "24000",
                "-ac",
                "1",
                "-f",
                "f32le",
                "-",
            ],
            timeout=60,
        ),
        "<f4",
    )
    corr = []
    timeline = True
    last = 0
    levels = []
    for i, line in enumerate(lines):
        start, stop, end = [line[k] for k in ("start", "stop", "end")]
        timeline &= last <= start < stop < end and start - last < 0.1 and end - stop < 1.5
        last = end
        count = len(line["mouth"])
        offset = round(start * 24000)
        segment = pcm[offset : offset + count * 480]
        if len(segment) != count * 480 or count == 0:
            raise ValueError("missing speech interval")
        rms = np.sqrt(np.mean(segment.reshape(-1, 480) ** 2, axis=1))
        levels.append(float(np.sqrt(np.mean(rms**2))))
        corr.append(
            float(np.corrcoef(rms, line["mouth"])[0, 1])
            if rms.std() > 0.0001 and np.std(line["mouth"]) > 0.001
            else 0.0
        )
    modern = job.get("version") == 2
    if not modern:
        raise ValueError("Archive original job and run --repair JOB to migrate legacy board")
    low, high = job.get("duration", [30, 60])
    captions = modern and all(
        (folder / p).read_text(encoding="utf8") == expected
        for p, expected in zip(["edit.ass", "edit.srt"], caption_text(lines, w, h, job["margin"]))
    )
    gates = {
        "format": (
            v["width"],
            v["height"],
            num / den,
            v["codec_name"],
            v["pix_fmt"],
            a["codec_name"],
        )
        == (w, h, fps, "h264", "yuv420p", "aac"),
        "duration": low <= duration <= high + 0.01
        and len(frames) == n
        and abs(n / fps - duration) < 0.01
        and abs(len(pcm) / 24000 - duration) < 0.1,
        "timeline": timeline
        and abs(last - duration) < 1 / fps + 0.001
        and abs(float(v["start_time"]) - float(a["start_time"])) < 0.05,
        "light": frames.mean(axis=1).min() > 12 and frames.std(axis=1).min() > 6,
        "motion": np.convolve((delta > 0.18).astype(int), np.ones(fps), "valid").min() > 0,
        "voice": min(levels) > 0.018 and max(levels) < 0.35 and abs(pcm).max() < 1,
        "mouth": min(corr) > 0.60,
        "captions": captions
        and all(
            len(cue["words"]) == len(cue["text"].split())
            and all(
                y > x for x, y in zip(cue["words"], cue["words"][1:] + [cue["stop"] - cue["start"]])
            )
            for cue in lines
        ),
        "cast": cast == job["cast"]
        and [x["side"] for x in lines] == [2 * (i % 2) - 1 for i in range(len(lines))],
        "hook": lines[0]["stop"] <= 2.05,
        "script": [cue["text"] for cue in lines] == story["lines"]
        and story["place"] == job["place"],
        "assets": modern
        and all(
            digest(folder / p) == job["assets"].get(p)
            for p in ("edit.ass", "edit.srt", "story.json", "mix.wav", "metadata.json")
        ),
        "rig": modern
        and all(
            len(cue["visemes"]) == len(cue["mouth"])
            and cue["actor"] == story["cast"][i % 2]
            and (job["provider"] == "flite" or len(cue["phones"]) > 0)
            for i, cue in enumerate(lines)
        ),
    }
    sha = digest(path)
    score, approved = review(folder, sha, minimum)
    passed = bool(all(gates.values()))
    report = dict(
        version=2,
        score=score,
        weights=WEIGHTS,
        target=max(90, minimum),
        checks={k: bool(b) for k, b in gates.items()},
        passed=passed,
        releaseEligible=passed and approved,
        frames=n,
        seconds=duration,
        peak=float(np.max(abs(pcm))),
        minEnvelopeCorrelation=round(min(corr), 3),
        sha256=sha,
        limits="Pass means technical checks only. Score requires a review. Inspect visible captions, poses, rights, humour and delivery before release.",
    )
    write(folder / "quality.json", report)
    return report
