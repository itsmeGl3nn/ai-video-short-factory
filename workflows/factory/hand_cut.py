"""Private hand-cut preparation and preview. No release or final-export path."""
from fractions import Fraction
from pathlib import Path
import tempfile
import shutil
from uuid import uuid4

from workflows.core.files import digest, lock, read_json, save
from workflows.core.hand_cut import FPS, build_timeline, corrected, cues, source_file, srt
from workflows.core.hand_cut_media import duration, encode, transcribe, trim_audio
from workflows.core.media import probe
from .media import inspect, key
from .model import inside, require, slug
from .pipeline import files, verify


def prepare(root, name, spec):
    job = inside(root, "jobs", slug(name))
    require(not job.exists(), "Use a fresh ID. Existing jobs are read-only to cut-prepare")
    require(isinstance(spec, dict) and set(spec) == {"source", "ranges", "crop"},
            "Supply source, ranges and crop in the input JSON")
    source = source_file(spec["source"])
    fingerprint = digest(source)
    t = build_timeline(spec["ranges"], spec["crop"], duration(source))
    t["source_sha256"] = fingerprint
    work = inside(root, ".factory", "work", name, "hand-cut")
    if work.exists():
        # A failed preparation has no job yet. Retain the previous attempt for diagnosis.
        work = inside(root, ".factory", "work", name, "hand-cut-"+uuid4().hex)
    work.mkdir(parents=True, exist_ok=False)
    save(work/"input.json", dict(spec, source=str(source)))
    save(work/"timeline.json", t)
    wav = work/"source.wav"
    trim_audio(source, t, wav)
    words = transcribe(wav, t)
    save(work/"words.json", words)
    rows = cues(t, words)
    require(rows, "No local English word timings. Check speech and the chosen ranges")
    t["captions"] = rows
    require(digest(source) == fingerprint, "Source changed during transcription")
    stage = work/"prepared"
    stage.mkdir()
    save(stage/"timeline.json", t)
    save(stage/"captions.json", rows)
    save(stage/"hand-cut.json", dict(kind="hand-cut", private=True, stage="correct_captions", work=work.name,
                                     timeline=digest(stage/"timeline.json"), audio=digest(wav)))
    job.parent.mkdir(parents=True, exist_ok=True)
    stage.rename(job)
    return dict(stage="correct_captions", frames=t["frames"], seconds=t["frames"]/FPS,
                cues=len(rows), edit=str(job/"captions.json"), timeline=str(job/"timeline.json"))


def check_video(file, t):
    report = inspect(file, t["width"], t["height"], t["frames"], FPS)
    streams = {s["codec_type"]: s for s in probe(file)["streams"]}
    v, a = streams["video"], streams["audio"]
    require(Fraction(v["avg_frame_rate"]) == FPS and v["codec_name"] == "h264"
            and a["codec_name"] == "aac", "Unexpected video rate or codecs")
    offsets = [abs(float(s["start_time"])) for s in (v, a)]
    durations = [float(s["duration"]) for s in (v, a)]
    skew = max(*offsets, abs(durations[0]-durations[1]),
               *(abs(d-t["frames"]/FPS) for d in durations))
    require(skew <= 1/FPS, "Stream timing differs by more than one frame")
    return dict(report, fps=FPS, stream_timing_error_seconds=skew,
                audio_seconds=durations[1], crop=t["crop"], captions=len(t["captions"]))


def preview(root, name):
    job = inside(root, "jobs", slug(name))
    state = inside(job, "hand-cut.json")
    # Check the marker before creating a lock in any existing directory.
    require(state.is_file() and read_json(state).get("kind") == "hand-cut",
            "Use a private job created by cut-prepare")
    with lock(job):
        meta = read_json(state)
        work = inside(root, ".factory", "work", name, slug(meta.get("work", "hand-cut")))
        timeline = inside(job, "timeline.json")
        require(digest(timeline) == meta["timeline"], "Timeline changed. Prepare a new job")
        t = read_json(timeline)
        source = source_file(read_json(inside(work, "input.json"))["source"])
        require(digest(source) == t["source_sha256"], "Source changed. Prepare a new job")
        wav = inside(work, "source.wav")
        require(digest(wav) == meta["audio"], "Trimmed audio changed. Prepare a new job")
        original = t["captions"]
        rows = corrected(original, read_json(inside(job, "captions.json")))
        t["captions"] = rows
        revision = key(t)
        dest = inside(job, "review", revision)
        if not dest.exists():
            with tempfile.TemporaryDirectory(dir=work) as scratch:
                scratch = Path(scratch)
                encode(source, t, wav, rows, scratch)
                qa = check_video(scratch/"video.mp4", t)
                require(digest(source) == t["source_sha256"], "Source changed during preview")
                require(digest(wav) == meta["audio"], "Audio changed during preview")
                qa.update(source_sha256=t["source_sha256"], draft=True,
                          corrections=sum(x != y for x, y in zip(original, rows)))
                package = scratch/"package"
                package.mkdir()
                shutil.move(scratch/"video.mp4", package/"video.mp4")
                (package/"captions.srt").write_text(srt(rows), encoding="utf8")
                save(package/"timeline.json", t)
                save(package/"qa.json", qa)
                save(package/"manifest.json", dict(revision=revision, draft=True,
                                                    target="private", files=files(package)))
                dest.parent.mkdir(exist_ok=True)
                package.rename(dest)
        verify(dest, revision)
        save(state, dict(meta, stage="private_review", revision=revision))
        return dict(stage="private_review", video=str(dest/"video.mp4"),
                    subtitles=str(dest/"captions.srt"), qa=str(dest/"qa.json"))
