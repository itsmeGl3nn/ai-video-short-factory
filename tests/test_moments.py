"""Local campaign and planner contract. No real media or renderers."""
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from workflows.core.files import digest, save
from workflows.factory import campaign, moments


def sample(folder):
    source = folder/"local.mp4"
    source.write_bytes(b"test placeholder")
    return dict(campaign_id="TEST", version=1, platforms=["youtube_shorts", "facebook_reels"],
                sources=[dict(path=str(source), sha256=digest(source), permission_evidence="test")],
                allowed_uses=["local_analysis","private_preview"], format=campaign.FORMAT,
                duration_seconds={"min":20,"max":45}, caption_text={"post_copy":"","on_screen":"required"},
                disclosure={"placement":None,"wording":""}, hashtags=[], credits=[], watermark="forbidden",
                exclusions=["cut_off_sentences","confidential_details"], deadline=None)


class Moments(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.dir = campaign.directory(self.root,"a")
        self.dir.mkdir(parents=True)
        self.rules = sample(self.dir)
        self.source = self.rules["sources"][0]["path"]
        self.path = self.dir/"rules.json"
        save(self.path,self.rules)
        words = [dict(word="Word." if n%10==9 else "Word", start=n, end=n+.9) for n in range(90)]
        save(self.dir/"transcript.json", dict(source_sha256=digest(Path(self.source)), seconds=90, words=words))

    def plan(self):
        return moments.plan(self.root,"a",self.source)

    def test_exact_confirmation_required_before_ranking(self):
        with patch.object(moments,"rank") as rank:
            with self.assertRaises(ValueError):
                self.plan()
            with self.assertRaises(ValueError):
                campaign.confirm(self.dir,"wrong")
            campaign.confirm(self.dir,digest(self.path))
            self.path.write_bytes(self.path.read_bytes()+b" ")
            with self.assertRaises(ValueError):
                self.plan()
            rank.assert_not_called()

    def test_only_exact_source(self):
        campaign.confirm(self.dir,digest(self.path))
        other=self.dir/"other.mp4"
        other.write_bytes(Path(self.source).read_bytes())
        with self.assertRaises(ValueError):
            moments.plan(self.root,"a",str(other))
        Path(self.source).write_bytes(b"changed")
        with self.assertRaises(ValueError):
            self.plan()

    def test_reuse_and_forward_exact_times(self):
        campaign.confirm(self.dir,digest(self.path))
        with patch.object(moments,"transcribe") as transcribe:
            plan=self.plan()
            transcribe.assert_not_called()
        self.assertEqual(len(plan["candidates"]),3)
        for p in plan["candidates"]:
            self.assertTrue(p["start"] and p["end"] and p["reasons"])
            self.assertTrue(600 <= p["end_frame"]-p["start_frame"] <= 1350)
        with patch.object(moments.hand_cut,"prepare",side_effect=RuntimeError("stop")) as prepare:
            with self.assertRaises(RuntimeError):
                moments.select(self.root,"a",2,"out","left")
            p=plan["candidates"][1]
            prepare.assert_called_once_with(self.root,"out",dict(source=self.source,crop="left",
                ranges=[[p["start_frame"]/30,p["end_frame"]/30]]))
            plan["candidates"][0]["start_frame"]=1234
            save(self.dir/"moments.json",plan)
            with self.assertRaises(ValueError):
                moments.select(self.root,"a",1,"out","center")
            self.assertEqual(prepare.call_count,1)

    def test_all_rule_fields_required(self):
        for field in self.rules:
            with self.subTest(field=field), self.assertRaises(ValueError):
                campaign.validate({k:v for k,v in self.rules.items() if k!=field})

    def test_no_incomplete_or_sensitive_moments(self):
        words=[dict(start=n,end=n+.8,word="word") for n in range(24)]
        data=dict(seconds=24,words=words)
        self.assertFalse(moments.rank(data,self.rules))
        words[-1]["word"]="password."
        self.assertFalse(moments.rank(data,self.rules))
