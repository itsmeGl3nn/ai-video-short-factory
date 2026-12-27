"""Private styles bound to the bytes of a shared hand-cut timeline."""
from pathlib import Path
import hashlib
import subprocess
import tempfile
import time

from PIL import Image
import numpy as np

from workflows.core import looks, reframe
from workflows.core.files import digest, lock, read_json, save
from workflows.core.hand_cut import FPS, source_file, srt
from workflows.core.hand_cut_media import LOCAL
from workflows.core.media import binary, probe
from . import campaign, pipeline
from .hand_cut import check_video
from .media import key
from .model import inside, require, slug


def cut_files(root, cut):
    job=inside(root,"jobs",slug(cut))
    marker=read_json(inside(job,"hand-cut.json"))
    require(marker["private"] is True and marker["stage"]=="private_review","Private cut required")
    timeline=inside(job,"timeline.json")
    require(digest(timeline)==marker["timeline"],"Source timeline changed")
    base=read_json(timeline)
    package=inside(job,"review",slug(marker["revision"]))
    pipeline.verify(package,marker["revision"])
    sealed=inside(package,"timeline.json")
    t=read_json(sealed)
    require(t==dict(base,captions=read_json(inside(job,"captions.json"))),"Preview caption changes first")
    work=campaign.directory(root,cut)
    media=inside(work,slug(marker["work"]))
    source=source_file(read_json(inside(media,"input.json"))["source"])
    wav=inside(media,"source.wav")
    require(digest(wav)==marker["audio"] and digest(source)==t["source_sha256"],"Media changed")
    if (work/"selection.json").exists():
        selection=read_json(inside(work,"selection.json"))
        rules,sha=campaign.confirmed(campaign.directory(root,selection["campaign"]))
        require(selection["rules_sha256"]==sha and selection["timeline_sha256"]==marker["timeline"],
                "Refresh campaign selection")
        campaign.eligible(rules,"private_preview")
        campaign.source_grant(rules,str(source))
    return job,work,source,wav,t,digest(sealed)


def frames(source,t,gray=False):
    """Stream one shot at a time, retaining decoder and encoder backpressure."""
    video=next(s for s in probe(source)["streams"] if s["codec_type"]=="video")
    w,h=(320,180) if gray else (video["width"],video["height"])
    count=w*h*(1 if gray else 3)
    filters=f"fps={FPS}:start_time=0:round=near"
    if gray:
        filters+=",scale=320:180:flags=area"
    for s in t["shots"]:
        length=s["end"]-s["from"]
        args=[binary("ffmpeg"),"-nostdin","-v","error","-threads","2","-filter_threads","1",
              *LOCAL,"-ss",f"{s['trim']/FPS:.9f}","-i",source,"-an","-vf",filters,
              "-frames:v",str(length),"-pix_fmt","gray" if gray else "rgb24","-f","rawvideo","pipe:1"]
        with subprocess.Popen(args,stdout=subprocess.PIPE) as decoder:
            try:
                for _ in range(length):
                    raw=decoder.stdout.read(count)
                    require(len(raw)==count,"Incomplete source frame")
                    yield np.frombuffer(raw,np.uint8).reshape(h,w) if gray else Image.frombytes("RGB",(w,h),raw)
                require(decoder.wait()==0,"Source decode failed")
            finally:
                if decoder.poll() is None:
                    decoder.terminate()


def setup(root,cut,anchors):
    job,work,source,wav,t,sha=cut_files(root,cut)
    reframe.validate(anchors,t["frames"])
    with lock(job):
        path=reframe.track(frames(source,t,True),anchors,t["frames"])
        require(cut_files(root,cut)[-1]==sha,"Cut changed during tracking")
        tracking=dict(timeline_sha256=sha,reference=anchors,frames=path)
        folder=inside(job,"looks",sha)
        if not folder.exists():
            folder.parent.mkdir(exist_ok=True)
            with tempfile.TemporaryDirectory(dir=work) as tmp:
                stage=Path(tmp)/"looks"
                stage.mkdir()
                save(stage/"tracking.json",tracking)
                for look in looks.definitions(sha,digest(stage/"tracking.json"),t["captions"]):
                    save(stage/(look["style"]+".json"),look)
                stage.rename(folder)
        require(read_json(inside(folder,"tracking.json"))==tracking,"A different track is already saved")
        return dict(looks=list(looks.STYLES),folder=str(folder),timeline_sha256=sha,
                    frames=len(path),weak_matches=sum(p["score"]<.50 for p in path))


def load_looks(job,sha):
    folder=inside(job,"looks",sha)
    tracking=inside(folder,"tracking.json")
    data=read_json(tracking)
    require(data["timeline_sha256"]==sha,"Stale tracking")
    styles=[]
    for name in looks.STYLES:
        spec=read_json(inside(folder,name+".json"))
        require(spec["style"]==name and spec["version"]==1 and spec["timeline_sha256"]==sha
                and spec["track_sha256"]==digest(tracking),"Look belongs to a different cut or track")
        if name==looks.STYLES[2]:
            require([c["id"] for c in spec["cursors"]]==list(range(1,6)),"Expected five AI pointers")
        styles.append(spec)
    return data,styles


