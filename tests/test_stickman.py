import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from workflows.core.files import ROOT, read_json
from workflows.core.stickman import ACTIONS

sys.path.insert(0, str(ROOT / "workflows/shorts-factory"))
sys.path.insert(0, str(ROOT / "workflows/video-factory"))
from shorts import production, post
from explainer import compose


class Stickman(unittest.TestCase):
    def setUp(self):
        self.config = read_json(production.STICKMAN)
        self.spec = read_json(production.STICKMAN.parent / "briefs/stickman.json")

    def test_skit_timing_and_review_copy(self):
        for action in ACTIONS:
            self.spec["beats"][0]["action"] = action
            script = production.validate(self.spec, self.config)
            self.assertEqual(script["beats"][-1]["end_s"], 21)
            self.assertIn("stickman animation", post.copy_for(script)["snippet"]["tags"])

    def test_invalid_skit_leaves_no_run(self):
        with TemporaryDirectory() as temp:
            for change in (dict(presenter="night-league"), dict(styleIds=[2,4]),
                           dict(sport="soccer"), dict(claims=["Claim"]), dict(niche="lifestyle"),
                           dict(beats=[dict(self.spec["beats"][0],action="race"), *self.spec["beats"][1:]])):
                with self.subTest(change=change), self.assertRaises(ValueError):
                    production.create(Path(temp), "20261215-example", {**self.spec, **change}, self.config)
            self.assertFalse((Path(temp)/"runs").exists())

    def test_lesson_illustration_requires_own_panel_and_style(self):
        scene = dict(stickman="point")
        compose.validate_illustrations(dict(styleIds=[2,4,30,39], scenes=[scene,dict(points=[1,2])]))
        for ids, cue in [([2],scene), ([39],{}), ([39],dict(stickman="unknown")),
                         ([39],dict(scene,points=[1,2])), ([39],dict(scene,image="chart.jpg")),
                         ([39],dict(scene,takeaway="Summary"))]:
            with self.assertRaises(ValueError):
                compose.validate_illustrations(dict(styleIds=ids, scenes=[cue]))
