"""Three local performances. Mix only the auditable speech and original effect stems."""
import re
import wave
import subprocess
from pathlib import Path
import numpy as np
from workflows.core.files import read_json, save, digest
from workflows.core.media import run, binary, stamp

HERE = Path(__file__).parent
RATE=48000


def wav(file,data):
    with wave.open(str(file),"wb") as f:
        f.setparams((1,2,RATE,0,"NONE",""))
        f.writeframes(data.astype("<i2").tobytes())


def effect(name,rng):
    t=np.arange(int(.47*RATE))/RATE
    noise=rng.normal(0,1,len(t))
    air=np.convolve(noise,np.ones(26)/26,mode="same")
    tau=2*np.pi
    if name=="crunch":
        # Two uneven fractures followed by a granular tail.
        x=(noise-air)*sum(np.exp(-36*np.maximum(0,t-d))*(t>=d) for d in (0,.036,.108,.145)) + 2*air*np.exp(-9*t)
    elif name=="paper" or name=="tear":
        x=(air+.08*noise)*np.sin(np.pi*t/.47)**4
        if name=="tear":
            x*=.45+np.abs(np.sin(83*t+480*t*t))**8
    elif name=="whoosh":
        x=air*np.sin(np.pi*t/.47)**3
    elif name=="click":
        x=(np.sin(tau*1060*t)+noise)*np.exp(-105*t)+.4*np.sin(tau*485*t)*np.exp(-65*t)
    elif name=="spring":
        x=np.sin(tau*(310*t+15*t*t+1.8*np.sin(41*t)))*np.exp(-9*t)
    elif name=="pop":
        x=np.sin(tau*(196*t+2100*t*t))*np.exp(-31*t)
    elif name=="thump":
        x=(np.sin(tau*(130*t-126*t*t))+.25*noise*np.exp(-55*t))*np.exp(-13*t)
    else:
        raise ValueError("Unknown effect.")
    return x/np.max(abs(x))


def synthesize(job,config,beats,*args,**kwargs):
    folder=job/"assets/audio"
    shell=Path.home()/".cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe"
    run([shell,"-NoProfile","-File",HERE.parent/"local-voice.ps1",job,"-Checking"])
    voice=np.zeros(45*RATE)
    fx=np.zeros_like(voice)
    words=[]; srt=[]; takes=[]
    rng=np.random.default_rng(407)
    for i,b in enumerate(beats):
        path=folder/b["id"]
        info=read_json(path.with_suffix(".json"))
        if info["voice"]!=config["cast"][b["speaker"]]:
            raise ValueError("Cast mismatch.")
        def pcm(filters):
            raw=subprocess.check_output([binary("ffmpeg"),"-v","error","-i",path.with_suffix(".wav"),
                 "-af",filters,"-ar",str(RATE),"-ac","1","-f","f32le","-"])
            data=np.frombuffer(raw,dtype="<f4").astype(float)
            end=np.flatnonzero(abs(data)>.006*np.max(abs(data)))[-1]+1600
            return data[:end]
        pitch={"Dex":1.055,"Nina":1.015,"Mr. Fee":.928}[b["speaker"]]
        original=pcm("anull")
        # Let the punchline land before the player restarts.
        tail=.68 if b["action"]=="saved" else .29
        tempo=max(.91,len(original)/RATE/(b["seconds"]-tail))
        x=pcm(f"asetrate={round(16000*pitch)},aresample=48000,atempo={tempo/pitch:.6f},highpass=f=75")
        x=np.tanh(x*.132/np.sqrt(np.mean(x*x)))*.83
        duration=len(x)/RATE
        at=b["start_s"]+min(.16,(b["seconds"]-duration)*.38)
        if duration>b["seconds"]-.03 or tempo>1.40:
            raise ValueError(f"Revisit {b['id']} duration {duration:.2f}, speed {tempo:.2f}.")
        start=round(at*RATE)
        voice[start:start+len(x)]=x
        tokens=list(re.finditer(r"\S+",b["line"]))
        marks=[min(m["t"] for m in info["starts"] if tok.start()<=m["pos"]<tok.end())/tempo for tok in tokens]+[duration]
        for token,lo,hi in zip(tokens,marks,marks[1:]):
            if not 0<=lo<hi<=duration:
                raise ValueError("Bad voice timing.")
            words.append(dict(id=b["id"],speaker=b["speaker"],word=token.group(),
                              start_s=round(at+lo,4),end_s=round(at+hi,4)))
        srt.append(f"{i+1}\n{stamp(at+marks[0])} --> {stamp(at+duration)}\n{b['line']}\n")
        cue=[.45,.14,.45,.19,.14,.18,1.87,.23,1.47,1.68,.35,.21,1.43,1.24][i]
        if b["action"]=="cancel":
            cue=at+marks[-2]-b["start_s"]
        elif b["action"]=="saved":
            cue=1.52
        offset=round(RATE*(b["start_s"]+cue))
        sample=effect(b["sfx"],rng)
        fx[offset:offset+len(sample)]+=.155*sample
        takes.append(dict(id=b["id"],speaker=b["speaker"],engine_voice=info["voice"],tempo=round(tempo,5),
                          pitch=pitch,at=at,duration=round(duration,4),sfx=b["sfx"],sfx_s=b["start_s"]+cue))
    a=np.rint(voice*32767).astype(np.int32)
    z=np.rint(fx*32767).astype(np.int32)
    if np.max(abs(a+z))>=32767:
        raise ValueError("Mix overload.")
    for key,data in [("voice",a),("effects",z),("mix",a+z)]:
        wav(folder/(key+".wav"),data)
    save(folder/"words.json",words)
    save(job/"out/words.json",words)
    (job/"out/captions.srt").write_text("\n".join(srt),encoding="utf8")
    return dict(engine="Windows System.Speech",voices=config["cast"],synthetic=True,music=False,
                takes=takes,words=len(words),mix=digest(folder/"mix.wav"),effects="Original synthesized foley")
