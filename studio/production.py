"""Versioned episode board and bounded external render."""

import os
import signal
import subprocess as sp
import sys
from pathlib import Path

from .render import digest


def board(folder, s, cast, lines, fmt, cfg):
    return dict(
        version=2,
        id=folder.name,
        premise=s["lines"][0],
        title=s["title"],
        lines=lines,
        cast=cast,
        place=s["place"],
        format=fmt,
        device=cfg["device"],
        actors=s["cast"],
        positions=[-1.01, 1.01],
        provider=cfg.get("voice", "flite"),
        margin=cfg.get("margin", 0.22),
        duration=[cfg.get("minDuration", 30), cfg.get("maxDuration", 60)],
        encode=cfg.get("encode", ["veryfast", 17]),
        workers=cfg.get("workers") or 2,
        lufs=cfg.get("lufs", -16),
        peak=cfg.get("peak", -1.5),
        captionVersion=digest(Path(__file__).with_name("audio.py")),
        assets={
            p: digest(folder / p)
            for p in ["edit.ass", "edit.srt", "mix.wav", "story.json", "metadata.json"]
        },
    )


def execute(folder, timeout):
    proc = sp.Popen(
        [sys.executable, "-m", "studio.render", str(folder)], start_new_session=os.name == "posix"
    )
    try:
        if proc.wait(timeout=timeout):
            raise RuntimeError("scene render failed")
    except BaseException:
        if proc.poll() is None:
            if os.name == "posix":
                os.killpg(proc.pid, signal.SIGKILL)
            else:
                proc.kill()
            proc.wait()
        raise
