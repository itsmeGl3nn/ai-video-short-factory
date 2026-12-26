"""Resumable private production. No publishing imports or network calls on the local route."""
from datetime import datetime, timezone
from difflib import SequenceMatcher
import json
import math
import os
from pathlib import Path
import re
import tempfile

from workflows.core.media import binary, probe, run
from workflows.core import stickman, talking_explainer
from workflows.core.files import ROOT, digest, location, lock, read_json, save, verify_inputs
from .sound import synthesize
from . import post

HOME = ROOT
CONFIG = Path(__file__).resolve().parents[1]/"config.json"
LIFESTYLE = CONFIG.with_name("lifestyle.json")
STICKMAN = CONFIG.with_name("stickman.json")
CHECKING = CONFIG.with_name("free-checking.json")
STORIES = CONFIG.with_name("lifestyle-stories.json")
PHONE_ACTIONS = "ring sleep panic call wait smug shop celebrate chat paint".split()
HERE = Path(__file__).parent
ACTIONS = {
    "basketball": "dodge miss fake score reset jump",
    "soccer": "pass wave water jump",
    "american-football": "pass wave water jump",
    "racing": "race",
    "hockey": "pass wave water",
}


def now():
    return datetime.now(timezone.utc).isoformat()


def environment():
    for tool in ("ffmpeg","ffprobe"):
        local = ROOT/".factory/bin"/(tool+".exe")
        os.environ.setdefault(tool.upper(),str(local) if local.exists() else binary(tool))
    browser = Path.home()/".cache/hyperframes/chrome/chrome-headless-shell/win64-152.0.7977.30/chrome-headless-shell-win64/chrome-headless-shell.exe"
    os.environ.setdefault("HYPERFRAMES_BROWSER_PATH",str(browser))


