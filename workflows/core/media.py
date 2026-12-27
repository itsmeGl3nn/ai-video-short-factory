"""Common offline FFmpeg, stream and timestamp helpers."""
import subprocess, json, re
from .runtime_paths import binary


def run(args):
    p=subprocess.run([str(x) for x in args],capture_output=True,text=True,encoding="utf-8",errors="replace")
    if p.returncode: raise RuntimeError((p.stderr or p.stdout)[-1600:])
    return p


def probe(file):
    return json.loads(run([binary("ffprobe"),"-v","error","-show_streams","-show_format","-of","json",file]).stdout)


def stamp(seconds):
    ms=round(seconds*1000)
    return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"


def check_audio(file):
    result=run([binary("ffmpeg"),"-hide_banner","-nostats","-i",file,"-vn","-af","volumedetect","-f","null","-"])
    match=re.search(r"mean_volume:\s*([-\d.]+) dB",result.stderr)
    if not match or float(match[1]) < -45: raise ValueError(f"Inaudible narration in {file.name}")


