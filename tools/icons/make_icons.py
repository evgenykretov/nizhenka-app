#!/usr/bin/env python3
"""Generate the Nizhenka launcher and notification icons.

Adaptive icons (Android 8+) are vector drawables written by hand:
  app/src/main/res/drawable/ic_launcher_foreground.xml
  app/src/main/res/drawable/ic_launcher_monochrome.xml
This script renders the same mark as bitmaps for the older launchers
(mipmap-*/ic_launcher*.png, used below Android 8) and for the
notification / quick-settings glyph (drawable/ic_menu.png).

Usage:  python tools/icons/make_icons.py   (needs Pillow)
"""

from pathlib import Path

from PIL import Image, ImageDraw

RES = Path(__file__).resolve().parents[2] / "app" / "src" / "main" / "res"

BG = (21, 32, 59, 255)        # deep navy, matches @color/ic_launcher_background
FG = (255, 255, 255, 255)     # "N" stems
ACCENT = (45, 212, 191, 255)  # "N" diagonal

# Geometry on a 1024x1024 canvas, mirroring the vector viewport.
LEGACY = dict(x0=300, x1=724, y0=300, y1=724, stroke=110)
SS = 4  # supersampling factor


def draw_mark(size, geom, bg=None, mark_only=False):
    """Render the mark on a size x size canvas."""
    canvas = Image.new("RGBA", (size * SS, size * SS), bg or (0, 0, 0, 0))
    scale = size * SS / 1024
    g = {k: v * scale for k, v in geom.items()}
    d = ImageDraw.Draw(canvas)
    w = g["stroke"]
    for (xa, ya, xb, yb), color in (
        ((g["x0"], g["y0"], g["x0"], g["y1"]), FG),
        ((g["x1"], g["y0"], g["x1"], g["y1"]), FG),
        ((g["x0"], g["y0"], g["x1"], g["y1"]), ACCENT),
    ):
        d.line((xa, ya, xb, yb), fill=color, width=round(w))
        r = w / 2
        for cx, cy in ((xa, ya), (xb, yb)):
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color)
    img = canvas.resize((size, size), Image.LANCZOS)
    if mark_only:
        # Flatten to a white, alpha-only glyph (notification small icons are tinted).
        alpha = img.getchannel("A")
        img = Image.new("RGBA", (size, size), (255, 255, 255, 0))
        img.putalpha(alpha)
    return img


def mask_rounded(img, radius_ratio):
    mask = Image.new("L", img.size, 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle((0, 0, img.size[0] - 1, img.size[1] - 1), radius=img.size[0] * radius_ratio, fill=255)
    out = img.copy()
    out.putalpha(mask)
    return out


def mask_circle(img):
    mask = Image.new("L", img.size, 0)
    d = ImageDraw.Draw(mask)
    d.ellipse((0, 0, img.size[0] - 1, img.size[1] - 1), fill=255)
    out = img.copy()
    out.putalpha(mask)
    return out


def main():
    densities = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
    for name, px in densities.items():
        folder = RES / f"mipmap-{name}"
        folder.mkdir(parents=True, exist_ok=True)
        mask_rounded(draw_mark(px, LEGACY, bg=BG), 0.18).save(folder / "ic_launcher.png")
        mask_circle(draw_mark(px, LEGACY, bg=BG)).save(folder / "ic_launcher_round.png")
        print(f"{folder.name}: {px}px")
    glyph = draw_mark(96, LEGACY, mark_only=True)
    glyph.save(RES / "drawable" / "ic_menu.png")
    print("drawable/ic_menu.png: 96px")


if __name__ == "__main__":
    main()