def validate(spec, config):
    from workflows.core.catalog import validate_styles
    validate_styles(spec,config["acceptedStyleIds"])
    if config["niche"]=="football-speed":
        from .football_speed import validate_episode
        return validate_episode(spec,config)
    if config["niche"]=="free-checking":
        from .checking.pipeline import validate_episode
        return validate_episode(spec,config)
    if "presenter" in spec and spec["presenter"] != "night-league":
        raise ValueError("Only the built-in night-league presenter is available.")
    lifestyle = config["niche"] == "lifestyle"
    figure = config["niche"] == "stickman"
    fields = {"niche","topic"} if lifestyle else {"sport","presenter"}
    if figure:
        fields = {"niche"}
    debate = config["niche"] == "prime-debate"
    if debate:
        fields = {"sport","niche"}
    if set(spec) - fields - {"title","description","format","angle","claims","made_for_kids","synthetic","beats","styleIds"}:
        raise ValueError("Use only declared fields. External media are not supported.")
    for beat in spec["beats"]:
        if set(beat) - {"line","label","seconds","action","id","start_s","end_s"}:
            raise ValueError("Unknown beat field. Use procedural assets only.")
    if config["voice"] not in ("local","elevenlabs") or not 0 <= config["max_cost_per_short"] < math.inf:
        raise ValueError("Invalid voice or cost cap.")
    if not 1 <= config["uploads_per_day"] <= 100:
        raise ValueError("Choose a daily upload limit between 1 and 100.")
    if figure:
        if (spec.get("niche") != "stickman" or spec["format"] != "skit" or
                config["voice"] != "local" or spec["styleIds"] != [2,4,39]):
            raise ValueError("Use a stickman skit, local voice and styles 2, 4, 39.")
    elif lifestyle:
        if (spec.get("niche") != "lifestyle" or spec.get("topic") not in config["topics"]
                or spec["format"] != "skit" or config["audience_geo"] != ["US"]
                or config["voice"] != "local" or spec["styleIds"] != [2,4,5]):
            raise ValueError("Use a US lifestyle skit, supported topic, local voice and styles 2, 4, 5.")
    elif spec["format"] not in config["formats"] or spec.get("sport") not in config["sports"]:
        raise ValueError("Choose a configured sport and format.")
    if any(type(spec[k]) is not bool for k in ("synthetic","made_for_kids")):
        raise ValueError("Explicit synthetic and made_for_kids decisions required.")
    for key,limit in [("title",70),("angle",250),("description",1200)]:
        if not 1 <= len(spec[key].strip()) <= limit or re.search(r"[<>\r\n]",spec[key]):
            raise ValueError(f"Review {key} length and punctuation.")
    if spec["claims"] != []:
        raise ValueError("This line is for original fiction only. Remove factual claims before rendering.")
    allowed = stickman.ACTIONS if figure else PHONE_ACTIONS if lifestyle else ACTIONS[spec["sport"]].split()+["close","run"]
    if debate:
        allowed = "faceoff checkball power hammer footwork turnaround swish matchpoint vote".split()
        if (spec.get("niche") != "prime-debate" or spec["sport"] != "basketball"
                or spec["styleIds"] != [3,4,5,34] or config["voice"] != "local"
                or not spec["synthetic"] or [b["action"] for b in spec["beats"]] != allowed
                or [b["seconds"] for b in spec["beats"]] != [3,3,3,2,3,3,2,3,3]):
            raise ValueError("Use the 25-second Prime Debate storyboard and local narration.")
    if spec.get("sport") == "soccer" and spec["beats"] and spec["beats"][0]["action"] == "duel":
        sequence = "duel accept bleachers rev ceiling shatter memory reset flip whiff own taunt ping rematch".split()
        if (spec.get("presenter") or config["voice"] != "local" or
            [b["action"] for b in spec["beats"]] != sequence or
            [b["seconds"] for b in spec["beats"]] != [3,2,3,3,3,2,3,3,2,2,2,2,2,3] or
            sum(len(b["line"].split()) for b in spec["beats"]) > 60):
            raise ValueError("Use the local car duel cast and 35-second storyboard.")
        allowed = sequence
    if spec.get("sport") == "soccer" and spec["beats"] and spec["beats"][0]["action"] in ("street01","street02"):
        which = spec["beats"][0]["action"]
        sequence = ("street01 accept bleachers rev ceiling shatter memory reset flip whiff own taunt ping rematch" if which=="street01" else
                    "street02 serve sideline park attack brake reverse deflect winner shock replay claim credit podium").split()
        if (spec.get("presenter") or config["voice"] != "local" or
            [b["action"] for b in spec["beats"]] != sequence or
            [b["seconds"] for b in spec["beats"]] != [3,2,3,3,3,2,3,3,2,2,2,2,2,3] or
            sum(len(b["line"].split()) for b in spec["beats"]) > 60):
            raise ValueError("The street episodes require the 35-second storyboard and local cast.")
        allowed = sequence
    cursor = 0
    for i,b in enumerate(spec["beats"]):
        if b["action"] not in allowed:
            raise ValueError("Supported scene actions: "+" ".join(allowed))
        if lifestyle and (len(b["label"])>14 or re.search(r"[<>\r\n]",b["label"])):
            raise ValueError("Use up to 14 plain characters on the phone screen.")
        if type(b["seconds"]) is not int or not 2 <= b["seconds"] <= (3 if i==0 else 5):
            raise ValueError("Use a 2–3 second hook and 2–5 second beats.")
        if not 1 <= len(b["label"].strip()) <= 26 or not 1 <= len(b["line"].split()) <= 14:
            raise ValueError("Use a short English line and a label of 1–26 characters.")
        if any(len(word)>16 for word in b["line"].split()) or re.search(r"[<>\r\n]",b["line"]+b["label"]):
            raise ValueError("Use plain text and short caption words.")
        b.update(id=f"beat-{i+1:02}",start_s=cursor,end_s=cursor+b["seconds"])
        cursor = b["end_s"]
    if not 20 <= cursor <= min(config["max_duration_s"],59):
        raise ValueError("Outside the configured duration window.")
    return spec


def job_path(home, name):
    if not re.fullmatch(r"[0-9]{8}-[a-z0-9][a-z0-9-]*",name):
        raise ValueError("Use a YYYYMMDD-slug run ID.")
    datetime.strptime(name[:8], "%Y%m%d")
    job = location(home/"runs",name)
    if job.resolve() != home.resolve()/"runs"/name: raise ValueError("Run must be local.")
    return job


