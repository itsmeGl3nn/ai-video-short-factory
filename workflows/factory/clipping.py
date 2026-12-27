"""Offline campaign review. No uploader, downloader or release token."""
from datetime import datetime, timezone
from fractions import Fraction
import json
from math import isfinite
import re
from urllib.parse import urlsplit

from workflows.core.files import digest, lock, read_json, save
from workflows.core.hand_cut import srt
from workflows.core.media import probe
from . import campaign, pipeline
from .media import key
from .model import inside, require, slug


def web_address(value):
    require(isinstance(value, str) and value.isascii() and not re.search(r"[\s\\\x00-\x1f#]", value),
            "Use an exact HTTPS URL without a fragment")
    parsed = urlsplit(value)
    require(parsed.scheme == "https" and parsed.hostname and not parsed.username
            and not parsed.password and "@" not in parsed.netloc and parsed.port in (443, None),
            "Invalid HTTPS address")
    return value


def intake(folder, url):
    """Only register the exact granted locator. Do not resolve, fetch or follow it."""
    rules, sha = campaign.confirmed(folder)
    value = web_address(url)
    require(any(s.get("url") == value for s in rules["sources"]), "Unauthorized link")
    campaign.eligible(rules, "link_intake")
    receipt = dict(url=value, rules_sha256=sha, status="metadata_only", download_authorized=False)
    with lock(folder):
        save(inside(folder, "link-"+key(receipt)+".json"), receipt)
    return receipt


def evidence(root, name, cut, look_revision=None):
    """Recheck the sealed preview and its linkage to a specific confirmed selection."""
    folder = campaign.directory(root, name)
    rules, sha = campaign.confirmed(folder)
    job = inside(root, "jobs", slug(cut))
    work = campaign.directory(root, cut)
    selection = read_json(inside(work,"selection.json"))
    state = read_json(inside(job,"hand-cut.json"))
    require(state["kind"] == "hand-cut" and state["private"] is True and
            state["stage"] == "private_review", "Only completed private cuts are supported")
    require(selection["campaign"] == name and selection["rules_sha256"] == sha
            and selection["timeline_sha256"] == state["timeline"] == digest(inside(job,"timeline.json")),
            "Cut or campaign changed")
    media = inside(work, slug(state["work"]))
    source, source_sha = campaign.source_grant(rules, read_json(inside(media,"input.json"))["source"])
    rev = slug(state["revision"])
    package = inside(job, "review", rev)
    pipeline.verify(package, rev)
    timeline = read_json(inside(package,"timeline.json"))
    base = read_json(inside(job,"timeline.json"))
    captions = read_json(inside(job,"captions.json"))
    require(key(timeline) == rev and timeline == dict(base,captions=captions)
            and timeline["source_sha256"] == source_sha, "Stale cut or captions")
    if look_revision:
        shared_hash=digest(package/"timeline.json")
        package=inside(job,"review",slug(look_revision))
        pipeline.verify(package,look_revision)
        look=read_json(inside(package,"look.json"))
        require(look["timeline_sha256"]==shared_hash
                and read_json(inside(package,"qa.json"))["timeline_sha256"]==shared_hash,
                "Styled preview has a different timeline")
    video = inside(package,"video.mp4")
    qa = read_json(inside(package,"qa.json"))
    require(qa["decoded"] is True and qa["source_sha256"] == source_sha, "Preview QA missing")
    streams = {s["codec_type"]:s for s in probe(video)["streams"]}
    require("video" in streams and "audio" in streams, "Missing audio or video")
    v = streams["video"]
    rate = Fraction(v["avg_frame_rate"])
    require(rate == timeline["fps"] and int(v["nb_frames"]) == timeline["frames"],
            "Media timing disagrees with the timeline")
    return rules, dict(rules_sha256=sha, clip_sha256=digest(video), source_sha256=source_sha,
                       seconds=float(int(v["nb_frames"])/rate), format=dict(width=v["width"],
                       height=v["height"],fps=float(rate),container=video.suffix[1:]),
                       captions=bool(captions) and srt(captions)==(package/"captions.srt").read_text("utf8"),
                       text=" ".join(c["text"] for c in captions))


