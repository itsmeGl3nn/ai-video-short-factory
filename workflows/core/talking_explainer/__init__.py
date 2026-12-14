"""Renderer-neutral Talking Explainer. No asset discovery or provider selection."""
import wave
import numpy as np

SHAPES = ("closed", "small", "open", "wide", "round", "fv")


def captions(words, max_chars, max_words=None):
    """Group caption words without changing spelling or timing."""
    groups, group, size = [], [], 0
    for item in words:
        word = item["w"].strip()
        if group and (size + len(word) > max_chars or len(group) == max_words
                      or item["s"] - group[-1]["e"] > .52):
            groups.append(group)
            group, size = [], 0
        group.append(item)
        size += len(word) + 1
        if word.endswith((".", "!", "?")):
            groups.append(group)
            group, size = [], 0
    if group:
        groups.append(group)
    return groups


def _speech(wav, rate=15):
    """Return one mouth per tick plus independently measured quiet intervals."""
    with wave.open(str(wav), "rb") as src:
        if src.getnchannels() != 1 or src.getsampwidth() != 2:
            raise ValueError("Presenter requires mono PCM16 audio")
        hz = src.getframerate()
        audio = np.frombuffer(src.readframes(src.getnframes()), "<i2").astype(np.float32) / 32768
    if not len(audio) or hz % rate:
        raise ValueError("Empty or incompatible narration")
    # Like FFmpeg silencedetect, use contiguous -40 dB intervals >= 0.3 s.
    edges = np.flatnonzero(np.diff(np.r_[False, np.abs(audio) < .01, False]))
    pauses = [(float(a / hz), float(b / hz)) for a, b in edges.reshape(-1, 2)
              if b - a >= .3 * hz]
    hop = hz // rate
    blocks = np.pad(audio, (0, -len(audio) % hop)).reshape(-1, hop)
    volume = np.sqrt(np.mean(blocks ** 2, axis=1))
    active = (volume > .003) & (np.max(np.abs(blocks), axis=1) >= .01)
    if not active.any():
        raise ValueError("No speech detected in the recording")
    level = volume / np.percentile(volume[active], 95)
    freq = np.fft.rfftfreq(hop, 1 / hz)
    power = np.abs(np.fft.rfft(blocks * np.hanning(hop))) ** 2
    power /= power.sum(axis=1, keepdims=True) + 1e-9
    centroid = power @ freq
    hiss = power[:, freq > 3500].sum(axis=1)
    low, high = np.percentile(centroid[active], [30, 70])
    fricative = np.percentile(hiss[active], 80)
    shapes = []
    for i, energy in enumerate(level):
        if not active[i]:
            shape = "closed"
        elif hiss[i] > fricative and energy < .55:
            shape = "fv"
        elif energy < .27:
            shape = "small"
        else:
            shape = "round" if centroid[i] < low else "wide" if centroid[i] > high else "open"
        shapes.append(shape)
    return shapes, pauses, len(audio) / hz


def timeline(wav, scenes, fps=30):
    """Return one animation track per consecutive scene and a speech QA report.

    Only the dry mono voice recording is analyzed. Each scene supplies absolute
    seconds and aligned words. Never return caller metadata or artwork paths.
    """
    if not scenes or type(fps) is not int or fps <= 0:
        raise ValueError("Need timed scenes and a positive frame rate")
    rate = 15
    shapes, pauses, duration = _speech(wav, rate)
    if abs(duration - scenes[-1]["end"]) > 1 / fps:
        raise ValueError("Voice and scene durations differ by more than one frame")
    tracks, words = [], []
    cursor = 0
    for scene in scenes:
        start, end = scene["start"], scene["end"]
        stop = round(end * fps)
        if abs(start * fps - cursor) > .001 or abs(end * fps - stop) > .001 or stop <= cursor:
            raise ValueError("Expected consecutive, frame-aligned scenes")
        cues = scene["words"]
        last = start
        if not cues:
            raise ValueError("Missing timed speech")
        for w in cues:
            if not w["w"].strip() or not last - .00001 <= w["s"] < w["e"] <= end + .00001:
                raise ValueError("Word out of order or outside scene")
            last = w["e"]
        times = np.arange(cursor, stop) / fps
        indices = np.clip((times * rate + 1e-7).astype(int), 0, len(shapes) - 1)
        blink = ((times - 1.75) % 3.47 < .12) & (times - start > .25) & (end - times > .25)
        # One smooth emphasis gesture on the longest spoken word, with a pause at cuts.
        anchor = max(cues, key=lambda w: w["e"] - w["s"])
        center = (anchor["s"] + anchor["e"]) / 2
        strength = np.maximum(0, 1 - np.abs(times - center) / .28)
        accent = np.sin(strength * np.pi / 2)**2 * np.clip(np.minimum(times-start,end-times)/.15, 0, 1)
        tracks.append(dict(frames=[shapes[i] for i in indices], blinks=blink.tolist(),
                           accent=accent.round(4).tolist()))
        cursor = stop
        words.extend(cues)
    states = [shape for track in tracks for shape in track["frames"]]
    def state(t):
        return states[min(int(t * fps), len(states)-1)]
    misses = [w["w"] for w in words if state((w["s"] + w["e"]) / 2) not in SHAPES[1:]]
    bad = [[round(a, 3), round(b, 3)] for a,b in pauses if state((a+b)/2) != "closed"]
    report = {"pass": bool(words and pauses and 10*len(misses) <= len(words)
                           and 10*len(bad) <= len(pauses)),
              "words":len(words), "talking_words":len(words)-len(misses), "resting_words":misses,
              "pauses":len(pauses), "resting_pauses":len(pauses)-len(bad), "active_pauses":bad,
              "fps":fps, "frames":cursor, "engine":"talking-explainer"}
    return tracks, report
