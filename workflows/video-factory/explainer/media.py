"""Render scene-sized teaching cards with narration, synced captions and a visual review sheet."""
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageOps
from .reels import ROOT, digest, read_json, save, verify_inputs

from workflows.core.media import binary, run, probe, stamp, check_audio

FPS = 30
BG, CARD, MINT, INK, GOLD = "#102338", "#19344d", "#89efcf", "#f5f8f3", "#ffc575"


def font(size,bold=False):
    for file in (Path(os.environ.get("WINDIR","C:/Windows"))/"Fonts"/("segoeuib.ttf" if bold else "segoeui.ttf"),
                 "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"):
        try: return ImageFont.truetype(str(file),size)
        except OSError: pass
    raise RuntimeError("Install Segoe UI or DejaVu Sans.")


def paragraph(d,text,box,size,minimum,color=INK,bold=False):
    x,y,w,h=box
    for px in range(size,minimum-1,-2):
        f=font(px,bold)
        lines=[""]
        for word in text.split():
            trial=(lines[-1]+" "+word).strip()
            if lines[-1] and d.textlength(trial,font=f)>w: lines.append(word)
            else: lines[-1]=trial
        step=math.ceil(px*1.30)
        if len(lines)*step<=h and all(d.textlength(s,font=f)<=w for s in lines):
            for j,line in enumerate(lines): d.text((x,y+j*step),line,font=f,fill=color,anchor="lt")
            return
    raise ValueError("Text does not fit at a readable size. Shorten this cue: "+text[:60])


def render(job):
    import wave
    import numpy as np
    from .lesson import scene_plate,compose
    verify_inputs(job)
    brief=read_json(job/"brief.json")
    path=job/"checks.json"
    files=[job/"video.mp4",job/"widescreen.mp4"]
    if path.exists():
        old=read_json(path)
        if old.get("style")=="chart-lessons-v2" and all(p.is_file() and digest(p)==old.get(k) for p,k in zip(files,("sha256","widescreenSha256"))):
            return path
    if (job/"publication.json").exists(): raise ValueError("Cannot replace a video after publishing starts.")
    ff=binary("ffmpeg")
    rate=48000
    step=rate//FPS
    chunks=[]
    timeline=[]
    srt=[]
    first=0
    for i,scene in enumerate(brief["scenes"]):
        audio=job/scene.get("audio",f"scene-{i:02}.mp3")
        if not audio.exists():
            if brief.get("offlineVoice"):
                raise ValueError("A local narration recording is required for this private job.")
            env=ROOT/".env.local"
            run(["node",*([f"--env-file={env}"] if env.exists() else []),ROOT/"workflows/video-factory/explainer/narrate.mjs",job/"brief.json",i,audio])
        check_audio(audio)
        pcm=subprocess.check_output([ff,"-v","error","-i",str(audio),"-ar",str(rate),"-ac","1","-f","s16le","-"])
        seconds=len(pcm)/(2*rate)
        pause=float(scene.get("pause",.22))
        if not 0<=pause<=5: raise ValueError("Pause must be 0–5 seconds")
        n=math.ceil((seconds+pause)*FPS)
        chunks.extend((pcm,bytes(2*n*step-len(pcm))))
        timeline.append((first,n,seconds))
        srt.append(f"{i+1}\n{stamp(first/FPS)} --> {stamp(first/FPS+seconds)}\n{scene['text']}\n")
        first+=n
    track=b"".join(chunks)
    wav=job/"narration.wav"
    with wave.open(str(wav),"wb") as f:
        f.setparams((1,2,rate,0,"NONE","")); f.writeframes(track)
    levels=np.sqrt(np.mean((np.frombuffer(track,dtype="<i2").reshape(-1,step).astype(float)/32768)**2,axis=1))
    for tall,dest in zip((True,False),files):
        size="1080x1920" if tall else "1920x1080"
        tmp=job/("encoding-"+dest.name)
        args=[ff,"-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",size,"-r","30","-i","pipe:0","-i",str(wav),
              "-c:v","libx264","-pix_fmt","yuv420p","-preset","veryfast","-crf","18","-threads","4","-c:a","aac","-b:a","160k","-movflags","+faststart",str(tmp)]
        with subprocess.Popen(args,stdin=subprocess.PIPE) as enc:
            try:
                for i,(start,n,secs) in enumerate(timeline):
                    cue=brief["scenes"][i]
                    base,panel=scene_plate(job,cue,tall)
                    captioned=base.copy()
                    d=ImageDraw.Draw(captioned)
                    box=(315,1292,585,245) if tall else (95,915,1730,104)
                    paragraph(d,cue["text"],box,49 if tall else 44,32,"#eff5f2",True)
                    for k in range(n):
                        tick=start+k
                        im=compose(job,cue,tall,captioned if k/FPS<secs else base,panel,k/FPS,tick/FPS,levels[tick],"",(tick+1)/first)
                        enc.stdin.write(im.tobytes())
            finally: enc.stdin.close()
            if enc.wait(): raise RuntimeError("Encoder failed.")
        info=probe(tmp)
        vs=next(s for s in info["streams"] if s["codec_type"]=="video")
        if f"{vs['width']}x{vs['height']}"!=size or int(vs["nb_frames"])!=first or vs["r_frame_rate"]!="30/1":
            raise ValueError("Export geometry or timing mismatch")
        run([ff,"-v","error","-xerror","-i",tmp,"-f","null","-"])
        check_audio(tmp)
        for i,(start,n,secs) in enumerate(timeline):
            run([ff,"-v","error","-y","-ss",f"{(start+n*.6)/FPS:.4f}","-i",tmp,"-frames:v","1","-vf","scale=432:-2",job/f"{'review' if tall else 'wide-review'}-{i:02}.jpg"])
        tmp.replace(dest)
    (job/"captions.srt").write_text("\n".join(srt),encoding="utf8")
    save(path,dict(style="chart-lessons-v2",sha256=digest(files[0]),widescreenSha256=digest(files[1]),frames=first,seconds=first/FPS,scenes=len(timeline)))
    return path
