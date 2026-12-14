"""Snapshot a private lesson revision."""
import math, shutil, tempfile
from pathlib import Path
from workflows.core.files import ROOT, read_json, save, digest, lock, verify_inputs, location
BRAND = ROOT/"assets/projects/video/g-edge"
JOBS = BRAND/"jobs"

def prepare(root, name, spec, base, draft):
    from PIL import Image
    dest = location(root, name)
    if dest.exists(): raise FileExistsError("Job already exists. Resume using its ID.")
    for key in ("prompt","title","post"):
        if not isinstance(spec.get(key), str) or not spec[key].strip(): raise ValueError(f"Missing {key}")
    scenes = spec.get("scenes")
    if not isinstance(scenes,list) or not 1 <= len(scenes) <= 60: raise ValueError("Use 1–60 caption-sized scenes.")
    root.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        stage = Path(tmp)/"job"
        stage.mkdir()
        cues = []
        for i, scene in enumerate(scenes):
            cue = dict(scene)
            for key in ("title","text"):
                if not isinstance(cue.get(key),str) or not cue[key].strip(): raise ValueError(f"Missing scene {i+1} {key}")
            for key in ("image","audio"):
                if key in cue:
                    src = (base/cue[key]).resolve(strict=True)
                    if key == "image":
                        with Image.open(src) as im: im.verify()
                    target = f"{i:02d}-{key}{src.suffix.lower()}"
                    shutil.copyfile(src,stage/target)
                    cue[key] = target
            if "points" in cue and (not isinstance(cue["points"],list) or not 2 <= len(cue["points"]) <= 80 or
                    not all(isinstance(p,(float,int)) and math.isfinite(p) for p in cue["points"])):
                raise ValueError("Illustrative plots require 2–80 finite numbers.")
            cues.append(cue)
        save(stage/"brief.json",{**spec,"scenes":cues,"draft":bool(draft)})
        (stage/"post.txt").write_text(spec["post"],encoding="utf-8")
        save(stage/"inputs.json",{p.name:digest(p) for p in stage.iterdir()})
        stage.rename(dest)
    return dest


