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


def shed(c):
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
    b.floor(c, 7, step=0.12); b.grime(c, 4, 14); b.edges(c, 7); PL.bulb(c, 540, 330, 1.0, 1.0)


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


def basement(c):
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
