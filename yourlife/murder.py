"""Places and props for the killer episodes (hunt.py opens them). Nothing here shows a wound: a sheet, an empty bed and a face looking down do more."""
import math
import random

import cairocffi as cairo

from . import hunt as HU, ink as I, kit as K, places as PL, stock as S
from .ink import brush, g, light, person, shape
from .places import blob, fill, grad

W, H = 1080, 1920
ease = S.ease


# ------------------------------------------------------------------ him
def killer(id_, col, bg, x=540, y=760, s=1.2, q=(0.0, 0.0), lit=True, glow=0.8, grow=0.0, at=0.0, extra=None, before=None, tilt=0.0, legs=True, **k):
    """q = grin at the start and at the end; at = seconds until he is there; grow = how much closer he gets."""
    def f(c, t, d):
        if before:
            before(c, t, d)
        u = ease(t / d)
        if t >= at and not I.HIDE[0]:
            z = s * (1 + grow * u)
            HU.figure(c, id_, x, y + 220 * (z - s), z, q=q[0] + (q[1] - q[0]) * u, glow=glow if lit else 0, col=col, lit=lit, tilt=tilt * u, legs=legs)
        if extra:
            extra(c, t, d)
    return S.shot(f, bg, **k)


def close(id_, col, bg=PL.rays, q=(0.1, 1.05), size=2.7, extra=None, **k):
    """His face, filling the screen."""
    def f(c, t, d):
        u = ease((t - d * 0.40) / 0.3)
        HU.figure(c, id_, 540, 640 + 300 * size, size, q=q[0] + (q[1] - q[0]) * u, glow=0.4 + 0.6 * u, col=col, lit=True, tilt=0.05 * u, legs=False)
        if extra:
            extra(c, t, d)
    return S.shot(f, bg, **{**dict(pitch=10.5, cam="crash", pool=(540, 700, 850, 0.7)), **k})


def shade(c, id_, x, y, s, col, eyes=1.0, back=False, v=0.012):
    """Only his outline, and the eyes."""
    c.push_group(); HU.figure(c, id_, x, y, s, q=0.0)
    p = c.pop_group(); c.set_source_rgb(v, v, v + 0.002); c.mask(p)
    if eyes > 0 and not back:
        for dx in ((0,) if id_ not in HU.PAIRS else [q[1] for q in HU.PAIRS[id_]]):
            for sx in (-1, 1):
                ex, ey = x + (dx + sx * 47) * s, y - 232 * s
                light(c, ex, ey, 70 * s, col, 0.8 * eyes)
                c.save(); c.translate(ex, ey); c.scale(1, 0.62); c.arc(0, 0, 21 * s, 0, 7); c.restore(); c.set_source_rgb(*(min(1, a * 0.6 + 0.4 * eyes) for a in col)); c.fill()


# ------------------------------------------------------------------ places
def square(c, lit=True):
    """A small cobbled square at night: brick houses, one gas lamp, one black passage."""
    PL.sky(c, 0.02, 0.20, 700, moon=(250, 190, 44), seed=9, clouds=18)
    b = PL.Box(540, 900, 720, 760, 1000, 2.6)
    for sx in (-1, 1):
        q = b.wall(sx, -0.9, 1, 0.86, 2.6); grad(c, q[0][0], 0, q[1][0], 0, 0.20, 0.09, q)
        for k in range(26):
            h = -0.9 + 1.9 * k / 26; b.line(c, (sx, h, 0.86), (sx, h, 2.6), 3, 0.02)
        for z in (1.05, 1.55):
            fill(c, b.wall(sx, -0.55, -0.12, z, z + 0.26), 0.02); shape(c, b.wall(sx, -0.55, -0.12, z, z + 0.26), None, 6, smooth=False)
    x0, y0 = b.p(-1, -0.9, 2.6); x1, y1 = b.p(1, 1, 2.6)
    shape(c, [(x0, y1), (x0, y0 - 30), (x0 + 180, y0 - 110), (x0 + 330, y0 - 20), (x0 + 440, y0 - 80), (x1, y0 - 10), (x1, y1)], g(0.15), 7, smooth=False)
    r = random.Random(4)
    for q in range(30):
        y = y0 + 20 + q * 22
        for p in range(12):
            x = x0 + p * 48 + (q % 2) * 24
            if x + 44 < x1 and y + 18 < y1:
                fill(c, [(x + 2, y), (x + 44, y), (x + 44, y + 18), (x + 2, y + 18)], 0.17 + r.uniform(-0.05, 0.06))
    for x, y in ((x0 + 70, y0 + 90), (x0 + 220, y0 + 90), (x0 + 400, y0 + 90), (x0 + 70, y0 + 280)):
        shape(c, [(x, y), (x + 74, y), (x + 74, y + 110), (x, y + 110)], g(0.02), 6, smooth=False)
    shape(c, [(x1 - 190, y1), (x1 - 190, y1 - 270), (x1 - 125, y1 - 330), (x1 - 60, y1 - 270), (x1 - 60, y1)], g(0.0), 9, smooth=False)      # the passage
    fill(c, [(x0, y1), (x1, y1), (W + 260, H + 60), (-260, H + 60)], 0.12)
    for q in range(15):                                       # cobbles
        y = y1 + 12 + 5.0 * q ** 1.95; s = 0.3 + q * 0.13
        for p in range(-9, 10):
            x = 540 + (p + 0.5 * (q % 2)) * 92 * s
            c.save(); c.translate(x, y); c.scale(1, 0.42); c.arc(0, 0, 42 * s, 0, 7); c.restore()
            c.set_source_rgb(*g(0.17 + r.uniform(-0.06, 0.08))); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(2 + 2 * s); c.stroke()
    lamp_post(c, 320, 1330, 1.0, lit)


