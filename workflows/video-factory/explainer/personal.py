"""Private-by-default, offline-capable video factory."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import tempfile
import unicodedata

from . import media
from .reels import JOBS, ROOT, digest, location, lock, prepare, read_json, save, verify_inputs

HOME = JOBS / "personal"
PIN = Path(__file__).parent / "personal-render-lock.json"
LAYOUT = {"vertical": "video.mp4", "wide": "widescreen.mp4"}
DEFAULTS = dict(audience="beginners", length=75, tone="practical, step by step",
                mascot="G-Edge trading teacher", cta="Follow for more!")


def normalized(text):
    return " ".join(unicodedata.normalize("NFKC",text).replace("’","'").casefold().split())


def recordings():
    catalog = {}
    for scene in read_json(ROOT/"assets/projects/video/g-edge/english/assets/audio/timing.json")["scenes"]:
        for line in scene["lines"]:
            catalog[normalized(line["text"])] = ROOT/"assets/projects/video/g-edge/english"/line["src"]
    catalog[normalized("Want more videos like this? Follow for more!")] = ROOT/"assets/projects/video/g-edge/english/assets/audio/lines/closing_gedge.mp3"
    return catalog


def runtime():
    import platform
    import PIL
    import numpy
    files = {str(p.relative_to(ROOT)).replace(os.sep,"/"):p for p in [
        ROOT/"workflows/video-factory/explainer/media.py", ROOT/"workflows/video-factory/explainer/lesson.py",ROOT/"assets/projects/video/market-structure-75/render.py",
        ROOT/"assets/projects/video/market-structure-75/chart_panel.py",*(ROOT/"assets/projects/video/g-edge/public/mascot").rglob("*.png")]}
    for name in ("segoeui","segoeuib","seguisb","consola"):
        files["font/"+name] = Path(os.environ.get("WINDIR","C:/Windows"))/"Fonts"/(name+".ttf")
    for name in ("ffmpeg","ffprobe"):
        files[name] = Path(media.binary(name))
    return dict(python=platform.python_version(), pillow=PIL.__version__, numpy=numpy.__version__,
                files={k:digest(v) for k,v in sorted(files.items())})


def fresh(revision):
    return dict(revision=revision,stage="prepared",approvals={},
                usage=dict(paidVoiceCalls=0,customerCredits=0))


def renderer(brief):
    name = brief.get("renderer", "classic")
    if name == "classic":
        return media
    if name == "hyperframes":
        from . import explainer
        return explainer
    raise ValueError("Unknown renderer. Choose classic or hyperframes.")


def create(root, name, spec, base):
    root.mkdir(parents=True,exist_ok=True)
    job = location(root,name)
    if job.exists(): raise ValueError("Job already exists. Resume that job ID.")
    brief = {**DEFAULTS,**spec}
    if not isinstance(brief.get("topic"),str) or not brief["topic"].strip():
        raise ValueError("Enter a topic.")
    scenes = [dict(s) for s in brief["scenes"]]
    if not scenes: raise ValueError("Supply at least one authored scene.")
    seen = set()
    catalog = recordings()
    for i,scene in enumerate(scenes):
        sid = scene.setdefault("id",f"scene-{i+1}")
        if not isinstance(sid,str) or not re.fullmatch(r"[a-z0-9_-]{1,60}",sid) or sid in seen:
            raise ValueError("Scene IDs must be unique lowercase names.")
        seen.add(sid)
        if not scene.get("audio") and (clip:=catalog.get(normalized(scene["text"]))):
            scene["audio"]=str(clip)
        if not 0<=float(scene.get("pause",.22))<=5: raise ValueError("Invalid pause.")
    scenes[-1]["title"]=brief["cta"]
    brief.update(prompt=brief["topic"], title=brief.get("title",brief["topic"]),
                 post=brief.get("post",brief["cta"]),scenes=scenes,offlineVoice=True)
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        staged = Path(tmp)/"job"
        prepare(staged,"r001",brief,base,True)
        shutil.copyfile(PIN,staged/"render-lock.json")
        backend = renderer(brief)
        if backend is not media:
            save(staged/"explainer-lock.json",backend.runtime())
        save(staged/"status.json",fresh(1))
        staged.rename(job)
    return job


def revision(job,state):
    return job/f"r{state['revision']:03d}"


def preview(job):
    with lock(job):
        state=read_json(job/"status.json")
        rev=revision(job,state)
        verify_inputs(rev)
        brief=read_json(rev/"brief.json")
        missing=[s["id"] for s in brief["scenes"] if not s.get("audio")]
        if missing:
            state.update(stage="awaiting_narration",missing=missing)
        else:
            state.update(stage="rendering")
            save(job/"status.json",state)
            try:
                if runtime()!=read_json(job/"render-lock.json"):
                    raise ValueError("Render toolchain or brand assets differ from the job lock.")
                backend = renderer(brief)
                if backend is not media and backend.runtime()!=read_json(job/"explainer-lock.json"):
                    raise ValueError("HyperFrames tools or assets differ from the job lock.")
                checks=read_json(backend.render(rev))
                from .personal_qa import check
                check(rev)
                outputs={}
                for layout,filename in LAYOUT.items():
                    path=rev/filename
                    sha=checks["sha256" if layout=="vertical" else "widescreenSha256"]
                    if digest(path)!=sha:
                        raise ValueError(f"Preview changed during QA: {layout}.")
                    outputs[layout]=dict(path=str(path),sha256=sha)
                # Re-rendering the same revision can change its encoded bytes.
                state["approvals"]={key:a for key,a in state["approvals"].items()
                                    if a["revision"]==state["revision"] and
                                    a["sha256"]==outputs[key.split("/")[0]]["sha256"]}
                state.update(stage="awaiting_approval",outputs=outputs,captions=str(rev/"captions.srt"))
                state.pop("error",None)
                state.pop("missing",None)
                if state["approvals"]: state["stage"]="approved"
                state["usage"].update(recordedCues=len(brief["scenes"]),renderedFramesPerLayout=checks["frames"])
            except Exception as error:
                state.update(stage="failed",error=str(error),approvals={})
                state.pop("outputs",None)
                state.pop("captions",None)
                save(job/"status.json",state)
                raise
        save(job/"status.json",state)
        return state


def revise(job,change):
    with lock(job):
        state=read_json(job/"status.json")
        old=revision(job,state)
        verify_inputs(old)
        spec=read_json(old/"brief.json")
        change(spec)
        new=fresh(state["revision"]+1)
        new["usage"]["paidVoiceCalls"]=state["usage"].get("paidVoiceCalls",0)
        prepare(job,revision(job,new).name,spec,old,True)
        save(job/"status.json",new)
        return new


def cue(spec,sid):
    for scene in spec["scenes"]:
        if scene["id"]==sid: return scene
    raise ValueError("Unknown scene ID.")


def hold(job,sid,seconds):
    def edit(spec):
        s=cue(spec,sid)
        duration=float(s.get("pause",.22))+seconds
        if not math.isfinite(duration) or not 0<=duration<=5: raise ValueError("Resulting pause must be 0–5 seconds.")
        s["pause"]=duration
        if spec.get("renderer")=="hyperframes" and spec.get("exactLength"):
            spec["length"]=float(spec["length"])+seconds
    return revise(job,edit)


def edit(job,sid,changes,base):
    allowed={"text","title","chapter","chartTitle","pose","pause","points","pin","mark",
             "image","highlight","takeaway","bars","zone","grow","markAt","cta"}
    if not changes or changes.keys()-allowed: raise ValueError("Unsupported scene change.")
    def apply(spec):
        s=cue(spec,sid)
        data=dict(changes)
        if "pause" in data and not 0<=float(data["pause"])<=5: raise ValueError("Invalid pause.")
        if "cta" in data:
            if s is not spec["scenes"][-1]: raise ValueError("Edit the final scene for a CTA change.")
            data["title"]=spec["cta"]=data.pop("cta")
        if "image" in data: data["image"]=str((base/data["image"]).resolve(strict=True))
        if "text" in data and s["text"]!=data["text"]:
            s.pop("audio",None)
            path=recordings().get(normalized(data["text"]))
            if path: s["audio"]=str(path)
        s.update(data)
    return revise(job,apply)


def attach(job,sid,path):
    def edit(spec): cue(spec,sid)["audio"]=str(path.resolve(strict=True))
    return revise(job,edit)


def voice_items(job,state):
    rev=revision(job,state)
    verify_inputs(rev)
    items=[]
    for i,s in enumerate(read_json(rev/"brief.json")["scenes"]):
        if s.get("audio"): continue
        key=hashlib.sha256((digest(ROOT/"workflows/video-factory/explainer/narrate.mjs")+"\n"+s["text"]).encode()).hexdigest()
        items.append((i,s,job/"voice-cache"/(key+".mp3")))
    return items


def voice_quote(job):
    state=read_json(job/"status.json")
    items=voice_items(job,state)
    uncached={path:s for _,s,path in items if not path.exists()}
    return dict(revision=state["revision"],characters=sum(len(s["text"]) for s in uncached.values()),
                newRequests=len(uncached),lines=[s["text"] for s in uncached.values()])


def provider(brief,index,output):
    env=ROOT/".env.local"
    media.run(["node",*([f"--env-file={env}"] if env.exists() else []),
               ROOT/"workflows/video-factory/explainer/narrate.mjs",brief,index,output])


def generate_voice(job,expected_revision,characters,synth=provider):
    with lock(job):
        state=read_json(job/"status.json")
        quote=voice_quote(job)
        if expected_revision!=quote["revision"] or quote["characters"]!=characters:
            raise ValueError("Revision or character count changed. Obtain a fresh quote.")
        old=revision(job,state)
        spec=read_json(old/"brief.json")
        items=voice_items(job,state)
        if not items: return state
        for i,s,path in items:
            path.parent.mkdir(exist_ok=True)
            intent=path.with_suffix(".json")
            if not path.is_file():
                if intent.exists():
                    raise ValueError("Previous voice request has an uncertain outcome. Reconcile it or attach a recording.")
                save(intent,dict(scene=s["id"],revision=expected_revision,characters=len(s["text"]),stage="requested"))
                state["stage"]="voicing"
                state["usage"]["paidVoiceCalls"]+=1
                save(job/"status.json",state)
                try:
                    synth(old/"brief.json",i,path)
                    if not path.is_file() or not path.stat().st_size: raise ValueError("Missing generated audio.")
                except Exception:
                    state.update(stage="voice_outcome_uncertain")
                    save(job/"status.json",state)
                    raise
                save(intent,dict(scene=s["id"],revision=expected_revision,stage="received",
                                 characters=len(s["text"]),sha256=digest(path)))
            spec["scenes"][i]["audio"]=str(path.resolve())
        new=fresh(expected_revision+1)
        new["usage"]["paidVoiceCalls"]=state["usage"]["paidVoiceCalls"]
        prepare(job,revision(job,new).name,spec,old,True)
        save(job/"status.json",new)
        return new


def approve(job,layout,destination,expected):
    with lock(job):
        state=read_json(job/"status.json")
        if state["stage"] not in ("awaiting_approval","approved"):
            raise ValueError("Render and inspect this revision first.")
        item=state["outputs"][layout]
        if item["sha256"]!=expected or digest(Path(item["path"]))!=expected:
            raise ValueError("Preview changed. Inspect the current file.")
        if destination != "private": raise ValueError("Private review only.")
        approval=dict(revision=state["revision"],sha256=expected)
        state["approvals"][f"{layout}/{destination}"]=approval
        state["stage"]="approved"
        save(job/"status.json",state)
        return state


def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="cmd",required=True)
    for name in ("create","status","preview","hold","edit","attach","approve","voice-quote","voice-confirm"):
        cmd=sub.add_parser(name)
        cmd.add_argument("id")
        if name=="create": cmd.add_argument("brief",type=Path)
        if name in ("hold","attach","edit"): cmd.add_argument("scene")
        if name=="edit": cmd.add_argument("changes",type=Path)
        if name=="hold": cmd.add_argument("seconds",type=float)
        if name=="attach": cmd.add_argument("audio",type=Path)
        if name=="voice-confirm":
            cmd.add_argument("revision",type=int)
            cmd.add_argument("characters",type=int)
        if name=="approve":
            cmd.add_argument("layout",choices=LAYOUT)
            cmd.add_argument("destination",choices=["private"])
            cmd.add_argument("sha256")
    a=p.parse_args()
    job=location(HOME,a.id)
    if a.cmd=="create":
        from workflows.core.projects import project
        project("video", a.id, "new", a.brief.resolve(strict=True))
        return
    if a.cmd=="hold": hold(job,a.scene,a.seconds)
    if a.cmd=="edit": edit(job,a.scene,read_json(a.changes),a.changes.resolve().parent)
    if a.cmd=="attach": attach(job,a.scene,a.audio)
    if a.cmd=="voice-quote":
        print(json.dumps(voice_quote(job),indent=2))
        return
    if a.cmd=="voice-confirm": generate_voice(job,a.revision,a.characters)
    if a.cmd=="preview":
        from .entry import main as render_project
        render_project("render",a.id)
        return
    if a.cmd=="approve": approve(job,a.layout,a.destination,a.sha256)
    print(json.dumps(read_json(job/"status.json"),indent=2))

if __name__=="__main__": main()
