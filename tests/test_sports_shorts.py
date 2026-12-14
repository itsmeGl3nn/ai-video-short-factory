import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"workflows/shorts-factory"))
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from workflows.core.files import digest, read_json, save, ROOT
from shorts import production as p, delivery as d, insights as insights
from shorts.sound import quote
from shorts.writer import draft

CHANNEL = "UC"+"a"*22


class Remote:
    def __init__(self):
        self.inserts = self.puts = 0
        self.owner = CHANNEL
        self.visibility = "private"
        self.lost = False

    def channel(self):
        return self.owner

    def start(self,meta,size):
        self.inserts += 1
        self.meta = meta
        return "https://www.googleapis.com/upload/session"

    def put(self,*args):
        self.puts += 1
        if self.lost:
            raise TimeoutError()
        return None,"sports1"

    def progress(self,*args):
        return None,"sports1"

    def status(self,vid):
        return self.owner,dict(uploadStatus="processed",privacyStatus=self.visibility,
                               publishAt=self.meta["status"]["publishAt"])


class Sports(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.spec = read_json(ROOT/"workflows/shorts-factory/briefs/shorts-hoop.json")
        self.config = read_json(p.CONFIG)
        self.remote = Remote()

    def job(self,name="20261213-001"):
        return p.create(self.root,name,self.spec,self.config)

    def reviewed(self,name="20261213-001",approve=True):
        job = self.job(name)
        video = job/"out/final.mp4"
        video.write_bytes(b"test stream")
        qa = job/"06_qa_report.json"
        save(qa,dict(technical="pass",tests={"audio":True},sha256=digest(video)))
        save(job/"outputs.json",{"out/final.mp4":digest(video),"06_qa_report.json":digest(qa)})
        plan = d.plan(job,CHANNEL,"2099-12-31T09:00:00+08:00")
        if approve:
            save(job/"approval.json",dict(approved=True,review="pass",reviewer="fixture",at=p.now(),
                 channel=CHANNEL,destination="youtube-shorts",video_sha256=digest(video),plan_sha256=plan["plan_sha256"]))
        return job

    def test_no_dispatch_to_other_factories(self):
        for name in ["reel-009","g-edge","../shorts-009","shorts-../personal"]:
            with self.assertRaises(ValueError):
                self.job(name)
        job = self.job()
        self.assertEqual(job.parent,self.root/"runs")
        self.assertFalse((job/"approval.json").exists())
        with self.assertRaises(ValueError):
            self.job()

    def test_input_changes_stop_resume(self):
        job = self.job()
        save(job/"02_script.json",{})
        with self.assertRaisesRegex(ValueError,"input changed"):
            p.preview(job)

    def test_fiction_gate_and_timing(self):
        self.spec["claims"]=["unverified"]
        with self.assertRaises(ValueError):
            self.job()
        self.spec["claims"]=[]
        self.spec["beats"][0]["seconds"]=4
        with self.assertRaises(ValueError):
            self.job()

    def test_paid_voice_needs_explicit_budget_and_hash(self):
        self.config.update(voice="elevenlabs",voice_id="test")
        job = self.job()
        self.assertEqual(p.preview(job)["status"],"quote_required")
        with self.assertRaises(ValueError):
            p.preview(job,("wrong","wrong",1))
        q = quote(job)
        with patch.dict(os.environ,{"ELEVENLABS_API_KEY":"fake"}):
            with self.assertRaisesRegex(ValueError,"budget"):
                p.preview(job,(q["script"],q["settings"],.5))
        self.assertFalse((job/"voice-spend.json").exists())

    def test_no_token_fallback(self):
        with patch.dict(os.environ,{"YOUTUBE_ACCESS_TOKEN":"other"},clear=True):
            with self.assertRaises(ValueError):
                d.SportsYouTube()

    def test_human_review_required(self):
        job = self.reviewed(approve=False)
        with self.assertRaises(FileNotFoundError):
            d.publish(job,CHANNEL,self.remote)
        save(job/"approval.json",dict(approved=True,review="private"))
        with self.assertRaises(ValueError):
            d.publish(job,CHANNEL,self.remote)
        self.assertEqual(self.remote.inserts,0)

    def test_channel_and_schedule_bound(self):
        job = self.reviewed()
        self.remote.owner = "other"
        with self.assertRaises(ValueError):
            d.publish(job,CHANNEL,self.remote)
        self.remote.owner = CHANNEL
        path = job/"delivery.json"
        plan = read_json(path)
        plan["metadata"]["status"]["privacyStatus"]="public"
        save(path,plan)
        with self.assertRaises(ValueError):
            d.publish(job,CHANNEL,self.remote)
        self.assertEqual(self.remote.inserts,0)

    def test_changed_bytes_block(self):
        job = self.reviewed()
        (job/"out/final.mp4").write_bytes(b"other")
        with self.assertRaises(ValueError):
            d.publish(job,CHANNEL,self.remote)
        self.assertEqual(self.remote.inserts,0)

    def test_reconcile_after_lost_response(self):
        job = self.reviewed()
        self.remote.lost = True
        with self.assertRaises(TimeoutError):
            d.publish(job,CHANNEL,self.remote)
        receipt = d.publish(job,CHANNEL,self.remote)
        self.assertNotIn("url",receipt)
        self.assertNotIn("session",receipt)
        self.assertEqual(receipt["status"],"scheduled")
        self.assertEqual(self.remote.meta["status"]["privacyStatus"],"private")
        self.assertEqual(self.remote.meta["status"]["publishAt"],"2099-12-31T01:00:00Z")
        self.remote.visibility = "public"
        self.assertEqual(d.publish(job,CHANNEL,self.remote)["status"],"published")
        self.assertEqual((self.remote.inserts,self.remote.puts),(1,1))
        self.assertEqual(p.preview(job)["status"],"published")

    def test_quota_and_receipt_guard(self):
        self.config.update(uploads_per_day=1)
        first = self.reviewed()
        d.publish(first,CHANNEL,self.remote)
        with self.assertRaisesRegex(ValueError,"limit"):
            d.publish(self.reviewed("20261213-next"),CHANNEL,self.remote)
        (first/"upload.json").unlink()
        with self.assertRaisesRegex(ValueError,"receipt"):
            d.publish(first,CHANNEL,self.remote)
        self.assertEqual(self.remote.inserts,1)

    def test_lessons_use_comparable_snapshots(self):
        for i in range(16):
            self.spec = read_json(ROOT/("workflows/shorts-factory/briefs/shorts-hoop.json" if i<8 else "workflows/shorts-factory/briefs/shorts-skit.json"))
            job = self.job("20261213-"+str(i))
            save(job/"07_publish_receipt.json",dict(status="published",video_id=str(i),channel=CHANNEL))
            record = dict(age_hours=172,video_id=str(i),channel=CHANNEL,metrics={"averageViewPercentage":80},
                          countries=[dict(country="US",engagedViews=200 if i<8 else 100)])
            save(job/"analytics/week.json",record)
        insights.learn(self.root)
        pitches = insights.ideas(self.root,self.config)
        self.assertEqual(pitches[0]["feedback"],1.25)
        self.assertEqual(len(pitches),5)
        self.assertFalse(pitches[0]["recent_short_videos"])

    def test_google_trends_one_comparison(self):
        file = self.root/"trend.csv"
        file.write_text("Category: All categories\n\nDay,Basketball: (US),Soccer: (US)\nMonday,50,44\nTuesday,18,89\n")
        result = insights.ideas(self.root,self.config,trends=file)
        self.assertEqual(result[0]["sport"],"soccer")
        self.assertEqual(result[0]["trends_delta"],45)

    def test_writer_uses_selected_sport_and_does_not_send_search_titles(self):
        pitch = dict(sport="basketball",format="what-if",pitch="Hoop",recent_short_videos=["external text"])
        def fake(prompt,schema):
            self.assertNotIn("external text",prompt)
            self.assertIn("dodge",schema["properties"]["beats"]["items"]["properties"]["action"]["enum"])
            return {k:self.spec[k] for k in schema["required"]}
        script = draft(self.root,self.config,pitch,fake)
        self.assertEqual(script["beats"][-1]["end_s"],26)
        self.assertEqual(script["claims"],[])

    def test_analytics_handles_non_monetized_video(self):
        job = self.job()
        save(job/"07_publish_receipt.json",dict(status="published",channel=CHANNEL,video_id="sample",
             metadata=dict(status=dict(publishAt="2026-01-01T00:00:00Z"))))
        self.remote.token = "fixture"
        def report(host,path,params,headers):
            self.assertEqual(params["filters"],"video==sample")
            return dict(columnHeaders=[dict(name="engagedViews")],rows=[[42]])
        with patch.object(insights,"fetch",side_effect=report):
            result = insights.collect(job,self.remote,CHANNEL)
        self.assertIsNone(result["estimated_revenue_per_1k_engaged_usd"])
        self.assertEqual(result["metrics"]["engagedViews"],42)

