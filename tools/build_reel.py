"""Build a 9:16 outfit-list reel in the reference reel's editing style.

usage: .venv/bin/python -I tools/build_reel.py <reel_dir>

<reel_dir>/reel.json describes the reel (times in seconds, from the voiceover's word timings):
  {"name": "haldi_outfits_reel", "duration": 21.5, "voiceover": "audio/voiceover_21s.mp3",
   "shots": [[image_stem, start, arrival, label_or_null, time_label_word_is_spoken_or_null], ...],
   "full_frame": [stems shot in a real room that keep their full framing (mirror selfies)],
   "zoom": {stem: crop zoom, default 1.14; 1.0 shows more of the legs},
   "cta": {"at": time_of_the_word_comment, "word": "\\"Haldi\\""},
   "cover": {...}}   # read by make_cover.py
arrival is one of: slide (outfit), rise (twist shot), zoomblur (into the mirror shot), cut.
Images live in <reel_dir>/images/<stem>.png; the reel goes to <reel_dir>/output/<name>.mp4.

Style, measured frame by frame from the reference:
- each outfit: hard cut, image slides up from 0.48*H below, easeOutSine over 0.467 s, then holds still
- label: red tab flush with the right screen edge, ~17-22% down, slides in from the right
  in 0.2 s (ease-out), whips out to the right in 0.1 s just before the next cut
- 'tik-tik' double click (80 ms apart) on every outfit arrival and every label arrival
- the jacket-open shot rises + grows + fades in; then a zoom-blur whip into the mirror try-on
- CTA: white heavy COMMENT with an orange-yellow script keyword under it, lower left
Frames are composed with Pillow (this ffmpeg build has no drawtext) and piped to ffmpeg.
"""
import json
import math
import site
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.append(site.getusersitepackages())  # Pillow lives in the user's site-packages
sys.path.append(str(Path(__file__).resolve().parent))
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont  # noqa: E402

import sfx  # noqa: E402

W, H, FPS = 1080, 1920, 30
RED = (197, 8, 8)
ORANGE = (255, 163, 0)
IMPACT = "/System/Library/Fonts/Supplemental/Impact.ttf"
AVENIR = "/System/Library/Fonts/Avenir Next.ttc"  # index 8 = Heavy
BRUSH = "/System/Library/Fonts/Supplemental/Brush Script.ttf"

HAIR_DST = 0.245              # where the top of the hair sits after framing (room above it for the label)
LABEL_Y = 376                 # label centre, above the head
LABEL_MIN_AFTER_CUT = 0.38     # let the slide-up settle before the label comes in
SLIDE_DUR, SLIDE_FROM = 0.467, 0.48
LABEL_IN, LABEL_OUT = 0.20, 0.10
CLICK_DELAY_CUT, CLICK_LEAD_LABEL = 0.08, 0.07


# ---------------------------------------------------------------- easing
def clamp(x):
    return min(max(x, 0.0), 1.0)


def ease_out_sine(x):
    return math.sin(clamp(x) * math.pi / 2)


def ease_out_cubic(x):
    return 1 - (1 - clamp(x)) ** 3


def ease_in_quad(x):
    return clamp(x) ** 2


def ease_out_back(x, s=1.70158):
    x = clamp(x) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


# ---------------------------------------------------------------- assets
def fit(img):
    r = max(W / img.width, H / img.height)
    img = img.resize((round(img.width * r), round(img.height * r)), Image.LANCZOS)
    x, y = (img.width - W) // 2, (img.height - H) // 2
    return img.crop((x, y, x + W, y + H))


