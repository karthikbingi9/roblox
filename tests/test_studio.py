import datetime as dt
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import run
from studio import gl, scene
from studio.audio import speak
from studio.quality import inspect
from studio.story import check, plan, read
from studio.youtube import dispatch, slot

stories = read("examples/stories.json")
cfg = read("config/default.json")


class Tests(unittest.TestCase):
    def test_skills(self):
        paths = list(Path("skills").glob("*/SKILL.md"))
        self.assertEqual(len(paths), 28)
        for p in paths:
            self.assertTrue(p.read_text().startswith("---\nname: " + p.parent.name + "\n"))

    def test_samples(self):
        for i, s in enumerate(stories):
            self.assertEqual(plan(cfg, stories[:i]), s)
            self.assertEqual(len(check(s)), 2)
        with self.assertRaises(ValueError):
            plan(cfg, stories)

    def test_model(self):
        import io

        data = json.dumps(dict(response=json.dumps(stories[0]))).encode()
        with patch("urllib.request.urlopen", return_value=io.BytesIO(data)):
            self.assertEqual(plan(dict(cfg, model="mock", candidates=1), [], "badge"), stories[0])

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            check(stories[1], stories)

    def test_safety(self):
        with self.assertRaises(ValueError):
            check(dict(stories[0], title="{override}"))
        with self.assertRaises(ValueError):
            dispatch(None, cfg, "example", "hash")

    def test_slots(self):
        now = dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc)
        first = slot(cfg, set(), now)
        self.assertEqual(first, "2026-01-01T01:30:00+00:00")
        self.assertNotEqual(slot(cfg, {first}, now), first)

    def test_voices(self):
        with tempfile.TemporaryDirectory() as tmp:
            lengths = {
                len(speak(Path(tmp), "A little surprise!", c, "shock")) for c in check(stories[0])
            }
            self.assertEqual(len(lengths), 2)

    def test_poses(self):
        gl.start(360, 640, "cpu")
        cast = check(stories[1])
        for place in scene.places:
            line = dict(
                start=0,
                end=1,
                side=1,
                shot="wide",
                mouth=[0.9] * 50,
                emotion="shock",
                action="jump",
            )
            a, b = [scene.frame([line], cast, place, t, 360, 640) for t in (0.05, 0.4)]
            self.assertNotEqual(a, b)
            self.assertEqual(len(a), 360 * 640 * 3)
            self.assertEqual(cast, check(stories[1]))

    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            result = run.render(d, stories[0], dict(cfg, width=360, height=640, fps=15))
            self.assertTrue(result["passed"])
            self.assertGreater(result["minEnvelopeCorrelation"], 0.6)
            (d / "shot-03.mp4").write_bytes(b"corrupt")
            again = run.render(d, stories[0], dict(cfg, width=360, height=640, fps=15))
            metrics = read(d / "metrics.json")
            self.assertEqual(metrics["rendered"], [3])
            self.assertEqual(metrics["reused"], len(stories[0]["lines"]) - 1)
            self.assertEqual(metrics["voiceHits"], len(stories[0]["lines"]))
            self.assertEqual(result["sha256"], again["sha256"])
            (d / "edit.ass").write_text("missing")
            self.assertFalse(inspect(d, filename="final.mp4")["passed"])

    def test_corrupt(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            for name in ["story.json", "board.json"]:
                (d / name).write_text(
                    json.dumps(
                        stories[0]
                        if name == "story.json"
                        else dict(stories[0], format=[360, 640, 15, 480])
                    )
                )
            (d / "draft.mp4").write_bytes(b"bad")
            with self.assertRaises(subprocess.CalledProcessError):
                inspect(d)
