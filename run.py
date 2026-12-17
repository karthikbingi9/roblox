"""Studio CLI. Run at repository root with Python 3.11+."""

import argparse
import json
import os
import shutil
import signal
import subprocess as sp
import sys
import tempfile
import time
from pathlib import Path

from studio.audio import produce
from studio.production import board, execute
from studio.quality import inspect
from studio.queue import connect, delay, reserve, status, worker
from studio.settings import MODES, hardware, settings
from studio.story import check, plan, read, write

ROOT = Path(__file__).resolve().parent
OUT = Path("output")


def log(kind, **fields):
    event = json.dumps(dict(time=time.time(), event=kind, **fields))
    print(event, flush=True)
    with (OUT / "events.jsonl").open("a") as f:
        print(event, file=f)


def doctor(cfg):
    from studio import gl, scene
    from studio.audio import speak

    print(hardware())
    if cfg["voice"] == "kokoro":
        from studio.voice import kokoro

        samples, timing = kokoro("Testing one two.", "af_heart", "happy")
        print("Kokoro samples", len(samples), "phonemes", len(timing))
    for cmd in ("ffmpeg", "ffprobe"):
        print(sp.check_output([cmd, "-version"]).decode().splitlines()[0])
    for kind, required in [
        ("-filters", [" ass ", " flite ", " loudnorm "]),
        ("-encoders", [" libx264 ", " aac "]),
    ]:
        listing = sp.check_output(["ffmpeg", "-hide_banner", kind], text=True)
        for name in required:
            if name not in listing:
                raise RuntimeError("missing FFmpeg capability " + name)
    print(
        "CPU threads",
        os.cpu_count(),
        "free MB",
        shutil.disk_usage(".").free // 10**6,
        "GL",
        gl.start(360, 640, cfg["device"]),
    )
    cast = check(read("examples/stories.json")[0])
    with tempfile.TemporaryDirectory() as tmp:
        for voice in ("slt", "rms", "awb"):
            speak(Path(tmp), "Testing one two.", [None, voice, 1], "happy")
    pixels = scene.frame(
        [
            dict(
                start=0,
                end=1,
                side=-1,
                shot="wide",
                mouth=[0.4] * 50,
                emotion="happy",
                action="turn",
            )
        ],
        cast,
        "school",
        0.5,
        360,
        640,
    )
    if len(set(pixels)) < 40:
        raise RuntimeError("blank scene")
    print("Toolchain OK. Local model and publishing are separate opt-ins.")


def database():
    return connect(OUT)


def metadata(s):
    return dict(
        title=s["title"],
        description=s["lines"][0]
        + " "
        + " and ".join(s["cast"])
        + " in an original animated comedy. #Shorts #Animation #Comedy",
        thumbnail="Freeze the reaction to “" + s["lines"][0] + "” in the " + s["place"] + ".",
    )


def render(folder, s, cfg):
    cast = check(s)
    w, h, fps = [cfg[k] for k in ("width", "height", "fps")]
    write(folder / "story.json", s)
    write(folder / "metadata.json", metadata(s))
    start = time.monotonic()
    lines, n = produce(folder, s, cast, w, h, fps, cfg)
    job = board(folder, s, cast, lines, [w, h, fps, n], cfg)
    write(folder / "board.json", job)
    prep = time.monotonic()
    execute(folder, cfg["maxSeconds"])
    encoded = time.monotonic()
    report = inspect(folder, cfg["minimum"])
    metrics = dict(
        preparation=prep - start,
        render=encoded - prep,
        inspection=time.monotonic() - encoded,
        seconds=time.monotonic() - start,
        voiceHits=sum(line["cacheHit"] for line in lines),
        **read(folder / "render.json"),
    )
    write(folder / "metrics.json", metrics)
    if not report["passed"]:
        failed = [k for k, v in report["checks"].items() if not v]
        raise ValueError("failed gates " + ",".join(failed))
    (folder / "draft.mp4").replace(folder / "final.mp4")
    return report


def run_job(db, args, cfg):
    uid, s, cfg, attempt = reserve(db, args, cfg)
    folder = OUT / uid
    folder.mkdir(exist_ok=True)
    if args.repair and (folder / "final.mp4").exists():
        backup = folder / ("before-repair-" + str(time.time_ns()))
        backup.mkdir()
        for pattern in ("*.json", "edit.*", "mix.wav", "final.mp4"):
            for path in folder.glob(pattern):
                shutil.copy2(path, backup / path.name)
        (folder / "review.json").unlink(missing_ok=True)
    while attempt <= cfg["retries"]:
        attempt += 1
        with db:
            db.execute("UPDATE production SET attempts=? WHERE job=?", (attempt, uid))
        try:
            if shutil.disk_usage(".").free < cfg["reserveMB"] * 10**6:
                raise RuntimeError("disk reserve reached")
            log("render", job=uid, attempt=attempt)
            report = render(folder, s, cfg)
            with db:
                db.execute("UPDATE jobs SET state='ready' WHERE id=?", (uid,))
                db.execute(
                    "UPDATE production SET metrics=?,failure=NULL WHERE job=?",
                    (json.dumps(read(folder / "metrics.json")), uid),
                )
            log("ready", job=uid, review=report["releaseEligible"], path=str(folder / "final.mp4"))
            return uid
        except Exception as e:
            reason = type(e).__name__
            if isinstance(e, (ValueError, RuntimeError)) and str(e).startswith(
                (
                    "failed gates",
                    "disk reserve",
                    "shorten script",
                    "add dialogue",
                    "Missing or invalid voice",
                    "scene render",
                )
            ):
                reason += " " + str(e)[:150]
            log("failure", job=uid, reason=reason)
            with db:
                db.execute("UPDATE production SET failure=? WHERE job=?", (reason, uid))
            if attempt > cfg["retries"] or isinstance(e, (ValueError, ImportError)):
                break
            time.sleep(2 ** (attempt - 1))
    with db:
        db.execute("UPDATE jobs SET state='quarantined' WHERE id=?", (uid,))
    raise RuntimeError("job quarantined " + uid + " (see events and quality report)")


