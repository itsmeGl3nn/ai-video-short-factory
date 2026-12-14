import sys
import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from workflows.core.files import ROOT, read_json, save
sys.path.insert(0,str(ROOT/"workflows/shorts-factory"))
from shorts import delivery, eligibility, insights, production, writer


class Lifestyle(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.config = read_json(production.LIFESTYLE)
        self.ideas = insights.ideas(self.home,self.config)

    def test_five_local_us_skits(self):
        self.assertEqual(len(self.ideas),5)
        self.assertFalse((self.home/"analytics/ideas.json").exists())
        for i,idea in enumerate(self.ideas):
            self.assertEqual(idea["region"],"US")
            with patch.object(writer,"codex",side_effect=AssertionError):
                spec = writer.draft(self.home,self.config,idea)
            self.assertNotIn("presenter",spec)
            self.assertNotIn("sport",spec)
            job = production.create(self.home,"20261213-pilot-"+str(i),spec,self.config,idea)
            self.assertEqual(read_json(job/"01_topic_brief.json")["audience"],["US"])
            snippet = delivery.metadata(job,"2099-12-31T00:00:00Z")["snippet"]
            self.assertEqual(snippet["categoryId"],"23")
            self.assertNotIn("SportsComedy",snippet["tags"])

    def test_custom_writer_uses_only_phone_actions(self):
        idea = self.ideas[0]
        template = writer.draft(self.home,self.config,idea)
        def fake(prompt,schema):
            self.assertIn("US English",prompt)
            actions = schema["properties"]["beats"]["items"]["properties"]["action"]["enum"]
            self.assertEqual(actions,production.PHONE_ACTIONS)
            return {k:template[k] for k in schema["required"]}
        self.assertEqual(writer.draft(self.home,self.config,idea,fake,custom=True),template)

    def test_sports_and_unsupported_inputs_rejected(self):
        with self.assertRaises(ValueError):
            insights.ideas(self.home,self.config,region="GB")
        for change in ({"presenter":"night-league"},{"niche":"sports"},{"styleIds":[3,4,5]},
                       {"sport":"soccer"},{"asset":"image.jpg"},{"claims":["test"]}):
            spec = writer.draft(self.home,self.config,self.ideas[0])
            with self.assertRaises(ValueError):
                production.validate({**spec,**change},self.config)
        spec["beats"][0]["action"] = "duel"
        with self.assertRaises(ValueError):
            production.validate(spec,self.config)

    def test_learning_is_scoped_by_niche(self):
        spec = writer.draft(self.home,self.config,self.ideas[0])
        job = production.create(self.home,"20261213-learning",spec,self.config)
        save(job/"07_publish_receipt.json",dict(status="published",channel="abc",video_id="1"))
        save(job/"analytics/week.json",dict(channel="abc",video_id="1",age_hours=172,
             metrics=dict(averageViewPercentage=86),countries=[dict(country="US",engagedViews=18),
                                                               dict(country="GB",engagedViews=99)]))
        self.assertIn("engaged views 18",insights.learn(self.home,"lifestyle")[-1])
        insights.learn(self.home)
        self.assertEqual(read_json(self.home/"analytics/topic_weights.json"),{})
        self.assertEqual(read_json(self.home/"analytics/lifestyle/topic_weights.json"),{"snooze":1})

    def test_eligibility_transition_and_rolling_counts(self):
        record = ["2026-12-08","20","0","0"]
        with patch.object(eligibility,"datetime") as clock:
            clock.now.return_value.date.return_value = date(2027,1,31)
            initial = eligibility.tracker(self.home,record)
            self.assertEqual(initial["through_2027_01_31"]["subscribers_needed"],980)
            self.assertEqual(initial["through_2027_01_31"]["either"]["shorts_views_needed"],10_000_000)
            with self.assertRaises(ValueError):
                eligibility.tracker(self.home,["2026-12-08","21","0","0"])
            with self.assertRaises(ValueError):
                eligibility.tracker(self.home,["2027-01-01","20","-1","0"])
            clock.now.return_value.date.return_value = date(2027,2,1)
            later = eligibility.tracker(self.home,["2027-02-01","1001","200","18000000"])
            self.assertNotIn("through_2027_01_31",later)
            target = later["from_2027_02_01"]
            self.assertEqual(target["subscribers_needed"],0)
            self.assertEqual(target["either"]["shorts_views_needed"],2_000_000)
            self.assertEqual(target["either"]["watch_hours_needed"],7800)
            self.assertEqual(eligibility.tracker(self.home),later)