def create(home, name, spec, config, research=None):
    job = job_path(home,name)
    if job.exists():
        raise ValueError("Existing Short. Resume the same ID or use a new ID for a revision.")
    spec = validate(spec,config)
    job.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=job.parent) as temp:
        d = Path(temp)/"run"
        for sub in ("assets/audio","assets/visual","out","analytics"):
            (d/sub).mkdir(parents=True)
        save(d/"config.json",config)
        save(d/"01_topic_brief.json",dict(topic=spec["title"],angle=spec["angle"],audience=config["audience_geo"],
             research=research or "Operator brief, no trend claim", risk="Check fictional cast, rights and originality"))
        save(d/"02_script.json",spec)
        md = [f"# {spec['title']}",spec["angle"]]+[
            f"{b['start_s']}–{b['end_s']}s · {b['action']} · {b['line']}" for b in spec["beats"]]
        (d/"02_script.md").write_text("\n\n".join(md),encoding="utf-8")
        save(d/"inputs.json",{p.name:digest(p) for p in d.iterdir() if p.is_file()})
        save(d/"state.json",dict(id=name,stage="script",status="private",attempts={},cost_usd=0,updated_at=now()))
        d.rename(job)
    return job


def loudness(file,filters=""):
    result = run([binary("ffmpeg"),"-hide_banner","-xerror","-nostats","-i",file,"-af",
                  filters+"loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json","-f","null","-"]).stderr
    return json.loads(result[result.rindex("{"):])


def finish_audio(job):
    file = job/"out/final.mp4"
    levels = loudness(file)
    if -16 <= float(levels["input_i"]) <= -12 and float(levels["input_tp"]) < 0:
        return
    # Measure the uncompressed mix so a retry never applies gain twice.
    mix = job/"assets/audio/mix.wav"
    compressor = "acompressor=threshold=0.07:ratio=4:attack=1:release=75:makeup=3,"
    gain = -14 - float(loudness(mix,compressor)["input_i"])
    if not math.isfinite(gain) or abs(gain)>24:
        raise ValueError("Inspect the silent or excessively quiet take.")
    limiter = "alimiter=limit=0.78:attack=2:release=30:level=false:latency=true"
    def mix_filter(db):
        return compressor+f"volume={db}dB,"+limiter
    # Compensate for peak reduction on takes with long pauses.
    delta = -14 - float(loudness(mix,mix_filter(gain)+",")["input_i"])
    gain += min(5,max(0,delta*1.8))
    tmp = job/"out/remix.mp4"
    run([binary("ffmpeg"),"-v","error","-y","-i",file,"-i",mix,"-map","0:v:0","-map","1:a:0",
         "-c:v","copy","-af",mix_filter(gain),
         "-c:a","aac","-b:a","160k","-movflags","+faststart",tmp])
    tmp.replace(file)


def review(job):
    spec = read_json(job/"02_script.json")
    text = lambda script: " ".join(b["line"] for b in script["beats"]).casefold()
    history = sorted(job.parent.glob("*/07_publish_receipt.json"), key=lambda p:p.stat().st_mtime,reverse=True)
    matches = []
    for old in history[:10]:
        if old.parent == job:
            continue
        other = read_json(old.parent/"02_script.json")
        ratio = SequenceMatcher(None,text(spec),text(other)).ratio()
        if ratio >= .80 or text(spec).split()[:6] == text(other).split()[:6]:
            matches.append(old.parent.name)
    file = job/"out/final.mp4"
    streams = probe(file)["streams"]
    video = next(s for s in streams if s["codec_type"]=="video")
    audio = next(s for s in streams if s["codec_type"]=="audio")
    length = spec["beats"][-1]["end_s"]
    levels = loudness(file)
    words = read_json(job/"assets/audio/words.json")
    tests = dict(geometry=(video["width"],video["height"])==(1080,1920),
                 codecs=(video["codec_name"],video["pix_fmt"],audio["codec_name"])==("h264","yuv420p","aac"),
                 duration=int(video["nb_frames"])==length*30 and video["r_frame_rate"]=="30/1"
                          and abs(float(audio["duration"])-length)<.1,
                 audio=-16<=float(levels["input_i"])<=-12 and float(levels["input_tp"])<0,
                 transcript=[w["word"] for w in words]==[x for b in spec["beats"] for x in b["line"].split()],
                 originality=not matches)
    tests.update(post.checks(job,spec))
    if spec.get("niche")=="free-checking":
        from .checking.pipeline import checks
        tests.update(checks(job,spec,words))
    if spec.get("presenter"):
        presenter = read_json(job/"assets/audio/presenter.json")
        tests["presenter"] = (presenter["qa"]["pass"] and presenter["qa"]["words"] == len(words)
                              and presenter["qa"]["frames"] == int(video["nb_frames"])
                              and len(presenter["tracks"]) == len(spec["beats"]))
    report = dict(seconds=length, frames=video["nb_frames"],lufs=levels["input_i"],peak=levels["input_tp"],
                  sha256=digest(file),tests=tests)
    save(job/"05_render_report.json",report)
    checklist = ["View the encoded cut with sound. Check timing, overlays, action, hook and payoff.",
                 "Review thumbnail.jpg and the title, description and tags in publishing.md.",
                 "Confirm originality, ad suitability, claims, script, metadata, voice and asset rights.",
                 "Verify disclosure and audience settings before any delivery."]
    qa = dict(**report,similar=matches,technical="pass" if all(tests.values()) else "fail",
              verdict="needs_human" if all(tests.values()) else "fail", review=checklist)
    if spec.get("niche")=="free-checking":
        from .checking.pipeline import write_qa
        write_qa(job,qa)
    save(job/"06_qa_report.json",qa)
    (job/"06_qa_report.md").write_text("# "+qa["verdict"]+"\n\n"+"\n".join(
        [f"- {k} = {v}" for k,v in tests.items()]+["- "+x for x in checklist]),encoding="utf-8")
    if not all(tests.values()):
        raise ValueError("QA failed. See 06_qa_report.json.")
    return qa


