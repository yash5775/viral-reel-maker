"""Reel cover images (1080x1920) in the reel's own style: plain wall, red tab, Impact/Avenir type.

Everything that matters sits inside the middle 1080x1440 (3:4), the part Instagram's profile grid shows.

usage: .venv/bin/python -I tools/make_cover.py <reel_dir>

Reads "cover" from <reel_dir>/reel.json:
  {"tab": "HALDI KE LIYE", "title": "6 OUTFITS", "line": "sab budget mein", "hero": "06_bandi"}
The grid uses every labelled outfit shot after the opening one.
Writes <reel_dir>/output/cover_a_hero.jpg and cover_b_grid.jpg.
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
from build_reel import (AVENIR, BRUSH, H, IMPACT, RED, W, frame_tight, load_image,  # noqa: E402
                        load_reel, wall)
from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

INK = (26, 20, 18)
SIDE = 64   # minimum margin either side of the title


def pill(text, size, pad_x, h):
    """The reel's red tab, rounded on both ends, white Impact with a hard shadow."""
    font = ImageFont.truetype(IMPACT, size)
    l, t, r, b = font.getbbox(text)
    w = (r - l) + 2 * pad_x
    im = Image.new("RGBA", (w + 6, h + 6), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 5, fill=RED + (255,))
    ty = (h - (b - t)) // 2 - t
    sh = max(2, size // 18)
    d.text((pad_x - l + sh, ty + sh), text, font=font, fill=(25, 0, 0, 235))
    d.text((pad_x - l, ty), text, font=font, fill=(255, 255, 255, 255))
    return im


def soft_shadow(size, box, radius, blur=18, alpha=70, off=8):
    sh = Image.new("RGBA", size, (0, 0, 0, 0))
    x0, y0, x1, y1 = box
    ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + off, x1, y1 + off), radius=radius, fill=(40, 25, 15, alpha))
    return sh.filter(ImageFilter.GaussianBlur(blur))


def text_block(canvas, cy, tab_text, title, title_size):
    """Red tab over a big title, centred. The title shrinks if it would not fit the width."""
    tab = pill(tab_text, 78, 34, 112)
    canvas.alpha_composite(tab, ((W - tab.width) // 2, cy))
    size = title_size
    while True:
        font = ImageFont.truetype(AVENIR, size, index=8)
        l, t, r, b = font.getbbox(title)
        if r - l <= W - 2 * SIDE or size <= 80:
            break
        size -= 4
    y = cy + tab.height + 18 - t
    ImageDraw.Draw(canvas).text(((W - (r - l)) // 2 - l, y), title, font=font, fill=INK + (255,))
    return y + b   # bottom of the title


def cover_hero(cfg):
    """Option A: one outfit as a hero shot, big title above the head."""
    c = cfg["cover"]
    shot = frame_tight(load_image(cfg["dir"], c["hero"]), zoom=1.14, hair_dst=0.385)
    canvas = shot.convert("RGBA")
    bottom = text_block(canvas, 262, c["tab"], c["title"], 236)
    if c.get("line"):
        brush = ImageFont.truetype(BRUSH, 96)
        l, t, r, b = brush.getbbox(c["line"])
        word = Image.new("RGBA", (r - l + 40, b - t + 40), (0, 0, 0, 0))
        ImageDraw.Draw(word).text((20 - l, 20 - t), c["line"], font=brush, fill=RED + (255,))
        word = word.rotate(7, resample=Image.BICUBIC, expand=True)
        canvas.alpha_composite(word, (W - word.width - 48, bottom - 10))
    return canvas.convert("RGB")


def cover_grid(cfg):
    """Option B: the six outfits in a 3x2 grid under the title."""
    c = cfg["cover"]
    outfits = [(s[0], s[3]) for s in cfg["shots"][1:] if s[2] == "slide" and s[3]][:6]
    base = load_image(cfg["dir"], outfits[0][0])
    canvas = wall(base.crop((0, 0, W, 24)), W, H).convert("RGBA")
    text_block(canvas, 248, c["tab"], c["title"], 172)
    margin, gutter = 30, 14
    tw = (W - 2 * margin - 2 * gutter) // 3
    th = round(tw * 1.5)
    gy = 604
    for i, (stem, name) in enumerate(outfits):
        x = margin + (i % 3) * (tw + gutter)
        y = gy + (i // 3) * (th + gutter)
        tile = frame_tight(load_image(cfg["dir"], stem)).crop((120, 400, 960, 1660)).resize((tw, th), Image.LANCZOS)
        mask = Image.new("L", (tw, th), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, tw - 1, th - 1), radius=22, fill=255)
        canvas.alpha_composite(soft_shadow(canvas.size, (x, y, x + tw, y + th), 22))
        canvas.paste(tile, (x, y), mask)
        size = 37
        while pill(name, size, 14, 54).width > tw - 12 and size > 24:
            size -= 1
        lab = pill(name, size, 14, 54)
        canvas.alpha_composite(lab, (x + (tw - lab.width + 6) // 2, y + th - lab.height - 8))
    return canvas.convert("RGB")


def main():
    cfg = load_reel(sys.argv[1])
    out = cfg["dir"] / "output"
    out.mkdir(exist_ok=True)
    cover_hero(cfg).save(out / "cover_a_hero.jpg", quality=95)
    cover_grid(cfg).save(out / "cover_b_grid.jpg", quality=95)
    print("wrote", out / "cover_a_hero.jpg", "and", out / "cover_b_grid.jpg")


if __name__ == "__main__":
    main()
