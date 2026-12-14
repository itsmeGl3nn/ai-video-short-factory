"""Register blink and speech artwork from the original G-Edge sheet onto its nine poses."""
from argparse import ArgumentParser
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import numpy as np
from PIL import Image


ROOT = Path(__file__).resolve().parents[1] / "assets/projects/video/g-edge"
spec = spec_from_file_location("slicer", Path(__file__).with_name("slice-mascot.py"))
slicer = module_from_spec(spec)
spec.loader.exec_module(slicer)

# Each tuple locates the top midpoint of the open left and right eye on the
# sheet and the mouth centre. Separate landmarks accommodate foreshortening.
LANDMARKS = {
    "welcome": ((171, 222), (215, 222), (193, 253)),
    "explain": ((488, 223), (533, 221), (512, 254)),
    "point": ((797, 224), (843, 222), (821, 254)),
    "markSwings": ((140, 522), (184, 519), (166, 551)),
    "compare": ((486, 520), (532, 520), (510, 551)),
    "think": ((817, 521), (863, 516), (845, 550)),
    "drawTrendline": ((143, 826), (189, 820), (170, 854)),
    "checkRisk": ((480, 827), (526, 825), (505, 857)),
    "review": ((801, 824), (849, 821), (827, 855)),
}


def transfer(source, base, destination, donor, scale, angle, feature):
    """Sample just the registered feature; feather the surrounding skin inside the lens."""
    source_rgb = np.asarray(source)
    base_rgb = np.asarray(base)
    dx, dy = destination
    cx, cy = donor
    u, v = np.meshgrid(np.arange(dx - 22, dx + 23), np.arange(dy - 18, dy + 20))
    a, b = np.cos(angle), np.sin(angle)
    x = ((u - dx) * a + (v - dy) * b) / scale
    y = (-(u - dx) * b + (v - dy) * a) / scale
    if feature == "eye":
        # Open lids form a flat-topped semicircle. The patch must stay inside
        # the original gold frames at the corners and along the lower rim.
        radius = np.sqrt(((x / 18.1) ** 2) + (np.maximum(y + 1, 0) / 20.3) ** 2)
        mask = np.minimum((1 - radius) * 14, (y + 3.8) / 1.3)
    else:
        mask = (1 - np.sqrt((x / 16.4) ** 2 + (y / 9.5) ** 2)) * 6
        if feature == "mouth-over-hand":
            # Below this pose-local line the hand crosses the lower cheek.
            mask = np.minimum(mask, (7.4 - y) / 0.9)
    mask = np.clip(mask, 0, 1)
    sx = np.clip(x + cx, 0, source.width - 2)
    sy = np.clip(y + cy, 0, source.height - 2)
    ix, iy = sx.astype(int), sy.astype(int)
    rx, ry = (sx - ix)[..., None], (sy - iy)[..., None]
    col = ((1 - rx) * (1 - ry) * source_rgb[iy, ix] +
           rx * (1 - ry) * source_rgb[iy, ix + 1] +
           (1 - rx) * ry * source_rgb[iy + 1, ix] +
           rx * ry * source_rgb[iy + 1, ix + 1])
    dest = base_rgb[v, u, :3]
    edge = (mask > .03) & (mask < .65) & (col[:, :, 0] > 180) & (dest[:, :, 0] > 180)
    if edge.any():
        col += np.median((dest - col)[edge], axis=0)
    rgb = col * mask[..., None] + dest * (1 - mask[..., None])
    result = base.copy()
    result.paste(Image.fromarray(rgb.clip(0, 255).round().astype("uint8")), (dx - 22, dy - 18))
    return result


def difference_patch(original, altered):
    a, b = np.asarray(original), np.asarray(altered).copy()
    different = (a != b).any(axis=2)
    b[~different] = 0
    return Image.fromarray(b)


def build(source, out):
    for name, (left, right, mouth) in LANDMARKS.items():
        crop = slicer.ITEMS["poses"][name]
        pose = slicer.cut_sprite(source.crop(crop))
        dist = np.subtract(right, left)
        scale = np.linalg.norm(dist) / 49.0
        angle = np.arctan2(dist[1], dist[0])
        blink = source
        for eye, donor in zip((left, right), ((415, 1207), (464, 1207))):
            blink = transfer(source, blink, eye, donor, scale, angle, "eye")
        states = {"blink": blink}
        feature = "mouth-over-hand" if name == "think" else "mouth"
        states["talk"] = transfer(source, source, mouth, (278, 1243), scale, angle, feature)
        states["neutral"] = transfer(source, source, mouth, (114, 1241), scale, angle, feature)
        dest = out / name
        dest.mkdir(parents=True, exist_ok=True)
        for state, composited in states.items():
            rendered = slicer.cut_sprite(composited.crop(crop))
            assert pose.size == rendered.size
            difference_patch(pose, rendered).save(dest / f"{state}.png", optimize=True)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="?", type=Path, default=ROOT / "g-edge-trading-teacher-reference.png")
    parser.add_argument("--out", type=Path, default=ROOT / "public" / "mascot" / "motion")
    args = parser.parse_args()
    build(Image.open(args.source).convert("RGB"), args.out)