def preview(job, confirmation=None, retry=False):
    environment()
    with lock(job):
        verify_inputs(job)
        state = read_json(job/"state.json")
        if state["status"] in ("needs_human","reviewed","uploading","processing","scheduled","published","restricted","failed"):
            verify_outputs(job)
            return state
        if any((job/f).exists() for f in ("approval.json","upload.json","07_publish_receipt.json")):
            raise ValueError("Cannot edit an approved or submitted job.")
        for name,sha in state.get("artifacts",{}).items():
            if digest(job/name)!=sha:
                raise ValueError(f"Intermediate material changed: {name}. Create a new revision.")
        spec,config = read_json(job/"02_script.json"),read_json(job/"config.json")
        validate(spec,config)
        def checkpoint(stage,status):
            state.update(stage=stage,status=status,updated_at=now())
            save(job/"state.json",state)
        if config["voice"]=="elevenlabs" and not confirmation and not (job/"04_audio_manifest.json").exists():
            checkpoint("voice","quote_required")
            return state
        for stage in ("visual","voice","render","qa"):
            if stage in state.get("done",[]):
                continue
            attempts = state["attempts"].get(stage,0)
            if attempts>=2 and not retry:
                raise ValueError(f"Inspect {stage} before an explicit retry.")
            state["attempts"][stage] = attempts+1
            checkpoint(stage,"running")
            try:
                is_duel = spec["beats"][0]["action"] == "duel"
                street = spec["beats"][0]["action"] in ("street01","street02")
                checking = spec.get("niche")=="free-checking"
                if stage=="visual" and checking:
                    from .checking.pipeline import visuals
                    artifacts = visuals(job,spec,config)
                elif stage=="visual" and street:
                    from .street.pipeline import visuals
                    artifacts = visuals(job,spec)
                elif stage=="visual" and is_duel:
                    from .duel.pipeline import visuals
                    artifacts = visuals(job,spec)
                elif stage=="visual":
                    phone = spec.get("niche")=="lifestyle"
                    speed = spec.get("niche")=="football-speed"
                    figure = spec.get("niche")=="stickman" or speed
                    scene = {"lifestyle":"lifestyle.js", "prime-debate":"prime.js",
                             "football-speed":"football-speed.js",
                             "stickman":"stickman.js"}.get(spec.get("niche"),"arena.js")
                    sources = [scene,"render.mjs","composition.jsx"]
                    pitch = speed and spec["beats"][0]["action"]=="kickoff"
                    tunnel = speed and spec["beats"][0]["action"] in ("tunnel","ronaldo")
                    if tunnel:
                        sources.append("football-tunnel.js")
                    if pitch:
                        sources.append("football-play.js")
                    if figure:
                        sources.append(os.path.relpath(stickman.RIG,HERE).replace(os.sep,"/"))
                    save(job/"03_visual_manifest.json",dict(style="Illustrated footballers in the tunnel and stadium" if tunnel else "Stickman football on a sunset pitch" if pitch else config["brand_style"], beats=spec["beats"],
                         styleIds=spec["styleIds"],engine="Remotion + Canvas 2D + FFmpeg" if phone or figure else "Remotion + Three.js + FFmpeg",
                         presenter=spec.get("presenter"), timeline=digest(Path(talking_explainer.__file__)) if spec.get("presenter") else None,
                         origin="Adapted from user-supplied number seven artwork. Original supporting cast and environments. Windows Impact and Georgia." if tunnel else
                            "Original footballers, ball and park. Windows Impact." if pitch else
                            "Original coach, ball and tactical diagrams. Windows Impact and Arial." if speed else
                            "Original procedural stick figure and park, Windows Impact" if figure else
                            "Original animated objects and Windows fonts" if phone else
                            "User-supplied photo references, procedural Three.js caricatures and Windows Impact" if scene=="prime.js" else
                            "Original procedural Three.js geometry, Windows Impact and Arial fonts",
                         renderer={f:digest(HERE/f) for f in sources}))
                    artifacts = [job/"03_visual_manifest.json"]
                elif stage=="voice":
                    if spec.get("presenter") and read_json(job/"03_visual_manifest.json")["timeline"] != digest(Path(talking_explainer.__file__)):
                        raise ValueError("Presenter engine changed. Use a new revision.")
                    voice_engine = synthesize
                    if checking:
                        from .checking.audio import synthesize as voice_engine
                    elif street:
                        from .street.audio import synthesize as voice_engine
                    elif is_duel:
                        from .duel.mix import synthesize as voice_engine
                    data = voice_engine(job,config,spec["beats"],confirmation, presenter=spec.get("presenter"))
                    save(job/"04_audio_manifest.json",data)
                    artifacts = [job/"04_audio_manifest.json",job/"out/captions.srt",*job.glob("assets/audio/*")]
                elif stage=="render":
                    for file,sha in read_json(job/"03_visual_manifest.json")["renderer"].items():
                        if digest(HERE/file)!=sha:
                            raise ValueError("Renderer changed during production. Make a new revision.")
                    if checking:
                        run(["node",HERE/"checking/render.mjs",job,"render"])
                    else:
                        run(["node",HERE/"street/render.mjs",job,"render"] if street else ["node",HERE/"duel/render.mjs",job,"render"] if is_duel else ["node",HERE/"render.mjs",job])
                    (job/"out/encoding.mp4").replace(job/"out/final.mp4")
                    artifacts = list(job.glob("assets/visual/*"))
                    if not (street or is_duel or checking):
                        artifacts.append(job/"out/cover.png")
                else:
                    if is_duel and any(s.get("pix_fmt") == "yuvj420p" for s in probe(job/"out/final.mp4")["streams"]):
                        # Match the factory's standard limited-range H.264 delivery.
                        limited = job/"out/limited.mp4"
                        run([binary("ffmpeg"),"-v","error","-y","-i",job/"out/final.mp4",
                             "-vf","scale=in_range=full:out_range=tv,format=yuv420p","-color_range","tv",
                             "-c:v","libx264","-crf","15","-threads","4","-preset","veryfast",
                             "-c:a","copy","-movflags","+faststart",limited])
                        limited.replace(job/"out/final.mp4")
                    finish_audio(job)
                    post.generate(job,spec)
                    if spec.get("niche")=="football-speed":
                        from .football_speed import script_table
                        (job/"out/script.md").write_text(script_table(spec),encoding="utf8")
                    state["sha256"] = review(job)["sha256"]
                    paths = [*job.glob("0[3456]*"),*job.glob("assets/*/*"),*job.glob("out/*")]
                    save(job/"outputs.json",{p.relative_to(job).as_posix():digest(p) for p in paths})
                    artifacts = []
                state.setdefault("artifacts",{}).update({p.relative_to(job).as_posix():digest(p) for p in artifacts})
            except Exception:
                if (job/"voice-spend.json").exists():
                    state["cost_usd"] = read_json(job/"voice-spend.json")["authorized_usd"]
                checkpoint(stage,"blocked")
                raise
            if (job/"voice-spend.json").exists():
                state["cost_usd"] = read_json(job/"voice-spend.json")["authorized_usd"]
            state.setdefault("done",[]).append(stage)
            checkpoint(stage,"private")
        checkpoint("review","needs_human")
        return state


def verify_outputs(job):
    verify_inputs(job)
    outputs = read_json(job/"outputs.json")
    if not {"out/final.mp4","06_qa_report.json"} <= outputs.keys():
        raise ValueError("Missing media or review hashes.")
    for path,sha in outputs.items():
        if not (job/path).resolve().is_relative_to(job.resolve()):
            raise ValueError("Review files must stay inside this run.")
        if digest(job/path)!=sha:
            raise ValueError(f"Review material changed: {path}. Create a new revision.")
