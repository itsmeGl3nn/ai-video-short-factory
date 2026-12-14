"""Human-reviewed, channel-bound YouTube scheduling with durable upload reconciliation."""
from datetime import datetime,timedelta,timezone
import json
import os
import re
from urllib.parse import urlencode
from workflows.core.files import digest,lock,read_json,save
from .transport import API,YouTube
from .production import now,verify_outputs,validate,job_path

PHT = timezone(timedelta(hours=8))


class SportsYouTube(YouTube):
    def __init__(self):
        self.token = os.getenv("SHORTS_YOUTUBE_ACCESS_TOKEN")
        if not self.token:
            raise ValueError("Set a channel-authorized SHORTS_YOUTUBE_ACCESS_TOKEN privately.")

    def start(self, metadata, size):
        _,headers,_ = self.request("POST",API+"/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
            {"Content-Type":"application/json","X-Upload-Content-Length":str(size),
             "X-Upload-Content-Type":"video/mp4"},json.dumps(metadata).encode())
        return headers["Location"]

    def status(self,vid):
        query = urlencode(dict(id=vid,part="snippet,status"))
        rows = self.request("GET",API+"/youtube/v3/videos?"+query)[2]["items"]
        if len(rows)!=1:
            raise ValueError("Remote video unavailable. Keep the recorded ID.")
        return rows[0]["snippet"]["channelId"],rows[0]["status"]


def moment(value):
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        raise ValueError("Include the UTC offset, e.g. +08:00.")
    return dt.astimezone(timezone.utc)


def metadata(job,when):
    spec = read_json(job/"02_script.json")
    outputs = read_json(job/"outputs.json") if (job/"outputs.json").exists() else {}
    if "out/post.json" in outputs:
        path = job/"out/post.json"
        if digest(path)!=outputs["out/post.json"]:
            raise ValueError("Post changed after QA. Review a new revision.")
        return dict(snippet=read_json(path)["snippet"],
                    status=dict(privacyStatus="private",publishAt=when,selfDeclaredMadeForKids=spec["made_for_kids"],
                                containsSyntheticMedia=spec["synthetic"]))
    # Legacy plans must reproduce the exact metadata that was reviewed.
    if spec.get("niche")=="free-checking":
        return dict(snippet=dict(title=spec["title"],description=spec["description"],categoryId="27",
                    tags=["FreeChecking","ATMFees","Shorts"],defaultLanguage="en",defaultAudioLanguage="en"),
                    status=dict(privacyStatus="private",publishAt=when,selfDeclaredMadeForKids=spec["made_for_kids"],
                                containsSyntheticMedia=spec["synthetic"]))
    lifestyle = spec.get("niche")=="lifestyle"
    tags = (["AnimatedComedy","Relatable","Shorts"] if lifestyle
            else [spec["sport"].replace("-",""),"SportsComedy","Shorts"])
    return dict(snippet=dict(title=spec["title"],description=spec["description"]+"\n\n"+" ".join("#"+t for t in tags),
                             tags=tags,categoryId="23" if lifestyle else "17",defaultLanguage="en",defaultAudioLanguage="en"),
                status=dict(privacyStatus="private",publishAt=when,selfDeclaredMadeForKids=spec["made_for_kids"],
                            containsSyntheticMedia=spec["synthetic"]))


def checked(job):
    if job != job_path(job.parent.parent, job.name):
        raise ValueError("Expected a dated pipeline run.")
    for name in ("out/final.mp4","02_script.json","06_qa_report.json"):
        if (job/name).resolve() != job.resolve()/name:
            raise ValueError("Redirected delivery input.")
    verify_outputs(job)
    validate(read_json(job/"02_script.json"), read_json(job/"config.json"))
    qa = read_json(job/"06_qa_report.json")
    if qa["technical"]!="pass" or not all(qa["tests"].values()) or qa["sha256"]!=digest(job/"out/final.mp4"):
        raise ValueError("Technical or originality checks failed.")
    return qa


def plan(job, channel, when):
    with lock(job):
        if any((job/f).exists() for f in ("upload.json","07_publish_receipt.json","approval.json")):
            raise ValueError("Existing approval or upload. Do not replace this delivery plan.")
        qa = checked(job)
        dt = moment(when)
        if not re.fullmatch(r"UC[\w-]{22}",channel,re.ASCII) or dt <= datetime.now(timezone.utc):
            raise ValueError("Provide an exact YouTube channel ID and future time.")
        when = dt.isoformat(timespec="seconds").replace("+00:00","Z")
        path = job/"delivery.json"
        save(path,dict(job=job.name,channel=channel,sha256=qa["sha256"],inputs=digest(job/"inputs.json"),
                       outputs=digest(job/"outputs.json"),metadata=metadata(job,when)))
        return dict(plan=read_json(path),plan_sha256=digest(path),time_pht=dt.astimezone(PHT).isoformat())


