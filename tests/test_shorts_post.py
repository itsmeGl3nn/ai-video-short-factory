import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from workflows.core.files import ROOT, digest, read_json, save

sys.path.insert(0,str(ROOT/"workflows/shorts-factory"))
from shorts import delivery, post, production, writer, insights


class PostTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.job = Path(temp.name)
        self.out = self.job/"out"
        self.out.mkdir()
        self.spec = read_json(production.CONFIG.parent/"briefs/shorts-hoop.json")

    def test_profile_specific_copy(self):
        config = read_json(production.LIFESTYLE)
        cases = [(self.spec,"basketball","17")]
        for idea in insights.ideas(self.job,config):
            spec = writer.draft(self.job,config,idea)
            cases.append((spec,post.LIFESTYLE[idea["topic"]][0],"23"))
        for spec,tag,category in cases:
            data = post.copy_for(spec)
            snippet = data["snippet"]
            self.assertIn(tag,snippet["tags"])
            self.assertIn(spec["description"],snippet["description"])
            self.assertEqual(category,snippet["categoryId"])
            self.assertIn(snippet["title"],post.markdown(data))
            self.assertIn(", ".join(snippet["tags"]),post.markdown(data))
            self.assertEqual(len(snippet["tags"]),len(set(snippet["tags"])))
            self.assertEqual(snippet["description"].count("#Shorts"),1)

    def test_banking_disclosure_and_ending(self):
        spec = read_json(production.CONFIG.parent/"briefs/free-checking.json")
        data = post.copy_for(spec)
        self.assertEqual(len(data["title_options"]),3)
        self.assertTrue(all(len(t)<60 for t in data["title_options"]))
        self.assertIn("Educational, not financial advice",data["snippet"]["description"])
        self.assertIn("ATM fees",data["snippet"]["tags"])
        self.assertTrue(data["pinned_comment"])
        self.assertEqual(spec["beats"][-1]["action"],"saved")
        self.assertFalse(spec["beats"][-1]["line"].endswith("..."))

    def test_reviewed_metadata_and_tamper_check(self):
        save(self.job/"02_script.json",self.spec)
        args = []
        def still(cmd):
            args.extend(cmd)
            cmd[-1].write_bytes(b"portrait")
        with patch.object(post,"run",side_effect=still):
            post.generate(self.job,self.spec)
        self.assertIn(self.out/"cover.png",args)
        save(self.job/"outputs.json",{"out/post.json":digest(self.out/"post.json")})
        self.assertEqual(read_json(self.out/"post.json")["snippet"],
                         delivery.metadata(self.job,"2099-12-31T00:00:00Z")["snippet"])
        self.assertFalse((self.job/"delivery.json").exists())
        with patch.object(post,"probe",return_value=dict(streams=[dict(codec_name="mjpeg",width=1080,height=1920)])):
            self.assertTrue(all(post.checks(self.job,self.spec).values()))
            (self.out/"thumbnail.jpg").write_bytes(b"changed")
            self.assertFalse(post.checks(self.job,self.spec)["thumbnail"])
        save(self.out/"post.json",{})
        with self.assertRaises(ValueError):
            delivery.metadata(self.job,"2099-12-31T00:00:00Z")

    def test_duel_uses_vertical_cover(self):
        for action in ("street01","street02","duel"):
            self.spec["beats"][0]["action"]=action
            with patch.object(post,"run",side_effect=lambda cmd:cmd[-1].write_bytes(b"cover")) as extract:
                post.generate(self.job,self.spec)
                self.assertIn(self.out/"cover.png",extract.call_args.args[0])
            self.assertIn("Honor Duels",read_json(self.out/"post.json")["snippet"]["tags"])
