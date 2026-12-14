"""Extract the 20 labeled illustrations from G-Edge's 1024 x 1536 reference sheet."""
from argparse import ArgumentParser
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter


ROOT = Path(__file__).resolve().parents[1] / "assets/projects/video/g-edge"
ITEMS = {
    "poses": {
        "welcome": (73, 135, 300, 395),
        "explain": (378, 135, 630, 395),
        "point": (710, 135, 1005, 395),
        "markSwings": (62, 427, 347, 696),
        "compare": (380, 427, 640, 696),
        "think": (723, 427, 943, 696),
        "drawTrendline": (60, 729, 348, 1012),
        "checkRisk": (393, 729, 646, 1012),
        "review": (716, 729, 974, 1012),
    },
    "faces": {
        "neutral": (27, 1110, 192, 1272),
        "talk": (193, 1110, 351, 1272),
        "blink": (354, 1110, 515, 1272),
        "think": (517, 1110, 678, 1272),
        "focus": (679, 1110, 842, 1272),
        "encourage": (843, 1110, 1004, 1272),
    },
    "props": {
        "pointer": (42, 1371, 195, 1499),
        "swingChart": (219, 1371, 419, 1499),
        "trendline": (447, 1371, 642, 1499),
        "checklist": (681, 1371, 810, 1499),
        "question": (852, 1371, 999, 1499),
    },
}


def cut_sprite(crop):
    rgb = np.asarray(crop, dtype=np.float32)
    darkest = rgb.min(axis=2)
    chroma = rgb.max(axis=2) - darkest
    # The off-white paper and pale antialiasing can be reached from outside
    # the drawing. Its enclosed white eyes, chart boards and highlights cannot.
    paper = (darkest >= 200) & (chroma <= 46)
    flood = Image.fromarray(np.where(paper, 0, 255).astype("uint8")).copy()
    ImageDraw.floodfill(flood, (0, 0), 128)
    outside = np.asarray(flood) == 128
    solid = Image.fromarray(np.where(outside, 0, 255).astype("uint8"))
    near_ink = np.asarray(solid.filter(ImageFilter.MaxFilter(9))) > 0
    edge_alpha = np.clip((254 - darkest - 5) / 155, 0, 1)
    alpha = np.where(outside, np.where(near_ink, edge_alpha, 0), 1)
    # Unmatte pale contour pixels before drawing them over the film background.
    a = alpha[:, :, None]
    fg = np.clip((rgb - (1 - a) * 254) / np.maximum(a, 1 / 255), 0, 255)
    rgba = np.dstack([fg, alpha * 255]).round().astype("uint8")
    result = Image.fromarray(rgba)
    bounds = result.getchannel("A").point(lambda alpha: 255 if alpha >= 12 else 0).getbbox()
    if not bounds or any((bounds[0] == 0, bounds[1] == 0,
                          bounds[2] == crop.width, bounds[3] == crop.height)):
        raise ValueError(f"Missing artwork or cell touches crop boundary: {bounds}")
    content = result.crop(bounds)
    padded = Image.new("RGBA", (content.width + 6, content.height + 6))
    padded.paste(content, (3, 3))
    return padded


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="?", type=Path,
                        default=ROOT / "g-edge-trading-teacher-reference.png")
    parser.add_argument("--out", type=Path, default=ROOT / "public" / "mascot")
    args = parser.parse_args()
    source = Image.open(args.source).convert("RGB")
    if source.size != (1024, 1536):
        raise ValueError("Expected the G-Edge trading-teacher reference sheet at 1024 x 1536.")
    for group, items in ITEMS.items():
        folder = args.out / group
        folder.mkdir(parents=True, exist_ok=True)
        for name, box in items.items():
            sprite = cut_sprite(source.crop(box))
            sprite.save(folder / f"{name}.png", optimize=True)
            print(group, name, sprite.size)


if __name__ == "__main__":
    main()
