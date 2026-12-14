"""Exercise the shared engine without loading any private project data."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
import wave
import numpy as np

from workflows.core.files import ROOT, read_json
from workflows.core.talking_explainer import captions, timeline, SHAPES

sys.path.insert(0, str(ROOT/"workflows/shorts-factory"))
from shorts import production
from shorts.writer import draft


class Presenter(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(TemporaryDirectory()))
        self.voice = self.home/"dry.wav"
        with wave.open(str(self.voice),"wb") as stream:
            stream.setparams((1,2,48000,0,"NONE",""))
            t = np.arange(48000*3)/48000
            pcm = np.where((t<1) | ((t>=1.5)&(t<2)), 18000*np.sin(t*440*2*np.pi), 0)
            stream.writeframes(pcm.astype("<i2").tobytes())
        self.scenes = [dict(start=0,end=3,words=[
            dict(w="Hello",s=.1,e=.7),dict(w="again.",s=1.5,e=2)
        ],profile="must never travel",avatar="private.png")]

    def test_shared_track_is_asset_free_and_deterministic(self):
        tracks, qa = timeline(self.voice,self.scenes)
        self.assertEqual((tracks,qa), timeline(self.voice,self.scenes))
        self.assertTrue(qa["pass"])
        self.assertEqual(qa["resting_pauses"],2)
        self.assertEqual(qa["talking_words"],2)
        self.assertEqual(qa["frames"],90)
        track = tracks[0]
        self.assertEqual(set(track),{"frames","blinks","accent"})
        self.assertTrue(set(track["frames"]) <= set(SHAPES))
        self.assertEqual(track["frames"][35],"closed")
        self.assertTrue(any(track["blinks"]))
        self.assertGreater(max(track["accent"]),.9)
        self.assertNotIn("private.png",json.dumps([tracks,qa]))

    def test_reject_gaps_and_out_of_order_words(self):
        self.scenes[0]["start"] = .1
        with self.assertRaises(ValueError):
            timeline(self.voice,self.scenes)
        self.scenes[0]["start"] = 0
        self.scenes[0]["words"].reverse()
        with self.assertRaises(ValueError):
            timeline(self.voice,self.scenes)

    def test_caption_groups_keep_timing(self):
        words = [dict(w=w,s=i*.3,e=i*.3+.23) for i,w in enumerate("One two three. Four".split())]
        self.assertEqual(captions(words,30,2),[words[:2],words[2:3],words[3:]])
        self.assertEqual(captions(words,30),[words[:3],words[3:]])

    def test_short_rejects_private_presenter_and_paths_before_creation(self):
        base = production.CONFIG.parent/"briefs"
        cfg = read_json(production.CONFIG)
        for value in ["g-edge","../../assets/projects/video/g-edge","file:///avatar.png",{"voice":"other"},None]:
            spec = read_json(base/"talking-explainer.json")
            spec["presenter"] = value
            with self.assertRaisesRegex(ValueError,"built-in"):
                production.create(self.home,"20261213-test",spec,cfg)
            self.assertFalse((self.home/"runs").exists())
        self.assertEqual(production.validate(read_json(base/"talking-explainer.json"),cfg)["presenter"],"night-league")
        self.assertNotIn("presenter",production.validate(read_json(base/"shorts-hoop.json"),cfg))

    def test_draft_uses_house_actor_without_reading_private_media(self):
        cfg = read_json(production.CONFIG)
        brief = read_json(production.CONFIG.parent/"briefs/talking-explainer.json")
        def write(prompt,schema):
            self.assertIn("the only speaker",prompt)
            self.assertNotIn("g-edge",prompt.lower())
            return {key:brief[key] for key in schema["required"]}
        result = draft(self.home,cfg,dict(sport="basketball",format="what-if",pitch="moving hoop"),
                       write,talking=True)
        self.assertEqual(result["presenter"],"night-league")
