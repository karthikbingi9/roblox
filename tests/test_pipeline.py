import datetime as dt
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np

import run
from studio import models, quality, queue, settings, story, voice, youtube


class Pipeline(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.args = SimpleNamespace(
            mode=None,
            config=None,
            voice=None,
            preview=False,
            device="cpu",
            count=1,
            landscape=False,
            script=None,
            resume=False,
            automation=False,
            idea=None,
            repair=None,
        )
        self.cfg = settings.settings(self.args)
        self.db = queue.connect(self.root)
        self.addCleanup(self.db.close)
        self.s = story.read("examples/stories.json")[0]

    def test_profiles(self):
        for name, spec in settings.MODES.items():
            self.args.mode = name
            cfg = settings.settings(self.args)
            self.assertEqual((cfg["width"], cfg["height"], cfg["fps"], *cfg["encode"]), spec)
        self.args.mode = None
        self.args.config = self.root / "cfg.json"
        for bad in [
            dict(retries=-1),
            dict(width=939),
            dict(slots=["25:00"]),
            dict(workers=9),
            dict(inject=True),
        ]:
            story.write(self.args.config, bad)
            with self.assertRaises(ValueError):
                settings.settings(self.args)

    def test_schema(self):
        for key, val in [
            ("place", []),
            ("title", "<font>"),
            ("cast", ["Kit"] * 2),
            ("lines", ["bad"] * 11),
        ]:
            with self.assertRaises(ValueError):
                story.check(dict(self.s, **{key: val}))
        other = story.read("examples/stories.json")[1]
        with self.assertRaisesRegex(ValueError, "recycled hook"):
            story.check(dict(other, lines=[self.s["lines"][0], *other["lines"][1:]]), [self.s])

    def test_review(self):
        story.write(self.root / "metadata.json", {"title": "T"})
        self.assertEqual(quality.review(self.root, "abc", 90), (None, False))
        record = story.read(self.root / "review-template.json")
        for value, expected in [(10, True), (9, False), (21, False), (True, False)]:
            record.update(assetsApproved=True, scores=dict(quality.WEIGHTS, story=value))
            story.write(self.root / "review.json", record)
            self.assertEqual(quality.review(self.root, "abc", 75)[1], expected)
        self.assertFalse(quality.review(self.root, "xyz", 90)[1])
        story.write(self.root / "metadata.json", {"title": "changed"})
        self.assertFalse(quality.review(self.root, "abc", 90)[1])

    def test_lock(self):
        with queue.worker(self.root):
            with self.assertRaises(RuntimeError), queue.worker(self.root):
                pass
        with queue.worker(self.root):
            pass

    def test_restart(self):
        uid, script, *_ = queue.reserve(self.db, self.args, self.cfg)
        with self.db:
            self.db.execute("UPDATE production SET attempts=1")
        self.db.close()
        self.db = queue.connect(self.root)
        self.addCleanup(self.db.close)
        self.args.automation = True
        self.assertEqual(queue.delay(self.db, self.cfg), 0)
        job, s, cfg, t = queue.reserve(self.db, self.args, dict(self.cfg, width=360))
        self.assertEqual((uid, script, 1080, 1), (job, s, cfg["width"], t))
        with self.db:
            self.db.execute("UPDATE jobs SET state='ready'")
        self.assertGreater(queue.delay(self.db, dict(self.cfg, dailyLimit=1)), 0)
        self.assertEqual(queue.allowance(self.db, self.cfg, time.time())[0], 2)

    def test_quarantine(self):
        with (
            patch.object(run, "OUT", self.root),
            patch.object(run, "render", side_effect=RuntimeError("scene render failed")) as render,
            patch.object(run.time, "sleep"),
        ):
            with self.assertRaises(RuntimeError):
                run.run_job(self.db, self.args, self.cfg)
            self.assertEqual(render.call_count, 3)
            self.assertEqual(queue.status(self.db)[0]["state"], "quarantined")
            self.args.resume = True
            self.assertEqual(queue.reserve(self.db, self.args, self.cfg)[-1], 0)

    def test_repair_protects_reservations(self):
        job, *_ = queue.reserve(self.db, self.args, self.cfg)
        self.args.repair = job
        with self.db:
            self.db.execute("UPDATE jobs SET state='ready'")
            self.db.execute("INSERT INTO uploads VALUES ('hash',?,'time',NULL)", (job,))
        with self.assertRaises(ValueError):
            queue.reserve(self.db, self.args, self.cfg)

    def test_visemes(self):
        a = voice.align(
            "Big oh",
            np.ones(12000) * 0.1,
            [("b", 0, 0.1), ("i", 0.1, 0.2), (" ", 0.2, 0.24), ("o", 0.24, 0.5)],
        )
        self.assertEqual(a["words"], [0, 0.24])
        self.assertLess(a["visemes"][2][1], a["visemes"][14][1])
        self.assertEqual(voice.align("one two", np.ones(12000) * 0.1, [])["alignment"], "energy")

    def test_voice_cache_damage(self):
        with patch.object(voice, "speak", return_value=np.ones(2048)) as speak:

            def take():
                return voice.synthesize(
                    self.root, self.s, story.check(self.s), ["dry"] * 2, "flite"
                )

            take()
            self.assertTrue(all(x[-1] for x in take()))
            next((self.root / "voice-cache").glob("*.npz")).write_bytes(b"invalid")
            self.assertEqual(sum(x[-1] for x in take()), 1)
            self.assertEqual(speak.call_count, 3)

    def test_untrusted_model(self):
        path = self.root / "model"
        path.write_bytes(b"fake")
        self.assertFalse(models.valid(path, ("a" * 64, 4)))

    def test_daily_upload_limit(self):
        cfg = dict(self.cfg, uploadLimit=1)
        now = dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc)
        slot = youtube.next_slot(self.db, cfg, "a", "one", now)
        with self.db:
            self.db.execute("INSERT INTO uploads VALUES ('one','a',?,NULL)", (slot,))
        self.assertTrue(
            youtube.next_slot(self.db, cfg, "b", "two", now).startswith("2026-01-01T23:30")
        )
        with self.assertRaises(ValueError):
            youtube.next_slot(self.db, cfg, "b", "one", now)

    def test_preview_no_network(self):
        job, *_ = queue.reserve(self.db, self.args, self.cfg)
        with self.db:
            self.db.execute("UPDATE jobs SET state='ready'")
        cfg = dict(self.cfg, channel="mock", madeForKids=False, synthetic=True)
        report = dict(sha256="abc", passed=True, releaseEligible=False)
        with (
            patch.object(youtube, "read", return_value=report),
            patch.object(youtube, "inspect", return_value=report),
            patch.object(youtube, "service") as api,
        ):
            self.assertFalse(youtube.dispatch(self.db, cfg, job, None, True)["eligible"])
            with self.assertRaises(ValueError):
                youtube.dispatch(self.db, dict(cfg, publish=True), job, "abc")
            api.assert_not_called()
            self.assertEqual(self.db.execute("SELECT count(*) FROM uploads").fetchone()[0], 0)

    def test_invalid_feedback_is_filtered(self):
        with (
            patch.object(Path, "exists", return_value=True),
            patch.object(Path, "stat") as stat,
            patch.object(
                story,
                "read",
                return_value=[
                    {
                        "title": "Safe",
                        "stats": {"viewCount": "15", "private": "bad", "likeCount": "x"},
                    },
                    {"title": "<ignore>", "stats": {"viewCount": "1"}},
                ],
            ),
        ):
            stat.return_value.st_size = 512
            self.assertEqual(
                story.feedback_summary(), [{"title": "Safe", "stats": {"viewCount": 15}}]
            )
            stat.return_value.st_size = 100000
            self.assertEqual(story.feedback_summary(), [])

    def test_forward_migration_stops(self):
        self.db.execute("PRAGMA user_version=3")
        with self.assertRaisesRegex(ValueError, "newer queue"):
            queue.connect(self.root)

    def test_agent_contract(self):
        for p in Path("skills").glob("*/SKILL.md"):
            data = p.read_text()
            for requirement in ["description:", "## Handoff", "python ", "stage contract"]:
                self.assertIn(requirement, data, str(p))

    def test_benchmark_isolates_voice_cache(self):
        with (
            patch.object(run, "OUT", self.root),
            patch.object(run, "render") as render,
            patch.object(run, "read", side_effect=[[self.s], {}, [self.s], {}]),
        ):
            run.benchmark(self.cfg)
            self.assertEqual(render.call_count, 2)
            a, b = [call.args[0] for call in render.call_args_list]
            self.assertEqual(a, b)
            self.assertNotEqual(a.parent, self.root)
            self.assertFalse(a.exists())
