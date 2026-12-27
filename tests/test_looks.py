"""No network or video encoding. Test masks, frame tracking, immutable bindings and paths."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import numpy as np
from PIL import Image, ImageChops

from workflows.core import looks, reframe, runtime_paths
from workflows.core.files import digest, read_json, save
from workflows.factory.looks import load_looks


class TrackTests(TestCase):
    def test_follow_moving_subject_and_count_occlusion(self):
        texture=np.random.default_rng(7).integers(0,240,(22,21),dtype=np.uint8)
        def frames():
            for x in [12,16,20,24,100]:
                image=np.full((80,150),70,np.uint8)
                image[15:37,x:x+21]=texture
                yield image
        spec=dict(canvas=[150,80],anchors=[{"from":0,"box":[12,15,33,37],
              "outline":[[12,15],[32,15],[32,36],[12,36]]}])
        path=reframe.track(frames(),spec,5)
        self.assertEqual([p["offset"][0] for p in path],[0,4,8,12,88])
        self.assertGreater(path[-1]["crop"][0],path[0]["crop"][0])
        labels=[{"from":0,"end":4,"box":[12,15,45,37]},{"from":4,"end":5,"box":[100,15,121,37]}]
        self.assertEqual(reframe.coverage(path,labels)["inside"],5)
        path[-1]["crop"]=[0,0,50,80]
        path[-1]["score"]=0
        score=reframe.coverage(path,labels)
        self.assertEqual((score["inside"],score["visible"],score["weak_matches"]),(4,5,1))
        with self.assertRaises(ValueError):
            reframe.coverage(path,labels[:1])
        with self.assertRaises(ValueError):
            reframe.coverage(path,[{"from":0,"end":5,"box":None}])

    def test_refuse_blank_face(self):
        spec=dict(canvas=[100,100],anchors=[{"from":0,"box":[10,10,50,50],
              "outline":[[12,15],[32,15],[32,36]]}])
        with self.assertRaises(ValueError):
            reframe.track([np.zeros((100,100),np.uint8)],spec,1)


class LooksTests(TestCase):
    def test_three_bound_looks_and_stale_rejection(self):
        with TemporaryDirectory() as tmp:
            job=Path(tmp).resolve()
            folder=job/"looks"/"abc"
            folder.mkdir(parents=True)
            save(folder/"tracking.json",dict(timeline_sha256="abc"))
            signature=digest(folder/"tracking.json")
            for spec in looks.definitions("abc",signature,[dict(id=1,text="Test words")]):
                save(folder/(spec["style"]+".json"),spec)
            track,styles=load_looks(job,"abc")
            self.assertEqual([s["style"] for s in styles],list(looks.STYLES))
            self.assertEqual(len(styles[2]["cursors"]),5)
            self.assertTrue(all(s["timeline_sha256"]=="abc" and "shots" not in s for s in styles))
            file=folder/"captions-cut.json"
            save(file,dict(read_json(file),timeline_sha256="different"))
            with self.assertRaises(ValueError):
                load_looks(job,"abc")

    def test_occluded_type_pixels_and_animated_pointers(self):
        size=(270,480)
        base=Image.new("RGB",size,"black")
        mask=Image.new("L",size,0)
        mask.paste(255,(115,0,155,200))
        row=dict(id=1,text="Sample cue")
        styles=list(looks.definitions("cut","track",[row]))
        frames=[looks.composite(base,mask,s,row,0,50) for s in styles]
        diff=ImageChops.difference(frames[0],frames[1])
        self.assertIsNotNone(diff.getbbox())
        self.assertIsNone(diff.crop((115,0,155,200)).getbbox())
        moved=looks.composite(base,mask,styles[2],row,12,50)
        self.assertIsNotNone(ImageChops.difference(frames[2],moved).crop((0,0,270,370)).getbbox())


class RuntimeTests(TestCase):
    def test_missing_tool_is_reported_without_fallback(self):
        with TemporaryDirectory() as tmp:
            missing=Path(tmp)/"missing-probe"
            with patch.dict(os.environ,{"FFPROBE":str(missing)}):
                report=runtime_paths.health()
            self.assertIn("ffprobe",report["missing"])
            self.assertFalse(report["ok"])
            self.assertFalse(missing.exists())

    def test_local_checkout_independent_overrides(self):
        with TemporaryDirectory() as tmp:
            folder=Path(tmp).resolve()
            with patch.dict(os.environ,{"FACTORY_TOOLS":str(folder),"FACTORY_FONT_BOLD":str(folder/"a.ttf"),
                                       "FACTORY_WHISPER_MODEL":str(folder/"model")}):
                self.assertEqual(runtime_paths.resources(),folder/".factory")
                self.assertEqual(runtime_paths.font_path(),folder/"a.ttf")
                self.assertEqual(runtime_paths.model_path(),folder/"model")
