"""Reusable shots for the.floor.below. Each function returns the settings of one beat, so an episode is mostly a script plus a shot list.

    SHOTS = [face("you", mood="fear", bg=PL.home, cam="crash"), crowd(CAST, bg=PL.bowl), ...]
"""
import json
import math
import random
from pathlib import Path

import cairocffi as cairo

from pipeline import voice as V
from . import elevator as lift, ink as I, kit as K, places as PL
from .ink import brush, g, light, person, shape
from .places import blob, fill, grad

W, H = 1080, 1920


def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


MOOD = {  # start -> end
    "calm": (dict(opn=0.95, smile=0.0, brow=0.1), dict(opn=1.05, smile=0.0, brow=0.2)),
    "happy": (dict(opn=1.05, smile=0.6, brow=0.3), dict(opn=1.25, smile=1.05, brow=0.4)),
    "fear": (dict(opn=1.05, smile=-0.4, brow=0.5), dict(opn=1.45, smile=-0.5, brow=1.0)),
    "scream": (dict(opn=1.2, smile=-0.3, brow=0.6, mouth_open=0.3), dict(opn=1.45, smile=-0.2, brow=1.0, mouth_open=1.0)),
    "sick": (dict(opn=0.7, smile=-0.7, brow=0.6), dict(opn=0.45, smile=-0.8, brow=0.7, mouth_open=0.35)),
    "sleep": (dict(opn=0.05, smile=0.0), dict(opn=0.05, smile=0.0)),
    "wake": (dict(opn=0.05, smile=0.0), dict(opn=1.3, smile=-0.2, brow=0.5)),
    "dead": (dict(opn=0.35, smile=-0.2, mouth_open=0.12), dict(opn=0.35, smile=-0.2, mouth_open=0.12)),
    "grin": (dict(opn=1.2, smile=0.9, mouth_open=0.2), dict(opn=1.4, smile=1.3, mouth_open=0.6)),
}


def mood(m, u):
    a, b = MOOD[m]
    return {k: a.get(k, 0.0) + (b.get(k, 0.0) - a.get(k, 0.0)) * u for k in set(a) | set(b)}


def shot(scene, bg=None, **k):
    return dict(scene=scene, **({"bg": bg} if bg else {}), **k)


# ------------------------------------------------------------------ people
def face(who, m="fear", bg=None, look=None, glow=0.0, col=I.BLUE, extra=None, size=2.6, **k):
    def s(c, t, d):
        u = ease(t / d)
        lk = look or ((0, 0) if t > d * 0.45 else (0.85, 0.15))
        person(c, who, 540, 600 + 315 * size, size, legs=False, look=lk, glow=glow, col=col, tilt=0.04 * math.sin(t), **mood(m, u))
        if extra:
            extra(c, t, d)
    return shot(s, bg or PL.rays, **{**dict(pitch=10.5, cam="crash", pool=(540, 700, 850, 0.7)), **k})


def one(who, m="calm", bg=None, x=540, y=760, s=1.25, arms="down", facing="front", look=(0, 0), glow=0.0, col=I.BLUE, tilt=0.0, extra=None, before=None, legs=True, **k):
    def f(c, t, d):
        if before:
            before(c, t, d)
        u = ease(t / d)
        kw = mood(m, u) if facing == "front" else {}
        person(c, who, x, y, s, facing, arms=arms, look=look, glow=glow, col=col, tilt=tilt * (0.4 + 0.6 * u), legs=legs, **kw)
        if extra:
            extra(c, t, d)
    return shot(f, bg, **k)


def group(people, m="calm", bg=None, look=(0, 0), glow=0.0, col=I.BLUE, extra=None, facing="front", turn=False, **k):
    """people = [(who, x, y, size, tilt)], far ones first. turn = they all look at us halfway through."""
    def f(c, t, d):
        u = ease(t / d)
        for who, x, y, s, tl in people:
            lk = look if not turn else ((0, 0) if t > d * 0.5 else ((540 - x) / 450, 0.7))
            kw = dict(mood(m, u), look=lk, glow=glow, col=col) if facing == "front" else {}
            person(c, who, x, y, s, facing, tilt=tl * (0.5 + 0.5 * u), shade=1 if x > 540 else -1, **kw)
        if extra:
            extra(c, t, d)
    return shot(f, bg, **k)


def lying(c, who, x, y, s, flip=1, m="dead", glow=0.0, col=I.BLUE):
    """Somebody on the ground."""
    c.save(); c.translate(x, y); c.scale(s * flip, s); c.rotate(-1.5)
    person(c, who, 0, 0, 1.0, arms="limp", look=(0, 0), glow=glow, col=col, **mood(m, 1))
    c.restore()


_SP = {}


def sprite(who, kind, col):
    key = (json.dumps(who, sort_keys=True), kind, col, I._boil[0] % 3)
    if key not in _SP:
        sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 420, 1000)
        L, I.LIGHTS[0] = I.LIGHTS[0], None
        if kind == "back":
            person(cairo.Context(sf), who, 210, 300, 0.62, "back")
        else:
            person(cairo.Context(sf), who, 210, 300, 0.62, **{"stare": dict(opn=1.25), "yell": dict(opn=1.2, mouth_open=0.9, brow=-0.7), "sick": dict(opn=0.6, smile=-0.8, brow=0.6),
                                                              "awe": dict(opn=1.35, mouth_open=0.25, brow=0.8, glow=0.7, col=col)}[kind])
        I.LIGHTS[0] = L
        _SP[key] = sf
    return _SP[key]


