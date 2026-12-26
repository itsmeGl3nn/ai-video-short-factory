"""Local Windows or explicitly quoted ElevenLabs voice and original audio cues."""
import base64
from hashlib import sha256
import http.client
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import wave
import numpy as np
from workflows.core import talking_explainer
from workflows.core.media import binary, run, stamp
from workflows.core.files import digest, read_json, save

RATE = 48000
HERE = Path(__file__).parent


def quote(job):
    config = read_json(job/"config.json")
    beats = read_json(job/"02_script.json")["beats"]
    return dict(script=digest(job/"02_script.json"), settings=digest(job/"config.json"),
                voice=config["voice"], voice_id=config["voice_id"],
                characters=sum(len(b["line"]) for b in beats), requests=len(beats),
                cap_usd=config["max_cost_per_short"], lines=[b["line"] for b in beats])


def paid(job, config, beats, confirmation):
    voice = config["voice_id"]
    if not re.fullmatch("[a-zA-Z0-9_-]{1,80}", voice):
        raise ValueError("Set the licensed sports voice ID in the config before creation.")
    key = os.getenv("ELEVENLABS_API_KEY")
    q = quote(job)
    if not confirmation or confirmation[:2] != (q["script"], q["settings"]):
        raise ValueError("Review voice-quote and authorize the exact text, settings and provider cost first.")
    cost = confirmation[2]
    if not key or not 0 < cost <= config["max_cost_per_short"]:
        raise ValueError("Missing process key or quoted total USD exceeds the configured budget.")
    record = job/"voice-spend.json"
    if record.exists() and read_json(record)["authorized_usd"] != cost:
        raise ValueError("Authorized amount changed.")
    save(record, dict(authorized_usd=cost, characters=q["characters"]))
    cache = job.parent.parent/"analytics/voice-cache"
    cache.mkdir(exist_ok=True,parents=True)
    for beat in beats:
        req = dict(text=beat["line"], model_id=config["voice_model"],
                   voice_settings=dict(stability=.5, similarity_boost=.78))
        data = json.dumps(req).encode()
        identity = sha256(voice.encode()+data).hexdigest()
        result, pending = cache/(identity+".json"), cache/(identity+".pending")
        if not result.exists():
            # Exclusive marker survives loss of the provider response.
            try:
                pending.touch(exist_ok=False)
            except FileExistsError:
                raise ValueError("Uncertain paid take. Reconcile ElevenLabs history before another request.")
            conn = http.client.HTTPSConnection("api.elevenlabs.io", timeout=75)
            try:
                conn.request("POST",f"/v1/text-to-speech/{voice}/with-timestamps", data,
                             {"xi-api-key":key, "Content-Type":"application/json"})
                response = conn.getresponse()
                if response.status != 200:
                    raise ValueError(f"ElevenLabs HTTP {response.status}. Reconcile the pending take.")
                save(result, json.loads(response.read()))
            finally:
                conn.close()
        row = read_json(result)
        align = row["alignment"]
        if "".join(align["characters"]) != beat["line"]:
            raise ValueError("Voice alignment differs from script.")
        path = job/"assets/audio"/beat["id"]
        path.with_suffix(".mp3").write_bytes(base64.b64decode(row["audio_base64"],validate=True))
        save(path.with_suffix(".json"), dict(voice=voice, starts=[
            dict(pos=i,t=t) for i,t in enumerate(align["character_start_times_seconds"])]))


