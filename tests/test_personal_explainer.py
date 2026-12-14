import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"workflows/video-factory"))
"""Offline integration checks for the private factory's renderer selector."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import explainer as workflow
from explainer import personal as factory, personal_qa
from explainer_fixture import isolate_explainer
from explainer.reels import digest, read_json, save


class PersonalExplainer(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.clip = self.root / "take.wav"
        self.clip.write_bytes(b"local recording")
        self.spec = dict(topic="Comparing dips", cta="Find the higher low.",
                         renderer="hyperframes", styleIds=[2, 4, 30], scenes=[
            dict(id="intro", title="Two dips", text="Notice the dips.",
                 pose="think", audio=self.clip.name, pause=.25),
            dict(id="end", title="Try it", text="Read from left to right.",
                 pose="point", audio=self.clip.name)])
        self.backend = Mock()
        self.backend.runtime.return_value = {"version": "fixture"}
        self.backend.render.side_effect = self.render
        self.enterContext(patch.object(workflow, "explainer", self.backend, create=True))
        isolate_explainer(self, factory, self.root)
        self.enterContext(patch.object(factory, "runtime", return_value=read_json(factory.PIN)))
        self.qa = self.enterContext(patch.object(personal_qa, "check"))

    def create(self):
        return factory.create(self.root, "sample", self.spec, self.root)

    def render(self, rev):
        (rev/"video.mp4").write_bytes(b"vertical")
        (rev/"widescreen.mp4").write_bytes(b"wide")
        (rev/"captions.srt").write_text("mocked captions", encoding="utf8")
        save(rev/"checks.json", dict(sha256=digest(rev/"video.mp4"),
                                     widescreenSha256=digest(rev/"widescreen.mp4"),
                                     frames=450))
        return rev/"checks.json"

    def test_default_uses_original_renderer_and_lock(self):
        self.spec.pop("renderer")
        job = self.create()
        self.assertFalse((job/"explainer-lock.json").exists())
        self.assertEqual(digest(job/"render-lock.json"), digest(factory.PIN))
        with patch.object(factory.media, "render", side_effect=self.render) as classic:
            state = factory.preview(job)
        classic.assert_called_once_with(job/"r001")
        self.backend.runtime.assert_not_called()
        self.backend.render.assert_not_called()
        self.assertEqual(state["stage"], "awaiting_approval")

    def test_bad_renderer_never_falls_back(self):
        self.spec["renderer"] = "hyperframe"
        with self.assertRaisesRegex(ValueError, "Unknown renderer"):
            self.create()
        self.assertFalse((self.root/"sample").exists())

    def test_same_qa_voice_and_revision_controls(self):
        job = self.create()
        state = factory.preview(job)
        self.backend.render.assert_called_once_with(job/"r001")
        self.qa.assert_called_once_with(job/"r001")
        self.assertEqual(state["stage"], "awaiting_approval")
        self.assertEqual(state["usage"]["paidVoiceCalls"], 0)
        self.assertEqual(state["usage"]["renderedFramesPerLayout"], 450)
        self.assertEqual(state["captions"], str(job/"r001"/"captions.srt"))
        self.assertEqual(set(state["outputs"]), set(factory.LAYOUT))
        factory.approve(job, "wide", "private", state["outputs"]["wide"]["sha256"])
        changed = factory.hold(job, "intro", 1)
        self.assertEqual(changed["approvals"], {})
        rev = job/"r002"
        hold = read_json(rev/"brief.json")
        self.assertEqual(hold["scenes"][0]["pause"], 1.25)
        self.assertEqual(digest(rev/hold["scenes"][0]["audio"]), digest(self.clip))
        factory.edit(job, "intro", {"text": "An unrecorded line."}, self.root)
        pending = factory.preview(job)
        self.assertEqual(pending["missing"], ["intro"])
        self.assertEqual(factory.voice_quote(job)["lines"], ["An unrecorded line."])
        self.backend.render.assert_called_once()
        factory.attach(job, "intro", self.clip)
        factory.preview(job)
        self.backend.render.assert_called_with(job/"r004")
        for n in range(1, 5):
            brief = read_json(job/f"r{n:03}"/"brief.json")
            self.assertEqual(brief["renderer"], "hyperframes")
            self.assertEqual(brief["styleIds"], [2, 4, 30])

    def test_drift_blocks_renderer(self):
        job = self.create()
        self.backend.runtime.return_value = {"version": "different"}
        with self.assertRaisesRegex(ValueError, "job lock"):
            factory.preview(job)
        self.backend.render.assert_not_called()
        self.assertEqual(read_json(job/"status.json")["stage"], "failed")

    def test_failed_qa_revokes_approval_and_hides_previous_outputs(self):
        job = self.create()
        state = factory.preview(job)
        sha = state["outputs"]["vertical"]["sha256"]
        factory.approve(job, "vertical", "private", sha)
        self.qa.side_effect = ValueError("Caption mismatch")
        with self.assertRaisesRegex(ValueError, "Caption mismatch"):
            factory.preview(job)
        failed = read_json(job/"status.json")
        self.assertEqual(failed["stage"], "failed")
        self.assertEqual(failed["approvals"], {})
        self.assertNotIn("outputs", failed)
        with self.assertRaises(ValueError):
            factory.approve(job, "vertical", "private", sha)

    def test_changed_outputs_cannot_inherit_approval(self):
        job = self.create()
        state = factory.preview(job)
        factory.approve(job, "wide", "private", state["outputs"]["wide"]["sha256"])
        self.assertEqual(factory.preview(job)["stage"], "approved")

        def replacement(rev):
            path = self.render(rev)
            (rev/"widescreen.mp4").write_bytes(b"new cut")
            checks = read_json(path)
            checks["widescreenSha256"] = digest(rev/"widescreen.mp4")
            save(path, checks)
            return path

        self.backend.render.side_effect = replacement
        state = factory.preview(job)
        self.assertEqual(state["stage"], "awaiting_approval")
        self.assertEqual(state["approvals"], {})
