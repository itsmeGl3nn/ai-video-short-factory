"""Offline contract checks for the sourced skit."""
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from workflows.core.files import ROOT, read_json
sys.path.insert(0,str(ROOT/"workflows/shorts-factory"))
from shorts import production, delivery


class CheckingEpisode(unittest.TestCase):
    def setUp(self):
        self.config=read_json(production.CHECKING)
        self.episode=read_json(production.CONFIG.parent/"briefs/free-checking.json")

    def test_timing_and_cast(self):
        spec=production.validate(self.episode,self.config)
        self.assertEqual(spec,production.validate(spec,self.config))
        self.assertEqual([b["start_s"] for b in spec["beats"] if b["action"] in
                          {"loss","question","smug","reveal","terms"}],[0,3,6,28,36])
        self.assertEqual(spec["beats"][-1]["end_s"],45)
        self.assertEqual({b["speaker"] for b in spec["beats"]},set(self.config["cast"]))
        self.assertEqual(len(set(self.config["cast"].values())),3)

    def test_changed_or_unverified_script_is_rejected(self):
        for change in ({"claims":[]},{"description":"Omitted"},{"title":"[VERIFY]"},{"asset":"track.wav"}):
            with self.assertRaises(ValueError):
                production.validate({**self.episode,**change},self.config)
        self.episode["beats"][0]["line"]="Changed"
        with self.assertRaises(ValueError):
            production.validate(self.episode,self.config)

    def test_no_profile_crossover(self):
        for config in [production.LIFESTYLE,production.CONFIG]:
            with self.assertRaises(ValueError):
                production.validate(self.episode,read_json(config))
        with self.assertRaises(ValueError):
            production.validate(self.episode,dict(self.config,voice="elevenlabs"))

    def test_private_metadata(self):
        with TemporaryDirectory() as tmp:
            job=production.create(Path(tmp),"20261213-checking",self.episode,self.config)
            meta=delivery.metadata(job,"2099-12-31T12:00:00Z")
            self.assertEqual(meta["snippet"]["description"].splitlines()[2],"Educational, not financial advice")
            self.assertEqual(meta["status"]["privacyStatus"],"private")
            self.assertEqual(read_json(job/"01_topic_brief.json")["audience"],["US","GB","CA","AU"])
            self.assertFalse((job/"delivery.json").exists())