def lamp_post(c, x, y, s, lit=True):
    c.save(); c.translate(x, y); c.scale(s, s)
    if lit:
        for r_, a in ((330, 0.10), (200, 0.16), (110, 0.30)):
            blob(c, 0, -650, r_, 0.9, a)
    shape(c, [(-14, 0), (-9, -580), (9, -580), (14, 0)], g(0.05), 5, smooth=False)
    shape(c, [(-34, 10), (-26, -50), (26, -50), (34, 10)], g(0.07), 5, smooth=False)
    shape(c, [(-32, -585), (-50, -690), (50, -690), (32, -585)], g(0.97 if lit else 0.12), 7, smooth=False)
    shape(c, [(-60, -690), (0, -748), (60, -690)], g(0.06), 6, smooth=False)
    c.restore()


def lane(c):
    """A wet street between tall brick houses."""
    b = PL.Box(540, 860, 620, 1000, 1020, 5.0)
    PL.sky(c, 0.03, 0.26, 900, seed=12, clouds=18)
    for sx in (-1, 1):
        q = b.wall(sx, -0.8, 1, 0.86, 5.0); grad(c, q[0][0], 0, q[1][0], 0, 0.22, 0.08, q)
        for k in range(34):
            h = -0.8 + 1.8 * k / 34; b.line(c, (sx, h, 0.86), (sx, h, 5.0), 3, 0.02)
        for z in (1.0, 1.5, 2.25, 3.3):
            q = b.wall(sx, -0.5, -0.1, z, z * 1.22); fill(c, q, 0.55 if (z, sx) in ((1.5, 1), (3.3, -1)) else 0.02); shape(c, q, None, 5, smooth=False)
    b.door(c, -1, 1.25, 1.62, 0.12, open_=True); b.door(c, 1, 1.9, 2.5, 0.12)
    x0, y0 = b.p(-1, -0.7, 5); x1, y1 = b.p(1, 1, 5); fill(c, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 0.42)
    blob(c, 540, 950, 330, 0.7, 0.35)
    b.floor(c, 9, seed=5, step=0.2, v=0.02)
    fill(c, b.flat(1, -0.18, 0.12, 0.86, 5.0), 0.6, 0.10)
    b.edges(c, 6)


def bedroom(c):
    PL.home(c)


