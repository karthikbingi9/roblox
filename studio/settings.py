"""Central validation shared by the CLI and production queue."""

import os
import platform
import re
import shutil
import subprocess as sp
from argparse import Namespace
from zoneinfo import ZoneInfo

from .story import read

MODES = {
    "preview": (360, 640, 15, "ultrafast", 21),
    "fast": (720, 1280, 30, "superfast", 19),
    "balanced": (1080, 1920, 30, "veryfast", 17),
    "high-quality": (1080, 1920, 30, "fast", 15),
    "ultra": (1080, 1920, 60, "medium", 14),
}


def hardware() -> dict:
    threads = (
        len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else os.cpu_count() or 1
    )
    ram = (
        os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE") // 2**20
        if platform.system() == "Linux"
        else None
    )
    gpu = None
    if shutil.which("nvidia-smi"):
        try:
            gpu = sp.check_output(
                ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"],
                timeout=5,
                text=True,
            ).strip()
        except (OSError, sp.SubprocessError):
            pass
    return dict(
        system=platform.system(),
        threads=threads,
        ramMiB=ram,
        nvidia=gpu,
        freeMB=shutil.disk_usage(".").free // 10**6,
        recommendedWorkers=min(3, max(1, threads // 4), max(1, (ram or 4096) // 3072)),
    )


def settings(args: Namespace) -> dict:
    cfg = read("config/default.json")
    if args.config:
        custom = read(args.config)
        if not isinstance(custom, dict) or custom.keys() - cfg.keys():
            raise ValueError("unknown configuration key")
        cfg.update(custom)
    if args.preview and args.mode:
        raise ValueError("choose --mode or --preview")
    mode = "preview" if args.preview else args.mode
    w, h, fps, preset, crf = MODES[mode or "balanced"]
    if mode:
        cfg.update(width=w, height=h, fps=fps)
    cfg["encode"] = [preset, crf]
    if args.voice:
        cfg["voice"] = args.voice
    if args.device:
        cfg["device"] = args.device
    for key, lo, hi in [
        ("width", 320, 4096),
        ("height", 320, 4096),
        ("fps", 12, 60),
        ("workers", 0, 4),
        ("interval", 1, 604800),
        ("maxSeconds", 5, 14400),
        ("minimum", 0, 100),
        ("reserveMB", 1, 1000000),
        ("candidates", 1, 8),
        ("retries", 0, 5),
        ("minDuration", 5, 178),
        ("maxDuration", 7, 180),
        ("dailyLimit", 1, 100),
        ("uploadLimit", 1, 100),
    ]:
        if type(cfg[key]) is not int or not lo <= cfg[key] <= hi:
            raise ValueError("invalid " + key)
    if not (
        1 <= args.count <= 100
        and type(cfg["publish"]) is bool
        and (cfg["model"] is None or isinstance(cfg["model"], str) and 0 < len(cfg["model"]) <= 128)
        and (
            cfg["channel"] is None
            or isinstance(cfg["channel"], str)
            and re.fullmatch(r"[A-Za-z0-9_-]{1,64}", cfg["channel"])
        )
        and cfg["device"] in ("cpu", "auto", "gpu")
        and cfg["voice"] in ("kokoro", "flite")
        and cfg["minDuration"] + 2 <= cfg["maxDuration"]
        and all(cfg[k] % 2 == 0 for k in ("width", "height"))
        and 0.16 <= cfg["margin"] <= 0.32
        and -24 <= cfg["lufs"] <= -12
        and -6 <= cfg["peak"] <= -1
        and isinstance(cfg["slots"], list)
        and cfg["slots"]
        and all(re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", x) for x in cfg["slots"])
    ):
        raise ValueError("invalid configuration")
    ZoneInfo(cfg["timezone"])
    if args.landscape:
        cfg.update(width=max(cfg["width"], cfg["height"]), height=min(cfg["width"], cfg["height"]))
    if not cfg["workers"]:
        cfg["workers"] = hardware()["recommendedWorkers"]
    return cfg
