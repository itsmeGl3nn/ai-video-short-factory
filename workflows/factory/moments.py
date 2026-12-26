"""Offline sentence-window planner. Never retrieves links or publishes."""
from pathlib import Path
import re
import tempfile

from workflows.core.files import digest, read_json, save
from workflows.core.hand_cut import FPS, build_timeline
from workflows.core.hand_cut_media import duration, transcribe, trim_audio
from workflows.core.media import stamp
from . import campaign, hand_cut
from .media import key
from .model import inside, require, slug


def transcript(folder, source, sha):
    path = folder/"transcript.json"
    if not path.exists():
        seconds = duration(source)
        full = build_timeline([[0, seconds]], "center", seconds)
        with tempfile.TemporaryDirectory(dir=folder) as scratch:
            wav = Path(scratch)/"source.wav"
            trim_audio(source, full, wav)
            words = transcribe(wav, full)[0]
        require(digest(source) == sha, "Source changed during analysis")
        save(path, dict(source_sha256=sha, seconds=seconds, words=words))
    data = read_json(path)
    require(data["source_sha256"] == sha, "Transcript belongs to another source")
    return data


def sentences(words, seconds):
    group = []
    previous = 0
    for w in words:
        start, end = w["start"], w["end"]
        require(0 <= previous <= start <= end <= seconds + .1, "Invalid transcript timing")
        previous = start
        group.append(w)
        if re.search(r"""[.?!]["'”’]?$""", w["word"].strip()):
            yield group
            group = []
    # Never offer a trailing fragment.


def rank(data, rules, k=3, lead_frames=4, tail_frames=13):
    groups = list(sentences(data["words"], data["seconds"]))
    completed = sum(map(len, groups))
    last_boundary = (data["words"][completed]["start"]
                     if completed < len(data["words"]) else data["seconds"])
    bounds = rules["duration_seconds"]
    pool = []
    guard = "confidential_details" in rules["exclusions"]
    for i, first in enumerate(groups):
        previous = groups[i-1][-1]["end"] if i else 0
        start = max(round(first[0]["start"]*FPS)-lead_frames, round(previous*FPS))
        words = []
        for j in range(i, len(groups)):
            words.extend(groups[j])
            last = words[-1]["end"]
            nxt = groups[j+1][0]["start"] if j+1 < len(groups) else last_boundary
            end = min(round(last*FPS)+tail_frames, int(nxt*FPS), int(data["seconds"]*FPS))
            seconds = (end-start)/FPS
            if seconds > bounds["max"]:
                break
            if seconds < bounds["min"]:
                continue
            text = " ".join(w["word"].strip() for w in words)
            if guard and re.search(r"@|\b(?:password|api key|secret|confidential|private key)\b", text, re.I):
                continue
            gaps = [max(0, b["start"]-a["end"]) for a,b in zip(words,words[1:])]
            if max(gaps, default=0) > 10:
                continue
            quiet = sum(max(0, g-.6) for g in gaps)
            count = j-i+1
            hook = any(c in text for c in "?!")
            score = (min(3, len(words)/seconds) + .15*min(6, count)
                     + .4*hook - 3*quiet/seconds - .25*(seconds-bounds["min"])/bounds["max"])
            reasons = [f"{count} complete sentence(s)", f"{len(words)} spoken words in {seconds:.1f}s",
                       "Question or emphasis" if hook else "Statement with a sentence ending",
                       f"Longest speech gap {max(gaps,default=0):.1f}s"]
            pool.append(dict(start_frame=start, end_frame=end, start=stamp(start/FPS),
                             end=stamp(end/FPS), text=text, reasons=reasons, score=round(score, 5)))
    # Prefer distinct sections to three near-identical variants of the same exchange.
    pool.sort(key=lambda p: (-p["score"], p["start_frame"]))
    result = []
    for limit in (0, .5, .85, 1):
        for p in pool:
            if len(result) >= k:
                return result
            a,b = p["start_frame"],p["end_frame"]
            if not any((a,b) == (q["start_frame"],q["end_frame"]) or
                       min(b,q["end_frame"])-max(a,q["start_frame"]) >
                       limit*min(b-a,q["end_frame"]-q["start_frame"]) for q in result):
                result.append(dict(p, id=len(result)+1))
    return result


def plan(root, name, value, lead_frames=4):
    folder = campaign.directory(root, name)
    r, sha = campaign.confirmed(folder)
    campaign.eligible(r, "local_analysis")
    require(type(lead_frames) is int and 0 <= lead_frames <= FPS, "Invalid lead frames")
    source, fingerprint = campaign.source_grant(r, value)
    data = transcript(folder, source, fingerprint)
    candidates = rank(data, r, lead_frames=lead_frames)
    require(candidates, "No complete moments meet the campaign limits")
    require(campaign.confirmed(folder)[1] == sha, "Rules changed during planning")
    result = dict(rules_sha256=sha, source=str(source), source_sha256=fingerprint,
                  transcript_hash=key(data), candidates=candidates, lead_frames=lead_frames,
                  needs_review=r["exclusions"]+["watermark", "captions"])
    save(folder/"moments.json", result)
    return result


def select(root, name, number, cut, crop):
    folder = campaign.directory(root, name)
    r, sha = campaign.confirmed(folder)
    campaign.eligible(r, "private_preview")
    campaign.eligible(r, "local_analysis")
    saved = read_json(folder/"moments.json")
    require(sha == saved["rules_sha256"], "Plan from different rules")
    source, fingerprint = campaign.source_grant(r, saved["source"])
    data = transcript(folder, source, fingerprint)
    require(key(data) == saved["transcript_hash"] and fingerprint == saved["source_sha256"]
            and rank(data,r,lead_frames=saved["lead_frames"]) == saved["candidates"],
            "Stale or changed plan")
    require(type(number) is int and 1 <= number <= len(saved["candidates"]), "Unknown moment")
    p = saved["candidates"][number-1]
    spec = dict(source=str(source), ranges=[[p["start_frame"]/FPS, p["end_frame"]/FPS]], crop=crop)
    result = hand_cut.prepare(root, slug(cut), spec)
    t = inside(root, "jobs", cut, "timeline.json")
    require(read_json(t)["source_sha256"] == fingerprint, "Source changed during selection")
    save(inside(root, ".factory", "work", cut, "selection.json"),
         dict(campaign=name, rules_sha256=sha, moment=p, timeline_sha256=digest(t)))
    return result