def authorize(job,channel):
    qa = checked(job)
    plan = read_json(job/"delivery.json")
    human = read_json(job/"approval.json")
    when = plan["metadata"]["status"]["publishAt"]
    if (human.get("approved") is not True or human.get("review")!="pass" or
        not human.get("reviewer","").strip() or human.get("destination")!="youtube-shorts" or
        human.get("video_sha256")!=qa["sha256"] or plan["sha256"]!=qa["sha256"] or
        human.get("plan_sha256")!=digest(job/"delivery.json") or
        not channel or plan["channel"]!=channel or human.get("channel")!=channel or
        plan["job"]!=job.name or plan["metadata"]!=metadata(job,when) or
        plan["inputs"]!=digest(job/"inputs.json") or plan["outputs"]!=digest(job/"outputs.json")):
        raise ValueError("Require human review and approval for this cut, metadata, channel and schedule.")
    approved = moment(human["at"])
    if approved>datetime.now(timezone.utc) or approved>=moment(when):
        raise ValueError("Invalid human review time.")
    return plan


def reserve(job,plan):
    home = job.parent.parent
    day = datetime.now(PHT).date().isoformat()
    release = moment(plan["metadata"]["status"]["publishAt"]).astimezone(PHT).date().isoformat()
    limit = read_json(job/"config.json")["uploads_per_day"]
    with lock(home):
        ledger = home/"quota.json"
        rows = read_json(ledger) if ledger.exists() else {}
        if job.name in rows:
            if rows[job.name]["plan"]!=digest(job/"delivery.json"):
                raise ValueError("Quota record belongs to another plan.")
            return
        if any(sum(row[key]==target for row in rows.values())>=limit
               for key,target in (("insert",day),("release",release))):
            raise ValueError("Sports upload or release limit reached for that PHT day.")
        rows[job.name] = dict(insert=day,release=release,plan=digest(job/"delivery.json"))
        save(ledger,rows)


def publish(job,channel,remote):
    with lock(job):
        plan = authorize(job,channel)
        record = job/"upload.json"
        receipt = job/"07_publish_receipt.json"
        identity = digest(job/"delivery.json")
        if receipt.exists() and not record.exists():
            raise ValueError("Existing receipt. Reconcile the saved video ID, never reinsert.")
        info = read_json(record) if record.exists() else dict(plan=identity)
        if info["plan"]!=identity or remote.channel()!=channel:
            raise ValueError("Connected channel or upload identity changed.")
        state = read_json(job/"state.json")
        file = job/"out/final.mp4"
        when = moment(plan["metadata"]["status"]["publishAt"])
        if not info.get("video_id"):
            if "session" in info:
                offset,vid = remote.progress(info["session"],file.stat().st_size)
            else:
                if info.get("starting"):
                    raise ValueError("Uncertain upload initialization. Reconcile before retry.")
                if when<=datetime.now(timezone.utc):
                    raise ValueError("Schedule expired. Do not start an upload.")
                reserve(job,plan)
                info.update(starting=True)
                save(record,info)
                state.update(stage="delivery",status="uploading",updated_at=now())
                save(job/"state.json",state)
                info.update(session=remote.start(plan["metadata"],file.stat().st_size))
                save(record,info)
                offset,vid = 0,None
            if not vid:
                if when<=datetime.now(timezone.utc):
                    raise ValueError("Schedule expired. Reconcile session before sending more bytes.")
                offset,vid = remote.put(info["session"],file,offset)
            if not vid:
                return dict(status="uploading",offset=offset)
            info = dict(plan=identity,video_id=vid)
            save(record,info)
        vid = info["video_id"]
        owner,status = remote.status(vid)
        if owner!=channel:
            raise ValueError("Remote video owner mismatch.")
        result = dict(**info,channel=channel,metadata=plan["metadata"],checked=now(),insert_calls=1,
                      visibility=status["privacyStatus"],processing=status["uploadStatus"])
        if status["uploadStatus"] in ("failed","deleted","rejected"):
            result.update(status="failed")
        elif status["uploadStatus"]!="processed":
            result.update(status="processing")
        elif status["privacyStatus"]=="public":
            result.update(status="published",url="https://www.youtube.com/shorts/"+vid)
        elif status["privacyStatus"]=="private" and status.get("publishAt") and moment(status["publishAt"])==when:
            result.update(status="scheduled")
        else:
            result.update(status="restricted")
        save(receipt,result)
        state.update(stage="delivery",status=result["status"],updated_at=now())
        save(job/"state.json",state)
        return result