def benchmark(cfg):
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        # Isolate both the voice and shot caches from production history.
        folder = Path(tmp) / "trial"
        folder.mkdir()
        for label in ("cold", "repeat"):
            render(folder, read("examples/stories.json")[0], cfg)
            print(label, read(folder / "metrics.json"))


def main():
    p = argparse.ArgumentParser()
    group = p.add_mutually_exclusive_group(required=True)
    for flag in (
        "doctor",
        "generate",
        "batch",
        "automation",
        "resume",
        "dry-run",
        "analytics",
        "status",
        "benchmark",
        "backup",
    ):
        group.add_argument("--" + flag, action="store_true")
    for flag in ("script", "idea", "publish", "inspect", "publish-plan", "repair"):
        group.add_argument("--" + flag)
    p.add_argument("--mode", choices=MODES)
    p.add_argument("--voice", choices=["flite", "kokoro"])
    p.add_argument("--count", type=int, default=1)
    p.add_argument("--device", choices=["auto", "gpu", "cpu"])
    p.add_argument("--preview", action="store_true")
    p.add_argument("--landscape", action="store_true")
    p.add_argument("--config")
    p.add_argument("--approve", help="SHA256 from the reviewed report")
    args = p.parse_args()
    if Path.cwd().resolve() != ROOT:
        p.error("run from repository root")
    cfg = settings(args)
    if args.doctor:
        return doctor(cfg)
    if args.dry_run:
        history = []
        for _ in range(args.count):
            s = plan(cfg, history)
            history.append(s)
            print(json.dumps(s, indent=2))
        return
    OUT.mkdir(exist_ok=True)
    db = database()
    if args.status:
        print(json.dumps(status(db), indent=2))
        return
    if args.benchmark:
        return benchmark(cfg)
    if args.backup:
        import sqlite3

        path = OUT / f"backup-{time.time_ns()}.sqlite"
        with sqlite3.connect(path) as target:
            db.backup(target)
        print(path)
        return
    if args.analytics or args.publish or args.publish_plan:
        from studio.youtube import dispatch

        with worker(OUT):
            try:
                return dispatch(
                    db,
                    cfg,
                    args.publish or args.publish_plan,
                    args.approve,
                    preview=bool(args.publish_plan),
                )
            except Exception as e:
                raise SystemExit(
                    "YouTube stopped ("
                    + type(e).__name__
                    + "). Verify approval, config, channel, quota and upload ledger."
                ) from None
    if args.inspect:
        with worker(OUT):
            if not db.execute(
                "SELECT id FROM jobs WHERE id=? AND state='ready'", (args.inspect,)
            ).fetchone():
                p.error("unknown or unfinished job")
            result = inspect(OUT / args.inspect, cfg["minimum"], "final.mp4")
        print(result)
        if not result["passed"]:
            sys.exit(1)
        return
    stopping = False

    def shutdown(*_):
        nonlocal stopping
        stopping = True

    signal.signal(signal.SIGTERM, shutdown)
    signal.signal(signal.SIGINT, shutdown)
    if args.repair and args.count != 1:
        p.error("repair one job at a time")
    with worker(OUT, "scheduler" if args.automation else "manual"):
        while not stopping:
            for _ in range(args.count):
                if stopping:
                    break
                if args.automation and delay(db, cfg) > 0:
                    break
                try:
                    with worker(OUT):
                        if args.automation and delay(db, cfg) > 0:
                            break
                        run_job(db, args, cfg)
                except Exception as exc:
                    log("stopped", reason=type(exc).__name__)
                    if not args.automation or (not cfg["model"] and isinstance(exc, ValueError)):
                        raise
                    if "worker already active" in str(exc):
                        time.sleep(5)
                    break
            if not args.automation:
                break
            if delay(db, cfg) <= 0:
                with db:
                    db.execute(
                        "INSERT OR REPLACE INTO schedule VALUES ('batch',?)",
                        (time.time() + cfg["interval"],),
                    )
            while not stopping and (wait := delay(db, cfg)) > 0:
                time.sleep(min(wait, 5))


if __name__ == "__main__":
    main()
