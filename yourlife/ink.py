"""Hand-inked, human-proportioned 2D cartoon people for the scary-history channel.

Black-and-white cel tones, tapered brush lines that "boil" (redrawn ~8 times a second), hard noir shadow on one side of
the face, hatching, and one accent colour used only for light. All drawn in code (cairo); original designs.
"""
import math
import random

import cairocffi as cairo

W, H = 1080, 1920
INK = (0.03, 0.03, 0.035)
BLUE = (0.10, 0.72, 1.0)
YELLOW = (1.0, 0.80, 0.05)
_boil = [0]
_time = [0.0]
HIDE = [False]              # people are skipped: lets noir.py tell people from surroundings
EYES = []                   # screen positions of the pupils in this drawing
LIGHTS = [None]              # when set, light() paints here instead (noir.py lights the set and the people with it)


def boil(t, fps=8):
    _boil[0] = int(t * fps)
    _time[0] = t


def g(v):
    return (v, v, v * 1.02 if v < 0.97 else v)


def _jit(pts, amp, salt=0):
    if not amp:
        return pts
    r = random.Random(_boil[0] * 7919 + salt * 131 + len(pts))
    return [(x + r.uniform(-amp, amp), y + r.uniform(-amp, amp)) for x, y in pts]


def curve(pts, closed=True, n=9):
    """Catmull-Rom through pts, as a dense polyline."""
    m = len(pts)
    out = []
    rng = range(m if closed else m - 1)
    for i in rng:
        if closed:
            p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % m], pts[(i + 2) % m]
        else:
            p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(m - 1, i + 2)]
        for k in range(n):
            u = k / n
            u2, u3 = u * u, u * u * u
            out.append(tuple(0.5 * (2 * p1[a] + (p2[a] - p0[a]) * u + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * u2 +
                                    (3 * p1[a] - p0[a] - 3 * p2[a] + p3[a]) * u3) for a in (0, 1)))
    if not closed:
        out.append(pts[-1])
    return out


def trace(ctx, poly, closed=True):
    ctx.new_path()
    ctx.move_to(*poly[0])
    for p in poly[1:]:
        ctx.line_to(*p)
    if closed:
        ctx.close_path()


def shape(ctx, pts, fill, lw=5, j=1.0, salt=0, smooth=True, ink=INK, alpha=1.0):
    p = _jit(pts, j, salt)
    trace(ctx, curve(p) if smooth else p)
    if fill is not None:
        ctx.set_source_rgba(*fill, alpha)
        ctx.fill_preserve() if lw else ctx.fill()
    if lw:
        ctx.set_source_rgb(*ink)
        ctx.set_line_width(lw)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()


