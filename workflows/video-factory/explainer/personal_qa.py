"""Compare encoded audio and subtitle cues against each supplied recording."""
import re
import subprocess
import numpy as np
from . import media
from .reels import read_json, save


def pcm(path):
    data=subprocess.check_output([media.binary("ffmpeg"),"-v","error","-i",str(path),
        "-vn","-ar","8000","-ac","1","-f","s16le","-"])
    return np.frombuffer(data,dtype="<i2").astype("float64")/32768


def seconds(ts):
    h,m,s,ms=map(int,re.split("[:,]",ts))
    return 3600*h+60*m+s+ms/1000


def check(rev):
    brief=read_json(rev/"brief.json")
    blocks=(rev/"captions.srt").read_text(encoding="utf8").strip().split("\n\n")
    if len(blocks)!=len(brief["scenes"]): raise ValueError("Caption count differs from script.")
    tracks={k:pcm(rev/v) for k,v in [("vertical","video.mp4"),("wide","widescreen.mp4")]}
    report=[]
    last=0
    for i,(s,block) in enumerate(zip(brief["scenes"],blocks),1):
        n,timing,caption=block.split("\n",2)
        start,end=map(seconds,timing.split(" --> "))
        if int(n)!=i or start<last or end<=start or caption!=s["text"]:
            raise ValueError("Caption order, text or interval differs from the scene sheet.")
        source=pcm(rev/s["audio"])
        if abs(len(source)/8000-(end-start))>.012: raise ValueError("Caption duration differs from recording.")
        correlations={}
        for layout,track in tracks.items():
            lo=round(start*8000)
            segment=track[lo:lo+len(source)]
            if start-last>.15:
                gap=track[round(last*8000)+320:lo-320]
                if len(gap) and np.sqrt(np.mean(gap**2))>.005:
                    raise ValueError("Unexpected sound in the pause before "+s["id"])
            # SRT rounds to milliseconds. Check the AAC track within that tolerance.
            a=source[16:-16:4]
            scores=[]
            for shift in range(-8,9):
                b=segment[16+shift:len(source)-16+shift:4]
                if len(a)==len(b) and len(a):
                    scores.append(float(np.sum(a*b)/(np.sqrt(np.sum(a*a)*np.sum(b*b))+1e-12)))
            if not scores or max(scores)<.90: raise ValueError("Encoded voice does not match cue "+s["id"])
            correlations[layout]=round(max(scores),4)
        report.append(dict(scene=s["id"],start=start,end=end,correlation=correlations))
        last=end
    save(rev/"sync-check.json",dict(cues=report,layouts=list(tracks),sampleRate=8000))