def crowd(cast, kind="stare", bg=None, y0=640, rows=5, dy=170, col=I.BLUE, extra=None, seed=2, n0=8, **k):
    ppl = list(cast.values())
    def f(c, t, d):
        r = random.Random(seed)
        for q in range(rows if not I.HIDE[0] else 0):
            s, n = 0.62 + 0.13 * q, int(n0 - q * 0.8)
            for i in range(n + 1):
                x = (i + (0.5 if q % 2 else 0)) * W / (n - 0.4) + r.uniform(-14, 14)
                c.save(); c.translate(x, y0 + q * dy + 4 * math.sin(t * 1.7 + i * 2 + q)); c.scale(s, s)
                c.set_source_surface(sprite(r.choice(ppl), kind, col), -210, -300); c.paint(); c.restore()
            c.save()
            if I.LIGHTS[0] is not None:
                c.set_operator(cairo.OPERATOR_ATOP)
            c.set_source_rgba(0.02, 0.02, 0.025, 0.20 if q < rows - 1 else 0); c.paint(); c.restore()
        if extra:
            extra(c, t, d)
    return shot(f, bg, **{**dict(shadow=(20, -10, 1.02), pool=(540, 500, 1500, 1.2)), **k})


def empty(bg, extra=None, **k):
    """Nobody. Just the place (and whatever extra draws)."""
    return shot(lambda c, t, d: extra(c, t, d) if extra else None, bg, **k)


def dark_head(c, x, y, s, tilt=0.0, long=False):
    from .episodes.goiania import dark_head as f
    f(c, x, y, s, "long" if long else "short", tilt)


def behind(who=None, x=905, y=1330, s=1.8, long=False):
    """fg: the back of somebody's head close to the lens."""
    return lambda c, t, d: dark_head(c, x, y, s, -0.05, long)


def f_window(c, t, d):
    """fg: we are inside, looking out through a window."""
    c.set_source_rgb(0.012, 0.012, 0.014)
    for r in ((-200, -200, 1500, 330), (-200, 1560, 1500, 700), (-200, -200, 290, 2400), (990, -200, 400, 2400), (520, -200, 44, 2400), (-200, 760, 1500, 40)):
        c.rectangle(*r); c.fill()


# ------------------------------------------------------------------ things that move
def fire(c, x, y, w, h, t, col, n=9, seed=1):
    light(c, x, y - h * 0.4, max(w, h) * 1.3, col, 0.75)
    for layer, (k, v) in enumerate(((1.0, 0.55), (0.68, 0.85), (0.36, 1.0))):
        for i in range(n):
            q = random.Random(int(t * 12) * 31 + i * 7 + layer * 101 + seed)
            px = x + (i / (n - 1) - 0.5) * w * (0.6 + 0.4 * k)
            hh = h * k * q.uniform(0.55, 1.1) * (1 - 0.55 * abs(i / (n - 1) - 0.5) * 2)
            b = w / n * 1.05
            pal = tuple(min(1.0, col[j] * (0.55 + 0.45 * v) + (0.42 * layer if j < 2 else 0.12 * layer)) for j in range(3))
            shape(c, [(px - b, y), (px - b * 0.8, y - hh * 0.4), (px - b * 0.2, y - hh * 0.65), (px + q.uniform(-b, b) * 0.6, y - hh), (px + b * 0.4, y - hh * 0.5), (px + b, y - hh * 0.25), (px + b, y)], pal, 0, salt=i)


def smoke(c, x, y, w, h, t, v=0.35, n=26, seed=3, lean=0.35, a=0.42):
    r = random.Random(seed)
    for k in range(n):
        u = (r.random() + t * r.uniform(0.07, 0.13)) % 1
        q = w * (0.35 + 1.5 * u) * r.uniform(0.7, 1.2)
        blob(c, x + h * lean * u + math.sin(u * 7 + k) * w * 0.35, y - h * u, q, v * r.uniform(0.6, 1.4), a * (1 - u) ** 0.6, 0.85)


def mist(c, t, y0, y1, v=0.85, n=30, seed=4, a=0.34, drift=60):
    """Fog lying between y0 and y1."""
    r = random.Random(seed)
    for k in range(n):
        x = (r.uniform(-300, W + 300) + t * drift * r.uniform(0.4, 1.4)) % (W + 600) - 300
        blob(c, x, r.uniform(y0, y1), r.uniform(150, 360), v * r.uniform(0.75, 1.1), a * r.uniform(0.6, 1.1), 0.42)


def snow(c, t, n=150, seed=5):
    r = random.Random(seed)
    for k in range(n):
        q = r.uniform(3, 11)
        x, y = (r.uniform(0, W) + 50 * math.sin(t * 0.8 + k) + t * 40) % W, (r.uniform(0, H) + t * r.uniform(150, 330)) % H
        c.arc(x, y, q, 0, 7); c.set_source_rgba(0.96, 0.96, 0.97, 0.95); c.fill()


def rain(c, t, n=130, seed=6):
    r = random.Random(seed)
    for k in range(n):
        x, y, L = r.uniform(-60, W + 60), (r.uniform(0, H) + t * 1900 * r.uniform(0.8, 1.2)) % (H + 200) - 100, r.uniform(60, 170)
        brush(c, [(x, y), (x - L * 0.06, y + L / 2), (x - L * 0.12, y + L)], r.uniform(3, 6), g(0.75), j=0)


def fallen(kind, n, v=0.2):
    """extra: small dark things raining down and lying still (flies, crows)."""
    def f(c, t, d):
        r = random.Random(11)
        for k in range(n):
            x, yg, q = r.uniform(30, W - 30), r.uniform(1230, 1800), r.uniform(0.7, 1.25)
            t0 = r.uniform(-0.5, d * 0.7)
            y = min(yg, -100 + max(0, t - t0) * 1900) if t > t0 else -200
            if y > -150:
                kind(c, x, y, q * (0.55 + 0.75 * (yg - 1200) / 600), r.uniform(0, 6.3) if y >= yg else t * 7 + k, y >= yg)
    return f