def brush(ctx, pts, w=6, col=INK, j=0.8, salt=0, taper=0.6, alpha=1.0):
    """A tapered ink stroke."""
    p = curve(_jit(pts, j, salt), closed=False)
    n = len(p)
    L, R = [], []
    for i in range(n):
        a, b = p[max(0, i - 1)], p[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1
        hw = w / 2 * (0.15 + 0.85 * max(0.0, math.sin(math.pi * i / (n - 1))) ** taper)
        L.append((p[i][0] - dy / d * hw, p[i][1] + dx / d * hw))
        R.append((p[i][0] + dy / d * hw, p[i][1] - dx / d * hw))
    trace(ctx, L + R[::-1])
    ctx.set_source_rgba(*col, alpha)
    ctx.fill()


def hatch(ctx, x0, y0, x1, y1, step=11, ang=0.9, w=2.2, col=INK, alpha=0.8):
    """Parallel hatch lines over a box; clip first."""
    r = random.Random(int(x0 * 3 + y0))
    dx = (y1 - y0) * ang
    x = x0 - abs(dx)
    ctx.set_source_rgba(*col, alpha)
    ctx.set_line_width(w)
    while x < x1 + abs(dx):
        o = r.uniform(-2, 2)
        ctx.move_to(x + o, y0)
        ctx.line_to(x + dx + o, y1)
        x += step
    ctx.stroke()


def clip(ctx, pts, smooth=True):
    trace(ctx, curve(pts) if smooth else pts)
    ctx.clip()


def light(ctx, x, y, r, col=BLUE, a=0.6):
    gr = cairo.RadialGradient(x, y, 0, x, y, r)
    gr.add_color_stop_rgba(0, *col, a)
    gr.add_color_stop_rgba(0.3, *col, a * 0.45)
    gr.add_color_stop_rgba(1, *col, 0)
    if LIGHTS[0] is not None:
        m = ctx.get_matrix()
        ctx = LIGHTS[0]
        ctx.set_matrix(m)
    ctx.save()
    ctx.set_operator(cairo.OPERATOR_ADD)
    ctx.set_source(gr)
    ctx.arc(x, y, r, 0, 7)
    ctx.fill()
    ctx.restore()


# ------------------------------------------------------------------ head
def _outline(c):
    j, k, l = c.get("jaw", 1.0), c.get("cheek", 1.0), c.get("long", 1.0)
    half = [(0, -170), (54, -162), (94, -126), (108, -70), (105, -14), (101 * k, 34), (90 * j, 82), (64 * j, 128 * l),
            (30 * j, 154 * l)]
    return half + [(0, 161 * l)] + [(-x, y) for x, y in half[:0:-1]]


def eye(ctx, sx, c, look, opn, up, accent):
    """One eye. opn 0..1.4 = how far open; look = (x, y) -1..1; accent = colour of the glint, or None."""
    e = c.get("eye", 1.0)
    cx, cy = sx * 47, -12
    w, h = 31 * e, 19 * opn * e
    pts = [(cx - sx * w, cy + 5), (cx - sx * w * 0.35, cy - h), (cx + sx * w * 0.4, cy - h * 0.92), (cx + sx * w, cy + 1),
           (cx + sx * w * 0.4, cy + h * 0.72), (cx - sx * w * 0.4, cy + h * 0.78)]
    if opn < 0.12:
        brush(ctx, [(cx - w, cy + 3), (cx, cy + 9), (cx + w, cy + 3)], 7, salt=sx + 5)
        return
    ctx.save()
    trace(ctx, curve(pts))
    ctx.set_source_rgb(*g(0.97))
    ctx.fill_preserve()
    ctx.clip()
    ix, iy = cx + look[0] * 13, cy + look[1] * 7
    r = c.get("iris", 12.5) * e
    ctx.arc(ix, iy, r, 0, 7)
    ctx.set_source_rgb(*(accent or g(0.42)))
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(3.5)
    ctx.stroke()
    ctx.arc(ix, iy, r * c.get("pupil", 0.42), 0, 7)
    ctx.fill()
    ctx.rectangle(cx - w, cy - h - 4, 2 * w, h * 0.45)      # lid shadow on the eyeball
    ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.fill()
    ctx.arc(ix - r * 0.35, iy - r * 0.4, r * 0.24, 0, 7)
    ctx.set_source_rgb(1, 1, 1)
    ctx.fill()
    ctx.restore()
    brush(ctx, [pts[0], pts[1], pts[2], pts[3], (pts[3][0] + sx * 7, pts[3][1] + 5)], 9, salt=sx + 9, taper=0.4)
    brush(ctx, [pts[0], pts[5], pts[4], pts[3]], 3.5, salt=sx + 12)
    brush(ctx, [(cx - sx * w * 0.7, cy - h - 7), (cx, cy - h - 14), (cx + sx * w * 0.95, cy - h - 4)], 3.5, salt=sx + 15)


def mouth(ctx, c, smile, opn, tone):
    """smile -1..1.5, opn 0..1 (0 = closed)."""
    y = 98
    w = 36 + max(0, smile) * 34 - max(0, -smile) * 4 - (opn * 8 if smile < 0.2 else 0)
    lift = smile * 24
    top = [(-w, y - lift), (-w * 0.5, y - lift * 0.25 - 3), (0, y + lift * 0.12), (w * 0.5, y - lift * 0.25 - 3), (w, y - lift)]
    if opn > 0.04:
        d = 58 * opn if smile < 0.2 else 30 * opn + 10
        bot = [(w * 0.62, y + d * 0.78 - lift * 0.1), (0, y + d + lift * 0.25), (-w * 0.62, y + d * 0.78 - lift * 0.1)]
        ctx.save()
        trace(ctx, curve(top, False) + curve(bot, False))
        ctx.set_source_rgb(*INK)
        ctx.fill_preserve()
        ctx.clip()
        if smile > 0.2:                                      # two tight rows, a few teeth too many
            for row, yy, hh in ((0, y - lift - 6, d * 0.62 + lift), (1, y + d * 0.62, d)):
                ctx.rectangle(-w, yy, 2 * w, hh)
                ctx.set_source_rgb(*g(0.93 if row == 0 else 0.78))
                ctx.fill()
            ctx.set_source_rgb(*g(0.25))
            ctx.set_line_width(1.8)
            n = 13
            for i in range(1, n):
                x = -w + 2 * w * i / n
                ctx.move_to(x, y - 40)
                ctx.line_to(x * 0.96, y + d + 20)
            ctx.stroke()
            ctx.set_line_width(3)
            ctx.move_to(-w, y - lift + d * 0.45)
            ctx.curve_to(-w * 0.4, y + d * 0.62, w * 0.4, y + d * 0.62, w, y - lift + d * 0.45)
            ctx.stroke()
        elif not c.get("sing"):                              # somebody who sings shows no teeth (at the corners they look like fangs)
            ctx.rectangle(-w * 0.7, y - 6, w * 1.4, 13)
            ctx.set_source_rgb(*g(0.85))
            ctx.fill()
        ctx.restore()
        brush(ctx, bot, 5, salt=31)
        brush(ctx, top, 7, salt=32, taper=0.35)
    else:
        brush(ctx, top, 6.5, salt=33, taper=0.35)
        brush(ctx, [(-w * 0.4, y + 19), (0, y + 23), (w * 0.4, y + 19)], 4, salt=34)
        ctx.save()
        trace(ctx, curve([(-w * 0.75, y - 2), (-10, y - 10), (0, y - 7), (10, y - 10), (w * 0.75, y - 2), (0, y + 4)]))
        ctx.set_source_rgba(0, 0, 0, 0.28)
        ctx.fill()
        ctx.restore()
    for sx in (-1, 1):                                       # corners + smile folds
        brush(ctx, [(sx * (w - 2), y - lift - 6), (sx * (w + 5), y - lift + 1), (sx * (w + 1), y - lift + 9)], 5, salt=36 + sx)
        f = c.get("age", 0.4)
        if smile > 0.25 or f > 0.3:
            brush(ctx, [(sx * 27, 48), (sx * (38 + smile * 16), 66), (sx * (w + 14), y - lift + 4), (sx * (w + 9), y + 16)],
                  3 + 2.5 * max(f, smile * 0.7), salt=39 + sx)


def hair_back(ctx, c):
    st, v = c.get("hair", "short"), g(c.get("hair_v", 0.10))
    if st == "long":
        shape(ctx, [(0, -196), (90, -178), (132, -90), (134, 40), (140, 190), (108, 262), (0, 250), (-108, 262), (-140, 190),
                    (-134, 40), (-132, -90), (-90, -178)], v, 6, salt=50)


def hair_front(ctx, c):
    st, v = c.get("hair", "short"), g(c.get("hair_v", 0.10))
    hi = g(min(1, c.get("hair_v", 0.10) + 0.22))
    if st == "short":
        shape(ctx, [(-110, -34), (-117, -92), (-92, -160), (-30, -196), (44, -192), (100, -156), (118, -92), (110, -34), (99, -62),
                    (92, -104), (58, -128), (4, -118), (-44, -132), (-86, -108), (-99, -66)], v, 5, salt=51)
        for k in range(6):
            x = -70 + k * 28
            brush(ctx, [(x, -138 - (k % 2) * 8), (x + 14, -168), (x + 36, -184 + k * 3)], 3.5, hi, salt=60 + k)
    elif st == "bald":
        for sx in (-1, 1):
            shape(ctx, [(sx * 100, -80), (sx * 118, -66), (sx * 119, -12), (sx * 107, 14), (sx * 101, -24)], v, 4, salt=52 + sx)
        for k in range(3):
            brush(ctx, [(-50 + k * 8, -118 - k * 12), (0, -126 - k * 12), (52 - k * 8, -117 - k * 12)], 2.8, salt=70 + k)
    elif st == "slick":
        shape(ctx, [(-110, -30), (-116, -100), (-80, -172), (0, -198), (80, -172), (116, -100), (110, -30), (100, -80), (70, -138),
                    (0, -150), (-70, -138), (-100, -80)], v, 5, salt=51)
        for k in range(9):
            x = -72 + k * 18
            brush(ctx, [(x, -146 + abs(k - 4) * 4), (x * 0.95, -170), (x * 0.7, -190)], 3, hi, salt=60 + k)
    elif st == "long":                                       # centre part, curtains down both sides
        for sx in (-1, 1):
            shape(ctx, [(0, -192), (sx * 70, -180), (sx * 120, -110), (sx * 128, 20), (sx * 134, 170), (sx * 104, 200), (sx * 98, 60),
                        (sx * 97, -30), (sx * 72, -104), (sx * 6, -150)], v, 5, salt=53 + sx)
            for k in range(4):
                brush(ctx, [(sx * (30 + k * 16), -165 + k * 9), (sx * (88 + k * 8), -88), (sx * (104 + k * 6), 40),
                            (sx * (106 + k * 6), 160)], 3.2, hi, salt=80 + k + 9 * sx)


def head(ctx, c, look=(0, 0), opn=1.0, smile=0.0, mouth_open=0.0, brow=0.0, glow=0.0, col=BLUE, eye_col=None, shade=1):
    """Front-view head centred on the origin, ~330 units tall. glow 0..1 = accent light from below. shade: +1/-1 dark side."""
    base = c.get("tone", 0.80)
    out = _outline(c)
    sk, sh, dk = g(base), g(base * 0.50), g(base * 0.24)
    for sx in (-1, 1):                                       # ears
        ear = [(sx * 100, -34), (sx * 121, -42), (sx * 128, -12), (sx * 117, 24), (sx * 102, 32)]
        shape(ctx, ear, sh if sx == shade else sk, 5, salt=1 + sx)
        brush(ctx, [(sx * 107, -24), (sx * 118, -22), (sx * 112, 10)], 3.5, salt=3 + sx)
    shape(ctx, out, sk, 0, j=0.6, salt=10)
    ctx.save()
    clip(ctx, out)
    s = shade
    # the noir half: brow -> socket -> cheekbone -> jaw
    dark = [(s * 34, -190), (s * 50, -120), (s * 62, -60), (s * 82, -34), (s * 84, 10), (s * 66, 34), (s * 58, 62), (s * 70, 92),
            (s * 46, 126), (s * 26, 170), (s * 190, 180), (s * 190, -190)]
    shape(ctx, dark, sh, 0, salt=11)
    for sx in (-1, 1):                                       # sunken sockets + hollow cheeks
        shape(ctx, [(sx * 12, -34), (sx * 40, -46), (sx * 82, -36), (sx * 90, -6), (sx * 70, 24), (sx * 36, 24), (sx * 14, 6)],
              g(base * (0.40 if sx == s else 0.66)), 0, salt=12 + sx)
        shape(ctx, [(sx * 104, 30), (sx * 66, 46), (sx * 54, 78), (sx * 62, 108), (sx * 100, 96)],
              g(base * (0.30 if sx == s else 0.64)), 0, salt=14 + sx)
    shape(ctx, [(-26, 124), (0, 119), (26, 124), (18, 133), (-18, 133)], sh, 0, salt=16)
    ctx.save()
    clip(ctx, [(s * 80, -190), (s * 92, -60), (s * 92, 20), (s * 70, 60), (s * 78, 110), (s * 50, 170), (s * 190, 180), (s * 190, -190)])
    hatch(ctx, min(0, s * 130), -190, max(0, s * 130), 180, 10, 0.5 * s, 2.6)
    ctx.restore()
    if glow > 0:                                             # hard accent light on the down-facing planes
        a = min(1, glow)
        lit = tuple(0.25 * base + 0.85 * v for v in col)
        for sx in (-1, 1):
            shape(ctx, [(0, 176), (0, 140), (sx * 26, 136), (sx * 52, 112), (sx * 78, 66), (sx * 96, 30), (sx * 130, 40),
                        (sx * 120, 176)], lit, 0, salt=17 + sx, alpha=a)
            shape(ctx, [(sx * 40, 36), (sx * 64, 32), (sx * 88, 12), (sx * 82, 30), (sx * 60, 44), (sx * 42, 43)], lit, 0,
                  salt=19 + sx, alpha=a * 0.85)
            shape(ctx, [(sx * 16, -40), (sx * 46, -56), (sx * 84, -44), (sx * 66, -40), (sx * 40, -44)], lit, 0, salt=21 + sx,
                  alpha=a * 0.8)
        shape(ctx, [(-22, 44), (0, 38), (22, 44), (20, 60), (0, 64), (-20, 60)], lit, 0, salt=23, alpha=a)
        shape(ctx, [(-26, 82), (0, 76), (26, 82), (0, 90)], lit, 0, salt=24, alpha=a * 0.9)
    ctx.restore()
    # nose
    ctx.save()
    trace(ctx, curve([(s * 7, -26), (s * 13, 18), (s * 27, 46), (s * 15, 58), (0, 54), (s * 3, 10)]))
    ctx.set_source_rgba(0, 0, 0, 0.5 * (1 - 0.6 * glow))
    ctx.fill()
    ctx.restore()
    brush(ctx, [(s * 11, -30), (s * 9, 0), (s * 16, 30), (s * 27, 46), (s * 19, 58)], 5, salt=25)
    brush(ctx, [(-s * 25, 44), (-s * 27, 53), (-s * 17, 58)], 5, salt=26)
    brush(ctx, [(-19, 57), (-9, 53), (0, 61), (9, 53), (19, 57)], 6.5, salt=27)
    # eyes + bags + brows
    for sx in (-1, 1):
        eye(ctx, sx, c, look, opn, 0, eye_col)
        b = c.get("bags", 0.7)
        if b:
            brush(ctx, [(sx * 20, 12), (sx * 42, 25), (sx * 74, 14)], 4 * b + 1, salt=28 + sx)
            brush(ctx, [(sx * 26, 23), (sx * 46, 35), (sx * 70, 27)], 2.6 * b + 0.6, salt=30 + sx)
        by = -52 - brow * 14
        brush(ctx, [(sx * 16, by + 6 - brow * 8), (sx * 44, by - 8), (sx * 84, by + 6)], c.get("brow", 13), salt=44 + sx, taper=0.35)
        if c.get("age", 0.4) > 0.6:
            for k in range(3):
                brush(ctx, [(sx * 84, -14 + k * 7), (sx * 98, -20 + k * 14)], 2.4, salt=46 + k)
    if brow > 0.4 or c.get("age", 0.4) > 0.6:
        for k in range(2):
            brush(ctx, [(-52, -84 - k * 15), (0, -91 - k * 15), (52, -84 - k * 15)], 3, salt=90 + k)
    ctx.save()
    clip(ctx, out)                                          # a wide grin stops at the edge of the face
    mouth(ctx, c, smile, mouth_open, base)
    ctx.restore()
    if c.get("mustache"):
        shape(ctx, [(0, 66), (24, 64), (50, 82), (58, 98), (34, 92), (0, 84), (-34, 92), (-58, 98), (-50, 82), (-24, 64)],
              g(c.get("hair_v", 0.1)), 3, salt=95)
    if c.get("stubble"):
        r = random.Random(4)
        ctx.set_source_rgba(0, 0, 0, 0.45)
        for _ in range(110):
            a = r.uniform(0.05, 0.95) * math.pi
            q = r.uniform(0.80, 0.98)
            ctx.arc(math.cos(a) * 88 * q * c.get("jaw", 1), 62 + math.sin(a) * 88 * q, 1.7, 0, 7)
            ctx.fill()
    o = _jit(out, 1.0, 10)                                   # heavier line on the dark side
    trace(ctx, curve(o))
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(6)
    ctx.stroke()
    side = [p for p in out if p[0] * s >= 0 and p[1] > -80]
    side.sort(key=lambda p: p[1])
    brush(ctx, side, 13, salt=97, taper=0.5)
    hair_front(ctx, c)


def head_rear(ctx, c):
    """The same head seen from behind."""
    base = c.get("tone", 0.8)
    for sx in (-1, 1):
        shape(ctx, [(sx * 98, -30), (sx * 122, -38), (sx * 126, -8), (sx * 114, 26), (sx * 100, 30)], g(base * 0.5), 5, salt=1 + sx)
    shape(ctx, _outline(c), g(base * 0.5), 6, salt=10)
    v, hi = c.get("hair_v", 0.1), g(min(1, c.get("hair_v", 0.1) + 0.2))
    st = c.get("hair", "short")
    if st == "bald":
        shape(ctx, [(-112, -40), (-60, -10), (0, -4), (60, -10), (112, -40), (108, 40), (66, 78), (0, 84), (-66, 78), (-108, 40)], g(v),
              4, salt=51)
    elif st == "long":
        hair_back(ctx, c)
        for k in range(9):
            x = -100 + k * 25
            brush(ctx, [(x * 0.5, -176), (x, -60), (x * 1.08, 90), (x * 1.04, 235)], 3.5, hi, salt=60 + k)
    else:
        shape(ctx, [(0, -198), (76, -178), (118, -100), (112, 0), (84, 66), (40, 88), (0, 82), (-40, 88), (-84, 66), (-112, 0), (-118, -100),
                    (-76, -178)], g(v), 6, salt=51)
        for k in range(7):
            x = -72 + k * 24
            brush(ctx, [(x * 0.3, -170), (x, -80), (x * 0.8, 40)], 3.4, hi, salt=60 + k)


# ------------------------------------------------------------------ bodies
def limb(ctx, pts, w0, w1, fill, salt=0, lw=5):
    p = curve(pts, closed=False)
    n = len(p)
    L, R = [], []
    for i in range(n):
        a, b = p[max(0, i - 1)], p[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1
        hw = (w0 + (w1 - w0) * i / (n - 1)) / 2
        L.append((p[i][0] - dy / d * hw, p[i][1] + dx / d * hw))
        R.append((p[i][0] + dy / d * hw, p[i][1] - dx / d * hw))
    shape(ctx, (L + R[::-1])[::3], fill, lw, salt=salt, j=0.7)


def hand(ctx, x, y, ang, tone, s=1.0, side=1, spread=0.25, salt=0):
    """A relaxed hand hanging along `ang` (radians, 0 = down). Fingers a touch too long."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(s * side, s)
    limb(ctx, [(-16, 8), (-37, 34), (-38, 66)], 20, 12, g(tone * 0.85), salt + 7, 3.5)
    for k in (3, 2, 1, 0):
        a = (k - 1.5) * spread * 0.4
        bx = -19 + k * 12.5
        L = (70, 82, 78, 62)[k]
        limb(ctx, [(bx, 42), (bx + math.sin(a) * L * 0.5 + 1, 42 + L * 0.5), (bx + math.sin(a) * L - 3, 42 + L)], 17, 11, g(tone),
             salt + k, 3.5)
    shape(ctx, [(-19, -14), (19, -14), (29, 20), (27, 52), (0, 58), (-26, 52), (-28, 20)], g(tone), 0, salt=salt + 8)
    brush(ctx, [(-20, -12), (-29, 20), (-27, 50)], 4, salt=salt + 9)
    brush(ctx, [(20, -12), (30, 20), (28, 50)], 4, salt=salt + 10)
    ctx.restore()


def body(ctx, c, back=False, arms="down", shade=1, legs=True, glow=0.0, col=BLUE):
    """Standing body; origin = pit of the neck. Roughly 7 heads tall with a slightly long neck and long arms."""
    v = c.get("top", 0.32)
    w = c.get("build", 1.0)
    tone = c.get("tone", 0.8)
    top, topd = g(v), g(v * 0.45)
    if legs:
        pv = c.get("pants", 0.16)
        for sx in (-1, 1):
            limb(ctx, [(sx * 48 * w, 470), (sx * 56 * w, 720), (sx * 58 * w, 1010)], 104 * w, 62, g(pv * (0.55 if sx == shade else 1)),
                 100 + sx)
            shape(ctx, [(sx * 30 * w, 1004), (sx * 84 * w, 1004), (sx * 104 * w, 1050), (sx * 26 * w, 1052)], g(0.05), 5, salt=103 + sx)
    A = {"down": [((142, 92), (180, 270), (176, 476)), 0.0], "hold": [((142, 92), (196, 280), (92, 372)), None],
         "float": [((142, 92), (236, 236), (322, 356)), 0.95],
         "limp": [((138, 96), (172, 290), (160, 510)), 0.05]}[arms]
    def arm(sx):
        pts = [(sx * x * w, y) for x, y in A[0]]
        limb(ctx, pts, 84, 52, top if sx != shade else topd, 110 + sx)
        ex, ey = pts[-1]
        if arms == "hold":
            hand(ctx, ex, ey, sx * 1.15, tone * 0.9, 0.95, -sx, 0.35, 120 + sx * 9)
        else:
            hand(ctx, ex, ey, -sx * A[1], tone * (0.5 if sx == shade else 1), 0.95, sx, 0.25, 120 + sx * 9)
    if arms != "hold":
        arm(-1), arm(1)
    # neck (long)
    shape(ctx, [(-44, -110), (44, -110), (46, -20), (72, 24), (-72, 24), (-46, -20)], g(tone * 0.42), 5, salt=130)
    torso = [(0, 6), (74, 14), (150, 40), (192, 92), (176, 200), (150, 330), (148, 480), (0, 496), (-148, 480), (-150, 330), (-176, 200),
             (-192, 92), (-150, 40), (-74, 14)]
    torso = [(x * w, y) for x, y in torso]
    shape(ctx, torso, top, 0, salt=131)
    ctx.save()
    clip(ctx, torso)
    s = shade
    shape(ctx, [(s * 30, 0), (s * 60, 120), (s * 44, 260), (s * 72, 500), (s * 260, 520), (s * 260, -20)], topd, 0, salt=132)
    ctx.save()
    clip(ctx, [(s * 80, 0), (s * 100, 200), (s * 90, 500), (s * 260, 520), (s * 260, -20)])
    hatch(ctx, min(0, s * 240), 0, max(0, s * 240), 510, 13, 0.4 * s, 3)
    ctx.restore()
    if glow and not back:
        gr = cairo.RadialGradient(0, 330, 10, 0, 330, 300)
        gr.add_color_stop_rgba(0, *col, 0.9 * glow)
        gr.add_color_stop_rgba(1, *col, 0)
        ctx.set_source(gr)
        ctx.paint()
    ctx.restore()
    shape(ctx, torso, None, 6, salt=131)
    for k, (x0, y0, x1, y1) in enumerate(((-150, 190, -90, 250), (-146, 320, -70, 350), (140, 380, 60, 430), (-120, 440, -30, 470))):
        brush(ctx, [(x0 * w, y0), ((x0 + x1) / 2 * w, y0 + 14), (x1 * w, y1)], 4.5, salt=140 + k)
    if back:
        brush(ctx, [(0, 60), (4, 240), (0, 460)], 4, salt=150)
        brush(ctx, [(-70, 16), (0, 36), (70, 16)], 6, salt=151)
    elif c.get("collar", True):
        for sx in (-1, 1):
            shape(ctx, [(0, 72), (sx * 18, 26), (sx * 60, -6), (sx * 82, 26), (sx * 48, 78)], g(min(0.95, v * 1.25)), 5, salt=152 + sx,
                  smooth=False)
        brush(ctx, [(0, 72), (3, 260), (0, 484)], 4.5, salt=155)
        for k in range(4):
            ctx.arc(9, 130 + k * 92, 5, 0, 7)
            ctx.set_source_rgb(*INK)
            ctx.fill()
    if arms == "hold":
        arm(-1), arm(1)


def person(ctx, c, x, y, s=1.0, facing="front", tilt=0.0, turn_body=None, arms="down", shade=1, legs=True, head_dx=0, stretch=1.0, **face):
    """y = pit of the neck. facing: front/back for the head; turn_body: front/back for the body (default = facing)."""
    if HIDE[0]:
        return
    tb = turn_body or facing
    b = math.sin(_time[0] * 1.9 + x * 0.013)                 # they breathe, and the head is never quite still
    tilt += 0.012 * math.sin(_time[0] * 1.3 + x)
    ctx.save()
    ctx.translate(x, y + 3.5 * b * s)
    ctx.scale(s, s)
    if facing == "front":
        ctx.save(); ctx.translate(0, -205); hair_back(ctx, c); ctx.restore()
    body(ctx, c, tb == "back", arms, shade, legs, face.get("glow", 0), face.get("col", BLUE))
    ctx.translate(head_dx, -70)
    ctx.rotate(tilt)
    ctx.translate(0, -150)
    ctx.scale(stretch, 1)
    if facing == "front":
        lk = face.get("look", (0, 0))
        for sx in (-1, 1):
            EYES.append(ctx.user_to_device(sx * 47 + lk[0] * 13, -12 + lk[1] * 7))
    head(ctx, c, shade=shade, **face) if facing == "front" else head_rear(ctx, c)
    ctx.restore()


# ------------------------------------------------------------------ the cast (generic, invented faces)
CAST = {
    "you": dict(hair="short", hair_v=0.08, mustache=True, tone=0.80, top=0.36, jaw=1.02, age=0.5, bags=0.9),
    "wife": dict(hair="long", hair_v=0.07, tone=0.86, top=0.55, jaw=0.84, cheek=0.96, age=0.25, brow=8, build=0.82, pants=0.4),
    "brother": dict(hair="slick", hair_v=0.12, tone=0.74, top=0.24, stubble=True, jaw=1.08, age=0.4),
    "old": dict(hair="bald", hair_v=0.62, tone=0.84, top=0.18, age=1.0, jaw=0.94, cheek=0.9, long=1.05, brow=9, build=0.92),
    "friend": dict(hair="short", hair_v=0.14, tone=0.60, top=0.66, jaw=0.95, age=0.2),
    "doc": dict(hair="slick", hair_v=0.45, tone=0.86, top=0.85, age=0.7, jaw=0.92, long=1.04, pants=0.3),
}