def cues(t):
    rows=iter(t["captions"])
    current=next(rows,None)
    for i in range(t["frames"]):
        while current and i>=current["end"]:
            current=next(rows,None)
        yield current if current and current["from"]<=i else None


def inspect_looks(root,cut,labels):
    """Check all frames in memory. No parallel encoders, platform copies or extra videos."""
    job,work,source,wav,t,sha=cut_files(root,cut)
    data,styles=load_looks(job,sha)
    require(len(data["frames"])==t["frames"],"Short tracking data")
    score=reframe.coverage(data["frames"],labels)
    signatures=[hashlib.sha256() for _ in styles]
    different=0
    sample=[(c["from"]+c["end"])//2 for c in t["captions"]]
    # Show changes of speaker, including wide shots, even when cues are unevenly spaced.
    groups={}
    for n in sample:
        groups.setdefault(data["frames"][n]["anchor"],[]).append(n)
    selected=[frames_in_shot[len(frames_in_shot)//2] for frames_in_shot in groups.values()][:6]
    sheet=Image.new("RGB",(270*len(selected),480*3))
    for i,(im,pos,row) in enumerate(zip(frames(source,t),data["frames"],cues(t),strict=True)):
        base,mask=looks.picture(im,data["reference"],pos,(270,480))
        pixels=[]
        for j,style in enumerate(styles):
            out=looks.composite(base,mask,style,row,i,t["frames"])
            frame_hash=hashlib.sha256(out.tobytes()).digest()
            signatures[j].update(frame_hash)
            pixels.append(frame_hash)
            if i in selected:
                sheet.paste(out,(selected.index(i)*270,j*480))
        different+=int(len(set(pixels))==len(styles))
    require(cut_files(root,cut)[-1]==sha and load_looks(job,sha)==(data,styles),"Changed look inputs")
    report=dict(timeline_sha256=sha,frames=t["frames"],face=score,distinct_frames=different,
                styles=[dict(style=s["style"],timeline_sha256=s["timeline_sha256"],
                             signature=h.hexdigest()) for s,h in zip(styles,signatures)])
    require(different>0 and len(set(h.hexdigest() for h in signatures))==3,"Looks did not change the image")
    name="look-check-"+key(report)[:16]
    sheet.save(work/(name+".jpg"),quality=94)
    save(work/(name+".json"),report)
    return dict(report,evidence=str(work/(name+".json")),contact_sheet=str(work/(name+".jpg")))


def encode(source,wav,t,data,style,path):
    cmd=[binary("ffmpeg"),"-nostdin","-n","-v","error","-filter_threads","1",
         "-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r",str(FPS),"-i","pipe:0",
         "-i",wav,"-map","0:v","-map","1:a","-c:v","libx264","-preset","veryfast",
         "-crf","17","-threads","4","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k",
         "-map_metadata","-1","-movflags","+faststart",path]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as encoder:
        for i,(im,pos,row) in enumerate(zip(frames(source,t),data["frames"],cues(t),strict=True)):
            base,mask=looks.picture(im,data["reference"],pos,(1080,1920))
            frame=looks.composite(base,mask,style,row,i,t["frames"])
            encoder.stdin.write(frame.tobytes())
        encoder.stdin.close()
        require(encoder.wait()==0,"Private look encoder failed")


def preview(root,cut,name):
    start=time.monotonic()
    job,work,source,wav,t,sha=cut_files(root,cut)
    data,styles=load_looks(job,sha)
    require(name in looks.STYLES,"Unknown named look")
    style=styles[looks.STYLES.index(name)]
    rev=key(dict(look=style,compositor=digest(Path(looks.__file__)),renderer=digest(Path(__file__))))
    dest=inside(job,"review",rev)
    with lock(job):
        if not dest.exists():
            with tempfile.TemporaryDirectory(dir=work) as tmp:
                package=Path(tmp)/"package"
                package.mkdir()
                movie=package/"video.mp4"
                encode(source,wav,t,data,style,movie)
                qa=check_video(movie,t)
                require(cut_files(root,cut)[-1]==sha and load_looks(job,sha)==(data,styles),
                        "Source or look changed during encoding")
                qa.update(draft=True,style=name,timeline_sha256=sha,source_sha256=t["source_sha256"],
                          crop="tracked",seconds_elapsed=round(time.monotonic()-start,2))
                save(package/"qa.json",qa)
                save(package/"look.json",style)
                (package/"captions.srt").write_text(srt(t["captions"]),encoding="utf8")
                save(package/"manifest.json",dict(revision=rev,draft=True,target="private",
                                                  files=pipeline.files(package)))
                package.rename(dest)
        pipeline.verify(dest,rev)
    return dict(revision=rev,video=str(dest/"video.mp4"),qa=read_json(dest/"qa.json"))
