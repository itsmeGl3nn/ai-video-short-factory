"""G-Edge presenter adapter for the Obsidian Talking Explainer package.

Use the existing registered overlays for alignment. Keep both the package's
cropped patch format and full-canvas overlays for the HTML composition.
Speech shapes approximate articulation from volume and spectrum, not phonemes.
"""
import json
from workflows.core import talking_explainer
from pathlib import Path

import numpy as np
from PIL import Image


SHAPES = talking_explainer.SHAPES


def _ink(im):
    rgba = np.asarray(im)
    y, x = np.where((rgba[:, :, 0] < 143) & (rgba[:, :, 3] > 128))
    if len(x) < 20 or np.ptp(x) < 12:
        raise ValueError("Missing G-Edge facial landmarks")
    return x, y


def _patches(neutral, talk):
    # The existing masks are pose-specific, including the finger on the chin.
    # Measure the lip line in its own coordinate system and preserve the mask.
    nx, ny = _ink(neutral)
    tx, ty = _ink(talk)
    width = np.ptp(nx) + 1
    score = 1 - np.hypot(tx.mean() - nx.mean(), ty.mean() - ny.mean()) / width
    if score < .85 or not 17 <= width <= 23:
        raise ValueError("Unregistered neutral and speech overlays")
    patches = {"closed": neutral, "open": talk}
    skin = np.asarray(neutral).copy()
    y, x = np.indices(skin.shape[:2])
    tilt = np.polyfit(nx, ny, 1)[0]
    u = (x - nx.mean()) * 20 / width
    v = (y - ny.mean() - tilt * (x - nx.mean())) * 20 / width
    # Fill the old lip line with local cheek color. Keep the outer skin blend.
    cheek = (np.abs(v) > 3) & (skin[:, :, 3] == 255) & (skin[:, :, 0] > 210)
    if not cheek.any():
        raise ValueError("Missing cheek color")
    mask = (np.abs(v) < 3.4) & (np.abs(u) < 11.6)
    skin[mask, :3] = np.median(skin[cheek, :3], axis=0)

    # Supersample four distinct articulations with the teacher's ink palette.
    sy, sx = np.indices((neutral.height * 4, neutral.width * 4))
    dx = (sx + .5) / 4 - .5 - nx.mean()
    u = dx * 20 / width
    v = ((sy + .5) / 4 - .5 - ny.mean() - tilt * dx) * 20 / width
    for name, rx, ry in (("small", 7, 3.5), ("wide", 12, 5.3),
                         ("round", 6.2, 6.4), ("fv", 9, 3.6)):
        pixels = skin.repeat(4, 0).repeat(4, 1)
        outer = (u / rx) ** 2 + (v / ry) ** 2 < 1
        inner = (u / (rx - 1.8)) ** 2 + (v / (ry - 1.7)) ** 2 < 1
        pixels[outer, :3] = (31, 15, 9)
        pixels[inner, :3] = (91, 37, 27)
        pixels[inner & (v > ry * .23 + .023 * u ** 2), :3] = (235, 111, 85)
        if name in ("wide", "fv"):
            edge = .65 if name == "fv" else -1
            pixels[inner & (v < edge + .009 * u ** 2), :3] = (255, 240, 216)
        patches[name] = Image.fromarray(pixels).resize(neutral.size, Image.Resampling.BOX)
    if len({im.tobytes() for im in patches.values()}) != len(SHAPES):
        raise ValueError("Duplicate mouth shapes")
    return patches, round(float(score), 3)


def _fit(folder, sprites):
    out = folder / "assets" / "mascot"
    if out.resolve() == sprites.resolve():
        raise ValueError("Generate presenter files separately from the source artwork")
    manifest, mouths, blinks, result = {}, {}, {}, {}

    def save(im, path):
        target = out / path
        target.parent.mkdir(parents=True, exist_ok=True)
        im.save(target)
        return target.relative_to(folder).as_posix()

    face = Image.open(sprites / "faces/neutral.png").convert("RGBA")
    save(face, "faces/neutral.png")
    band_width = int(face.width * .94) - int(face.width * .08)
    for pose in sorted((sprites / "poses").glob("*.png")):
        name = pose.stem
        original = Image.open(pose).convert("RGBA")
        path = sprites / "motion" / name
        neutral, talk, blink = (Image.open(path / f"{key}.png").convert("RGBA")
                                for key in ("neutral", "talk", "blink"))
        base = Image.alpha_composite(original, neutral)
        shut = Image.alpha_composite(base, blink)
        bx, by = _ink(blink)
        l, top, r, bottom = Image.fromarray(np.maximum(
            np.asarray(neutral)[:, :, 3], np.asarray(talk)[:, :, 3])).getbbox()
        if by.max() >= top or not l < bx.mean() < r or base.tobytes() == shut.tobytes():
            raise ValueError(f"Invalid blink alignment for {name}")
        box = (l, top, r, bottom)
        patches, score = _patches(neutral.crop(box), talk.crop(box))
        mouths[name] = dict(x=l, y=top, w=r-l, h=bottom-top, score=score)
        # The packaged engine calculates the anchor from the eye-band center.
        scale = float((np.ptp(bx) + 1) / 76)
        blinks[name] = dict(blink=True, scale=scale, score=score,
                            x=round(bx.mean() - band_width * scale / 2), y=int(by.min()))
        manifest[f"poses/{name}"] = dict(w=base.width, h=base.height, source=pose.name)
        item = result[name] = dict(base=save(base, f"poses/{name}.png"),
                                   blink=save(shut, f"poses/{name}-blink.png"), mouths={})
        for key, patch in patches.items():
            save(patch, f"mouths/{name}/{key}.png")
            layer = Image.new("RGBA", base.size)
            layer.paste(patch, (l, top))
            item["mouths"][key] = save(layer, f"overlays/{name}/{key}.png")
    for stem, data in (("manifest", manifest), ("mouth-fit", mouths), ("blink-fit", blinks)):
        (out / f"{stem}.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
    return result


def build(folder: Path, sprites: Path, wav: Path, scenes: list, fps: int):
    """Bind this project's private sprite atlas to the shared timeline."""
    tracks, report = talking_explainer.timeline(wav, scenes, fps)
    atlas = _fit(folder, sprites)
    for scene, track in zip(scenes, tracks, strict=True):
        if scene["pose"] not in atlas:
            raise ValueError(f"Unknown presenter pose: {scene['pose']}")
        scene["sprite"] = {**atlas[scene["pose"]], **track}
    return dict(report, fitted_poses=sorted(atlas), mouths_per_pose=len(SHAPES))
