"""Explicitly approved, fail-closed scheduled uploads via installed-app OAuth."""

import datetime as dt
import os
from pathlib import Path
from sqlite3 import Connection
from zoneinfo import ZoneInfo

from .quality import inspect
from .render import digest
from .story import read, write


def slot(cfg: dict, used: set[str], now: dt.datetime) -> str:
    tz = ZoneInfo(cfg["timezone"])
    for i in range(366):
        day = now.astimezone(tz).date() + dt.timedelta(days=i)
        for text in sorted(cfg["slots"]):
            local = dt.datetime.combine(day, dt.time.fromisoformat(text), tz)
            utc = local.astimezone(dt.timezone.utc)
            if utc.astimezone(tz) != local:
                continue
            if utc > now + dt.timedelta(minutes=30) and utc.isoformat() not in used:
                return utc.isoformat()
    raise ValueError("no free slot")


def service(cfg):
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build

    client = build(
        "youtube",
        "v3",
        credentials=Credentials.from_authorized_user_file(os.environ["STUDIO_OAUTH"]),
    )
    mine = client.channels().list(part="id", mine=True).execute()["items"]
    if [x["id"] for x in mine] != [cfg["channel"]]:
        raise ValueError("wrong channel")
    return client


def next_slot(db: Connection, cfg: dict, job: str, sha: str, now: dt.datetime) -> str:
    if db.execute("SELECT 1 FROM uploads WHERE job=? OR hash=?", (job, sha)).fetchone():
        raise ValueError("already reserved")
    used = {row[0] for row in db.execute("SELECT slot FROM uploads")}
    timezone = ZoneInfo(cfg["timezone"])
    counts = {}
    for value in used:
        date = dt.datetime.fromisoformat(value).astimezone(timezone).date()
        counts[date] = counts.get(date, 0) + 1
    for _ in range(366):
        candidate = slot(cfg, used, now)
        date = dt.datetime.fromisoformat(candidate).astimezone(timezone).date()
        if counts.get(date, 0) < cfg["uploadLimit"]:
            return candidate
        now = dt.datetime.combine(date, dt.time(23, 29), timezone)
    raise ValueError("no available dates")


def dispatch(db, cfg, job, approval, preview=False):
    if not cfg["channel"]:
        raise ValueError("configure channel ID")
    if not job:
        api = service(cfg)
        records = []
        for uid, video in db.execute(
            "SELECT job,video FROM uploads WHERE video IS NOT NULL ORDER BY rowid DESC LIMIT 20"
        ):
            items = api.videos().list(part="statistics", id=video).execute()["items"]
            if items:
                records.append(
                    dict(
                        title=read(Path("output") / uid / "story.json")["title"],
                        stats=items[0]["statistics"],
                    )
                )
        write("output/feedback.json", records)
        return
    if not preview and cfg["publish"] is not True:
        raise ValueError("disabled")
    if not all(type(cfg[k]) is bool for k in ("madeForKids", "synthetic")):
        raise ValueError("enable publishing and set both disclosures")
    if not db.execute("SELECT id FROM jobs WHERE id=? AND state='ready'", (job,)).fetchone():
        raise ValueError("job not approved by technical checks")
    folder = Path("output") / job
    saved = read(folder / "quality.json")
    if not preview and (not approval or saved["sha256"] != approval or not saved["passed"]):
        raise ValueError("review required")
    report = inspect(folder, cfg["minimum"], "final.mp4")
    if not report["passed"] or report["sha256"] != saved["sha256"]:
        raise ValueError("failed recheck")
    meta = read(folder / "metadata.json")
    now = dt.datetime.now(dt.timezone.utc)
    when = next_slot(db, cfg, job, report["sha256"], now)
    if preview:
        result = dict(
            destination=cfg["channel"],
            metadata=meta,
            slot=when,
            eligible=report["releaseEligible"],
            sha256=report["sha256"],
        )
        print(result)
        return result
    if not report["releaseEligible"]:
        raise ValueError("incomplete review or score below target")
    from googleapiclient.http import MediaFileUpload

    api = service(cfg)
    if digest(folder / "final.mp4") != approval or read(folder / "metadata.json") != meta:
        raise ValueError("master changed")
    with db:
        db.execute("BEGIN IMMEDIATE")
        if next_slot(db, cfg, job, approval, dt.datetime.now(dt.timezone.utc)) != when:
            raise ValueError("slot changed")
        db.execute("INSERT INTO uploads VALUES (?,?,?,NULL)", (approval, job, when))
    body = dict(
        snippet=dict(title=meta["title"], description=meta["description"], categoryId="1"),
        status=dict(
            privacyStatus="private",
            publishAt=when,
            selfDeclaredMadeForKids=cfg["madeForKids"],
            containsSyntheticMedia=cfg["synthetic"],
        ),
    )
    media = MediaFileUpload(
        str(folder / "final.mp4"), mimetype="video/mp4", resumable=True, chunksize=8388608
    )
    req = api.videos().insert(
        part="snippet,status", body=body, media_body=media, notifySubscribers=False
    )
    result = None
    for _ in range(5 + 2 * (media.size() // 8388608 + 1)):
        _, result = req.next_chunk(num_retries=2)
        if result is not None:
            break
    if result is None:
        raise RuntimeError("upload stalled, reconcile reservation")
    with db:
        db.execute("UPDATE uploads SET video=? WHERE hash=?", (result["id"], approval))
    print(result["id"], result.get("status", {}))
