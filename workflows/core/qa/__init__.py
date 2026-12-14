"""Minimum media checks applied to every private delivery."""
from ..media import probe


def check_delivery(folder, names, style_checks):
    if not style_checks or not any(n.endswith(".mp4") for n in names):
        raise ValueError("Missing visual criteria or movie.")
    for name in names:
        file = folder/name
        if file.resolve() != folder.resolve()/name or not file.stat().st_size:
            raise ValueError(f"Invalid delivery input {name}.")
        if name.endswith(".srt") and "-->" not in file.read_text(encoding="utf-8-sig"):
            raise ValueError("No timed subtitle cues.")
        if name.endswith(".mp4"):
            streams = {s["codec_type"]:s for s in probe(file)["streams"]}
            picture = streams.get("video",{})
            sound = streams.get("audio",{})
            if (picture.get("codec_name") != "h264" or sound.get("codec_name") != "aac"
                    or int(picture.get("nb_frames",0)) < 1
                    or abs(float(picture["duration"])-float(sound["duration"])) > .1):
                raise ValueError(f"Invalid delivery streams in {name}.")
