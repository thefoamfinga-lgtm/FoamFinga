"""More places, props and ready-made shots for the killer episodes, written to be used again: most functions return a scene (c, t, d).

    from .. import crime as X
    S.shot(X.two(C["you"], C["friend"]), PL.home), S.shot(X.news("BRIDE FOUND", "DEAD IN BATH"), PL.home), S.shot(X.him(K), M.lane) ...
"""
import math
import random

from . import hunt as HU, ink as I, kit as K, murder as M, places as PL, stock as S
from .ink import brush, g, light, person, shape
from .places import blob, fill, grad

W, H = 1080, 1920
ease = S.ease
WHITE = (0.98, 0.98, 0.98)


def also(*fs):
    """Several scenes on top of each other."""
    def f(c, t, d):
        for q in fs:
            q(c, t, d)
    return f


def at(u0, a, b):
    """a until u0 (share of the scene), then b."""
    return lambda c, t, d: a(c, t, d) if t < d * u0 else b(c, t - d * u0, d * (1 - u0))


# ------------------------------------------------------------------ people
def him(k, x=540, y=790, s=1.18, q=0.2, tilt=0.0, legs=True, t0=0.0):
    """The killer as everybody sees him: friendly, no colour, no lit eyes."""
    return lambda c, t, d: HU.figure(c, k, x, y, s, q=q * ease((t - t0 * d) / (0.7 * d)), lit=False, tilt=tilt, legs=legs)


def with_him(k, you, m="calm", u=0.5, q=0.24, side=1, s=1.1, look=(0.8, -0.1), table=None, legs=True):
    """You and him, side by side. table = height of a table in front of both."""
    def f(c, t, d):
        HU.figure(c, k, 540 + side * 200, 790, s, q=q * ease((t - d * 0.35) / (0.6 * d)), lit=False, legs=legs and table is None)
        person(c, you, 540 - side * 215, 880, s * 0.94, legs=legs and table is None, look=(look[0] * side, look[1]), **S.mood(m, u))
        if table:
            M.counter(c, table)
    return f


def two(a, b, ma="calm", mb="calm", s=1.15, table=None, turn=False):
    """Two people. turn = they look at us halfway through."""
    def f(c, t, d):
        lk = 0.0 if turn and t > d * 0.55 else 0.7
        person(c, a, 315, 760, s, legs=table is None, look=(lk, 0), **S.mood(ma, ease(t / d)))
        person(c, b, 775, 800, s * 0.95, legs=table is None, look=(-lk, 0), **S.mood(mb, ease(t / d)))
        if table:
            M.counter(c, table)
    return f


def alone(who, m="calm", x=540, y=860, s=0.95, look=None, facing="front", u=None):
    """Somebody small in a big place."""
    def f(c, t, d):
        kw = {} if facing != "front" else dict(look=look or (0.6 * math.sin(t * 1.3), 0), **S.mood(m, ease(t / d) if u is None else u))
        person(c, who, x, y, s, facing, **kw)
    return f


def walks_away(who, s0=1.0, s1=0.72, x=540, y=930, carry=None):
    def f(c, t, d):
        u = ease(t / d); s = s0 + (s1 - s0) * u
        person(c, who, x, y - 50 * u + 6 * abs(math.sin(t * 6)), s, "back")
        if carry:
            carry(c, x + 190 * s, y - 50 * u + 720 * s, s, 0.45)
    return f


def fade(who, m="calm", s=1.1, x=540, y=820, t0=0.35):
    """Somebody who is slowly not there any more."""
    def f(c, t, d):
        c.push_group(); person(c, who, x, y, s, look=(0, 0), **S.mood(m, 0.5)); c.pop_group_to_source(); c.paint_with_alpha(1 - 0.94 * ease((t - d * t0) / (d * 0.5)))
    return f


def reads(who, prop=None, m="fear", s=1.3, y=700, look=(0, 0.85)):
    """Somebody looks down at something on the table."""
    def f(c, t, d):
        person(c, who, 540, y, s, legs=False, look=look, **S.mood(m, 0.7 * ease(t / d))); M.counter(c, 1210)
        if prop:
            prop(c, t, d)
    return f


def police(cop, hat=M.helmet, m="calm", n=2, s=1.12, look=0.6):
    def f(c, t, d):
        for k, x in enumerate((230, 860)[:n] if n > 1 else (540,)):
            M.cop(c, cop, x, 770 + 20 * k, s, m, 0.5, hat, look=(look if x < 540 else -look if n > 1 else 0, 0.1))
    return f


def people(cast, n=12, dark=(), t0=0.6, cols=4, y0=760, dy=250, s0=0.60, col=None):
    """Rows of people looking at us; the ones in `dark` go black, or light up in `col`."""
    cast = list(cast)
    def f(c, t, d):
        for k in range(n):
            r, q = k // cols, k % cols
            m = min(cols, n - r * cols)
            x = 540 + (q - (m - 1) / 2) * (1000 / cols)
            off = k in dark and t > d * t0 + 0.10 * (k % 7)
            if off and col is None:
                c.push_group()
            person(c, cast[(k * 3 + r) % len(cast)], x, y0 + r * dy, s0 + 0.07 * r, look=(0, 0), **(dict(glow=0.8, col=col) if off and col else {}), **S.mood("dead" if off and col else "calm", 0.6))
            if off and col is None:
                p = c.pop_group(); c.set_source_rgb(0.012, 0.012, 0.015); c.mask(p)
    return f


# ------------------------------------------------------------------ paper
def ticket(c, x, y, s, a, b, col=None, tilt=0.0):
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s, s)
    shape(c, [(-300, -130), (300, -130), (300, -40), (270, 0), (300, 40), (300, 130), (-300, 130), (-300, 40), (-270, 0), (-300, -40)], g(0.92), 9, smooth=False)
    brush(c, [(150, -120), (152, 0), (150, 120)], 5, g(0.4), taper=0.05)
    K.text(c, a, -70, -30, 50, g(0.08), "Courier Prime", bold=True); K.text(c, b, -70, 78, 84, tuple(0.62 * v for v in col) if col else g(0.04), "Anton", bold=False)
    for k in range(4):
        brush(c, [(180, -70 + k * 44), (225, -68 + k * 44), (270, -70 + k * 44)], 9, g(0.3), taper=0.05)
    c.restore()


def tickets(a, b, col, line="PARIS"):
    """Two tickets, one after the other."""
    def f(c, t, d):
        ticket(c, 540, 690, 1.05, line, a, tilt=-0.05)
        if t > d * 0.45:
            ticket(c, 540, 1010, 1.05 + 0.25 * math.exp(-(t - d * 0.45) * 9), line, b, col, 0.04)
    return f


def news(*lines, name="THE DAILY NEWS", col=None, size=104, tilt=-0.03):
    """A front page."""
    def f(c, t, d):
        c.save(); c.translate(540, 850); c.rotate(tilt)
        shape(c, [(-360, -480), (360, -476), (356, 500), (-364, 496)], g(0.90), 10, smooth=False)
        K.text(c, name, 0, -388, 62, g(0.10), "Courier Prime", bold=True)
        for y in (-365, -355):
            brush(c, [(-330, y), (0, y + 1), (330, y)], 4, g(0.2), taper=0.02)
        for k, l in enumerate(lines):
            z = min(size, size * 640 / max(1.0, K.text_width(c, l, size, "Anton", False)))
            K.text(c, l, 0, -240 + (size - 104) * 0.9 + k * size * 1.16, z, tuple(0.6 * v for v in col) if col and k == len(lines) - 1 else g(0.03), "Anton", bold=False)
        y0 = -190 + (size - 104) * 0.9 + len(lines) * size * 1.16
        r = random.Random(4)
        for q in range(3):
            y = y0
            while y < 470:
                x = -330 + q * 226
                brush(c, [(x, y), (x + 100, y + 1), (x + (200 if r.random() < 0.8 else 110), y)], 7, g(0.5), taper=0.02, salt=q); y += 26
        c.restore()
    return f


def signs(who_hand=0.86, x=540, y=930, title="", sum_="", col=None):
    """A contract, and a hand that signs it."""
    def f(c, t, d):
        c.save(); c.translate(x, y); c.rotate(0.02)
        shape(c, [(-330, -420), (330, -416), (326, 420), (-334, 416)], g(0.92), 9, smooth=False)
        if title:
            z = min(76, 76 * 580 / max(1.0, K.text_width(c, title, 76, "Courier Prime", True))); K.text(c, title, 0, -300, z, g(0.06), "Courier Prime", bold=True)
        if sum_:
            K.text(c, sum_, 0, -90, min(170, 170 * 590 / max(1.0, K.text_width(c, sum_, 170, "Anton", False))), tuple(0.62 * v for v in col) if col else g(0.03), "Anton", bold=False)
        for k in range(4):
            brush(c, [(-270, -20 + k * 46), (0, -18 + k * 46), (270 - 90 * (k == 3), -20 + k * 46)], 7, g(0.55), taper=0.02)
        brush(c, [(-250, 330), (0, 332), (250, 330)], 5, g(0.2), taper=0.02)
        u = max(0.0, min(1.0, (t - d * 0.25) / (d * 0.5))); n = max(2, int(24 * u))
        pts = [(-220 + 17 * k, 296 + 26 * math.sin(k * 1.9) * (1 if k % 5 else 0.3)) for k in range(n)]
        if u > 0:
            c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.set_source_rgb(*g(0.04)); c.set_line_width(8); c.stroke()
        px, py = pts[-1] if u > 0 else (-220, 296)
        c.translate(px, py); c.rotate(0.55); shape(c, [(-3, 0), (12, -40), (14, -230), (-14, -230), (-12, -40)], g(0.12), 5, smooth=False); I.hand(c, 6, -110, 0.2, who_hand, 1.5, 1, 0.1, 4); c.restore()
    return f


def box_of(kind, n=9, label="", col=None):
    """A tin box, full of letters (or whatever kind(c, x, y, s, v, k) draws)."""
    def f(c, t, d):
        shape(c, [(210, 940), (250, 640), (830, 640), (870, 940)], g(0.22), 10, smooth=False)
        if col:
            light(c, 540, 930, 420, col, 0.55 * ease(t / d))
        for k in range(n):
            if t > d * 0.5 * k / n:
                kind(c, 330 + (k % 5) * 105, 950 - 34 * (k // 5) - 14 * (k % 2), 0.62, 0.8, k)
        shape(c, [(200, 960), (880, 960), (850, 1260), (230, 1260)], g(0.40), 11, smooth=False)
        if label:
            shape(c, [(330, 1050), (750, 1050), (750, 1170), (330, 1170)], g(0.92), 6, smooth=False)
            K.text(c, label, 540, 1136, min(66, 66 * 370 / max(1.0, K.text_width(c, label, 66, "Courier Prime", True))), g(0.05), "Courier Prime", bold=True)
    return f


def envelope(c, x, y, s, v=0.8, k=0):
    c.save(); c.translate(x, y); c.rotate(0.14 * math.sin(k * 2.7)); c.scale(s, s)
    shape(c, [(-150, -90), (150, -90), (150, 90), (-150, 90)], g(0.66 + 0.2 * (k % 2)), 7, smooth=False, salt=k); brush(c, [(-148, -88), (0, 20), (148, -88)], 7, g(0.15)); c.restore()


def bills(c, n, x0, x1, y0, y1, seed=4, s=1.0):
    r = random.Random(seed)
    for k in range(n):
        c.save(); c.translate(r.uniform(x0, x1), r.uniform(y0, y1)); c.rotate(r.uniform(-0.4, 0.4)); c.scale(s, 0.6 * s)
        shape(c, [(-90, -44), (90, -44), (90, 44), (-90, 44)], g(0.85), 6, smooth=False, salt=k); c.arc(0, 0, 25, 0, 7); c.set_source_rgb(*g(0.45)); c.fill(); c.restore()


def money(n=16):
    return lambda c, t, d: (M.counter(c, 1150), bills(c, int(n * min(1, t / (d * 0.6))), 250, 830, 1180, 1300, 4, 1.25))


def route(stops, col, t1=0.8):
    """over a dark map: cities joined by a line. stops = [(name, x, y), ...]"""
    def f(c, t, d):
        r = random.Random(6)
        for k in range(26):                                   # rivers and borders
            x, y = r.uniform(-60, 1000), r.uniform(200, 1500)
            brush(c, [(x, y), (x + r.uniform(-90, 190), y + r.uniform(40, 130)), (x + r.uniform(-60, 260), y + r.uniform(140, 330))], r.uniform(3, 7), g(0.22), salt=k)
        u = min(1.0, t / (d * t1)) * (len(stops) - 1)
        for k in range(len(stops) - 1):
            (_, x0, y0), (_, x1, y1) = stops[k], stops[k + 1]; q = max(0.0, min(1.0, u - k))
            if q > 0:
                light(c, x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, 150, col, 0.7)
                c.move_to(x0, y0); c.line_to(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q); c.set_source_rgb(*col); c.set_line_width(12); c.stroke()
        for k, (n, x, y) in enumerate(stops):
            if u >= k - 0.02:
                c.arc(x, y, 21, 0, 7); c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(8); c.stroke()
                K.text(c, n, max(300, min(780, x)), y - 44, 64, WHITE, "Anton", bold=False, outline=18, ink=(0, 0, 0))
    return f


# ------------------------------------------------------------------ props
def pills(col, throw=False):
    """An open hand with two pills in it."""
    def f(c, t, d):
        u = ease((t - d * 0.55) / 0.35) if throw else 0.0
        I.limb(c, [(980, 2000), (820, 1640), (640, 1330)], 230, 150, g(0.2), 5, 10)
        c.save(); c.translate(560, 1250); c.rotate(-0.35); c.scale(1, -1); I.hand(c, 0, 0, 0.0, 0.88, 4.6, 1, 0.28, 4); c.restore()
        for k, (x, y) in enumerate(((455, 1120), (545, 1050))):
            x, y = x - 420 * u * (1 + 0.2 * k), y - 520 * u + 1500 * max(0, u - 0.35) ** 2
            light(c, x, y, 150, col, 0.8); c.save(); c.translate(x, y); c.rotate(0.6 + 2.2 * k + 6 * u)
            shape(c, [(-46, -20), (-30, -27), (30, -27), (46, -20), (52, 0), (46, 20), (30, 27), (-30, 27), (-46, 20), (-52, 0)], WHITE, 7); shape(c, [(0, -27), (30, -27), (46, -20), (52, 0), (46, 20), (30, 27), (0, 27)], col, 5, smooth=False); c.restore()
    return f


def tub(c, x=540, y=1180, s=1.0, who=None, u=1.0, col=None, feet=False):
    """A bath on lion's feet, seen from the side; who = somebody in it (only the head, over the edge)."""
    c.save(); c.translate(x, y); c.scale(s, s)
    for k in range(9):                                        # steam
        q = (k * 0.37 + I._time[0] * 0.16) % 1
        blob(c, -300 + k * 76 + 26 * math.sin(I._time[0] + k), -190 - 420 * q, 70 + 90 * q, 0.7, 0.20 * (1 - q))
    if who:
        c.save(); c.rectangle(-900, -1200, 1800, 1100); c.clip(); person(c, who, -210, 20 + 70 * (1 - u), 0.86, legs=False, tilt=-0.10, look=(0.4, -0.2), **S.mood("calm", 0.2)); c.restore()
    if feet:
        for q in (0, 1):
            I.limb(c, [(300 + q * 40, -60), (322 + q * 46, -190), (336 + q * 50, -300)], 62, 44, g(0.88), q, 6); shape(c, [(312 + q * 50, -300), (330 + q * 50, -356), (376 + q * 50, -366), (372 + q * 50, -300)], g(0.9), 6)
    shape(c, [(-430, -120), (-420, 60), (-340, 200), (300, 200), (400, 60), (420, -120)], g(0.80), 11)
    shape(c, [(-450, -150), (440, -150), (448, -104), (-458, -104)], g(0.96), 9)
    for q in (-1, 1):
        shape(c, [(q * 290 - 34, 190), (q * 290 + 34, 190), (q * 320 + 20, 270), (q * 320 - 40, 276)], g(0.3), 7)
    shape(c, [(400, -130), (404, -260), (436, -300), (480, -290), (470, -262), (438, -256), (432, -130)], g(0.5), 6)
    c.restore()
    if col:
        light(c, x, y - 60, 480 * s, col, 0.5)


def bathroom(c):
    b = PL.Box(540, 800, 760, 900, 1120, 1.9)
    b.shell(c, 0.30, 0.20, 0.30, 0.16, 0.32, 0.6); b.tiles(c, 0.10, 1.0, 5, miss=0.02); b.floor(c, 6, check=0.45); b.edges(c, 6)
    PL.window(c, 700, 440, 130, 190, bars=(1, 1)); PL.bulb(c, 430, 300, 0.8, 0.8)


def organ(c, x=540, y=1080, s=1.0, v=0.26):
    """A small house organ."""
    c.save(); c.translate(x, y); c.scale(s, s)
    shape(c, [(-330, -420), (-290, -480), (290, -480), (330, -420), (330, 420), (-330, 420)], g(v), 11, smooth=False)
    for k in range(9):
        shape(c, [(-240 + k * 54, -390), (-206 + k * 54, -390), (-206 + k * 54, -150 - 40 * abs(k - 4)), (-240 + k * 54, -150 - 40 * abs(k - 4))], g(0.7), 6, smooth=False, salt=k)
    shape(c, [(-360, -20), (360, -20), (390, 60), (-390, 60)], g(0.95), 8, smooth=False)
    for k in range(20):
        if k % 7 not in (2, 6):
            shape(c, [(-330 + k * 34, -20), (-312 + k * 34, -20), (-308 + k * 34, 26), (-334 + k * 34, 26)], g(0.03), 0, smooth=False)
    for q in (-1, 1):
        shape(c, [(q * 100 - 60, 300), (q * 100 + 60, 300), (q * 100 + 74, 390), (q * 100 - 74, 390)], g(0.12), 7, smooth=False)
    c.restore()


def drum(c, x, y, s, col=None, open_=True, t=0.0):
    """A steel drum; col = something in it."""
    c.save(); c.translate(x, y); c.scale(s, s)
    shape(c, [(-210, -330), (210, -330), (214, 330), (-214, 330)], g(0.34), 12, smooth=False)
    for q in (-120, 110):
        shape(c, [(-222, q - 16), (222, q - 16), (222, q + 16), (-222, q + 16)], g(0.52), 6, smooth=False)
    brush(c, [(-150, -300), (-154, 0), (-150, 300)], 16, g(0.62), taper=0.2)
    c.save(); c.translate(0, -330); c.scale(1, 0.30); c.arc(0, 0, 214, 0, 7); c.restore(); c.set_source_rgb(*(g(0.02 if open_ else 0.46) if not col else tuple(0.75 * v for v in col))); c.fill_preserve(); c.set_source_rgb(*g(0.6)); c.set_line_width(16); c.stroke()
    if not open_:                                             # soldered shut
        c.save(); c.translate(0, -330); c.scale(1, 0.30); c.arc(0, 0, 176, 0, 7); c.restore(); c.set_source_rgb(*g(0.30)); c.set_line_width(7); c.stroke()
        shape(c, [(60, -352), (112, -352), (112, -326), (60, -326)], g(0.7), 5, smooth=False)
    c.restore()
    if col:
        light(c, x, y - 340 * s, 420 * s, col, 0.85)
        for k in range(12):
            q = (k * 0.31 + t * 0.22) % 1
            blob(c, x + (k - 6) * 26 * s + 40 * math.sin(t * 1.4 + k), y - 350 * s - 620 * s * q, (50 + 110 * q) * s, 0.75, 0.30 * (1 - q))


def bottles(c, x, y, s, n=3, col=(0.5, 0.5, 0.5)):
    """Big glass jars in wicker."""
    for k in range(n):
        c.save(); c.translate(x + (k - (n - 1) / 2) * 260 * s, y); c.scale(s, s)
        shape(c, [(-100, 160), (-116, -30), (-70, -120), (-30, -150), (-28, -210), (28, -210), (30, -150), (70, -120), (116, -30), (100, 160)], g(0.22), 9)
        shape(c, [(-98, 150), (-110, 0), (110, 0), (98, 150)], tuple(0.6 * v for v in col), 0); shape(c, [(-36, -244), (36, -244), (36, -206), (-36, -206)], g(0.6), 5, smooth=False)
        for q in range(5):
            brush(c, [(-104, 30 + q * 28), (0, 40 + q * 28), (104, 30 + q * 28)], 6, g(0.55), taper=0.05, salt=q)
        brush(c, [(-70, -70), (-88, 0), (-84, 40)], 9, g(0.85)); c.restore()


def teeth(c, x, y, s, col=None):
    """A set of false teeth."""
    if col:
        light(c, x, y, 420 * s, col, 0.8)
    c.save(); c.translate(x, y); c.scale(s, s)
    for q in (-1, 1):
        shape(c, [(-190, q * 34), (-160, q * 120), (0, q * 160), (160, q * 120), (190, q * 34), (0, q * 62)], g(0.42), 9)
        for k in range(8):
            a = -1 + 2 * (k + 0.5) / 8; h = 58 - 22 * abs(a)
            shape(c, [(a * 176 - 20, q * (40 + 14 * (1 - a * a))), (a * 176 + 20, q * (40 + 14 * (1 - a * a))), (a * 176 + 17, q * (40 + 14 * (1 - a * a) - h)), (a * 176 - 17, q * (40 + 14 * (1 - a * a) - h))], g(0.97), 5, salt=k)
    c.restore()


def pebble(c, x, y, s, col):
    light(c, x, y, 380 * s, col, 0.9)
    shape(c, [(x + math.cos(k * 0.9) * 74 * s * (1 + 0.14 * math.sin(k * 2.2)), y + math.sin(k * 0.9) * 62 * s) for k in range(7)], g(0.86), 9); shape(c, [(x - 30 * s, y - 34 * s), (x + 8 * s, y - 44 * s), (x - 8 * s, y - 14 * s)], WHITE, 0)


def tweezers(c, x, y, s):
    for q in (-1, 1):
        brush(c, [(x + q * 66 * s, y), (x + q * 110 * s, y - 260 * s), (x + 30 * q * s, y - 620 * s)], 24 * s, g(0.8), taper=0.1)


def black_car(c, x, y, s, flip=1):
    c.save(); c.translate(x, y); c.scale(s * flip, s)
    shape(c, [(-430, 60), (-420, -60), (-250, -90), (-170, -220), (130, -226), (220, -96), (390, -70), (430, 60)], g(0.13), 11)
    shape(c, [(-220, -96), (-156, -196), (-30, -198), (-30, -96)], g(0.55), 7, smooth=False); shape(c, [(0, -96), (0, -198), (116, -200), (180, -96)], g(0.55), 7, smooth=False)
    for q in (-270, 270):
        c.arc(q, 70, 92, 0, 7); c.set_source_rgb(*g(0.05)); c.fill_preserve(); c.set_source_rgb(*g(0.5)); c.set_line_width(12); c.stroke(); c.arc(q, 70, 34, 0, 7); c.set_source_rgb(*g(0.7)); c.fill()
    c.arc(412, -20, 26, 0, 7); c.set_source_rgb(*WHITE); c.fill(); c.restore(); light(c, x + 470 * s * flip, y - 20 * s, 330 * s, (1, 1, 0.92), 0.6)


# ------------------------------------------------------------------ places
def platform(c):
    """A railway platform at night, a train waiting."""
    PL.sky(c, 0.02, 0.20, 900, seed=11, clouds=16)
    shape(c, [(-60, 250), (1140, 330), (1140, 400), (-60, 330)], g(0.10), 8, smooth=False)
    for k in range(6):
        x = 60 + k * 210; shape(c, [(x - 13, 300), (x + 13, 300), (x + 13, 1180), (x - 13, 1180)], g(0.14), 6, smooth=False, salt=k)
    shape(c, [(-60, 560), (1140, 600), (1140, 1110), (-60, 1150)], g(0.17), 11, smooth=False)
    shape(c, [(-60, 540), (1140, 580), (1140, 620), (-60, 590)], g(0.36), 7, smooth=False)
    for k in range(5):
        x = 30 + k * 236
        shape(c, [(x, 690 + k * 5), (x + 150, 695 + k * 5), (x + 150, 860 - k * 3), (x, 862 - k * 3)], g(0.93 if k != 2 else 0.05), 8, smooth=False, salt=k)
        shape(c, [(x + 176, 680), (x + 214, 681), (x + 214, 1118), (x + 176, 1120)], g(0.09), 5, smooth=False, salt=k + 9)
    grad(c, 0, 1130, 0, H, 0.30, 0.08, [(-60, 1150), (W + 60, 1110), (W + 60, H + 60), (-60, H + 60)])
    shape(c, [(-60, 1160), (1140, 1118), (1140, 1150), (-60, 1200)], g(0.80), 6, smooth=False)
    r = random.Random(3)
    for k in range(30):
        x, y = r.uniform(-20, W), r.uniform(1240, 1860); brush(c, [(x, y), (x + 60, y + 4), (x + 150, y)], 5, g(0.05), salt=k)
    S.smoke(c, 940, 560, 150, 520, 0, 0.55, 18, 4, -0.5, 0.35)


def prairie(c, house=True, lit=True):
    """Nothing but grass, a trail, and one small house."""
    PL.sky(c, 0.05, 0.42, 900, moon=(230, 250, 56), seed=17, clouds=26)
    shape(c, [(-80, 960), (300, 925), (760, 940), (1160, 915), (1160, H + 60), (-80, H + 60)], g(0.16), 8)
    if house:
        c.save(); c.translate(700, 945); S.house(c, -120, 0, 240, 130, 0.30, 0.9 if lit else 0.0, (0.98, 0.95, 0.85)); c.restore()
    shape(c, [(300, H + 60), (610, 1200), (690, 1000), (716, 1000), (760, 1200), (820, H + 60)], g(0.34), 7)
    r = random.Random(5)
    for k in range(150):
        y = 980 + (k / 150) ** 1.5 * 900; x = r.uniform(-20, W); q = (y - 860) / 1000
        for m in range(3):
            brush(c, [(x + m * 13 * q, y), (x + m * 16 * q + 8, y - 60 * q), (x + m * 24 * q + 34 * q, y - 116 * q)], 6 * q + 1, g(r.choice((0.07, 0.36, 0.5))), salt=m)


def inn(c, bulge=0.0):
    """One room, a rough table, and a canvas curtain across it."""
    b = PL.Box(540, 800, 820, 900, 1120, 1.8)
    b.shell(c, 0.22, 0.14, 0.24, 0.10, 0.24, 0.6); b.boards(c, 9)
    shape(c, [(60, 380), (1020, 380), (1020, 396), (60, 396)], g(0.5), 5, smooth=False)
    shape(c, [(90, 396), (990, 396), (1000, 1290), (760, 1310), (540, 1292), (320, 1312), (80, 1290)], g(0.58), 9)
    for k in range(13):
        x = 110 + k * 70; brush(c, [(x, 404), (x + 12 * math.sin(k), 820), (x + 18 * math.sin(k * 2), 1290)], 9, g(0.30), salt=k)
    r = random.Random(8)
    for k in range(6):                                        # stains
        blob(c, r.uniform(300, 800), r.uniform(700, 1150), r.uniform(40, 100), 0.12, 0.30)
    b.edges(c, 5)


def behind_curtain(id_, col, x=640, y=880, s=1.05):
    """Somebody's outline, through the cloth."""
    def f(c, t, d):
        u = ease((t - d * 0.35) / (d * 0.4))
        if u > 0 and not I.HIDE[0]:
            c.push_group(); HU.man(c, id_, x + 12 * math.sin(t * 1.5), y, s, legs=True); p = c.pop_group(); c.set_source_rgba(0.02, 0.02, 0.025, 0.62 * u); c.mask(p)
    return f


def orchard(c, graves=0, lit=0.0, col=None):
    PL.sky(c, 0.08, 0.46, 900, seed=21, clouds=24)
    shape(c, [(-80, 930), (400, 900), (1160, 925), (1160, H + 60), (-80, H + 60)], g(0.24), 8)
    for k, (x, y, L) in enumerate(((130, 1010, 120), (420, 985, 105), (700, 985, 105), (980, 1010, 120), (40, 1230, 200), (1050, 1240, 200))):
        PL.tree(c, x, y, L, -1.55 + 0.1 * math.sin(k), 22 + 8 * (k > 3), random.Random(k + 3))
    r = random.Random(6)
    for k in range(70):
        y = r.uniform(990, 1880); x = r.uniform(-20, W); q = (y - 820) / 900
        brush(c, [(x, y), (x + 8, y - 34 * q), (x + 20, y - 62 * q)], 5 * q + 1, g(r.choice((0.08, 0.45))), salt=k)


def graves_in(n, col, x0=300, dx=240, y0=1130, dy=170, cols=3, t1=0.6):
    """Long narrow shapes in the ground, one after the other."""
    def f(c, t, d):
        m = n * min(1, t / (d * t1))
        for k in range(n):
            if k < m:
                r, q = k // cols, k % cols; s = 0.62 + 0.18 * r
                x, y = 540 + (q - (cols - 1) / 2) * dx * (1 + 0.16 * r), y0 + r * dy
                light(c, x, y, 190 * s, col, 0.45); shape(c, [(x - 62 * s, y - 60 * s), (x + 62 * s, y - 60 * s), (x + 92 * s, y + 70 * s), (x - 92 * s, y + 70 * s)], g(0.03), 9, smooth=False, salt=k)
    return f


def shed(c, bulb=True):
    """A brick workshop with one bulb."""
    b = PL.Box(540, 800, 760, 860, 1120, 1.9)
    b.shell(c, 0.24, 0.15, 0.22, 0.12, 0.26, 0.6)
    q0, q1 = b.p(-1, -1, b.Z), b.p(1, 1, b.Z)
    r = random.Random(4)
    for k in range(16):
        y = q0[1] + (q1[1] - q0[1]) * k / 16
        for q in range(9):
            x = q0[0] + (q1[0] - q0[0]) * (q + 0.5 * (k % 2)) / 9
            if x < q1[0] - 50:
                fill(c, [(x + 3, y + 3), (x + 70, y + 3), (x + 70, y + 34), (x + 3, y + 34)], 0.26 + r.uniform(-0.07, 0.08))
    b.floor(c, 7, step=0.12); b.grime(c, 4, 14); b.edges(c, 7)
    if bulb:
        PL.bulb(c, 540, 330, 1.0, 1.0)


def court(c):
    """A courtroom: panels, the judge's bench, the dock."""
    b = PL.Box(540, 780, 860, 900, 1150, 1.9)
    b.shell(c, 0.24, 0.16, 0.24, 0.12, 0.24, 0.6); b.boards(c, 9)
    q0, q1 = b.p(-1, -1, b.Z), b.p(1, 1, b.Z)
    for k in range(6):
        x = q0[0] + 20 + k * (q1[0] - q0[0] - 40) / 6; w = (q1[0] - q0[0] - 40) / 6 - 16
        shape(c, [(x, q0[1] + 60), (x + w, q0[1] + 60), (x + w, q1[1] - 40), (x, q1[1] - 40)], g(0.17), 6, smooth=False, salt=k)
    shape(c, [(400, 470), (540, 400), (680, 470), (680, 640), (400, 640)], g(0.34), 8, smooth=False)
    b.edges(c, 6)


def dock(k, col, q=0.2, lit=False, y=720):
    """Him, standing in the dock."""
    def f(c, t, d):
        HU.figure(c, k, 540, y, 1.2, q=q * ease((t - d * 0.4) / 0.6), glow=0.5 if lit else 0.0, col=col, lit=lit, legs=False)
        shape(c, [(150, 1180), (930, 1180), (930, 1230), (150, 1230)], g(0.5), 9, smooth=False)
        for z in range(11):
            x = 180 + z * 72; shape(c, [(x - 11, 1230), (x + 11, 1230), (x + 11, 1700), (x - 11, 1700)], g(0.34), 6, smooth=False, salt=z)
    return f


def dining(c):
    """A quiet hotel dining room."""
    b = PL.Box(540, 780, 860, 860, 1150, 2.2)
    b.shell(c, 0.34, 0.24, 0.34, 0.18, 0.40, 0.7); b.boards(c, 10); PL.wallpaper(b, c); b.edges(c, 6)
    PL.window(c, 300, 430, 150, 260, bars=(1, 2)); PL.window(c, 640, 430, 150, 260, bars=(1, 2))
    for x, y, s in ((260, 1130, 0.7), (830, 1130, 0.7)):
        shape(c, [(x - 170 * s, y), (x + 170 * s, y), (x + 200 * s, y + 220 * s), (x - 200 * s, y + 220 * s)], g(0.86), 8)
        c.save(); c.translate(x, y); c.scale(1, 0.26); c.arc(0, 0, 176 * s, 0, 7); c.restore(); c.set_source_rgb(*g(0.95)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(7); c.stroke()


def cloth_table(c, y=1220):
    shape(c, [(-60, y), (1140, y), (1200, 2000), (-120, 2000)], g(0.88), 9, smooth=False)
    for k in range(9):
        brush(c, [(40 + k * 130, y + 60), (30 + k * 134, y + 320), (20 + k * 138, y + 700)], 8, g(0.45), salt=k)
    for x in (300, 780):
        c.save(); c.translate(x, y + 60); c.scale(1, 0.34); c.arc(0, 0, 130, 0, 7); c.set_source_rgb(*g(0.98)); c.fill_preserve(); c.set_source_rgb(*g(0.3)); c.set_line_width(12); c.stroke(); c.arc(0, 0, 82, 0, 7); c.set_line_width(6); c.stroke(); c.restore()


# ------------------------------------------------------------------ 12/30: bar, pond, kitchen, rest home, barber shop ...
def saloon(c, sign=""):
    """Behind the bar: bottles left and right, a big dark mirror in the middle. Put M.counter in front."""
    b = PL.Box(540, 780, 840, 860, 1150, 2.0)
    b.shell(c, 0.24, 0.16, 0.22, 0.10, 0.24, 0.6); b.boards(c, 9)
    (x0, y0), (x1, y1) = b.p(-1, -1, b.Z), b.p(1, 1, b.Z)
    for k in range(12):
        x = x0 + (x1 - x0) * k / 12; brush(c, [(x, y0), (x + 2, (y0 + y1) / 2), (x, y1)], 4, g(0.08), taper=0.02, salt=k)
    shape(c, [(370, 480), (710, 480), (710, 980), (370, 980)], g(0.46), 9, smooth=False); grad(c, 370, 480, 710, 980, 0.30, 0.03, [(396, 506), (684, 506), (684, 954), (396, 954)])
    for q in range(3):
        brush(c, [(420 + q * 34, 930), (470 + q * 40, 740), (540 + q * 44, 530)], 5, g(0.5), salt=q)
    r = random.Random(12)
    for a, e in ((x0 + 16, 356), (724, x1 - 16)):
        for row in range(4):
            y = 560 + row * 150
            shape(c, [(a, y), (e, y), (e, y + 16), (a, y + 16)], g(0.46), 5, smooth=False, salt=row)
            x = a + 14
            while x < e - 30:
                h, v = r.uniform(74, 116), r.choice((0.12, 0.3, 0.55, 0.8))
                shape(c, [(x, y), (x, y - h * 0.62), (x + 9, y - h * 0.74), (x + 9, y - h), (x + 21, y - h), (x + 21, y - h * 0.74), (x + 30, y - h * 0.62), (x + 30, y)], g(v), 4, smooth=False, salt=int(x))
                shape(c, [(x + 3, y - h * 0.46), (x + 27, y - h * 0.46), (x + 27, y - h * 0.18), (x + 3, y - h * 0.18)], g(0.95 if v < 0.5 else 0.2), 0, smooth=False); x += r.uniform(38, 50)
    if sign:
        shape(c, [(300, 372), (780, 372), (780, 456), (300, 456)], g(0.86), 8, smooth=False); K.text(c, sign, 540, 440, min(66, 66 * 440 / max(1.0, K.text_width(c, sign, 66, "Anton", False))), g(0.05), "Anton", bold=False)
    b.edges(c, 6); PL.bulb(c, 540, 300)


def pond(c):
    """Behind the bar at night: a round cement pool and a high wire fence."""
    PL.sky(c, 0.02, 0.26, 900, moon=(820, 240, 60), seed=23, clouds=20)
    shape(c, [(-80, 930), (1160, 910), (1160, H + 60), (-80, H + 60)], g(0.15), 8, smooth=False)
    shape(c, [(-60, 930), (-60, 560), (150, 470), (390, 560), (390, 930)], g(0.24), 9, smooth=False); shape(c, [(-80, 566), (150, 456), (410, 566), (400, 590), (150, 490), (-70, 590)], g(0.07), 7, smooth=False)
    for k in range(8):
        brush(c, [(-50, 610 + k * 40), (170, 612 + k * 40), (386, 610 + k * 40)], 4, g(0.09), taper=0.02, salt=k)
    shape(c, [(70, 660), (170, 660), (170, 790), (70, 790)], g(0.92), 7, smooth=False); shape(c, [(250, 930), (250, 690), (350, 690), (350, 930)], g(0.03), 7, smooth=False)
    c.set_line_width(3.2); c.set_source_rgba(*g(0.62), 0.75)
    for k in range(-14, 30):                                  # the wire
        c.move_to(k * 60, 480); c.line_to(k * 60 + 520, 1000); c.move_to(k * 60 + 520, 480); c.line_to(k * 60, 1000)
    c.stroke()
    for k in range(6):
        x = 20 + k * 208; shape(c, [(x - 11, 440), (x + 11, 440), (x + 13, 1040), (x - 13, 1040)], g(0.44), 6, smooth=False, salt=k)
    shape(c, [(-20, 462), (1100, 462), (1100, 482), (-20, 482)], g(0.5), 5, smooth=False)
    c.save(); c.translate(540, 1420); c.scale(1, 0.60); c.arc(0, 0, 600, 0, 7); c.restore(); c.set_source_rgb(*g(0.46)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(10); c.stroke()
    c.save(); c.translate(540, 1420); c.scale(1, 0.58); c.arc(0, 0, 520, 0, 7); c.restore(); c.set_source_rgb(*g(0.07)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(12); c.stroke()
    r = random.Random(3)
    for k in range(44):
        a, q = r.uniform(0, 6.283), r.uniform(0.1, 0.86); x, y = 540 + math.cos(a) * 500 * q, 1420 + math.sin(a) * 290 * q
        brush(c, [(x - 40, y), (x, y + 5), (x + r.uniform(30, 90), y)], 5, g(r.choice((0.16, 0.4))), salt=k)


def gator(c, x, y, s, t=0.0, flip=1, col=None, glow=0.0, jaw=0.0):
    """An alligator lying in the water: only what sticks out. jaw 0..1 = the mouth opens."""
    c.save(); c.translate(x, y + 5 * math.sin(t * 1.3 + x)); c.scale(s * flip, s)
    for q in range(3):
        brush(c, [(-330 - q * 26, 34 + q * 12), (0, 48 + q * 14), (300 + q * 30, 30 + q * 12)], 5, g(0.5), salt=q)
    shape(c, [(60, 30), (130, -34), (260, -50), (420, -20), (560, 30)], g(0.30), 8)                  # the back
    for k in range(9):
        q = 100 + k * 46; h = 34 - 3 * abs(k - 3); yy = -26 - 14 * math.sin(min(1, k / 5) * 2.4)
        shape(c, [(q - 18, yy + 12), (q, yy - h), (q + 18, yy + 12)], g(0.5), 5, smooth=False, salt=k)
    if jaw > 0:
        shape(c, [(80, 24), (-60, 20 + 30 * jaw), (-300, 16 + 70 * jaw), (-318, 34 + 70 * jaw), (-60, 60 + 40 * jaw), (80, 46)], g(0.34), 7)
        c.save(); c.rotate(0.42 * jaw)
    shape(c, [(110, 34), (96, -44), (40, -80), (0, -66), (-60, -30), (-200, -26), (-262, -46), (-316, -28), (-326, 10), (-290, 32), (-60, 40)], g(0.44), 9)
    for k in range(10):                                        # teeth over the lip
        q = -300 + k * 34; shape(c, [(q, 26), (q + 20, 28), (q + 10, 56)], g(0.98), 4, smooth=False, salt=k)
    for k in range(7):
        c.arc(-240 + k * 34, -8 + 5 * (k % 2), 7, 0, 7); c.set_source_rgb(*g(0.24)); c.fill()
    c.arc(-296, -24, 9, 0, 7); c.set_source_rgb(*g(0.05)); c.fill()
    if col and glow:
        light(c, 36, -62, 150, col, 0.9 * glow)
    c.arc(36, -62, 30, 0, 7); c.set_source_rgb(*(tuple(min(1, 0.25 + 0.75 * v) for v in col) if col and glow > 0.3 else g(0.92))); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(7); c.stroke()
    shape(c, [(36, -88), (43, -62), (36, -36), (29, -62)], g(0.0), 0)
    shape(c, [(4, -70), (30, -98), (66, -84), (40, -80)], g(0.36), 5)
    if jaw > 0:
        c.restore()
    c.restore()


def register(c, x, y, s, flag="", col=None, u=1.0):
    """An old brass cash register; the flag jumps up in the window."""
    c.save(); c.translate(x, y); c.scale(s, s)
    shape(c, [(-330, 300), (330, 300), (330, 170), (-330, 170)], g(0.30), 10, smooth=False); shape(c, [(-290, 274), (290, 274), (290, 196), (-290, 196)], g(0.46), 6, smooth=False); shape(c, [(-40, 226), (40, 226), (40, 244), (-40, 244)], g(0.9), 5, smooth=False)
    shape(c, [(-300, 170), (300, 170), (270, -60), (200, -170), (-200, -170), (-270, -60)], g(0.52), 11, smooth=False)
    for row in range(4):
        for k in range(7):
            q, yy = (k - 3) * 66 * (1 - 0.06 * (3 - row)), -90 + row * 62
            c.arc(q, yy, 23, 0, 7); c.set_source_rgb(*g(0.95 if (k + row) % 5 else 0.14)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(6); c.stroke()
    shape(c, [(-250, -170), (250, -170), (250, -400), (0, -450), (-250, -400)], g(0.40), 11, smooth=False); shape(c, [(-214, -196), (214, -196), (214, -366), (-214, -366)], g(0.03), 8, smooth=False)
    if flag:
        c.save(); c.rectangle(-210, -362, 420, 164); c.clip(); yy = 190 * (1 - u)
        if col:
            light(c, 0, -280, 330, col, 0.9 * u)
        shape(c, [(-186, -346 + yy), (186, -346 + yy), (186, -206 + yy), (-186, -206 + yy)], g(0.97), 6, smooth=False); K.text(c, flag, 0, -240 + yy, min(104, 104 * 330 / max(1.0, K.text_width(c, flag, 104, "Anton", False))), tuple(0.62 * v for v in col) if col else g(0.03), "Anton", bold=False); c.restore()
    for q in (-1, 1):
        for k in range(3):
            brush(c, [(q * 226, -190 - k * 60), (q * 240, -215 - k * 60), (q * 226, -240 - k * 60)], 7, g(0.85), salt=k)
    brush(c, [(300, 90), (380, 40), (396, -60)], 22, g(0.7), taper=0.05); c.arc(398, -76, 26, 0, 7); c.set_source_rgb(*g(0.9)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(7); c.stroke()
    c.restore()


def beach(c):
    """Sand, a black sea, a low moon."""
    PL.sky(c, 0.03, 0.34, 760, moon=(270, 380, 60), seed=26, clouds=20)
    grad(c, 0, 760, 0, 1060, 0.05, 0.22, [(-60, 764), (W + 60, 764), (W + 60, 1080), (-60, 1060)])
    r = random.Random(7)
    for k in range(60):
        y = 776 + (k / 60) ** 1.3 * 260; x = r.uniform(-60, W); brush(c, [(x, y), (x + 60, y + 4), (x + 90 + 2 * k, y)], 3 + k * 0.06, g(0.7 if abs(x + 50 - 270) < 150 else 0.3), salt=k)
    shape(c, [(-80, 1060), (200, 1030), (520, 1070), (860, 1034), (1160, 1064), (1160, H + 60), (-80, H + 60)], g(0.36), 8); brush(c, [(-40, 1052), (300, 1040), (640, 1068), (1120, 1052)], 12, g(0.85), taper=0.1)
    for k in range(90):
        x, y = r.uniform(-20, W), r.uniform(1100, 1890); brush(c, [(x, y), (x + 34, y - 8), (x + 80, y)], 5, g(r.choice((0.16, 0.55))), salt=k)


def kitchen(c, window=True):
    """A small warm kitchen: a stove with a big pot, pans on the wall."""
    b = PL.Box(540, 790, 800, 880, 1130, 1.9)
    b.shell(c, 0.32, 0.22, 0.26, 0.14, 0.34, 0.6); b.floor(c, 6, check=0.35)
    (x0, y0), (x1, y1) = b.p(-1, -1, b.Z), b.p(1, 1, b.Z)
    for q in range(7):
        for k in range(9):
            fill(c, [(x0 + 4 + k * (x1 - x0) / 9, 860 + q * 74), (x0 - 4 + (k + 1) * (x1 - x0) / 9, 860 + q * 74), (x0 - 4 + (k + 1) * (x1 - x0) / 9, 926 + q * 74), (x0 + 4 + k * (x1 - x0) / 9, 926 + q * 74)], 0.46 + 0.07 * ((k + q) % 2))
    shape(c, [(x0 + 20, 520), (640, 520), (640, 532), (x0 + 20, 532)], g(0.6), 5, smooth=False)
    for k, q in enumerate((52, 40, 58, 34)):
        x = x0 + 90 + k * 108; brush(c, [(x, 534), (x + 2, 590), (x, 640)], 12, g(0.6), taper=0.05); c.arc(x, 640 + q, q, 0, 7); c.set_source_rgb(*g(0.14 + 0.1 * (k % 2))); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(7); c.stroke()
    if window:
        PL.window(c, 740, 470, 150, 220, bars=(1, 1))
    b.edges(c, 6)
    shape(c, [(690, 1010), (960, 1010), (980, 1390), (690, 1390)], g(0.16), 9, smooth=False); shape(c, [(676, 990), (980, 990), (984, 1022), (672, 1022)], g(0.40), 7, smooth=False); shape(c, [(730, 1090), (910, 1090), (914, 1250), (730, 1250)], g(0.07), 7, smooth=False)
    pot(c, 822, 985, 0.62); PL.bulb(c, 470, 300)


def pot(c, x, y, s, col=None, t=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    shape(c, [(-190, -250), (190, -250), (178, 0), (-178, 0)], g(0.30), 9, smooth=False); shape(c, [(-206, -270), (206, -270), (206, -236), (-206, -236)], g(0.62), 7, smooth=False)
    for q in (-1, 1):
        shape(c, [(q * 188, -190), (q * 246, -186), (q * 246, -140), (q * 186, -140)], g(0.5), 6)
    c.restore()
    if col:
        light(c, x, y - 270 * s, 420 * s, col, 0.8)
    for k in range(8 if t or col else 0):
        q = (k * 0.37 + t * 0.2) % 1; blob(c, x + (k - 4) * 34 * s, y - (280 + 460 * q) * s, (60 + 90 * q) * s, 0.8, 0.26 * (1 - q))


def postcard(c, x, y, s, lines=(), tilt=0.0, front=False, col=None, u=1.0):
    """front = the picture side: a little town and a sun."""
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s, s)
    shape(c, [(-380, -250), (380, -250), (380, 250), (-380, 250)], g(0.93), 10, smooth=False)
    if front:
        shape(c, [(-344, -214), (344, -214), (344, 214), (-344, 214)], g(0.55), 6, smooth=False); c.arc(190, -100, 52, 0, 7); c.set_source_rgb(*(col or g(0.98))); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(6); c.stroke()
        shape(c, [(-344, 60), (-200, -60), (-60, 40), (110, -30), (344, 70), (344, 214), (-344, 214)], g(0.30), 6)
        for k, h in enumerate((90, 150, 100, 210, 120, 80)):
            q = -250 + k * 84; shape(c, [(q, 170), (q, 170 - h), (q + 34, 140 - h), (q + 68, 170 - h), (q + 68, 170)], g(0.84), 6, smooth=False, salt=k); shape(c, [(q + 24, 170 - h + 40), (q + 46, 170 - h + 40), (q + 46, 170 - h + 74), (q + 24, 170 - h + 74)], g(0.05), 0, smooth=False)
    else:
        brush(c, [(70, -210), (72, 0), (70, 210)], 5, g(0.4), taper=0.02)
        shape(c, [(260, -214), (344, -214), (344, -110), (260, -110)], col or g(0.45), 6, smooth=False)
        for k in range(3):
            brush(c, [(110, 10 + k * 62), (220, 12 + k * 62), (344 - 60 * (k == 2), 10 + k * 62)], 6, g(0.35), taper=0.02, salt=k)
        n = int(sum(map(len, lines)) * u + 0.5)
        for k, l in enumerate(lines):
            if n > 0:
                K.text(c, l[:n], -350, -140 + k * 74, 54, g(0.05), "Courier Prime", bold=True, align="left")
            n -= len(l)
    c.restore()


def wine(c, x, y, s, u=1.0, col=(0.5, 0.5, 0.5)):
    """A stemmed glass, u = how full."""
    c.save(); c.translate(x, y); c.scale(s, s)
    bowl = [(-100, -300), (-112, -190), (-80, -80), (0, -36), (80, -80), (112, -190), (100, -300)]
    c.save(); I.clip(c, bowl); c.rectangle(-140, -40 - 190 * u, 280, 240 * u + 10); c.set_source_rgb(*(min(1, 0.10 + 0.8 * v) for v in col)); c.fill(); c.restore()
    c.set_source_rgba(1, 1, 1, 0.12); I.trace(c, I.curve(bowl)); c.fill()
    brush(c, [(-100, -300), (-112, -190), (-80, -80), (0, -36), (80, -80), (112, -190), (100, -300)], 11, g(0.95), taper=0.02)
    shape(c, [(-9, -40), (9, -40), (8, 130), (-8, 130)], g(0.92), 4, smooth=False); shape(c, [(-90, 146), (0, 122), (90, 146), (0, 162)], g(0.92), 6); c.restore()


def soap(c, x, y, s, v=0.8, k=0):
    """One bar, stamped (use with M.pile)."""
    c.save(); c.translate(x, y); c.scale(s, s)
    shape(c, [(-130, -80), (-96, -118), (134, -118), (134, -40), (100, 0), (-130, 0)], g(0.45 + 0.3 * v), 8, smooth=False, salt=k); shape(c, [(-130, -80), (100, -80), (100, 0), (-130, 0)], g(0.70 + 0.28 * v), 7, smooth=False, salt=k + 1)
    shape(c, [(-90, -62), (60, -62), (60, -18), (-90, -18)], None, 5, smooth=False, salt=k); c.restore()


def palms(c, t, d, col, tone=0.86, marks=("bars", "door"), t0=(0.25, 0.6)):
    """Two open hands; something appears in each palm."""
    for q, side in enumerate((-1, 1)):
        x = 540 + side * 215
        I.limb(c, [(x + side * 60, 2000), (x + side * 40, 1700), (x + side * 6, 1340)], 230, 150, g(0.18), 30 + q, 9)
        c.save(); c.translate(x, 1310); c.rotate(side * 0.10); c.scale(1, -1); I.hand(c, 0, 0, 0.0, tone, 4.6, -side, 0.42, 40 + q * 9); c.restore()
        for k in range(3):
            brush(c, [(x - 90 + k * 14, 1120 + k * 46), (x + 10, 1090 + k * 58), (x + 96 - k * 10, 1130 + k * 40)], 7, g(0.35), salt=k + q * 5)
        u = ease((t - d * t0[q]) / 0.3)
        if u > 0:
            light(c, x, 1170, 330, col, 0.95 * u); c.save(); c.translate(x, 1170); c.scale(0.4 + 0.6 * u, 0.4 + 0.6 * u); cc = tuple(0.12 + 0.6 * v for v in col)
            if marks[q] == "bars":
                shape(c, [(-74, -84), (74, -84), (74, 84), (-74, 84)], g(0.04), 9, smooth=False)
                for k in range(4):
                    shape(c, [(-58 + k * 34, -84), (-44 + k * 34, -84), (-44 + k * 34, 84), (-58 + k * 34, 84)], cc, 4, smooth=False, salt=k)
            else:
                shape(c, [(-96, 84), (-96, -20), (0, -100), (96, -20), (96, 84)], cc, 9, smooth=False)
                for k in (-1, 0, 1):
                    shape(c, [(k * 54 - 15, -10), (k * 54 + 15, -10), (k * 54 + 15, 34), (k * 54 - 15, 34)], g(0.04), 0, smooth=False)
                shape(c, [(-16, 84), (-16, 48), (16, 48), (16, 84)], g(0.04), 0, smooth=False)
            c.restore()


def rest_home(c, lit=1.0, seed=2, night=True):
    """A big wooden house with a porch and many windows. lit = share of windows with a light."""
    PL.sky(c, 0.03 if night else 0.22, 0.26 if night else 0.62, 900, moon=(850, 230, 52) if night else None, seed=28, clouds=22)
    shape(c, [(-80, 1190), (540, 1160), (1160, 1190), (1160, H + 60), (-80, H + 60)], g(0.15), 8)
    PL.tree(c, 60, 1200, 230, -1.45, 40, random.Random(6)); PL.tree(c, 1030, 1200, 220, -1.7, 38, random.Random(8))
    shape(c, [(210, 1180), (210, 590), (870, 590), (870, 1180)], g(0.36), 10, smooth=False)
    for k in range(17):
        brush(c, [(214, 622 + k * 34), (540, 624 + k * 34), (866, 622 + k * 34)], 3, g(0.14), taper=0.02, salt=k)
    shape(c, [(170, 604), (330, 420), (750, 420), (910, 604)], g(0.10), 10, smooth=False)
    for x in (400, 680):
        shape(c, [(x - 60, 560), (x - 60, 470), (x, 410), (x + 60, 470), (x + 60, 560)], g(0.40), 7, smooth=False); shape(c, [(x - 26, 550), (x - 26, 482), (x + 26, 482), (x + 26, 550)], g(0.03), 5, smooth=False)
    r = random.Random(seed)
    for row, y in enumerate((650, 830)):
        for k in range(5):
            x = 252 + k * 122; on = r.random() < lit
            shape(c, [(x - 8, y - 8), (x + 86, y - 8), (x + 86, y + 124), (x - 8, y + 124)], g(0.62), 5, smooth=False); shape(c, [(x, y), (x + 78, y), (x + 78, y + 116), (x, y + 116)], g(0.95 if on else 0.02), 5, smooth=False); brush(c, [(x, y + 58), (x + 39, y + 59), (x + 78, y + 58)], 7, g(0.5), taper=0.02)
    shape(c, [(170, 990), (910, 990), (940, 1030), (140, 1030)], g(0.09), 8, smooth=False)
    for k in range(6):
        x = 176 + k * 146; shape(c, [(x - 12, 1030), (x + 12, 1030), (x + 12, 1190), (x - 12, 1190)], g(0.82), 6, smooth=False, salt=k)
    shape(c, [(490, 1190), (490, 1050), (590, 1050), (590, 1190)], g(0.03), 7, smooth=False); shape(c, [(430, 1290), (460, 1190), (620, 1190), (650, 1290), (700, H + 60), (380, H + 60)], g(0.36), 7, smooth=False)


def hearse(c, x, y, s, flip=1, col=None):
    """A black carriage with glass sides and a coffin in it."""
    c.save(); c.translate(x, y); c.scale(s * flip, s)
    shape(c, [(-330, 40), (-330, -250), (250, -250), (250, 40)], g(0.09), 11, smooth=False); shape(c, [(-360, -250), (-300, -310), (230, -310), (290, -250)], g(0.05), 9, smooth=False)
    shape(c, [(-290, 0), (-290, -210), (210, -210), (210, 0)], g(0.55), 8, smooth=False); shape(c, [(-240, -30), (-220, -120), (130, -120), (160, -76), (130, -30)], g(0.10), 8, smooth=False)
    if col:
        light(c, -40, -90, 330, col, 0.7)
    for q in (-290, 170):
        shape(c, [(q, -210), (q + 40, -210), (q + 26, -120), (q + 38, 0), (q, 0)], g(0.03), 5)
    for q in (-300, -40, 220):
        shape(c, [(q - 12, -310), (q + 12, -310), (q + 26, -350), (q, -396), (q - 26, -350)], g(0.06), 6)
    shape(c, [(250, 40), (250, -90), (400, -60), (420, 40)], g(0.08), 9, smooth=False)
    for q in (-210, 170):
        c.arc(q, 90, 106, 0, 7); c.set_source_rgb(*g(0.5)); c.set_line_width(20); c.stroke()
        for k in range(6):
            a = k * math.pi / 6; c.move_to(q - math.cos(a) * 100, 90 - math.sin(a) * 100); c.line_to(q + math.cos(a) * 100, 90 + math.sin(a) * 100)
        c.set_line_width(7); c.stroke()
    c.restore(); light(c, x + 420 * s * flip, y - 60 * s, 280 * s, (1, 1, 0.92), 0.7)


def cot(c, x, y, s, who=None, m="sleep", flip=1, col=None):
    """An iron bed from the side; who = None: empty, made up fresh."""
    c.save(); c.translate(x, y); c.scale(s * flip, s)
    for q in (-320, 320):
        shape(c, [(q - 12, -230 if q < 0 else -130), (q + 12, -230 if q < 0 else -130), (q + 12, 150), (q - 12, 150)], g(0.6), 6, smooth=False)
    for k in range(4):
        brush(c, [(-320, -210 + k * 46), (-316, -190 + k * 46), (-320, -170 + k * 46)], 10, g(0.6))
    shape(c, [(-310, -10), (310, -10), (310, 60), (-310, 60)], g(0.5), 8, smooth=False)
    shape(c, [(-300, -10), (-290, -76), (-150, -80), (-130, -10)], g(0.95), 7)
    if who:
        c.save(); c.translate(-206, -52); c.rotate(-1.42); I.head(c, who, look=(0, 0), **S.mood(m, 1)); c.restore()
        shape(c, [(-150, 10), (-130, -96), (-20, -120), (160, -96), (306, -40), (316, 66), (-150, 66)], g(0.80), 8)
        for k in range(5):
            brush(c, [(-90 + k * 80, -92 + 10 * k), (-70 + k * 82, -30), (-90 + k * 84, 50)], 5, g(0.4), salt=k)
    else:
        shape(c, [(-130, -14), (310, -14), (314, 62), (-134, 62)], g(0.86), 7, smooth=False); shape(c, [(-130, -14), (-60, -14), (-60, 62), (-134, 62)], g(0.97), 5, smooth=False)
        if col:
            light(c, 0, -20, 330, col, 0.7)
    c.restore()


def barbershop(c):
    """A mirror, a shelf of bottles, a basin."""
    b = PL.Box(540, 790, 820, 880, 1130, 1.9)
    b.shell(c, 0.32, 0.22, 0.26, 0.14, 0.38, 0.6); b.floor(c, 7, check=0.6); b.edges(c, 6)
    shape(c, [(150, 450), (520, 450), (520, 930), (150, 930)], g(0.66), 10, smooth=False); grad(c, 150, 450, 520, 930, 0.42, 0.06, [(180, 480), (490, 480), (490, 900), (180, 900)])
    for q in range(3):
        brush(c, [(200 + q * 40, 880), (260 + q * 44, 690), (330 + q * 50, 500)], 5, g(0.66), salt=q)
    shape(c, [(130, 950), (540, 950), (540, 974), (130, 974)], g(0.55), 6, smooth=False)
    for k, (v, h) in enumerate(((0.8, 90), (0.2, 70), (0.55, 104), (0.95, 60), (0.3, 86), (0.7, 74))):
        x = 160 + k * 62; shape(c, [(x, 950), (x, 950 - h * 0.7), (x + 12, 950 - h * 0.8), (x + 12, 950 - h), (x + 26, 950 - h), (x + 26, 950 - h * 0.8), (x + 38, 950 - h * 0.7), (x + 38, 950)], g(v), 5, smooth=False, salt=k)
    shape(c, [(610, 440), (930, 440), (930, 570), (610, 570)], g(0.92), 8, smooth=False); K.text(c, "SHAVES", 770, 530, 72, g(0.05), "Anton", bold=False)
    PL.bulb(c, 560, 300)


def pole(c, x, y, s, t=0.0, col=None):
    """The striped pole outside a barber's."""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.save(); c.rectangle(-46, -300, 92, 600); c.set_source_rgb(*g(0.95)); c.fill_preserve(); c.clip()
    for k in range(-2, 9):
        q = -340 + k * 100 + (t * 70) % 100; shape(c, [(-60, q + 60), (60, q), (60, q + 48), (-60, q + 108)], col or g(0.16), 0, smooth=False)
    c.restore(); shape(c, [(-46, -300), (46, -300), (46, 300), (-46, 300)], None, 10, smooth=False)
    for q in (-1, 1):
        shape(c, [(-64, q * 300 - 20), (64, q * 300 - 20), (64, q * 300 + 20), (-64, q * 300 + 20)], g(0.4), 8, smooth=False); c.arc(0, q * 348, 40, 0, 7); c.set_source_rgb(*g(0.75)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(8); c.stroke()
    c.restore()


def customer(c, x, y, s, who, m="calm", look=(0, 0), foam=True):
    """In the barber's chair, under a sheet, lather up to the ears."""
    shape(c, [(x - 210 * s, y - 60 * s), (x + 210 * s, y - 60 * s), (x + 240 * s, y + 760 * s), (x - 240 * s, y + 760 * s)], g(0.12), 10, smooth=False)
    shape(c, [(x - 110 * s, y - 380 * s), (x + 110 * s, y - 380 * s), (x + 130 * s, y - 60 * s), (x - 130 * s, y - 60 * s)], g(0.16), 9)
    person(c, who, x, y, s, legs=False, look=look, **S.mood(m, 0.4))
    c.save(); c.translate(x, y); c.scale(s, s)
    shape(c, [(-60, -20), (60, -20), (200, 70), (270, 520), (0, 580), (-270, 520), (-200, 70)], g(0.95), 9)
    for k in range(5):
        brush(c, [(-80 + k * 40, 40), (-120 + k * 60, 280), (-170 + k * 85, 520)], 6, g(0.5), salt=k)
    if foam:
        for k in range(15):
            a = 0.15 + 2.84 * k / 14; c.arc(math.cos(a) * 82, -178 + math.sin(a) * 104, 30 + 7 * (k % 3), 0, 7); c.set_source_rgb(*g(0.99)); c.fill_preserve(); c.set_source_rgb(*g(0.55)); c.set_line_width(4); c.stroke()
        c.save(); c.translate(0, -168); c.scale(1, 0.72); c.arc(0, 40, 74, 0, 7); c.restore(); c.set_source_rgb(*g(0.99)); c.fill()
        shape(c, [(-36, -138), (0, -146), (36, -138), (0, -124)], g(0.2), 4)
    c.restore()


def piano(c, x, y, s, who=None, t=0.0, col=None):
    """An upright piano and whoever plays it, from behind."""
    c.save(); c.translate(x, y); c.scale(s, s)
    shape(c, [(-400, -300), (400, -300), (400, 420), (-400, 420)], g(0.12), 12, smooth=False); shape(c, [(-424, -330), (424, -330), (424, -290), (-424, -290)], g(0.26), 9, smooth=False)
    for q in (-1, 1):
        shape(c, [(q * 210 - 130, -250), (q * 210 + 130, -250), (q * 210 + 130, -40), (q * 210 - 130, -40)], g(0.20), 7, smooth=False)
        brush(c, [(q * 330, -190), (q * 350, -150), (q * 330, -120)], 12, g(0.8)); shape(c, [(q * 330 - 10, -260), (q * 330 + 10, -260), (q * 330 + 10, -196), (q * 330 - 10, -196)], g(0.95), 4, smooth=False)
        if t or col:
            light(c, q * 330, -280, 170, col or (1, 0.97, 0.85), 0.8)
    shape(c, [(-110, -240), (110, -240), (110, -60), (-110, -60)], g(0.95), 6, smooth=False)
    for k in range(5):
        brush(c, [(-90, -210 + k * 30), (0, -209 + k * 30), (90, -210 + k * 30)], 3, g(0.2), taper=0.02)
    shape(c, [(-420, 40), (420, 40), (440, 110), (-440, 110)], g(0.97), 9, smooth=False)
    for k in range(26):
        q = -410 + k * 32.4; brush(c, [(q, 44), (q - 1, 76), (q - 2, 108)], 3, g(0.1), taper=0.02)
        if k % 7 not in (2, 6):
            shape(c, [(q + 22, 42), (q + 42, 42), (q + 42, 82), (q + 22, 82)], g(0.02), 0, smooth=False)
    c.restore()
    if who:
        person(c, who, x, y - 30 * s + 6 * math.sin(t * 5), 1.02 * s, "back", tilt=0.05 * math.sin(t * 2.5))


def pages(c, rows, t=9.0, x=540, y=860, s=1.0, hot=None, col=None, title="", rate=22):
    """An open register: rows = [(date, name, what)]; row `hot` lights up."""
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(-0.02)
    shape(c, [(-440, -420), (0, -392), (440, -420), (440, 420), (0, 446), (-440, 420)], g(0.16), 12, smooth=False); shape(c, [(-416, -404), (0, -372), (416, -404), (416, 398), (0, 426), (-416, 398)], g(0.92), 8, smooth=False)
    if title:
        K.text(c, title, 0, -292, 58, g(0.08), "Courier Prime", bold=True)
    n = int(t * rate)
    for k, r_ in enumerate(rows):
        yy = -190 + k * 118
        on = k == hot
        if on and col:
            light(c, 0, yy - 16, 420, col, 0.55); shape(c, [(-396, yy - 66), (396, yy - 66), (396, yy + 26), (-396, yy + 26)], tuple(0.45 + 0.55 * v for v in col), 5, smooth=False)
        brush(c, [(-396, yy + 30), (0, yy + 32), (396, yy + 30)], 4, g(0.5), taper=0.02, salt=k)
        for q, (txt, xx) in enumerate(zip(r_, (-386, -205, 60))):
            K.text(c, txt[:max(0, n)], xx, yy, 40, g(0.04), "Courier Prime", bold=True, align="left"); n -= len(txt)
    c.restore()


def locked(c, x=540, y=930, s=1.0, col=None, u=0.0):
    """A plank door with a padlock; u = light through the cracks."""
    M.back_door(c, 0, x=x, y=y, s=s)
    if col and u:
        light(c, x, y + 100 * s, 760 * s, col, 0.8 * u)
        for q in (-1, 1):
            shape(c, [(x + q * 303 * s - 7, y - 585 * s), (x + q * 303 * s + 7, y - 585 * s), (x + q * 303 * s + 7, y + 755 * s), (x + q * 303 * s - 7, y + 755 * s)], tuple(0.3 + 0.7 * v for v in col), 0, smooth=False)
    c.save(); c.translate(x + 236 * s, y + 20 * s); c.scale(s, s)
    shape(c, [(-90, -50), (90, -50), (90, -10), (-90, -10)], g(0.5), 7, smooth=False); c.arc(0, 40, 46, math.pi, 0); c.set_source_rgb(*g(0.75)); c.set_line_width(17); c.stroke()
    shape(c, [(-72, 40), (72, 40), (66, 170), (-66, 170)], g(0.86), 9, smooth=False); c.arc(0, 92, 17, 0, 7); c.set_source_rgb(*g(0)); c.fill(); shape(c, [(-8, 96), (8, 96), (13, 142), (-13, 142)], g(0), 0, smooth=False); c.restore()


def big_key(c, x, y, s, a=0.0, col=None):
    if col:
        light(c, x, y, 420 * s, col, 0.8)
    c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s)
    c.arc(0, -210, 74, 0, 7); c.set_source_rgb(*g(0.84)); c.set_line_width(34); c.stroke(); c.arc(0, -210, 93, 0, 7); c.set_source_rgb(*I.INK); c.set_line_width(7); c.stroke()
    shape(c, [(-17, -124), (17, -124), (17, 250), (-17, 250)], g(0.84), 7, smooth=False); shape(c, [(15, 140), (92, 140), (92, 178), (54, 178), (54, 206), (92, 206), (92, 244), (15, 244)], g(0.84), 7, smooth=False); shape(c, [(-30, -132), (30, -132), (30, -104), (-30, -104)], g(0.6), 5, smooth=False); c.restore()


def subway(c):
    """New York, 1932: steps down into the dark, two lamps, tall windows behind."""
    M.roofs(c, on=0.25, seed=9)
    shape(c, [(-60, 1010), (1140, 1010), (1140, H + 60), (-60, H + 60)], g(0.17), 9, smooth=False)
    shape(c, [(250, 1020), (830, 1020), (960, H + 60), (120, H + 60)], g(0.02), 10, smooth=False)
    for k in range(9):
        q = k / 9; y = 1075 + 800 * q ** 1.25; w = 296 + 140 * q; shape(c, [(540 - w, y), (540 + w, y), (540 + w + 6, y + 16 + 20 * q), (540 - w - 6, y + 16 + 20 * q)], g(0.13 + 0.26 * q), 6, smooth=False, salt=k)
    for sx in (-1, 1):
        x = 540 + sx * 330
        shape(c, [(x - 15, 1030), (x + 15, 1030), (x + 15, 560), (x - 15, 560)], g(0.10), 7, smooth=False); blob(c, x, 520, 230, 0.9, 0.35); c.arc(x, 510, 54, 0, 7); c.set_source_rgb(*g(0.98)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(9); c.stroke()
        for k in range(6):
            shape(c, [(x + sx * (22 + k * 48) - 6, 1010), (x + sx * (22 + k * 48) + 6, 1010), (x + sx * (26 + k * 52) + 6, 1190), (x + sx * (26 + k * 52) - 6, 1190)], g(0.42), 4, smooth=False)
    shape(c, [(236, 420), (844, 420), (844, 552), (236, 552)], g(0.06), 10, smooth=False); K.text(c, "SUBWAY", 540, 531, 118, g(0.97), "Anton", bold=False)


def stage(c):
    """A theatre: curtains, footlights."""
    grad(c, 0, 0, 0, H, 0.05, 0.20); blob(c, 540, 800, 520, 0.95, 0.75, 1.3)
    shape(c, [(-60, 1340), (1140, 1340), (1140, 1480), (-60, 1480)], g(0.40), 9, smooth=False)
    for sx in (-1, 1):
        shape(c, [(540 + sx * 620, -40), (540 + sx * 250, -40), (540 + sx * 300, 500), (540 + sx * 420, 900), (540 + sx * 400, 1350), (540 + sx * 620, 1350)], g(0.26), 11)
        for k in range(6):
            q = 540 + sx * (300 + k * 52); brush(c, [(q, 0), (q + sx * 40, 640), (q + sx * 70, 1340)], 13, g(0.07), taper=0.05, salt=k)
    shape(c, [(-60, -60), (1140, -60), (1140, 330)] + [(1140 - k * 100, 330 + (70 if k % 2 else 0)) for k in range(1, 12)] + [(-60, 330)], g(0.34), 11)
    for k in range(11):
        brush(c, [(20 + k * 104, 0), (24 + k * 104, 170), (20 + k * 104, 330)], 9, g(0.10), taper=0.05, salt=k)
    shape(c, [(-60, 1480), (1140, 1480), (1140, H + 60), (-60, H + 60)], g(0.04), 9, smooth=False)
    for k in range(9):
        x = 60 + k * 120; blob(c, x, 1460, 120, 0.95, 0.4); shape(c, [(x - 40, 1500), (x - 34, 1448), (x + 34, 1448), (x + 40, 1500)], g(0.95), 6)
    for row in range(2):                                      # the audience
        for k in range(8):
            x, y = -10 + k * 150 + row * 70, 1720 + row * 130; c.arc(x, y, 62, 0, 7); c.set_source_rgb(*g(0.07 - 0.04 * row)); c.fill(); shape(c, [(x - 110, y + 180), (x - 90, y + 80), (x, y + 50), (x + 90, y + 80), (x + 110, y + 180)], g(0.07 - 0.04 * row), 0)


def stetson(c, x, y, s, tilt=0.0, badge=True):
    """A deputy's hat, over a head whose neck is at (x, y); with M.cop(hat=X.stetson)."""
    c.save(); c.translate(x, y - 70 * s); c.rotate(tilt); c.scale(s, s); c.translate(0, -150)
    shape(c, [(-90, -112), (-88, -220), (-50, -262), (0, -232), (50, -262), (88, -220), (90, -112), (0, -96)], g(0.20), 7); shape(c, [(-91, -140), (0, -124), (91, -140), (92, -112), (0, -96), (-92, -112)], g(0.05), 4, smooth=False)
    shape(c, [(-216, -140), (-130, -112), (0, -98), (130, -112), (216, -140), (168, -80), (0, -60), (-168, -80)], g(0.17), 7)
    c.restore()
    if badge:                                                 # a star on the chest
        c.save(); c.translate(x + 92 * s, y + 130 * s); c.scale(s, s)
        shape(c, [(math.cos(k * math.pi / 5 - math.pi / 2) * (42 if k % 2 == 0 else 18), math.sin(k * math.pi / 5 - math.pi / 2) * (42 if k % 2 == 0 else 18)) for k in range(10)], g(0.97), 5, smooth=False); c.restore()


def beer(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.save(); c.translate(100, -70); c.scale(0.8, 1); c.arc(0, 0, 62, -1.5, 1.5); c.restore(); c.set_source_rgb(*g(0.9)); c.set_line_width(20); c.stroke()
    shape(c, [(-90, -190), (90, -190), (80, 60), (-80, 60)], g(0.50), 9, smooth=False)
    for k in range(3):
        brush(c, [(-50 + k * 50, -150), (-48 + k * 48, -60), (-46 + k * 46, 40)], 7, g(0.72), taper=0.1, salt=k)
    for k in range(6):
        c.arc(-86 + k * 34, -200 - 14 * (k % 2), 32, 0, 7); c.set_source_rgb(*g(0.98)); c.fill_preserve(); c.set_source_rgb(*g(0.4)); c.set_line_width(4); c.stroke()
    c.restore()


def shovel(c, x, y, s, a=0.0):
    c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s)
    shape(c, [(-14, -420), (14, -420), (14, 200), (-14, 200)], g(0.5), 6, smooth=False); shape(c, [(-76, 190), (76, 190), (66, 380), (0, 430), (-66, 380)], g(0.78), 8); c.restore()


def broom(c, x, y, s, a=0.0):
    c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s)
    shape(c, [(-12, -520), (12, -520), (12, 260), (-12, 260)], g(0.56), 6, smooth=False); shape(c, [(-46, 250), (46, 250), (110, 500), (-110, 500)], g(0.68), 8, smooth=False)
    for k in range(7):
        brush(c, [(-34 + k * 11, 270), (-54 + k * 18, 390), (-90 + k * 30, 496)], 5, g(0.25), salt=k)
    c.restore()


def jar(c, x, y, s, label, col=None, v=0.7):
    """A chemist's jar."""
    if col:
        light(c, x, y - 60 * s, 460 * s, col, 0.9)
    c.save(); c.translate(x, y); c.scale(s, s)
    shape(c, [(-150, 200), (-156, -130), (-110, -190), (110, -190), (156, -130), (150, 200)], tuple(0.25 + 0.6 * q for q in col) if col else g(0.35), 11); shape(c, [(-120, -186), (120, -186), (120, -250), (-120, -250)], g(0.6), 8, smooth=False); shape(c, [(-46, -250), (46, -250), (40, -300), (-40, -300)], g(0.7), 7)
    brush(c, [(-124, -120), (-128, 0), (-122, 150)], 12, g(0.95)); shape(c, [(-128, -60), (128, -60), (128, 110), (-128, 110)], g(0.96), 7, smooth=False)
    K.text(c, label, 0, 52, min(84, 84 * 220 / max(1.0, K.text_width(c, label, 84, "Anton", False))), g(0.03), "Anton", bold=False); c.restore()


def tag(c, x, y, s, a, b, col=None, tilt=0.0):
    """A price tag on a string."""
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s, s)
    brush(c, [(0, -420), (6, -330), (0, -218)], 8, g(0.7), taper=0.02)
    shape(c, [(-90, -250), (90, -250), (220, -130), (220, 230), (-220, 230), (-220, -130)], g(0.94), 11, smooth=False); c.arc(0, -196, 24, 0, 7); c.set_source_rgb(*g(0.02)); c.fill()
    K.text(c, a, 0, -20, min(120, 120 * 380 / max(1.0, K.text_width(c, a, 120, "Anton", False))), tuple(0.60 * v for v in col) if col else g(0.03), "Anton", bold=False); K.text(c, b, 0, 150, 116, g(0.05), "Anton", bold=False); c.restore()


def candles(n, keep, t0=0.35, t1=0.8, col=(1, 0.95, 0.82), cols=5):
    """n candles; all but `keep` go out, one after the other."""
    order = list(range(n)); random.Random(5).shuffle(order); dead = {k: q for q, k in enumerate(order[:n - keep])}
    def f(c, t, d):
        for k in range(n):
            r, q = k // cols, k % cols; m = min(cols, n - r * cols)
            x, y = 540 + (q - (m - 1) / 2) * 186, 720 + r * 290; h = 130 + 34 * math.sin(k * 2.3)
            off = k in dead and t > d * (t0 + (t1 - t0) * dead[k] / max(1, len(dead)))
            shape(c, [(x - 34, y + 90), (x - 32, y + 90 - h), (x + 32, y + 90 - h), (x + 34, y + 90)], g(0.42 if off else 0.92), 8, smooth=False, salt=k); shape(c, [(x - 58, y + 84), (x + 58, y + 84), (x + 44, y + 112), (x - 44, y + 112)], g(0.45), 6, smooth=False, salt=k)
            brush(c, [(x, y + 88 - h), (x + 3, y + 76 - h), (x, y + 64 - h)], 6, g(0.1))
            if not off:
                w = 5 * math.sin(t * 9 + k); light(c, x, y + 30 - h, 190, col, 0.55)
                shape(c, [(x - 17, y + 58 - h), (x - 13 + w, y + 24 - h), (x + w, y - 14 - h), (x + 14 + w, y + 24 - h), (x + 17, y + 58 - h), (x, y + 72 - h)], tuple(col), 4, salt=k)
            else:
                blob(c, x + 6 * math.sin(t * 2 + k), y + 10 - h, 34, 0.6, 0.35, 1.8)
    return f


def cards(c, x, y, s, t=9.0):
    """Three fortune-telling cards: a sun, a road, a skull."""
    for k in range(3):
        u = ease((t - 0.25 * k) / 0.3); c.save(); c.translate(x + (k - 1) * 260 * s, y + 200 * (1 - u) + 14 * abs(k - 1)); c.rotate((k - 1) * 0.09); c.scale(s, s)
        shape(c, [(-108, -170), (108, -170), (108, 170), (-108, 170)], g(0.94), 9, smooth=False, salt=k); shape(c, [(-86, -148), (86, -148), (86, 148), (-86, 148)], None, 5, smooth=False, salt=k)
        if k == 0:
            c.arc(0, -10, 40, 0, 7); c.set_source_rgb(*g(0.2)); c.fill()
            for q in range(10):
                a = q * 0.628; brush(c, [(math.cos(a) * 52, -10 + math.sin(a) * 52), (math.cos(a) * 64, -10 + math.sin(a) * 64), (math.cos(a) * 78, -10 + math.sin(a) * 78)], 8, g(0.2))
        elif k == 1:
            shape(c, [(-60, 120), (-10, -60), (10, -60), (60, 120)], g(0.25), 6, smooth=False); shape(c, [(-80, -60), (-30, -110), (20, -66), (60, -100), (80, -60)], g(0.5), 5, smooth=False)
        else:
            shape(c, [(-50, -20), (-56, -70), (0, -112), (56, -70), (50, -20), (28, 0), (26, 40), (-26, 40), (-28, 0)], g(0.12), 6)
            for q in (-1, 1):
                c.arc(q * 22, -46, 13, 0, 7); c.set_source_rgb(*g(0.94)); c.fill()
        c.restore()


def church(c):
    """A stone wall and one tall stained window."""
    b = PL.Box(540, 780, 820, 900, 1150, 2.0)
    b.shell(c, 0.26, 0.18, 0.22, 0.10, 0.22, 0.6); b.floor(c, 7, step=0.2)
    r = random.Random(4)
    for k in range(12):
        for q in range(6):
            x, y = 140 + q * 140 + 60 * (k % 2), 360 + k * 84; fill(c, [(x + 3, y + 3), (x + 134, y + 3), (x + 134, y + 80), (x + 3, y + 80)], 0.22 + r.uniform(-0.05, 0.06))
    pts = [(300, 1010), (300, 560), (350, 400), (540, 270), (730, 400), (780, 560), (780, 1010)]
    shape(c, pts, g(0.5), 12); q = [(330, 990), (330, 570), (376, 424), (540, 308), (704, 424), (750, 570), (750, 990)]
    c.save(); I.trace(c, I.curve(q)); c.clip()
    for k in range(8):
        for m in range(6):
            x, y = 330 + m * 70 + r.uniform(-14, 14), 290 + k * 90 + r.uniform(-14, 14); shape(c, [(x, y), (x + 74, y + 8), (x + 66, y + 96), (x - 8, y + 88)], g(r.choice((0.35, 0.55, 0.8, 0.98))), 7, smooth=False, salt=k * 7 + m)
    c.restore(); shape(c, q, None, 9); blob(c, 540, 660, 420, 0.95, 0.35); b.edges(c, 6)


def mask(c, x, y, s, col=None, smile=1, tilt=0.0):
    """The laughing (or crying) mask of the theatre."""
    if col:
        light(c, x, y, 560 * s, col, 0.75)
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s, s)
    shape(c, [(0, -270), (150, -240), (230, -110), (215, 80), (110, 250), (0, 290), (-110, 250), (-215, 80), (-230, -110), (-150, -240)], g(0.96), 13)
    for q in (-1, 1):
        shape(c, [(q * 36, -70), (q * 90, -128 * smile if smile > 0 else -90), (q * 164, -84), (q * 150, -40), (q * 96, -72), (q * 50, -36)], g(0.02), 7); brush(c, [(q * 40, -150), (q * 100, -190), (q * 170, -140)], 13, g(0.05), taper=0.4)
    a = 1 if smile > 0 else -1; y0 = 60 if a > 0 else 170
    shape(c, [(-140, y0 - 20 * a), (0, y0 + 30 * a), (140, y0 - 20 * a), (96, y0 + 90 * a), (0, y0 + 136 * a), (-96, y0 + 90 * a)], g(0.02) if not col else tuple(0.3 * v for v in col), 9)
    brush(c, [(0, -50), (-16, 0), (8, 20)], 7, g(0.4)); c.restore()


def xmas(c, x, y, s, t=0.0):
    """A small tree with candles."""
    c.save(); c.translate(x, y); c.scale(s, s)
    shape(c, [(-20, 0), (20, 0), (20, 60), (-20, 60)], g(0.2), 6, smooth=False)
    for k in range(4):
        w, yy = 190 - k * 40, -k * 110; shape(c, [(-w, yy), (0, yy - 190), (w, yy), (w * 0.4, yy - 16), (0, yy + 8), (-w * 0.4, yy - 16)], g(0.16 + 0.03 * k), 8, smooth=False, salt=k)
    c.restore()
    for k, (dx, dy) in enumerate(((-120, -30), (30, -40), (110, -80), (-70, -170), (60, -210), (-20, -300), (0, -520))):
        light(c, x + dx * s, y + (dy - 20) * s, 100 * s, (1, 0.95, 0.8), 0.7); shape(c, [(x + (dx - 5) * s, y + dy * s), (x + (dx + 5) * s, y + dy * s), (x + (dx + 5) * s, y + (dy - 26) * s), (x + (dx - 5) * s, y + (dy - 26) * s)], g(0.95), 2, smooth=False)
        c.arc(x + dx * s, y + (dy - 36) * s, (8 + 2 * math.sin(t * 9 + k)) * s, 0, 7); c.set_source_rgb(1, 0.97, 0.85); c.fill()


def open_coffin(c, who, x=540, y=900, s=1.0, col=None, u=1.0, m="sleep"):
    """Seen from above: somebody who looks asleep."""
    if col:
        light(c, x, y - 40 * s, 900 * s, col, 0.75 * u)
    c.save(); c.translate(x, y); c.scale(s, s)
    out = [(-190, -520), (190, -520), (330, -190), (230, 820), (-230, 820), (-330, -190)]
    shape(c, out, g(0.26), 14, smooth=False); shape(c, [(q * 0.88, yy * 0.95 + 6) for q, yy in out], g(0.90), 9, smooth=False)
    shape(c, [(-150, -440), (150, -440), (176, -230), (-176, -230)], g(0.98), 6)
    c.save(); c.scale(0.92, 0.92); person(c, who, 0, -30, 1.0, legs=False, look=(0, 0), **S.mood(m, 1)); c.restore()
    shape(c, [(-250, 420), (0, 390), (250, 420), (204, 800), (-204, 800)], g(0.96), 8)
    for q in (-1, 1):                                         # folded hands
        I.limb(c, [(q * 170, 200), (q * 150, 330), (q * 40, 350)], 74, 50, g(who.get("top", 0.3)), 60 + q, 6)
    c.save(); c.translate(30, 340); c.rotate(1.35); I.hand(c, 0, -30, 0, who.get("tone", 0.85), 0.9, 1, 0.1, 70); c.restore(); c.save(); c.translate(-30, 352); c.rotate(-1.35); I.hand(c, 0, -30, 0, who.get("tone", 0.85), 0.9, -1, 0.1, 80); c.restore()
    c.restore()


# ------------------------------------------------------------------ 12/30, second batch: Paris, Cincinnati, Leeds, the Blue Mountains, Los Angeles
def paris(c):
    """Roofs at night and the tower."""
    M.roofs(c, on=0.45, seed=21)
    c.save(); c.translate(830, 900)
    for sx in (-1, 1):                                        # legs, waist, needle
        shape(c, [(sx * 190, 0), (sx * 150, -160), (sx * 96, -300), (sx * 50, -470), (sx * 14, -720), (sx * 4, -760), (0, -760), (0, -700), (sx * 26, -460), (sx * 60, -290), (sx * 96, -150), (sx * 118, 0)], g(0.34), 6, smooth=False, salt=sx + 2)
        for k in range(9):
            y = -30 - k * 70; w0, w1 = 178 * (1 + y / 760) ** 1.6 + 6, 178 * (1 + (y - 70) / 760) ** 1.6 + 6 if y > -690 else 5
            brush(c, [(sx * w0, y), (sx * (w0 + w1) * 0.42, y - 35), (sx * w1 * 0.6, y - 70)], 5, g(0.62), taper=0.05, salt=k)
    for y, w in ((-170, 160), (-310, 104), (-700, 24)):
        shape(c, [(-w, y), (w, y), (w, y + 22), (-w, y + 22)], g(0.5), 5, smooth=False)
    c.arc(0, -768, 9, 0, 7); c.set_source_rgb(*WHITE); c.fill(); blob(c, 0, -768, 120, 0.95, 0.5); c.restore()
    r = random.Random(3)
    for k in range(5):                                        # roofs in front of its feet
        x = 430 + k * 130; h = r.uniform(60, 130)
        shape(c, [(x, 1130), (x, 930 - h * 0.4), (x + 26, 880 - h * 0.4), (x + 120, 880 - h * 0.4), (x + 146, 930 - h * 0.4), (x + 146, 1130)], g(0.16), 7, smooth=False, salt=k)
        shape(c, [(x + 52, 960), (x + 90, 960), (x + 90, 1030), (x + 52, 1030)], g(0.94 if k % 2 else 0.03), 5, smooth=False)


def villa(c, near=False):
    """A pale house with front steps, in a dark garden. near = we stand in front of the steps."""
    PL.sky(c, 0.03, 0.30, 900, moon=(200, 240, 50), seed=31, clouds=20)
    PL.tree(c, 40, 1200, 260, -1.4, 44, random.Random(3)); PL.tree(c, 1050, 1190, 250, -1.75, 42, random.Random(9))
    c.save()
    if near:
        c.translate(540, 1200); c.scale(1.5, 1.5); c.translate(-540, -1130)
    shape(c, [(220, 1140), (220, 560), (860, 560), (860, 1140)], g(0.62), 10, smooth=False)
    shape(c, [(180, 574), (320, 390), (760, 390), (900, 574)], g(0.13), 10, smooth=False)
    for x in (380, 640):
        shape(c, [(x, 520), (x, 440), (x + 40, 410), (x + 80, 440), (x + 80, 520)], g(0.55), 6, smooth=False); shape(c, [(x + 18, 510), (x + 18, 456), (x + 62, 456), (x + 62, 510)], g(0.03), 5, smooth=False)
    for x, y, on in ((270, 640, 0), (490, 640, 0), (710, 640, 1), (270, 880, 0), (710, 880, 0)):
        for q in (-1, 1):
            shape(c, [(x + 50 + q * 58, y - 6), (x + 50 + q * 92, y - 6), (x + 50 + q * 92, y + 146), (x + 50 + q * 58, y + 146)], g(0.24), 5, smooth=False, salt=x + q)
            for m in range(5):
                brush(c, [(x + 50 + q * 62, y + 14 + m * 26), (x + 50 + q * 75, y + 15 + m * 26), (x + 50 + q * 88, y + 14 + m * 26)], 4, g(0.08), taper=0.05)
        shape(c, [(x, y), (x + 100, y), (x + 100, y + 140), (x, y + 140)], g(0.95 if on else 0.03), 6, smooth=False); brush(c, [(x + 50, y), (x + 51, y + 70), (x + 50, y + 140)], 7, g(0.5), taper=0.02)
    shape(c, [(440, 840), (640, 840), (640, 870), (440, 870)], g(0.30), 7, smooth=False); shape(c, [(472, 1040), (472, 872), (608, 872), (608, 1040)], g(0.05), 8, smooth=False); c.arc(588, 960, 8, 0, 7); c.set_source_rgb(*g(0.9)); c.fill()
    for k in range(5):                                        # the steps
        w = 96 + k * 22; shape(c, [(540 - w, 1040 + k * 26), (540 + w, 1040 + k * 26), (540 + w, 1066 + k * 26), (540 - w, 1066 + k * 26)], g(0.80 - 0.07 * k), 6, smooth=False, salt=k)
    c.restore()
    if not near:
        shape(c, [(-80, 1160), (440, 1140), (1160, 1160), (1160, H + 60), (-80, H + 60)], g(0.15), 8); shape(c, [(400, 1172), (690, 1172), (860, H + 60), (200, H + 60)], g(0.38), 7, smooth=False)
        for q, x in enumerate((60, 250, 830, 1010)):          # hedges
            shape(c, [(x - 110, 1300), (x - 90, 1190), (x - 20, 1160), (x + 60, 1180), (x + 110, 1290)], g(0.10), 7, salt=q)


def steps(c):
    """Close to the front steps: stone on top, black earth below."""
    PL.plaster(c, 0.40, 6)
    shape(c, [(360, 560), (360, -40), (720, -40), (720, 560)], g(0.05), 11, smooth=False); c.arc(676, 300, 18, 0, 7); c.set_source_rgb(*g(0.9)); c.fill()
    for k in range(4):
        w, y = 300 + k * 70, 560 + k * 92
        shape(c, [(540 - w, y), (540 + w, y), (540 + w + 24, y + 30), (540 - w - 24, y + 30)], g(0.86 - 0.08 * k), 8, smooth=False, salt=k); shape(c, [(540 - w - 24, y + 30), (540 + w + 24, y + 30), (540 + w + 24, y + 92), (540 - w - 24, y + 92)], g(0.40 - 0.04 * k), 8, smooth=False, salt=k + 5)
    earth(c, 925)


def earth(c, y0=-60):
    """Nothing but soil."""
    shape(c, [(-60, y0), (300, y0 - 14), (700, y0 + 10), (1140, y0 - 8), (1140, H + 60), (-60, H + 60)], g(0.12), 8 if y0 > 0 else 0)
    r = random.Random(int(y0) + 3)
    for k in range(230):
        x, y = r.uniform(-20, W + 20), r.uniform(max(0, y0 + 20), H); q = r.uniform(8, 34)
        shape(c, [(x + math.cos(a) * q * r.uniform(0.7, 1.2), y + math.sin(a) * q * 0.7) for a in (0, 1.2, 2.4, 3.7, 5.0)], g(r.uniform(0.04, 0.30)), 4, smooth=False, salt=k)
    for k in range(9):                                        # roots
        x, y = r.uniform(0, W), r.uniform(max(0, y0 + 60), H); brush(c, [(x, y), (x + r.uniform(-60, 60), y + 60), (x + r.uniform(-120, 120), y + 150)], r.uniform(5, 11), g(0.30), salt=k)


def woods(c):
    """A road through a forest at night."""
    PL.sky(c, 0.03, 0.36, 900, seed=33, clouds=16)
    shape(c, [(-80, 980), (1160, 960), (1160, H + 60), (-80, H + 60)], g(0.13), 8); shape(c, [(480, 990), (600, 985), (1000, H + 60), (60, H + 60)], g(0.32), 8, smooth=False)
    for z in (0.35, 0.5, 0.72, 1.0):
        r = random.Random(int(z * 100))
        for sx in (-1, 1):
            for k in range(3):
                x = 540 + sx * (150 + 330 * z + k * 210 * z + r.uniform(-20, 20)); y = 975 + 330 * (z - 0.3); w = 62 * z
                shape(c, [(x - w, y), (x - w * 0.6, y - 1500 * z), (x + w * 0.6, y - 1500 * z), (x + w, y)], g(0.05 + 0.10 * (1 - z)), 7, smooth=False, salt=k)
                for m in range(4):
                    yy = y - (330 + m * 210) * z; d_ = r.choice((-1, 1)); brush(c, [(x, yy), (x + d_ * 90 * z, yy - 70 * z), (x + d_ * 210 * z, yy - 96 * z)], 16 * z, g(0.06), salt=m)


def camera(c, x, y, s, flash=0.0, col=None, tilt=0.0):
    """A folding camera of the 1930s, seen from the front."""
    if col:
        light(c, x, y, 640 * s, col, 0.8)
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s, s)
    shape(c, [(-250, -160), (-220, -190), (220, -190), (250, -160), (250, 160), (220, 190), (-220, 190), (-250, 160)], g(0.14), 12, smooth=False)
    shape(c, [(-250, -120), (250, -120), (250, -96), (-250, -96)], g(0.62), 5, smooth=False)
    shape(c, [(-190, -250), (-60, -250), (-60, -190), (-190, -190)], g(0.30), 7, smooth=False); shape(c, [(-160, -236), (-90, -236), (-90, -204), (-160, -204)], g(0.9), 4, smooth=False)
    for q in (150, 210):
        shape(c, [(q - 24, -226), (q + 24, -226), (q + 24, -190), (q - 24, -190)], g(0.7), 5, smooth=False)
    for k in range(5):                                        # the bellows
        w = 170 - k * 14; shape(c, [(-w, -w * 0.92 + 20), (w, -w * 0.92 + 20), (w, w * 0.92 + 20), (-w, w * 0.92 + 20)], g(0.34 if k % 2 else 0.06), 5, smooth=False, salt=k)
    c.arc(0, 20, 96, 0, 7); c.set_source_rgb(*g(0.78)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(8); c.stroke(); c.arc(0, 20, 66, 0, 7); c.set_source_rgb(*g(0.02)); c.fill()
    c.arc(0, 20, 48, 0, 7); c.set_source_rgb(*(tuple(0.5 * v for v in col) if col else g(0.22))); c.fill(); c.arc(-18, 2, 14, 0, 7); c.set_source_rgb(*WHITE); c.fill()
    for k in range(10):
        a = k * 0.628; c.arc(math.cos(a) * 81, 20 + math.sin(a) * 81, 4, 0, 7); c.set_source_rgb(*g(0.1)); c.fill()
    c.restore()
    if flash > 0:
        light(c, x, y, 1500 * s, (1, 1, 1), flash)


def viewfinder(c, t, d, shot_at=0.62):
    """over the picture: what the camera sees; a white flash when it takes the photo."""
    u = max(0.0, 1 - abs(t - d * shot_at) / 0.10)
    c.set_source_rgb(*g(0.93))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = 540 + sx * 330, 830 + sy * 450
            c.rectangle(min(x, x - sx * 130), y - 6, 130, 12); c.rectangle(x - 6, min(y, y - sy * 130), 12, 130); c.fill()
    c.rectangle(500, 826, 80, 8); c.rectangle(536, 790, 8, 80); c.fill()
    if u > 0:
        c.set_source_rgba(1, 1, 1, 0.9 * u); c.rectangle(-400, -400, 1900, 2800); c.fill()


def photo(c, x, y, s, draw, tilt=0.0, v=0.30, w=300, h=360, col=None):
    """A print with a white border; draw(c) paints inside, origin = the middle."""
    if col:
        light(c, x, y, 760 * s, col, 0.8)
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s, s)
    shape(c, [(-w - 34, -h - 34), (w + 34, -h - 34), (w + 34, h + 74), (-w - 34, h + 74)], g(0.97), 9, smooth=False)
    c.save(); c.rectangle(-w, -h, 2 * w, 2 * h); c.set_source_rgb(*g(v)); c.fill_preserve(); c.clip()
    hide, I.HIDE[0] = I.HIDE[0], False                        # the people in it belong to the paper
    draw(c); I.HIDE[0] = hide; c.restore()
    shape(c, [(-w, -h), (w, -h), (w, h), (-w, h)], None, 7, smooth=False); c.restore()


def card(c, x, y, s, lines, tilt=0.0, col=None):
    """A visiting card."""
    if col:
        light(c, x, y, 560 * s, col, 0.8)
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s, s)
    shape(c, [(-300, -170), (300, -170), (300, 170), (-300, 170)], g(0.95), 9, smooth=False)
    for k, l in enumerate(lines):
        z = (72, 44, 40)[min(k, 2)]; K.text(c, l, 0, -30 + k * 74, min(z, z * 500 / max(1.0, K.text_width(c, l, z, "Courier Prime", True))), g(0.05), "Courier Prime", bold=True)
    c.restore()


def pancakes(c, x, y, s, t=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.save(); c.scale(1, 0.30); c.arc(0, 60, 250, 0, 7); c.restore(); c.set_source_rgb(*g(0.95)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(9); c.stroke()
    for k in range(5):
        c.save(); c.translate(9 * math.sin(k * 2.1), -k * 30); c.scale(1, 0.30); c.arc(0, 0, 178 - 5 * k, 0, 7); c.restore(); c.set_source_rgb(*g(0.42 + 0.09 * (k % 2))); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(8); c.stroke()
    shape(c, [(-34, -140), (0, -154), (38, -140), (34, -116), (-30, -114)], g(0.98), 5, smooth=False); c.restore()
    for k in range(6):
        q = (k * 0.37 + t * 0.2) % 1; blob(c, x + (k - 3) * 36 * s, y - (170 + 330 * q) * s, (40 + 70 * q) * s, 0.8, 0.26 * (1 - q))


def coal(c, x, y, s, n=60, seed=3):
    r = random.Random(seed)
    for k in range(n):
        u = r.random(); a = r.uniform(-1, 1); xx, yy = x + a * 330 * s * (1 - 0.75 * u), y - 300 * s * u; q = r.uniform(30, 62) * s
        shape(c, [(xx + math.cos(b) * q * r.uniform(0.8, 1.15), yy + math.sin(b) * q * 0.8) for b in (0, 1.1, 2.2, 3.3, 4.6)], g(r.choice((0.05, 0.10, 0.17))), 5, smooth=False, salt=k); brush(c, [(xx - q * 0.4, yy - q * 0.3), (xx, yy - q * 0.45), (xx + q * 0.4, yy - q * 0.2)], 5 * s, g(0.6), salt=k)


def ringbox(c, x, y, s, u=1.0, col=None):
    """A jeweller's box with two diamond rings; u -> 0: they are gone."""
    c.save(); c.translate(x, y); c.scale(s, s)
    shape(c, [(-290, -60), (-250, -330), (250, -330), (290, -60)], g(0.30), 11, smooth=False); shape(c, [(-240, -80), (-210, -296), (210, -296), (240, -80)], g(0.10), 7, smooth=False)
    shape(c, [(-300, -60), (300, -60), (290, 160), (-290, 160)], g(0.18), 11, smooth=False); shape(c, [(-270, -56), (270, -56), (250, 40), (-250, 40)], g(0.08), 7, smooth=False)
    for sx in (-1, 1):
        shape(c, [(sx * 110 - 54, -20), (sx * 110 + 54, -20), (sx * 110 + 50, 4), (sx * 110 - 50, 4)], g(0.0), 5, smooth=False)
        if u > 0:
            c.push_group(); yy = -90 - 260 * (1 - u)
            if col or u > 0.5:
                light(c, sx * 110, yy - 70, 210, col or (1, 1, 1), 0.8 * u)
            c.arc(sx * 110, yy, 56, 0, 7); c.set_source_rgb(*g(0.86)); c.set_line_width(17); c.stroke(); c.arc(sx * 110, yy, 66, 0, 7); c.set_source_rgb(*I.INK); c.set_line_width(5); c.stroke()
            shape(c, [(sx * 110 - 46, yy - 92), (sx * 110 - 26, yy - 118), (sx * 110 + 26, yy - 118), (sx * 110 + 46, yy - 92), (sx * 110, yy - 46)], WHITE, 6, smooth=False)
            for q in (-20, 20):
                brush(c, [(sx * 110 + q, yy - 114), (sx * 110 + q * 0.6, yy - 92), (sx * 110, yy - 50)], 4, g(0.4))
            c.pop_group_to_source(); c.paint_with_alpha(min(1, 1.6 * u))
    c.restore()


def horse(c, x, y, s, t=0.0, n=1, col=None):
    """A race horse at full speed, with its rider."""
    a = t * 13 + n; c.save(); c.translate(x, y + 9 * math.sin(a) * s); c.scale(s, s); v = 0.14 + 0.13 * (n % 3)
    for k, (hx, ph) in enumerate(((-130, 0.0), (-104, 0.7), (112, 2.6), (138, 3.3))):      # legs
        f = math.sin(a + ph); kx, ky = hx + 74 * f, 92 + 14 * math.cos(a + ph); fx, fy = kx + 78 * f - 26 * (1 - f), ky + 78 - 38 * max(0, math.cos(a + ph))
        I.limb(c, [(hx, 26), (kx, ky), (fx, fy)], 44, 18, g(v * (0.6 if k % 2 else 1)), k, 6); shape(c, [(fx - 14, fy - 6), (fx + 18, fy - 4), (fx + 24, fy + 18), (fx - 12, fy + 18)], g(0.03), 4, smooth=False)
    brush(c, [(-176, -40), (-250, -64 + 12 * math.sin(a)), (-320, -30 + 20 * math.sin(a + 1))], 40, g(0.05), taper=0.5)
    shape(c, [(-190, -30), (-160, -78), (-60, -80), (60, -76), (140, -92), (182, -40), (160, 34), (60, 46), (-60, 34), (-150, 48), (-196, 16)], g(v), 8)
    shape(c, [(112, -80), (190, -168), (246, -206), (306, -168), (352, -126), (340, -100), (290, -112), (246, -118), (206, -60), (170, 0)], g(v), 8)
    shape(c, [(238, -204), (246, -244), (264, -204)], g(v), 5, smooth=False); c.arc(268, -168, 8, 0, 7); c.set_source_rgb(*WHITE); c.fill()
    for k in range(6):                                        # mane
        brush(c, [(120 + k * 22, -92 - k * 20), (90 + k * 22, -112 - k * 20), (60 + k * 24, -104 - k * 18)], 10, g(0.04), salt=k)
    shape(c, [(-40, -80), (50, -80), (44, -52), (-34, -52)], g(0.95), 5, smooth=False); K.text(c, str(n), 6, -56, 30, g(0.05), "Anton", bold=False)
    I.limb(c, [(-6, -100), (44, -70), (20, -24)], 40, 26, g(0.93), 7, 6)                      # the rider
    shape(c, [(-44, -104), (-30, -176), (40, -214), (76, -190), (50, -130), (10, -92)], col or g(0.62), 7); I.limb(c, [(54, -186), (104, -150), (140, -132)], 30, 20, col or g(0.62), 8, 5)
    c.arc(88, -226, 32, 0, 7); c.set_source_rgb(*g(0.84)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(6); c.stroke(); shape(c, [(54, -232), (66, -264), (106, -266), (124, -234), (152, -226), (56, -220)], g(0.10), 5); c.restore()


def racetrack(c):
    PL.sky(c, 0.05, 0.44, 800, seed=36, clouds=24)
    shape(c, [(-60, 520), (700, 430), (1140, 460), (1140, 900), (-60, 900)], g(0.16), 9, smooth=False); shape(c, [(-80, 470), (700, 360), (1160, 390), (1160, 440), (700, 420), (-80, 530)], g(0.42), 8, smooth=False)
    r = random.Random(5)
    for row in range(6):                                      # the stand, full of people
        for k in range(30):
            x, y = -40 + k * 40 + 18 * (row % 2), 590 + row * 48 - 0.05 * k * 40; c.arc(x, y, 14, 0, 7); c.set_source_rgb(*g(r.uniform(0.3, 0.8))); c.fill(); c.arc(x, y + 30, 19, 3.14, 0); c.set_source_rgb(*g(r.uniform(0.05, 0.35))); c.fill()
    for y, v in ((880, 0.9), (1560, 0.95)):
        shape(c, [(-60, y), (1140, y), (1140, y + 18), (-60, y + 18)], g(v), 6, smooth=False)
        for k in range(8):
            shape(c, [(k * 160 - 20, y), (k * 160 - 4, y), (k * 160 - 4, y + 90), (k * 160 - 20, y + 90)], g(v), 5, smooth=False, salt=k)
    grad(c, 0, 960, 0, 1560, 0.24, 0.36, [(-60, 966), (W + 60, 966), (W + 60, 1556), (-60, 1556)])
    for k in range(60):
        x, y = r.uniform(-60, W), r.uniform(990, 1540); brush(c, [(x, y), (x + 50, y + 3), (x + 120, y)], 5, g(r.choice((0.14, 0.52))), salt=k)
    shape(c, [(-60, 1650), (1140, 1650), (1140, H + 60), (-60, H + 60)], g(0.12), 7, smooth=False)


def wheelchair(c, x, y, s, who, m="sick", look=(0, 0), roll=0.0, u=1.0):
    """Somebody in an old wicker wheelchair, a blanket over the knees. y = the pit of his neck."""
    c.save(); c.translate(x, y); c.scale(s, s)
    shape(c, [(-190, -70), (-150, -130), (150, -130), (190, -70), (200, 520), (-200, 520)], g(0.44), 11)
    for k in range(9):
        brush(c, [(-184, -60 + k * 62), (0, -70 + k * 62), (184, -60 + k * 62)], 5, g(0.14), taper=0.02, salt=k)
    c.restore()
    person(c, who, x, y, s, legs=False, look=look, **S.mood(m, u))
    c.save(); c.translate(x, y); c.scale(s, s)
    shape(c, [(-190, 380), (-60, 340), (60, 340), (190, 380), (216, 640), (170, 820), (-170, 820), (-216, 640)], g(0.30), 10)
    for k in range(5):
        brush(c, [(-150 + k * 74, 370), (-160 + k * 80, 580), (-140 + k * 70, 810)], 7, g(0.62), salt=k); brush(c, [(-196, 440 + k * 80), (0, 424 + k * 80), (196, 440 + k * 80)], 7, g(0.62), taper=0.1, salt=k + 9)
    for sx in (-1, 1):
        shape(c, [(sx * 170, 300), (sx * 250, 300), (sx * 250, 340), (sx * 170, 340)], g(0.6), 7, smooth=False)
        c.save(); c.translate(sx * 262, 620); c.scale(0.34, 1); c.arc(0, 0, 270, 0, 7); c.set_source_rgb(*g(0.8)); c.set_line_width(26); c.stroke(); c.set_line_width(7)
        for k in range(8):
            a = k * math.pi / 8 + roll; c.move_to(-math.cos(a) * 256, -math.sin(a) * 256); c.line_to(math.cos(a) * 256, math.sin(a) * 256)
        c.stroke(); c.arc(0, 0, 36, 0, 7); c.set_source_rgb(*g(0.2)); c.fill(); c.restore()
    c.restore()


def pointing(c, x, y, a, s=1.0, tone=0.84, sleeve=0.2):
    """Our own arm, coming in from below, one finger out. a = angle."""
    c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s)
    I.limb(c, [(0, 900), (8, 480), (0, 130)], 250, 150, g(sleeve), 3, 10); shape(c, [(-84, 150), (84, 150), (90, 90), (-90, 90)], g(0.93), 8, smooth=False)
    shape(c, [(-74, 100), (-84, -40), (-60, -104), (40, -112), (84, -60), (78, 100)], g(tone), 9)
    I.limb(c, [(-34, -80), (-36, -200), (-40, -316)], 52, 34, g(tone), 5, 8); shape(c, [(-54, -290), (-28, -290), (-28, -322), (-52, -322)], g(min(1, tone + 0.12)), 4)
    for k in range(3):
        shape(c, [(-2 + k * 30, -104 + 14 * k), (26 + k * 30, -100 + 16 * k), (26 + k * 28, -14), (-2 + k * 28, -20)], g(tone * 0.92), 6, salt=k)
    I.limb(c, [(-70, 40), (-30, -6), (30, -14)], 46, 36, g(tone), 6, 7); c.restore()


def straps_chair(c, x, y, s, col=None):
    """An empty wooden chair with straps, nobody in it."""
    if col:
        light(c, x, y - 100 * s, 620 * s, col, 0.7)
    c.save(); c.translate(x, y); c.scale(s, s)
    for sx in (-1, 1):
        shape(c, [(sx * 130, -560), (sx * 168, -560), (sx * 172, 60), (sx * 134, 60)], g(0.36), 9, smooth=False, salt=sx)
    for k in range(4):
        shape(c, [(-134, -520 + k * 130), (134, -520 + k * 130), (134, -444 + k * 130), (-134, -444 + k * 130)], g(0.46), 8, smooth=False, salt=k)
    shape(c, [(-180, 40), (180, 40), (236, 150), (-236, 150)], g(0.60), 10, smooth=False); shape(c, [(-236, 150), (236, 150), (236, 196), (-236, 196)], g(0.32), 9, smooth=False)
    for sx in (-1, 1):
        shape(c, [(sx * 150, -120), (sx * 240, -110), (sx * 262, -74), (sx * 150, -80)], g(0.55), 8, smooth=False); shape(c, [(sx * 214, -90), (sx * 246, -90), (sx * 240, 150), (sx * 208, 150)], g(0.30), 8, smooth=False); shape(c, [(sx * 196, 196), (sx * 236, 196), (sx * 240, 520), (sx * 200, 520)], g(0.30), 9, smooth=False)
        brush(c, [(sx * 236, -96), (sx * 262, 0), (sx * 230, 74)], 18, g(0.06), taper=0.1); shape(c, [(sx * 216, 64), (sx * 246, 64), (sx * 246, 100), (sx * 216, 100)], g(0.9), 5, smooth=False)
    brush(c, [(-134, -290), (0, -262), (134, -290)], 24, g(0.07), taper=0.05); shape(c, [(-22, -296), (22, -296), (22, -244), (-22, -244)], g(0.9), 5, smooth=False); c.restore()


def cottage(c):
    """A low room around 1800: beams, a hearth, a small window."""
    b = PL.Box(540, 790, 800, 720, 1120, 1.9)
    b.shell(c, 0.34, 0.24, 0.20, 0.10, 0.38, 0.6); b.boards(c, 7)
    for k in range(5):
        shape(c, b.flat(-1, -0.95 + k * 0.42, -0.80 + k * 0.42, 0.86, 1.9), g(0.05), 7, smooth=False, salt=k)
    b.edges(c, 6); PL.window(c, 180, 560, 130, 150, bars=(2, 2))
    shape(c, [(560, 1360), (560, 640), (900, 640), (900, 1360)], g(0.30), 10, smooth=False)
    r = random.Random(6)
    for q in range(10):
        for k in range(4):
            x, y = 566 + k * 84 + 30 * (q % 2), 650 + q * 70
            if x < 850 and not (x > 590 and y > 860):
                fill(c, [(x, y), (x + 74, y), (x + 74, y + 60), (x, y + 60)], 0.34 + r.uniform(-0.08, 0.1))
    shape(c, [(600, 1360), (600, 930), (640, 870), (820, 870), (860, 930), (860, 1360)], g(0.02), 10, smooth=False); shape(c, [(530, 800), (930, 800), (930, 836), (530, 836)], g(0.16), 8, smooth=False)
    for k in range(3):
        shape(c, [(580 + k * 110, 800), (576 + k * 110, 750), (624 + k * 110, 750), (620 + k * 110, 800)], g(0.5 + 0.2 * (k % 2)), 5, smooth=False, salt=k)
    blob(c, 730, 1260, 260, 0.95, 0.55); brush(c, [(730, 880), (732, 960), (730, 1040)], 7, g(0.4)); shape(c, [(660, 1050), (800, 1050), (786, 1170), (674, 1170)], g(0.09), 8)
    for k in range(5):
        x = 660 + k * 34; shape(c, [(x - 18, 1330), (x - 4, 1240 - 20 * (k % 2)), (x + 18, 1330)], g(0.97), 3, salt=k)


def coop(c):
    """A wooden shed full of straw."""
    b = PL.Box(540, 780, 760, 820, 1100, 1.8)
    b.shell(c, 0.26, 0.18, 0.30, 0.12, 0.30, 0.6)
    (x0, y0), (x1, y1) = b.p(-1, -1, b.Z), b.p(1, 1, b.Z)
    for k in range(11):
        x = x0 + (x1 - x0) * k / 11; shape(c, [(x + 3, y0), (x + (x1 - x0) / 11 - 3, y0), (x + (x1 - x0) / 11 - 3, y1), (x + 3, y1)], g(0.24 + 0.09 * (k % 3)), 5, smooth=False, salt=k)
    b.edges(c, 6)
    for q, y in enumerate((560, 760)):
        shape(c, [(x0 + 10, y), (x1 - 10, y), (x1 - 10, y + 20), (x0 + 10, y + 20)], g(0.5), 6, smooth=False, salt=q)
    PL.window(c, 690, 380, 110, 120, bars=(1, 1)); M.straw(c, 1520, 170, 7, 240)


def hen(c, x, y, s, t=0.0, flip=1, fright=0.0, col=None):
    """A speckled hen on her nest, seen from the side."""
    j = 7 * fright * math.sin(t * 40)
    c.save(); c.translate(x + j, y + 3 * math.sin(t * 2)); c.scale(s * flip, s)
    for k in range(5):                                        # tail
        shape(c, [(-190 + k * 8, -60 - k * 8), (-330 + k * 22, -190 - k * 26), (-296 + k * 26, -220 - k * 26), (-150 + k * 10, -110)], g(0.10 + 0.05 * (k % 2)), 6, salt=k)
    shape(c, [(-230, -40), (-190, -140), (-60, -150), (40, -190), (110, -330), (190, -340), (214, -250), (210, -120), (170, 20), (60, 100), (-90, 100), (-200, 50)], g(0.78), 10)
    r = random.Random(4)
    for k in range(46):
        px, py = r.uniform(-190, 170), r.uniform(-120, 80); c.save(); c.translate(px, py); c.rotate(0.5); brush(c, [(-13, -5), (0, 5), (13, -5)], 7, g(0.12), salt=k); c.restore()
    shape(c, [(-150, -70), (-40, -100), (70, -60), (50, 20), (-50, 40), (-170, 0)], g(0.52), 8)
    for k in range(4):
        brush(c, [(-130 + k * 16, -20 + k * 14), (-50 + k * 16, 0 + k * 12), (40, -20 + k * 14)], 5, g(0.14), salt=k)
    shape(c, [(110, -330), (106, -384), (132, -364), (146, -402), (166, -370), (190, -392), (196, -336)], col or g(0.36), 6); shape(c, [(206, -300), (266, -282), (206, -262)], g(0.6), 6, smooth=False); shape(c, [(196, -262), (222, -250), (214, -206), (192, -216)], col or g(0.36), 5)
    q = 16 + 12 * fright; c.arc(164, -298, q, 0, 7); c.set_source_rgb(*WHITE); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(5); c.stroke(); c.arc(168, -298, 7, 0, 7); c.set_source_rgb(0, 0, 0); c.fill(); c.restore()


def egg(c, x, y, s, lines=(), col=None, tilt=0.0, u=1.0, ink=None):
    """An egg, with words on it."""
    if col:
        light(c, x, y, 560 * s, col, 0.85)
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s, s)
    shape(c, [(0, -330), (130, -270), (226, -80), (232, 90), (150, 240), (0, 292), (-150, 240), (-232, 90), (-226, -80), (-130, -270)], g(0.95), 13)
    brush(c, [(-150, -170), (-190, -60), (-196, 60)], 13, WHITE); r = random.Random(3)
    for k in range(20):
        c.arc(r.uniform(-170, 170), r.uniform(-220, 230), r.uniform(2, 6), 0, 7); c.set_source_rgb(*g(0.6)); c.fill()
    n = int(sum(map(len, lines)) * u + 0.5)
    for k, l in enumerate(lines):
        if n > 0:
            z = min(104, 104 * 370 / max(1.0, K.text_width(c, l, 104, "Courier Prime", True))); c.save(); c.translate(0, (k - (len(lines) - 1) / 2) * 104 + 26); c.rotate(0.03 * (-1) ** k); K.text(c, l[:n], 0, 0, z, ink or g(0.12), "Courier Prime", bold=True); c.restore()
        n -= len(l)
    c.restore()


def mattress(c, x, y, s, u=0.0, col=None, seam=1.0):
    """A striped mattress; seam = how far it is sewn shut, u = how far it is torn open again."""
    c.save(); c.translate(x, y); c.scale(s, s); body = [(-470, -300), (-200, -326), (200, -326), (470, -300), (500, 0), (470, 300), (200, 326), (-200, 326), (-470, 300), (-500, 0)]
    shape(c, body, g(0.86), 13); c.save(); I.trace(c, I.curve(body)); c.clip()
    for k in range(15):
        brush(c, [(-480 + k * 68, -340), (-486 + k * 69, 0), (-480 + k * 68, 340)], 17 if k % 2 else 7, g(0.42), taper=0.02, salt=k)
    c.restore(); shape(c, body, None, 13); w = 16 + 110 * u
    if col and u > 0:
        light(c, 0, 0, 480, col, 0.9 * u)
    shape(c, [(-330, 0), (-160, -w), (120, -w * 0.9), (330, 0), (150, w), (-120, w * 0.95)], g(0.02), 9)
    for k in range(12):                                       # the stitches
        if k / 12 < seam and u <= 0.02:
            q = -300 + k * 54; brush(c, [(q - 13, -34), (q, 0), (q + 13, 34)], 11, WHITE, taper=0.1, salt=k)
    c.restore()


def coin(c, x, y, s, v=0.8, k=0, a=0.0):
    c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s * 0.8); c.arc(0, 0, 46, 0, 7); c.set_source_rgb(*g(v)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(8); c.stroke(); c.arc(0, 0, 31, 0, 7); c.set_source_rgb(*g(v * 0.5)); c.set_line_width(5); c.stroke(); K.text(c, "1", 0, 15, 40, g(v * 0.35), "Anton", bold=False); c.restore()


def scraps(c, x, y, w, h, n=26, seed=4, coins=9, u=1.0):
    """Torn paper and a few pennies."""
    r = random.Random(seed)
    for k in range(n):
        px, py, q, a = x + r.uniform(-w, w), y + r.uniform(-h, h), r.uniform(26, 62), r.uniform(0, 6.3); v = r.uniform(0.55, 0.95)
        if k < n * u:
            shape(c, [(px + math.cos(a + b) * q * r.uniform(0.6, 1.2), py + math.sin(a + b) * q * 0.8) for b in (0, 1.3, 2.4, 3.6, 5.0)], g(v), 6, smooth=False, salt=k); brush(c, [(px - q * 0.4, py), (px, py + 3), (px + q * 0.4, py)], 4, g(0.3), salt=k)
    for k in range(coins):
        px, py = x + r.uniform(-w, w) * 0.9, y + r.uniform(-h, h)
        if k < coins * u:
            coin(c, px, py, 0.9, r.uniform(0.45, 0.75), k, r.uniform(-0.5, 0.5))


def pudding(c, x, y, s, t=0.0, d=1.0, powder=True, col=None):
    """A steamed pudding on a plate; powder falls on it out of a folded paper."""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.save(); c.scale(1, 0.28); c.arc(0, 150, 330, 0, 7); c.restore(); c.set_source_rgb(*g(0.94)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(10); c.stroke()
    shape(c, [(-230, 40), (-216, -130), (-130, -250), (0, -280), (130, -250), (216, -130), (230, 40), (120, 82), (-120, 82)], g(0.34), 11); r = random.Random(5)
    for k in range(34):
        a, q = r.uniform(3.4, 6.0), r.uniform(0.3, 0.95); c.arc(math.cos(a) * 210 * q, 30 + math.sin(a) * 290 * q, r.uniform(7, 15), 0, 7); c.set_source_rgb(*g(r.choice((0.08, 0.62)))); c.fill()
    if powder:
        u = min(1, t / (d * 0.8))
        shape(c, [(-150 * u - 10, -236 + 34 * (1 - u)), (0, -284), (150 * u + 10, -236 + 34 * (1 - u)), (90 * u, -196), (30 * u, -228), (-40 * u, -190), (-96 * u, -214)], col or WHITE, 6)
        shape(c, [(120, -620), (330, -690), (300, -560), (90, -520)], g(0.93), 8, smooth=False); brush(c, [(120, -616), (200, -590), (296, -566)], 7, g(0.4))
        for k in range(34):
            q = (r.random() + t * 1.5) % 1; px = 100 - 70 * q + r.uniform(-34, 34) * (0.4 + q); c.arc(px, -530 + 260 * q, r.uniform(4, 9), 0, 7); c.set_source_rgb(*(col or WHITE)); c.fill()
    c.restore()


def dress(c, x, y, s, v=0.7):
    """A long dress on a hook."""
    c.save(); c.translate(x, y); c.scale(s, s)
    brush(c, [(0, -330), (34, -366), (4, -396), (-20, -366)], 11, g(0.8), taper=0.1); brush(c, [(-120, -258), (0, -326), (120, -258)], 15, g(0.6), taper=0.05)
    for sx in (-1, 1):
        shape(c, [(sx * 96, -262), (sx * 170, -200), (sx * 206, 60), (sx * 150, 70), (sx * 110, -120)], g(v * 0.8), 8, salt=sx)
    shape(c, [(-60, -280), (0, -236), (60, -280), (126, -250), (104, -40), (120, 10), (270, 620), (0, 660), (-270, 620), (-120, 10), (-104, -40), (-126, -250)], g(v), 10)
    shape(c, [(-108, -40), (108, -40), (116, 6), (-116, 6)], g(0.16), 6, smooth=False)
    for k in range(8):
        brush(c, [(-90 + k * 26, 20), (-140 + k * 40, 320), (-220 + k * 63, 622)], 7, g(v * 0.4), salt=k)
    c.restore()


def mountains(c, night=True):
    """Blue Mountains: cliffs one behind the other, gum trees, bare ground in front."""
    PL.sky(c, 0.03 if night else 0.25, 0.42 if night else 0.75, 900, moon=(820, 250, 54) if night else None, seed=41, clouds=20)
    for k, (y, v) in enumerate(((760, 0.30), (850, 0.20), (950, 0.12))):
        r = random.Random(k + 5); pts, x = [(-80, y + 260)], -80
        while x < 1160:
            h = r.uniform(40, 230) * (1.1 - 0.25 * k); w = r.uniform(120, 260); pts += [(x, y - h), (x + w * 0.8, y - h - r.uniform(-20, 26)), (x + w * 0.9, y - h * 0.4)]; x += w
        shape(c, pts + [(1160, y + 260)], g(v), 7, smooth=False, salt=k)
        for q in range(26):
            x = r.uniform(-40, W); brush(c, [(x, y - 60), (x + 6, y), (x - 4, y + 90)], 4, g(v * 0.4), salt=q)
        S.mist(c, 0.0, y + 40, y + 110, 0.7, 8, seed=k, a=0.16)
    shape(c, [(-80, 1080), (240, 1050), (640, 1070), (1160, 1040), (1160, H + 60), (-80, H + 60)], g(0.26), 9)
    for x, y, L, a in ((70, 1120, 250, -1.42), (1010, 1110, 270, -1.7), (930, 1060, 130, -1.5)):
        PL.tree(c, x, y, L, a, 36 if L > 200 else 18, random.Random(int(x)), v=0.05)
        r = random.Random(int(x) + 1)
        for k in range(15):                                   # thin crowns
            px, py = x + r.uniform(-0.9, 0.9) * L, y - L * r.uniform(1.6, 2.6); shape(c, [(px + math.cos(b) * 60 * L / 250, py + math.sin(b) * 30 * L / 250) for b in (0, 1, 2, 3.1, 4.2, 5.2)], g(r.uniform(0.07, 0.2)), 4, salt=k)
    r = random.Random(12)
    for k in range(90):
        x, y = r.uniform(-20, W), r.uniform(1110, 1890); q = (y - 900) / 800
        if k % 3:
            brush(c, [(x, y), (x + 6, y - 30 * q), (x + 20 * q, y - 54 * q)], 5 * q + 1, g(r.choice((0.07, 0.52))), salt=k)
        else:
            shape(c, [(x + math.cos(b) * 26 * q, y + math.sin(b) * 14 * q) for b in (0, 1.3, 2.5, 3.8, 5.1)], g(r.uniform(0.12, 0.5)), 4, smooth=False, salt=k)


def trench(c, x, y, w, h, col=None, u=1.0, heap=True):
    """A long narrow hole in the ground and the earth that came out of it."""
    if heap:
        r = random.Random(7)
        for k in range(70):
            a, q = r.uniform(-1, 1), r.random(); px, py = x - w * 0.78 + a * w * 0.42 * (1 - 0.6 * q), y + 20 - q * h * 0.8; z = r.uniform(18, 44)
            shape(c, [(px + math.cos(b) * z, py + math.sin(b) * z * 0.7) for b in (0, 1.2, 2.4, 3.6, 5.0)], g(r.uniform(0.10, 0.36)), 4, smooth=False, salt=k)
    if col:
        light(c, x, y, w, col, 0.9 * u)
    shape(c, [(x - w * 0.42, y - h * 0.4), (x + w * 0.40, y - h * 0.44), (x + w * 0.54, y + h * 0.44), (x - w * 0.52, y + h * 0.46)], g(0.01), 12, smooth=False)
    shape(c, [(x - w * 0.42, y - h * 0.4), (x + w * 0.40, y - h * 0.44), (x + w * 0.41, y - h * 0.20), (x - w * 0.43, y - h * 0.16)], g(0.20), 7, smooth=False)


def in_hole(c, who, x, y, s, m="calm", u=0.5, look=(0, 0), dig=None, t=0.0, w=430, h=120, **k):
    """Somebody standing in a hole up to the waist. y = the front edge of the hole."""
    shape(c, [(x - w * 0.45, y - h), (x + w * 0.45, y - h), (x + w * 0.56, y), (x - w * 0.56, y)], g(0.01), 11, smooth=False)
    c.save(); c.rectangle(-900, -900, 3000, 900 + y - 8); c.clip()
    if dig is not None and not I.HIDE[0]:
        shovel(c, x + 165 * s, y - 250 * s, 1.0 * s, 0.30 + dig * math.sin(t * 2.6))
    person(c, who, x, y - 420 * s, s, look=look, legs=False, **{**S.mood(m, u), **k}); c.restore()
    shape(c, [(x - w * 0.62, y - 8), (x + w * 0.62, y - 8), (x + w * 0.70, y + 46), (x - w * 0.70, y + 46)], g(0.30), 9, smooth=False)


def tall_ship(c, x, y, s, t=0.0, flip=1, v=0.75):
    """A three-master under sail. y = the waterline."""
    c.save(); c.translate(x, y); c.rotate(0.025 * math.sin(t * 1.1)); c.scale(s * flip, s)
    for k, m in enumerate((-250, 0, 240)):
        H0 = (560, 660, 600)[k]; shape(c, [(m - 9, -60), (m + 9, -60), (m + 5, -H0), (m - 5, -H0)], g(0.24), 5, smooth=False, salt=k)
        for q in range(4):
            w, y0, y1 = 112 - q * 19, -110 - q * H0 * 0.205, -110 - (q + 0.90) * H0 * 0.205
            shape(c, [(m - w, y0), (m, y0 + 22), (m + w + 14, y0), (m + w * 0.84 + 6, y1), (m, y1 + 6), (m - w * 0.84, y1)], g(v - 0.09 * (q % 2)), 6, salt=q + 5 * k)
            brush(c, [(m - w * 0.4, y0 + 4), (m - w * 0.36, (y0 + y1) / 2), (m - w * 0.3, y1 + 8)], 5, g(v * 0.5), salt=q)
    for q in range(3):
        shape(c, [(290 + q * 50, -90 - q * 6), (250, -470 + q * 90), (300 + q * 30, -200)], g(v * 0.9), 5, smooth=False, salt=q)
    brush(c, [(370, -78), (460, -120), (560, -170)], 15, g(0.3), taper=0.2)
    shape(c, [(-400, -108), (-330, -70), (330, -66), (410, -100), (366, 26), (-350, 30)], g(0.12), 9, smooth=False); shape(c, [(-392, -86), (-330, -50), (330, -46), (402, -78), (398, -62), (330, -30), (-330, -34), (-388, -70)], g(0.86), 4, smooth=False); c.restore()


def open_sea(c):
    """Nothing but water and a big moon."""
    PL.sky(c, 0.02, 0.34, 900, moon=(330, 420, 120), seed=44, clouds=18)
    grad(c, 0, 930, 0, H, 0.10, 0.26, [(-60, 936), (W + 60, 936), (W + 60, H + 60), (-60, H + 60)]); r = random.Random(9)
    for k in range(110):
        q = (k / 110) ** 1.4; y = 950 + q * 930; x = r.uniform(-120, W); L = 40 + 150 * q
        brush(c, [(x, y), (x + L * 0.5, y - 16 * q), (x + L, y + 6 * q)], 3 + 9 * q, g(0.85 if abs(x + L / 2 - 330) < 130 + 120 * q and k % 2 else r.choice((0.05, 0.40))), salt=k)


def deck(c):
    """On board at night: planks, a mast, ropes, the sea."""
    PL.sky(c, 0.03, 0.32, 900, moon=(860, 300, 46), seed=46, clouds=18); grad(c, 0, 900, 0, 1120, 0.08, 0.2, [(-60, 900), (W + 60, 900), (W + 60, 1130), (-60, 1130)])
    shape(c, [(-60, 1090), (1140, 1090), (1140, 1130), (-60, 1130)], g(0.5), 8, smooth=False)
    for k in range(10):
        shape(c, [(k * 124 - 30, 1130), (k * 124 - 4, 1130), (k * 124 - 4, 1250), (k * 124 - 30, 1250)], g(0.34), 6, smooth=False, salt=k)
    shape(c, [(-60, 1250), (1140, 1250), (1140, H + 60), (-60, H + 60)], g(0.28), 9, smooth=False)
    for k in range(12):
        x = 540 + (k - 5.5) * 80; brush(c, [(x, 1254), (540 + (k - 5.5) * 130, 1560), (540 + (k - 5.5) * 190, H + 40)], 7, g(0.06), taper=0.05, salt=k)
    shape(c, [(486, 1380), (500, -60), (580, -60), (594, 1380)], g(0.20), 10, smooth=False)
    for y in (700, 860):
        shape(c, [(480, y), (600, y), (602, y + 34), (478, y + 34)], g(0.62), 6, smooth=False)
    for sx in (-1, 1):                                        # shrouds
        for k in range(4):
            brush(c, [(540 + sx * 20, 60), (540 + sx * (190 + k * 60), 600), (540 + sx * (330 + k * 90), 1100)], 6, g(0.55), taper=0.05, salt=k)
        for k in range(8):
            u = 0.25 + k * 0.09; y = 60 + 1040 * u; brush(c, [(540 + sx * (20 + 310 * u), y), (540 + sx * (30 + 440 * u), y + 5), (540 + sx * (20 + 580 * u), y)], 4, g(0.5), taper=0.05, salt=k)


def mansion(c, lit=(), dark=False):
    """A big half-timbered house among palms: Los Angeles, 1920. lit = windows with a light (0..5)."""
    PL.sky(c, 0.04, 0.34, 900, moon=(880, 240, 48), seed=48, clouds=18)
    for x, h, s in ((60, 720, 1.0), (985, 780, 1.1), (150, 560, 0.7)):
        brush(c, [(x, 1230), (x + 16, 1230 - h * 0.5), (x + 4, 1230 - h)], 26 * s, g(0.10), taper=0.2)
        for k in range(10):
            a = -math.pi * (k + 0.5) / 10; brush(c, [(x + 4, 1230 - h), (x + 4 + math.cos(a) * 90 * s, 1230 - h + math.sin(a) * 74 * s), (x + 4 + math.cos(a) * 160 * s, 1230 - h + math.sin(a) * 40 * s + 50 * s)], 17 * s, g(0.13 + 0.05 * (k % 2)), salt=k)
    shape(c, [(150, 1230), (150, 760), (930, 760), (930, 1230)], g(0.44), 10, smooth=False); shape(c, [(110, 776), (190, 600), (890, 600), (970, 776)], g(0.11), 10, smooth=False)
    for x0, x1, yt in ((190, 470, 420), (640, 890, 450)):     # two gables with dark timber
        xm = (x0 + x1) / 2; shape(c, [(x0, 1230), (x0, 700), (xm, yt), (x1, 700), (x1, 1230)], g(0.66), 10, smooth=False)
        for q in (-1, 1):
            brush(c, [(xm, yt - 14), (xm + q * (x1 - x0) * 0.27, (yt + 700) / 2 - 10), (xm + q * (x1 - x0) * 0.56, 720)], 30, g(0.07), taper=0.05)
        for y in (700, 930):
            shape(c, [(x0, y), (x1, y), (x1, y + 24), (x0, y + 24)], g(0.09), 5, smooth=False)
        for q in (0.0, 0.30, 0.62, 0.93):
            x = x0 + (x1 - x0) * q; shape(c, [(x, 724), (x + 18, 724), (x + 18, 930), (x, 930)], g(0.09), 5, smooth=False)
        shape(c, [(xm - 9, yt + 40), (xm + 9, yt + 40), (xm + 9, 700), (xm - 9, 700)], g(0.09), 5, smooth=False)
    for k, (x, y, w, h) in enumerate(((276, 760, 100, 130), (724, 760, 96, 130), (250, 990, 150, 170), (700, 990, 140, 170), (500, 800, 90, 120))):
        shape(c, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], g(0.96 if k in lit else 0.03), 7, smooth=False)
        for q in (1, 2):
            brush(c, [(x + w * q / 3, y), (x + w * q / 3, y + h / 2), (x + w * q / 3, y + h)], 6, g(0.35), taper=0.02)
    shape(c, [(490, 1230), (490, 1040), (554, 985), (618, 1040), (618, 1230)], g(0.05), 9); shape(c, [(740, 600), (740, 400), (800, 400), (800, 600)], g(0.30), 8, smooth=False)
    shape(c, [(-80, 1230), (1160, 1230), (1160, H + 60), (-80, H + 60)], g(0.15), 8, smooth=False); shape(c, [(490, 1236), (620, 1236), (800, H + 60), (300, H + 60)], g(0.40), 7, smooth=False)


def basement(c, bulb=True):
    """A stone cellar: wooden stairs come down on the right, black under them."""
    b = PL.Box(540, 760, 800, 780, 1120, 1.9)
    b.shell(c, 0.26, 0.16, 0.18, 0.09, 0.26, 0.6); (x0, y0), (x1, y1) = b.p(-1, -1, b.Z), b.p(1, 1, b.Z); r = random.Random(8)
    for q in range(11):
        x = x0 - 40 * (q % 2)
        while x < x1:
            w = r.uniform(70, 130); xa, xb = max(x0, x), min(x1, x + w)
            if xb - xa > 14:
                yy = y0 + (y1 - y0) * q / 11; shape(c, [(xa + 3, yy + 3), (xb - 3, yy + 3), (xb - 3, yy + (y1 - y0) / 11 - 3), (xa + 3, yy + (y1 - y0) / 11 - 3)], g(0.24 + r.uniform(-0.08, 0.10)), 5, smooth=False, salt=int(x) + q)
            x += w
    b.grime(c, 5, 8); b.edges(c, 7)
    shape(c, [(610, 1330), (1000, 560), (1140, 560), (1140, 1330)], g(0.0), 0, smooth=False)
    for k in range(9):                                        # the stairs
        x, y = 600 + k * 54, 1290 - k * 94; shape(c, [(x, y), (x + 150, y - 8), (x + 160, y + 18), (x + 6, y + 26)], g(0.62 - 0.03 * k), 8, smooth=False, salt=k)
    shape(c, [(560, 1346), (600, 1330), (1100, 440), (1064, 430)], g(0.34), 9, smooth=False); shape(c, [(700, 1346), (740, 1336), (1180, 560), (1150, 540)], g(0.24), 9, smooth=False)
    if bulb:
        PL.bulb(c, 400, 300, 0.9, 0.9)


def soil(c, x, y, s, u=1.0, shrooms=0.0, n=120):
    """A heap of earth; mushrooms come up on it."""
    r = random.Random(9)
    for k in range(int(n * u)):
        q = (k / n) ** 0.8; a = r.uniform(-1, 1); px, py = x + a * 380 * s * (1 - 0.8 * q), y - 260 * s * q * (1 - 0.25 * abs(a)); z = r.uniform(22, 50) * s
        shape(c, [(px + math.cos(b) * z * r.uniform(0.8, 1.2), py + math.sin(b) * z * 0.7) for b in (0, 1.2, 2.4, 3.6, 5.0)], g(r.uniform(0.09, 0.30)), 5, smooth=False, salt=k)
    for k, (dx, dy, q) in enumerate(((-210, -50, 0.9), (-110, -150, 1.2), (10, -230, 1.4), (120, -140, 1.0), (230, -40, 1.1), (30, -60, 0.8))):
        v = max(0.0, min(1.0, shrooms * 6 - k))
        if v > 0:
            c.save(); c.translate(x + dx * s, y + dy * s); c.scale(q * s * v, q * s * v)
            shape(c, [(-15, 10), (-12, -60), (12, -60), (17, 10)], g(0.90), 7); shape(c, [(-62, -56), (-50, -100), (0, -124), (50, -100), (62, -56), (0, -44)], g(0.97), 8); c.restore()


def one_arm(c, who, x, y, s, m="sick", u=0.5, look=(0, 0)):
    """Somebody whose left sleeve is empty and pinned up (somebody made it up: see peete)."""
    b = who.get("build", 1.0)
    side = [(-60, -900), (-150, -400), (-150, -120), (-74, 10), (-150, 40), (-190, 92), (-176, 200), (-150, 330), (-150, 480), (-140, 1100)]
    c.save(); c.translate(x, y); c.scale(s, s); I.trace(c, [(q * b, yy) for q, yy in side] + [(500, 1100), (500, -900)]); c.restore(); c.save(); c.clip(); person(c, who, x, y, s, look=look, **S.mood(m, u)); c.restore()
    if not I.HIDE[0]:
        c.save(); c.translate(x, y); c.scale(s, s); v = who.get("top", 0.3)
        shape(c, [(-118 * b, 44), (-182 * b, 66), (-214 * b, 140), (-196 * b, 262), (-130 * b, 270), (-124 * b, 160)], g(v), 7); brush(c, [(-190 * b, 236), (-160 * b, 214), (-130 * b, 232)], 7, g(0.05)); brush(c, [(-184 * b, 222), (-160 * b, 200), (-136 * b, 206)], 6, WHITE, taper=0.1); c.restore()


def _name(c, x, y, s, wobble, u, n=30, seed=2, w=11, col=None):
    """A signature nobody can read. wobble = by the wrong hand."""
    r = random.Random(seed); pts = []
    for k in range(n * 4):
        q = k / (n * 4 - 1); amp = 60 if q < 0.10 or 0.50 < q < 0.60 else 24
        pts.append((x + (q * 470 + 17 * math.sin(k * 1.05)) * s, y - (amp * abs(math.sin(k * 0.52)) + 12 * math.sin(q * 5)) * s + wobble * (r.uniform(-15, 15) + 24 * math.sin(k * 0.23)) * s))
    m = max(2, int(len(pts) * max(0.0, min(1.0, u))))
    if u > 0:
        c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:m]]; c.set_line_join(1); c.set_source_rgb(*(col or g(0.03))); c.set_line_width(w * s); c.stroke()
    return pts[m - 1]


def cheque(c, x, y, s, u=1.0, wobble=1.0, tilt=-0.03, who_hand=0.86, col=None, payee="LOUISE PEETE", total="$"):
    """A cheque that is being signed."""
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s, s)
    shape(c, [(-440, -230), (440, -230), (440, 230), (-440, 230)], g(0.92), 11, smooth=False); shape(c, [(-416, -206), (416, -206), (416, 206), (-416, 206)], None, 4, smooth=False)
    K.text(c, "BANK OF LOS ANGELES", -80, -140, 44, g(0.10), "Courier Prime", bold=True); K.text(c, "PAY TO", -330, -40, 34, g(0.25), "Courier Prime", bold=True); K.text(c, payee, -80, -38, 48, g(0.05), "Courier Prime", bold=True)
    shape(c, [(230, -92), (400, -92), (400, -22), (230, -22)], g(0.99), 6, smooth=False); K.text(c, total, 315, -36, 52, g(0.05), "Anton", bold=False)
    for q in ((-250, -20, 200), (-400, 40, 400), (-80, 150, 410)):
        brush(c, [(q[0], q[1]), ((q[0] + q[2]) / 2, q[1] + 2), (q[2], q[1])], 5, g(0.35), taper=0.02)
    px, py = _name(c, -70, 140, 1.0, wobble, u, col=tuple(0.55 * v for v in col) if col else None)
    if who_hand:                                              # the left hand
        c.translate(px, py); c.rotate(-0.55); shape(c, [(3, 0), (-12, -40), (-14, -230), (14, -230), (12, -40)], g(0.12), 5, smooth=False); I.hand(c, -6, -110, -0.2, who_hand, 1.5, -1, 0.1, 4)
    c.restore()


def two_names(c, x, y, s, u0=1.0, u1=1.0, title="PAROLE REPORT", col=None):
    """The same name twice: one steady hand, one that is not."""
    c.save(); c.translate(x, y); c.rotate(0.02); c.scale(s, s); shape(c, [(-360, -460), (360, -456), (356, 460), (-364, 456)], g(0.92), 10, smooth=False)
    K.text(c, title, 0, -340, min(76, 76 * 620 / max(1.0, K.text_width(c, title, 76, "Courier Prime", True))), g(0.06), "Courier Prime", bold=True)
    for k in range(3):
        brush(c, [(-300, -260 + k * 44), (0, -258 + k * 44), (300 - 120 * (k == 2), -260 + k * 44)], 7, g(0.55), taper=0.02)
    for k, (yy, m, wb, u) in enumerate(((20, "MAY", 0.0, u0), (270, "JUNE", 1.2, u1))):
        K.text(c, m, -230, yy - 70, 48, g(0.3), "Courier Prime", bold=True)
        if k and col and u > 0.6:
            light(c, 20, yy - 20, 330, col, 0.7); shape(c, [(-310, yy - 60), (310, yy - 60), (310, yy + 34), (-310, yy + 34)], tuple(0.5 + 0.5 * v for v in col), 4, smooth=False)
        _name(c, -240, yy, 1.0, wb, u, seed=2); brush(c, [(-300, yy + 30), (0, yy + 32), (300, yy + 30)], 5, g(0.3), taper=0.02)
    c.restore()


def garden(c):
    """A backyard in California: a big avocado tree, a white fence."""
    PL.sky(c, 0.04, 0.36, 900, moon=(200, 260, 50), seed=51, clouds=18)
    for k in range(12):
        x = -30 + k * 100; shape(c, [(x, 1130), (x, 860), (x + 42, 820), (x + 84, 860), (x + 84, 1130)], g(0.52), 7, smooth=False, salt=k)
    shape(c, [(-80, 1110), (400, 1090), (1160, 1115), (1160, H + 60), (-80, H + 60)], g(0.17), 8)
    shape(c, [(590, 1190), (640, 900), (610, 700), (720, 700), (735, 900), (800, 1200), (690, 1170)], g(0.15), 10); r = random.Random(14)
    for k in range(6):
        a = -2.7 + k * 0.45; brush(c, [(670, 760), (670 + math.cos(a) * 150, 740 + math.sin(a) * 130), (670 + math.cos(a) * 330, 720 + math.sin(a) * 270)], 34, g(0.14), salt=k)
    for k in range(110):                                      # leaves
        a, q = r.uniform(0, 6.283), r.random() ** 0.6; x, y = 660 + math.cos(a) * 430 * q, 540 + math.sin(a) * 280 * q; b = r.uniform(0, 6.3)
        shape(c, [(x + math.cos(b) * 62, y + math.sin(b) * 62), (x + math.cos(b + 1.5) * 22, y + math.sin(b + 1.5) * 22), (x - math.cos(b) * 62, y - math.sin(b) * 62), (x + math.cos(b - 1.5) * 22, y + math.sin(b - 1.5) * 22)], g(r.uniform(0.10, 0.40)), 4, salt=k)
    for x, y in ((420, 700), (560, 780), (800, 760), (930, 690), (690, 640), (330, 600)):
        brush(c, [(x, y - 90), (x + 2, y - 60), (x, y - 40)], 6, g(0.3)); shape(c, [(x, y - 52), (x + 26, y - 14), (x + 38, y + 30), (x + 18, y + 62), (x - 18, y + 62), (x - 38, y + 30), (x - 26, y - 14)], g(0.44), 7); brush(c, [(x - 16, y - 4), (x - 22, y + 20), (x - 16, y + 38)], 7, g(0.85))
    for k in range(80):
        x, y = r.uniform(-20, W), r.uniform(1140, 1890); q = (y - 900) / 800; brush(c, [(x, y), (x + 5, y - 28 * q), (x + 16 * q, y - 50 * q)], 5 * q + 1, g(r.choice((0.06, 0.45))), salt=k)


def xcandle(c, x, y, s, t=0.0):
    """One candle in a holder, burning."""
    light(c, x, y - 190 * s, 420 * s, (1, 0.95, 0.82), 0.8); c.save(); c.translate(x, y); c.scale(s, s)
    c.save(); c.scale(1, 0.3); c.arc(0, 60, 92, 0, 7); c.restore(); c.set_source_rgb(*g(0.4)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(8); c.stroke()
    shape(c, [(-24, 14), (-22, -140), (22, -140), (24, 14)], g(0.93), 8, smooth=False); w = 5 * math.sin(t * 9); brush(c, [(0, -140), (2, -152), (0, -162)], 6, g(0.1))
    shape(c, [(-17, -170), (-13 + w, -204), (w, -246), (14 + w, -204), (17, -170), (0, -154)], (1, 0.95, 0.82), 4); c.restore()


# ------------------------------------------------------------------ 12/31: Worms, Moscow, Melbourne, Cleveland, Los Angeles again
def back_of(c, k, x, y, s, tilt=0.0, legs=True, skirt=None):
    """The killer from behind, hat and all. skirt = how dark a long skirt is (women)."""
    if I.HIDE[0]:
        return
    person(c, HU.WHO[k], x, y, s, "back", tilt=tilt, legs=legs)
    if skirt is not None:
        c.save(); c.translate(x, y); c.scale(s, s); shape(c, [(-132, 470), (132, 470), (212, 960), (0, 976), (-212, 960)], g(skirt), 7, smooth=False)
        for q in range(5):
            brush(c, [(-84 + q * 42, 500), (-104 + q * 52, 700), (-140 + q * 70, 940)], 5, g(skirt + 0.2), salt=q)
        c.restore()
    c.save(); c.translate(x, y + 3.5 * s * math.sin(I._time[0] * 1.9 + x * 0.013)); c.scale(s, s); c.translate(0, -70); c.rotate(tilt + 0.012 * math.sin(I._time[0] * 1.3 + x)); c.translate(0, -150)
    HU.BACK[0] = True; HU.wear(c, k); HU.BACK[0] = False; c.restore()


def praline(c, x, y, s, bite=0.0, col=None, k=0):
    """One chocolate in a paper cup. bite 0..1 = somebody has had a piece."""
    if col:
        light(c, x, y - 40 * s, 560 * s, col, 0.85)
    c.save(); c.translate(x, y); c.scale(s, s)
    shape(c, [(math.cos(q * 0.1745) * (196 + 15 * (q % 2)), 34 + math.sin(q * 0.1745) * (96 + 9 * (q % 2))) for q in range(36)], g(0.95), 7, smooth=False, salt=k)
    for q in range(19):
        a = q * 0.1745; brush(c, [(math.cos(a) * 146, 40 + math.sin(a) * 66), (math.cos(a) * 170, 40 + math.sin(a) * 80), (math.cos(a) * 192, 38 + math.sin(a) * 92)], 5, g(0.5), salt=q)
    shape(c, [(-146, 26), (-140, -64), (-92, -138), (0, -162), (92, -138), (140, -64), (146, 26), (80, 76), (-80, 76)], g(0.15), 11, salt=k + 1)
    for q in range(3):
        brush(c, [(-104 + q * 62, -34 + 8 * q), (-52 + q * 58, -104 + 14 * q), (20 + q * 44, -112 + 22 * q)], 13, g(0.36), salt=q + k)
    brush(c, [(-116, 4), (-112, -50), (-78, -100)], 12, g(0.85), taper=0.5)
    if bite > 0:
        out = [(60, -190), (10, -128), (34, -92), (16, -48), (52, -22), (48, 24), (96, 40), (190, 44), (190, -190)]
        c.save(); I.trace(c, I.curve([(-146, 26), (-140, -64), (-92, -138), (0, -162), (92, -138), (140, -64), (146, 26), (80, 76), (-80, 76)])); c.clip(); shape(c, out, g(0.62), 10); shape(c, [(q + 40, w + 10) for q, w in out], g(0.90), 0); c.restore()
    c.restore()


def choc_box(c, x, y, s, n=9):
    """An open box, seen from above; n = how many are left."""
    c.save(); c.translate(x, y); c.scale(s, s)
    shape(c, [(-330, -400), (330, -400), (330, -290), (-330, -290)], g(0.55), 9, smooth=False); shape(c, [(-330, -290), (330, -290), (360, 240), (-360, 240)], g(0.80), 11, smooth=False); shape(c, [(-300, -262), (300, -262), (326, 212), (-326, 212)], g(0.10), 7, smooth=False)
    for k in range(9):
        r, q = k // 3, k % 3; px, py = (q - 1) * (184 + 9 * r), -168 + r * 152
        if k < n:
            praline(c, px, py, 0.40, k=k * 3)
        else:
            c.save(); c.translate(px, py + 14); c.scale(1, 0.5); c.arc(0, 0, 62, 0, 7); c.restore(); c.set_source_rgb(*g(0.26)); c.fill()
    c.restore()


def _fur(x, y, rx, ry, n, amp, seed):
    r = random.Random(seed)
    return [(x + math.cos(6.2832 * k / n) * (rx + amp * (k % 2) * r.uniform(0.6, 1.3)), y + math.sin(6.2832 * k / n) * (ry + amp * (k % 2) * r.uniform(0.6, 1.3))) for k in range(n)]


def dog(c, x, y, s, t=0.0, eat=0.0, flip=1, down=False):
    """A white spitz. eat 0..1 = nose to the floor; down = lying still."""
    c.save(); c.translate(x, y); c.scale(s * flip, s); v = 0.93; r = random.Random(5)
    if not down:
        for k, (hx, w) in enumerate(((-96, 0.6), (-70, 1.0), (92, 0.6), (120, 1.0))):
            I.limb(c, [(hx, 60), (hx + 4, 120), (hx, 186)], 46, 32, g(v * w), k, 6); shape(c, [(hx - 20, 178), (hx + 22, 178), (hx + 34, 204), (hx - 20, 204)], g(v * w), 5)
    else:
        for k, (hx, w) in enumerate(((-96, 0.6), (-60, 1.0), (84, 0.6), (120, 1.0))):
            I.limb(c, [(hx, 60), (hx + 30, 92), (hx + 92, 100 + 6 * (k % 2))], 40, 28, g(v * w), k, 6)
    wag = 0.0 if down else 10 * math.sin(t * (5 if not eat else 9)); a = 1.05 * eat if not down else 0.62
    trunk_, ruff = _fur(0, 0, 176, 88, 46, 10, 4), _fur(16, -6, 84, 88, 30, 11, 7)
    ruff = [(128 + px * math.cos(a) - py * math.sin(a), -34 + px * math.sin(a) + py * math.cos(a)) for px, py in ruff]
    for lw in (15, 0):                                        # one coat of fur, not three balls
        for k, q in enumerate((trunk_, ruff)):
            shape(c, q, g(v), lw, smooth=False, salt=10 + k)
    if down:
        shape(c, [(-160, 20), (-250, 50), (-318, 96), (-230, 108), (-150, 80)], g(v), 7)
    else:                                                     # curled up over the back
        c.save(); c.translate(-150, -60); c.rotate(wag * 0.012); shape(c, [(0, 30), (-70, -10), (-96, -90), (-50, -156), (30, -164), (76, -112), (60, -50), (24, -40), (18, -86), (-22, -92), (-34, -44), (30, 0)], g(v), 8); c.restore()
        for k in range(4):
            brush(c, [(-222 + k * 14, -96 - k * 18), (-204 + k * 22, -160 - k * 6), (-150 + k * 24, -196 + k * 8)], 4, g(0.5), salt=k)
    for k in range(30):
        b, q = r.uniform(0, 6.283), r.uniform(0.2, 0.86); px, py = 20 + math.cos(b) * 190 * q, math.sin(b) * 74 * q; brush(c, [(px, py), (px - 14, py + 8), (px - 30, py + 11)], 5, g(0.55), salt=k)
    c.save(); c.translate(128, -34); c.rotate(a)
    for q in (0, 1):
        shape(c, [(28 + q * 50, -118), (40 + q * 58, -212), (92 + q * 40, -134)], g(v if q else v * 0.6), 7, smooth=False, salt=q); shape(c, [(48 + q * 48, -136), (54 + q * 52, -184), (80 + q * 42, -140)], g(0.25), 0, smooth=False)
    shape(c, _fur(80, -86, 60, 54, 30, 6, 8), g(v), 7, smooth=False, salt=12)
    shape(c, [(104, -104), (168, -88), (204, -66), (184, -40), (104, -34)], g(v), 7); c.arc(199, -70, 13, 0, 7); c.set_source_rgb(*g(0.03)); c.fill()
    if down:
        brush(c, [(92, -92), (106, -86), (120, -92)], 7)
    else:
        c.arc(100, -100, 10, 0, 7); c.set_source_rgb(*g(0.03)); c.fill(); c.arc(97, -103, 3.5, 0, 7); c.set_source_rgb(*WHITE); c.fill()
    brush(c, [(132, -48), (160, -46), (186, -52)], 5); c.restore(); c.restore()


def bug_tin(c, x, y, s, col=None):
    """A tin of something against insects: a beetle on the label, no name."""
    if col:
        light(c, x, y, 640 * s, col, 0.85)
    c.save(); c.translate(x, y); c.scale(s, s)
    shape(c, [(-190, 300), (-190, -180), (-140, -240), (140, -240), (190, -180), (190, 300)], g(0.40), 12, smooth=False); shape(c, [(-190, -180), (-140, -240), (140, -240), (190, -180)], g(0.58), 9, smooth=False)
    shape(c, [(-54, -240), (54, -240), (54, -316), (-54, -316)], g(0.16), 9, smooth=False)
    for k in range(6):
        brush(c, [(-40 + k * 16, -308), (-40 + k * 16, -280), (-40 + k * 16, -248)], 5, g(0.6), taper=0.1)
    shape(c, [(-150, -110), (150, -110), (150, 230), (-150, 230)], g(0.95), 8, smooth=False)
    for sx in (-1, 1):                                        # the beetle
        for k in range(3):
            brush(c, [(sx * 40, 20 + k * 44), (sx * 88, 4 + k * 52), (sx * 112, 42 + k * 58)], 11, g(0.04), taper=0.3, salt=k)
        brush(c, [(sx * 12, -44), (sx * 34, -78), (sx * 70, -86)], 8, g(0.04), taper=0.3)
    shape(c, [(0, -34), (52, 0), (64, 76), (40, 150), (0, 172), (-40, 150), (-64, 76), (-52, 0)], g(0.10), 7); shape(c, [(0, -60), (34, -46), (40, -10), (0, 2), (-40, -10), (-34, -46)], g(0.24), 6); brush(c, [(0, 0), (1, 80), (0, 168)], 7, g(0.75), taper=0.1)
    brush(c, [(-160, -170), (-166, 40), (-160, 280)], 12, g(0.86), taper=0.4); c.restore()


def bike_down(c, x, y, s, t=0.0):
    """A bicycle on its side in the road, one wheel still turning."""
    c.save(); c.translate(x, y); c.scale(s, 0.62 * s); c.rotate(-0.10)
    for q, wx in enumerate((-230, 230)):
        c.arc(wx, 0, 160, 0, 7); c.set_source_rgb(*g(0.88)); c.set_line_width(20); c.stroke(); c.arc(wx, 0, 171, 0, 7); c.set_source_rgb(*I.INK); c.set_line_width(5); c.stroke()
        for k in range(8):
            a = k * math.pi / 8 + (t * 1.6 * math.exp(-t * 0.35) if q else 0); c.move_to(wx - math.cos(a) * 150, -math.sin(a) * 150); c.line_to(wx + math.cos(a) * 150, math.sin(a) * 150)
        c.set_source_rgb(*g(0.62)); c.set_line_width(5); c.stroke()
    for a, b in (((-230, 0), (-70, -170)), ((-70, -170), (150, -190)), ((150, -190), (0, 10)), ((0, 10), (-70, -170)), ((-230, 0), (0, 10)), ((230, 0), (140, -250))):
        brush(c, [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b], 26, g(0.62), taper=0.03)
    brush(c, [(60, -270), (140, -250), (190, -320)], 24, g(0.92), taper=0.05); shape(c, [(-130, -196), (-40, -214), (-30, -180), (-120, -170)], g(0.12), 7); c.arc(0, 10, 34, 0, 7); c.set_source_rgb(*g(0.4)); c.fill(); c.restore()


def sack(c, x, y, s, v=0.55, k=0, col=None):
    """A tied sack. (x, y) = where it stands."""
    if col:
        light(c, x, y - 160 * s, 460 * s, col, 0.8)
    c.save(); c.translate(x, y); c.scale(s, s); r = random.Random(k + 2)
    shape(c, [(-150, 0), (-184, -110), (-160, -230), (-86, -306), (-34, -330), (34, -330), (86, -306), (160, -230), (184, -110), (150, 0), (0, 20)], g(v), 11, salt=k)
    for q in range(9):
        brush(c, [(-24 + q * 6, -324), (-100 + q * 25, -190), (-120 + q * 30, -30)], 5, g(v * r.choice((0.45, 1.5))), salt=q + k)
    for q in range(26):
        px, py = r.uniform(-130, 130), r.uniform(-240, -20); brush(c, [(px - 13, py), (px, py + 2), (px + 13, py)], 4, g(v * 0.4), salt=q)
    shape(c, [(-36, -330), (-84, -412), (-34, -396), (0, -428), (32, -394), (82, -414), (36, -330)], g(v * 1.15), 8, smooth=False, salt=k + 1)
    brush(c, [(-48, -334), (0, -322), (48, -334)], 24, g(0.93), taper=0.1); brush(c, [(30, -330), (76, -290), (64, -232)], 11, g(0.93), taper=0.2); c.restore()


def oats(c, x, y, s, n=70, seed=4, col=None, u=1.0):
    r = random.Random(seed)
    if col:
        light(c, x, y, 420 * s, col, 0.8)
    for k in range(int(n * u)):
        a, q = r.uniform(0, 6.283), r.random() ** 0.6; px, py = x + math.cos(a) * 330 * q * s, y + math.sin(a) * 100 * q * s
        c.save(); c.translate(px, py); c.rotate(r.uniform(0, 3.1)); c.scale(s, s); shape(c, [(-20, 0), (0, -8), (22, 0), (0, 8)], col or g(r.uniform(0.62, 0.96)), 4, salt=k); brush(c, [(-12, 0), (0, 1), (14, 0)], 2.4, g(0.2)); c.restore()


def calendar(c, x, y, s, marks, t=9.0, d=1.0, col=None, other=()):
    """A month on the wall. marks = columns (0 = Monday) where a sack appears week after week; other = columns with a horseshoe."""
    c.save(); c.translate(x, y); c.rotate(-0.015); c.scale(s, s)
    shape(c, [(-390, -400), (390, -396), (386, 400), (-392, 396)], g(0.94), 11, smooth=False); shape(c, [(-390, -400), (390, -396), (390, -276), (-390, -280)], g(0.12), 9, smooth=False)
    for q in (-200, 200):
        c.arc(q, -404, 20, 0, 7); c.set_source_rgb(*g(0.6)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(7); c.stroke()
    n = 0
    for k, w in enumerate(("MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN")):
        px = -330 + k * 110; hot = k in marks or k in other
        K.text(c, w, px, -314, 50, col if hot and col else g(0.97 if hot else 0.55), "Anton", bold=False)
        for q in range(4):
            py = -200 + q * 155
            shape(c, [(px - 49, py - 66), (px + 49, py - 66), (px + 49, py + 76), (px - 49, py + 76)], g(0.86 if not hot else 0.99), 5, smooth=False, salt=k * 5 + q); K.text(c, str(q * 7 + k + 1), px - 24, py - 32, 28, g(0.4), "Courier Prime", bold=True)
            if k in marks and t > d * (0.10 + 0.085 * (q * len(marks) + marks.index(k))):
                sack(c, px, py + 66, 0.24, 0.30, k + q); n += 1
            if k in other and t > d * (0.12 + 0.08 * (q * len(other) + other.index(k))):
                c.arc(px, py + 14, 27, 2.4, 0.74); c.set_source_rgb(*(tuple(0.62 * v for v in col) if col else g(0.10))); c.set_line_width(14); c.stroke()
    c.restore()


def cab_horse(c, x, y, s, t=0.0, flip=1, v=0.30, seed=0):
    """A tired working horse, standing in its harness."""
    c.save(); c.translate(x, y); c.scale(s * flip, s); nod = 0.04 * math.sin(t * 1.2 + seed)
    for k, (hx, w) in enumerate(((-150, 0.55), (-120, 1.0), (120, 0.55), (150, 1.0))):
        I.limb(c, [(hx, 20), (hx + (10 if hx < 0 else -4), 140), (hx + (-6 if hx < 0 else 0), 262)], 62, 24, g(v * w), k, 6); shape(c, [(hx - 24, 254), (hx + 18, 254), (hx + 26, 290), (hx - 26, 290)], g(0.03), 5, smooth=False)
    brush(c, [(-196, -70), (-236, 30), (-218, 170)], 46, g(0.06), taper=0.5)
    shape(c, [(-206, -40), (-186, -112), (-80, -124), (40, -96), (140, -126), (198, -80), (196, 10), (120, 60), (0, 74), (-120, 58), (-190, 34)], g(v), 9)
    for k in range(4):
        brush(c, [(-40 + k * 34, -40), (-34 + k * 34, 10), (-44 + k * 34, 50)], 5, g(v * 0.45), salt=k)
    c.save(); c.translate(150, -70); c.rotate(nod)
    shape(c, [(-46, -40), (30, -170), (84, -226), (140, -196), (120, -96), (56, 40), (10, 70)], g(v), 9)
    shape(c, [(70, -236), (118, -262), (164, -226), (232, -128), (236, -92), (200, -78), (150, -116), (104, -146)], g(v), 8)
    for q in (0, 1):
        shape(c, [(84 + q * 28, -244), (92 + q * 30, -300), (118 + q * 26, -248)], g(v), 6, smooth=False, salt=q)
    for k in range(7):
        brush(c, [(76 - k * 18, -230 + k * 26), (40 - k * 16, -214 + k * 28), (24 - k * 14, -168 + k * 30)], 15, g(0.05), salt=k)
    c.arc(148, -204, 10, 0, 7); c.set_source_rgb(*WHITE); c.fill(); c.arc(150, -203, 5, 0, 7); c.set_source_rgb(0, 0, 0); c.fill(); c.arc(222, -104, 6, 0, 7); c.fill()
    for a, b in (((176, -214), (140, -126)), ((206, -166), (178, -98)), ((150, -236), (190, -182))):
        brush(c, [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b], 9, g(0.80), taper=0.05)
    c.restore(); shape(c, [(96, -128), (128, -138), (170, 40), (136, 56)], g(0.72), 7); brush(c, [(-196, -60), (-20, -54), (130, -48)], 11, g(0.72), taper=0.05); c.restore()


def _dome(c, x, y, s, v=0.4):
    c.save(); c.translate(x, y); c.scale(s, s)
    shape(c, [(-44, 200), (-44, 30), (44, 30), (44, 200)], g(v), 7, smooth=False); shape(c, [(-44, 36), (-70, -20), (-46, -76), (0, -134), (46, -76), (70, -20), (44, 36)], g(v * 1.5), 7)
    for k in (-1, 0, 1):
        brush(c, [(k * 30, 30), (k * 42, -22), (k * 6, -118)], 5, g(v * 0.5))
    brush(c, [(0, -130), (1, -180), (0, -214)], 9, g(0.9), taper=0.05); brush(c, [(-20, -186), (0, -185), (20, -186)], 8, g(0.9), taper=0.05); brush(c, [(-13, -160), (0, -156), (13, -152)], 7, g(0.9), taper=0.05); c.restore()


def moscow(c):
    """A snowy lane with wooden houses, onion domes behind."""
    PL.sky(c, 0.04, 0.34, 900, seed=61, clouds=22)
    for x, y, s in ((430, 700, 1.0), (560, 640, 1.35), (690, 710, 0.95)):
        _dome(c, x, y, s, 0.24)
    b = PL.Box(540, 840, 560, 700, 1050, 5.0); r = random.Random(4)
    for sx in (-1, 1):
        for z0, z1, h in ((3.2, 5.0, -0.28), (2.0, 3.0, -0.42), (0.9, 1.85, -0.36)):
            q = b.wall(sx, h, 1, z0, z1); grad(c, q[0][0], 0, q[1][0], 0, 0.30, 0.16, q); shape(c, q, None, 7, smooth=False)
            for k in range(7):
                yy = h + (1 - h) * k / 7; b.line(c, (sx, yy, z0), (sx, yy, z1), 4, 0.05)
            m = z0 + (z1 - z0) * 0.35; w = b.wall(sx, h + 0.35, h + 0.80, m, m + (z1 - z0) * 0.22); fill(c, w, 0.90 if (sx, z0) in ((1, 2.0), (-1, 3.2)) else 0.02); shape(c, w, None, 6, smooth=False)
            shape(c, [b.p(sx, h, z0), b.p(sx * 0.80, h - 0.03, z0), b.p(sx * 0.80, h - 0.03, z1), b.p(sx, h, z1)], g(0.95), 6, smooth=False)      # snow on the eaves
    fill(c, [b.p(-1, 1, 5), b.p(1, 1, 5), b.p(1, 1, 0.8), b.p(-1, 1, 0.8)], 0.70)
    for sx in (-0.35, 0.30):                                  # sledge tracks
        for k in range(2):
            a, e = b.p(sx + 0.10 * k, 1, 0.8), b.p(sx + 0.10 * k, 1, 5); brush(c, [a, ((a[0] + e[0]) / 2, (a[1] + e[1]) / 2), e], 14, g(0.34), taper=0.3)
    for k in range(40):
        x, y = r.uniform(-20, W), r.uniform(1260, 1890); brush(c, [(x, y), (x + 40, y - 6), (x + 90, y)], 6, g(r.choice((0.42, 0.98))), salt=k)


def horse_market(c):
    """An open square in the snow: rails, horses tied to them, domes on the horizon."""
    PL.sky(c, 0.10, 0.50, 900, seed=63, clouds=24)
    for x, y, s in ((150, 640, 0.9), (270, 590, 1.2), (390, 650, 0.8), (930, 660, 0.9)):
        _dome(c, x, y, s, 0.26)
    for k in range(7):
        S.house(c, -40 + k * 170, 860, 150, 90, 0.18 + 0.04 * (k % 2))
    shape(c, [(-80, 860), (400, 840), (1160, 862), (1160, H + 60), (-80, H + 60)], g(0.66), 8)
    for k, (x, f, v) in enumerate(((130, 1, 0.16), (420, 1, 0.30), (700, -1, 0.12), (980, -1, 0.24))):
        cab_horse(c, x, 900, 0.62, 0.0, f, v, k)
    for x in range(6):
        shape(c, [(20 + x * 208 - 12, 850), (20 + x * 208 + 12, 850), (20 + x * 208 + 14, 1130), (20 + x * 208 - 14, 1130)], g(0.26), 7, smooth=False, salt=x)
    shape(c, [(-60, 920), (1140, 910), (1140, 944), (-60, 956)], g(0.42), 7, smooth=False); r = random.Random(3)
    for k in range(60):
        x, y = r.uniform(-20, W), r.uniform(1090, 1890); brush(c, [(x, y), (x + 30, y - 6), (x + 80, y)], 6, g(r.choice((0.36, 0.96, 0.96))), salt=k)
    M.straw(c, 1180, 34, 8, 60)


def hay(c, x, y, w, h, seed=3, n=130):
    shape(c, [(x - w, y), (x - w * 0.86, y - h * 0.5), (x - w * 0.4, y - h * 0.92), (x + w * 0.1, y - h), (x + w * 0.6, y - h * 0.8), (x + w * 0.94, y - h * 0.4), (x + w, y)], g(0.42), 10); r = random.Random(seed)
    for k in range(n):
        a = r.uniform(-0.94, 0.94); px = x + a * w; py = y - r.random() * h * 0.95 * (1 - a * a) ** 0.6; q = r.uniform(-0.8, 0.8); L = r.uniform(40, 110)
        brush(c, [(px - math.cos(q) * L, py - math.sin(q) * L), (px, py - 6), (px + math.cos(q) * L, py + math.sin(q) * L)], r.uniform(6, 11), g(r.choice((0.22, 0.62, 0.82, 0.95))), salt=k)


def open_window(c):
    """A poor room; the window stands wide open, snow outside."""
    b = PL.Box(540, 800, 800, 860, 1120, 1.8)
    b.shell(c, 0.24, 0.16, 0.24, 0.10, 0.27, 0.6); PL.wallpaper(b, c); b.boards(c, 9); b.edges(c, 6)
    shape(c, [(270, 440), (810, 440), (810, 1130), (270, 1130)], g(0.55), 11, smooth=False); c.save(); c.rectangle(300, 470, 480, 630); c.clip(); PL.sky(c, 0.08, 0.40, 900, seed=66, clouds=10)
    for k in range(4):
        S.house(c, 270 + k * 140, 900, 130, 90, 0.18 + 0.05 * (k % 2), 0.0)
    shape(c, [(250, 890), (830, 880), (830, 1130), (250, 1130)], g(0.80), 6, smooth=False); c.restore()
    shape(c, [(300, 470), (780, 470), (780, 1100), (300, 1100)], None, 10, smooth=False)
    for sx in (-1, 1):                                        # the two wings, thrown open
        x = 540 + sx * 240; shape(c, [(x, 470), (x + sx * 150, 420), (x + sx * 150, 1170), (x, 1100)], g(0.60), 9, smooth=False)
        for y0, y1 in ((480, 770), (800, 1090)):
            shape(c, [(x + sx * 20, y0), (x + sx * 130, y0 - 34 if y0 < 700 else y0 - 6), (x + sx * 130, y1 + (4 if y1 < 900 else 44)), (x + sx * 20, y1)], g(0.08), 6, smooth=False)
    shape(c, [(230, 1120), (850, 1120), (870, 1160), (210, 1160)], g(0.72), 8, smooth=False)


def sings(c, t, x, y, n=9, v=0.92, dx=1, seed=4, y1=-520, gap=60, span=330):
    """Notes that drift out of somebody's mouth."""
    r = random.Random(seed)
    for k in range(n):
        u = (k / n + t * 0.26) % 1; px, py = x + dx * (gap + span * u) + 0.1 * span * math.sin(t * 2 + k), y + y1 * u + 50 * math.sin(u * 5 + k); s = 0.45 + 0.75 * u
        col = v if isinstance(v, tuple) else (v, v, v)
        c.save(); c.translate(px, py); c.rotate(0.3 * math.sin(t * 2.4 + k)); c.scale(s, s); a = min(1, 5 * u, 4 * (1 - u))
        for off, cc in ((5, (0, 0, 0)), (0, col)):
            c.set_source_rgba(*cc, a); c.save(); c.translate(off, off); c.rotate(-0.4); c.scale(1.35, 1); c.arc(0, 0, 25, 0, 7); c.restore(); c.fill(); c.rectangle(24 + off, -120 + off, 10, 122); c.fill()
            c.move_to(24 + off, -120 + off); c.curve_to(46 + off, -88 + off, 84 + off, -84 + off, 74 + off, -30 + off); c.curve_to(66 + off, -64 + off, 44 + off, -70 + off, 24 + off, -76 + off); c.fill()
        c.restore()


def hooded_lamp(c, x, y, s, lit=1.0):
    """A street lamp with a tin hood over it: a small patch of light and nothing else."""
    if lit:
        c.save(); I.trace(c, [(x - 40 * s, y - 640 * s), (x + 40 * s, y - 640 * s), (x + 150 * s, y + 10 * s), (x - 150 * s, y + 10 * s)]); c.set_source_rgba(1, 1, 1, 0.16 * lit); c.fill(); c.restore(); blob(c, x, y + 10 * s, 170 * s, 0.9, 0.55 * lit, 0.28)
    c.save(); c.translate(x, y); c.scale(s, s); shape(c, [(-13, 0), (-8, -640), (8, -640), (13, 0)], g(0.05), 5, smooth=False); shape(c, [(-32, 12), (-24, -60), (24, -60), (32, 12)], g(0.07), 5, smooth=False)
    shape(c, [(-62, -630), (-40, -720), (0, -748), (40, -720), (62, -630)], g(0.10), 7); shape(c, [(-54, -632), (54, -632), (46, -618), (-46, -618)], g(0.97 if lit else 0.1), 4, smooth=False); c.restore()


def brownout(c, beams=True):
    """Melbourne with its lights turned down: tall dark fronts, tram rails, searchlights."""
    PL.sky(c, 0.01, 0.17, 900, seed=70, clouds=14)
    if beams:
        for x0, a, w in ((250, -1.90, 0.045), (640, -1.22, 0.05), (820, -1.78, 0.04)):
            c.save(); I.trace(c, [(x0, 900), (x0 + math.cos(a - w) * 1300, 900 + math.sin(a - w) * 1300), (x0 + math.cos(a + w) * 1300, 900 + math.sin(a + w) * 1300)]); c.set_source_rgba(1, 1, 1, 0.24); c.fill(); c.restore()
    b = PL.Box(540, 850, 640, 760, 1040, 5.2)
    for sx in (-1, 1):
        for z0, z1, h in ((3.3, 5.2, -0.55), (2.0, 3.25, -0.86), (0.86, 1.95, -0.70)):
            q = b.wall(sx, h, 1, z0, z1); grad(c, q[0][0], 0, q[1][0], 0, 0.15, 0.08, q); shape(c, q, None, 7, smooth=False)
            for k in range(3):
                for m in range(3):
                    z = z0 + (z1 - z0) * (0.12 + 0.30 * k); w = b.wall(sx, h + 0.14 + 0.36 * m, h + 0.36 + 0.36 * m, z, z + (z1 - z0) * 0.15); fill(c, w, 0.01); shape(c, w, None, 4, smooth=False)
            shape(c, [b.p(sx, h, z0), b.p(sx * 0.93, h - 0.02, z0), b.p(sx * 0.93, h - 0.02, z1), b.p(sx, h, z1)], g(0.30), 5, smooth=False)
            shape(c, [b.p(sx, 0.36, z0), b.p(sx * 0.70, 0.40, z0), b.p(sx * 0.70, 0.40, z1), b.p(sx, 0.36, z1)], g(0.20), 5, smooth=False)      # the verandas
    fill(c, [b.p(-1, 1, 5.2), b.p(1, 1, 5.2), b.p(1, 1, 0.8), b.p(-1, 1, 0.8)], 0.10)
    for q in (-0.30, -0.10, 0.12, 0.32):
        a, e = b.p(q, 1, 0.8), b.p(q, 1, 5.2); brush(c, [a, ((a[0] + e[0]) / 2, (a[1] + e[1]) / 2), e], 11, g(0.52), taper=0.25)
    for x, y, s in ((330, 1080, 0.55), (745, 1080, 0.55), (150, 1330, 1.0)):
        hooded_lamp(c, x, y, s)


def porch(c, open_=0.0):
    """A front door at the top of three steps, brick on both sides."""
    PL.bricks(c, y1=1350, v=0.20); shape(c, [(270, 1190), (270, 420), (330, 350), (750, 350), (810, 420), (810, 1190)], g(0.52), 11, smooth=False); shape(c, [(320, 1190), (320, 560), (760, 560), (760, 1190)], g(0.03), 9, smooth=False)
    shape(c, [(330, 540), (346, 450), (430, 392), (650, 392), (734, 450), (750, 540)], g(0.10), 8)
    for k in range(5):
        a = math.pi * (0.1 + 0.2 * k); brush(c, [(540, 540), (540 + math.cos(a) * 100, 540 - math.sin(a) * 74), (540 + math.cos(a) * 200, 540 - math.sin(a) * 140)], 6, g(0.42), taper=0.05)
    w = 440 * (1 - 0.72 * open_); shape(c, [(320, 1190), (320, 560), (320 + w, 560 + 40 * open_), (320 + w, 1190 + 30 * open_)], g(0.34), 9, smooth=False)
    for px, py, pw, ph in ((0.12, 600, 0.32, 230), (0.56, 600, 0.32, 230), (0.12, 880, 0.32, 260), (0.56, 880, 0.32, 260)):
        shape(c, [(320 + w * px, py), (320 + w * (px + pw), py), (320 + w * (px + pw), py + ph), (320 + w * px, py + ph)], g(0.24), 6, smooth=False, salt=py)
    c.arc(320 + w * 0.93, 880, 17, 0, 7); c.set_source_rgb(*g(0.92)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(6); c.stroke()
    for k in range(3):
        q = 40 * k; shape(c, [(230 - q, 1190 + 66 * k), (850 + q, 1190 + 66 * k), (850 + q, 1222 + 66 * k), (230 - q, 1222 + 66 * k)], g(0.78 - 0.08 * k), 8, smooth=False, salt=k); shape(c, [(230 - q, 1222 + 66 * k), (850 + q, 1222 + 66 * k), (850 + q, 1256 + 66 * k), (230 - q, 1256 + 66 * k)], g(0.34), 7, smooth=False, salt=k + 4)
    grad(c, 0, 1380, 0, H, 0.26, 0.08, [(-60, 1388), (1140, 1388), (1140, H + 60), (-60, H + 60)])


def purse(c, x, y, s, col=None, open_=0.0):
    if col:
        light(c, x, y - 60 * s, 420 * s, col, 0.8)
    c.save(); c.translate(x, y); c.scale(s, s)
    c.save(); c.translate(0, -190); c.scale(1, 1.1); c.arc(0, 0, 92, math.pi, 0); c.restore(); c.set_source_rgb(*g(0.62)); c.set_line_width(17); c.stroke()
    shape(c, [(-170, 0), (-190, -110), (-130, -200), (130, -200), (190, -110), (170, 0), (0, 16)], g(0.20), 11); shape(c, [(-134, -206), (134, -206), (134, -178), (-134, -178)], g(0.86), 7, smooth=False)
    for q in (-14, 14):
        c.arc(q, -216, 15, 0, 7); c.set_source_rgb(*g(0.97)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(5); c.stroke()
    brush(c, [(-140, -130), (-152, -70), (-134, -20)], 12, g(0.60), taper=0.5); c.restore()


def heel(c, x, y, s, a=0.0, v=0.24):
    """One woman's shoe."""
    c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s)
    shape(c, [(-110, -84), (-60, -70), (0, -30), (90, -14), (130, 14), (126, 30), (20, 30), (-40, 4), (-78, 0), (-84, 44), (-104, 44), (-118, -10)], g(v), 9); brush(c, [(-104, -76), (-56, -56), (10, -20)], 7, g(0.75), taper=0.2); c.restore()


def lady_hat(c, x, y, s, a=0.0):
    c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s); shape(c, [(-150, 10), (0, -14), (150, 10), (110, 40), (0, 50), (-110, 40)], g(0.44), 9); shape(c, [(-86, 4), (-70, -66), (0, -84), (70, -66), (86, 4), (0, 18)], g(0.52), 9); shape(c, [(-88, -8), (0, 6), (88, -8), (88, 10), (0, 26), (-88, 10)], g(0.08), 5, smooth=False); c.restore()


def umbrella(c, x, y, s, t=0.0):
    """Seen from the front; (x, y) = the hand that holds it."""
    c.save(); c.translate(x, y); c.rotate(0.03 * math.sin(t * 1.4)); c.scale(s, s); brush(c, [(0, 40), (1, -260), (0, -560)], 17, g(0.55), taper=0.03)
    out = [(-430, -470), (-330, -660), (-150, -780), (0, -806), (150, -780), (330, -660), (430, -470)]; low = []
    for k in range(6):
        a, b = 430 - k * 143.3, 430 - (k + 1) * 143.3; low += [((a + b) / 2, -516)] + ([(b, -470)] if k < 5 else [])
    shape(c, out + low, g(0.14), 11, smooth=False)
    for k in range(5):
        q = -286 + k * 143.3; brush(c, [(0, -800), (q * 0.62, -690), (q, -474)], 7, g(0.52), taper=0.05, salt=k)
    brush(c, [(0, -800), (0, -830), (0, -856)], 13, g(0.6), taper=0.1); c.restore()


def tent(c, x, y, s, v=0.4, lit=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    if lit:
        light(c, 0, -90, 330, (1, 0.97, 0.86), 0.6 * lit)
    shape(c, [(-230, 0), (-20, -300), (20, -300), (230, 0)], g(v), 9, smooth=False); shape(c, [(-44, 0), (0, -270), (44, 0)], g(0.95 if lit else 0.03), 7, smooth=False)
    for sx in (-1, 1):
        shape(c, [(0, -276), (sx * 40, 0), (sx * 92, 0)], g(v * 1.4), 6, smooth=False); brush(c, [(sx * 16, -290), (sx * 170, -120), (sx * 310, 10)], 5, g(0.6), taper=0.05)
        for k in range(3):
            brush(c, [(sx * (24 + k * 8), -270), (sx * (90 + k * 30), -130), (sx * (126 + k * 36), -8)], 4, g(v * 0.45), salt=k)
    c.restore()


def camp(c):
    """An army camp in a wet park at night."""
    PL.sky(c, 0.02, 0.24, 900, seed=73, clouds=18)
    PL.tree(c, 70, 940, 220, -1.45, 40, random.Random(3)); PL.tree(c, 1020, 930, 210, -1.7, 38, random.Random(8)); shape(c, [(-80, 900), (500, 880), (1160, 900), (1160, H + 60), (-80, H + 60)], g(0.17), 8)
    for k in range(5):
        tent(c, 110 + k * 215, 945, 0.40, 0.34)
    for k in range(4):
        tent(c, 90 + k * 300, 1075, 0.66, 0.42, 1.0 if k == 2 else 0.0)
    r = random.Random(5)
    for k in range(16):                                       # puddles
        x, y = r.uniform(0, W), r.uniform(1180, 1860); q = (y - 1000) / 700; c.save(); c.translate(x, y); c.scale(1, 0.26); c.arc(0, 0, (60 + 110 * r.random()) * (0.5 + q), 0, 7); c.restore(); c.set_source_rgb(*g(r.choice((0.05, 0.48)))); c.fill_preserve(); c.set_source_rgb(*g(0.03)); c.set_line_width(6); c.stroke()
    for k in range(50):
        x, y = r.uniform(-20, W), r.uniform(1130, 1890); brush(c, [(x, y), (x + 26, y + 7), (x + 70, y)], 7, g(r.choice((0.06, 0.30))), salt=k)


def tent_in(c):
    """Inside a tent: canvas on both sides, a pole, a lamp."""
    grad(c, 0, 0, 0, H, 0.10, 0.22)
    shape(c, [(540, 120), (-200, 1380), (-200, -60), (540, -60)], g(0.24), 10, smooth=False); shape(c, [(540, 120), (1280, 1380), (1280, -60), (540, -60)], g(0.17), 10, smooth=False)
    shape(c, [(540, 330), (170, 1270), (910, 1270)], g(0.34), 9, smooth=False); shape(c, [(540, 430), (440, 1270), (640, 1270)], g(0.02), 8, smooth=False)
    for sx in (-1, 1):
        for k in range(5):
            brush(c, [(540 + sx * (8 + k * 6), 160 + k * 20), (540 + sx * (260 + k * 40), 640), (540 + sx * (480 + k * 90), 1160)], 7, g(0.10), salt=k)
    shape(c, [(-60, 1290), (1140, 1290), (1140, H + 60), (-60, H + 60)], g(0.16), 8, smooth=False); M.straw(c, 1540, 60, 6, 220)
    shape(c, [(526, 100), (554, 100), (556, 1330), (524, 1330)], g(0.44), 7, smooth=False)


def muddy(c, x, y, s, n=26, seed=3, w=170, h=330, v=0.10):
    """Mud, over clothes only (never over a face)."""
    r = random.Random(seed)
    for k in range(n):
        px, py, q = x + r.uniform(-w, w) * s, y + r.uniform(0, h) * s, r.uniform(9, 36) * s
        shape(c, [(px + math.cos(b) * q * r.uniform(0.7, 1.25), py + math.sin(b) * q * r.uniform(0.6, 1.1)) for b in (0, 1.05, 2.1, 3.1, 4.2, 5.2)], g(v), 0, salt=k)


def shirt(c, x, y, s, v=0.55, mud=True, col=None, boots=(250, 640)):
    """An army shirt on a hanger; a pair of boots on the ground, boots = where, seen from the shirt."""
    if col:
        light(c, x, y + 120 * s, 620 * s, col, 0.75)
    c.save(); c.translate(x, y); c.scale(s, s); brush(c, [(0, -170), (4, -206), (30, -232), (6, -258), (-20, -236)], 11, g(0.85), taper=0.05); brush(c, [(-150, -96), (0, -178), (150, -96)], 15, g(0.75), taper=0.05)
    for sx in (-1, 1):
        shape(c, [(sx * 118, -112), (sx * 178, -70), (sx * 214, 120), (sx * 222, 300), (sx * 158, 306), (sx * 140, 120)], g(v * 0.75), 9, smooth=False, salt=sx); shape(c, [(sx * 222, 300), (sx * 226, 340), (sx * 160, 346), (sx * 158, 306)], g(v * 1.2), 7, smooth=False, salt=sx)
    shape(c, [(-60, -150), (60, -150), (136, -112), (140, 60), (134, 340), (-134, 340), (-140, 60), (-136, -112)], g(v), 11, smooth=False); shape(c, [(-62, -156), (0, -96), (62, -156), (96, -110), (44, -52), (0, -90), (-44, -52), (-96, -110)], g(min(1, v * 1.3)), 7, smooth=False); brush(c, [(0, -90), (3, 120), (0, 336)], 6, g(0.05), taper=0.05)
    for k in range(4):
        c.arc(13, -20 + k * 84, 7, 0, 7); c.set_source_rgb(*g(0.05)); c.fill()
    for sx in (-1, 1):
        shape(c, [(sx * 34, 0), (sx * 112, -4), (sx * 110, 92), (sx * 36, 96)], g(v * 1.15), 6, smooth=False)
    if mud:
        muddy(c, 0, 20, 1.0, 34, 5, 118, 300, 0.06)
    if boots:
        c.translate(*boots)
        for q in (-90, 60):
            shape(c, [(q - 46, 0), (q - 40, -150), (q + 36, -150), (q + 44, -50), (q + 104, -30), (q + 108, 6), (q - 46, 6)], g(0.13), 9)
            for k in range(3):
                brush(c, [(q - 20, -122 + k * 26), (q + 4, -114 + k * 26), (q + 28, -120 + k * 26)], 5, g(0.7), taper=0.1)
        if mud:
            muddy(c, 0, -80, 0.9, 16, 6, 140, 90, 0.42)
    c.restore()


def fair(c, t=0.0):
    """A big summer fair at night: a wheel of lights, tents, flags."""
    PL.sky(c, 0.02, 0.30, 900, seed=80, clouds=16); a0 = t * 0.12; cx, cy, R = 720, 620, 300
    for sx in (-1, 1):
        brush(c, [(cx, cy), (cx + sx * 90, cy + 260), (cx + sx * 180, 1090)], 24, g(0.36), taper=0.05)
    for q in (R, R - 46):
        c.arc(cx, cy, q, 0, 7); c.set_source_rgb(*g(0.62)); c.set_line_width(9); c.stroke()
    for k in range(16):
        a = a0 + k * math.pi / 8; px, py = cx + math.cos(a) * R, cy + math.sin(a) * R; brush(c, [(cx, cy), ((cx + px) / 2, (cy + py) / 2), (px, py)], 5, g(0.5), taper=0.03); blob(c, px, py, 46, 0.95, 0.6); c.arc(px, py, 10, 0, 7); c.set_source_rgb(*WHITE); c.fill()
        if k % 2:
            shape(c, [(px - 26, py + 14), (px + 26, py + 14), (px + 20, py + 48), (px - 20, py + 48)], g(0.24), 5, smooth=False, salt=k)
    for x, y, s, v in ((150, 1110, 1.0, 0.75), (470, 1130, 0.86, 0.62), (960, 1120, 1.05, 0.7)):
        c.save(); c.translate(x, y); c.scale(s, s); shape(c, [(-190, 0), (-190, -170), (190, -170), (190, 0)], g(v * 0.7), 9, smooth=False)
        for k in range(8):
            shape(c, [(-220 + k * 55, -170), (-165 + k * 55, -170), (-6 + k * 2, -330)], g(v if k % 2 else 0.12), 5, smooth=False, salt=k); shape(c, [(-220 + k * 55, -172), (-165 + k * 55, -172), (-192 + k * 55, -128)], g(v if k % 2 else 0.12), 5, smooth=False, salt=k)
        shape(c, [(-50, 0), (-50, -120), (50, -120), (50, 0)], g(0.02), 7, smooth=False); brush(c, [(0, -326), (0, -380), (0, -410)], 7, g(0.6), taper=0.05); shape(c, [(2, -412), (70, -392), (2, -370)], g(0.9), 5, smooth=False); c.restore()
    for k in range(25):                                       # a string of bulbs
        q = k / 24; x, y = -20 + 1120 * q, 420 + 150 * math.sin(q * 3.14) + 26 * math.sin(q * 25); blob(c, x, y, 34, 0.95, 0.5); c.arc(x, y, 8, 0, 7); c.set_source_rgb(*WHITE); c.fill()
    grad(c, 0, 1110, 0, H, 0.30, 0.07, [(-60, 1116), (W + 60, 1110), (W + 60, H + 60), (-60, H + 60)])


def plaster(c, x, y, s, col=None, case=True, look=None):
    """A death mask on a stand under glass. The face is made up."""
    if col:
        light(c, x, y, 620 * s, col, 0.8)
    c.save(); c.translate(x, y); c.scale(s, s); who = dict(hair="none", tone=0.99, jaw=0.98, age=0.0, bags=0.0, brow=5, cheek=1.0)
    shape(c, [(-120, 330), (-90, 190), (90, 190), (120, 330)], g(0.42), 9, smooth=False)
    shape(c, [(-64, 100), (64, 100), (90, 210), (-90, 210)], g(0.88), 8); hide, I.HIDE[0] = I.HIDE[0], False
    c.save(); c.scale(1.1, 1.1); I.head(c, who, look=(0, 0), **S.mood("sleep", 1)); c.restore(); I.HIDE[0] = hide
    for k in range(3):                                        # cracks and mould lines
        brush(c, [(-90 + k * 70, -150 + k * 12), (-70 + k * 64, -120), (-84 + k * 66, -90 + 10 * k)], 4, g(0.55), salt=k)
    if case:
        shape(c, [(-250, 330), (250, 330), (290, 420), (-290, 420)], g(0.26), 10, smooth=False); c.rectangle(-240, -270, 480, 600); c.set_source_rgba(1, 1, 1, 0.07); c.fill(); shape(c, [(-240, -270), (240, -270), (240, 330), (-240, 330)], None, 8, smooth=False, ink=(0.85, 0.85, 0.86))
        for k in range(2):
            brush(c, [(-200 + k * 36, 120), (-170 + k * 40, -60), (-120 + k * 44, -230)], 9, WHITE, taper=0.4, alpha=0.6)
    c.restore()


def rails(c, x=540, y0=930, w0=26, w1=330):
    """Railway tracks running away from us."""
    for k in range(17):
        q = (k / 16) ** 1.9; y = y0 + (H + 40 - y0) * q; w = (w0 + (w1 - w0) * q) * 1.45; h = 5 + 34 * q; shape(c, [(x - w, y), (x + w, y), (x + w * 1.03, y + h), (x - w * 1.03, y + h)], g(0.22), 5, smooth=False, salt=k)
    for sx in (-1, 1):
        shape(c, [(x + sx * w0 - 2, y0), (x + sx * w0 + 3, y0), (x + sx * w1 + 17, H + 60), (x + sx * w1 - 13, H + 60)], g(0.82), 5, smooth=False)


def skyline(c, y=900, v=0.10):
    """Cleveland far away: chimneys, bridges, one tower."""
    r = random.Random(12); x = -40
    while x < W + 40:
        w, h = r.uniform(50, 110), r.uniform(50, 170); shape(c, [(x, y), (x, y - h), (x + w, y - h), (x + w, y)], g(v), 5, smooth=False, salt=int(x))
        for _ in range(3):
            c.rectangle(x + r.uniform(8, w - 14), y - r.uniform(14, h - 10), 8, 11); c.set_source_rgb(*g(0.75)); c.fill()
        x += w + r.uniform(0, 14)
    shape(c, [(560, y), (560, y - 210), (580, y - 210), (580, y - 320), (600, y - 340), (610, y - 400), (616, y - 450), (622, y - 400), (632, y - 340), (652, y - 320), (652, y - 210), (672, y - 210), (672, y)], g(v * 1.5), 6, smooth=False)


def hut(c, x, y, s, v=0.3, flip=1, lit=False, seed=0):
    """Planks, tin and tar paper."""
    c.save(); c.translate(x, y); c.scale(s * flip, s); r = random.Random(seed + 2)
    shape(c, [(-170, 0), (-176, -200), (160, -240), (170, 0)], g(v), 9, smooth=False)
    for k in range(9):
        q = -164 + k * 37; shape(c, [(q, -4), (q - 3, -196 - k * 4), (q + 32, -200 - k * 4), (q + 34, -4)], g(v * r.uniform(0.6, 1.5)), 5, smooth=False, salt=k)
    shape(c, [(-206, -190), (188, -240), (194, -270), (-206, -222)], g(0.52), 8, smooth=False); shape(c, [(-120, 0), (-122, -150), (-40, -154), (-40, 0)], g(0.02), 7, smooth=False); shape(c, [(30, -90), (30, -160), (104, -164), (104, -92)], g(0.95 if lit else 0.02), 7, smooth=False); shape(c, [(110, -246), (110, -350), (140, -352), (140, -248)], g(0.24), 7, smooth=False)
    shape(c, [(-30, -30), (20, -34), (18, -84), (-32, -80)], g(0.70), 5, smooth=False); c.restore()


def shanty(c, lit=True):
    """Huts between the tracks, 1936."""
    PL.sky(c, 0.03, 0.34, 900, seed=83, clouds=24); skyline(c); shape(c, [(-80, 900), (1160, 890), (1160, H + 60), (-80, H + 60)], g(0.18), 8); rails(c, 560, 905, 14, 210)
    for k, (x, y, s, v, f) in enumerate(((330, 985, 0.52, 0.26, 1), (800, 985, 0.50, 0.30, -1), (130, 1090, 0.86, 0.34, 1), (985, 1100, 0.90, 0.28, -1))):
        hut(c, x, y, s, v, f, lit and k in (0, 3), k); S.smoke(c, x + f * 124 * s, y - 350 * s, 40 * s, 300 * s, 0, 0.6, 9, k + 2, 0.4, 0.4)
    r = random.Random(4)
    for k in range(40):
        x, y = r.choice((r.uniform(-20, 330), r.uniform(800, W))), r.uniform(1150, 1890); q = r.uniform(10, 30); shape(c, [(x + math.cos(b) * q, y + math.sin(b) * q * 0.6) for b in (0, 1.2, 2.4, 3.7, 5.0)], g(r.choice((0.06, 0.40))), 4, smooth=False, salt=k)


def tracks(c):
    """The railway at night, nobody there."""
    PL.sky(c, 0.02, 0.28, 900, moon=(210, 260, 52), seed=85, clouds=20); skyline(c, 900, 0.08); shape(c, [(-80, 900), (1160, 890), (1160, H + 60), (-80, H + 60)], g(0.16), 8); rails(c)
    shape(c, [(866, 1060), (880, 420), (904, 420), (914, 1060)], g(0.10), 7, smooth=False); shape(c, [(840, 420), (944, 420), (944, 590), (840, 590)], g(0.07), 8, smooth=False)
    for y, on in ((462, 0), (545, 1)):
        c.arc(892, y, 27, 0, 7); c.set_source_rgb(*g(0.95 if on else 0.2)); c.fill()
    blob(c, 892, 545, 130, 0.9, 0.5)
    for k in range(6):
        x = 30 + k * 60; brush(c, [(x, 1300), (x + 10, 1220), (x - 14, 1150)], 9, g(0.40), salt=k)


def tattoos(c, t, d, x=540, y=830, s=1.0, col=None):
    """A police drawing: two arms, the bird with the two names, an anchor, a butterfly."""
    c.save(); c.translate(x, y); c.rotate(-0.02); c.scale(s, s); shape(c, [(-400, -540), (400, -536), (396, 520), (-404, 516)], g(0.93), 11, smooth=False)
    for sx in (-1, 1):
        I.limb(c, [(sx * 200, -520), (sx * 214, -240), (sx * 196, 120)], 270, 176, g(0.99), 40 + sx, 9); c.save(); c.translate(sx * 194, 150); I.hand(c, 0, 0, 0, 0.99, 2.7, sx, 0.2, 44 + sx * 9); c.restore()
    ink = g(0.10); u = lambda k: ease((t - d * (0.10 + 0.13 * k)) / 0.3)
    def fadein(k, fn):
        if u(k) > 0:
            c.push_group(); fn(); c.pop_group_to_source(); c.paint_with_alpha(u(k))
    def bird():
        shape(c, [(-292, -330), (-250, -372), (-206, -356), (-176, -390), (-120, -420), (-150, -358), (-120, -336), (-160, -320), (-196, -290), (-250, -296)], ink, 5); shape(c, [(-220, -344), (-250, -436), (-196, -416), (-178, -350)], ink, 5)
        shape(c, [(-316, -262), (-100, -270), (-96, -110), (-312, -100)], col or g(0.99), 7, smooth=False); K.text(c, "HELEN", -206, -198, 62, ink, "Courier Prime", bold=True); K.text(c, "PAUL", -206, -130, 62, ink, "Courier Prime", bold=True)
    def anchor():
        c.arc(208, -372, 25, 0, 7); c.set_source_rgb(*ink); c.set_line_width(12); c.stroke(); brush(c, [(208, -346), (209, -250), (208, -160)], 17, ink, taper=0.05); brush(c, [(158, -312), (208, -308), (258, -312)], 14, ink, taper=0.1); brush(c, [(130, -220), (160, -166), (208, -150), (256, -166), (286, -220)], 17, ink, taper=0.2)
        for q in (-1, 1):
            shape(c, [(208 + q * 78, -238), (208 + q * 104, -214), (208 + q * 62, -196)], ink, 0, smooth=False)
    def butterfly():
        for q in (-1, 1):
            shape(c, [(-206, 0), (-206 + q * 72, -52), (-206 + q * 80, 4), (-206 + q * 30, 18), (-206 + q * 58, 56), (-206 + q * 14, 40)], g(0.45), 7)
        brush(c, [(-206, -30), (-206, 10), (-206, 50)], 11, ink)
    def flag():
        shape(c, [(150, -60), (270, -74), (266, 10), (152, 18)], g(0.99), 7, smooth=False); brush(c, [(148, -72), (150, 10), (150, 80)], 9, ink, taper=0.05)
        for k in range(3):
            brush(c, [(154, -36 + k * 22), (210, -42 + k * 22), (264, -48 + k * 22)], 7, ink, taper=0.05)
    for k, fn in enumerate((anchor, flag, butterfly, bird)):
        fadein(k, fn)
    c.restore()


def files(c, faces, t, d, n=12, known=(0, 1), col=None, y=800):
    """n police cards. Two have a face, the others only an outline and a question mark."""
    for k in range(n):
        r, q = k // 4, k % 4; px, py = 540 + (q - 1.5) * 196, y + (r - 1) * 272
        if t > d * 0.05 * k * 0.8:
            c.save(); c.translate(px, py); c.rotate(0.03 * math.sin(k * 2.3)); shape(c, [(-88, -122), (88, -122), (88, 122), (-88, 122)], g(0.94), 8, smooth=False, salt=k); shape(c, [(-70, -104), (70, -104), (70, 58), (-70, 58)], g(0.30), 5, smooth=False, salt=k)
            c.save(); c.rectangle(-70, -104, 140, 162); c.clip(); hide, I.HIDE[0] = I.HIDE[0], False; L, I.LIGHTS[0] = I.LIGHTS[0], None
            if k not in known:
                c.push_group()
            person(c, faces[k % len(faces)], 0, 62, 0.40, legs=False, look=(0, 0), **S.mood("calm", 0.4))
            if k not in known:
                p = c.pop_group(); c.set_source_rgb(0.03, 0.03, 0.035); c.mask(p)
            I.HIDE[0], I.LIGHTS[0] = hide, L; c.restore()
            if k in known:
                for m in range(2):
                    brush(c, [(-56, 80 + m * 20), (0, 82 + m * 20), (56 - 40 * m, 80 + m * 20)], 6, g(0.12), taper=0.02)
            elif t > d * 0.5:
                K.text(c, "?", 0, 114, 62, tuple(0.8 * v for v in col) if col else g(0.03), "Anton", bold=False)
            c.restore()


def city_map(c, t, d, n=9, col=None, x=540, y=800):
    """A map on a wall; pins go in one after the other along the railway."""
    c.save(); c.translate(x, y); c.rotate(0.012); shape(c, [(-380, -470), (380, -466), (376, 470), (-384, 466)], g(0.90), 11, smooth=False); r = random.Random(9)
    for k in range(9):
        y0 = -300 + k * 88; brush(c, [(-366, y0), (0, y0 - 16 + r.uniform(-20, 20)), (362, y0 - 10)], 12, g(0.46), taper=0.02, salt=k); brush(c, [(-336 + k * 84, -300), (-326 + k * 84 + r.uniform(-14, 14), 60), (-340 + k * 84, 450)], 12, g(0.46), taper=0.02, salt=k + 9)
    brush(c, [(-190, -320), (-250, -180), (-120, -90), (-210, 60), (-90, 190), (-170, 330), (-100, 456)], 44, g(0.42), taper=0.02); shape(c, [(-374, -462), (372, -458), (372, -350), (240, -320), (90, -296), (-60, -330), (-190, -318), (-300, -290), (-374, -306)], g(0.42), 7, smooth=False)
    path = [(-340, 390), (-200, 250), (-60, 170), (60, 40), (200, -60), (340, -220)]; brush(c, path, 26, g(0.10), taper=0.03)
    P = I.curve(path, False, 12)
    for k in range(30):
        a = P[int(k / 30 * (len(P) - 1))]; brush(c, [(a[0] - 17, a[1] - 15), a, (a[0] + 17, a[1] + 15)], 6, g(0.10), taper=0.1)
    for k in range(n):
        u = ease((t - d * (0.08 + 0.75 * k / n)) / 0.14)
        if u > 0:
            a = P[int((0.06 + 0.88 * ((k * 5) % n) / max(1, n - 1)) * (len(P) - 1))]; px, py = a[0] + 40 * math.sin(k * 2.7), a[1] - 30 + 34 * math.cos(k * 1.9) - 160 * (1 - u)
            if col:
                light(c, px, py, 80, col, 0.7)
            brush(c, [(px, py), (px + 5, py + 24), (px + 2, py + 48)], 8, g(0.05)); c.arc(px, py - 6, 22, 0, 7); c.set_source_rgb(*(col or g(0.10))); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(6); c.stroke(); c.arc(px - 7, py - 13, 6, 0, 7); c.set_source_rgb(*WHITE); c.fill()
    c.restore()


def fedora(c, x, y, s, tilt=0.0, badge=False, v=0.34):
    """For M.cop(hat=...) or anybody else in a hat of the thirties."""
    c.save(); c.translate(x, y - 70 * s); c.rotate(tilt); c.scale(s, s); c.translate(0, -150)
    shape(c, [(-92, -108), (-90, -200), (-52, -238), (-8, -214), (42, -240), (88, -200), (92, -108), (0, -92)], g(v), 6); shape(c, [(-93, -144), (0, -126), (93, -144), (95, -110), (0, -92), (-95, -110)], g(v * 0.3), 4, smooth=False); shape(c, [(-178, -102), (-110, -112), (0, -98), (110, -112), (178, -102), (134, -74), (0, -60), (-134, -74)], g(v * 0.9), 6); c.restore()


def suit(c, x, y, s, v=0.3, tie=0.08):
    """Lapels and a tie over a standing body."""
    c.save(); c.translate(x, y); c.scale(s, s); shape(c, [(-46, -30), (0, -8), (46, -30), (54, 60), (0, 210), (-54, 60)], g(0.96), 4, smooth=False); shape(c, [(-17, 6), (17, 6), (24, 60), (16, 214), (-16, 214), (-24, 60)], g(tie), 4, smooth=False)
    for sx in (-1, 1):
        shape(c, [(sx * 44, -34), (sx * 92, 8), (sx * 118, 90), (sx * 74, 108), (sx * 96, 134), (sx * 16, 268), (sx * 4, 210)], g(v * 1.3), 5, smooth=False, salt=sx)
    c.restore()


def helix(c, x, y, s, t, col, n=26):
    """DNA, turning."""
    light(c, x, y, 620 * s, col, 0.5); P = []
    for k in range(n):
        a = k * 0.42 + t * 1.3; yy = y + (k - n / 2) * 46 * s; P.append((x + math.cos(a) * 130 * s, x - math.cos(a) * 130 * s, yy, math.sin(a)))
    for k, (a, b, yy, z) in enumerate(P):
        brush(c, [(a, yy), ((a + b) / 2, yy + 2), (b, yy)], 9 * s, g(0.62), taper=0.03, salt=k)
    for side in (0, 1):
        for k in range(n - 1):
            p, q = P[k], P[k + 1]; near = (p[3] if side == 0 else -p[3]) > 0; brush(c, [(p[side], p[2]), ((p[side] + q[side]) / 2, (p[2] + q[2]) / 2), (q[side], q[2])], (26 if near else 15) * s, col if near else tuple(0.5 * v for v in col), taper=0.02, salt=k)


def black_bag(c, x, y, s, u=0.0, col=None, inside=None):
    """A leather satchel with a lock. u = open; inside(c) is drawn above its mouth."""
    c.save(); c.translate(x, y); c.scale(s, s)
    if col and u > 0:
        light(c, 0, -260, 620, col, 0.9 * u)
    if u > 0:
        shape(c, [(-250, -230), (250, -230), (270, -330 - 60 * u), (-270, -330 - 60 * u)], g(0.10), 11, smooth=False)
        if inside:
            inside(c)
    c.save(); c.translate(0, -250 + 30 * u); c.arc(0, 0, 84, math.pi, 0); c.restore()
    if u < 0.3:
        c.set_source_rgb(*g(0.30)); c.set_line_width(26); c.stroke()
    c.new_path(); shape(c, [(-290, 60), (-320, -60), (-262, -236), (262, -236), (320, -60), (290, 60), (0, 84)], g(0.13), 13)
    shape(c, [(-268, -246), (268, -246), (268, -212), (-268, -212)], g(0.66), 8, smooth=False); shape(c, [(-44, -256), (44, -256), (44, -150), (-44, -150)], g(0.86), 8, smooth=False); c.arc(0, -206, 13, 0, 7); c.set_source_rgb(*g(0.02)); c.fill(); shape(c, [(-6, -204), (6, -204), (10, -168), (-10, -168)], g(0.02), 0, smooth=False)
    for sx in (-1, 1):
        brush(c, [(sx * 210, -200), (sx * 250, -80), (sx * 226, 40)], 12, g(0.46), taper=0.4); brush(c, [(sx * 120, -200), (sx * 134, -80), (sx * 120, 60)], 6, g(0.36), taper=0.2)
        for k in range(5):
            c.arc(sx * (284 - 4 * k), 20 - k * 44, 6, 0, 7); c.set_source_rgb(*g(0.7)); c.fill()
    c.restore()


def autograph(c, x, y, w, seed=1, u=1.0, col=None, lw=10):
    """A signature nobody can read, different for every seed. (x, y) = start of the line."""
    r = random.Random(seed); n = r.randint(8, 12); big = {0, r.randint(3, n - 3)}; pts = []; slant = r.uniform(-0.05, 0.08)
    H = [r.uniform(74, 100) if k in big else r.choice((26, 32, 30, 66, -46)) for k in range(n)]; fat = [r.uniform(0.7, 1.5) for _ in range(n)]
    for k in range(n):
        for m in range(14):
            q = m / 14; adv = (k + q) / n; pts.append((x + w * adv + 13 * fat[k] * math.sin(6.2832 * q), y - H[k] * 0.5 * (1 - math.cos(6.2832 * q)) - slant * w * adv))
    m = max(2, int(len(pts) * max(0.0, min(1.0, u))))
    if u > 0:
        c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:m]]; c.set_line_join(1); c.set_source_rgb(*(col or g(0.05))); c.set_line_width(lw); c.stroke()


def signed(c, x, y, s, seed=2, tilt=0.0, u=1.0, letter=0.0, col=None, name=True):
    """An empty page with a woman's name at the bottom; letter 0..1 = somebody writes above it."""
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s, s); shape(c, [(-250, -340), (250, -336), (246, 340), (-254, 336)], g(0.95), 9, smooth=False, salt=seed)
    if name:
        if col:
            light(c, 0, 230, 330, col, 0.75); shape(c, [(-222, 168), (222, 168), (222, 276), (-222, 276)], tuple(0.55 + 0.45 * v for v in col), 0, smooth=False)
        autograph(c, -186, 252, 360, seed, u, tuple(0.55 * v for v in col) if col else None, 10)
    brush(c, [(-200, 284), (0, 286), (200, 284)], 4, g(0.45), taper=0.02); r = random.Random(seed + 4); n = letter * 11
    for k in range(11):
        if n > k:
            q = min(1, n - k); L = r.uniform(300, 400) * q; pts = [(-200 + L * m / 24, -270 + k * 40 + 9 * math.sin(m * 1.7 + k) * (1 if m % 5 else 0.2)) for m in range(25)]
            c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.set_source_rgb(*g(0.12)); c.set_line_width(6); c.stroke()
    c.restore()


def torch(c, x, y, s, a, col=(1, 1, 0.94), L=900, w=0.20):
    """A flashlight and its beam. a = direction."""
    c.save(); I.trace(c, [(x, y), (x + math.cos(a - w) * L, y + math.sin(a - w) * L), (x + math.cos(a + w) * L, y + math.sin(a + w) * L)]); c.set_source_rgba(*col, 0.20); c.fill(); c.restore(); light(c, x + math.cos(a) * L * 0.55, y + math.sin(a) * L * 0.55, L * 0.5, col, 0.55)
    c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s); shape(c, [(-190, -26), (-30, -26), (0, -46), (30, -46), (30, 46), (0, 46), (-30, 26), (-190, 26)], g(0.55), 8, smooth=False); shape(c, [(22, -46), (40, -46), (40, 46), (22, 46)], WHITE, 5, smooth=False); c.restore()


def desert(c):
    """Bare hills under the moon, one dry wash."""
    PL.sky(c, 0.02, 0.40, 900, moon=(780, 300, 58), seed=90, clouds=8)
    for k, (y, v) in enumerate(((820, 0.12), (900, 0.20))):
        r = random.Random(k + 7); shape(c, [(-80, y + 160)] + [(x, y - (150 - 40 * k) * abs(math.sin(x * 0.0052 + k * 1.7)) - r.uniform(0, 40)) for x in range(-80, 1200, 116)] + [(1160, y + 160)], g(v), 7)
    shape(c, [(-80, 950), (300, 925), (760, 950), (1160, 930), (1160, H + 60), (-80, H + 60)], g(0.38), 8); r = random.Random(3)
    for k in range(60):
        x, y = r.uniform(-20, W), r.uniform(980, 1890); q = (y - 800) / 900; brush(c, [(x, y), (x + 60 * q, y - 9 * q), (x + 150 * q, y)], 8 * q, g(r.choice((0.16, 0.66))), salt=k)
    for x, y, s in ((120, 1080, 1.0), (980, 1040, 0.8), (880, 985, 0.4)):      # ocotillo: thin arms from one root
        for k in range(7):
            a = -1.57 + (k - 3) * 0.17; brush(c, [(x, y), (x + math.cos(a) * 150 * s, y + math.sin(a) * 160 * s), (x + math.cos(a * 1.04) * 290 * s, y + math.sin(a) * 330 * s)], 13 * s, g(0.05), taper=0.25, salt=k)


def phone(c, x, y, s, off=0.0, col=None):
    """A black telephone with a dial. off 0..1 = the receiver is being lifted."""
    if col:
        light(c, x, y, 420 * s, col, 0.8)
    c.save(); c.translate(x, y); c.scale(s, s)
    shape(c, [(-190, 120), (-160, -20), (-90, -90), (90, -90), (160, -20), (190, 120)], g(0.13), 11); shape(c, [(-96, -84), (-104, -128), (-70, -132), (-60, -96), (60, -96), (70, -132), (104, -128), (96, -84)], g(0.20), 8, smooth=False)
    c.arc(0, 22, 74, 0, 7); c.set_source_rgb(*g(0.92)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(8); c.stroke(); c.arc(0, 22, 27, 0, 7); c.set_source_rgb(*g(0.4)); c.fill()
    for k in range(10):
        a = -0.3 + k * 0.55; c.arc(math.cos(a) * 52, 22 + math.sin(a) * 52, 10, 0, 7); c.set_source_rgb(*g(0.08)); c.fill()
    c.translate(40 * off, -150 * off); c.rotate(-0.35 * off); shape(c, [(-220, -110), (-210, -176), (-150, -196), (150, -196), (210, -176), (220, -110), (150, -104), (130, -146), (-130, -146), (-150, -104)], g(0.16), 10); brush(c, [(-150, -178), (0, -184), (150, -178)], 9, g(0.7), taper=0.3); c.restore()


# ------------------------------------------------------------------ 12/31, afternoon: the outback, Scotland Yard, Valparaiso, the Bronx, Milan
def fence(c, x0, y0, x1, y1, n=11, h0=30, h1=300, v=0.55):
    """A wire fence that runs away from us, from (x1, y1) near to (x0, y0) far."""
    P = []
    for k in range(n):
        q = (k / (n - 1)) ** 2.1; x, y, h = x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, h0 + (h1 - h0) * q; P.append((x, y, h)); w = 3 + 17 * q
        shape(c, [(x - w, y), (x - w * 0.8, y - h), (x + w * 0.8, y - h * 1.02), (x + w, y)], g(v), 3 + 5 * q, smooth=False, salt=k)
    for a, b in zip(P, P[1:]):
        for m in range(5):
            f = 0.14 + 0.18 * m; q = (a[2] - h0) / (h1 - h0); brush(c, [(a[0], a[1] - a[2] * f), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - (a[2] + b[2]) / 2 * f + 2), (b[0], b[1] - b[2] * f)], 2 + 4 * q, g(v * 1.2), taper=0.02)


def mulga(c, x, y, s, seed=1, v=0.10):
    """A thin dry tree with flat clouds of leaves."""
    r = random.Random(seed); c.save(); c.translate(x, y); c.scale(s, s)
    for k in range(5):
        a = -1.57 + (k - 2) * 0.30; L = r.uniform(260, 380); X1, Y1 = math.cos(a) * L, math.sin(a) * L; brush(c, [(0, 0), (X1 * 0.35, Y1 * 0.55), (X1, Y1)], 20, g(v), taper=0.3, salt=k)
        for m in range(3):
            px, py = X1 + r.uniform(-50, 50), Y1 + r.uniform(-30, 40); w = r.uniform(60, 110); shape(c, [(px - w, py), (px - w * 0.5, py - 34), (px, py - 44), (px + w * 0.6, py - 30), (px + w, py + 2), (px + w * 0.3, py + 18), (px - w * 0.5, py + 16)], g(v * r.uniform(0.9, 2.1)), 5, salt=k * 5 + m)
    c.restore()


def outback(c, wire=True):
    """Flat dry land at night, full of stars, and one endless fence."""
    PL.sky(c, 0.01, 0.42, 960, moon=(250, 300, 44), seed=101, clouds=4); r = random.Random(8)
    for k in range(120):
        x, y = r.uniform(0, W), r.uniform(0, 860) ** 0.99; c.arc(x, y, r.choice((2, 2.6, 3.6, 5)), 0, 7); c.set_source_rgb(*g(r.uniform(0.6, 1))); c.fill()
    shape(c, [(-80, 950), (200, 938), (520, 946), (860, 934), (1160, 948), (1160, H + 60), (-80, H + 60)], g(0.34), 8)
    for x, y, s, k in ((110, 985, 0.62, 1), (930, 970, 0.50, 2), (420, 958, 0.26, 3), (610, 955, 0.20, 4), (1010, 1090, 0.95, 6)):
        mulga(c, x, y, s, k)
    for k in range(110):
        x, y = r.uniform(-20, W), r.uniform(975, 1890); q = (y - 860) / 900
        if k % 3:
            brush(c, [(x, y), (x + 40 * q, y - 6 * q), (x + 110 * q, y)], 8 * q, g(r.choice((0.14, 0.56))), salt=k)
        else:
            for m in range(4):
                brush(c, [(x, y), (x + (m - 1.5) * 12 * q, y - 26 * q), (x + (m - 1.5) * 30 * q, y - 56 * q)], 5 * q + 1, g(0.12), salt=m + k)
    if wire:
        fence(c, 600, 948, -60, 1560)


def tin_hut(c):
    """Inside a hut of wood and corrugated iron: a lamp hook, a shelf, an open door with stars."""
    b = PL.Box(540, 780, 820, 760, 1100, 1.8); b.shell(c, 0.22, 0.16, 0.20, 0.10, 0.30, 0.6); (x0, y0), (x1, y1) = b.p(-1, -1, b.Z), b.p(1, 1, b.Z); n = 26
    for k in range(n):
        xa, xb = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n; fill(c, [(xa, y0), (xb, y0), (xb, y1), (xa, y1)], (0.20, 0.44, 0.30)[k % 3], 0.8)
    for y in (y0 + 210, y0 + 520):
        shape(c, [(x0, y), (x1, y - 3), (x1, y + 34), (x0, y + 36)], g(0.16), 7, smooth=False)
    shape(c, [(690, y1), (690, y0 + 150), (880, y0 + 150), (880, y1)], g(0.03), 9, smooth=False); r = random.Random(4)
    for k in range(16):
        c.arc(r.uniform(704, 866), r.uniform(y0 + 170, y0 + 560), r.choice((2, 3, 4)), 0, 7); c.set_source_rgb(*g(0.95)); c.fill()
    fill(c, [(694, y0 + 620), (876, y0 + 610), (876, y1), (694, y1)], 0.30)
    for k in range(4):
        shape(c, [(250 + k * 62, y0 + 206), (246 + k * 62, y0 + 130), (292 + k * 62, y0 + 130), (288 + k * 62, y0 + 206)], g((0.75, 0.5, 0.9, 0.6)[k]), 6, smooth=False, salt=k)
    b.boards(c, 8); b.edges(c, 7); brush(c, [(520, 0), (524, 120), (520, 230)], 6, g(0.6), taper=0.02)


def typewriter(c, x, y, s, t=0.0, col=None):
    """An old typewriter with a sheet in it."""
    if col:
        light(c, x, y, 560 * s, col, 0.8)
    c.save(); c.translate(x, y); c.scale(s, s); shape(c, [(-190, -140), (190, -140), (184, -470), (-184, -466)], g(0.96), 9, smooth=False)
    for k in range(6):
        L = 300 if k else 180; brush(c, [(-150, -430 + k * 44), (-150 + L / 2, -428 + k * 44), (-150 + L * (0.5 if k == 5 else 1), -430 + k * 44)], 9, g(0.30), taper=0.02)
    shape(c, [(-250, -150), (250, -150), (250, -96), (-250, -96)], g(0.10), 8, smooth=False)
    for sx in (-1, 1):
        shape(c, [(sx * 250, -150), (sx * 286, -146), (sx * 286, -100), (sx * 250, -96)], g(0.55), 7, smooth=False)
    shape(c, [(-220, -96), (220, -96), (280, 150), (-280, 150)], g(0.20), 11, smooth=False); shape(c, [(-150, -80), (150, -80), (170, -20), (-170, -20)], g(0.03), 7, smooth=False)
    for k in range(4):
        for q in range(9):
            hit = (int(t * 6) * 7) % 36 == k * 9 + q; px, py = (q - 4) * (44 + k * 4), 14 + k * 34 + (6 if hit else 0); c.arc(px, py, 16, 0, 7); c.set_source_rgb(*g(0.55 if hit else 0.92)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(5); c.stroke()
    c.restore()


def truck(c, x, y, s, flip=1, v=0.30, who=None):
    """A small open truck from the twenties."""
    c.save(); c.translate(x, y); c.scale(s * flip, s)
    shape(c, [(-430, -30), (-430, -170), (-40, -170), (-40, -30)], g(v * 0.8), 10, smooth=False)
    for k in range(3):
        brush(c, [(-426, -140 + k * 40), (-230, -138 + k * 40), (-44, -140 + k * 40)], 6, g(v * 1.7), taper=0.02)
    shape(c, [(-50, -30), (-50, -330), (150, -330), (170, -170), (170, -30)], g(v), 10, smooth=False); shape(c, [(-20, -180), (-20, -304), (124, -304), (142, -180)], g(0.03), 7, smooth=False)
    if who:
        c.save(); c.rectangle(-20, -304, 160, 124); c.clip(); who(c); c.restore()
    shape(c, [(-80, -330), (180, -330), (200, -362), (-90, -362)], g(0.12), 9, smooth=False); shape(c, [(166, -30), (166, -178), (380, -160), (396, -30)], g(v * 1.2), 10, smooth=False)
    for k in range(5):
        brush(c, [(200 + k * 32, -150), (202 + k * 32, -100), (200 + k * 32, -50)], 6, g(0.06), taper=0.05)
    shape(c, [(380, -170), (414, -170), (418, -24), (384, -24)], g(0.62), 8, smooth=False); shape(c, [(-450, -34), (430, -34), (430, 0), (-450, 0)], g(0.08), 8, smooth=False)
    c.arc(424, -128, 26, 0, 7); c.set_source_rgb(*g(1.0)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(8); c.stroke()
    for wx in (-300, 280):
        shape(c, [(wx - 130, -10), (wx - 90, -100), (wx, -128), (wx + 90, -100), (wx + 130, -10), (wx + 100, -10), (wx, -90), (wx - 100, -10)], g(0.07), 7)
        c.arc(wx, 20, 92, 0, 7); c.set_source_rgb(*g(0.05)); c.fill(); c.arc(wx, 20, 62, 0, 7); c.set_source_rgb(*g(0.55)); c.fill()
        for k in range(8):
            a = k * 0.7854 + 0.2; brush(c, [(wx, 20), (wx + math.cos(a) * 32, 20 + math.sin(a) * 32), (wx + math.cos(a) * 62, 20 + math.sin(a) * 62)], 9, g(0.05), taper=0.05)
        c.arc(wx, 20, 15, 0, 7); c.set_source_rgb(*g(0.9)); c.fill()
    c.restore(); light(c, x + 560 * s * flip, y - 110 * s, 420 * s, (1, 0.98, 0.9), 0.6)


def campfire(c, x, y, s, t=0.0, col=None, lit=1.0, glow=0.9):
    """A ring of stones, logs, and fire; lit 0 = only ash."""
    if lit > 0:
        light(c, x, y - 160 * s, 900 * s * lit, col or (1, 0.95, 0.85), glow)
    c.save(); c.translate(x, y); c.scale(1, 0.34); c.arc(0, 0, 230 * s, 0, 7); c.restore(); c.set_source_rgb(*g(0.07 if lit > 0 else 0.55)); c.fill(); r = random.Random(5)
    for k in range(60 if lit < 0.5 else 0):
        a, q = r.uniform(0, 6.283), r.random() ** 0.5; px, py = x + math.cos(a) * 210 * q * s, y + math.sin(a) * 70 * q * s; z = r.uniform(6, 20) * s; shape(c, [(px - z, py), (px, py - z * 0.6), (px + z, py), (px, py + z * 0.5)], g(r.choice((0.10, 0.78, 0.35))), 3, smooth=False, salt=k)
    for a, q in ((-0.5, 0.18), (0.4, 0.10), (2.6, 0.24)):
        brush(c, [(x - math.cos(a) * 190 * s, y - math.sin(a) * 60 * s), (x, y - 16 * s), (x + math.cos(a) * 190 * s, y + math.sin(a) * 60 * s - 24 * s)], 46 * s, g(q), taper=0.05)
    if lit > 0:
        S.fire(c, x, y, 330 * s, 470 * s * lit, t, col or (1, 0.9, 0.7), 8, 3)
    for k in range(13):
        a = k * 6.283 / 13; px, py = x + math.cos(a) * 252 * s, y + math.sin(a) * 88 * s; z = (34 + 12 * (k % 3)) * s
        if math.sin(a) > -0.2 or lit <= 0:
            shape(c, [(px + math.cos(b) * z, py + math.sin(b) * z * 0.7) for b in (0, 1.1, 2.2, 3.2, 4.2, 5.3)], g(0.30 + 0.14 * (k % 2)), 7, salt=k)


def band(c, x, y, s, col=None, seam=0.0, tilt=0.35):
    """A plain wedding ring, seen from above; seam 0..1 = the mended place shows."""
    if col:
        light(c, x, y, 620 * s, col, 0.9)
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s, s * 0.80)
    for r0, lw, v in ((250, 100, 0.0), (250, 82, 0.90), (270, 16, 1.0), (222, 12, 0.45)):
        c.arc(0, 0, r0, 0, 7); c.set_source_rgb(*(g(v) if v else I.INK)); c.set_line_width(lw); c.stroke()
    for k in range(16):
        a = 2.2 + k * 0.09; brush(c, [(math.cos(a) * 216, math.sin(a) * 216), (math.cos(a) * 250, math.sin(a) * 250), (math.cos(a) * 284, math.sin(a) * 284)], 5, g(0.35), taper=0.2, salt=k)
    if seam > 0:
        c.push_group(); c.arc(0, 0, 250, -0.52, -0.22); c.set_source_rgb(*(col or g(0.4))); c.set_line_width(84); c.stroke()
        for a in (-0.52, -0.22):
            c.move_to(math.cos(a) * 208, math.sin(a) * 208); c.line_to(math.cos(a) * 292, math.sin(a) * 292); c.set_source_rgb(*I.INK); c.set_line_width(8); c.stroke()
        c.pop_group_to_source(); c.paint_with_alpha(seam)
    c.restore()


def novel(c, x, y, s, lines, tilt=-0.05, col=None, by=""):
    """A book, standing up, invented cover: a fence and a moon."""
    if col:
        light(c, x, y, 760 * s, col, 0.85)
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s, s); shape(c, [(250, -400), (306, -372), (306, 430), (250, 410)], g(0.90), 8, smooth=False)
    for k in range(5):
        brush(c, [(260 + k * 9, -388 + k * 4), (261 + k * 9, 0), (260 + k * 9, 408 + k * 4)], 3, g(0.4), taper=0.02)
    shape(c, [(-270, -410), (256, -410), (256, 412), (-270, 412)], g(0.17), 11, smooth=False); shape(c, [(-244, -384), (230, -384), (230, 386), (-244, 386)], None, 5, smooth=False, ink=g(0.7))
    for k, l in enumerate(lines):
        z = min(104, 104 * 430 / max(1.0, K.text_width(c, l, 104, "Anton", False))); K.text(c, l, -8, -256 + k * 112, z, col or WHITE, "Anton", bold=False)
    c.arc(110, 60, 52, 0, 7); c.set_source_rgb(*g(0.92)); c.fill(); shape(c, [(-242, 210), (-80, 196), (110, 206), (228, 198), (228, 384), (-242, 384)], g(0.40), 6, smooth=False); fence(c, 130, 204, -206, 350, 8, 12, 120, 0.95)
    if by:
        K.text(c, by, -8, 366, 40, g(0.05), "Courier Prime", bold=True)
    c.restore()


def scaffold(c, tower=True):
    """A big building that is not finished: brick, poles, planks; the clock tower behind it."""
    PL.sky(c, 0.03, 0.34, 1000, moon=(200, 330, 46), seed=104, clouds=26)
    if tower:
        shape(c, [(800, 1100), (800, 430), (786, 420), (786, 250), (806, 236), (852, 90), (898, 236), (918, 250), (918, 420), (904, 430), (904, 1100)], g(0.13), 7, smooth=False); blob(c, 852, 330, 120, 0.95, 0.5); c.arc(852, 330, 48, 0, 7); c.set_source_rgb(*g(0.96)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(7); c.stroke()
        brush(c, [(852, 330), (852, 308), (852, 292)], 6, g(0.05), taper=0.05); brush(c, [(852, 330), (866, 338), (880, 344)], 6, g(0.05), taper=0.05)
        for k in range(6):
            brush(c, [(826 + k * 10, 440), (826 + k * 10, 700), (826 + k * 10, 1080)], 3, g(0.30), taper=0.02)
    top = [(-60, 1330), (-60, 620), (90, 620), (90, 560), (230, 560), (230, 700), (330, 700), (330, 640), (470, 640), (470, 820), (600, 820), (600, 760), (720, 760), (720, 980), (1140, 980), (1140, 1330)]
    shape(c, top, g(0.24), 10, smooth=False); r = random.Random(4); c.save(); I.trace(c, top); c.clip()
    for q in range(26):
        for k in range(18):
            xx, yy = -60 + k * 70 + 35 * (q % 2), 560 + q * 31; c.rectangle(xx + 2, yy + 2, 66, 27); c.set_source_rgb(*g(0.26 + r.uniform(-0.07, 0.08))); c.fill()
    c.restore()
    for x, y in ((40, 900), (290, 900), (520, 960), (40, 1130), (290, 1130), (640, 1120), (930, 1130)):
        shape(c, [(x, y + 130), (x, y), (x + 50, y - 40), (x + 100, y), (x + 100, y + 130)], g(0.02), 8)
    for x in (-10, 190, 410, 640, 860, 1060):                 # poles
        shape(c, [(x - 9, 1360), (x - 8, 470 + 0.16 * x), (x + 8, 470 + 0.16 * x), (x + 9, 1360)], g(0.62), 6, smooth=False, salt=x)
    for y in (680, 860, 1050, 1230):
        shape(c, [(-60, y), (540, y + 6), (1140, y + (90 if y < 800 else 10)), (1140, y + 24 + (90 if y < 800 else 10)), (540, y + 30), (-60, y + 24)], g(0.50), 6, smooth=False, salt=y)
    brush(c, [(190, 1230), (320, 1050), (410, 860)], 14, g(0.55), taper=0.03); brush(c, [(860, 1230), (760, 1130), (640, 1050)], 14, g(0.55), taper=0.03)
    shape(c, [(-80, 1340), (1160, 1330), (1160, H + 60), (-80, H + 60)], g(0.17), 9, smooth=False)
    for k in range(60):
        x, y = r.uniform(-20, W), r.uniform(1380, 1880); q = r.uniform(12, 34); shape(c, [(x, y), (x + q * 1.7, y - 4), (x + q * 1.8, y + q * 0.7), (x + 2, y + q * 0.8)], g(r.choice((0.08, 0.34, 0.46))), 5, smooth=False, salt=k)


def vault(c, dark=False):
    """A brick cellar with arches; the last one is black."""
    grad(c, 0, 0, 0, H, 0.05, 0.10); r = random.Random(3)
    for m, (w, h, cy, v) in enumerate(((620, 760, 860, 0.24), (440, 590, 850, 0.18), (290, 430, 840, 0.12))):
        out = [(-90, -90), (W + 90, -90), (W + 90, 1430 - 60 * m), (-90, 1430 - 60 * m)] if m == 0 else [(540 - w * 1.42, cy - h * 1.3), (540 + w * 1.42, cy - h * 1.3), (540 + w * 1.42, 1430 - 60 * m), (540 - w * 1.42, 1430 - 60 * m)]
        a = [(540 - w * 0.72, 1430 - 60 * m)] + [(540 + math.cos(math.pi * (1 + k / 14)) * w * 0.72, cy - h * 0.18 + math.sin(math.pi * (1 + k / 14)) * h * 0.72) for k in range(15)] + [(540 + w * 0.72, 1430 - 60 * m)]
        c.save(); I.trace(c, out); c.clip(); fill(c, out, v * (0.5 if dark else 1))
        for q in range(30):
            for k in range(-1, 12):
                x, y = k * 108 + 54 * (q % 2), q * 50 - 20; c.rectangle(x + 3, y + 3, 102, 44); c.set_source_rgb(*g((v + r.uniform(-0.05, 0.06)) * (0.5 if dark else 1))); c.fill()
        c.restore()
        for k in range(17):                                   # the ring of the arch
            b0, b1 = math.pi * (1 + k / 17), math.pi * (1 + (k + 1) / 17); f = lambda b, q: (540 + math.cos(b) * w * 0.72 * q, cy - h * 0.18 + math.sin(b) * h * 0.72 * q); shape(c, [f(b0, 1), f(b1, 1), f(b1, 1.16), f(b0, 1.16)], g(v * (1.0 if dark else 1.9) * (0.9 + 0.2 * (k % 2))), 6, smooth=False, salt=k)
        shape(c, a, g(0.05 if m < 2 else 0.0), 10, smooth=False)
    grad(c, 0, 1300, 0, H, 0.12 if dark else 0.24, 0.05, [(130, 1315), (950, 1315), (1200, H + 60), (-120, H + 60)])
    for k in range(50):
        x, y = r.uniform(0, W), r.uniform(1400, 1890); q = (y - 1200) / 700; shape(c, [(x, y), (x + 40 * q, y - 8 * q), (x + 70 * q, y + 6 * q), (x + 30 * q, y + 18 * q)], g(r.choice((0.05, 0.30))), 4, smooth=False, salt=k)


def match(c, x, y, s, t=0.0, tone=0.86, a=-0.35, held=True):
    """A hand with a burning match."""
    light(c, x, y, 620 * s, (1, 0.96, 0.84), 0.95); c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s)
    shape(c, [(-6, 0), (6, 0), (7, 190), (-7, 190)], g(0.88), 5, smooth=False); w = 6 * math.sin(t * 11)
    shape(c, [(-26, -14), (-24 + w, -64), (w * 1.6, -130), (24 + w, -64), (26, -14), (0, 10)], (1, 0.97, 0.88), 5); shape(c, [(-9, -6), (w * 0.5, -44), (9, -6), (0, 8)], g(0.55), 0)
    if held:                                                  # somebody whose arms are in the picture holds it himself: held=False
        I.hand(c, 4, 176, 0.25, tone, 1.7, 1, 0.1, 6)
    c.restore()


def bundle(c, x, y, s, u=0.0, col=None):
    """Something wrapped in dark cloth and tied with string. u = the strings are cut and fall away; what is inside stays dark."""
    if col:
        light(c, x, y - 90 * s, 560 * s, col, 0.8)
    c.save(); c.translate(x, y); c.scale(s, s); r = random.Random(3)
    shape(c, [(-290, 0), (-316, -110), (-270, -220), (-150, -276), (20, -290), (180, -262), (286, -190), (312, -80), (280, 6), (0, 24)], g(0.20), 12)
    for k in range(12):
        q = -240 + k * 44; brush(c, [(q, -236 + 14 * abs(k - 6)), (q + r.uniform(-40, 40), -120), (q + r.uniform(-30, 30), -6)], 7, g(r.choice((0.08, 0.42, 0.36))), salt=k)
    shape(c, [(-316, -60), (-372, -30), (-344, 16), (-282, 6)], g(0.26), 9, smooth=False); shape(c, [(290, -150), (356, -170), (346, -110), (306, -90)], g(0.26), 9, smooth=False)
    for k, (a, b, m) in enumerate((((-190, -262), (-176, 14), (-206, -120)), ((20, -290), (34, 22), (4, -130)), ((206, -252), (196, 14), (226, -120)), ((-314, -120), (308, -110), (0, -146)))):
        if u <= 0.12 * k:
            brush(c, [a, m, b], 13, g(0.90), taper=0.03, salt=k)
        else:
            q = min(1, (u - 0.12 * k) * 2.2); brush(c, [(a[0], a[1] + 240 * q), (m[0] - 30, 10 + 20 * q), (b[0], 26)], 12, g(0.80), taper=0.2, salt=k)
    c.restore()


def yard_house(c):
    """The new police headquarters by the river: stripes of brick and stone, round corner towers."""
    PL.sky(c, 0.03, 0.34, 1000, moon=(860, 250, 46), seed=106, clouds=22); c.save(); c.translate(540, 1120)
    for q in range(17):                                       # the striped walls
        y = -640 + q * 38; shape(c, [(-330, y), (330, y), (330, y + 38), (-330, y + 38)], g(0.62 if q % 3 == 2 else 0.24), 4, smooth=False, salt=q)
    shape(c, [(-350, -640), (350, -640), (250, -840), (-250, -840)], g(0.12), 9, smooth=False)
    for x in (-150, 0, 150):
        shape(c, [(x - 60, -640), (x - 60, -740), (x, -810), (x + 60, -740), (x + 60, -640)], g(0.40), 7, smooth=False, salt=x); shape(c, [(x - 24, -650), (x - 24, -720), (x + 24, -720), (x + 24, -650)], g(0.95), 5, smooth=False, salt=x)
    for x in (-210, 210):
        shape(c, [(x - 40, -830), (x - 40, -980), (x + 40, -980), (x + 40, -830)], g(0.30), 7, smooth=False, salt=x)
    for sx in (-1, 1):
        for q in range(18):
            y = -690 + q * 38; shape(c, [(sx * 310, y), (sx * 450, y), (sx * 450, y + 38), (sx * 310, y + 38)], g(0.70 if q % 3 == 2 else 0.30), 4, smooth=False, salt=q)
        shape(c, [(sx * 296, -690), (sx * 330, -780), (sx * 380, -880), (sx * 430, -780), (sx * 464, -690)], g(0.13), 8); brush(c, [(sx * 380, -880), (sx * 380, -920), (sx * 380, -960)], 8, g(0.6), taper=0.05)
        for q in range(4):
            shape(c, [(sx * 356, -640 + q * 150), (sx * 404, -640 + q * 150), (sx * 404, -560 + q * 150), (sx * 356, -560 + q * 150)], g(0.96 if (q + (sx > 0)) % 2 else 0.03), 6, smooth=False, salt=q)
    for q in range(3):
        for k in range(5):
            x, y = -260 + k * 130, -590 + q * 160; shape(c, [(x - 30, y), (x + 30, y), (x + 30, y + 90), (x - 30, y + 90)], g(0.96 if (k * 3 + q) % 4 else 0.03), 6, smooth=False, salt=k + q)
    shape(c, [(-70, 6), (-70, -110), (0, -160), (70, -110), (70, 6)], g(0.02), 9); c.restore()
    shape(c, [(-80, 1130), (1160, 1120), (1160, H + 60), (-80, H + 60)], g(0.15), 8, smooth=False); r = random.Random(4)
    for x in (110, 970):
        shape(c, [(x - 9, 1330), (x - 7, 960), (x + 7, 960), (x + 9, 1330)], g(0.06), 6, smooth=False); blob(c, x, 930, 120, 0.95, 0.6); c.arc(x, 930, 30, 0, 7); c.set_source_rgb(*WHITE); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(7); c.stroke()
    for k in range(50):
        x, y = r.uniform(-20, W), r.uniform(1180, 1890); q = (y - 1000) / 700; brush(c, [(x, y), (x + 40 * q, y + 3), (x + 90 * q, y)], 7 * q, g(r.choice((0.05, 0.36))), salt=k)


def port_hills(c, on=0.45):
    """A port at the foot of steep hills, houses on top of houses (Valparaiso)."""
    PL.sky(c, 0.03, 0.34, 700, moon=(220, 270, 50), seed=108, clouds=20); r = random.Random(12)
    for m, (y, v) in enumerate(((560, 0.09), (690, 0.13), (840, 0.18), (1000, 0.24))):
        hill = lambda x: y - 120 * math.sin(x * 0.0046 + m * 1.9) - 40 * math.sin(x * 0.013 + m)
        shape(c, [(-80, 1300)] + [(x, hill(x)) for x in range(-80, 1200, 80)] + [(1160, 1300)], g(v), 7)
        for k in range(13 - m):
            x = -30 + k * (1140 / (12 - m)) + r.uniform(-16, 16); w = 46 + 13 * m; h = w * r.uniform(0.7, 1.3); yy = hill(x) + r.uniform(10, 60); t = v + r.uniform(0.10, 0.34)
            shape(c, [(x - w / 2, yy + 30), (x - w / 2, yy - h), (x + w / 2, yy - h), (x + w / 2, yy + 30)], g(t), 5, smooth=False, salt=k + m * 20); shape(c, [(x - w * 0.6, yy - h), (x, yy - h - w * 0.42), (x + w * 0.6, yy - h)], g(t * 0.4), 5, smooth=False, salt=k + m * 20)
            c.rectangle(x - w * 0.24, yy - h * 0.72, w * 0.18, w * 0.26); c.rectangle(x + w * 0.10, yy - h * 0.72, w * 0.18, w * 0.26); c.set_source_rgb(*g(0.96 if r.random() < on else 0.03)); c.fill()
    shape(c, [(-80, 1150), (1160, 1140), (1160, H + 60), (-80, H + 60)], g(0.16), 8, smooth=False)
    for k in range(3):
        S.ship(c, 150 + k * 400, 1230 + 26 * (k % 2), 0.32, 1 if k % 2 else -1, 0.34) if k != 1 else tall_ship(c, 560, 1240, 0.34)
    for k in range(70):
        x, y = r.uniform(-20, W), r.uniform(1270, 1890); q = (y - 1050) / 800; brush(c, [(x, y), (x + 50 * q, y - 6), (x + 130 * q, y)], 8 * q, g(r.choice((0.06, 0.42))), salt=k)


def dentist(c):
    """A dentist's room around 1900: a glass cabinet, a window, a lamp on an arm."""
    b = PL.Box(540, 780, 800, 740, 1110, 1.9); b.shell(c, 0.30, 0.20, 0.24, 0.12, 0.40, 0.6); b.floor(c, 6, check=0.4, step=0.14); (x0, y0), (x1, y1) = b.p(-1, -1, b.Z), b.p(1, 1, b.Z)
    for q in range(5):
        for k in range(14):
            fill(c, [(x0 + (x1 - x0) * k / 14 + 2, y1 - 250 + q * 50 + 2), (x0 + (x1 - x0) * (k + 1) / 14 - 2, y1 - 250 + q * 50 + 2), (x0 + (x1 - x0) * (k + 1) / 14 - 2, y1 - 200 + q * 50 - 2), (x0 + (x1 - x0) * k / 14 + 2, y1 - 200 + q * 50 - 2)], 0.62, 0.7)
    b.edges(c, 7); PL.window(c, 690, 480, 170, 260); shape(c, [(150, 480), (400, 480), (400, 900), (150, 900)], g(0.16), 9, smooth=False)
    for q in range(3):
        y = 600 + q * 130; shape(c, [(160, y), (390, y), (390, y + 10), (160, y + 10)], g(0.7), 4, smooth=False)
        for k in range(5):
            x = 186 + k * 44; shape(c, [(x - 13, y), (x - 13, y - 44 - 12 * (k % 2)), (x + 13, y - 44 - 12 * (k % 2)), (x + 13, y)], g((0.9, 0.5, 0.75, 0.4, 0.95)[(k + q) % 5]), 5, smooth=False, salt=k)
    brush(c, [(560, 0), (620, 200), (520, 380)], 14, g(0.5), taper=0.03); blob(c, 510, 440, 240, 0.9, 0.5); shape(c, [(430, 440), (470, 380), (560, 380), (600, 440)], g(0.7), 8)


def tooth_chair(c, x, y, s, v=0.16):
    """The dentist's chair, empty. (x, y) = its foot."""
    c.save(); c.translate(x, y); c.scale(s, s); shape(c, [(-130, 0), (-110, -34), (110, -34), (130, 0)], g(0.45), 9, smooth=False); shape(c, [(-28, -30), (-22, -210), (22, -210), (28, -30)], g(0.62), 8, smooth=False)
    shape(c, [(-190, -200), (-196, -262), (130, -262), (150, -200)], g(v), 11); shape(c, [(90, -250), (150, -560), (208, -550), (170, -236)], g(v), 11); shape(c, [(140, -580), (150, -690), (232, -676), (216, -566)], g(v * 1.6), 10)
    shape(c, [(-190, -214), (-290, -60), (-256, -36), (-150, -196)], g(v * 0.9), 10, smooth=False); shape(c, [(-330, -60), (-240, -20), (-250, 6), (-346, -30)], g(0.55), 8, smooth=False)
    for q in (-330, -380):
        brush(c, [(-120, q + 30), (10, q), (150, q - 6)], 22, g(0.58), taper=0.06)
    for k in range(4):
        c.arc(-130 + k * 70, -232, 8, 0, 7); c.set_source_rgb(*g(0.7)); c.fill()
    c.restore()


def thanks(c, t=9.0, d=1.0, col=None, words=("GRACIAS", "POR EL FAVOR", "CONCEDIDO")):
    """A grave nobody can see any more under little thank-you plates (the words are on the real ones: "Gracias por el favor concedido")."""
    shape(c, [(120, 1450), (120, 560), (300, 380), (540, 320), (780, 380), (960, 560), (960, 1450)], g(0.12), 12); r = random.Random(7); n = 0
    for q in range(9):
        for k in range(5):
            w, h = 146, 96; x, y = 252 + k * 146 + 18 * ((q % 2) - 0.5), 470 + q * 108
            if q == 0 and k in (0, 4):
                continue
            n += 1; u = ease((t - d * 0.75 * r.random()) / 0.25)
            if u > 0:
                c.save(); c.translate(x, y - 60 * (1 - u)); c.rotate(r.uniform(-0.07, 0.07)); hot = col and n % 6 == 2; v = r.choice((0.95, 0.86, 0.72, 0.58)); shape(c, [(-w / 2 + 5, -h / 2 + 4), (w / 2 - 5, -h / 2 + 4), (w / 2 - 5, h / 2 - 4), (-w / 2 + 5, h / 2 - 4)], tuple(0.35 + 0.65 * z for z in col) if hot else g(v), 6, smooth=False, salt=n)
                for m, l in enumerate(words):
                    z = (31, 17, 17)[min(m, 2)]; K.text(c, l, 0, -10 + m * 22, min(z, z * 122 / max(1.0, K.text_width(c, l, z, "Courier Prime", True))), g(0.05), "Courier Prime", bold=True)
                c.restore()
            else:
                r.uniform(0, 1); r.choice((1, 2, 3, 4))


def picks(c, x, y, s, col=None):
    """A roll of lock picks."""
    if col:
        light(c, x, y, 500 * s, col, 0.8)
    c.save(); c.translate(x, y); c.scale(s, s); shape(c, [(-300, -130), (300, -130), (300, 170), (-300, 170)], g(0.16), 10, smooth=False); shape(c, [(-300, 40), (300, 40), (300, 170), (-300, 170)], g(0.26), 8, smooth=False)
    for k in range(7):
        q = -246 + k * 82; brush(c, [(q, 120), (q + 2, -20), (q, -150)], 15, g(0.92), taper=0.02, salt=k); tip = ((0, -190), (20, -176), (-22, -180), (26, -150), (0, -200), (-26, -156), (18, -190))[k]; brush(c, [(q, -148), (q + tip[0] * 0.4, tip[1] + 14), (q + tip[0], tip[1])], 12, g(0.92), taper=0.1, salt=k)
        brush(c, [(q - 34, 60), (q - 34, 110), (q - 34, 164)], 4, g(0.5), taper=0.02)
    c.restore()


def pocket_watch(c, x, y, s, t=0.0, col=None):
    """A gold watch on a chain."""
    light(c, x, y, 640 * s, col or (1, 1, 1), 0.85); c.save(); c.translate(x, y); c.scale(s, s)
    for k in range(13):
        a = -1.57 + 0.2 * k; px, py = 40 + k * 26, -330 - 90 * math.sin(k * 0.42); c.save(); c.translate(px, py); c.rotate(0.5 * math.sin(k * 0.5) + (1.57 if k % 2 else 0)); c.scale(1, 0.55); c.arc(0, 0, 20, 0, 7); c.restore(); c.set_source_rgb(*(col or g(0.85))); c.set_line_width(8); c.stroke()
    shape(c, [(-26, -240), (-22, -300), (22, -300), (26, -240)], g(0.6), 8, smooth=False); c.arc(0, -318, 34, 0, 7); c.set_source_rgb(*g(0.7)); c.set_line_width(13); c.stroke()
    for q, v in ((254, None), (222, 0.97)):
        c.arc(0, 0, q, 0, 7); c.set_source_rgb(*(tuple(0.25 + 0.75 * z for z in col) if v is None and col else g(v or 0.7))); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(10); c.stroke()
    for k in range(60):
        a = k * math.pi / 30; L = 26 if k % 5 == 0 else 10; brush(c, [(math.cos(a) * 206, math.sin(a) * 206), (math.cos(a) * (206 - L / 2), math.sin(a) * (206 - L / 2)), (math.cos(a) * (206 - L), math.sin(a) * (206 - L))], 9 if k % 5 == 0 else 4, g(0.05), taper=0.05)
    for a, L, w in ((-2.2, 104, 16), (0.5, 156, 11)):
        brush(c, [(0, 0), (math.cos(a) * L / 2, math.sin(a) * L / 2), (math.cos(a) * L, math.sin(a) * L)], w, g(0.05), taper=0.3)
    a = -1.57 + math.floor(t * 4) * 0.105; brush(c, [(0, 0), (math.cos(a) * 90, math.sin(a) * 90), (math.cos(a) * 184, math.sin(a) * 184)], 5, col or g(0.3), taper=0.05); c.arc(0, 0, 15, 0, 7); c.set_source_rgb(*g(0.05)); c.fill(); c.restore()


def fallen_prison(c):
    """After an earthquake: a prison wall with a hole in it, bent bars, dust."""
    PL.sky(c, 0.05, 0.44, 1000, seed=110, clouds=34); r = random.Random(5)
    for sx in (-1, 1):
        pts = [(540 + sx * 640, 1420), (540 + sx * 640, 420), (540 + sx * 420, 420), (540 + sx * 400, 500), (540 + sx * 330, 520), (540 + sx * 350, 680), (540 + sx * 230, 760), (540 + sx * 270, 960), (540 + sx * 180, 1080), (540 + sx * 240, 1260), (540 + sx * 150, 1420)]
        shape(c, pts, g(0.30), 11, smooth=False, salt=sx); c.save(); I.trace(c, pts); c.clip()
        for q in range(18):
            for k in range(8):
                x, y = 540 + sx * (150 + k * 104 + 52 * (q % 2)), 420 + q * 58; c.rectangle(x - 48, y + 3, 96, 52); c.set_source_rgb(*g(0.32 + r.uniform(-0.09, 0.09))); c.fill()
        c.restore()
        for k in range(2):                                    # barred windows
            x, y = 540 + sx * 490, 560 + k * 330; shape(c, [(x - 62, y), (x + 62, y), (x + 62, y + 150), (x - 62, y + 150)], g(0.02), 9, smooth=False)
            for q in range(4):
                brush(c, [(x - 46 + q * 31, y + 2), (x - 46 + q * 31 + (26 if k else 0) * (q % 2), y + 74), (x - 46 + q * 31, y + 148)], 10, g(0.7), taper=0.03)
        PL.crack(c, 540 + sx * 360, 760, 1.4, 9, r, 9)
    shape(c, [(-80, 1410), (1160, 1400), (1160, H + 60), (-80, H + 60)], g(0.17), 8, smooth=False)
    for k in range(80):                                       # rubble
        x, y = r.gauss(540, 330), r.uniform(1370, 1860); q = r.uniform(18, 60); shape(c, [(x + math.cos(b) * q, y + math.sin(b) * q * 0.62) for b in (0, 1.2, 2.3, 3.6, 5.0)], g(r.uniform(0.12, 0.50)), 6, smooth=False, salt=k)


def cans(c, x, y, s, u=0.0, n=34, seed=6):
    """A pile of tin cans; u = they roll away."""
    r = random.Random(seed); rows = [(9, 0), (8, 1), (6, 2), (5, 3), (3, 4)]
    for m, q in rows:
        for k in range(m):
            px, py = x + (k - (m - 1) / 2) * 108 * s + r.uniform(-12, 12) * s, y - q * 116 * s; a = r.uniform(-0.16, 0.16); go = u * (1.4 - 0.2 * q) * (1 if px > x else -1); px += go * 420 * s * (0.4 + abs(px - x) / (400 * s)); py += (y - py) * min(1, abs(go)); a += go * 5
            c.save(); c.translate(px, py); c.rotate(a); c.scale(s, s); shape(c, [(-46, 0), (-46, -104), (46, -104), (46, 0)], g(0.66), 7, smooth=False, salt=k + q * 9); shape(c, [(-46, -22), (-46, -82), (46, -82), (46, -22)], g(r.choice((0.94, 0.30, 0.5))), 5, smooth=False, salt=k)
            for z in (-104, 0):
                c.save(); c.translate(0, z); c.scale(1, 0.24); c.arc(0, 0, 46, 0, 7); c.restore(); c.set_source_rgb(*g(0.82)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(6); c.stroke()
            c.restore()


def leaves(c, x, y, w, h, n=120, seed=3, v=(0.10, 0.42)):
    r = random.Random(seed)
    for k in range(n):
        px, py, b, q = x + r.uniform(-w, w), y + r.uniform(-h, h), r.uniform(0, 6.3), r.uniform(18, 40)
        shape(c, [(px + math.cos(b) * q, py + math.sin(b) * q * 0.7), (px + math.cos(b + 1.4) * q * 0.45, py + math.sin(b + 1.4) * q * 0.4), (px - math.cos(b) * q, py - math.sin(b) * q * 0.7), (px + math.cos(b - 1.4) * q * 0.45, py + math.sin(b - 1.4) * q * 0.4)], g(r.uniform(*v)), 4, salt=k)


def courtyard(c, lit=(4,)):
    """An old house in Milan: open galleries with iron railings around a courtyard."""
    grad(c, 0, 0, 0, H, 0.10, 0.16); shape(c, [(60, -80), (1020, -80), (1020, 1330), (60, 1330)], g(0.38), 9, smooth=False); r = random.Random(6); n = 0
    for k in range(26):
        blob(c, r.uniform(80, 1000), r.uniform(0, 1300), r.uniform(30, 120), r.choice((0.12, 0.6)), 0.25)
    for q in range(3):
        y = 330 + q * 350
        for k in range(4):
            x = 170 + k * 245; on = n in lit; n += 1
            shape(c, [(x - 62, y), (x - 62, y - 250), (x + 62, y - 250), (x + 62, y)], g(0.96 if on else 0.09), 9, smooth=False, salt=n)
            if not on:
                brush(c, [(x, y - 244), (x + 1, y - 120), (x, y - 4)], 6, g(0.32), taper=0.03); shape(c, [(x - 44, y - 226), (x - 10, y - 226), (x - 10, y - 130), (x - 44, y - 130)], g(0.20), 5, smooth=False); shape(c, [(x + 10, y - 226), (x + 44, y - 226), (x + 44, y - 130), (x + 10, y - 130)], g(0.20), 5, smooth=False)
        if q < 2:                                             # the gallery and its railing
            shape(c, [(30, y), (1050, y), (1050, y + 30), (30, y + 30)], g(0.60), 8, smooth=False)
            for k in range(35):
                brush(c, [(40 + k * 30, y - 104), (41 + k * 30, y - 50), (40 + k * 30, y)], 6, g(0.05), taper=0.02)
            brush(c, [(30, y - 106), (540, y - 104), (1050, y - 106)], 12, g(0.05), taper=0.01)
            for k in range(4):
                shape(c, [(60 + k * 310, y + 30), (110 + k * 310, y + 30), (60 + k * 310, y + 84)], g(0.24), 6, smooth=False)
    for sx, x in ((-1, 60), (1, 1020)):
        grad(c, x, 0, x + sx * 140, 0, 0.18, 0.05, [(x, -80), (x + sx * 160, -80), (x + sx * 160, 1500), (x, 1330)])
    shape(c, [(60, 1330), (1020, 1330), (1240, H + 60), (-160, H + 60)], g(0.20), 8, smooth=False)
    for q in range(8):
        for k in range(9):
            y = 1350 + (q / 8) ** 1.5 * 560; z = 0.6 + q * 0.14; c.save(); c.translate(540 + (k - 4 + 0.5 * (q % 2)) * 150 * z, y); c.scale(1, 0.42); c.arc(0, 0, 60 * z, 0, 7); c.restore(); c.set_source_rgb(*g(0.24 + r.uniform(-0.07, 0.10))); c.fill_preserve(); c.set_source_rgb(*g(0.05)); c.set_line_width(6); c.stroke()


def slit(c, lamp=True):
    """The narrowest lane in the city: two walls, a bend, one lantern."""
    grad(c, 0, 0, 0, H, 0.03, 0.12); fill(c, [(400, -80), (690, -80), (640, 1240), (440, 1240)], 0.30); r = random.Random(8)
    for q in range(9):                                        # the wall at the bend
        shape(c, [(430, 280 + q * 110), (660, 280 + q * 110), (660, 384 + q * 110), (430, 384 + q * 110)], g(0.26 + 0.05 * (q % 2)), 4, smooth=False, salt=q)
    shape(c, [(500, 1240), (500, 960), (545, 900), (590, 960), (590, 1240)], g(0.02), 8); shape(c, [(505, 620), (585, 620), (585, 740), (505, 740)], g(0.94), 7, smooth=False)
    fill(c, [(400, -80), (690, -80), (640, 250), (450, 250)], 0.06)
    for sx, wall in ((-1, [(-80, -80), (420, -80), (452, 1240), (-80, H + 80)]), (1, [(1160, -80), (680, -80), (636, 1240), (1160, H + 80)])):
        shape(c, wall, g(0.20 if sx < 0 else 0.15), 10, smooth=False); c.save(); I.trace(c, wall); c.clip()
        for k in range(16):                                   # stones, running to the bend
            yy = -60 + k * 130; brush(c, [(540 + sx * 640, yy + (yy - 760) * 0.5), (540 + sx * 340, yy + (yy - 760) * 0.12), (540 + sx * 90, yy * 0.8 + 150)], 7, g(0.05), taper=0.05)
        for k in range(34):
            x, y = 540 + sx * r.uniform(110, 560), r.uniform(0, 1700); brush(c, [(x, y), (x + 3, y + 46), (x, y + 96)], 6, g(0.06), taper=0.05, salt=k); blob(c, x, y, r.uniform(20, 90), r.choice((0.0, 0.45)), 0.25)
        for x, y, w, h in ((250, 420, 100, 210), (250, 960, 100, 190)):
            X0 = 540 + sx * x; shape(c, [(X0 - w / 2, y), (X0 + w / 2, y + sx * -14), (X0 + w / 2, y + h + sx * 12), (X0 - w / 2, y + h)], g(0.03), 9, smooth=False, salt=y)
            for q in range(4):
                brush(c, [(X0 - w / 2 + 14 + q * 24, y), (X0 - w / 2 + 14 + q * 24, y + h / 2), (X0 - w / 2 + 14 + q * 24, y + h)], 8, g(0.5), taper=0.03)
        c.restore()
    shape(c, [(452, 1240), (636, 1240), (1000, H + 80), (60, H + 80)], g(0.26), 9, smooth=False)
    for q in range(9):
        y = 1255 + (q / 9) ** 1.6 * 660; z = 0.4 + q * 0.16
        for k in range(5):
            c.save(); c.translate(542 + (k - 2 + 0.5 * (q % 2)) * 96 * z, y); c.scale(1, 0.42); c.arc(0, 0, 40 * z, 0, 7); c.restore(); c.set_source_rgb(*g(0.30 + r.uniform(-0.08, 0.10))); c.fill_preserve(); c.set_source_rgb(*g(0.05)); c.set_line_width(5); c.stroke()
    if lamp:
        brush(c, [(430, 470), (480, 440), (500, 470)], 13, g(0.05), taper=0.05); M.lantern(c, 502, 540, 0.62)


def brickwork(c, x, y, w, h, u=1.0, seed=3, hole=0.0, v=0.40, bw=124, bh=62):
    """A brick wall. u = how much of it is built (from the bottom), hole 0..1 = somebody opens it in the middle."""
    r = random.Random(seed); rows = int(h / bh); cols = int(w / bw) + 1; m = 0; tot = rows * cols
    for q in range(rows):
        for k in range(cols):
            m += 1; x0 = x - w / 2 + k * bw - (bw / 2) * (q % 2); y0 = y - (q + 1) * bh; a, b, vv = max(x0, x - w / 2), min(x0 + bw, x + w / 2), v + r.uniform(-0.10, 0.12); d = math.hypot((x0 + bw / 2 - x) / (w * 0.40), (y0 + bh / 2 - (y - h * 0.52)) / (h * 0.42)) + r.uniform(-0.12, 0.12)
            if m > tot * u or b - a < 12 or d < hole * 1.05:
                continue
            shape(c, [(a + 3, y0 + 3), (b - 3, y0 + 3), (b - 3, y0 + bh - 3), (a + 3, y0 + bh - 3)], g(vv), 6, smooth=False, salt=m)


def hod(c, x, y, s, n=7):
    """A bucket of bricks and sand."""
    c.save(); c.translate(x, y); c.scale(s, s)
    for k in range(n):
        c.save(); c.translate(-92 + (k % 4) * 60, -196 - 34 * (k // 4) - 8 * (k % 2)); c.rotate((-0.3, 0.12, -0.1, 0.34)[k % 4]); shape(c, [(-46, -30), (46, -30), (46, 26), (-46, 26)], g(0.40 + 0.09 * (k % 3)), 7, smooth=False, salt=k); c.restore()
    shape(c, [(-120, 0), (-152, -190), (152, -190), (120, 0)], g(0.62), 10, smooth=False)
    for q in (-150, -50):
        brush(c, [(-140 - q * 0.12, q), (0, q + 14), (140 + q * 0.12, q)], 10, g(0.22), taper=0.02)
    brush(c, [(-150, -190), (0, -390), (150, -190)], 11, g(0.75), taper=0.03); c.restore()


def deed(c, x, y, s, seal=None, u=1.0, title="PROCURA", tilt=-0.03, fake=0.0):
    """A stamped paper that gives somebody power over everything ("procura", power of attorney). fake 0..1 = a line goes through it."""
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s, s); shape(c, [(-330, -460), (330, -456), (326, 460), (-334, 456)], g(0.92), 10, smooth=False); shape(c, [(-300, -430), (300, -428), (296, 430), (-304, 428)], None, 4, smooth=False); K.text(c, title, 0, -320, 104, g(0.05), "Courier Prime", bold=True); r = random.Random(4)
    for k in range(9):
        q = max(0.0, min(1.0, u * 9 - k)); L = r.uniform(420, 520) * q
        if q > 0:
            pts = [(-254 + L * m / 30, -240 + k * 50 + 10 * math.sin(m * 1.6 + k) * (1 if m % 6 else 0.2)) for m in range(31)]; c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.set_source_rgb(*g(0.14)); c.set_line_width(6); c.stroke()
    autograph(c, -250, 330, 300, 5, u, None, 10); c.save(); c.translate(190, 310); n = 14
    if seal:
        light(c, 0, 0, 220, seal, 0.7)
    shape(c, [(math.cos(k * 6.283 / n) * (82 + 12 * (k % 2)), math.sin(k * 6.283 / n) * (82 + 12 * (k % 2))) for k in range(n)], seal or g(0.22), 8); c.arc(0, 0, 54, 0, 7); c.set_source_rgb(*g(0.08)); c.set_line_width(6); c.stroke(); brush(c, [(-24, 26), (0, -30), (24, 26)], 8, g(0.08), taper=0.1); c.restore()
    if fake > 0:
        L = 760 * fake; brush(c, [(-380, 250), (-380 + L / 2, 250 - L * 0.28), (-380 + L, 250 - L * 0.56)], 30, seal or g(0.05), taper=0.12)
    c.restore()


def file_box(c, x, y, s, title="", year="", col=None, u=1.0, draw=None):
    """An old case file on a table; it opens (u) on whatever draw(c) puts there."""
    c.save(); c.translate(x, y); c.rotate(0.02); c.scale(s, s); shape(c, [(-360, -270), (-360, 290), (360, 290), (360, -270)], g(0.42), 11, smooth=False); shape(c, [(-330, -250), (330, -254), (334, 270), (-332, 272)], g(0.94), 8, smooth=False)
    if draw:
        draw(c)
    k = 1 - 2 * u                                             # the cover swings over to the left
    shape(c, [(-360, -270), (-360 + 720 * k, -300 - 40 * (1 - abs(k))), (-360 + 720 * k, 262 - 40 * (1 - abs(k))), (-360, 290)], g(0.50 if k > 0 else 0.34), 10, smooth=False)
    if k > 0.3 and title:
        K.text(c, title, -360 + 360 * k, -30, 84 * k, g(0.05), "Courier Prime", bold=True); K.text(c, year, -360 + 360 * k, 80, 104 * k, col or g(0.05), "Anton", bold=False)
    c.restore()


# ------------------------------------------------------------------ 1/1/2027: Krakow 1955, a port in Washington 1909, Bogota 1947, China 116 BC, the Banat 1928
def ring(c, x, y, r, v, lw=7, out=True):
    """A filled disc with an outline."""
    c.arc(x, y, r, 0, 7); c.set_source_rgb(*(v if isinstance(v, tuple) else g(v))); c.fill_preserve() if out else c.fill()
    if out:
        c.set_source_rgb(*I.INK); c.set_line_width(lw); c.stroke()


def oval(c, x, y, rx, ry, v, lw=7):
    c.save(); c.translate(x, y); c.scale(1, ry / rx); c.arc(0, 0, rx, 0, 7); c.restore(); c.set_source_rgb(*(v if isinstance(v, tuple) else g(v))); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(lw); c.stroke()


def rect(c, x0, y0, x1, y1, v, lw=7, salt=0):
    shape(c, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], v if isinstance(v, tuple) else g(v), lw, smooth=False, salt=salt)


def cobbles(c, y0, seed=3, v=0.24):
    r = random.Random(seed); y, k = y0, 0
    while y < H + 60:
        h = 16 + (y - y0) * 0.075; w = h * 2.3; x = -60 - (k % 2) * w / 2
        while x < W + 60:
            oval(c, x + w / 2, y + h / 2, w * 0.47, h * 0.45, v + r.uniform(-0.07, 0.07), 3); x += w
        y += h; k += 1


def krakow(c):
    """A big market square at night: a church with two towers that don't match, a long hall with arches."""
    PL.sky(c, 0.02, 0.24, 1000, moon=(880, 210, 46), seed=31, clouds=20)
    for x, w, y, kind in ((250, 128, 330, 1), (480, 120, 470, 0)):                      # the higher tower has a crown of little spires
        rect(c, x - w / 2, y, x + w / 2, 1120, 0.15, 9, x)
        for q in range(4):
            shape(c, [(x - 20, y + 130 + q * 150), (x - 20, y + 70 + q * 150), (x, y + 44 + q * 150), (x + 20, y + 70 + q * 150), (x + 20, y + 130 + q * 150)], g(0.92 if (q + kind) % 3 == 0 else 0.03), 5, smooth=False, salt=q)
        if kind:
            shape(c, [(x - 64, y), (x - 20, y - 90), (x, y - 220), (x + 20, y - 90), (x + 64, y)], g(0.10), 7, smooth=False)
            for dx in (-58, -32, 32, 58):
                shape(c, [(x + dx - 11, y), (x + dx, y - 104), (x + dx + 11, y)], g(0.12), 5, smooth=False)
        else:
            shape(c, [(x - 62, y), (x - 50, y - 46), (x, y - 92), (x + 50, y - 46), (x + 62, y)], g(0.12), 7); shape(c, [(x - 12, y - 86), (x, y - 160), (x + 12, y - 86)], g(0.10), 5, smooth=False)
    shape(c, [(296, 1120), (296, 720), (366, 610), (436, 720), (436, 1120)], g(0.11), 8, smooth=False)
    rect(c, 560, 760, 1160, 1130, 0.33, 9); shape(c, [(540, 764), (580, 690), (1180, 690), (1180, 764)], g(0.14), 8, smooth=False)
    for k in range(9):
        shape(c, [(566 + k * 72, 690), (566 + k * 72, 650), (584 + k * 72, 628), (602 + k * 72, 650), (602 + k * 72, 690)], g(0.36), 5, smooth=False, salt=k)
    for k in range(5):
        x = 630 + k * 118; shape(c, [(x - 42, 1130), (x - 42, 960), (x, 900), (x + 42, 960), (x + 42, 1130)], g(0.03 if k != 1 else 0.85), 7, smooth=False, salt=k)
    cobbles(c, 1126)


def sedan(c, x, y, s, v=0.46, flip=1, col=None):
    """A round car from around 1940, from the side, no make. (x, y) = the middle, at the height of the axles."""
    c.save(); c.translate(x, y); c.scale(s * flip, s)
    oval(c, 0, 92, 520, 24, 0.02, 0)
    shape(c, [(-470, 50), (-486, -30), (-440, -130), (-330, -196), (-210, -310), (-60, -350), (90, -330), (196, -190), (330, -172), (440, -120), (478, -30), (470, 50)], g(v), 12)
    shape(c, [(-236, -190), (-176, -284), (-66, -310), (-60, -190)], g(0.06), 8, smooth=False); shape(c, [(-28, -190), (-26, -312), (76, -298), (146, -190)], g(0.06), 8, smooth=False); brush(c, [(-200, -210), (-150, -270), (-120, -286)], 7, g(0.7)); brush(c, [(0, -210), (30, -262), (50, -284)], 7, g(0.7))
    brush(c, [(-430, -120), (0, -164), (420, -116)], 6, g(0.9), taper=0.1); brush(c, [(-44, -184), (-46, -60), (-40, 44)], 6, taper=0.05); brush(c, [(-20, -120), (10, -124), (36, -120)], 11, g(0.95), taper=0.1)
    for q in (-292, 300):
        shape(c, [(q - 142, 46), (q - 128, -60), (q - 60, -122), (q + 50, -124), (q + 126, -62), (q + 142, 46)], g(v * 0.80), 10); ring(c, q, 50, 88, 0.05, 9); ring(c, q, 50, 46, 0.72, 7); ring(c, q, 50, 16, 0.25, 5)
    rect(c, -500, 20, -440, 44, 0.90, 7); rect(c, 440, 20, 500, 44, 0.90, 7); ring(c, 452, -86, 30, col or WHITE, 7); c.restore(); light(c, x + 470 * s * flip, y - 86 * s, 300 * s, col or (1, 1, 0.92), 0.6)


def car_inside(c, t=0.0, road=True):
    """Inside a car at night, seen through the windscreen: two seats, the small back window. People sit at x = 300 (wheel) and 780."""
    grad(c, 0, 0, 0, H, 0.10, 0.20); shape(c, [(-80, 300), (540, 210), (1160, 300), (1160, 1000), (-80, 1000)], g(0.20), 9)
    shape(c, [(250, 400), (540, 376), (830, 400), (850, 620), (540, 636), (230, 620)], g(0.06), 13)
    if road:
        c.save(); I.clip(c, [(250, 400), (540, 376), (830, 400), (850, 620), (540, 636), (230, 620)]); shape(c, [(480, 490), (600, 490), (760, 660), (320, 660)], g(0.26), 0, smooth=False)
        for k in range(8):
            q = (k / 8 + t * 0.16) % 1; z = 1 - q; x = 90 + 170 * z; h = 30 + 220 * z * z; shape(c, [(540 - 30 - 300 * z * z - 14, 500 + 90 * z), (540 - 30 - 300 * z * z, 500 - h), (540 - 30 - 300 * z * z + 14, 500 + 90 * z)], g(0.01), 3, smooth=False, salt=k); shape(c, [(540 + 30 + 300 * z * z - 14, 500 + 90 * z), (540 + 30 + 300 * z * z, 500 - h), (540 + 30 + 300 * z * z + 14, 500 + 90 * z)], g(0.01), 3, smooth=False, salt=k)
        ring(c, 640, 430, 15, WHITE, 0, False); c.restore()
    for x in (300, 780):
        shape(c, [(x - 232, 1300), (x - 224, 740), (x - 150, 660), (x + 150, 660), (x + 224, 740), (x + 232, 1300)], g(0.31), 11)
        for k in range(5):
            brush(c, [(x - 130 + k * 65, 690), (x - 134 + k * 67, 900), (x - 130 + k * 65, 1200)], 6, g(0.12), taper=0.05, salt=k)


def dashboard(c, t=0.0, wheel=300):
    """In front of the people of car_inside: the frame of the windscreen, the dashboard, the wheel."""
    shape(c, [(-90, 1210), (540, 1160), (1170, 1210), (1170, 2000), (-90, 2000)], g(0.16), 13); shape(c, [(-90, 1290), (540, 1244), (1170, 1290), (1170, 1322), (540, 1280), (-90, 1322)], g(0.55), 7)
    for k, x in enumerate((470, 606)):
        ring(c, x, 1404, 54, 0.90, 9); brush(c, [(x, 1404), (x + (26, -24)[k], 1372)], 7, taper=0.05)
    gx = 1080 - wheel; rect(c, gx - 110, 1352, gx + 110, 1470, 0.24, 8); ring(c, gx, 1374, 9, 0.8, 4)
    c.save(); c.translate(wheel, 1330); c.rotate(0.05 * math.sin(t * 1.4)); c.scale(1, 0.60)
    for a in (0.3, math.pi - 0.3, math.pi * 1.5):
        brush(c, [(0, 0), (120 * math.cos(a), 120 * math.sin(a)), (236 * math.cos(a), 236 * math.sin(a))], 24, g(0.45), taper=0.02)
    for w, v in ((46, None), (30, 0.08)):
        c.arc(0, 0, 240, 0, 7); c.set_source_rgb(*(I.INK if v is None else g(v))); c.set_line_width(w); c.stroke()
    c.arc(0, 0, 240, 3.5, 5.6); c.set_source_rgb(*g(0.6)); c.set_line_width(7); c.stroke(); ring(c, 0, 0, 50, 0.30, 8); c.restore()
    for sx in (-1, 1):
        shape(c, [(540 + sx * 640, -80), (540 + sx * 520, -80), (540 + sx * 470, 250), (540 + sx * 546, 1230), (540 + sx * 660, 1230)], g(0.09), 11, smooth=False)
    shape(c, [(-60, -80), (1140, -80), (1140, 250), (540, 190), (-60, 250)], g(0.09), 11); rect(c, 452, 214, 628, 290, 0.40, 9); brush(c, [(470, 236), (540, 230), (600, 236)], 6, g(0.85))


def wristwatch(c, x, y, s, a=0.0, t=0.0, v=0.94, col=None, hh=1.2):
    """A man's watch, lying flat."""
    c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s)
    for sy in (-1, 1):
        shape(c, [(-46, sy * 74), (46, sy * 74), (38, sy * 300), (0, sy * 318), (-38, sy * 300)], g(0.15), 8, smooth=False, salt=sy)
        for k in range(3):
            ring(c, 0, sy * (180 + k * 36), 6, 0.02, 0, False)
        brush(c, [(-36, sy * 90), (-32, sy * 190), (-28, sy * 286)], 4, g(0.5), taper=0.05)
    ring(c, 0, 0, 104, 0.70, 10); ring(c, 0, 0, 82, col or g(v), 6); rect(c, 100, -14, 122, 14, 0.7, 5)
    for k in range(12):
        b = k * math.pi / 6; c.move_to(70 * math.cos(b), 70 * math.sin(b)); c.line_to(58 * math.cos(b), 58 * math.sin(b)); c.set_source_rgb(*g(0.1)); c.set_line_width(7 if k % 3 == 0 else 4); c.stroke()
    for L, w, b in ((36, 9, hh), (56, 6, hh * 12), (60, 2.5, math.floor(t * 4) * 0.4)):
        c.move_to(0, 0); c.line_to(L * math.sin(b), -L * math.cos(b)); c.set_source_rgb(*g(0.05)); c.set_line_width(w); c.stroke()
    c.restore()


def xray(c, x, y, s, u=0.0, col=None, tilt=0.0):
    """An X-ray of a head from the side on a light box. u 0..1 = the small thing that does not belong there lights up."""
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s, s); rect(c, -430, -520, 430, 520, 0.92, 13); rect(c, -380, -470, 380, 470, 0.05, 8)
    shape(c, [(-250, 60), (-290, -90), (-262, -260), (-150, -380), (20, -412), (180, -366), (268, -240), (282, -110), (262, -20), (290, 50), (262, 74), (262, 130), (214, 150), (214, 200), (190, 262), (90, 300), (20, 262), (-10, 200), (-80, 170), (-170, 140)], g(0.50), 9)      # the skull
    shape(c, [(-226, 30), (-256, -90), (-232, -236), (-136, -342), (16, -372), (160, -332), (234, -226), (230, -130), (120, -40), (-60, 20)], g(0.34), 0)
    shape(c, [(140, -60), (210, -96), (256, -50), (240, 20), (180, 36), (136, 0)], g(0.06), 7); shape(c, [(244, 40), (268, 62), (250, 100), (222, 84)], g(0.06), 5)
    shape(c, [(-40, 90), (10, 60), (60, 84), (40, 190), (-10, 200)], g(0.20), 5)
    for k in range(6):
        for q in (0, 1):
            rect(c, 96 + k * 21, 146 + q * 36, 114 + k * 21, 178 + q * 36, 0.95, 4, k)
    for k in range(5):
        shape(c, [(-150 - k * 5, 176 + k * 58), (-66 - k * 5, 190 + k * 58), (-70 - k * 5, 234 + k * 58), (-156 - k * 5, 220 + k * 58)], g(0.72), 6, smooth=False, salt=k)
    for k in range(4):
        brush(c, [(-190 + k * 90, -300 - 20 * (k % 2)), (-170 + k * 90, -220), (-196 + k * 90, -150)], 4, g(0.62), salt=k)
    if u > 0:
        X0, Y0 = -196, -66; c.save(); c.translate(X0, Y0); c.rotate(0.35); shape(c, [(-30, -15), (6, -15), (32, 0), (6, 15), (-30, 15)], tuple(0.9 + (q - 0.9) * u for q in (col or WHITE)), 5, smooth=False); c.restore()
    c.restore()
    if u > 0:
        light(c, x - 196 * s, y - 66 * s, 210 * s * u, col or WHITE, 0.95 * u); c.arc(x - 196 * s, y - 66 * s, (190 - 90 * u) * s, 0, 7); c.set_source_rgba(*(col or WHITE), u); c.set_line_width(9 * s); c.stroke()


def garage(c):
    """A narrow garage: double wooden doors at the back, tools, tyres, a smooth concrete floor."""
    b = PL.Box(540, 760, 820, 760, 1060, 1.9); b.shell(c, 0.26, 0.16, 0.44, 0.10, 0.20, 0.6); (x0, y0), (x1, y1) = b.p(-1, -1, b.Z), b.p(1, 1, b.Z)
    for k in range(8):
        x = x0 + 30 + k * (x1 - x0 - 60) / 8; rect(c, x, y0 + 90, x + (x1 - x0 - 60) / 8, y1, 0.34 + 0.05 * (k % 2), 6, k)
    brush(c, [(540, y0 + 90), (541, 900), (540, y1)], 13, taper=0.01)
    for sx in (-1, 1):
        brush(c, [(540 + sx * 20, 620), (540 + sx * 110, 622), (540 + sx * 200, 620)], 16, g(0.07), taper=0.05); brush(c, [(540 + sx * 20, 1130), (540 + sx * 110, 1132), (540 + sx * 200, 1130)], 16, g(0.07), taper=0.05)
    rect(c, 486, 850, 594, 882, 0.72, 6); b.edges(c, 6)
    for k in range(4):                                        # tools on the left wall, tyres on the right
        brush(c, [(40 + k * 34, 640 + k * 12), (44 + k * 34, 760), (40 + k * 34, 860 - k * 8)], 13, g(0.72 - 0.1 * (k % 2)), taper=0.05, salt=k)
    for k in range(3):
        oval(c, 992, 1250 - k * 66, 92, 40, 0.07, 9); oval(c, 992, 1242 - k * 66, 46, 17, 0.22, 6)
    PL.bulb(c, 540, 300)


def broken_floor(c, x, y, s, u=1.0, col=None, seed=4):
    """A hole in a concrete floor; u = how far it has been opened."""
    r = random.Random(seed); c.save(); c.translate(x, y); c.scale(s, s); n = 15; P = []
    for k in range(n):
        a = k * 2 * math.pi / n; q = r.uniform(0.78, 1.08) * u; P.append((330 * q * math.cos(a), 128 * q * math.sin(a)))
    for k in range(9):
        a = r.uniform(0, 6.28); brush(c, [(300 * u * math.cos(a), 110 * u * math.sin(a)), (390 * math.cos(a) * (0.4 + 0.6 * u), 150 * math.sin(a) * (0.4 + 0.6 * u)), (470 * math.cos(a + 0.12) * (0.4 + 0.6 * u), 186 * math.sin(a + 0.12) * (0.4 + 0.6 * u))], 7, taper=0.5, salt=k)
    if u > 0.03:
        shape(c, [(px * 1.07, py * 1.1 - 8) for px, py in P], g(0.72), 8, smooth=False); shape(c, P, g(0.0), 8, smooth=False)
        if col:
            light(c, 0, 0, 330 * u, col, 0.75 * u)
        for k in range(int(16 * u)):
            a = r.uniform(0, 6.28); q = r.uniform(1.12, 1.45); w = r.uniform(18, 52); cx, cy = 330 * q * math.cos(a), 128 * q * math.sin(a); shape(c, [(cx - w, cy), (cx - w * 0.5, cy - w * 0.7), (cx + w * 0.6, cy - w * 0.55), (cx + w, cy + w * 0.1), (cx, cy + w * 0.35)], g(r.uniform(0.4, 0.75)), 6, smooth=False, salt=k)
    c.restore()


def opera_glasses(c, x, y, s, tilt=0.0, col=None):
    """In front of somebody's eyes. (x, y) = the pit of his neck."""
    c.save(); c.translate(x, y - 70 * s); c.rotate(tilt); c.scale(s, s); c.translate(0, -150)
    brush(c, [(-30, -8), (0, -14), (30, -8)], 20, g(0.75), taper=0.05)
    for sx in (-1, 1):
        ring(c, sx * 50, -6, 54, 0.80, 8); ring(c, sx * 50, -6, 41, 0.04, 6); c.arc(sx * 50 - 12, -18, 12, 0, 7); c.set_source_rgb(*(col or WHITE)); c.fill()
    c.restore()


def holds_up(c, who, x, y, s, side=1):
    """A forearm and a hand that hold something up in front of the face (opera_glasses)."""
    c.save(); c.translate(x, y); c.scale(s, s); I.limb(c, [(side * 150, 130), (side * 232, 60), (side * 128, -150)], 80, 50, g(who.get("top", 0.3) * 0.8), salt=61); c.translate(side * 118, -164); c.scale(side, 1); c.rotate(-0.5)
    shape(c, [(-30, 24), (-38, -26), (-16, -56), (26, -50), (40, -8), (26, 30)], g(who.get("tone", 0.8)), 6)
    for k in range(3):
        brush(c, [(-32, -28 + k * 18), (-10, -34 + k * 18), (10, -26 + k * 18)], 5, taper=0.2, salt=k)
    c.restore()


# ---- the port
def piles(c, xs, y0, y1, v=0.16, w=38):
    """Wooden posts in the water."""
    for k, x in enumerate(xs):
        rect(c, x - w / 2, y0, x + w / 2, y1, v, 8, k); oval(c, x, y0, w / 2, 10, v * 2.4, 5)
        for q in range(3):
            brush(c, [(x - w * 0.2 + q * w * 0.2, y0 + 30), (x - w * 0.16 + q * w * 0.2, (y0 + y1) / 2), (x - w * 0.2 + q * w * 0.2, y1 - 20)], 4, g(v * 2.2), salt=q)
        oval(c, x, y1, w * 0.9, 9, 0.5, 4)


def timber_port(c, planks=False):
    """A lumber port around 1900: saw mills, masts, logs in the water, a wooden pier. planks = we stand on the pier."""
    PL.sky(c, 0.03, 0.34, 860, moon=(820, 230, 40), seed=41, clouds=26)
    for k, (x, h) in enumerate(((120, 300), (210, 360), (640, 330), (960, 380))):
        shape(c, [(x - 18, 800), (x - 13, 800 - h), (x + 13, 800 - h), (x + 18, 800)], g(0.13), 6, smooth=False, salt=k); S.smoke(c, x, 800 - h, 120, 260, 3.0 + k, 0.45, 9, k, 0.6, 0.25)
    for k, (x, w, h) in enumerate(((60, 260, 120), (330, 230, 160), (560, 250, 110), (830, 300, 150))):
        shape(c, [(x, 810), (x, 810 - h), (x + w / 2, 810 - h - 70), (x + w, 810 - h), (x + w, 810)], g(0.17 + 0.05 * (k % 2)), 8, smooth=False, salt=k)
        for q in range(3):
            rect(c, x + 30 + q * w / 3.4, 776 - h / 2, x + 62 + q * w / 3.4, 812 - h / 2, 0.92 if (q + k) % 3 == 0 else 0.04, 5, q)
    for x, h in ((440, 520), (500, 580), (1000, 540)):
        brush(c, [(x, 830), (x + 2, 830 - h / 2), (x, 830 - h)], 11, g(0.07), taper=0.1)
        for q in (0.35, 0.6, 0.82):
            brush(c, [(x - 84 * (1.1 - q), 830 - h * q), (x, 826 - h * q), (x + 84 * (1.1 - q), 830 - h * q)], 7, g(0.07), taper=0.1)
    grad(c, 0, 800, 0, H, 0.24, 0.04, [(-60, 806), (W + 60, 806), (W + 60, H + 60), (-60, H + 60)]); r = random.Random(7)
    for k in range(60):
        y = 820 + 1050 * r.random() ** 1.5; x = r.uniform(-40, 1100); w = 24 + (y - 800) * 0.12; brush(c, [(x - w, y), (x, y - 5), (x + w, y)], 3 + (y - 800) * 0.006, g(r.choice((0.05, 0.5, 0.66))), salt=k)
    for k in range(7):                                        # a raft of logs
        x, y = 690 + k * 62, 900 + 22 * (k % 2); shape(c, [(x - 150, y - 15), (x + 150, y - 21), (x + 162, y), (x + 150, y + 21), (x - 150, y + 15)], g(0.34 - 0.06 * (k % 2)), 6, salt=k); oval(c, x + 152, y, 11, 20, 0.66, 4)
    if planks:
        for k in range(12):
            q0, q1 = (k / 12) ** 1.5, ((k + 1) / 12) ** 1.5; y0, y1 = 1180 + 800 * q0, 1180 + 800 * q1; w0, w1 = 420 + 420 * q0, 420 + 420 * q1; shape(c, [(540 - w0, y0), (540 + w0, y0), (540 + w1, y1 - 5), (540 - w1, y1 - 5)], g(0.30 + 0.07 * (k % 2)), 7, smooth=False, salt=k)
        piles(c, (96, 984), 1030, 1230, 0.20, 58)


def dark_water(c):
    """Black water from above, with a wooden pier at the top edge."""
    grad(c, 0, 0, 0, H, 0.20, 0.05); r = random.Random(12)
    for k in range(90):
        x, y = r.uniform(-40, 1100), r.uniform(330, 1940); w = r.uniform(30, 120); brush(c, [(x - w, y), (x - w * 0.3, y - 8), (x + w * 0.3, y + 6), (x + w, y - 2)], r.uniform(3, 7), g(r.choice((0.0, 0.42, 0.58))), salt=k)
    for k in range(9):
        rect(c, -60 + k * 134, -60, 66 + k * 134, 262 + 10 * (k % 3), 0.34 + 0.06 * (k % 2), 8, k)
    rect(c, -60, 236, 1140, 300, 0.18, 9); piles(c, (150, 540, 930), 290, 420, 0.22, 52)


def sea_cap(c, x, y, s, a=0.0, v=0.90, col=None, drift=0.0):
    """A sailor's knitted cap, floating on the water."""
    for k in range(3):
        c.save(); c.translate(x, y + 62 * s); c.scale(1, 0.30); c.arc(0, 0, (128 + k * 48 + 44 * drift) * s, 0, 7); c.restore(); c.set_source_rgba(*g(0.72), 0.75 - 0.22 * k); c.set_line_width(6 * s); c.stroke()
    c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s); f = col or g(v)
    shape(c, [(-104, 20), (-108, -40), (-78, -104), (-16, -136), (52, -128), (100, -74), (106, 20)], tuple(0.86 * q for q in f), 9)
    for k in range(6):
        q = -78 + k * 31; brush(c, [(q, 10), (q * 0.86 - 3, -52), (q * 0.45 - 6, -112)], 6, g(0.12), salt=k)
    shape(c, [(-118, 4), (0, 18), (118, 4), (122, 56), (0, 74), (-122, 56)], f, 9)
    for k in range(10):
        brush(c, [(-104 + k * 23, 10 + 6 * math.sin(k * 0.35)), (-105 + k * 23, 34), (-104 + k * 23, 60 + 6 * math.sin(k * 0.35))], 5, g(0.12), taper=0.1, salt=k)
    c.restore()
    if col:
        light(c, x, y, 200 * s, col, 0.6)


def sailor(c, who, x, y, s, m="calm", u=0.5, look=(0, 0), bag=False, hat=True, **k):
    """Somebody in a sailor's jersey and a knitted cap."""
    person(c, who, x, y, s, look=look, **S.mood(m, u), **k)
    if I.HIDE[0]:
        return
    if hat:
        c.save(); c.translate(x, y - 70 * s); c.rotate(k.get("tilt", 0)); c.scale(s, s); c.translate(0, -150); shape(c, [(-104, -84), (-110, -150), (-70, -212), (0, -228), (70, -212), (110, -150), (104, -84), (0, -68)], g(0.20), 7)
        shape(c, [(-108, -118), (0, -100), (108, -118), (108, -70), (0, -50), (-108, -70)], g(0.32), 6)
        for q in range(9):
            brush(c, [(-96 + q * 24, -108 + 10 * math.sin(q * 0.4)), (-95 + q * 24, -90), (-96 + q * 24, -66 + 8 * math.sin(q * 0.4))], 4, g(0.10), salt=q)
        c.restore()
    if k.get("facing") != "back" and k.get("legs", True) is not None:
        c.save(); c.translate(x, y); c.scale(s, s)
        for q in range(5):
            w = (162, 176, 166, 152, 148)[q] * who.get("build", 1); brush(c, [(-w, 120 + q * 76), (0, 136 + q * 76), (w, 120 + q * 76)], 17, g(0.90 if who.get("top", 0.3) < 0.5 else 0.12), taper=0.02, salt=q)
        c.restore()
    if bag:
        c.save(); c.translate(x + 236 * s, y + 560 * s); c.scale(s, s); shape(c, [(-84, 460), (-100, 120), (-70, -60), (0, -100), (70, -60), (100, 120), (84, 460)], g(0.62), 10); brush(c, [(-70, -50), (0, -30), (70, -50)], 11, g(0.2), taper=0.05); brush(c, [(-60, 80), (-66, 240), (-50, 420)], 6, g(0.3)); c.restore()


def union_office(c):
    """An office around 1909: a wall of pigeonholes full of letters, a lamp, a door with glass."""
    b = PL.Box(540, 780, 860, 860, 1150, 2.2); b.shell(c, 0.30, 0.18, 0.28, 0.14, 0.24, 0.7); b.boards(c, 10); b.edges(c, 6); r = random.Random(5); rect(c, 196, 360, 884, 1010, 0.40, 11)
    for q in range(6):
        for k in range(6):
            x, y = 212 + k * 112, 376 + q * 104; rect(c, x, y, x + 98, y + 90, 0.05, 6, q * 6 + k)
            for e in range(r.choice((0, 1, 2, 2, 3))):
                shape(c, [(x + 10 + e * 22, y + 86), (x + 14 + e * 22, y + 20 + 9 * (e % 2)), (x + 30 + e * 22, y + 18 + 9 * (e % 2)), (x + 28 + e * 22, y + 86)], g(r.uniform(0.7, 0.96)), 4, smooth=False, salt=e)
    shape(c, [(486, -60), (594, -60), (594, 190), (486, 190)], g(0.10), 0, smooth=False); brush(c, [(540, -40), (541, 90), (540, 190)], 7, taper=0.02); shape(c, [(430, 250), (480, 180), (600, 180), (650, 250)], g(0.16), 8, smooth=False); oval(c, 540, 256, 46, 20, WHITE, 5); light(c, 540, 300, 420, (1, 1, 0.94), 0.35)


def tattoo_arm(c, x, y, s, u=0.0, col=None):
    """A forearm across the picture with a ship and an anchor on it; u = the drawing lights up."""
    c.save(); c.translate(x, y); c.scale(s, s); ink = tuple(0.10 + (q - 0.10) * u for q in (col or WHITE)) if u > 0 else g(0.10)
    shape(c, [(-640, -200), (-300, -214), (60, -150), (300, -96), (330, 84), (60, 150), (-300, 214), (-640, 210)], g(0.84), 12); shape(c, [(-700, -240), (-470, -240), (-440, 0), (-470, 250), (-700, 250)], g(0.16), 12)
    brush(c, [(-420, 150), (-100, 140), (240, 74)], 9, g(0.35)); shape(c, [(290, -100), (400, -110), (470, -60), (480, 60), (420, 110), (300, 92)], g(0.84), 11)
    for k in range(4):
        shape(c, [(440, -96 + k * 48), (560, -104 + k * 52), (600, -84 + k * 52), (560, -62 + k * 52), (450, -50 + k * 48)], g(0.82), 9, salt=k)
    shape(c, [(320, -96), (400, -190), (456, -206), (470, -170), (420, -110)], g(0.80), 9)
    c.set_line_width(9); c.set_source_rgb(*ink)                # the anchor
    c.arc(40, -76, 18, 0, 7); c.stroke(); c.move_to(40, -58); c.line_to(40, 84); c.stroke(); c.move_to(4, -32); c.line_to(76, -32); c.stroke(); c.arc(40, 30, 54, 0.25, math.pi - 0.25); c.stroke()
    for sx in (-1, 1):
        c.move_to(40 + sx * 52, 42); c.line_to(40 + sx * 68, 22); c.line_to(40 + sx * 34, 30); c.close_path(); c.fill()
    for k, (m, h) in enumerate(((-270, 120), (-200, 142), (-132, 118))):                      # the ship
        c.move_to(m, 50); c.line_to(m, 50 - h); c.set_line_width(7); c.stroke()
        for q in range(2):
            w = 30 - q * 8; c.move_to(m - w, 30 - q * 46); c.curve_to(m, 42 - q * 46, m, 42 - q * 46, m + w, 30 - q * 46); c.line_to(m + w * 0.8, -4 - q * 46); c.line_to(m - w * 0.8, -4 - q * 46); c.close_path(); c.set_line_width(5); c.stroke()
    c.move_to(-330, 46); c.line_to(-70, 46); c.line_to(-96, 88); c.line_to(-306, 88); c.close_path(); c.fill()
    for k in range(5):
        c.arc(-316 + k * 58, 108, 27, math.pi, 0); c.set_line_width(6); c.stroke()
    c.restore()
    if u > 0 and col:
        light(c, x - 200 * s, y, 330 * s * u, col, 0.55 * u); light(c, x + 40 * s, y, 220 * s * u, col, 0.5 * u)


def topper(c, x, y, s, tilt=0.0, v=0.07, h=150):
    """A silk hat for anybody."""
    c.save(); c.translate(x, y - 70 * s); c.rotate(tilt); c.scale(s, s); c.translate(0, -150); shape(c, [(-86, -116), (-94, -116 - h), (94, -116 - h), (86, -116), (0, -102)], g(v), 7, smooth=False); shape(c, [(-87, -146), (0, -132), (87, -146), (86, -116), (0, -102), (-86, -116)], g(0.40), 4, smooth=False)
    brush(c, [(-64, -140), (-68, -190), (-66, -240)], 7, g(0.5)); shape(c, [(-152, -126), (-82, -112), (0, -104), (82, -112), (152, -126), (138, -94), (0, -76), (-138, -94)], g(v * 1.3), 6); c.restore()


# ---- Bogota
def hat_rack(c, x, y, s, n=5, col=None, u=0.0, sway=0.0):
    """A coat stand with n hats that nobody has picked up. (x, y) = its foot."""
    c.save(); c.translate(x, y); c.scale(s, s)
    for sx in (-1, 1):
        brush(c, [(0, -60), (sx * 60, -16), (sx * 130, 0)], 24, g(0.34), taper=0.1, salt=sx)
    shape(c, [(-15, 0), (-13, -1020), (0, -1060), (13, -1020), (15, 0)], g(0.34), 8, smooth=False)
    P = ((-170, -930, -0.20), (176, -900, 0.22), (-150, -690, -0.14), (160, -650, 0.16), (-6, -1060, 0.04))[:n]
    for k, (hx, hy, a) in enumerate(P):
        if k < 4:
            brush(c, [(0, hy + 120), (hx * 0.6, hy + 96), (hx, hy + 30)], 17, g(0.34), taper=0.1, salt=k)
    for k, (hx, hy, a) in enumerate(P):
        c.save(); c.translate(hx, hy); c.rotate(a + 0.03 * math.sin(sway * 1.6 + k)); v = (0.62, 0.10, 0.14, 0.50, 0.24)[k]
        shape(c, [(-92, 0), (-90, -84), (-52, -122), (-8, -98), (42, -124), (88, -84), (92, 0), (0, 16)], g(v), 8); shape(c, [(-93, -34), (0, -18), (93, -34), (95, 0), (0, 18), (-95, 0)], (col if col and u > 0.5 else g(0.04 if v > 0.2 else 0.6)), 5, smooth=False); shape(c, [(-182, 6), (-110, -4), (0, 12), (110, -4), (182, 6), (134, 36), (0, 50), (-134, 36)], g(v * 0.9), 8); c.restore()
    c.restore()


def law_office(c, diploma=True):
    """A lawyer's office in the forties: law books to the ceiling, a diploma in a frame, a tall window with rain."""
    b = PL.Box(540, 780, 860, 880, 1130, 2.1); b.shell(c, 0.28, 0.18, 0.30, 0.14, 0.33, 0.7); b.boards(c, 9); b.edges(c, 6); r = random.Random(9); rect(c, 160, 420, 520, 1180, 0.16, 10)
    for q in range(6):
        y = 540 + q * 122; x = 174
        while x < 500:
            w, h = r.uniform(18, 34), r.uniform(76, 104); w = min(w, 508 - x); rect(c, x, y - h, x + w, y, r.choice((0.20, 0.34, 0.5, 0.66)), 4, int(x)); brush(c, [(x + 4, y - h * 0.7), (x + w / 2, y - h * 0.7), (x + w - 4, y - h * 0.7)], 4, g(0.9), taper=0.05); x += w
        rect(c, 160, y, 520, y + 16, 0.42, 5)
    PL.window(c, 740, 640, 150, 330, bars=(1, 2))
    for k in range(9):
        brush(c, [(750 + k * 15, 650 + 30 * (k % 4)), (746 + k * 15, 700 + 30 * (k % 4)), (744 + k * 15, 740 + 30 * (k % 4))], 4, g(0.6), salt=k)
    if diploma:
        rect(c, 560, 430, 860, 600, 0.30, 9); rect(c, 580, 450, 840, 580, 0.94, 5); K.text(c, "ABOGADO", 710, 498, 40, g(0.05), "Courier Prime", bold=True)
        for k in range(2):
            brush(c, [(610, 524 + k * 20), (700, 526 + k * 20), (790, 524 + k * 20)], 5, g(0.4), taper=0.02, salt=k)
        ring(c, 812, 556, 15, 0.35, 4)


def bogota(c):
    """A street in old Bogota: wooden balconies, a steep mountain behind it with a small white church on top."""
    PL.sky(c, 0.05, 0.40, 900, seed=51, clouds=34); shape(c, [(-60, 900), (60, 640), (250, 470), (400, 330), (520, 300), (640, 340), (800, 500), (980, 560), (1140, 700), (1140, 1000), (-60, 1000)], g(0.10), 9)
    rect(c, 480, 262, 560, 306, 0.94, 5); shape(c, [(474, 264), (520, 226), (566, 264)], g(0.5), 5, smooth=False); rect(c, 548, 214, 576, 304, 0.94, 5); r = random.Random(3)
    for k in range(60):
        x = r.uniform(40, 1040); y = r.uniform(520, 860); brush(c, [(x, y), (x + 5, y - 20), (x + 2, y - 40)], 5, g(r.choice((0.03, 0.22))), salt=k)
    b = PL.Box(540, 940, 620, 760, 820, 2.9)
    for sx in (-1, 1):
        q = b.wall(sx, -0.62, 1, 0.86, 2.9); grad(c, q[0][0], 0, q[1][0], 0, 0.66, 0.30, q); shape(c, q, None, 8, smooth=False)
        q = b.wall(sx, -0.72, -0.60, 0.86, 2.9); grad(c, q[0][0], 0, q[1][0], 0, 0.20, 0.10, q); shape(c, q, None, 8, smooth=False)
        for z in (0.98, 1.40, 1.95):
            fill(c, b.wall(sx, 0.18, 1.0, z, z + 0.16), 0.07); shape(c, b.wall(sx, 0.18, 1.0, z, z + 0.16), None, 6, smooth=False); fill(c, b.wall(sx, -0.44, 0.0, z, z + 0.16), 0.10); shape(c, b.wall(sx, -0.44, 0.0, z, z + 0.16), None, 6, smooth=False)
            q = b.wall(sx * 0.93, -0.16, 0.06, z - 0.05, z + 0.26); fill(c, q, 0.24); shape(c, q, None, 6, smooth=False)
            for k in range(6):
                a, e = b.p(sx * 0.93, -0.16, z - 0.05 + k * 0.062), b.p(sx * 0.93, 0.06, z - 0.05 + k * 0.062); brush(c, [a, ((a[0] + e[0]) / 2, (a[1] + e[1]) / 2), e], 5, g(0.7), taper=0.02, salt=k)
    cobbles(c, 1224, 5, 0.27)


def land_plan(c, x, y, s, u=1.0, col=None, tilt=-0.04):
    """A drawing of a piece of land for sale: hills, a stream, a dotted border, a cross."""
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s, s); rect(c, -400, -300, 400, 300, 0.92, 12); rect(c, -376, -276, 376, 276, 0.92, 4)
    for k in range(5):
        brush(c, [(-350, -120 + k * 34), (-180, -210 + k * 40), (0, -130 + k * 36), (200, -220 + k * 42), (350, -140 + k * 36)], 5, g(0.55), taper=0.05, salt=k)
    brush(c, [(-360, 210), (-200, 150), (-60, 220), (120, 160), (360, 230)], 11, g(0.25), taper=0.05); P = [(-60, -40), (200, -70), (260, 90), (40, 120), (-110, 60)]
    for k in range(5):
        (x0, y0), (x1, y1) = P[k], P[(k + 1) % 5]
        for q in range(6):
            if (k * 6 + q) / 30 < u:
                a, b = q / 6, (q + 0.6) / 6; c.move_to(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a); c.line_to(x0 + (x1 - x0) * b, y0 + (y1 - y0) * b); c.set_source_rgb(*(tuple(0.7 * q2 for q2 in col) if col else g(0.03))); c.set_line_width(11); c.stroke()
    if u > 0.9:
        for a in (0.78, -0.78):
            c.save(); c.translate(80, 24); c.rotate(a); rect(c, -44, -8, 44, 8, 0.03, 0); c.restore()
    c.restore()


def frailejon(c, x, y, s, seed=1, v=0.34):
    """A plant of the high moors: a thick furry trunk and a crown of silver leaves."""
    r = random.Random(seed); c.save(); c.translate(x, y); c.scale(s, s); shape(c, [(-46, 0), (-54, -200), (-40, -420), (40, -420), (54, -200), (46, 0)], g(v * 0.45), 8)
    for k in range(16):
        q = -20 - k * 26; brush(c, [(-44, q), (r.uniform(-10, 10), q + 22), (44, q)], 7, g(v * r.uniform(0.6, 1.1)), taper=0.3, salt=k)
    for k in range(19):
        a = math.pi * (k / 18) * 1.16 - 0.08 * math.pi; L = r.uniform(150, 210); dx, dy = math.cos(a) * L, -math.sin(a) * L * 0.9; shape(c, [(0, -420), (dx * 0.5 - dy * 0.11, -420 + dy * 0.5 + dx * 0.11), (dx, -420 + dy), (dx * 0.5 + dy * 0.11, -420 + dy * 0.5 - dx * 0.11)], g(v * (1.9 if k % 2 else 1.45)), 6, salt=k)
    ring(c, 0, -440, 34, v * 1.2, 6); c.restore()


def paramo(c, t=0.0):
    """The cold moor high above Bogota, fog, strange plants."""
    PL.sky(c, 0.22, 0.52, 960, seed=61, clouds=30)
    for y, v, sd in ((700, 0.34, 1), (790, 0.25, 2), (890, 0.17, 3)):
        r = random.Random(sd); shape(c, [(-60, y + 60)] + [(k * 180, y + r.uniform(-70, 60)) for k in range(7)] + [(1140, y + 40), (1140, 1300), (-60, 1300)], g(v), 7)
    grad(c, 0, 960, 0, H, 0.20, 0.07, [(-60, 980), (300, 950), (700, 975), (1140, 950), (1140, H + 60), (-60, H + 60)]); r = random.Random(8)
    for k in range(110):
        x, y = r.uniform(-20, 1100), 990 + 920 * r.random() ** 1.3; h = 14 + (y - 960) * 0.05; brush(c, [(x, y), (x + h * 0.2, y - h), (x + h * 0.7, y - h * 1.7)], 3 + (y - 960) * 0.004, g(r.choice((0.04, 0.36, 0.48))), salt=k)
    for k, (x, y, s) in enumerate(((170, 1010, 0.34), (330, 985, 0.26), (760, 990, 0.28), (930, 1020, 0.38), (610, 975, 0.20), (40, 1130, 0.62), (1030, 1160, 0.70))):
        frailejon(c, x, y, s, k)
    S.mist(c, t, 780, 1080, 0.9, 18, 6, 0.34)


def soup(c, x, y, s, t=0.0, col=None, u=1.0):
    """A bowl of hot soup with a spoon."""
    c.save(); c.translate(x, y); c.scale(s, s); oval(c, 0, 150, 300, 44, 0.20, 8); shape(c, [(-330, -60), (-280, 90), (-150, 168), (150, 168), (280, 90), (330, -60)], g(0.88), 12); brush(c, [(-250, 40), (-200, 110), (-120, 146)], 9, g(0.5)); oval(c, 0, -60, 330, 78, 0.96, 12); oval(c, 0, -54, 282, 58, tuple(0.15 + (q - 0.15) * u for q in col) if col else g(0.42), 8)
    for k in range(5):
        ring(c, -150 + k * 74, -58 + 16 * math.sin(k * 2.2), 19 + 6 * (k % 2), 0.86 if k % 2 else 0.66, 5)
    brush(c, [(120, -70), (290, -190), (430, -300)], 24, g(0.75), taper=0.1); c.restore()
    if col:
        light(c, x, y - 60 * s, 420 * s * u, col, 0.6 * u)
    for k in range(9):
        q = (k * 0.31 + t * 0.22) % 1; blob(c, x + (k - 4) * 44 * s + 26 * math.sin(q * 7 + k), y - (110 + 520 * q) * s, (70 + 110 * q) * s, 0.92, 0.30 * (1 - q))


def tied(c, who, x, y, s, m="sick", u=0.5, look=(0, 0)):
    """Somebody who stands with his back to a wooden post, a rope around him."""
    rect(c, x - 44 * s, y - 560 * s, x + 44 * s, y + 1080 * s, 0.22, 10); person(c, who, x, y, s, look=look, **S.mood(m, u))
    if not I.HIDE[0]:
        for k in range(4):
            brush(c, [(x - 196 * s, y + (220 + k * 34) * s), (x, y + (240 + k * 34) * s), (x + 196 * s, y + (220 + k * 34) * s)], 21 * s, g(0.05), taper=0.02, salt=k); brush(c, [(x - 196 * s, y + (219 + k * 34) * s), (x, y + (239 + k * 34) * s), (x + 196 * s, y + (219 + k * 34) * s)], 13 * s, g(0.74), taper=0.02, salt=k)


# ---- China, more than two thousand years ago
def han(c, who, x, y, s, m="calm", u=0.5, look=(0, 0), v=0.4, cap=False, long=False, back=False, band=0.82, **k):
    """Somebody in a robe of that time: crossed over the chest, a sash, the hair tied up in a knot. cap = an official; long = robe down to the floor."""
    if back:
        person(c, who, x, y, s, "back", **k)
    else:
        person(c, {**who, "collar": False}, x, y, s, look=look, **S.mood(m, u), **k)
    if I.HIDE[0]:
        return
    b = who.get("build", 1.0); e = 1050 if long else 790; c.save(); c.translate(x, y); c.scale(s * b, s)
    if k.get("legs", True):
        shape(c, [(-146, 440), (146, 440), (190, e), (-190, e)], g(v), 7, smooth=False)
        for q in range(4):
            brush(c, [(-96 + q * 64, 470), (-110 + q * 72, (440 + e) / 2), (-124 + q * 82, e - 16)], 5, g(v * 0.5), salt=q)
    if k.get("arms", "down") == "down":
        for sx in (-1, 1):                                    # wide sleeves
            shape(c, [(sx * 116, 40), (sx * 168, 70), (sx * 236, 380), (sx * 244, 474), (sx * 150, 494), (sx * 136, 380), (sx * 130, 200)], g(v * (1.0 if sx < 0 else 0.72)), 7, smooth=False, salt=sx)
    if not back:
        shape(c, [(-60, -34), (-30, -42), (30, 96), (6, 124)], g(band), 5, smooth=False, salt=3); shape(c, [(60, -38), (28, -44), (-112, 280), (-74, 290)], g(band), 5, smooth=False, salt=4)
    shape(c, [(-150, 280), (150, 280), (152, 338), (-152, 338)], g(band * 0.8 if v > 0.2 else 0.6), 6, smooth=False, salt=5); c.restore()
    c.save(); c.translate(x, y - 70 * s); c.rotate(k.get("tilt", 0)); c.scale(s, s); c.translate(0, -150)
    if cap:
        shape(c, [(-84, -112), (-80, -178), (-20, -232), (70, -226), (86, -170), (84, -112), (0, -94)], g(0.06), 7, smooth=False); brush(c, [(-83, -130), (0, -112), (83, -130)], 10, g(0.7), taper=0.05)
        for sx in (-1, 1):
            brush(c, [(sx * 86, -104), (sx * 110, 0), (sx * 60, 140)], 6, g(0.1), taper=0.05, salt=sx)
    else:
        hv = who.get("hair_v", 0.1); shape(c, [(-30, -150), (-46, -196), (-26, -232), (20, -236), (44, -200), (30, -150)], g(hv), 7); brush(c, [(-34, -160), (0, -154), (34, -160)], 14, g(0.8), taper=0.05)
    c.restore()


def mian(c, x, y, s, tilt=0.0, sway=0.0):
    """The emperor's crown: a flat board with strings of beads in front of the eyes."""
    c.save(); c.translate(x, y - 70 * s); c.rotate(tilt); c.scale(s, s); c.translate(0, -150); shape(c, [(-82, -108), (-78, -206), (78, -206), (82, -108), (0, -92)], g(0.08), 7, smooth=False); brush(c, [(-82, -126), (0, -110), (82, -126)], 11, g(0.85), taper=0.05); shape(c, [(-176, -236), (176, -236), (150, -204), (-150, -204)], g(0.16), 8, smooth=False)
    for q in range(9):
        x0 = -152 + q * 38
        for k in range(8):
            ring(c, x0 + 7 * math.sin(sway * 1.5 + q * 0.3) * k / 7, -192 + k * 17, 7, 0.95 if k % 2 else 0.6, 2.5)
    c.restore()


def tiles_roof(c, x0, x1, y, h, up=34, v=0.13):
    """A tiled roof whose corners rise a little."""
    shape(c, [(x0 - 50, y - up), (x0 + 50, y - h * 0.50), (x0 + 120, y - h), (x1 - 120, y - h), (x1 - 50, y - h * 0.50), (x1 + 50, y - up), (x1 - 30, y + 8), (x0 + 30, y + 8)], g(v), 9, smooth=False, salt=int(x0) % 97); n = int((x1 - x0) / 34)
    for k in range(n + 1):
        q = k / n; brush(c, [(x0 + 124 + (x1 - x0 - 248) * q, y - h + 6), (x0 + 60 + (x1 - x0 - 120) * q, y - h * 0.5), (x0 + 24 + (x1 - x0 - 48) * q, y)], 6, g(v * 2.6), taper=0.05, salt=k)
    shape(c, [(x0 + 104, y - h + 4), (x0 + 96, y - h - 26), (x1 - 96, y - h - 26), (x1 - 104, y - h + 4)], g(v * 1.6), 7, smooth=False)


def han_lane(c, lit=(2,)):
    """A lane of low houses with clay walls and tiled roofs, a watchtower at its end."""
    PL.sky(c, 0.02, 0.22, 900, moon=(250, 230, 52), seed=71, clouds=18); rect(c, 452, 560, 628, 980, 0.13, 8); tiles_roof(c, 430, 650, 560, 90, 20); rect(c, 486, 620, 594, 690, 0.90, 6)
    for k in range(3):
        rect(c, 510 + k * 26, 620, 517 + k * 26, 690, 0.1, 3, k)
    n = 0
    for z, v in ((3, 0.16), (2, 0.22), (1, 0.29)):
        w, y, h = (150, 1000, 190) if z == 3 else (270, 1110, 290) if z == 2 else (400, 1300, 430)
        for sx in (-1, 1):
            x0, x1 = (540 + sx * (540 - w * 0.5) - w * 0.55, 540 + sx * (540 - w * 0.5) + w * 0.55) if z == 1 else (540 + sx * (300 if z == 2 else 190) - w * 0.6, 540 + sx * (300 if z == 2 else 190) + w * 0.6)
            rect(c, x0, y - h, x1, y, v, 9, n); xm = (x0 + x1) / 2 - sx * w * 0.06; rect(c, xm - w * 0.16, y - h * 0.68, xm + w * 0.16, y, 0.07, 7, n + 3); brush(c, [(xm, y - h * 0.66), (xm + 1, y - h * 0.3), (xm, y - 4)], 6, g(0.4), taper=0.02)
            rect(c, xm - sx * w * 0.36 - w * 0.09, y - h * 0.62, xm - sx * w * 0.36 + w * 0.09, y - h * 0.36, 0.95 if n in lit else 0.04, 6, n + 7); tiles_roof(c, x0 - 20, x1 + 20, y - h, h * 0.40, 26, 0.10 + 0.03 * (3 - z)); n += 1
    grad(c, 0, 1000, 0, H, 0.26, 0.08, [(300, 1000), (780, 1000), (1200, 1310), (1200, H + 60), (-120, H + 60), (-120, 1310)]); r = random.Random(4)
    for k in range(50):
        y = 1020 + 880 * r.random() ** 1.3; x = r.uniform(0, 1080); w = 12 + (y - 1000) * 0.06; brush(c, [(x - w, y), (x, y + 4), (x + w, y)], 4, g(r.choice((0.05, 0.4))), salt=k)


def han_gate(c, open_=0.0):
    """The gate of a palace at night: two towers, a heavy door with studs."""
    PL.sky(c, 0.02, 0.26, 1000, moon=(540, 190, 50), seed=72, clouds=20)
    for sx in (-1, 1):
        rect(c, 540 + sx * 400 - 150, 560, 540 + sx * 400 + 150, 1400, 0.25, 11, sx); tiles_roof(c, 540 + sx * 400 - 200, 540 + sx * 400 + 200, 560, 150, 36)
        for q in range(3):
            rect(c, 540 + sx * 400 - 22, 650 + q * 130, 540 + sx * 400 + 22, 724 + q * 130, 0.9 if q == 0 else 0.03, 6, q)
        for q in range(12):
            brush(c, [(540 + sx * 400 - 146, 620 + q * 66), (540 + sx * 400, 624 + q * 66), (540 + sx * 400 + 146, 620 + q * 66)], 4, g(0.10), taper=0.05, salt=q)
    rect(c, 286, 760, 794, 1400, 0.32, 11); tiles_roof(c, 270, 810, 760, 170, 30); rect(c, 340, 850, 740, 1400, 0.0, 9); w = 200 * (1 - 0.8 * open_)
    for sx in (-1, 1):
        x0 = 540 + sx * 200; rect(c, min(x0, x0 - sx * w), 850, max(x0, x0 - sx * w), 1400, 0.20, 9, sx)
        for q in range(7):
            for k in range(3):
                ring(c, x0 - sx * w * (0.2 + 0.3 * k), 900 + q * 74, 11, 0.80, 4)
        ring(c, x0 - sx * w * 0.90, 1130, 24, 0.55, 8)
    grad(c, 0, 1400, 0, H, 0.28, 0.06, [(-60, 1400), (W + 60, 1400), (W + 60, H + 60), (-60, H + 60)])
    for k in range(4):
        y = 1420 + k * 110; brush(c, [(-20, y), (540, y + 6), (1100, y)], 6, g(0.05), taper=0.02, salt=k)


def han_room(c, bar=1.0, door=0.0):
    """A poor room: clay walls, a plank door with a wooden bar (bar 0..1), a window of sticks, a mat. door 0..1 = it stands open, the moon outside."""
    b = PL.Box(540, 780, 860, 860, 1150, 2.2); b.shell(c, 0.32, 0.20, 0.24, 0.12, 0.38, 0.7); r = random.Random(6)
    for k in range(14):
        blob(c, r.uniform(180, 900), r.uniform(420, 1260), r.uniform(50, 130), r.choice((0.15, 0.6)), 0.25)
    for k in range(5):
        brush(c, [(170, 402 + k * 5), (540, 400 + k * 5), (910, 402 + k * 5)], 7, g(0.10), taper=0.01, salt=k)
    rect(c, 360, 640, 720, 1304, 0.10, 10); rect(c, 388, 668, 692, 1304, 0.05, 6)
    if door > 0:
        c.save(); I.clip(c, [(388, 668), (692, 668), (692, 1304), (388, 1304)], smooth=False); PL.sky(c, 0.10, 0.44, 1160, moon=(560, 800, 44), seed=8, clouds=6); rect(c, 340, 1150, 740, 1320, 0.34, 6); c.restore(); light(c, 540, 960, 420 * door, (1, 1, 0.94), 0.5 * door)
    w = 304 * (1 - 0.82 * door)
    for k in range(5):
        rect(c, 388 + k * w / 5, 668, 388 + (k + 1) * w / 5, 1304, 0.27 + 0.05 * (k % 2), 6, k)
    rect(c, 790, 680, 880, 830, 0.03, 8)
    for k in range(4):
        rect(c, 804 + k * 21, 680, 811 + k * 21, 830, 0.6, 3, k)
    b.edges(c, 6)
    if bar > 0 and not door:
        y = 960; x0 = -560 * (1 - bar); rect(c, 330 + x0, y - 26, 750 + x0, y + 26, 0.62, 9); brush(c, [(350 + x0, y), (540 + x0, y + 4), (730 + x0, y)], 5, g(0.3))
        for x in (366, 714):
            rect(c, x - 20, y - 44, x + 20, y + 44, 0.14, 7, x)


def han_hall(c):
    """The hall of a palace: thick columns, curtains, a low platform, two oil lamps."""
    b = PL.Box(540, 720, 900, 900, 1120, 2.3); b.shell(c, 0.20, 0.12, 0.30, 0.10, 0.20, 0.6); b.tiles(c, 0.3, 1.0, 3) if False else None; b.edges(c, 6)
    for sx in (-1, 1):
        for x, w, y in ((470, 92, 1700), (300, 62, 1330)):
            rect(c, 540 + sx * x - w / 2, -60, 540 + sx * x + w / 2, y, 0.34 if x == 470 else 0.26, 10, x + sx); oval(c, 540 + sx * x, y, w * 0.7, 20, 0.55, 7); brush(c, [(540 + sx * x - w * 0.24, 0), (540 + sx * x - w * 0.22, y * 0.5), (540 + sx * x - w * 0.24, y - 30)], 8, g(0.62), taper=0.05)
        shape(c, [(540 + sx * 268, 300), (540, 330), (540 + sx * 30, 470), (540 + sx * 160, 620), (540 + sx * 236, 900), (540 + sx * 270, 900)], g(0.42), 8, salt=sx)
        for k in range(4):
            brush(c, [(540 + sx * (60 + k * 50), 350), (540 + sx * (150 + k * 30), 520 + k * 40), (540 + sx * (220 + k * 12), 860)], 5, g(0.12), salt=k)
    shape(c, [(230, 1210), (850, 1210), (930, 1330), (150, 1330)], g(0.46), 9, smooth=False); rect(c, 150, 1330, 930, 1390, 0.22, 9)


def oil_lamp(c, x, y, s, t=0.0, col=(1, 0.96, 0.84)):
    """A bronze lamp on a tall foot. (x, y) = its foot."""
    light(c, x, y - 560 * s, 420 * s, col, 0.7); c.save(); c.translate(x, y); c.scale(s, s); oval(c, 0, 0, 100, 24, 0.30, 7); shape(c, [(-15, -10), (-10, -470), (10, -470), (15, -10)], g(0.38), 7, smooth=False); shape(c, [(-100, -520), (-60, -470), (60, -470), (100, -520)], g(0.48), 7); f = 8 * math.sin(t * 9); shape(c, [(-20, -524), (-24 + f, -560), (f, -624), (24 + f, -560), (20, -524)], WHITE, 4); c.restore()


def mounds(c, t, d, n=24, col=None, t1=0.8):
    """Earth graves, more and more of them, far to near."""
    k = 0
    for q in range(6):
        y, s, m = 930 + q * 96 + q * q * 8, 0.30 + q * 0.13, 7 - q // 2
        for a in range(m):
            k += 1; u = ease((t - d * t1 * ((k * 17) % 38) / 38) / 0.25)
            if u <= 0:
                continue
            x = 540 + (a - (m - 1) / 2 + 0.5 * (q % 2)) * (190 + q * 22); shape(c, [(x - 210 * s, y), (x - 130 * s, y - 130 * s * u), (x, y - 196 * s * u), (x + 130 * s, y - 130 * s * u), (x + 210 * s, y)], g(0.30 + 0.03 * (k % 3)), 7, salt=k)
            for e in range(3):
                brush(c, [(x + (-100 + e * 80) * s, y - 40 * s * u), (x + (-90 + e * 80) * s, y - 90 * s * u), (x + (-70 + e * 80) * s, y - 120 * s * u)], 4, g(0.55), salt=e)
            if col and (k * 7) % 5 == 0:
                light(c, x, y - 60 * s, 260 * s, col, 0.55 * u)


def slips(c, x, y, s, n=13, u=1.0, col=None, rows=9, tilt=0.0, seed=2):
    """A book made of bamboo strips tied together; u = how much of it is written (from the right). The signs are only scribbles."""
    r = random.Random(seed); c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s, s); w = 62; x0 = -n * w / 2
    for k in range(n):
        rect(c, x0 + k * w + 3, -430 + 6 * (k % 2), x0 + (k + 1) * w - 3, 430 - 5 * (k % 3), 0.80 + 0.07 * (k % 2), 6, k); done = (n - 1 - k + 1) / n <= u + 1e-6; part = max(0.0, min(1.0, u * n - (n - 1 - k)))
        for q in range(rows):
            yy = -350 + q * 700 / (rows - 1); seed_ = [(r.uniform(-17, 17), r.uniform(-22, 22), r.uniform(-17, 17), r.uniform(-22, 22)) for _ in range(5)]
            if q / rows < part:
                for a, b, e, f in seed_:
                    brush(c, [(x0 + (k + 0.5) * w + a, yy + b), (x0 + (k + 0.5) * w + (a + e) / 2 + 3, yy + (b + f) / 2), (x0 + (k + 0.5) * w + e, yy + f)], 6, col if col and done else g(0.05), taper=0.4, salt=q)
    for yy in (-250, 0, 250):
        brush(c, [(x0 - 20, yy), (0, yy + 5), (-x0 + 20, yy)], 11, g(0.05), taper=0.01); brush(c, [(x0 - 20, yy - 1), (0, yy + 4), (-x0 + 20, yy - 1)], 5, g(0.7), taper=0.01)
    c.restore()


def brush_hand(c, x, y, s, tone=0.86, sleeve=0.4):
    """Our own hand with a writing brush; (x, y) = the tip."""
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(0.30); shape(c, [(-9, -60), (0, 0), (9, -60)], g(0.02), 4, smooth=False); rect(c, -10, -420, 10, -56, 0.60, 6); I.limb(c, [(190, 60), (330, 260), (470, 560)], 120, 150, g(sleeve), salt=5); shape(c, [(-30, -190), (20, -260), (110, -250), (190, -130), (236, 20), (170, 110), (80, 60), (20, -70)], g(tone), 9)
    for k in range(3):
        brush(c, [(-26, -176 + k * 40), (16, -190 + k * 42), (62, -168 + k * 44)], 7, taper=0.2, salt=k)
    c.restore()


def straw_hat(c, x, y, s, a=0.0):
    """A farmer's wide woven hat, lying on the ground."""
    c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s); oval(c, 0, 24, 236, 40, 0.0, 0); shape(c, [(-230, 16), (-120, -60), (-30, -128), (30, -128), (120, -60), (230, 16), (110, 44), (0, 52), (-110, 44)], g(0.66), 10)
    for k in range(4):
        q = 0.25 + k * 0.22; brush(c, [(-200 * q - 20, -128 + 150 * q), (0, -112 + 158 * q), (200 * q + 20, -128 + 150 * q)], 5, g(0.28), taper=0.05, salt=k)
    for k in range(7):
        brush(c, [(-18 + k * 6, -120), (-90 + k * 30, -40), (-180 + k * 60, 28)], 4, g(0.34), taper=0.1, salt=k)
    c.restore()


# ---- the Banat
def banat(c, lit=(), people_=False):
    """A village on the plain: long white houses side by side, a church with an onion top, a well with a long pole."""
    PL.sky(c, 0.03, 0.30, 960, moon=(210, 240, 46), seed=81, clouds=22); grad(c, 0, 900, 0, H, 0.24, 0.06, [(-60, 940), (1140, 930), (1140, H + 60), (-60, H + 60)])
    rect(c, 610, 560, 690, 930, 0.30, 7); shape(c, [(604, 562), (596, 510), (632, 470), (640, 430), (650, 400), (660, 430), (668, 470), (704, 510), (696, 562)], g(0.10), 7); brush(c, [(650, 400), (650, 370), (650, 344)], 6, g(0.7), taper=0.05); brush(c, [(636, 366), (650, 365), (664, 366)], 6, g(0.7), taper=0.05); rect(c, 636, 610, 664, 670, 0.05, 5)
    n = 0
    for x, w, y in ((350, 150, 1010), (520, 130, 980), (800, 170, 1020), (120, 250, 1120), (1000, 260, 1130)):
        h = w * 0.82; rect(c, x - w / 2, y - h, x + w / 2, y, 0.74, 9, n); shape(c, [(x - w * 0.58, y - h + 4), (x, y - h - w * 0.52), (x + w * 0.58, y - h + 4)], g(0.13), 9, smooth=False, salt=n); ring(c, x, y - h - w * 0.16, w * 0.055, 0.03, 5)
        for sx in (-1, 1):
            q = n * 2 + (sx > 0); rect(c, x + sx * w * 0.22 - w * 0.10, y - h * 0.66, x + sx * w * 0.22 + w * 0.10, y - h * 0.24, 0.98 if q in lit else 0.05, 7, q); brush(c, [(x + sx * w * 0.22, y - h * 0.66), (x + sx * w * 0.22 + 1, y - h * 0.45), (x + sx * w * 0.22, y - h * 0.24)], 5, g(0.5), taper=0.02)
            if q in lit:
                light(c, x + sx * w * 0.22, y - h * 0.45, w * 0.8, (1, 1, 0.9), 0.5)
        n += 1
    brush(c, [(420, 1190), (424, 1060), (430, 900)], 19, g(0.10), taper=0.05); brush(c, [(300, 1060), (430, 910), (590, 720)], 13, g(0.10), taper=0.05); brush(c, [(590, 720), (592, 900), (590, 1100)], 5, g(0.10), taper=0.02); rect(c, 548, 1110, 634, 1190, 0.34, 8)
    shape(c, [(440, 1130), (620, 1130), (980, 1960), (140, 1960)], g(0.30), 6, smooth=False)


def herb_room(c):
    """A low room: bundles of herbs under the beams, a shelf of little bottles, a small window."""
    b = PL.Box(540, 800, 860, 700, 1120, 2.1); b.shell(c, 0.30, 0.18, 0.24, 0.12, 0.40, 0.7); b.boards(c, 9); b.edges(c, 6); rect(c, -60, 430, 1140, 476, 0.10, 9); r = random.Random(7)
    for k in range(11):
        x = 40 + k * 100; L = r.uniform(110, 190); brush(c, [(x, 476), (x + 2, 500), (x, 520)], 6, g(0.7), taper=0.05)
        for q in range(9):
            a = -0.5 + q * 0.125; brush(c, [(x, 516), (x + math.sin(a) * L * 0.5, 516 + L * 0.5), (x + math.sin(a) * L, 516 + math.cos(a) * L)], 9, g((0.12, 0.42, 0.28)[(q + k) % 3]), salt=q); oval(c, x + math.sin(a) * L * 0.9, 516 + math.cos(a) * L * 0.9, 9, 6, (0.5, 0.2, 0.62)[(q + k) % 3], 3)
    PL.window(c, 220, 780, 130, 150, bars=(1, 1)); rect(c, 560, 800, 890, 818, 0.55, 6); rect(c, 560, 940, 890, 958, 0.55, 6)
    for q, y in enumerate((800, 940)):
        for k in range(6):
            x = 588 + k * 53; h = r.uniform(50, 84); shape(c, [(x - 18, y), (x - 18, y - h * 0.6), (x - 7, y - h * 0.75), (x - 7, y - h), (x + 7, y - h), (x + 7, y - h * 0.75), (x + 18, y - h * 0.6), (x + 18, y)], g(r.choice((0.08, 0.6, 0.85))), 5, smooth=False, salt=k)


def kerchief(c, x, y, s, v=0.30, tilt=0.0, back=False):
    """A plain headscarf for anybody."""
    if I.HIDE[0]:
        return
    c.save(); c.translate(x, y - 70 * s); c.rotate(tilt); c.scale(s, s); c.translate(0, -150)
    if back:
        shape(c, [(0, -196), (90, -176), (132, -90), (126, 20), (90, 90), (40, 190), (0, 210), (-40, 190), (-90, 90), (-126, 20), (-132, -90), (-90, -176)], g(v), 8); brush(c, [(-90, 60), (0, 20), (90, 60)], 6, g(v * 0.4))
    else:
        shape(c, [(0, -200), (84, -186), (134, -104), (140, 20), (114, 116), (58, 172), (22, 178), (70, 120), (98, 40), (102, -56), (72, -124), (0, -146), (-72, -124), (-102, -56), (-98, 40), (-70, 120), (-22, 178), (-58, 172), (-114, 116), (-140, 20), (-134, -104), (-84, -186)], g(v), 7)
        for sx in (-1, 1):
            shape(c, [(0, 168), (sx * 30, 158), (sx * 66, 232), (sx * 34, 246)], g(v), 5, smooth=False, salt=sx)
            for k in range(3):
                brush(c, [(sx * (40 + k * 24), -176 + k * 20), (sx * (98 + k * 9), -86 + k * 20), (sx * (112 + k * 5), 30)], 4, g(v * 1.9 if v < 0.5 else v * 0.5), salt=k + sx)
    c.restore()


def skirted(c, x, y, s, v=0.2, apron=None):
    """A long skirt (and an apron) over a standing woman."""
    if I.HIDE[0]:
        return
    c.save(); c.translate(x, y); c.scale(s, s); shape(c, [(-122, 420), (122, 420), (206, 1050), (-206, 1050)], g(v), 7, smooth=False)
    for k in range(5):
        brush(c, [(-80 + k * 40, 450), (-100 + k * 50, 720), (-140 + k * 70, 1030)], 5, g(v * 1.8 if v < 0.45 else v * 0.5), salt=k)
    if apron:
        shape(c, [(-84, 416), (84, 416), (122, 900), (-122, 900)], g(apron), 6, smooth=False)
    c.restore()


def scale(c, x, y, s, tip=0.0, left=None, right=None, col=None):
    """A big old pair of scales. tip -1 = the left pan is down, 1 = the right one. left(c) / right(c) draw what lies in the pans (origin = the pan). (x, y) = the top of the post."""
    c.save(); c.translate(x, y); c.scale(s, s); a = 0.24 * tip; shape(c, [(-18, 0), (-26, 900), (26, 900), (18, 0)], g(0.32), 9, smooth=False); shape(c, [(-220, 940), (-130, 890), (130, 890), (220, 940), (220, 970), (-220, 970)], g(0.24), 10); L = 350
    for sx in (-1, 1):
        px, py = sx * L * math.cos(a), sx * L * math.sin(a); yy = py + 470
        for q in (-1, 1):
            brush(c, [(px, py), (px + q * 80, py + 240), (px + q * 158, yy)], 7, g(0.75), taper=0.02, salt=q)
        fn = left if sx < 0 else right
        if fn:
            c.save(); c.translate(px, yy); fn(c); c.restore()
        shape(c, [(px - 172, yy), (px - 120, yy + 54), (px, yy + 76), (px + 120, yy + 54), (px + 172, yy)], g(0.66), 10); oval(c, px, yy, 172, 20, 0.40, 7) if not fn else None
    c.save(); c.rotate(a); shape(c, [(-372, -14), (-60, -30), (0, -56), (60, -30), (372, -14), (372, 12), (60, 22), (-60, 22), (-372, 12)], g(0.55), 10); shape(c, [(-9, -40), (0, -180), (9, -40)], (col or g(0.95)), 5, smooth=False); c.restore(); ring(c, 0, -6, 26, 0.85, 8); c.restore()


def vial(c, x, y, s, u=1.0, col=None, a=0.0, v=0.30):
    """A small bottle with a cork, clear water or something else in it."""
    c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s); shape(c, [(-92, 250), (-104, 210), (-104, -40), (-44, -120), (-40, -220), (40, -220), (44, -120), (104, -40), (104, 210), (92, 250)], g(v), 11, smooth=False)
    if u > 0:
        h = 232 * u; shape(c, [(-84, 232), (-88, 232 - h), (88, 232 - h), (84, 232)], col or g(0.78), 0, smooth=False)
    brush(c, [(-74, -20), (-76, 90), (-72, 210)], 12, g(0.97), taper=0.4); shape(c, [(-34, -212), (-38, -290), (38, -290), (34, -212)], g(0.58), 8, smooth=False); c.restore()
    if col:
        light(c, x, y + 60 * s, 330 * s, col, 0.7)


def tallies(c, x, y, s, n, v=0.94, col=None):
    """Chalk marks on a wall, in fives."""
    for k in range(int(n)):
        q, e = divmod(k, 5); X0 = x + q * 190 * s
        brush(c, [(X0 + e * 32 * s, y), (X0 + e * 32 * s + 5, y + 66 * s), (X0 + e * 32 * s - 2, y + 130 * s)] if e < 4 else [(X0 - 30 * s, y + 104 * s), (X0 + 50 * s, y + 66 * s), (X0 + 128 * s, y + 24 * s)], 13 * s, col if col and k == int(n) - 1 else g(v), taper=0.15, salt=k)


def basket(c, x, y, s, seed=2):
    """A basket full of herbs and roots."""
    r = random.Random(seed); c.save(); c.translate(x, y); c.scale(s, s)
    for k in range(26):
        a = r.uniform(-1.1, 1.1); L = r.uniform(90, 190); brush(c, [(a * 90, -10), (a * 120, -L * 0.6), (a * 160 + r.uniform(-20, 20), -L)], 10, g(r.choice((0.14, 0.34, 0.55))), salt=k); oval(c, a * 158, -L, 15, 9, r.choice((0.3, 0.6, 0.9)), 4)
    shape(c, [(-176, -20), (-130, 150), (130, 150), (176, -20)], g(0.46), 10, smooth=False)
    for q in range(5):
        for k in range(9):
            w = 166 - q * 9; rect(c, -w + k * w / 4.5, -12 + q * 32, -w + (k + 0.9) * w / 4.5, 14 + q * 32, 0.62 if (k + q) % 2 else 0.36, 3, k)
    c.arc(0, -20, 168, math.pi, 0); c.set_source_rgb(*I.INK); c.set_line_width(30); c.stroke(); c.arc(0, -20, 168, math.pi, 0); c.set_source_rgb(*g(0.52)); c.set_line_width(17); c.stroke(); c.restore()