# ------------------------------------------------------------------ animals and props
def fly(c, x, y, s, a, down):
    c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s)
    for sx in (-1, 1):
        shape(c, [(0, -4), (sx * 34, -26), (sx * 40, -6), (sx * 12, 4)], g(0.7), 3, salt=sx)
        for k in range(3):
            brush(c, [(0, k * 7 - 4), (sx * 16, k * 10 - 14), (sx * 25, k * 12 - 24)], 3, g(0.6))
    shape(c, [(0, -26), (12, -10), (13, 14), (0, 30), (-13, 14), (-12, -10)], g(0.16), 4)
    c.arc(0, -26, 9, 0, 7); c.set_source_rgb(*g(0.3)); c.fill()
    c.restore()


def crow(c, x, y, s, a, down):
    c.save(); c.translate(x, y); c.rotate(a if not down else 0.4 * math.sin(a)); c.scale(s * 1.9, s * 1.9 * (0.75 if down else 1))
    for sx in (-1, 1):
        shape(c, [(0, -16), (sx * 60, -50), (sx * 128, -34), (sx * 104, -14), (sx * 112, 4), (sx * 80, 2), (sx * 78, 20), (sx * 48, 12), (0, 24)], g(0.20), 4, smooth=False, salt=sx)
        for k in range(3):
            brush(c, [(sx * 26, -10 + k * 8), (sx * 62, -22 + k * 9), (sx * 98, -26 + k * 12)], 3, g(0.55))
    shape(c, [(0, -44), (17, -26), (20, 10), (10, 46), (0, 78), (-10, 46), (-20, 10), (-17, -26)], g(0.13), 4)
    shape(c, [(-9, -46), (0, -82), (9, -46)], g(0.55), 3, smooth=False)
    for sx in (-1, 1):
        c.arc(sx * 7, -34, 4, 0, 7); c.set_source_rgb(*g(0.95)); c.fill()
    c.restore()