def bed(c, who=None, m="sleep", y=1000, sheet=False, col=None):
    """A bed seen from its foot, somebody's head on the pillow."""
    for sx in (-1, 1):
        shape(c, [(540 + sx * 330, y - 330), (540 + sx * 372, y - 330), (540 + sx * 372, y + 240), (540 + sx * 330, y + 240)], g(0.30), 7, smooth=False)
        c.arc(540 + sx * 351, y - 346, 26, 0, 7); c.set_source_rgb(*g(0.45)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(6); c.stroke()
    for k in range(7):
        x = 540 - 270 + k * 90; shape(c, [(x - 9, y - 260), (x + 9, y - 260), (x + 9, y), (x - 9, y)], g(0.24), 5, smooth=False, salt=k)
    shape(c, [(200, y - 285), (880, y - 285), (880, y - 250), (200, y - 250)], g(0.36), 6, smooth=False)
    shape(c, [(270, y - 120), (400, y - 176), (680, y - 176), (810, y - 120), (800, y + 60), (280, y + 60)], g(0.90), 8)
    if who and not sheet:
        c.save(); c.translate(540, y - 6); c.scale(0.92, 0.92); person(c, who, 0, 200, 1.0, legs=False, look=(0, 0), **S.mood(m, 1)); c.restore()
    if sheet:
        shape(c, [(410, y - 90), (470, y - 150), (610, y - 150), (670, y - 90), (690, y + 120), (390, y + 120)], g(0.86), 7)
        brush(c, [(486, y - 80), (540, y - 60), (594, y - 80)], 6, g(0.4)); brush(c, [(540, y - 60), (546, y - 20), (530, y)], 6, g(0.4))
    shape(c, [(196, y + 110), (380, y + 84), (540, y + 104), (700, y + 84), (884, y + 110), (1010, H + 60), (70, H + 60)], g(0.55), 9)
    shape(c, [(190, y + 104), (380, y + 78), (540, y + 98), (700, y + 78), (890, y + 104), (912, y + 190), (540, y + 176), (168, y + 190)], g(0.92), 7)
    r = random.Random(3)
    for k in range(12):
        x = 180 + k * 64
        brush(c, [(x, y + 230), (x + r.uniform(-20, 20) + (x - 540) * 0.1, y + 480), (x + (x - 540) * 0.25, y + 800)], 6, g(0.28), salt=k)


def farm(c, moon=True):
    """Her house on the hill, the hog pen in front."""
    PL.sky(c, 0.03, 0.28, 900, moon=(820, 260, 70) if moon else None, seed=4, clouds=22)
    shape(c, [(-80, 1010), (240, 900), (600, 880), (900, 930), (1160, 980), (1160, H + 60), (-80, H + 60)], g(0.13), 8)
    c.save(); c.translate(500, 910)
    shape(c, [(-210, 0), (-210, -270), (210, -270), (210, 0)], g(0.30), 8, smooth=False)
    shape(c, [(-236, -262), (-120, -420), (120, -420), (236, -262)], g(0.10), 8, smooth=False)
    shape(c, [(90, -410), (90, -500), (136, -500), (136, -400)], g(0.22), 6, smooth=False)
    for k in range(10):
        brush(c, [(-206, -250 + k * 25), (0, -248 + k * 25), (206, -250 + k * 25)], 3, g(0.12), taper=0.05)
    for x, y in ((-160, -230), (-30, -230), (100, -230), (-160, -110), (100, -110)):
        shape(c, [(x, y), (x + 60, y), (x + 60, y + 80), (x, y + 80)], g(0.86 if (x, y) == (-30, -230) else 0.02), 6, smooth=False)
        if (x, y) != (-30, -230):
            for q in range(3):
                brush(c, [(x + 6, y + 20 + q * 20), (x + 30, y + 20 + q * 20), (x + 54, y + 20 + q * 20)], 4, g(0.35))
    shape(c, [(-34, 0), (-34, -110), (34, -110), (34, 0)], g(0.02), 6, smooth=False)
    c.restore()
    PL.tree(c, 110, 960, 190, -1.45, 34, random.Random(6)); PL.tree(c, 960, 970, 170, -1.7, 30, random.Random(8))
    for y, s in ((1120, 1.0),):
        for k in range(12):
            x = k * 100 - 10; shape(c, [(x - 10, y + 90), (x - 9, y - 50), (x + 11, y - 56), (x + 12, y + 90)], g(0.30), 5, smooth=False, salt=k)
        for q in (-20, 40):
            shape(c, [(-20, y + q), (540, y + q - 8), (1100, y + q), (1100, y + q + 20), (540, y + q + 12), (-20, y + q + 20)], g(0.36), 5, smooth=False)
    r = random.Random(2)
    for k in range(70):
        y = r.uniform(1230, 1880); x = r.uniform(-20, W); q = (y - 1000) / 800
        c.save(); c.translate(x, y); c.scale(1, 0.4); c.arc(0, 0, 20 + 50 * q * r.random(), 0, 7); c.restore(); c.set_source_rgb(*g(r.choice((0.05, 0.09, 0.22)))); c.fill()


def shop(c):
    """A corner grocery: shelves of tins and jars."""
    b = PL.Box(540, 760, 760, 820, 1150, 2.0)
    b.shell(c, 0.24, 0.17, 0.22, 0.12, 0.24, 0.6); b.boards(c, 9)
    q0, q1 = b.p(-1, -1, 2.0), b.p(1, 1, 2.0)
    r = random.Random(7)
    for row in range(5):
        y = 480 + row * 150
        shape(c, [(q0[0] + 10, y), (q1[0] - 10, y), (q1[0] - 10, y + 16), (q0[0] + 10, y + 16)], g(0.40), 5, smooth=False)
        x = q0[0] + 26
        while x < q1[0] - 60:
            w, h = r.uniform(34, 56), r.uniform(56, 104)
            shape(c, [(x, y), (x, y - h), (x + w, y - h), (x + w, y)], g(r.uniform(0.2, 0.75)), 5, smooth=False, salt=int(x))
            shape(c, [(x + 3, y - h * 0.7), (x + w - 3, y - h * 0.7), (x + w - 3, y - h * 0.35), (x + 3, y - h * 0.35)], g(r.choice((0.1, 0.95))), 0, smooth=False)
            x += w + r.uniform(4, 16)
    b.edges(c, 6); PL.bulb(c, 540, 300)


def counter(c, y=1200, v=0.30):
    shape(c, [(-60, y), (1140, y), (1240, y + 170), (-160, y + 170)], g(v), 9, smooth=False)
    shape(c, [(-160, y + 170), (1240, y + 170), (1240, 2000), (-160, 2000)], g(v * 0.4), 9, smooth=False)


def roofs(c, on=1.0, seed=5):
    """City roofs and chimneys. on = share of windows with a light."""
    PL.sky(c, 0.03, 0.30, 1000, moon=(840, 230, 54), seed=16, clouds=24)
    r = random.Random(seed)
    for layer, (y, v, n) in enumerate(((900, 0.10, 7), (1090, 0.16, 5), (1360, 0.23, 4))):
        w = 1240 / n
        for k in range(n):
            x, h = -80 + k * w, r.uniform(120, 330)
            shape(c, [(x, H + 60), (x, y - h), (x + w * 0.16, y - h - 90), (x + w * 0.86, y - h - 90), (x + w, y - h), (x + w, H + 60)], g(v), 8, smooth=False, salt=k + layer * 9)
            shape(c, [(x, y - h), (x + w * 0.16, y - h - 90), (x + w * 0.86, y - h - 90), (x + w, y - h)], g(v * 0.45), 6, smooth=False)
            for q in range(2):
                cx = x + w * (0.3 + 0.35 * q); shape(c, [(cx, y - h - 80), (cx, y - h - 160), (cx + 34, y - h - 160), (cx + 34, y - h - 80)], g(v * 1.5), 6, smooth=False)
            for p in range(int(w // 74)):
                for q in range(6):
                    wx, wy = x + 26 + p * 74, y - h + 40 + q * 110
                    lit = r.random() < on
                    shape(c, [(wx, wy), (wx + 36, wy), (wx + 36, wy + 62), (wx, wy + 62)], g(0.95 if lit else 0.02), 4, smooth=False)


def wire(c, pts, w, col):
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.close_path(); c.set_line_width(w); c.set_source_rgb(*col); c.stroke()


def cell_room(c):
    """A small bare room with no window."""
    b = PL.Box(540, 800, 620, 760, 1080, 1.75)
    b.shell(c, 0.30, 0.20, 0.22, 0.14, 0.34, 0.6); b.floor(c, 7, step=0.12); b.grime(c, 9, 10); b.edges(c, 7)


# ------------------------------------------------------------------ props
def paper(c, lines, t=9.0, x=540, y=800, w=720, h=820, size=86, rate=14, v=0.93, tilt=-0.035, ink=0.03, font="Courier Prime"):
    """A letter. The words appear as they are written."""
    c.save(); c.translate(x, y); c.rotate(tilt)
    shape(c, [(-w / 2, -h / 2), (w / 2 - 8, -h / 2 + 6), (w / 2, h / 2 - 10), (-w / 2 + 6, h / 2)], g(v), 9, smooth=False)
    for q in (-1, 1):
        brush(c, [(-w / 2, q * h / 6), (0, q * h / 6 + 4), (w / 2, q * h / 6)], 4, g(v * 0.62), taper=0.1)
    n = int(t * rate)
    for k, l in enumerate(lines):
        if n > 0:
            K.text(c, l[:n], 0 if len(l) <= n else 0, (k - (len(lines) - 1) / 2) * size * 1.35 + size * 0.3, size, ink if isinstance(ink, tuple) else g(ink), font, bold=True)
        n -= len(l)
    c.restore()


def letter(lines, bg, **kw):
    look = {k: kw.pop(k) for k in ("size", "rate", "w", "h", "ink", "y", "font") if k in kw}
    return S.shot(lambda c, t, d: paper(c, lines, t, **look), bg, **{**dict(cam="slow", pitch=14, calm=True, pool=(540, 800, 900, 0.8)), **kw})


def trunk(c, x, y, s, v=0.4, flip=1, k=0):
    c.save(); c.translate(x, y); c.scale(s * flip, s)
    shape(c, [(-170, 0), (-170, -150), (170, -150), (170, 0)], g(v), 7, smooth=False, salt=k)
    shape(c, [(-176, -146), (-160, -214), (160, -214), (176, -146)], g(v * 1.3), 7, smooth=False, salt=k + 1)
    for q in (-110, 110):
        shape(c, [(q - 14, 0), (q - 14, -212), (q + 14, -212), (q + 14, 0)], g(v * 0.35), 4, smooth=False)
    shape(c, [(-22, -170), (22, -170), (22, -118), (-22, -118)], g(0.85), 5, smooth=False)
    c.restore()


def suitcase(c, x, y, s, v=0.4, k=0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.arc(0, -138, 34, math.pi, 0); c.set_source_rgb(*g(0.05)); c.set_line_width(14); c.stroke()
    shape(c, [(-130, 0), (-134, -136), (134, -136), (130, 0)], g(v), 7, smooth=False, salt=k)
    for q in (-1, 1):
        shape(c, [(q * 74 - 9, 0), (q * 74 - 9, -136), (q * 74 + 9, -136), (q * 74 + 9, 0)], g(v * 0.4), 3, smooth=False)
        shape(c, [(q * 130, -136), (q * 130, -100), (q * 96, -136)], g(v * 1.7), 3, smooth=False)
    c.restore()


def pile(kind, n=16, cols=4, y0=1560, sx=250, sy=150, s=0.9, t0=0.0, t1=0.7):
    """scene: things stacking up. kind(c, x, y, s, v, k)"""
    def f(c, t, d):
        r = random.Random(5)
        m = n * min(1, (t - t0 * d) / max(0.05, (t1 - t0) * d))
        for k in range(n):
            row, col = k // cols, k % cols
            x = 540 + (col - (cols - 1) / 2) * sx + (row % 2) * 40 - 20 + r.uniform(-16, 16); v = r.uniform(0.22, 0.62)
            if k < m:
                kind(c, x, y0 - row * sy - max(0, 1 - (m - k)) * 260, s, v, k)
    return f


def axe(c, x, y, s, a=0.0):
    c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s)
    shape(c, [(-20, -300), (20, -300), (26, 420), (-26, 420)], g(0.52), 8, smooth=False, salt=1)
    for k in range(4):
        brush(c, [(-10 + k * 6, -240), (-8 + k * 6, 60), (-12 + k * 7, 400)], 3, g(0.25), salt=k)
    shape(c, [(-34, -290), (-34, -120), (90, -134), (214, -60), (250, -210), (214, -372), (90, -282)], g(0.72), 9, smooth=False, salt=2)
    shape(c, [(214, -372), (250, -210), (214, -60), (190, -210)], g(1.0), 5, smooth=False, salt=3)
    c.restore()


def back_door(c, u=1.0, col=None, x=540, y=940, s=1.0):
    """A plank door; u = how much of the lower panel is gone."""
    c.save(); c.translate(x, y); c.scale(s, s)
    shape(c, [(-350, 760), (-350, -640), (350, -640), (350, 760)], g(0.12), 10, smooth=False)
    shape(c, [(-300, 760), (-300, -590), (300, -590), (300, 760)], g(0.42), 9, smooth=False)
    for a, b, p, q in ((-250, -30, -540, -60), (30, 250, -540, -60), (-250, -30, 20, 560), (30, 250, 20, 560)):
        shape(c, [(a, p), (b, p), (b, q), (a, q)], g(0.30), 7, smooth=False, salt=a)
        for k in range(4):
            brush(c, [(a + 30 + k * 52, p + 10), (a + 34 + k * 50, (p + q) / 2), (a + 28 + k * 52, q - 10)], 4, g(0.16), salt=k + a)
    if u > 0:
        r = random.Random(3)
        h = 540 * min(1, u)
        shape(c, [(-250, 20)] + [(-250 + 220 * k / 6, 20 + r.uniform(-8, 10)) for k in range(1, 6)] + [(-30, 20)] + [(-30 - 220 * k / 6, 20 + h + r.uniform(-26, 18)) for k in range(7)], g(0.0), 7, smooth=False)
    c.arc(262, -10, 24, 0, 7); c.set_source_rgb(*g(0.8)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(6); c.stroke()
    c.restore()


def clock(c, hh, mm, x=540, y=800, r=360, col=None):
    c.arc(x, y, r, 0, 7); c.set_source_rgb(*g(0.94)); c.fill_preserve(); c.set_source_rgb(*g(0.22)); c.set_line_width(44); c.stroke()
    for k in range(12):
        a = k * math.pi / 6 - math.pi / 2
        K.text(c, ("XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI")[k], x + math.cos(a) * r * 0.76, y + math.sin(a) * r * 0.76 + 22, 62, g(0.03), "Anton", bold=False)
    for v, L, w in (((hh % 12 + mm / 60) / 12, 0.46, 30), (mm / 60, 0.66, 18)):
        a = v * 2 * math.pi - math.pi / 2
        brush(c, [(x - math.cos(a) * 40, y - math.sin(a) * 40), (x + math.cos(a) * r * L * 0.5, y + math.sin(a) * r * L * 0.5), (x + math.cos(a) * r * L, y + math.sin(a) * r * L)], w, col if (col and w == 18) else g(0.02), taper=0.2)
    c.arc(x, y, 24, 0, 7); c.set_source_rgb(*I.INK); c.fill()


def notes(c, t, col, n=16, y0=1300, y1=300, seed=2):
    r = random.Random(seed)
    for k in range(n):
        u = (r.random() + t * r.uniform(0.10, 0.2)) % 1
        x, y, s = r.uniform(80, 1000) + 40 * math.sin(t * 3 + k), y0 + (y1 - y0) * u, r.uniform(0.6, 1.3)
        c.save(); c.translate(x, y); c.rotate(0.3 * math.sin(t * 4 + k)); c.scale(s, s); c.set_source_rgba(*col, min(1, 4 * (1 - u)))
        c.save(); c.rotate(-0.4); c.scale(1.35, 1); c.arc(0, 0, 21, 0, 7); c.restore(); c.fill()
        c.rectangle(20, -110, 9, 112); c.fill()
        c.move_to(20, -110); c.curve_to(40, -80, 76, -80, 66, -30); c.curve_to(60, -60, 40, -64, 20, -70); c.fill(); c.restore()


def trumpet(c, x, y, s, a=0.0, flip=1):
    c.save(); c.translate(x, y); c.scale(s * flip, s); c.rotate(a)
    shape(c, [(-20, -14), (300, -16), (420, -100), (430, 100), (300, 16), (-20, 14)], g(0.85), 8)
    wire(c, [(60, 14), (250, 14), (250, 84), (60, 84)], 14, g(0.7))
    for k in range(3):
        shape(c, [(110 + k * 46, -60), (134 + k * 46, -60), (134 + k * 46, 90), (110 + k * 46, 90)], g(0.6), 6, smooth=False, salt=k)
    c.restore()


def bottle(c, x, y, s, a=0.0, v=0.25, full=0.7, col=(0.5, 0.5, 0.5)):
    c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s)
    shape(c, [(-80, 260), (-84, -60), (-30, -150), (-28, -300), (28, -300), (30, -150), (84, -60), (80, 260)], g(v), 9)
    shape(c, [(-60, 60), (60, 60), (60, 200), (-60, 200)], g(0.92), 5, smooth=False)
    brush(c, [(-60, -40), (-62, 40), (-58, 240)], 10, g(0.8), taper=0.4)
    shape(c, [(-34, -330), (34, -330), (34, -292), (-34, -292)], g(0.6), 5, smooth=False)
    c.restore()


def glass(c, x, y, s, u, col):
    c.save(); c.translate(x, y); c.scale(s, s)
    h = 190 * u
    if u > 0:
        shape(c, [(-70 - 0.12 * h, 100 - h), (70 + 0.12 * h, 100 - h), (70, 100), (-70, 100)], tuple(min(1, 0.12 + 0.85 * q) for q in col), 0, smooth=False)
    wire(c, [(-98, -140), (98, -140), (74, 110), (-74, 110)], 12, g(0.95))
    c.set_source_rgba(1, 1, 1, 0.13); I.trace(c, [(-98, -140), (98, -140), (74, 110), (-74, 110)]); c.fill()
    c.restore()


def straw(c, y, n=150, seed=5, h=170):
    r = random.Random(seed)
    for k in range(n):
        x, yy, a, L = r.uniform(60, 1020), y + r.uniform(-h, h), r.uniform(-0.6, 0.6), r.uniform(70, 170)
        brush(c, [(x - math.cos(a) * L, yy - math.sin(a) * L), (x, yy - 8), (x + math.cos(a) * L, yy + math.sin(a) * L)], r.uniform(7, 13), g(r.uniform(0.35, 0.95)), salt=k)


def helmet(c, x, y, s, tilt=0.0, badge=True):
    """A policeman's tall helmet, over a head whose neck is at (x, y)."""
    c.save(); c.translate(x, y - 70 * s); c.rotate(tilt); c.scale(s, s); c.translate(0, -150)
    shape(c, [(-112, -92), (-104, -190), (-60, -262), (0, -284), (60, -262), (104, -190), (112, -92), (0, -70)], g(0.12), 7)
    shape(c, [(-150, -88), (0, -112), (150, -88), (126, -62), (0, -44), (-126, -62)], g(0.08), 6)
    if badge:
        shape(c, [(0, -230), (26, -204), (20, -160), (0, -142), (-20, -160), (-26, -204)], g(0.85), 5, smooth=False)
    c.restore()


def kepi(c, x, y, s, tilt=0.0, badge=True):
    c.save(); c.translate(x, y - 70 * s); c.rotate(tilt); c.scale(s, s); c.translate(0, -150)
    shape(c, [(-100, -96), (-92, -206), (0, -222), (92, -206), (100, -96), (0, -80)], g(0.10), 7, smooth=False)
    brush(c, [(-98, -112), (0, -98), (98, -112)], 12, g(0.75), taper=0.1)
    shape(c, [(-98, -98), (0, -84), (98, -98), (70, -54), (0, -42), (-70, -54)], g(0.03), 5)
    c.restore()


def lantern(c, x, y, s, col=(0.95, 0.95, 0.9), a=0.8):
    light(c, x, y, 520 * s, col, a)
    c.save(); c.translate(x, y); c.scale(s, s)
    c.arc(0, -86, 40, math.pi, 0); c.set_source_rgb(*g(0.3)); c.set_line_width(9); c.stroke()
    shape(c, [(-44, 70), (-50, -60), (0, -92), (50, -60), (44, 70)], g(0.14), 7, smooth=False)
    shape(c, [(-28, 48), (-30, -40), (30, -40), (28, 48)], g(1.0), 4, smooth=False)
    c.restore()


def cop(c, who, x, y, s, m="calm", u=0.5, hat=helmet, lamp=False, tilt=0.0, look=(0, 0), legs=True, **k):
    person(c, who, x, y, s, look=look, legs=legs, tilt=tilt, **S.mood(m, u), **k)
    if not I.HIDE[0]:
        back = k.get("facing") == "back"
        hat(c, x, y, s, tilt, not back)
        for q in range(0 if back else 5):
            c.arc(x, y + (90 + q * 82) * s, 11 * s, 0, 7); c.set_source_rgb(*g(0.9)); c.fill()
    if lamp:
        lantern(c, x + 178 * s, y + 560 * s, 1.0 * s)


def f_bars(c, t, d):
    """fg: iron bars right in front of the lens."""
    c.set_source_rgb(0.015, 0.015, 0.018)
    for k in range(6):
        c.rectangle(20 + k * 200, -200, 46, 2400); c.fill()
    for y in (250, 1500):
        c.rectangle(-200, y, 1500, 60); c.fill()


def cloth(c, x, y, s, col, a=0.0):
    """A torn piece of an apron."""
    c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s)
    pts = [(-150, -110), (-60, -130), (40, -112), (150, -126), (138, -20), (156, 90), (96, 70), (60, 128), (10, 84), (-50, 132), (-90, 80), (-150, 104), (-134, 0)]
    shape(c, pts, g(0.94), 8, smooth=False)
    c.save(); I.clip(c, pts)
    for bx, by, q in ((60, 30, 74), (110, 80, 50), (10, 70, 30), (-90, -60, 20)):
        shape(c, [(bx + math.cos(k * 0.785) * q * (1 + 0.25 * math.sin(k * 2.3)), by + math.sin(k * 0.785) * q) for k in range(8)], col, 0)
    c.restore()
    for k in range(4):
        brush(c, [(-120 + k * 70, -100), (-110 + k * 66, 0), (-126 + k * 72, 80)], 5, g(0.5), salt=k)
    c.restore()


def parcel(c, x, y, s, u=0.0, col=(1, 0, 0)):
    """A small box; u = lid open."""
    c.save(); c.translate(x, y); c.scale(s, s)
    if u > 0:
        light(c, 0, -150, 620, col, 0.95 * u)
    shape(c, [(-200, -60), (200, -60), (180, 190), (-180, 190)], g(0.62), 9, smooth=False)
    shape(c, [(-200, -60), (-150, -130), (150, -130), (200, -60)], g(0.02) if u > 0.05 else g(0.8), 8, smooth=False)
    if u > 0.05:
        shape(c, [(-160, -72), (-120, -118), (120, -118), (160, -72)], tuple(0.2 + 0.8 * v for v in col), 0, smooth=False)
        shape(c, [(-150, -130), (-170, -130 - 230 * u), (170, -130 - 230 * u), (150, -130)], g(0.5), 8, smooth=False)
    else:
        for a, b in (((0, -130), (0, 190)), ((-190, 60), (190, 60))):
            brush(c, [a, ((a[0] + b[0]) / 2 + 3, (a[1] + b[1]) / 2 + 3), b], 11, g(0.1), taper=0.05)
        shape(c, [(60, -30), (150, -30), (146, 50), (60, 50)], g(0.95), 5, smooth=False)
        c.arc(0, -98, 24, 0, 7); c.set_source_rgb(*g(0.1)); c.set_line_width(9); c.stroke()
    c.restore()


def table_with(prop, bg=PL.home, y=1200, **k):
    def f(c, t, d):
        counter(c, y); prop(c, t, d)
    return S.shot(f, bg, **{**dict(calm=True, cam="slow"), **k})


def stove(c, x, y, s, t, col, door=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    shape(c, [(-50, -430), (50, -430), (50, -1300), (-50, -1300)], g(0.16), 8, smooth=False)
    shape(c, [(-300, 420), (-320, -380), (-240, -440), (240, -440), (320, -380), (300, 420)], g(0.17), 11, smooth=False)
    for sx in (-1, 1):
        shape(c, [(sx * 230, 420), (sx * 280, 420), (sx * 300, 500), (sx * 240, 500)], g(0.1), 7, smooth=False)
    c.restore()
    light(c, x, y - 20 * s, 800 * s, col, 0.95)
    c.save(); c.translate(x, y); c.scale(s, s)
    shape(c, [(-190, 200), (-190, -200), (190, -200), (190, 200)], tuple(min(1, 0.2 + 0.8 * v) for v in col), 12, smooth=False)
    c.save(); I.clip(c, [(-190, 200), (-190, -200), (190, -200), (190, 200)]); S.fire(c, 0, 210, 420, 380, t, col, 8, 3); c.restore()
    for k in range(5):
        shape(c, [(-160 + k * 74, 200), (-160 + k * 74, -200), (-140 + k * 74, -200), (-140 + k * 74, 200)], g(0.03), 0, smooth=False)
    shape(c, [(200, 210), (210, -210), (360, -270), (350, 270)], g(0.24), 10, smooth=False)
    c.restore()


def bicycle(c, x, y, s, t, id_="petiot", col=(1, 1, 1)):
    """He comes riding, upright, looking at us."""
    if I.HIDE[0]:
        return
    c.save(); c.translate(x, y); c.scale(s, s)
    for wx in (-190, 210):
        c.arc(wx, 520, 150, 0, 7); c.set_source_rgb(*g(0.7)); c.set_line_width(15); c.stroke()
        for k in range(8):
            a = k * math.pi / 4 + t * 4; c.move_to(wx, 520); c.line_to(wx + math.cos(a) * 145, 520 + math.sin(a) * 145); c.set_line_width(4); c.stroke()
    for a, b in (((-190, 520), (-40, 300)), ((-40, 300), (150, 300)), ((150, 300), (20, 530)), ((20, 530), (-40, 300)), ((-190, 520), (20, 530)), ((210, 520), (150, 240))):
        brush(c, [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b], 17, g(0.55), taper=0.05)
    brush(c, [(80, 214), (150, 236), (214, 206)], 17, g(0.8), taper=0.05)
    for k, sx in enumerate((-1, 1)):
        a = t * 4 + k * math.pi
        fx, fy = 20 + math.cos(a) * 56, 530 + math.sin(a) * 56
        I.limb(c, [(-40, 270), (60 + 20 * math.cos(a), 360 + 30 * math.sin(a)), (fx, fy)], 84, 52, g(0.12), k)
        shape(c, [(fx - 26, fy - 14), (fx + 60, fy - 4), (fx + 64, fy + 22), (fx - 26, fy + 22)], g(0.03), 5)
    c.restore()
    HU.man(c, id_, x - 40 * s, y - 220 * s, 1.0 * s, q=0.12, glow=0.0, col=col, legs=False, lit=False)


def lens(c, t, d, col, id_="petiot"):
    """A round glass in the wall, and an eye behind it."""
    r = 330
    c.arc(540, 760, r + 60, 0, 7); c.set_source_rgb(*g(0.55)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(14); c.stroke()
    for k in range(8):
        a = k * math.pi / 4 + 0.2; c.arc(540 + math.cos(a) * (r + 30), 760 + math.sin(a) * (r + 30), 13, 0, 7); c.set_source_rgb(*g(0.1)); c.fill()
    c.save(); c.arc(540, 760, r, 0, 7); c.set_source_rgb(*g(0.01)); c.fill_preserve(); c.clip()
    u = ease((t - d * 0.30) / 0.45)
    if u > 0:
        c.translate(540 + 6 * math.sin(t * 9), 760 + 60 * (1 - u)); lid = 0.15 + 0.85 * u
        light(c, 0, 0, 520, col, 0.4 * u)
        shape(c, [(-300, 0), (-160, -170 * lid), (0, -205 * lid), (160, -170 * lid), (300, 0), (160, 150 * lid), (0, 180 * lid), (-160, 150 * lid)], g(0.95), 14)
        c.save(); I.clip(c, I.curve([(-300, 0), (-160, -170 * lid), (0, -205 * lid), (160, -170 * lid), (300, 0), (160, 150 * lid), (0, 180 * lid), (-160, 150 * lid)]))
        c.arc(0, 0, 118, 0, 7); c.set_source_rgb(*(0.25 + 0.75 * v for v in col)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(12); c.stroke()
        for k in range(22):
            a = k * 0.2856; brush(c, [(math.cos(a) * 60, math.sin(a) * 60), (math.cos(a) * 85, math.sin(a) * 85), (math.cos(a) * 110, math.sin(a) * 110)], 5, salt=k)
        c.arc(0, 0, 46, 0, 7); c.set_source_rgb(0, 0, 0); c.fill(); c.arc(-34, -42, 20, 0, 7); c.set_source_rgb(1, 1, 1); c.fill(); c.restore()
        r2 = random.Random(3)
        for k in range(9):                                    # veins
            sx = r2.choice((-1, 1)); y = r2.uniform(-60, 60); brush(c, [(sx * 280, y * 0.4), (sx * 210, y * 0.8), (sx * 140, y)], 5, g(0.45), salt=k)
    c.restore()


def digger(c, x, y, s, t, col, id_="gunness", eyes=0.9):
    """Her outline, digging by lantern light."""
    if I.HIDE[0]:
        return
    a = 0.22 * math.sin(t * 2.4)
    c.save(); c.translate(x, y); c.rotate(0.10 + a * 0.5); c.translate(-x, -y); shade(c, id_, x, y, s, col, eyes=eyes); c.restore()
    c.save(); c.translate(x + 90 * s, y + 420 * s); c.rotate(0.5 + a); c.scale(s, s)
    shape(c, [(-13, -420), (13, -420), (13, 260), (-13, 260)], g(0.45), 6, smooth=False); shape(c, [(-64, 250), (64, 250), (56, 400), (0, 440), (-56, 400)], g(0.75), 7); c.restore()
    r = random.Random(int(t * 2.4 / 6.283) + 2)
    for k in range(14):
        u = (t * 2.4 / 6.283) % 1; px = x + 200 * s + r.uniform(-60, 200) * u * s; py = y + (760 - 520 * math.sin(3.14 * u) * r.uniform(0.5, 1.1)) * s
        c.arc(px, py, r.uniform(6, 17) * s, 0, 7); c.set_source_rgb(*g(0.08)); c.fill()


def pit_view(c, faces, t, d, m="fear", dirt=True):
    """We lie at the bottom of a hole. Somebody looks down."""
    pts = [(540 + math.cos(k * 0.3927) * (400 + 34 * math.sin(k * 2.7)), 780 + math.sin(k * 0.3927) * (560 + 40 * math.sin(k * 1.9))) for k in range(16)]
    for who, x, y, s, tl in faces:
        person(c, who, x, y, s, legs=False, tilt=tl, look=(0, 0.3), **S.mood(m, ease(t / d)))
    c.save(); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); I.trace(c, I.curve(pts)); c.rectangle(-300, -300, W + 600, H + 600); c.set_source_rgb(*g(0.10)); c.fill(); c.restore()
    r = random.Random(4)
    for k in range(120):
        a, q = r.uniform(0, 6.283), r.uniform(1.03, 1.9)
        x, y = 540 + math.cos(a) * 430 * q, 780 + math.sin(a) * 600 * q
        shape(c, [(x + math.cos(b) * 26, y + math.sin(b) * 18) for b in (0, 1.3, 2.5, 3.9, 5.1)], g(r.uniform(0.03, 0.30)), 4, smooth=False, salt=k)
    I.trace(c, I.curve(pts)); c.set_source_rgb(*g(0.0)); c.set_line_width(26); c.stroke()
    for k in range(16 if dirt else 0):                        # dirt falling on us
        u = (r.random() + t * r.uniform(0.4, 0.8)) % 1; x = 540 + (r.uniform(-330, 330)) * (0.6 + u)
        c.arc(x, 500 + 1500 * u * u, 8 + 26 * u, 0, 7); c.set_source_rgb(*g(0.06)); c.fill()


def skeleton(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s); B = g(0.93)
    shape(c, [(-78, -330), (-88, -420), (-50, -490), (0, -505), (50, -490), (88, -420), (78, -330), (44, -300), (40, -250), (-40, -250), (-44, -300)], B, 7)
    for sx in (-1, 1):
        c.arc(sx * 36, -388, 25, 0, 7); c.set_source_rgb(0, 0, 0); c.fill()
        I.limb(c, [(sx * 26, -190), (sx * 130, -176)], 17, 15, B, sx, 5); I.limb(c, [(sx * 132, -170), (sx * 150, 20)], 25, 20, B, 3 + sx, 5); I.limb(c, [(sx * 150, 34), (sx * 142, 200)], 20, 15, B, 5 + sx, 5)
        for k in range(4):
            I.limb(c, [(sx * (130 + k * 9), 214), (sx * (126 + k * 11), 284)], 9, 7, B, k, 3)
        I.limb(c, [(sx * 62, 206), (sx * 66, 460)], 32, 26, B, 7 + sx, 5); I.limb(c, [(sx * 66, 478), (sx * 62, 720)], 26, 19, B, 9 + sx, 5); shape(c, [(sx * 40, 724), (sx * 80, 720), (sx * 118, 752), (sx * 40, 756)], B, 5)
    shape(c, [(-10, -350), (0, -372), (10, -350)], g(0), 0, smooth=False)
    for k in range(7):
        brush(c, [(-34 + k * 11, -292), (-34 + k * 11, -274), (-34 + k * 11, -256)], 4)
    for k in range(13):
        shape(c, [(-17, -240 + k * 32), (17, -240 + k * 32), (13, -216 + k * 32), (-13, -216 + k * 32)], B, 4)
    for k in range(7):
        w = 92 + 22 * math.sin(k * 0.55)
        for sx in (-1, 1):
            brush(c, [(sx * 12, -168 + k * 32), (sx * w, -176 + k * 34), (sx * w * 0.72, -128 + k * 33), (sx * 22, -132 + k * 31)], 14, B, taper=0.3, salt=k)
    shape(c, [(-94, 140), (-40, 160), (0, 150), (40, 160), (94, 140), (84, 214), (30, 232), (0, 210), (-30, 232), (-84, 214)], B, 7)
    c.restore()


def search_words(txt, col, y=420, size=230, t0=0.3, sub=""):
    return S.words(txt, size, y, col, t0, sub)


def count(to, col, y=440, size=340, t0=0.1, dur=1.1, pre="", post=""):
    """over: a number running up."""
    def f(c, t):
        if t > t0:
            u = min(1, (t - t0) / dur); n = int(round(to * (1 - (1 - u) ** 2.2)))
            S.words(f"{pre}{n:,}{post}", size, y, col)(c, 9 if u < 1 else 9)
    return f


def caged_grave(c, x, y, s, lit=0.0, col=(1, 1, 1), open_=False):
    """A grave locked under an iron cage (a mortsafe: Scotland, early 1800s)."""
    c.save(); c.translate(x, y); c.scale(s, s)
    shape(c, [(-70, -250), (-70, -420), (0, -480), (70, -420), (70, -250)], g(0.42), 8)
    brush(c, [(-36, -400), (0, -404), (36, -400)], 7, g(0.12)); brush(c, [(-36, -360), (0, -364), (36, -360)], 7, g(0.12))
    shape(c, [(-190, 0), (-150, -250), (150, -250), (190, 0)], g(0.02 if open_ else 0.17), 9, smooth=False)
    if lit:
        light(c, 0, -120, 260, col, lit)
    for k in range(6):                                        # the bars, bent over the mound
        q = -1 + 2 * k / 5
        brush(c, [(q * 200, 20), (q * 190, -170), (q * 160, -290)], 17, g(0.62), taper=0.03, salt=k)
    for yy, w in ((8, 206), (-150, 190), (-286, 164)):
        shape(c, [(-w, yy - 11), (w, yy - 11), (w, yy + 11), (-w, yy + 11)], g(0.5), 6, smooth=False)
    shape(c, [(-30, -176), (30, -176), (30, -112), (-30, -112)], g(0.85), 7, smooth=False)      # the lock
    c.arc(0, -178, 20, math.pi, 0); c.set_source_rgb(*g(0.7)); c.set_line_width(9); c.stroke()
    c.restore()
