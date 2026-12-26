"""Keep the sourced episode separate from original-fiction skits."""
import sys
import unittest
from workflows.core.files import ROOT, read_json
sys.path.insert(0, str(ROOT/"workflows/shorts-factory"))
from shorts import production, post, football_speed


class FootballSpeed(unittest.TestCase):
    def setUp(self):
        self.config = read_json(football_speed.CONFIG)
        self.spec = read_json(football_speed.BASE/"briefs/football-speed.json")

    def test_script_can_be_resumed_and_exported(self):
        script = production.validate(self.spec, self.config)
        resumed = production.validate(script, self.config)
        self.assertEqual(resumed["beats"][-1]["end_s"], 54)
        table = football_speed.script_table(resumed)
        for beat in resumed["beats"]:
            self.assertIn(beat["line"], table)
            self.assertLessEqual(len(beat["label"].split()), 6)
        for claim in resumed["claims"]:
            self.assertIn(claim["source"], table)
        snippet = post.copy_for(script)["snippet"]
        self.assertEqual(snippet["categoryId"], "17")
        self.assertEqual(snippet["description"].count("#"), 3)

    def test_changes_require_review(self):
        for change in [dict(claims=[]), dict(presenter="night-league"), dict(styleIds=[39])]:
            with self.assertRaises(ValueError):
                production.validate(dict(self.spec, **change), self.config)
        with self.assertRaises(ValueError):
            production.validate(self.spec, dict(self.config,voice="elevenlabs"))
        self.spec["beats"][1]["line"] = "Unsupported tracking figure."
        with self.assertRaises(ValueError):
            production.validate(self.spec, self.config)

    def test_pitch_cut_preserves_narration_timing_and_sources(self):
        revised = production.validate(football_speed.pitch_script(), self.config)
        original = production.validate(self.spec, self.config)
        self.assertEqual(revised["claims"], original["claims"])
        for old,new in zip(original["beats"],revised["beats"],strict=True):
            for key in ("line","start_s","end_s"):
                self.assertEqual(old[key],new[key])
            self.assertNotEqual(old["visual"],new["visual"])
        production.validate(revised,self.config)
        revised["beats"][0]["line"]="Unreviewed hook"
        with self.assertRaises(ValueError):
            production.validate(revised,self.config)

    def test_header_drill_keeps_its_own_sources_and_timing(self):
        spec = read_json(football_speed.BASE/"briefs/football-drills.json")
        production.validate(spec, self.config)
        production.validate(spec, self.config)
        self.assertEqual(spec["beats"][-1]["end_s"], 54)
        replay = next(b for b in spec["beats"] if b["action"] == "header")
        self.assertEqual(replay["start_s"], 15)
        self.assertIn("reported", replay["line"])
        table = football_speed.script_table(spec)
        self.assertIn("juventus.com", table)
        self.assertIn("33.98", table)
        self.assertIn("TRACAB", table)
        with self.assertRaises(ValueError):
            production.validate(dict(spec, claims=self.spec["claims"]), self.config)
        replay["line"] = "Unverified measurement."
        with self.assertRaises(ValueError):
            production.validate(spec, self.config)

    def test_tunnel_cut_has_new_staging_and_keeps_verified_commentary(self):
        cut = production.validate(football_speed.tunnel_script(), self.config)
        original = production.validate(read_json(football_speed.BASE/"briefs/football-drills.json"), self.config)
        self.assertEqual(cut["beats"][0]["action"], "tunnel")
        self.assertEqual(cut["claims"], original["claims"])
        for before, after in zip(original["beats"], cut["beats"], strict=True):
            self.assertNotEqual(before["visual"], after["visual"])
            for field in ("line", "start_s", "end_s"):
                self.assertEqual(before[field], after[field])
        production.validate(cut, self.config)
        cut["beats"][0]["action"] = "kickoff"
        with self.assertRaises(ValueError):
            production.validate(cut, self.config)

    def test_ronaldo_episode_has_its_own_hook_and_post(self):
        cut = production.validate(football_speed.ronaldo_script(), self.config)
        production.validate(cut, self.config)
        self.assertEqual(cut["beats"][0]["action"], "ronaldo")
        self.assertEqual(cut["beats"][-1]["end_s"], 54)
        self.assertEqual(next(b["start_s"] for b in cut["beats"] if "Messi" in b["line"]), 34)
        snippet = post.copy_for(cut)["snippet"]
        self.assertEqual(snippet["title"], "How Fast Is Cristiano Ronaldo, Really?")
        self.assertIn("#CristianoRonaldo", snippet["description"])
        self.assertIn("TRACAB", football_speed.script_table(cut))
        cut["beats"][0]["action"] = "tunnel"
        with self.assertRaises(ValueError):
            production.validate(cut, self.config)

    def test_ordinary_stickman_skit_keeps_fiction_gate(self):
        skit = read_json(production.STICKMAN.parent/"briefs/stickman.json")
        skit["claims"] = self.spec["claims"]
        with self.assertRaises(ValueError):
            production.validate(skit, read_json(production.STICKMAN))
