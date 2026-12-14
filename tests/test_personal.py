import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"workflows/video-factory"))
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from explainer import personal as factory
from explainer_fixture import isolate_explainer
from explainer.reels import read_json


class PersonalFactory(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        isolate_explainer(self, factory, self.root)
        self.spec = dict(topic="Practice", cta="Try it.", scenes=[
            dict(id="question", title="Your turn", text="A new line with no matching recording."),
            dict(id="answer", title="Try it.", text="Try it.")])

    def test_missing_recording_never_calls_renderer_or_provider(self):
        job = factory.create(self.root, "demo", self.spec, self.root)
        with patch("explainer.media.render", side_effect=AssertionError("paid fallback reached")):
            state = factory.preview(job)
        self.assertEqual(state["stage"], "awaiting_narration")
        self.assertEqual(state["missing"], ["question", "answer"])
        self.assertEqual(state["usage"]["paidVoiceCalls"], 0)

    def test_revision_keeps_original_and_preserves_voice(self):
        clip = self.root / "clip.wav"
        clip.write_bytes(b"recording")
        for s in self.spec["scenes"]:
            s.update(audio="clip.wav", pause=1)
        job = factory.create(self.root, "demo", self.spec, self.root)
        factory.hold(job, "question", 1)
        old = read_json(job/"r001"/"brief.json")["scenes"]
        new = read_json(job/"r002"/"brief.json")["scenes"]
        self.assertEqual((old[0]["pause"],new[0]["pause"]), (1,2))
        self.assertEqual(old[1],new[1])
        self.assertEqual((job/"r002"/new[0]["audio"]).read_bytes(),clip.read_bytes())
        self.assertEqual(read_json(job/"status.json")["approvals"], {})

    def test_approval_requires_actual_current_preview(self):
        job = factory.create(self.root, "demo", self.spec, self.root)
        with self.assertRaises(ValueError):
            factory.approve(job, "vertical", "private", "0"*64)

    def test_editing_spoken_text_drops_only_that_recording(self):
        clip=self.root/"clip.wav"
        clip.write_bytes(b"recording")
        for scene in self.spec["scenes"]: scene["audio"]="clip.wav"
        job=factory.create(self.root,"demo",self.spec,self.root)
        factory.edit(job,"question",{"text":"What changes here?"},self.root)
        state=factory.preview(job)
        self.assertEqual(state["missing"],["question"])
        self.assertEqual(factory.voice_quote(job)["lines"],["What changes here?"])

    def test_voice_requires_matching_revision_and_exact_character_quote(self):
        job=factory.create(self.root,"demo",self.spec,self.root)
        quote=factory.voice_quote(job)
        with self.assertRaises(ValueError):
            factory.generate_voice(job,quote["revision"],0,lambda *a: self.fail("unapproved call"))
        calls=[]
        def synth(brief,index,output):
            calls.append(index)
            output.write_bytes(b"voice")
        state=factory.generate_voice(job,quote["revision"],quote["characters"],synth)
        self.assertEqual(calls,[0,1])
        self.assertEqual(state["revision"],2)
        self.assertEqual(factory.voice_quote(job)["characters"],0)
        self.assertEqual(state["usage"]["paidVoiceCalls"],2)
        with self.assertRaises(ValueError):
            factory.generate_voice(job,quote["revision"],quote["characters"],synth)

    def test_ambiguous_voice_call_is_not_repeated(self):
        job=factory.create(self.root,"demo",self.spec,self.root)
        quote=factory.voice_quote(job)
        def lost(*args): raise TimeoutError("provider response lost")
        with self.assertRaises(TimeoutError):
            factory.generate_voice(job,1,quote["characters"],lost)
        with self.assertRaisesRegex(ValueError,"uncertain"):
            factory.generate_voice(job,1,quote["characters"],lambda *a: self.fail("duplicate charge"))

