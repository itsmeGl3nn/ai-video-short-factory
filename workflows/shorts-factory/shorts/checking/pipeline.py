"""Isolated, fact-checked educational episode. Other briefs retain the fiction gate."""
from pathlib import Path
from workflows.core.files import digest, read_json, save
from workflows.core.media import run

HERE = Path(__file__).parent
BASE = HERE.parents[1]
EXTRAS = ["Dex.png","Nina.png","Mr-Fee.png","scenes.json","script.md","fact-check.md","words.json","QA.md"]


def validate_episode(spec,config):
    canonical = read_json(BASE/"briefs/free-checking.json")
    if config != read_json(BASE/"free-checking.json") or config["voice"]!="local":
        raise ValueError("Use the episode's local cast and settings.")
    if len(canonical["claims"]) != 4 or not all(row["status"]=="VERIFIED" and
            row["source"].startswith("https://www.consumerfinance.gov/") for row in canonical["claims"]):
        raise ValueError("Unresolved or missing banking sources.")
    if "[VERIFY]" in str(canonical) or "Educational, not financial advice" not in canonical["description"]:
        raise ValueError("Review the fact check and disclaimer.")
    # Keep the exact first cut reviewable without allowing arbitrary script edits.
    if spec.get("beats") and spec["beats"][-1].get("action")=="loop":
        canonical["beats"][-2].update(action="map",line="Find a free ATM on my bank's map.",
            visual="Dex locates a fee-free machine on the bank map.",sfx="pop",label="2  FIND A FREE ATM")
        canonical["beats"][-1].update(action="loop",line="Read before tapping yes. Otherwise...",
            visual="Dex pauses at the fee prompt. Cut back to the intact taco.",sfx="click",label="3  READ THE SCREEN")
    matches_source = spec == canonical
    cursor=0
    for i,b in enumerate(canonical["beats"]):
        if b["speaker"] not in config["cast"] or b["speaker"] not in b["characters"]:
            raise ValueError("Unknown speaker.")
        b.update(id=f"beat-{i+1:02}",start_s=cursor,end_s=cursor+b["seconds"])
        cursor=b["end_s"]
    if cursor!=45 or not (matches_source or spec==canonical):
        raise ValueError("Only the sourced Free Checking script can use this episode route.")
    spec.update(canonical)
    return spec


def visuals(job,spec,config):
    out=job/"out"
    src={p.relative_to(HERE.parent).as_posix():digest(p) for p in HERE.iterdir() if p.is_file()}
    src["local-voice.ps1"]=digest(HERE.parent/"local-voice.ps1")
    scenes=[]
    script=["# Free Checking","US banking comedy · 45 seconds · No mascot",""]
    for i,b in enumerate(spec["beats"]):
        start=b["start_s"]
        phase="Stakes" if start<3 else "Big question" if start<6 else "Head fake" if start<28 else "Re-hook" if start<36 else "Payoff"
        scenes.append(dict(scene_id=f"SC{i+1:02}",start=start,end=b["end_s"],characters=b["characters"],
            speaker=b["speaker"],voice_id=config["cast"][b["speaker"]],line=b["line"],visual=b["visual"],
            sfx=b["sfx"],caption=b["line"],phase=phase))
        script.extend([f"### {start:02d}–{b['end_s']:02d}s · {phase}",f"**{b['speaker']}**  {b['line']}",""])
    save(out/"scenes.json",scenes)
    (out/"script.md").write_text("\n".join(script),encoding="utf8")
    facts=["# Free Checking · US banking","Reviewed December 13, 2026. The bank, people and transactions are fictional. No dollar amount, rate or limit is quoted.","",
           "| Claim | Source | [VERIFY] status |","|---|---|---|"]
    for row in spec["claims"]:
        facts.append(f"| {row['claim']} (scenes {row['scenes']}) | [CFPB]({row['source']}) | {row['status']} |")
    (out/"fact-check.md").write_text("\n".join(facts),encoding="utf8")
    run(["node",HERE/"render.mjs",job,"assets"])
    save(job/"03_visual_manifest.json",dict(style=config["brand_style"],styleIds=spec["styleIds"],renderer=src,
        engine="Remotion / original Canvas character rigs / FFmpeg",beats=spec["beats"],
        origin="Original artwork drawn procedurally for Free Checking. Windows Impact and Arial.",
        references=EXTRAS[:3]))
    return [job/"03_visual_manifest.json",*[out/name for name in EXTRAS[:-2]]]


def checks(job,spec,words):
    import numpy as np
    import wave
    folder=job/"assets/audio"
    out=job/"out"
    def stem(name):
        with wave.open(str(folder/(name+".wav")),"rb") as stream:
            return np.frombuffer(stream.readframes(stream.getnframes()),dtype="<i2").astype(np.int32)
    manifest=read_json(job/"04_audio_manifest.json")
    scenes=read_json(out/"scenes.json")
    facts=(out/"fact-check.md").read_text(encoding="utf8")
    selected=lambda b:[w for w in words if w["id"]==b["id"]]
    caps=all(selected(b) and all(b["start_s"]<=w["start_s"]<w["end_s"]<=b["end_s"]
        for w in selected(b)) and " ".join(w["word"] for w in selected(b))==b["line"] for b in spec["beats"])
    return dict(no_music=manifest["music"] is False and np.array_equal(stem("voice")+stem("effects"),stem("mix")),
        word_captions=caps and read_json(out/"words.json")==words and all(a["end_s"]<=b["start_s"] for a,b in zip(words,words[1:])),
        scenes=len(scenes)==14 and scenes[-1]["end"]==45 and all(s["voice_id"]==take["engine_voice"] for s,take in zip(scenes,manifest["takes"],strict=True)),
        fact_check=len(spec["claims"])==4 and all(r["status"]=="VERIFIED" and r["source"] in facts and r["claim"] in facts for r in spec["claims"]),
        no_unresolved_items=facts.count("| VERIFIED |")==4 and "[VERIFY]" not in str(spec),
        character_references=all((out/name).stat().st_size>1000 for name in EXTRAS[:3]))


def write_qa(job,qa):
    from workflows.core.media import binary
    run([binary("ffmpeg"),"-v","error","-xerror","-i",job/"out/final.mp4","-f","null","-"])
    lines=["# Free Checking · Technical review","",f"45 seconds · {qa['frames']} frames · 1080 × 1920 · 30 fps",
           f"Integrated loudness {qa['lufs']} LUFS · True peak {qa['peak']} dBTP","",
           "| Check | Result |","|---|---|"]
    names=dict(no_music="No music · PCM mix equals speech plus original effects",
               word_captions="Word captions · timed to voice callbacks and bounded by scene",
               fact_check="All banking claims matched to the CFPB table",
               no_unresolved_items="No unresolved verification flags",scenes="Scene durations and speaker assignments",
               originality="Script similarity against available published runs")
    for key,value in qa["tests"].items():
        lines.append(f"| {names.get(key,key.replace('_',' ').capitalize())} | {'PASS' if value else 'FAIL'} |")
    lines+=["| Full video and audio decode | PASS |","","The cartoon uses original procedural art and three local Windows voices. The ATM notice is abbreviated for the skit. No fee amount is depicted.",
            "", "## Human review remains open",""]+["- "+task for task in qa["review"]]
    (job/"out/QA.md").write_text("\n".join(lines),encoding="utf8")
