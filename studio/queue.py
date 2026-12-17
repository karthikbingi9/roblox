"""Single host SQLite queue. The OS releases the worker lock on process death."""

import datetime as dt
import json
import os
import sqlite3
import time
import uuid
from contextlib import contextmanager
from pathlib import Path
from zoneinfo import ZoneInfo

from .story import check, plan, read


@contextmanager
def worker(root, name="worker"):
    with (root / (name + ".lock")).open("a+b") as f:
        try:
            if os.name == "nt":
                import msvcrt

                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise RuntimeError("worker already active") from exc
        yield


def connect(root: Path) -> sqlite3.Connection:
    db = sqlite3.connect(root / "studio.sqlite", timeout=15)
    if db.execute("PRAGMA user_version").fetchone()[0] > 2:
        db.close()
        raise ValueError("newer queue version")
    if db.execute("PRAGMA quick_check").fetchone() != ("ok",):
        raise ValueError("database integrity failure")
    db.executescript("""
    CREATE TABLE IF NOT EXISTS jobs (id TEXT PRIMARY KEY, story TEXT, state TEXT);
    CREATE TABLE IF NOT EXISTS uploads (hash TEXT PRIMARY KEY, job TEXT UNIQUE, slot TEXT UNIQUE, video TEXT);
    CREATE TABLE IF NOT EXISTS production (job TEXT PRIMARY KEY, settings TEXT, created REAL, attempts INTEGER DEFAULT 0, failure TEXT, metrics TEXT);
    CREATE TABLE IF NOT EXISTS schedule (name TEXT PRIMARY KEY, due REAL);
    PRAGMA user_version=2;
    """)
    return db


def allowance(db: sqlite3.Connection, cfg: dict, now: float) -> tuple[int, float]:
    local = dt.datetime.fromtimestamp(now, ZoneInfo(cfg["timezone"]))
    today = local.replace(hour=0, minute=0, second=0, microsecond=0)
    tomorrow = today + dt.timedelta(days=1)
    used = db.execute(
        "SELECT count(*) FROM production WHERE created>=? AND created<?",
        (today.timestamp(), tomorrow.timestamp()),
    ).fetchone()[0]
    return cfg["dailyLimit"] - used, tomorrow.timestamp()


def reserve(db, args, cfg):
    # Planning can take minutes. Keep model calls outside the transaction.
    if getattr(args, "repair", None):
        uid = args.repair
        row = db.execute(
            """SELECT story,settings FROM jobs LEFT JOIN production ON id=job
            WHERE id=? AND state IN ('ready','quarantined') AND NOT EXISTS(SELECT 1 FROM uploads WHERE job=?)""",
            (uid, uid),
        ).fetchone()
        if not row:
            raise ValueError("repair requires an unreserved ready or quarantined job")
        raw, stored = row
        if stored:
            cfg = dict(cfg, **json.loads(stored))
        script = json.loads(raw)
        check(script)
        with db:
            db.execute(
                "INSERT OR IGNORE INTO production(job,created) VALUES (?,?)", (uid, time.time())
            )
            db.execute("UPDATE production SET attempts=0,metrics=NULL WHERE job=?", (uid,))
            db.execute("UPDATE jobs SET state='pending' WHERE id=?", (uid,))
        return uid, script, cfg, 0
    if args.resume or args.automation:
        row = db.execute(
            """SELECT id,story,settings,coalesce(attempts,0),state FROM jobs LEFT JOIN production ON id=job
            WHERE state='pending' OR (state='quarantined' AND ?) ORDER BY jobs.rowid LIMIT 1""",
            (args.resume,),
        ).fetchone()
        if row:
            uid, raw, settings, tries, state = row
            if settings:
                cfg = dict(cfg, **json.loads(settings))
            if state == "quarantined":
                tries = 0
            with db:
                db.execute(
                    "INSERT OR IGNORE INTO production(job,created) VALUES (?,?)", (uid, time.time())
                )
                db.execute("UPDATE jobs SET state='pending' WHERE id=?", (uid,))
                db.execute("UPDATE production SET attempts=? WHERE job=?", (tries, uid))
            return uid, json.loads(raw), cfg, tries
        if args.resume:
            raise ValueError("nothing to resume")
    history = [json.loads(x[0]) for x in db.execute("SELECT story FROM jobs ORDER BY rowid")]
    s = read(args.script) if args.script else plan(cfg, history, args.idea)
    check(s, history)
    uid = uuid.uuid4().hex[:12]
    fields = "width height fps encode voice margin lufs peak minDuration maxDuration".split()
    with db:
        db.execute("INSERT INTO jobs VALUES (?,?,?)", (uid, json.dumps(s), "pending"))
        db.execute(
            "INSERT INTO production(job,settings,created) VALUES (?,?,?)",
            (uid, json.dumps({k: cfg[k] for k in fields}), time.time()),
        )
    return uid, s, cfg, 0


def status(db: sqlite3.Connection) -> list[dict]:
    return [
        dict(job=j, state=s, attempts=a, error=e, metrics=json.loads(m) if m else None)
        for j, s, a, e, m in db.execute(
            "SELECT id,state,attempts,failure,metrics FROM jobs LEFT JOIN production ON id=job ORDER BY jobs.rowid DESC LIMIT 50"
        )
    ]


def delay(db: sqlite3.Connection, cfg: dict) -> float:
    if db.execute("SELECT 1 FROM jobs WHERE state='pending'").fetchone():
        return 0
    now = time.time()
    left, tomorrow = allowance(db, cfg, now)
    row = db.execute("SELECT due FROM schedule WHERE name='batch'").fetchone()
    return max(0, (row[0] if row else now) - now, tomorrow - now if left <= 0 else 0)