def evaluate(rules, facts, platform, review):
    """Unknowns are MANUAL. Negative measurements cannot be overruled by review flags."""
    checks = {}
    def check(name, value):
        checks[name] = "PASS" if value is True else "FAIL" if value is False else "MANUAL"

    check("platform", platform in rules["platforms"])
    check("source", any(src.get("sha256") == facts["source_sha256"] for src in rules["sources"]))
    check("permission", "private_preview" in rules["allowed_uses"])
    check("format", facts["format"] == rules["format"])
    bounds = rules["duration_seconds"]
    check("duration", bounds["min"] <= facts["seconds"] <= bounds["max"])
    if rules["deadline"]:
        check("deadline", datetime.now(timezone.utc) <= campaign.instant(rules["deadline"]))
    bound = (review.get("rules_sha256") == facts["rules_sha256"]
             and review.get("clip_sha256") == facts["clip_sha256"]
             and review.get("platform") == platform and bool(review.get("reviewer")))
    answers = review.get("observed", {}) if bound else {}
    require(isinstance(answers,dict), "Expected review observations")
    def observed(field, expected):
        value = answers.get(field)
        check(field, value is expected if type(value) is bool else None)

    screen = rules["caption_text"]["on_screen"]
    if screen == "required":
        check("timed_captions", facts["captions"])
        observed("captions_visible",True)
    elif screen == "forbidden":
        check("timed_captions_absent", not facts["captions"])
        observed("captions_visible",False)
    if rules["watermark"] != "optional":
        observed("watermark_present",rules["watermark"] == "required")
    for condition in rules["exclusions"]:
        name = "excluded:"+condition
        observed(name,False)
        if condition == "cut_off_sentences" and facts["captions"] and not re.search(
                r"""[.!?]["'”’]?$""",facts["text"].strip().replace("...", "…")):
            check("sentence_ending",False)
    post = review.get("post_copy") if bound else None
    required = [rules["caption_text"]["post_copy"], *rules["hashtags"], *rules["credits"]]
    disclosure = rules["disclosure"]
    if disclosure["placement"] == "on_screen":
        observed("disclosure_visible",True)
    elif disclosure["placement"] == "post":
        required.append(disclosure["wording"])
    if any(required):
        check("post_requirements", all(text in post for text in required) if isinstance(post,str) else None)
    status = "FAIL" if "FAIL" in checks.values() else "MANUAL" if "MANUAL" in checks.values() else "PASS"
    return dict(campaign=rules["campaign_id"], rules_version=rules["version"],
                rules_sha256=facts["rules_sha256"], clip_sha256=facts["clip_sha256"],
                platform=platform, status=status, checks=checks, manual_review=status=="PASS",
                release_authorized=False, evidence_hash=key(review) if bound else None)


def append_log(folder, result, record):
    """Local history only. Store missing outcomes as null, never infer a submission."""
    status = record.get("status","checked")
    require(status in ("checked","manual_review","posted","rejected","metrics"),"Unknown log status")
    require(status=="checked" or result["status"]=="PASS", "Only PASS permits manual submission review")
    date = record.get("date", datetime.now(timezone.utc).isoformat())
    campaign.instant(date)
    link, reason = record.get("post_link"), record.get("rejection_reason")
    if link is not None:
        web_address(link)
    require(status!="posted" or link, "Missing post link")
    require(status!="rejected" or (isinstance(reason,str) and reason.strip()), "Missing rejection reason")
    views, observed_at = record.get("views"), record.get("observed_at")
    require((views is None) == (observed_at is None), "Pair views and observation time")
    if views is not None:
        require(type(views) is int and views>=0, "Invalid view count")
        campaign.instant(observed_at)
    amount, currency = record.get("payout"), record.get("currency")
    require((amount is None) == (currency is None), "Pair payout and currency")
    if amount is not None:
        require(type(amount) in (int,float) and isfinite(amount) and amount>=0
                and re.fullmatch("[A-Z]{3}",currency), "Invalid payout")
    row = dict(result, date=date, log_status=status, post_link=link, rejection_reason=reason,
               views=views, observed_at=observed_at, payout=amount, currency=currency)
    path = inside(folder,"submission-log.jsonl")
    with lock(folder):
        identity = ("campaign","platform","clip_sha256")
        row["duplicate"] = False
        if path.exists():
            with path.open(encoding="utf8") as old:
                for line in old:
                    entry=json.loads(line)
                    if all(row[k]==entry[k] for k in identity):
                        row["duplicate"]=True
                        break
        with path.open("a",encoding="utf8") as log:
            log.write(json.dumps(row,allow_nan=False)+"\n")
    return row


def check(root, name, cut, platform, request, log=False):
    require(platform and cut, "Choose a platform and a cut")
    folder = campaign.directory(root,name)
    rules, facts = evidence(root,name,cut,request.get("look_revision"))
    result = evaluate(rules,facts,platform,request.get("review",{}))
    if not log:
        return result
    require(campaign.confirmed(folder)[1]==result["rules_sha256"],"Rules changed during review")
    return append_log(folder,result,request.get("record",{}))