def synthesize(job, config, beats, confirmation=None, *, presenter=None):
    folder = job/"assets/audio"
    if config["voice"] == "local":
        bundled = Path.home()/".cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe"
        run([str(bundled) if bundled.exists() else shutil.which("pwsh") or "powershell",
             "-NoProfile","-File",HERE/"local-voice.ps1",job.resolve()])
        suffix = ".wav"
    else:
        paid(job, config, beats, confirmation)
        suffix = ".mp3"
    track = np.zeros(beats[-1]["end_s"]*RATE)
    effects = np.zeros_like(track)
    words, srt = [], []
    for b in beats:
        path = folder/b["id"]
        timing = read_json(path.with_suffix(".json"))
        pcm = subprocess.check_output([binary("ffmpeg"),"-v","error","-i",str(path.with_suffix(suffix)),
                                       "-ar",str(RATE),"-ac","1","-f","f32le","-"])
        x = np.frombuffer(pcm, dtype="<f4")
        peak = np.max(np.abs(x))
        if peak < .005 or len(x) > b["seconds"]*RATE:
            raise ValueError(f"Silent or overlong take {b['id']}. Tighten that beat.")
        start = RATE*b["start_s"]
        track[start:start+len(x)] = x * (.78/peak)
        starts = {p["pos"]:p["t"] for p in timing["starts"]}
        line = list(re.finditer(r"\S+",b["line"]))
        times = []
        for token in line:
            hits = [v for k,v in starts.items() if token.start() <= k < token.end()]
            if not hits:
                raise ValueError(f"Missing voice timing for {token.group()}. Spell out numbers and symbols.")
            times.append(min(hits))
        # Do not count trailing silence and punctuation pauses as spoken words.
        if presenter:
            for index, token in enumerate(line):
                stop = times[index+1] if index+1 < len(line) else len(x)/RATE
                start_sample = round(times[index]*RATE)
                active = np.flatnonzero(np.abs(x[start_sample:round(stop*RATE)]) > .01*peak)
                if len(active) == 0:
                    raise ValueError(f"No audible speech for {token.group()}.")
                words.append(dict(id=b["id"],word=token.group(),
                                  start_s=b["start_s"]+times[index],
                                  end_s=b["start_s"]+min(stop,(start_sample+int(active[-1])+1)/RATE)))
        times.append(len(x)/RATE)
        for token,lo,hi in zip(line,times,times[1:]):
            if not 0 <= lo < hi <= b["seconds"]:
                raise ValueError("Voice word boundary outside beat.")
            if not presenter:
                words.append(dict(id=b["id"],word=token.group(),start_s=b["start_s"]+lo,end_s=b["start_s"]+hi))
        srt.append(f"{len(srt)+1}\n{stamp(b['start_s']+times[0])} --> {stamp(b['start_s']+times[-1])}\n{b['line']}\n")
        if config.get("niche") in ("prime-debate","football-speed"):
            continue
        # A short rubber impact or two-note whistle, synthesized from scratch.
        t = np.arange(RATE//4)/RATE
        if config.get("niche")=="lifestyle":
            tones = {"ring":[784,988,784,988], "sleep":[523,392,262], "panic":[392,370,330],
                     "call":[660,784], "wait":[523,659,784,988,880,659,587,392,523],
                     "smug":[440,880], "shop":[660,1320], "celebrate":[523,659,784,1047],
                     "chat":[880,1175], "paint":[659,880]}
            for i,hz in enumerate(tones[b["action"]]):
                hit = start+int((.06+i*(.29 if b["action"]=="wait" else .145))*RATE)
                chime = np.sin(2*math.pi*hz*t)+.24*np.sin(4*math.pi*hz*t)
                effects[hit:hit+len(t)] += .064*chime*np.minimum(1,t*180)*np.exp(-14*t)
            continue
        freq = 850 if b["action"] in ("score","reset","water") else 168
        hit = int(start + RATE*b["seconds"]*.59)
        effects[hit:hit+len(t)] += .14*np.sin(2*math.pi*(freq*t-235*t*t))*np.exp(-19*t)
    if presenter:
        with wave.open(str(folder/"voice.wav"),"wb") as output:
            output.setparams((1,2,RATE,0,"NONE",""))
            output.writeframes((track*32767).astype("<i2").tobytes())
        scenes = [dict(start=b["start_s"],end=b["end_s"],words=[
            dict(w=w["word"],s=w["start_s"],e=w["end_s"]) for w in words if w["id"]==b["id"]
        ]) for b in beats]
        tracks, qa = talking_explainer.timeline(folder/"voice.wav", scenes)
        for cue,scene in zip(tracks, scenes, strict=True):
            cue["groups"] = talking_explainer.captions(scene["words"], 22, 3)
        save(folder/"presenter.json", dict(tracks=tracks,qa=qa))
        if not qa["pass"]:
            raise ValueError(f"Presenter speech check failed. Inspect presenter.json: {qa}")
    if config.get("niche")=="football-speed":
        from .football_speed import soundtrack
        track += soundtrack(RATE, len(track), pitch=beats[0]["action"]=="kickoff",
                            drills=any(b["action"]=="header" for b in beats),
                            tunnel=beats[0]["action"]=="tunnel",
                            ronaldo=beats[0]["action"]=="ronaldo")
        track /= max(1, np.max(np.abs(track))/.94)
    elif config.get("niche")=="prime-debate":
        from .prime_audio import courtside
        effects = courtside(RATE)
        track += effects
        track /= max(1, np.max(np.abs(track))/.94)
    else:
        track += effects
    with wave.open(str(folder/"mix.wav"),"wb") as output:
        output.setparams((1,2,RATE,0,"NONE",""))
        output.writeframes((track*32767).astype("<i2").tobytes())
    save(folder/"words.json", words)
    (job/"out/captions.srt").write_text("\n".join(srt), encoding="utf-8")
    return dict(engine=config["voice"], synthetic=True, voice=timing["voice"], words=len(words),
                provenance="OS speech engine, verify rights before release" if suffix==".wav" else "Operator ElevenLabs account, verify voice license",
                effects="Original synthesized court effects and beat" if config.get("niche")=="prime-debate" else "Original synthesized tones", mix=digest(folder/"mix.wav"))
