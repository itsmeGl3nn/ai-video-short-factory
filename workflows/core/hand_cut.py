"""Single-source edit decisions. All destination times are half-open frame ranges."""
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import re

from .media import stamp

FPS = 30
RATE = 48000


def source_file(value):
    if not isinstance(value, str) or value.startswith(("//", "\\\\")):
        raise ValueError("Supply one absolute local media path")
    p = Path(value)
    if not p.is_absolute() or p.suffix.lower() not in {".mp4", ".mov", ".m4v", ".mkv", ".webm"}:
        raise ValueError("Expected a local MP4, MOV, M4V, MKV or WebM file")
    if not p.is_file() or str(p.resolve()).startswith(("//", "\\\\")):
        raise ValueError("Source file not found locally")
    return p.resolve()


def seconds(value):
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        n = Decimal(str(value))
        if n.is_finite() and n >= 0:
            return n
    if isinstance(value, str):
        m = re.fullmatch(r"(\d+):([0-5]\d):([0-5]\d(?:\.\d+)?)", value)
        if m:
            h, minute, sec = m.groups()
            return Decimal(h)*3600 + Decimal(minute)*60 + Decimal(sec)
    raise ValueError("Use nonnegative seconds or HH:MM:SS.sss")


def build_timeline(ranges, crop, duration):
    if isinstance(crop, str):
        crop = {"left": 0, "center": 0.5, "right": 1}.get(crop)
    if type(crop) not in (int, float) or not 0 <= crop <= 1:
        raise ValueError("Set a fixed crop: left, center, right or a fraction from 0 to 1")
    if not isinstance(ranges, list) or not ranges:
        raise ValueError("Supply at least one [start, end] range")
    shots, audio = [], []
    cursor = 0
    for i, pair in enumerate(ranges, 1):
        if not isinstance(pair, list) or len(pair) != 2:
            raise ValueError(f"Expected [start, end] in range {i}")
        start, end = map(seconds, pair)
        if not start < end <= Decimal(str(duration)):
            raise ValueError(f"Range {i} reversed or beyond the source ({duration}s)")
        first, last = (int((t*FPS).to_integral_value(rounding=ROUND_HALF_UP)) for t in (start, end))
        if last <= first:
            raise ValueError(f"Range {i} has no frames at {FPS} fps")
        span = {"id": i, "trim": first, "from": cursor, "end": cursor+last-first}
        shots.append(span)
        audio.append(dict(span, group="source"))
        cursor = span["end"]
    return dict(version=1, fps=FPS, frames=cursor, crop=crop, width=1080, height=1920,
                shots=shots, audio=audio)


def cues(timeline, transcripts):
    """Whisper times are relative to each kept shot. Never bridge a removed interval."""
    rows = []
    for shot, words in zip(timeline["shots"], transcripts, strict=True):
        origin, stop = shot["from"], shot["end"]
        group = []
        for w in words:
            text = w["word"].strip()
            if not text:
                continue
            start = max(origin, origin+round(w["start"]*FPS))
            end = min(stop, max(start+1, origin+round(w["end"]*FPS)))
            if start >= stop:
                continue
            if group and (len(group[-1]["text"])+len(text) < 32
                          and start-group[-1]["end"] <= 12
                          and end-group[-1]["from"] <= 90
                          and group[-1]["text"][-1] not in ".?!"):
                group[-1]["text"] += ("" if text[0] in ",.?!:;" else " ") + text
                group[-1]["end"] = max(group[-1]["end"], end)
            else:
                if group:
                    start = max(start, group[-1]["end"])
                if start >= stop:
                    continue
                group.append({"from": start, "end": max(start+1, end), "text": text})
        for row, following in zip(group, group[1:]+[{"from": stop}]):
            row["end"] = min(following["from"], max(row["end"], row["from"]+12))
            rows.append(dict(row, id=len(rows)+1))
    return rows


def corrected(original, edited):
    if not isinstance(edited, list) or len(edited) != len(original):
        raise ValueError("Keep all caption rows and edit their text only")
    result = []
    for base, row in zip(original, edited):
        if not isinstance(row, dict) or set(row) != set(base) or any(
                row[k] != base[k] for k in ("id", "from", "end")):
            raise ValueError("Keep caption IDs, timing and order unchanged")
        text = row["text"]
        if not isinstance(text, str) or not text.strip() or re.search(r"[\\{}<>\x00-\x1f]", text):
            raise ValueError(f"Use one plain-text line for caption {base['id']}")
        result.append(dict(base, text=text.strip()))
    return result


def srt(rows):
    return "".join(f"{r['id']}\n{stamp(r['from']/FPS)} --> {stamp(r['end']/FPS)}\n"
                   f"{r['text']}\n\n" for r in rows)