def wall(row, w, h):
    """Stretch a strip of plain wall into a w x h fill, smoothed so it shows no vertical streaks."""
    return row.resize((max(1, row.width // 54), 1), Image.BOX).resize((w, h), Image.BICUBIC)


def subject_top(img, fallback=0.191):
    """Fraction of the height where the model starts (top of his dark hair): the first run of 8 rows,
    in the middle 60% of the width, that each hold some near-black pixels. Bright confetti such as
    falling marigold petals is ignored because it is never that dark."""
    dark = img.convert("L").point(lambda v: 255 if v < 95 else 0)
    rows = dark.crop((int(img.width * 0.2), 0, int(img.width * 0.8), img.height)).resize((1, img.height), Image.BOX)
    run = 0
    for y in range(int(img.height * 0.6)):
        if rows.getpixel((0, y)) > 6:          # more than ~2.5% of the band is near-black
            run += 1
            if run == 8:
                return (y - 7) / img.height
        else:
            run = 0
    return fallback


def frame_tight(img, zoom=1.14, hair_src=None, hair_dst=HAIR_DST):
    """Reference framing: closer crop (cut around the hips) with room above the head for the label.
    Any gap at the top is filled by stretching the image's own top row (plain wall)."""
    if hair_src is None:
        hair_src = subject_top(img)
    big = img.resize((round(W * zoom), round(H * zoom)), Image.LANCZOS)
    y0 = round((hair_dst - hair_src * zoom) * H)
    x0 = (W - big.width) // 2
    out = Image.new("RGB", (W, H))
    out.paste(big, (x0, y0))
    if x0 > 0:   # zoomed out (zoom < 1): continue the wall at the sides from the image's own edge columns
        def side(col, w):
            return col.resize((1, max(1, col.height // 54)), Image.BOX).resize((w, col.height), Image.BICUBIC)
        bg = Image.new("RGB", (W, big.height))
        bg.paste(side(big.crop((0, 0, 24, big.height)), W // 2), (0, 0))
        bg.paste(side(big.crop((big.width - 24, 0, big.width, big.height)), W - W // 2), (W // 2, 0))
        fg = Image.new("RGB", (W, big.height))
        fg.paste(big, (x0, 0))
        mask = Image.new("L", (W, big.height), 0)   # feather the image's side edges into the extension
        ImageDraw.Draw(mask).rectangle((x0 + 24, 0, x0 + big.width - 24, big.height), fill=255)
        out.paste(Image.composite(fg, bg, mask.filter(ImageFilter.GaussianBlur(12))), (0, y0))
    bottom = y0 + big.height
    if bottom < H:
        out.paste(wall(out.crop((0, bottom - 24, W, bottom)), W, H - bottom), (0, bottom))
    if y0 > 0:
        out.paste(wall(out.crop((0, y0, W, y0 + 24)), W, y0), (0, 0))
    return out


def remove_watermark(img):
    """Cover Gemini's corner sparkle. Its size and place vary between batches (about 46-100 px, near
    the bottom-right corner), so find it as the patch brighter than its surroundings there, then
    cover it with the wall directly above it, which has the same left-to-right shading."""
    s = img.width / 1512
    cx, cy, r = img.width - 112 * s, img.height - 112 * s, 100 * s
    x0, y0 = int(cx - r), int(cy - r)
    x1, y1 = min(img.width, int(cx + r)), min(img.height, int(cy + r))
    reg = img.crop((x0, y0, x1, y1))
    bright = ImageChops.subtract(reg, reg.filter(ImageFilter.GaussianBlur(25 * s))).convert("L")
    bb = bright.point(lambda v: 255 if v > 10 else 0).getbbox()
    if not bb or max(bb[2] - bb[0], bb[3] - bb[1]) > 1.6 * r:
        return img
    pad, gap = int(12 * s), int(8 * s)
    bx0, by0, bx1, by1 = x0 + bb[0] - pad, y0 + bb[1] - pad, x0 + bb[2] + pad, y0 + bb[3] + pad
    bh = by1 - by0
    patch = img.crop((bx0, by0 - bh - gap, bx1, by0 - gap))
    mask = Image.new("L", patch.size, 0)
    f = int(8 * s)
    ImageDraw.Draw(mask).rectangle((f, f, patch.width - f, patch.height - f), fill=255)
    out = img.copy()
    out.paste(patch, (bx0, by0), mask.filter(ImageFilter.GaussianBlur(f * 0.8)))
    return out


def label_sprite(text):
    """Red tab, rounded on the left, square where it meets the right screen edge."""
    font = ImageFont.truetype(IMPACT, 73)
    l, t, r, b = font.getbbox(text)
    pad_l, pad_r, h = 28, 66, 102
    w = (r - l) + pad_l + pad_r
    im = Image.new("RGBA", (w + 24, h), (0, 0, 0, 0))   # +24 runs past the screen edge
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w + 24 + 30, h - 1), radius=20, fill=RED + (255,))
    ty = (h - (b - t)) // 2 - t
    d.text((pad_l - l + 4, ty + 4), text, font=font, fill=(25, 0, 0, 235))   # hard drop shadow
    d.text((pad_l - l, ty), text, font=font, fill=(255, 255, 255, 255))
    return im, w


def shadowed(text, font, fill, blur=5, off=(0, 4), alpha=150, stroke=0, stroke_fill=(70, 30, 0, 255)):
    l, t, r, b = font.getbbox(text, stroke_width=stroke)
    im = Image.new("RGBA", (r - l + 40, b - t + 40), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((20 - l + off[0], 20 - t + off[1]), text, font=font, fill=(0, 0, 0, alpha),
                            stroke_width=stroke, stroke_fill=(0, 0, 0, alpha))
    ImageDraw.Draw(im).text((20 - l, 20 - t), text, font=font, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)), im)


def bg_colour(img):
    px = img.resize((1, 1), Image.BOX, box=(0, 0, 40, 40)).getpixel((0, 0))
    return px[:3]


# ---------------------------------------------------------------- build
def load_reel(reel_dir):
    reel_dir = Path(reel_dir)
    cfg = json.loads((reel_dir / "reel.json").read_text())
    cfg["dir"] = reel_dir
    return cfg


def load_image(reel_dir, stem):
    src = next(Path(reel_dir, "images").glob(stem + ".*"))
    return fit(remove_watermark(Image.open(src).convert("RGB")))


def main():
    cfg = load_reel(sys.argv[1])
    reel_dir, DURATION = cfg["dir"], float(cfg["duration"])
    SHOTS = [tuple(s) for s in cfg["shots"]]
    full_frame = set(cfg.get("full_frame", []))
    zooms = cfg.get("zoom", {})   # per-shot crop, e.g. {"04_dhoti": 1.0} to show more below the waist
    CTA_AT, CTA_WORD = float(cfg["cta"]["at"]), cfg["cta"]["word"]
    vo = str(reel_dir / cfg["voiceover"])
    (reel_dir / "output").mkdir(exist_ok=True)
    out = str(reel_dir / "output" / (cfg["name"] + ".mp4"))

    cache = {}
    for stem, *_ in SHOTS:
        if stem not in cache:
            im = load_image(reel_dir, stem)
            cache[stem] = frame_tight(im, zoom=zooms.get(stem, 1.14)) if stem not in full_frame else im
    shots = []
    for i, (stem, start, kind, text, spoken) in enumerate(SHOTS):
        end = SHOTS[i + 1][1] if i + 1 < len(SHOTS) else DURATION
        lab = None
        if text:
            sprite, vis_w = label_sprite(text)
            lab_in = max(spoken, start + LABEL_MIN_AFTER_CUT)
            lab = (sprite, vis_w, lab_in, end - LABEL_OUT)
        soft = wall(cache[stem].crop((0, 0, W, 24)), W, H) if kind == "rise" else None
        shots.append(dict(img=cache[stem], bg=bg_colour(cache[stem]), soft=soft,
                          start=start, end=end, kind=kind, label=lab))

    comment = shadowed("COMMENT", ImageFont.truetype(AVENIR, 112, index=8), (255, 255, 255, 255))
    keyword = shadowed(CTA_WORD, ImageFont.truetype(BRUSH, 132), ORANGE + (255,), blur=4, off=(2, 4), alpha=150,
                       stroke=3)   # thin dark outline keeps the orange word readable on yellow outfits

    # ---- click track: one double click per outfit arrival and per label arrival
    clicks = []
    for s in shots:
        if s["kind"] in ("slide", "rise"):
            clicks.append(s["start"] + CLICK_DELAY_CUT)
        if s["label"]:
            t = s["label"][2] - CLICK_LEAD_LABEL
            if all(abs(t - c) > 0.15 for c in clicks):
                clicks.append(t)
    tmp = Path(tempfile.mkdtemp())
    sfx.write_track(str(tmp / "clicks.wav"), DURATION, sorted(clicks), peak_db=-9.0)

    ff = subprocess.Popen([
        "ffmpeg", "-v", "error", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", vo, "-i", str(tmp / "clicks.wav"),
        "-filter_complex",
        "[1:a]aresample=44100,apad[vo];[2:a]aresample=44100[cl];"
        "[vo][cl]amix=inputs=2:duration=shortest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
        "-map", "0:v", "-map", "[a]", "-t", f"{DURATION}",
        "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
        "-profile:v", "high", "-movflags", "+faststart",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", out,
    ], stdin=subprocess.PIPE)

    for f in range(int(DURATION * FPS)):
        t = f / FPS
        k = max(i for i, s in enumerate(shots) if s["start"] <= t + 1e-6)
        s = shots[k]
        lt = t - s["start"]
        frame = Image.new("RGB", (W, H), s["bg"])

        if s["kind"] == "slide":
            dy = int(SLIDE_FROM * H * (1 - ease_out_sine(lt / SLIDE_DUR)))
            if dy > 0:  # extend the plain wall above the sliding image: no visible edge
                frame.paste(wall(s["img"].crop((0, 0, W, 24)), W, dy), (0, 0))
            frame.paste(s["img"], (0, dy))
        elif s["kind"] == "rise":
            p = ease_out_sine(lt / 0.40)
            if p >= 1:  # landed: the full shot, no soft edges
                frame = s["img"].copy()
            else:
                sc = 0.82 + 0.18 * p
                im = s["img"].resize((int(W * sc), int(H * sc)), Image.BILINEAR)
                dy = int(0.30 * H * (1 - p))
                layer = s["soft"].copy()  # plain wall behind the rising image
                m = 36 * (1 - p)  # soft edge shrinks to nothing as the shot lands
                mask = Image.new("L", im.size, 0)
                ImageDraw.Draw(mask).rectangle((m, m, im.width - m, im.height + 200), fill=255)
                if m >= 1:
                    mask = mask.filter(ImageFilter.GaussianBlur(m / 2))
                layer.paste(im, ((W - im.width) // 2, H - im.height + dy), mask)
                frame = Image.blend(frame, layer, clamp(lt / 0.12))
        elif s["kind"] == "zoomblur":
            p = ease_out_cubic(lt / 0.20)
            sc = 1.9 - 0.9 * p
            if sc > 1.001:
                cw, ch = W / sc, H / sc
                im = s["img"].resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
                frame = im.filter(ImageFilter.GaussianBlur(16 * (1 - p)))
            else:
                frame = s["img"].copy()
        else:
            frame = s["img"].copy()

        # whip blur on the last frame before the zoom-blur transition
        if k + 1 < len(shots) and shots[k + 1]["kind"] == "zoomblur" and shots[k + 1]["start"] - t <= 1.5 / FPS:
            frame = frame.filter(ImageFilter.GaussianBlur(10))

        frame = frame.convert("RGBA")
        if s["label"]:
            sprite, vis_w, t_in, t_out = s["label"]
            if t >= t_in:
                x_final = W - vis_w
                if t < t_out:
                    x = x_final + vis_w * (1 - ease_out_cubic((t - t_in) / LABEL_IN))
                else:
                    x = x_final + (vis_w + 30) * ease_in_quad((t - t_out) / LABEL_OUT)
                if x < W:
                    frame.alpha_composite(sprite, (int(x), LABEL_Y - sprite.height // 2))

        if t >= CTA_AT:
            for spr, cx, cy, delay in ((comment, 0.445 * W, 0.665 * H, 0.0), (keyword, 0.62 * W, 0.715 * H, 0.10)):
                q = (t - CTA_AT - delay) / 0.25
                if q <= 0:
                    continue
                sc = 0.5 + 0.5 * ease_out_back(q)
                sp = spr.resize((max(1, int(spr.width * sc)), max(1, int(spr.height * sc))), Image.BICUBIC)
                if q < 0.4:
                    sp.putalpha(sp.getchannel("A").point(lambda v, a=q / 0.4: int(v * a)))
                frame.alpha_composite(sp, (int(cx - sp.width / 2), int(cy - sp.height / 2)))

        ff.stdin.write(frame.convert("RGB").tobytes())
    ff.stdin.close()
    if ff.wait() == 0:
        print("wrote", out)
    sys.exit(ff.returncode)


if __name__ == "__main__":
    main()
