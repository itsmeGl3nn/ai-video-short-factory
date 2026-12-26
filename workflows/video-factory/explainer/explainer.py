"""Offline G-Edge picture renderer. Job and payment controls stay in personal.py."""
import difflib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import wave

import numpy as np

from . import media
from .reels import ROOT, read_json, save, digest, verify_inputs
from . import compose, mascot

FPS = 30
RATE = 48000
LOCAL = ROOT/".factory"
JS = LOCAL/"js"/"node_modules"
MODEL = LOCAL/"models"/"faster-whisper-base.en"
CLI = JS/"hyperframes"/"bin"/"hyperframes.mjs"
TOOLS = ROOT/"tools"
LAYOUTS = {"vertical": ("video.mp4",1080,1920), "wide": ("widescreen.mp4",1920,1080)}


def runtime():
    import av, faster_whisper, ctranslate2, scipy
    browser = Path(os.environ.get("HYPERFRAMES_BROWSER_PATH",""))
    if not browser.is_file() or av.__version__!="16.1.0":
        raise ValueError("Use tools/explainer.ps1 with the local speech and browser environment.")
    files=[Path(__file__), Path(compose.__file__),compose.stickman.RIG,Path(mascot.__file__),Path(mascot.talking_explainer.__file__), TOOLS/"seek-check.mjs",
           CLI, LOCAL/"js/package-lock.json", LOCAL/"requirements.lock",
           ROOT/"assets/projects/video/g-edge/home/profile/brand.json", ROOT/"assets/shared/animations/gsap.min.js",
           ROOT/"assets/shared/fonts/geist-var.woff2",*(MODEL/name for name in
              ["config.json","model.bin","tokenizer.json","vocabulary.txt","revision.txt"])]
    versions={p:read_json(JS/p/"package.json")["version"] for p in ["hyperframes","gsap","three"]}
    if versions["hyperframes"]!="0.9.23" or versions["gsap"]!="3.15.0":
        raise ValueError("Unexpected HyperFrames or GSAP release")
    chrome=media.run([browser,"--version"]).stdout.strip()
    if not chrome.endswith("152.0.7977.30"): raise ValueError("Chrome pin changed")
    return dict(browser=chrome,chromeHash=digest(browser), packages=versions, fps=FPS,
                node=media.run(["node","-v"]).stdout.strip(), av=av.__version__,
                whisper=faster_whisper.__version__,scipy=scipy.__version__,ct2=ctranslate2.__version__,
                files={str(p.relative_to(ROOT)):digest(p) for p in files})


def key(s):
    return re.sub(r"[^\w]","",s.casefold())


def transcribe(model,samples):
    words=[]
    for segment in model.transcribe(samples,language="en",word_timestamps=True,
            condition_on_previous_text=False, temperature=0,beam_size=5)[0]:
        for w in segment.words:
            if key(w.word):
                words.append(dict(w=w.word.strip(),s=round(float(w.start),4),e=round(float(w.end),4)))
    return words


def match(a,b):
    matcher=difflib.SequenceMatcher(None,[key(w["w"]) for w in a],[key(w["w"]) for w in b],autojunk=False)
    return [(i+k,j+k) for i,j,n in matcher.get_matching_blocks() for k in range(n)]


def align(text,heard,seconds,start):
    # Caption spelling belongs to the approved script, timing comes from Whisper.
    tokens=text.split()
    exact=match([dict(w=w) for w in tokens],heard)
    if len(tokens)!=len(heard) or len(exact)<.8*len(tokens) or not heard:
        raise ValueError("Review word alignment for "+text[:90]+" / "+" ".join(w["w"] for w in heard))
    words=[]
    last=0
    for token,w in zip(tokens,heard):
        if key(token)!=key(w["w"]) and difflib.SequenceMatcher(None,key(token),key(w["w"])).ratio()<.75:
            raise ValueError("Review word recognition: "+w["w"]+" / "+token)
        a=max(last,w["s"])
        b=min(seconds,w["e"])
        if b<=a: raise ValueError("Invalid word span for "+token)
        words.append(dict(w=token,s=round(start+a,5),e=round(start+b,5)))
        last=b
    return words


def samples(path,rate):
    raw=subprocess.check_output([media.binary("ffmpeg"),"-v","error","-i",str(path),"-vn",
                                  "-ar",str(rate),"-ac","1","-f","s16le","-"])
    return np.frombuffer(raw,dtype="<i2")


