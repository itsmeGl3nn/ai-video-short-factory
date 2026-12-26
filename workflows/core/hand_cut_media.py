"""Local media operations for a manual, single-source cut."""
import json
import os
from pathlib import Path
import subprocess
import sys
import wave

import numpy as np

from .files import ROOT
from .hand_cut import FPS, RATE
from .media import binary, run

LOCAL = ["-protocol_whitelist", "file", "-format_whitelist", "mov,matroska,webm"]
FF = ["-nostdin", "-hide_banner", "-v", "error", "-n", "-filter_complex_threads", "2"]


def duration(source):
    result = run([binary("ffprobe"), "-v", "error", *LOCAL, "-show_entries",
                  "stream=codec_type,duration:format=duration", "-of", "json", source])
    data = json.loads(result.stdout)
    streams = data.get("streams", [])
    if not {"video", "audio"} <= {s["codec_type"] for s in streams}:
        raise ValueError("A picture track and source audio are required")
    video = next(s for s in streams if s["codec_type"] == "video")
    return float(video.get("duration") or data["format"]["duration"])


def inputs(source, shots):
    args = []
    for shot in shots:
        # Seek independently so non-contiguous or reordered ranges stay in edit order.
        args.extend([*LOCAL, "-threads", "2", "-ss", f"{shot['trim']/FPS:.9f}",
                     "-t", f"{(shot['end']-shot['from']+2)/FPS:.9f}", "-i", source])
    return args


def trim_audio(source, t, wav):
    filters = []
    for i, a in enumerate(t["audio"]):
        n = (a["end"]-a["from"])*(RATE//FPS)
        filters.append(f"[{i}:a:0]aresample={RATE}:async=1:first_pts=0,"
                       f"atrim=end_sample={n},asetpts=N/SR/TB[a{i}]")
    labels = "".join(f"[a{i}]" for i in range(len(filters)))
    graph = ";".join(filters)+f";{labels}concat=n={len(filters)}:v=0:a=1[out]"
    run([binary("ffmpeg"), *FF, *inputs(source, t["audio"]), "-filter_complex", graph,
         "-map", "[out]", "-ac", "2", "-ar", RATE, "-c:a", "pcm_s16le", wav])
    with wave.open(str(wav), "rb") as stream:
        if stream.getnframes() != t["frames"]*(RATE//FPS):
            raise ValueError("Insufficient audio for the selected ranges")


def transcribe(wav, timeline):
    """Use the installed English model only, with independent word times per shot."""
    home = ROOT/".factory"
    model_dir = home/"models/faster-whisper-base.en"
    if not (model_dir/"model.bin").is_file():
        raise ValueError("Missing local faster-whisper-base.en model")
    os.environ.update(HF_HUB_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1")
    sys.path[:0] = [str(home/"av-compat"), str(home/"python")]
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise RuntimeError("Local Whisper dependencies are unavailable") from exc
    model = WhisperModel(str(model_dir), local_files_only=True, device="cpu",
                         compute_type="int8", cpu_threads=4)
    rows = []
    with wave.open(str(wav), "rb") as stream:
        for shot in timeline["shots"]:
            n = (shot["end"]-shot["from"])*(RATE//FPS)
            pcm = stream.readframes(n)
            mono = subprocess.run([binary("ffmpeg"), "-v", "error", "-f", "s16le",
                                   "-ac", "2", "-ar", str(RATE), "-i", "pipe:0",
                                   "-ac", "1", "-ar", "16000", "-f", "f32le", "pipe:1"],
                                  input=pcm, stdout=subprocess.PIPE, check=True).stdout
            segments, _ = model.transcribe(np.frombuffer(mono, dtype="<f4"), language="en",
                                           beam_size=3, word_timestamps=True, vad_filter=True,
                                           condition_on_previous_text=False)
            rows.append([dict(word=w.word, start=float(w.start), end=float(w.end))
                         for segment in segments for w in segment.words])
    return rows


def subtitle_track(rows, path):
    """Use absolute pixel sizing and a two-line safe area on the 1080x1920 canvas."""
    from PIL import ImageFont
    font = ImageFont.truetype(str(Path(os.environ.get("WINDIR", "C:/Windows"))/"Fonts/arialbd.ttf"), 66)
    track = [
        "[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920",
        "ScaledBorderAndShadow: yes", "WrapStyle: 2", "[V4+ Styles]",
        "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,"
        "Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,"
        "Alignment,MarginL,MarginR,MarginV,Encoding",
        "Style: Caption,Arial,66,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,"
        "-1,0,0,0,100,100,0,0,1,4,2,2,90,90,330,1",
        "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    def at(frame):
        seconds, cs = divmod(frame*100//FPS, 100)
        return f"{seconds//3600}:{seconds//60%60:02}:{seconds%60:02}.{cs:02}"
    for row in rows:
        lines = [""]
        for word in row["text"].split():
            candidate = (lines[-1]+" "+word).strip()
            if font.getlength(candidate) <= 880:
                lines[-1] = candidate
            elif len(lines) == 1 and font.getlength(word) <= 880:
                lines.append(word)
            else:
                raise ValueError(f"Shorten caption {row['id']} to fit two lines")
        text = r"\N".join(lines)
        track.append(f"Dialogue: 0,{at(row['from'])},{at(row['end'])},Caption,,0,0,0,,{text}")
    path.write_text("\n".join(track)+"\n", encoding="utf8")


def encode(source, timeline, wav, rows, folder):
    subtitle_track(rows, folder/"captions.ass")
    filters = []
    for i, shot in enumerate(timeline["shots"]):
        frames = shot["end"]-shot["from"]
        filters.append(f"[{i}:v:0]fps={FPS}:start_time=0:round=near,trim=end_frame={frames},"
                       f"setpts=PTS-STARTPTS[v{i}]")
    n = len(filters)
    labels = "".join(f"[v{i}]" for i in range(n))
    # Crop in display space, including non-square source pixels. No face tracking.
    picture = (f"{labels}concat=n={n}:v=1:a=0,"
               "crop=w='min(iw,ih*9/16/sar)':h='min(ih,iw*sar*16/9)':"
               f"x='(iw-ow)*{timeline['crop']}':y='(ih-oh)/2',"
               "scale=1080:1920:flags=lanczos,setsar=1,format=yuv420p,ass=captions.ass[out]")
    args = [binary("ffmpeg"), *FF, *inputs(source, timeline["shots"]), "-i", wav,
            "-filter_complex", ";".join(filters+[picture]), "-map", "[out]", "-map", f"{n}:a:0",
            "-c:v", "libx264", "-preset", "veryfast", "-threads", "4", "-crf", "17",
            "-r", str(FPS), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
            "-ar", str(RATE), "-map_metadata", "-1", "-map_chapters", "-1",
            "-movflags", "+faststart", "video.mp4"]
    result = subprocess.run([str(a) for a in args], cwd=folder, capture_output=True)
    if result.returncode:
        raise RuntimeError(result.stderr.decode("utf8", errors="replace")[-1200:])
