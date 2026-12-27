"""Offline campaign checks using temporary, non-media data."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from workflows.core.files import digest, save
from workflows.factory import campaign, clipping


class ReviewTests(TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder=Path(tmp.name).resolve()
        self.rules=dict(campaign_id="example",version=1,
                        sources=[dict(path=str(self.folder/"example.mp4"),sha256="a"*64,
                                      permission_evidence="test permission")],
                        allowed_uses=["private_preview"],platforms=["youtube_shorts","facebook_reels"],
                        duration_seconds=dict(min=20,max=45),format=campaign.FORMAT,
                        caption_text=dict(on_screen="required",post_copy=""),
                        hashtags=[],credits=[],watermark="forbidden",deadline=None,
                        disclosure=dict(wording="",placement=None),
                        exclusions=["cut_off_sentences","confidential_details"])
        self.facts=dict(rules_sha256="b"*64,clip_sha256="c"*64,source_sha256="a"*64,
                        seconds=20,format=campaign.FORMAT,captions=True,text="All done.")
        self.review=dict(rules_sha256="b"*64,clip_sha256="c"*64,platform="youtube_shorts",
                         reviewer="offline test", observed={"captions_visible":True,
                         "watermark_present":False,"excluded:cut_off_sentences":False,
                         "excluded:confidential_details":False})

    def assess(self, **changes):
        return clipping.evaluate(self.rules,dict(self.facts,**changes),"youtube_shorts",self.review)

    def test_exact_link_only_no_download(self):
        url="https://example.invalid/demo"
        self.rules["allowed_uses"].append("link_intake")
        self.rules["sources"].append(dict(url=url,permission_evidence="test"))
        path=self.folder/"rules.json"
        save(path,self.rules)
        campaign.confirm(self.folder,digest(path))
        for bad in [url+"2",url+"?x",url+"#fragment",url.replace("https","http"),
                    "https://name@example.invalid/demo","https://example.invalid.other/demo"]:
            with self.assertRaises(ValueError):
                clipping.intake(self.folder,bad)
        receipt=clipping.intake(self.folder,url)
        self.assertFalse(receipt["download_authorized"])
        self.assertEqual(receipt["status"],"metadata_only")
        self.assertFalse(list(self.folder.glob("*.mp4")))

    def test_missing_or_stale_evidence_requires_review(self):
        for field in ("rules_sha256","clip_sha256","platform","reviewer"):
            stale=dict(self.review)
            stale.pop(field)
            result=clipping.evaluate(self.rules,self.facts,"youtube_shorts",stale)
            self.assertEqual(result["status"],"MANUAL")
            self.assertFalse(result["manual_review"])
        self.review["observed"]["watermark_present"]="false"
        self.assertEqual(self.assess()["status"],"MANUAL")

    def test_violation_dominates_unknown_and_only_pass_opens_review(self):
        for change in [dict(seconds=19.99),dict(seconds=45.1),dict(captions=False),
                       dict(source_sha256="unknown"),dict(format={}),dict(text="Cut off…")]:
            self.assertEqual(self.assess(**change)["status"],"FAIL")
        self.assertEqual(self.assess(seconds=45)["status"],"PASS")
        self.assertTrue(self.assess()["manual_review"])
        self.assertFalse(self.assess()["release_authorized"])
        self.review["observed"].pop("watermark_present")
        self.assertEqual(self.assess()["status"],"MANUAL")
        self.review["observed"]["excluded:confidential_details"]=True
        self.assertEqual(self.assess()["status"],"FAIL")
        self.assertFalse(self.assess()["manual_review"])

    def test_post_requirements(self):
        self.rules.update(credits=["Creator"],hashtags=["#demo"],
                          disclosure=dict(placement="post",wording="Example"))
        self.assertEqual(self.assess()["status"],"MANUAL")
        self.review["post_copy"]="Example #demo"
        self.assertEqual(self.assess()["status"],"FAIL")
        self.review["post_copy"]="Example #demo Creator"
        self.assertEqual(self.assess()["status"],"PASS")

    def test_local_history_fields_and_duplicates(self):
        data=dict(status="manual_review",views=12,observed_at="2026-01-02T12:00:00Z",
                  payout=7.5,currency="USD",post_link="https://example.invalid/record")
        for status in ("FAIL","MANUAL"):
            with self.assertRaises(ValueError):
                clipping.append_log(self.folder,dict(self.assess(),status=status),data)
        for partial in (dict(views=0),dict(payout=1),dict(status="rejected"),dict(status="posted")):
            with self.assertRaises(ValueError):
                clipping.append_log(self.folder,self.assess(),partial)
        first=clipping.append_log(self.folder,self.assess(),data)
        second=clipping.append_log(self.folder,self.assess(),dict(status="rejected",rejection_reason="test"))
        third=clipping.append_log(self.folder,dict(self.assess(),platform="facebook_reels"),{})
        self.assertFalse(first["duplicate"])
        self.assertTrue(second["duplicate"])
        self.assertFalse(third["duplicate"])
        history=[json.loads(x) for x in (self.folder/"submission-log.jsonl").read_text().splitlines()]
        self.assertEqual(history,[first,second,third])
        for name in ("views","observed_at","payout","currency","post_link"):
            self.assertEqual(history[0][name],data[name])
        self.assertEqual(history[1]["rejection_reason"],"test")