def prepare_audio(job,scenes,model):
    track,transcript,cues=[],[],[]
    frames=0
    for i,s in enumerate(scenes):
        audio=job/s["audio"]
        media.check_audio(audio)
        pcm=samples(audio,RATE)
        seconds=len(pcm)/RATE
        pause=float(s.get("pause",.22))
        if not 0<=pause<=5: raise ValueError("Pause outside supported range")
        count=math.ceil((seconds+pause)*FPS-1e-8)
        start=frames/FPS
        frames+=count
        track.extend((pcm.tobytes(),bytes((count*(RATE//FPS)-len(pcm))*2)))
        heard=transcribe(model,samples(audio,16000).astype('float32')/32768)
        transcript.append(dict(scene=s["id"],offset=start,seconds=seconds,heard=heard))
        s.update(start=start,end=frames/FPS,words=align(s["text"],heard,seconds,start))
        s.setdefault("pose","explain")
        cues.append(f"{i+1}\n{media.stamp(start)} --> {media.stamp(start+seconds)}\n{s['text']}\n")
    with wave.open(str(job/"narration.wav"),"wb") as f:
        f.setparams((1,2,RATE,0,"NONE",""))
        f.writeframes(b"".join(track))
    (job/"captions.srt").write_text("\n".join(cues),encoding="utf8")
    save(job/"recognition.json",transcript)
    save(job/"vo-words.json",[dict(s=s["start"],e=s["end"],text=s["text"],words=s["words"]) for s in scenes])
    return frames,transcript


def audio_gate(model,file,reference):
    audio=samples(file,16000).astype("float32")/32768
    shifts=[]
    total=0
    trace=[]
    for ref in reference:
        start=round(ref["offset"]*16000)
        part=audio[start:start+round(ref["seconds"]*16000)]
        heard=transcribe(model,part)
        pairs=match(ref["heard"],heard)
        total+=max(len(ref["heard"]),len(heard))
        shifts.extend(heard[j]["s"]-ref["heard"][i]["s"] for i,j in pairs)
        trace.append(dict(scene=ref["scene"],heard=heard))
    if not shifts: raise ValueError("No rendered words matched.")
    median=round(float(np.median(shifts)),4)
    p95=round(float(np.percentile(np.abs(shifts),95)),4)
    return {"pass":len(shifts)>=.95*total and abs(median)<.03 and p95<=.1,
            "matched":len(shifts),"total":total,"median":median,"p95":p95,"trace":trace}


def command(args,log,folder):
    with log.open("w",encoding="utf8") as out:
        result=subprocess.run([str(a) for a in args],cwd=folder,stdout=out,stderr=subprocess.STDOUT)
    if result.returncode: raise ValueError(log.name+" failed: "+log.read_text(encoding="utf8",errors="replace")[-1000:])


def seek_checks(scenes):
    for s in scenes:
        sprite=s["sprite"]
        for word in s["words"]:
            i=round(FPS*(word["s"]+word["e"])/2)
            i=max(math.ceil(word["s"]*FPS),min(i,math.ceil(word["e"]*FPS)-1))
            if not word["s"]<=i/FPS<word["e"]:
                raise ValueError("No visible frame for word "+word["w"])
            k=i-round(FPS*s["start"])
            yield [i/FPS,word["w"],sprite["blink" if sprite["blinks"][k] else "base"],
                   sprite["mouths"][sprite["frames"][k]]]


def picture(job,layout,w,h,scenes,frames):
    tall=layout=="vertical"
    folder=job/layout
    folder.mkdir(exist_ok=True)
    for src in [ROOT/"assets/shared/animations/gsap.min.js",ROOT/"assets/shared/fonts/geist-var.woff2",ROOT/"assets/shared/fonts/GEIST-OFL.txt"]:
        shutil.copyfile(src,folder/src.name)
    for s in scenes:
        if s.get("image"): shutil.copyfile(job/s["image"],folder/s["image"])
    if tall:
        gate=mascot.build(folder,ROOT/"assets/projects/video/g-edge/public/mascot",job/"narration.wav",scenes,FPS)
        save(job/"presenter-check.json",gate)
        if not gate["pauses"]: raise ValueError("No testable pause. Leave at least 0.3s after a line.")
        if not gate["pass"]: raise ValueError("Presenter check failed: "+str(gate))
        save(job/"scene-sheet.json",scenes)
    else:
        shutil.copytree(job/"vertical/assets",folder/"assets",dirs_exist_ok=True)
    compose.compose(folder,scenes,FPS,tall)
    save(folder/"seek.json",dict(width=w,height=h,times=[scenes[0]["words"][0]["e"],(frames-1)/FPS],
        checks=list(seek_checks(scenes))))
    command(["node",TOOLS/"seek-check.mjs",folder],job/(layout+"-seek.json"),folder)
    for task in ["lint","check"]:
        command(["node",CLI,task,"."],job/(layout+"-"+task+".log"),folder)
    raw=job/(layout+"-picture.mp4")
    command(["node",CLI,"render",".","--fps",FPS,"--workers","2","--no-browser-gpu","--quality","delivery",
             "--strict","--no-best-effort","--output",raw],job/(layout+"-render.log"),folder)
    return raw


def validate(file,w,h,frames):
    data=media.probe(file)
    vs=next(s for s in data["streams"] if s["codec_type"]=="video")
    audio=next(s for s in data["streams"] if s["codec_type"]=="audio")
    if ((vs["width"],vs["height"],int(vs["nb_frames"]),vs["r_frame_rate"])!=(w,h,frames,"30/1")
        or vs["codec_name"]!="h264" or audio["codec_name"]!="aac"
        or abs(float(audio["duration"])-frames/FPS)>1/FPS):
        raise ValueError("Wrong video geometry, stream format or duration.")
    ff=media.binary("ffmpeg")
    media.run([ff,"-v","error","-xerror","-i",file,"-f","null","-"])
    media.check_audio(file)
    # Decode every frame at low resolution for empty frames and isolated flashes.
    pix=subprocess.check_output([ff,"-v","error","-i",str(file),"-an","-vf","scale=64:36,format=gray","-f","rawvideo","-"])
    pixels=np.frombuffer(pix,dtype=np.uint8).reshape(frames,-1).astype("float32")
    if np.min(pixels.std(axis=1))<4: raise ValueError("Blank frame")
    delta=np.diff(pixels.mean(axis=1))
    if np.any((delta[1:]*delta[:-1]<0)&(np.minimum(abs(delta[1:]),abs(delta[:-1]))>35)):
        raise ValueError("Abrupt brightness reversal")
    return dict(width=w,height=h,frames=frames,audioSeconds=audio["duration"],decoded=True)


def render(job):
    verify_inputs(job)
    path=job/"checks.json"
    spec=read_json(job/"brief.json")
    if path.exists():
        last=read_json(path)
        if last.get("style")=="hyperframes" and last.get("evidence") and all(
                (job/k).is_file() and digest(job/k)==v for k,v in last["evidence"].items()):
            return path
    if any((p/n).exists() for p in (job,job.parent) for n in ("youtube.json","publication.json")):
        raise ValueError("Cannot replace a delivery after publication has started.")
    if not set(spec.get("styleIds",[2,4,30])).issubset({2,4,5,30,39}):
        raise ValueError("This renderer supports styles 2, 4, 5, 30 and 39.")
    compose.validate_illustrations(spec)
    if spec.get("mascot")!="G-Edge trading teacher":
        raise ValueError("Select the approved G-Edge mascot or prepare a new fit.")
    from faster_whisper import WhisperModel
    model=WhisperModel(str(MODEL),local_files_only=True,device="cpu",compute_type="int8",cpu_threads=4)
    scenes=spec["scenes"]
    frames,reference=prepare_audio(job,scenes,model)
    if spec.get("exactLength") and frames!=round(FPS*float(spec["length"])):
        raise ValueError(f"Expected {spec['length']} seconds, got {frames} frames at {FPS} fps. Adjust the pauses.")
    layouts={}
    for label,(name,w,h) in LAYOUTS.items():
        raw=picture(job,label,w,h,scenes,frames)
        encoded=job/("encoding-"+name)
        media.run([media.binary("ffmpeg"),"-v","error","-y","-i",raw,"-i",job/"narration.wav",
            "-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart",encoded])
        layouts[label]=validate(encoded,w,h,frames)
        result=audio_gate(model,encoded,reference)
        save(job/(label+"-words.json"),result)
        if not result["pass"]: raise ValueError(label+" encoded word offset check failed")
        encoded.replace(job/name)
    evidence=["video.mp4","widescreen.mp4","captions.srt","vo-words.json","presenter-check.json","scene-sheet.json",
              "recognition.json","narration.wav"]
    for label in LAYOUTS:
        evidence.extend([label+"-words.json",label+"-seek.json"])
        evidence.extend(p.relative_to(job).as_posix() for p in sorted((job/label).rglob("*"))
                        if p.is_file() and ".hyperframes" not in p.parts)
    hashes={n:digest(job/n) for n in evidence}
    save(path,dict(style="hyperframes",sha256=hashes["video.mp4"],widescreenSha256=hashes["widescreen.mp4"],
                   frames=frames,seconds=frames/FPS,scenes=len(scenes),layouts=layouts,evidence=hashes))
    return path


if __name__=="__main__":
    print(json.dumps(runtime(),indent=2))
    media.run([media.binary("ffmpeg"),"-version"])
    media.run([media.binary("ffprobe"),"-version"])
    print(media.run(["node",CLI,"doctor"]).stdout)
