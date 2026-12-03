#!/usr/bin/env python3
"""Composite the GTA 6 meme: neon Vice City base scene + official make.fun ghost
+ wanted stars + huge meme captions. Deterministic: same inputs -> same bytes."""
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ENTRY = "/home/hatch/workspace/makefun/entries/gta6-meme-x-01"
BASE = f"{ENTRY}/media-generation-base-scene-0-b8974a0c-b233-4edc-9e52-7c19a581dd5f.webp"
GHOST = f"{ENTRY}/ghost-nodisc.png"  # official ghost, magenta disc removed (see make-ghost-nodisc.py)
OUT = f"{ENTRY}/meme.png"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

W, H = 1200, 800

def star_points(cx, cy, r_outer, r_inner, rot=-90):
    pts = []
    for i in range(10):
        r = r_outer if i % 2 == 0 else r_inner
        a = math.radians(rot + i * 36)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def draw_text_centered(d, cx, y, text, font, fill="white", stroke=5):
    w = d.textlength(text, font=font)
    d.text((cx - w / 2, y), text, font=font, fill=fill,
           stroke_width=stroke, stroke_fill="black")
    return w

def fit_font(text, max_w, start, path=FONT_BOLD):
    size = start
    while size > 20:
        f = ImageFont.truetype(path, size)
        if ImageDraw.Draw(Image.new("RGB", (10, 10))).textlength(text, font=f) <= max_w:
            return f
        size -= 2
    return ImageFont.truetype(path, 20)

def main():
    base = Image.open(BASE).convert("RGB").resize((W, H), Image.LANCZOS)
    img = base.convert("RGBA")
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    # top + bottom legibility gradients
    for y in range(0, 170):
        a = int(125 * (1 - y / 170))
        od.line([(0, y), (W, y)], fill=(0, 0, 0, a))
    for y in range(590, H):
        a = int(135 * (y - 590) / (H - 590))
        od.line([(0, y), (W, y)], fill=(0, 0, 0, a))
    img = Image.alpha_composite(img, overlay)
    d = ImageDraw.Draw(img)

    # --- top caption ---
    top_font = fit_font("WAITED 13 YEARS FOR GTA 6", 1130, 72)
    draw_text_centered(d, W // 2, 26, "WAITED 13 YEARS FOR GTA 6", top_font)

    # --- five wanted stars, top-right under the caption ---
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    star_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(star_layer)
    cy, r = 150, 27
    xs = [948, 1005, 1062, 1119, 1168]
    for cx in xs:
        gd.polygon(star_points(cx, cy, r + 9, (r + 9) * 0.42),
                   fill=(255, 220, 90, 170))
        sd.polygon(star_points(cx, cy, r, r * 0.42),
                   fill=(255, 199, 0, 255), outline=(150, 95, 0, 255), width=3)
    glow = glow.filter(ImageFilter.GaussianBlur(7))
    img = Image.alpha_composite(img, glow)
    img = Image.alpha_composite(img, star_layer)
    d = ImageDraw.Draw(img)

    # --- ghost, bottom-right foreground, with drop shadow ---
    ghost = Image.open(GHOST).convert("RGBA")
    gh = 385
    gw = int(ghost.width * gh / ghost.height)
    ghost = ghost.resize((gw, gh), Image.LANCZOS)
    gx, gy = W - gw - 18, H - gh + 6
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    black = Image.new("RGBA", (gw, gh), (0, 0, 0, 0))
    black.putalpha(ghost.split()[3].point(lambda a: int(a * 0.55)))
    shadow.paste(black, (gx + 12, gy + 14), black)
    shadow = shadow.filter(ImageFilter.GaussianBlur(10))
    img = Image.alpha_composite(img, shadow)
    img.paste(ghost, (gx, gy), ghost)
    d = ImageDraw.Draw(img)

    # --- bottom caption, two lines, left-of-ghost ---
    cx = 430
    f1 = fit_font("GOT 5 STARS", 800, 66)
    f2 = fit_font("IN 13 MINUTES", 800, 66)
    draw_text_centered(d, cx, 618, "GOT 5 STARS", f1)
    draw_text_centered(d, cx, 696, "IN 13 MINUTES", f2)

    img.convert("RGB").save(OUT, "PNG", optimize=True)
    print("wrote", OUT)

if __name__ == "__main__":
    main()
