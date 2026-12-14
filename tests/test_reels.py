import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"workflows/video-factory"))
import unittest
from unittest.mock import Mock, patch
from pathlib import Path
from tempfile import TemporaryDirectory
from explainer.reels import prepare, read_json


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.spec = dict(prompt="Explain swing lows", title="Swing lows", post="Compare the dips.",
                         scenes=[dict(title="Compare dips", text="Find the lowest point.", points=[2,1,3])])

    def test_job_snapshots_assets_and_preserves_draft(self):
        from PIL import Image
        asset = self.root / "chart.png"
        Image.new("RGB",(64,64)).save(asset)
        self.spec["scenes"][0]["image"] = str(asset)
        job = prepare(self.root, "first", self.spec, self.root, True)
        asset.unlink()
        spec = read_json(job / "brief.json")
        self.assertTrue((job / spec["scenes"][0]["image"]).is_file())
        self.assertTrue(spec["draft"])
        with self.assertRaises(FileExistsError):
            prepare(self.root, "first", self.spec, self.root, False)

    def test_missing_asset_does_not_create_job(self):
        self.spec["scenes"][0]["image"] = "absent.png"
        with self.assertRaises(FileNotFoundError):
            prepare(self.root, "bad", self.spec, self.root, False)
        self.assertFalse((self.root / "bad").exists())

    def test_silent_narration_stops_render(self):
        import wave
        from explainer.media import render
        source=self.root/"mute.wav"
        with wave.open(str(source),"wb") as f:
            f.setparams((1,2,16000,0,"NONE",""))
            f.writeframes(bytes(32000))
        self.spec["scenes"][0]["audio"]=str(source)
        job=prepare(self.root,"mute",self.spec,self.root,True)
        # Exercise the real audio check without importing private chart artwork.
        lesson = Mock()
        with patch.dict(sys.modules, {"explainer.lesson": lesson}):
            with self.assertRaisesRegex(ValueError,"Inaudible"):
                render(job)
        lesson.scene_plate.assert_not_called()
        self.assertFalse((job/"checks.json").exists())

