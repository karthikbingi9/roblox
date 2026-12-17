import io
import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import run
from studio import story, youtube


class Recovery(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.cfg = story.read("config/default.json")
        self.sample = story.read("examples/stories.json")[0]

    def test_exclusive_worker_and_release(self):
        with patch.object(run, "OUT", self.folder):
            with run.worker(), self.assertRaises(RuntimeError), run.worker():
                self.fail("second writer entered")
            with run.worker():
                pass

    def test_reuse_and_corrupt_checkpoint(self):
        def produce(folder, *_):
            (folder / "mix.wav").write_bytes(b"audio")
            (folder / "edit.ass").write_text("captions")
            return [], 1000

        with (
            patch.object(run, "produce", side_effect=produce) as synth,
            patch.object(run.sp, "run", side_effect=TimeoutError),
        ):
            for name, expected in [
                (None, 1),
                (None, 1),
                ("mix.wav", 2),
                ("board.json", 3),
            ]:
                if name:
                    (self.folder / name).write_bytes(b"damaged")
                with self.assertRaises(TimeoutError):
                    run.render(self.folder, self.sample, self.cfg)
                self.assertEqual(synth.call_count, expected)

    def test_disk_reserve(self):
        args = SimpleNamespace(automation=False, resume=False, script=None, idea=None)
        with (
            patch.object(run, "OUT", self.folder),
            patch.object(run, "render") as renderer,
        ):
            db = run.database()
            self.addCleanup(db.close)
            with self.assertRaisesRegex(RuntimeError, "disk reserve"):
                run.run_job(db, args, dict(self.cfg, retries=0, reserveMB=10**15))
            renderer.assert_not_called()
            self.assertEqual(
                db.execute("SELECT state FROM jobs").fetchone(), ("failed",)
            )

    def test_repair_and_offline(self):
        cfg = dict(self.cfg, model="test", candidates=2)
        valid = json.dumps({"response": json.dumps(self.sample)}).encode()
        with patch(
            "urllib.request.urlopen", side_effect=[io.BytesIO(b"{}"), io.BytesIO(valid)]
        ):
            self.assertEqual(story.plan(cfg, []), self.sample)
        with patch("urllib.request.urlopen", side_effect=TimeoutError):
            cfg["offlineFallback"] = True
            self.assertEqual(story.plan(cfg, []), self.sample)
            with self.assertRaises(RuntimeError):
                story.plan(cfg, [], "specific brief")

    def test_simulated_schedule(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE jobs(id TEXT, state TEXT);
            INSERT INTO jobs VALUES ('episode','ready');
            CREATE TABLE uploads(hash TEXT PRIMARY KEY,job TEXT UNIQUE,slot TEXT UNIQUE,video TEXT);
        """)
        cfg = dict(
            self.cfg, channel="test", publish=True, madeForKids=False, synthetic=True
        )
        api = Mock()
        videos = api.videos.return_value
        videos.insert.return_value.next_chunk.return_value = (None, {"id": "fake"})

        def status():
            when = db.execute("SELECT slot FROM uploads").fetchone()[0]
            return {
                "items": [{"status": {"privacyStatus": "private", "publishAt": when}}]
            }

        videos.list.return_value.execute.side_effect = status
        report = dict(passed=True, sha256="reviewed")
        data = {
            "quality.json": report,
            "board.json": {"format": [1080, 1920, 30, 999]},
            "metadata.json": run.metadata(self.sample),
        }
        with (
            patch.dict(sys.modules, {"googleapiclient.http": Mock()}),
            patch.object(youtube, "service", return_value=api),
            patch.object(youtube, "inspect", return_value=report),
            patch.object(youtube, "read", side_effect=lambda p: data[p.name]),
        ):
            youtube.dispatch(db, cfg, "episode", "reviewed")
            with self.assertRaises(sqlite3.IntegrityError):
                youtube.dispatch(db, cfg, "episode", "reviewed")
            videos.insert.assert_called_once()
            self.assertEqual(
                db.execute("SELECT video FROM uploads").fetchone(), ("fake",)
            )
