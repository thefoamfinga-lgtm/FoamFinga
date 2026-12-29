"""Thumbnails in the light look: off-white background, ink text, a yellow highlighter, a red circle around the
mystery dot or number, and orange only on the one giant bar. No player photos or logos."""
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from . import config as C

W, H = 1080, 1920
RED, YELLOW = "#ff2b2b", "#ffd21f"


def _font(size):
    return ImageFont.truetype(str(C.FONTS / "Anton-Regular.ttf"), size)


def _hex(c, a=255):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def _text_layer(lines, sizes, max_w, marker=(1,)):
    """Stacked ink headline on the light background; lines listed in `marker` sit on a yellow highlighter band."""
    fonts = []
    for t, sz in zip(lines, sizes):
        f = _font(sz)
        while f.getlength(t) > max_w and sz > 60:
            sz -= 6; f = _font(sz)
        fonts.append(f)
    heights = [f.getbbox(t)[3] - f.getbbox(t)[1] for t, f in zip(lines, fonts)]
    lh = sum(heights) + 40 * (len(lines) - 1) + 80
    layer = Image.new("RGBA", (W, lh), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    y = 20
    for i, (t, f, h) in enumerate(zip(lines, fonts, heights)):
        x = (W - f.getlength(t)) / 2
        top = y - f.getbbox(t)[1]
        if i in marker:
            d.rectangle([x - 30, y - 18, x + f.getlength(t) + 30, y + h + 18], fill=_hex(C.MARKER))
        d.text((x, top), t, font=f, fill=_hex(C.FG))
        y += h + 40
    return layer


def _arrow(d, start, end, width=22, color=RED):
    d.line([start, end], fill=color, width=width)
    ang = math.atan2(end[1] - start[1], end[0] - start[0])
    head = 70
    pts = [end,
           (end[0] - head * math.cos(ang - 0.45), end[1] - head * math.sin(ang - 0.45)),
           (end[0] - head * math.cos(ang + 0.45), end[1] - head * math.sin(ang + 0.45))]
    d.polygon(pts, fill=color)


def thumb_text(story):
    """Two teaser lines that never name the player or the stat."""
    L = story["leader"]
    best = min(L["rank_x"], L["rank_y"])
    if best == 1 and not story.get("tied"):
        return ["NOBODY", f"IN {story['years']} YEARS"]
    if story.get("gap"):
        return ["NOT EVEN", "CLOSE"]
    return [f"TOP {best}", f"SINCE {story['first_season']}"]


def _ink(cols, fallback=None):
    """First team color dark enough to read on the light background, skipping team oranges."""
    import colorsys
    for c in cols or ():
        if not (isinstance(c, str) and c.startswith("#") and len(c) == 7):
            continue
        r, g, b = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        hh, ss, vv = colorsys.rgb_to_hsv(r, g, b)
        if 0.2126 * r + 0.7152 * g + 0.0722 * b <= 0.55 and not (0.02 <= hh <= 0.11 and ss > 0.6 and vv > 0.6):
            return c
    return fallback or C.FG


def make(story, team_colors, out_path, lines=None):
    """Light thumbnail: the real chart as faded dots, one mystery dot circled in red, an ink teaser headline."""
    lines = lines or thumb_text(story)
    rnd = random.Random(story["id"])
    img = Image.new("RGBA", (W, H), _hex(C.BG))
    pts = story["points"]
    xs, ys = [p["x"] for p in pts], [p["y"] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    bx0, bx1, by0, by1 = 120, 860, 1560, 860
    def px(p):
        return (bx0 + (p["x"] - x0) / ((x1 - x0) or 1) * (bx1 - bx0),
                by0 + (p["y"] - y0) / ((y1 - y0) or 1) * (by1 - by0))
    lead = px(pts[0])
    # faint rays from the mystery dot, one shade darker than the paper
    rays = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rays)
    n = 18
    for i in range(n):
        a0 = 2 * math.pi * i / n + rnd.random() * 0.05
        a1 = a0 + math.pi / n * 0.55
        rd.polygon([lead, (lead[0] + 1600 * math.cos(a0), lead[1] + 1600 * math.sin(a0)),
                    (lead[0] + 1600 * math.cos(a1), lead[1] + 1600 * math.sin(a1))], fill=_hex("#E6E1D6", 255))
    img = Image.alpha_composite(img, rays.filter(ImageFilter.GaussianBlur(4)))
    d = ImageDraw.Draw(img)
    for gx in range(bx0, bx1 + 1, 164):
        d.line([(gx, by1 - 40), (gx, by0 + 40)], fill=_hex(C.GRID), width=3)
    for gy in range(int(by1), int(by0) + 1, 148):
        d.line([(bx0 - 40, gy), (bx1 + 40, gy)], fill=_hex(C.GRID), width=3)
    for p in pts[1:]:
        cx, cy = px(p)
        d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=_hex(C.FADED), outline=(255, 255, 255, 255), width=4)
    # the mystery dot
    col = _ink((team_colors or {}).get(pts[0]["team"]))
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(halo).ellipse([lead[0] - 130, lead[1] - 130, lead[0] + 130, lead[1] + 130], fill=_hex(C.MARKER, 230))
    img = Image.alpha_composite(img, halo.filter(ImageFilter.GaussianBlur(30)))
    d = ImageDraw.Draw(img)
    r = 105
    d.ellipse([lead[0] - r, lead[1] - r, lead[0] + r, lead[1] + r], fill=_hex(col), outline=(255, 255, 255, 255), width=10)
    q = _font(165)
    d.text((lead[0] - q.getlength("?") / 2, lead[1] - 128), "?", font=q, fill=(255, 255, 255, 255))
    for k in range(3):                                 # hand-drawn red circle
        jr = 172 + k * 6
        d.arc([lead[0] - jr - 12, lead[1] - jr + 4, lead[0] + jr + 6, lead[1] + jr - 6], start=rnd.randint(-30, 0),
              end=rnd.randint(330, 380), fill=_hex(RED), width=12)
    badge = Image.open(C.ROOT / "assets" / "brand" / "badge_512.png").convert("RGBA").resize((470, 470), Image.LANCZOS)
    img.alpha_composite(badge.rotate(-8, resample=Image.BICUBIC, expand=True), (40, 1360))
    d = ImageDraw.Draw(img)
    _arrow(d, (520, 1420), (lead[0] - 160, lead[1] + 160))
    # sticker with the rank (teases without saying what it's for)
    L = story["leader"]
    best = min(L["rank_x"], L["rank_y"])
    st = Image.new("RGBA", (440, 170), (0, 0, 0, 0))
    sd = ImageDraw.Draw(st)
    sd.rectangle([0, 0, 439, 169], fill=_hex(YELLOW), outline=_hex(C.FG), width=8)
    f = _font(92)
    t = f"#{best} OF {story['n_hist']}"
    while f.getlength(t) > 400:
        f = _font(f.size - 6)
    sd.text(((440 - f.getlength(t)) / 2, 85 - (f.getbbox(t)[1] + f.getbbox(t)[3]) / 2), t, font=f, fill=_hex(C.FG))
    st = st.rotate(7, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(st, (W - st.width - 30, 1640))
    tl = _text_layer(lines, [250, 190], W - 80).rotate(3, resample=Image.BICUBIC, expand=False)
    img.alpha_composite(tl, (0, 70))
    img.convert("RGB").save(out_path, "JPEG", quality=90, optimize=True)
    return out_path


def _stroke_text(img, xy, text, size, fill, stroke=0, anchor="la", shadow=False, max_w=None):
    f = _font(size)
    while max_w and f.getlength(text) > max_w and size > 40:
        size -= 4; f = _font(size)
    ImageDraw.Draw(img).text(xy, text, font=f, fill=_hex(fill), anchor=anchor,
                             stroke_width=stroke, stroke_fill=_hex(C.BG) if stroke else None)
    return f


def make_episode(ep, team_colors, out_path):
    """Horizontal 1280x720 thumbnail for the weekly episode: WEEK N / BY THE NUMBERS and one huge mystery number."""
    w2, h2 = 1280, 720
    rnd = random.Random(ep["id"])
    segs = {s["kind"]: s for s in ep["segments"]}
    if "open" in segs:
        big, sticker = f"{segs['open']['winner']['pts']:g}", "POINTS?!"
    else:
        s = next(x["story"] for x in ep["segments"] if x["kind"] == "story")
        big, sticker = f"#{min(s['leader']['rank_x'], s['leader']['rank_y'])}", f"OF {s['n_hist']}"
    img = Image.new("RGBA", (w2, h2), _hex(C.BG))
    cx, cy = 905, 330
    # a row of faded bars with one orange giant: reads as "stats" at a glance
    d = ImageDraw.Draw(img)
    base, n = 700, 22
    for i in range(n):
        x = 20 + i * 57
        hgt = 300 if abs(x + 22 - cx) < 30 else rnd.randint(40, 150)
        d.rectangle([x, base - hgt, x + 44, base + 20], fill=_hex(C.ACCENT) if hgt == 300 else _hex("#E2DDD2"))
    # left: the show name, ink, with BY THE NUMBERS on a highlighter band
    _stroke_text(img, (40, 40), f"WEEK {ep['week']}", 190, C.FG)
    f = _font(100)
    d = ImageDraw.Draw(img)
    for y, t in ((255, "BY THE"), (360, "NUMBERS")):
        bb = d.textbbox((44, y), t, font=f)
        d.rectangle([bb[0] - 14, bb[1] - 10, bb[2] + 14, bb[3] + 10], fill=_hex(C.MARKER))
        d.text((44, y), t, font=f, fill=_hex(C.FG))
    # right: the mystery number with a red circle
    halo = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
    ImageDraw.Draw(halo).ellipse([cx - 210, cy - 150, cx + 210, cy + 150], fill=_hex(C.BG, 235))
    img = Image.alpha_composite(img, halo.filter(ImageFilter.GaussianBlur(40)))
    _stroke_text(img, (cx, cy), big, 250, C.FG, anchor="mm", max_w=480)
    d = ImageDraw.Draw(img)
    for k in range(3):
        jr = 255 + k * 5
        d.arc([cx - jr - 10, cy - jr * 0.66, cx + jr + 4, cy + jr * 0.66], start=rnd.randint(-30, 0), end=rnd.randint(330, 380),
              fill=_hex(RED), width=10)
    st = Image.new("RGBA", (330, 110), (0, 0, 0, 0))
    sd = ImageDraw.Draw(st)
    sd.rectangle([0, 0, 329, 109], fill=_hex(YELLOW), outline=_hex(C.FG), width=7)
    f = _font(70)
    while f.getlength(sticker) > 290:
        f = _font(f.size - 4)
    sd.text((165, 55), sticker, font=f, fill=_hex(C.FG), anchor="mm")
    st = st.rotate(-7, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(st, (cx + 40, cy + 150))
    badge = Image.open(C.ROOT / "assets" / "brand" / "badge_512.png").convert("RGBA").resize((190, 190), Image.LANCZOS)
    img.alpha_composite(badge.rotate(-8, resample=Image.BICUBIC, expand=True), (500, 480))
    img.convert("RGB").save(out_path, "JPEG", quality=92, optimize=True)
    return out_path