def fish(c, x, y, s, t=0, k=0):
    c.save(); c.translate(x, y + 6 * math.sin(t * 2 + k)); c.scale(s, s * 0.8); c.rotate(0.12 * math.sin(k * 3))
    shape(c, [(-120, 0), (-70, -34), (10, -44), (80, -24), (112, 0), (80, 22), (10, 40), (-70, 30)], g(0.72), 5)
    shape(c, [(104, 0), (166, -44), (150, 0), (166, 40)], g(0.5), 5, smooth=False)
    for q in range(5):
        brush(c, [(-40 + q * 28, -28), (-28 + q * 28, 0), (-42 + q * 28, 26)], 4, g(0.3))
    c.arc(-84, -8, 13, 0, 7); c.set_source_rgb(*g(0.97)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(4); c.stroke()
    for a in (0.78, 2.35):
        c.move_to(-84 - 8 * math.cos(a), -8 - 8 * math.sin(a)); c.line_to(-84 + 8 * math.cos(a), -8 + 8 * math.sin(a))
    c.stroke(); c.restore()


def cow(c, x, y, s, flip=1):
    """On its side, legs straight out."""
    c.save(); c.translate(x, y); c.scale(s * flip, s)
    for k, (a, b, dx) in enumerate(((-150, 40, -30), (-96, 52, 60), (110, 52, 70), (170, 36, 150))):      # stiff, flat along the ground
        I.limb(c, [(a, 40), (a + dx * 0.55, 40 + b), (a + dx * 1.3 + 40, 66 + b)], 38, 22, g(0.42), k, 5)
        shape(c, [(a + dx * 1.3 + 30, 54 + b), (a + dx * 1.3 + 64, 58 + b), (a + dx * 1.3 + 60, 84 + b), (a + dx * 1.3 + 28, 82 + b)], g(0.08), 4, smooth=False)
    shape(c, [(-230, -10), (-190, -104), (-60, -146), (90, -140), (210, -100), (256, -20), (226, 52), (80, 84), (-110, 80), (-210, 50)], g(0.72), 7)
    for px, py, q in ((-90, -70, 60), (60, -20, 74), (170, -60, 40)):
        shape(c, [(px + math.cos(a) * q * (1 + 0.25 * math.sin(a * 3 + px)), py + math.sin(a) * q * 0.7) for a in [m * 0.785 for m in range(8)]], g(0.12), 0, salt=px)
    c.translate(0, 46)                                       # the head is down on the grass
    shape(c, [(-220, -80), (-300, -60), (-388, -14), (-404, 30), (-352, 48), (-268, 36), (-204, 0)], g(0.66), 6)
    for q in (0, 1):
        brush(c, [(-276 + q * 26, -62), (-290 + q * 40, -110), (-262 + q * 52, -138)], 13, g(0.85), taper=0.6)
    shape(c, [(-250, -40), (-206, -84), (-196, -44)], g(0.4), 4)
    for a in (-1, 1):
        brush(c, [(-332, -14 - a * 12), (-318, -14), (-304, -14 + a * 12)], 7)
    brush(c, [(-392, 26), (-372, 34), (-340, 30)], 6)
    brush(c, [(-352, 48), (-366, 66), (-384, 62)], 12, g(0.8))
    brush(c, [(250, -70), (320, -40), (380, -46)], 11, g(0.5))
    c.restore()


def cat(c, x, y, s, t=0.0, shake=0.0, v=0.24, eye=None):
    """Sitting cat, facing us. shake 0..1 = convulsing."""
    q = random.Random(int(t * 15) * 7 + 3)
    j = lambda a: q.uniform(-a, a) * shake
    c.save(); c.translate(x + j(16), y + j(12)); c.scale(s, s); c.rotate(j(0.16))
    brush(c, [(110, 190), (230, 150 + j(60)), (250 + j(50), 10), (196 + j(70), -60)], 40, g(v), taper=0.35)
    shape(c, [(0, -60), (84, -20), (128, 110), (120, 230), (0, 250), (-120, 230), (-128, 110), (-84, -20)], g(v), 7)
    for sx in (-1, 1):
        I.limb(c, [(sx * 44, 60), (sx * (54 + j(40)), 160), (sx * (50 + j(60)), 246)], 54, 44, g(v * 1.25), sx, 6)
    c.save(); c.rotate(j(0.5))
    for sx in (-1, 1):
        shape(c, [(sx * 34, -190), (sx * 98, -270), (sx * 112, -140)], g(v), 7, smooth=False)
        shape(c, [(sx * 54, -188), (sx * 90, -236), (sx * 96, -160)], g(v * 2.2), 0, smooth=False)
    shape(c, [(0, -214), (84, -196), (122, -124), (92, -52), (0, -26), (-92, -52), (-122, -124), (-84, -196)], g(v), 7)
    for sx in (-1, 1):
        shape(c, [(sx * 18, -120), (sx * 50, -152), (sx * 88, -128), (sx * 54, -96)], eye or g(0.93), 5)
        shape(c, [(sx * 54, -146), (sx * (61 + 8 * shake), -124), (sx * 54, -102), (sx * (47 - 8 * shake), -124)], g(0.0), 0)
        for m in range(3):
            brush(c, [(sx * 30, -76 + m * 8), (sx * 92, -86 + m * 16), (sx * 150, -92 + m * 26)], 3, g(0.8), taper=0.5)
        brush(c, [(0, -70), (sx * 14, -56), (sx * 34, -62)], 5, g(0.7))
    shape(c, [(-12, -86), (12, -86), (0, -70)], g(0.6), 3, smooth=False)
    if shake > 0.4:
        shape(c, [(-26, -62), (26, -62), (16, -30), (-16, -30)], g(0.0), 5)
        for sx in (-1, 1):
            shape(c, [(sx * 20, -62), (sx * 8, -62), (sx * 14, -42)], g(0.95), 0, smooth=False)
    c.restore(); c.restore()


def ship(c, x, y, s, flip=1, v=0.30):
    c.save(); c.translate(x, y); c.scale(s * flip, s)
    shape(c, [(-420, -60), (430, -84), (392, 60), (340, 120), (-350, 120), (-400, 50)], g(v), 8, smooth=False)
    shape(c, [(-404, 40), (396, 40), (340, 120), (-350, 120)], g(v * 0.35), 0, smooth=False)
    shape(c, [(-190, -72), (90, -76), (90, -170), (-190, -166)], g(v * 1.7), 6, smooth=False)
    shape(c, [(-130, -166), (40, -170), (40, -230), (-130, -226)], g(v * 2.1), 6, smooth=False)
    shape(c, [(-70, -228), (-10, -230), (-4, -370), (-66, -370)], g(v * 0.8), 6, smooth=False)
    shape(c, [(-67, -330), (-5, -330), (-4, -300), (-68, -300)], g(0.85), 3, smooth=False)
    for m in (-290, 240):
        brush(c, [(m, -70), (m + 4, -260), (m, -430)], 15, g(0.55), taper=0.1)
        for q in (-1, 1):
            brush(c, [(m, -410), (m + q * 60, -240), (m + q * 120, -78)], 4, g(0.5), taper=0.1)
    for k in range(9):
        c.arc(-300 + k * 74, -8, 11, 0, 7); c.set_source_rgb(*g(0.85)); c.fill()
    c.restore()


def casket(c, x, y, s, v=0.5):
    c.save(); c.translate(x, y); c.scale(s, s)
    shape(c, [(-190, 40), (190, 40), (240, 10), (240, 74), (190, 110), (-190, 110), (-240, 74), (-240, 10)], g(v * 0.4), 6, smooth=False)
    shape(c, [(-190, -60), (190, -60), (240, 10), (190, 44), (-190, 44), (-240, 10)], g(v), 7, smooth=False)
    shape(c, [(-150, -40), (150, -40), (186, 6), (150, 26), (-150, 26), (-186, 6)], g(v * 0.8), 5, smooth=False)
    c.restore()


def sheeted(c, x, y, s, v=0.78):
    """A body under a sheet, feet toward us."""
    c.save(); c.translate(x, y); c.scale(s, s)
    shape(c, [(-92, 70), (-104, -30), (-88, -150), (-60, -250), (-34, -306), (34, -306), (60, -250), (88, -150), (104, -30), (92, 70), (0, 92)], g(v), 7)
    shape(c, [(-60, 40), (-52, -26), (-20, -34), (0, 6), (20, -34), (52, -26), (60, 40), (0, 60)], g(v * 0.72), 5)
    for k in range(6):
        brush(c, [(-70 + k * 28, 60), (-60 + k * 24, -80), (-40 + k * 16, -230)], 5, g(v * 0.4), salt=k)
    shape(c, [(-26, -262), (0, -284), (26, -262), (18, -232), (-18, -232)], g(v * 0.82), 4)
    c.restore()


def house(c, x, y, w, h, v=0.35, lit=0.0, col=None, crack=False):
    shape(c, [(x, y), (x, y - h), (x + w / 2, y - h - w * 0.42), (x + w, y - h), (x + w, y)], g(v), 7, smooth=False, salt=int(x))
    brush(c, [(x - 12, y - h + 6), (x + w / 2, y - h - w * 0.45), (x + w + 12, y - h + 6)], 14, g(v * 0.35), taper=0.1)
    for k in range(5):
        brush(c, [(x + 6, y - h * k / 5 - 12), (x + w / 2, y - h * k / 5 - 9), (x + w - 6, y - h * k / 5 - 12)], 3, g(v * 0.45), taper=0.1)
    q = (lambda: g(0.03)) if not lit else (lambda: tuple(0.05 + lit * z for z in (col or (0.95, 0.9, 0.8))))
    for wx in (0.16, 0.62):
        shape(c, [(x + w * wx, y - h * 0.86), (x + w * (wx + 0.22), y - h * 0.86), (x + w * (wx + 0.22), y - h * 0.56), (x + w * wx, y - h * 0.56)], q(), 6, smooth=False)
    shape(c, [(x + w * 0.38, y), (x + w * 0.38, y - h * 0.42), (x + w * 0.62, y - h * 0.42), (x + w * 0.62, y)], g(v * 0.4), 6, smooth=False)


def words(txt, size=120, y=360, col=(0.98, 0.98, 0.98), t0=0.0, sub="", font="Anton"):
    """over: something written on the screen."""
    def f(c, t):
        if t < t0:
            return
        z = size * min(0.62, 760 / max(1.0, K.text_width(c, txt, size, font, False)))      # smaller, and clear of TikTok's own buttons (noir.SAFE_TOP)
        s = (1.25 - 0.25 * ease((t - t0) / 0.12)) * z / size
        c.save(); c.translate(540, max(y, 285 + 0.88 * z)); c.scale(s, s)
        K.text(c, txt, 0, 0, size, col, font, bold=False, outline=24, ink=(0, 0, 0))
        if sub:
            K.text(c, sub, 0, size * 0.62, size * 0.36, (0.97, 0.97, 0.97), font, bold=False, outline=16, ink=(0, 0, 0))
        c.restore()
    return f


def headline(lines, col, until=4.6):
    """over: what the video is about, on screen from the very first frame, so a stranger knows within a second why to stay."""
    def f(c, t):
        if t > until:
            return
        n, a = len(lines), 1.0 - ease((t - until + 0.25) / 0.25)
        c.push_group()
        for k, l in enumerate(lines):
            K.text(c, l, 540, 1290 - (n - 1 - k) * 138, 122 if len(l) < 20 else 108, col if k == n - 1 else (0.99, 0.99, 0.99), "Anton", bold=False, outline=30, ink=(0, 0, 0))
        c.pop_group_to_source(); c.paint_with_alpha(a)
    return f


def search(q):
    def f(c, t):
        c.save(); c.translate(540, 1275); c.scale(0.80, 0.80)
        K.rrect(c, -440, -78, 880, 156, 78); K.paint(c, (0.95, 0.95, 0.95), 9, ink=(0, 0, 0))
        c.arc(-360, -8, 27, 0, 7); c.set_source_rgb(0, 0, 0); c.set_line_width(9); c.stroke()
        c.move_to(-341, 13); c.line_to(-318, 38); c.stroke()
        size = min(72, 72 * 680 / max(1, K.text_width(c, q, 72, "Inter", True)))
        K.text(c, q[:int(max(0, t - 0.1) * 16)], -285, 24, size, (0, 0, 0), "Inter", bold=True, align="left")
        c.restore()
    return f


# ------------------------------------------------------------------ more places
def lake(c, red=0.0):
    PL.sky(c, 0.02, 0.30, 820, moon=(800, 270, 66), seed=6, clouds=24)
    for k, (y, h, v) in enumerate(((800, 330, 0.10), (850, 240, 0.17))):
        r = random.Random(k + 4)
        shape(c, [(-80, y + 120)] + [(x, y - h * (0.35 + 0.65 * abs(math.sin(x * 0.004 + k * 1.3))) * r.uniform(0.85, 1.1)) for x in range(-80, 1200, 128)] + [(1160, y + 120)], g(v), 6)
    grad(c, 0, 850, 0, 1500, 0.22, 0.05, [(-60, 860), (W + 60, 860), (W + 60, 1500), (-60, 1500)])
    r = random.Random(9)
    for k in range(60):
        y = 875 + (k / 60) ** 1.4 * 560; x = r.uniform(-40, W)
        brush(c, [(x, y), (x + 50 + k, y + 4), (x + 110 + 2 * k, y)], 3 + k * 0.07, g(0.42 if abs(x + 60 - 800) < 220 else 0.20), salt=k)
    shape(c, [(-60, 1430), (260, 1390), (620, 1450), (1140, 1400), (1140, H + 60), (-60, H + 60)], g(0.08), 8)
    for k in range(40):
        x, y = r.uniform(-20, W), r.uniform(1440, 1860)
        for m in range(4):
            brush(c, [(x + m * 12, y), (x + m * 15 - 8, y - 40), (x + m * 22 - 22, y - 78)], 6, g(0.26), salt=m)


def _hut(c, x, y, s, v):
    c.save(); c.translate(x, y); c.scale(s, s)
    shape(c, [(-140, 0), (-140, -170), (140, -170), (140, 0)], g(v), 7, smooth=False)
    shape(c, [(-36, 0), (-36, -128), (36, -128), (36, 0)], g(0.0), 6, smooth=False)
    shape(c, [(-190, -150), (0, -390), (190, -150)], g(v * 1.5), 8, smooth=False)
    r = random.Random(int(x))
    for k in range(26):
        a = r.uniform(-1, 1)
        brush(c, [(a * 26, -372), (a * 100, -262), (a * 184, -146)], 5, g(v * r.choice((0.4, 2.2))), salt=k)
    c.restore()


def huts(c):
    PL.sky(c, 0.02, 0.22, 900, seed=8, clouds=20)
    shape(c, [(-80, 1000), (140, 720), (420, 640), (700, 760), (1160, 560), (1160, 1100), (-80, 1100)], g(0.10), 6)
    grad(c, 0, 960, 0, H, 0.17, 0.05, [(-60, 980), (W + 60, 940), (W + 60, H + 60), (-60, H + 60)])
    for x, y, s, v in ((560, 1010, 0.55, 0.15), (250, 1060, 0.8, 0.20), (900, 1090, 1.0, 0.25)):
        _hut(c, x, y, s, v)
    PL.tree(c, 60, 1180, 190, -1.5, 34, random.Random(3))


def hutroom(c):
    b = PL.Box(540, 800, 800, 1000, 1150, 2.0)
    b.shell(c, 0.24, 0.17, 0.20, 0.12, 0.27, 0.6)
    q0, q1 = b.p(-1, -1, b.Z), b.p(1, 1, b.Z)
    r = random.Random(3)
    for k in range(60):
        x, y = r.uniform(q0[0], q1[0]), r.uniform(q0[1], q1[1])
        blob(c, x, y, r.uniform(20, 90), r.choice((0.0, 0.5)), 0.3)
    shape(c, [(640, 1375), (640, 720), (860, 720), (860, 1375)], g(0.0), 10, smooth=False)
    for k in range(12):
        x = q0[0] + (q1[0] - q0[0]) * k / 11
        shape(c, [(x - 13, q0[1] - 30), (x + 13, q0[1] - 30), (x + 13, q0[1] + 20), (x - 13, q0[1] + 20)], g(0.4), 4, smooth=False)
    b.edges(c, 6)
    shape(c, [(230, 640), (380, 640), (380, 652), (230, 652)], g(0.5), 4, smooth=False)
    for k in range(3):
        shape(c, [(246 + k * 46, 640), (242 + k * 46, 596), (272 + k * 46, 596), (270 + k * 46, 640)], g(0.4 + 0.15 * k), 4, smooth=False)


def pasture(c):
    PL.sky(c, 0.20, 0.50, 780, seed=14, clouds=26)
    shape(c, [(-80, 860), (200, 660), (520, 740), (820, 600), (1160, 720), (1160, 1000), (-80, 1000)], g(0.20), 6)
    grad(c, 0, 820, 0, H, 0.30, 0.10, [(-60, 850), (400, 820), (W + 60, 860), (W + 60, H + 60), (-60, H + 60)])
    r = random.Random(5)
    for k in range(80):
        y = r.uniform(900, 1880); x = r.uniform(-20, W); q = (y - 700) / 900
        for m in range(3):
            brush(c, [(x + m * 12 * q, y), (x + m * 14 * q - 6, y - 30 * q), (x + m * 20 * q - 14, y - 58 * q)], 5 * q + 1, g(0.45), salt=m)


def under(c):
    """A cut through the ground: the town on top, the coal below."""
    PL.sky(c, 0.05, 0.30, 560, seed=3, clouds=14)
    for k in range(5):
        house(c, 40 + k * 215, 560, 150, 130, 0.30 + 0.05 * (k % 2))
    grad(c, 0, 555, 0, H, 0.24, 0.06, [(-60, 560), (W + 60, 556), (W + 60, H + 60), (-60, H + 60)])
    r = random.Random(8)
    for row in range(9):
        y = 650 + row * 150
        pts = [(x, y + 40 * math.sin(x * 0.005 + row) + r.uniform(-12, 12)) for x in range(-80, 1200, 116)]
        brush(c, pts, 9, g(0.02), taper=0.05)
        for k in range(9):
            x, yy = r.uniform(0, W), y + r.uniform(30, 110)
            q = r.uniform(10, 40)
            shape(c, [(x + math.cos(a) * q, yy + math.sin(a) * q * 0.6) for a in (0, 1.2, 2.5, 3.7, 5.0)], g(r.uniform(0.10, 0.36)), 4, smooth=False, salt=k)
    shape(c, [(-80, 1150), (300, 1090), (700, 1170), (1160, 1100), (1160, 1330), (700, 1400), (300, 1320), (-80, 1380)], g(0.03), 8)


def street(c, snowy=False, ruin=False):
    b = PL.Box(560, 760, 760, 900, 1000, 6.0)
    PL.sky(c, 0.05, 0.32, 820, seed=10, clouds=22)
    base = 0.62 if snowy else 0.20
    grad(c, 0, 900, 0, H, base * 0.7, base, [(-60, 900), (W + 60, 900), (W + 60, H + 60), (-60, H + 60)])
    r = random.Random(5)
    for z in (5.4, 3.9, 2.8, 2.0, 1.42):
        for sx in (-1, 1):
            if ruin and r.random() < 0.72:
                x, y = b.p(sx * 0.95, 1, z)
                for k in range(16):
                    q = r.uniform(30, 120) / z * 2
                    a = r.uniform(-0.9, 0.9)
                    px, py = x + r.uniform(-200, 200) / z * 2, y - r.uniform(0, 130) / z * 2
                    shape(c, [(px - q, py - q * a), (px + q, py + q * a), (px + q, py + q * a + 14), (px - q, py - q * a + 14)], g(r.uniform(0.15, 0.6)), 4, smooth=False, salt=k)
                continue
            x, y = b.p(sx * 1.0, 1, z)
            w, h = 460 / z, 470 / z
            house(c, x - (w if sx < 0 else 0) , y - 40 / z, w, h, 0.20 + 0.10 / z)
            if snowy:
                xx = x - (w if sx < 0 else 0)
                brush(c, [(xx - 12, y - 40 / z - h), (xx + w / 2, y - 40 / z - h - w * 0.46), (xx + w + 12, y - 40 / z - h)], 30 / z + 6, g(0.92), taper=0.1)
    fill(c, [b.p(-0.42, 1, 0.8), b.p(0.42, 1, 0.8), b.p(0.42, 1, 6), b.p(-0.42, 1, 6)], 0.55 if snowy else 0.11)
    for sx in (-1, 1):
        a, e = b.p(sx * 0.42, 1, 0.8), b.p(sx * 0.42, 1, 6)
        brush(c, [a, ((a[0] + e[0]) / 2, (a[1] + e[1]) / 2), e], 8, taper=0.2)
    for z in (4.6, 2.6, 1.6):                                 # poles and wires
        x, y = b.p(0.62, 1, z); hh = 900 / z
        brush(c, [(x, y), (x + 3, y - hh / 2), (x, y - hh)], 26 / z, g(0.06), taper=0.05)
        shape(c, [(x - 70 / z, y - hh * 0.93), (x + 70 / z, y - hh * 0.93), (x + 70 / z, y - hh * 0.93 + 14 / z), (x - 70 / z, y - hh * 0.93 + 14 / z)], g(0.06), 2, smooth=False)


def s_street(c):
    street(c, snowy=True, ruin=True)


def cracked(c):
    """A road split open."""
    street(c)
    for pts, w in (([(560, 940), (600, 1080), (520, 1230), (640, 1420), (540, 1640), (660, 1960)], 60), ([(520, 1230), (380, 1300), (300, 1420)], 26), ([(640, 1420), (800, 1500), (900, 1660)], 30)):
        brush(c, pts, w * 1.5, g(0.45), taper=0.3); brush(c, pts, w, g(0.0), taper=0.3)


def harbor(c):
    PL.sky(c, 0.10, 0.52, 820, seed=15, clouds=24)
    r = random.Random(4)
    shape(c, [(-80, 850), (160, 760), (430, 720), (760, 742), (1160, 690), (1160, 900), (-80, 900)], g(0.20), 5)
    for k in range(34):
        x, y, q = r.uniform(-20, W), r.uniform(765, 850), r.uniform(18, 34)
        shape(c, [(x, y), (x, y - q), (x + q / 2, y - q * 1.5), (x + q, y - q), (x + q, y)], g(r.uniform(0.25, 0.6)), 3, smooth=False, salt=k)
    grad(c, 0, 860, 0, H, 0.24, 0.07, [(-60, 865), (W + 60, 865), (W + 60, H + 60), (-60, H + 60)])
    for k in range(90):
        y = 880 + (k / 90) ** 1.5 * 1000; x = r.uniform(-60, W)
        brush(c, [(x, y), (x + 40 + k, y + 5), (x + 90 + 2 * k, y)], 3 + k * 0.06, g(r.choice((0.10, 0.42))), salt=k)


def mill(c, day=False):
    PL.sky(c, 0.10 if day else 0.04, 0.42 if day else 0.28, 1000, seed=18, clouds=20)
    shape(c, [(-80, 1000), (200, 700), (520, 780), (900, 640), (1160, 760), (1160, 1100), (-80, 1100)], g(0.12), 6)
    for k, (x, h) in enumerate(((120, 560), (260, 640), (400, 600), (690, 700), (850, 620), (990, 660))):
        shape(c, [(x - 34, 1130), (x - 24, 1130 - h), (x + 24, 1130 - h), (x + 34, 1130)], g(0.30 + 0.05 * (k % 2)), 7, smooth=False)
        for m in range(3):
            brush(c, [(x - 27, 1160 - h + m * 40), (x, 1166 - h + m * 40), (x + 27, 1160 - h + m * 40)], 7, g(0.7 if m == 0 else 0.1), taper=0.1)
        smoke(c, x, 1130 - h, 60, 560, 0, 0.55, 16, k + 2, 0.5, 0.5)
    r = random.Random(2)
    for k in range(6):
        x, w, h = -40 + k * 190, 200, r.uniform(150, 250)
        shape(c, [(x, 1200), (x, 1200 - h), (x + w * 0.5, 1200 - h - 60), (x + w * 0.5, 1200 - h), (x + w, 1200 - h - 60), (x + w, 1200)], g(r.uniform(0.18, 0.32)), 7, smooth=False)
        for m in range(4):
            shape(c, [(x + 22 + m * 42, 1160 - h * 0.5), (x + 48 + m * 42, 1160 - h * 0.5), (x + 48 + m * 42, 1190 - h * 0.25), (x + 22 + m * 42, 1190 - h * 0.25)], g(0.75 if r.random() < 0.4 else 0.03), 4, smooth=False)
    grad(c, 0, 1190, 0, H, 0.16, 0.04, [(-60, 1195), (W + 60, 1195), (W + 60, H + 60), (-60, H + 60)])


def bay(c):
    """The mill, seen across the water it empties into."""
    mill(c, True)
    grad(c, 0, 1200, 0, H, 0.30, 0.10, [(-60, 1205), (W + 60, 1205), (W + 60, H + 60), (-60, H + 60)])
    r = random.Random(6)
    for k in range(60):
        y = 1225 + (k / 60) ** 1.4 * 640; x = r.uniform(-60, W)
        brush(c, [(x, y), (x + 60 + k, y + 5), (x + 130 + 2 * k, y)], 4 + k * 0.08, g(r.choice((0.12, 0.5))), salt=k)
    shape(c, [(700, 1130), (860, 1130), (860, 1250), (700, 1250)], g(0.36), 8, smooth=False)
    c.arc(780, 1200, 48, 0, 7); c.set_source_rgb(*g(0.0)); c.fill_preserve(); c.set_source_rgb(*g(0.6)); c.set_line_width(13); c.stroke()


def water(c):
    grad(c, 0, 0, 0, H, 0.30, 0.08)
    r = random.Random(7)
    for k in range(150):
        x, y, q = r.uniform(-60, W), r.uniform(0, H), r.uniform(60, 220)
        brush(c, [(x, y), (x + q / 2, y + r.uniform(-12, 12)), (x + q, y)], r.uniform(4, 11), g(r.choice((0.06, 0.14, 0.52))), salt=k)


def cellar(c):
    b = PL.Box(540, 620, 800, 780, 1400, 4.6)
    b.shell(c, 0.26, 0.18, 0.24, 0.12, 0.10, 0.4)
    b.tiles(c, -1.0, 1.0, 9, miss=0.05, seed=6)
    b.floor(c, 6, seed=3)
    for z in (1.4, 2.6, 3.8):
        b.lamp(c, z, 0.9 if z == 2.6 else 0.12, 0.09, 0.22)
        b.line(c, (-0.6, -0.92, 0.86), (-0.6, -0.92, 4.6), 16, 0.45); b.line(c, (0.72, -0.9, 0.86), (0.72, -0.9, 4.6), 10, 0.5)
    b.grime(c, 7, 12)
    b.edges(c, 6)


def alleyway(c):
    """A narrow lane of wooden houses."""
    b = PL.Box(560, 780, 560, 900, 1120, 6.0)
    PL.sky(c, 0.10, 0.40, 760, seed=20, clouds=16)
    b.shell(c, 0.26, 0.18, 0.22, 0.0, 0.42, 0.55)
    PL.sky(c, 0.10, 0.40, 640, seed=20, clouds=10) if False else None
    for sx in (-1, 1):
        for k in range(16):
            h = -1 + 2 * k / 16
            b.line(c, (sx, h, 0.86), (sx, h, 6.0), 4, 0.03)
    b.door(c, -1, 1.35, 1.95, -0.1, open_=True); b.door(c, 1, 1.8, 2.6, -0.1); b.door(c, -1, 2.9, 4.0, -0.1); b.door(c, 1, 3.4, 4.8, -0.1, open_=True)
    for sx, z in ((-1, 1.15), (1, 1.5), (-1, 2.4)):           # eaves
        shape(c, [b.p(sx, -0.42, z), b.p(sx * 0.62, -0.30, z), b.p(sx * 0.62, -0.30, z * 1.45), b.p(sx, -0.42, z * 1.45)], g(0.36), 6, smooth=False)
    b.floor(c, 3, seed=9, step=0.6)
    b.edges(c, 6)


# ------------------------------------------------------------------ building an episode
def brisk(B, rate, opening=3):
    """He talks faster, but every sentence and every scene gets a beat to breathe."""
    from pipeline import voice as V
    for b in B[:opening]:
        b["rate"] = 1.36
    for b in B[opening:]:
        p = b.get("pause", 0.3)                               # quick words, but he breathes between sentences and scenes
        cl = [q.strip() for q in V.PIECE.findall(b.get("say") or b["line"]) if q.strip()]
        b.update(rate=rate, gap=[0.36 if q.rstrip('"')[-1:] in ".!?" else 0.14 for q in cl] or [0.2], pause=0.46 if p <= 0.35 else 0.62 if p < 0.8 else 0.95)
        if b.get("hush"):
            b["hush"] = min(0.45, b["hush"])
        b["sfx"] = [(x, 0.0) if isinstance(x, str) else (x[0], x[1] if x[1] == "end" else x[1] * 0.75, *x[2:]) for x in b.get("sfx", [])]
    return B


def episode(name, color, who, shots, outside=None, first="eye"):
    """scripts/NAME.json (the words) + one shot per spoken line (without the elevator at both ends) -> (SPEC, BEATS)."""
    S = json.loads((Path(__file__).parent / "episodes" / "scripts" / f"{name}.json").read_text())
    spec = dict(place=S["place"], year=S["year"], who=who, color=color, **({"outside": outside} if outside else {}))
    L = S["lines"]
    n = len(L) - (4 if S.get("hunt") else 3)
    if len(shots) != n:
        raise ValueError(f"{name}: {n} lines need a shot, got {len(shots)}")
    if S.get("hunt"):                                         # since 12/30: one of these serial killers is after you
        from . import hunt
        q, end = dict(S["hunt"], color=tuple(S["hunt"]["color"])), L[-1]
        B = hunt.opening(q, L[1]["line"], L[1]["say"])
        B += [{**dict(pause=0.30, accent=color), **l, **s} for l, s in zip(L[3:-1], shots)]
        B.append(dict(hunt.ending(q, end["line"], end.get("say", end["line"]), search(S["search"])), key=end["key"], music=1, accent=color))
        return spec, brisk(B, S.get("pace", 1.3))
    if S.get("globe"):                                        # since 12/29: the globe instead of the elevator, at both ends
        from . import globe
        q, end = S["globe"], L[-1]
        name = q.get("name", S["place"])
        B = globe.opening(name, q["country"], S["year"], q["lat"], q["lon"], color, q["say"], q.get("pause", 0.72))
        B += [{**dict(pause=0.30, accent=color), **l, **s} for l, s in zip(L[2:-1], shots)]
        cut = lambda x: x.replace(" Going down.", "")
        B.append(dict(globe.ending(name, q["lat"], q["lon"], color, cut(end["line"]), cut(end.get("say", end["line"])), search(S["search"])), key=q["key"], music=1, accent=color))
        if S.get("pace"):
            B[2:] = brisk(B[2:], S["pace"], 0)
        return spec, B
    B = [dict(lift.beat(spec, S["tease"], S["hot"]), over=headline(S["head"], tuple(0.25 + 0.75 * v for v in color)))]
    B.append(dict(L[1], scene=lift.title(spec), over=lift.title_over(spec), cam="slow", pause=0.35, **({"out": first} if first else {})))
    for l, s in zip(L[2:-1], shots):
        B.append({**dict(pause=0.30, accent=color), **l, **s})
    e = {k: v for k, v in L[-1].items() if k != "end"}
    B.append(dict(e, scene=lift.loop(spec), over=search(S["search"]), cam="still", min_dur=3.8, accent=color, sfx=[("groan", 1.8)], music=1))
    return spec, B
