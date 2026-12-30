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
            K.text(c, sum_, 0, -90, 170, tuple(0.62 * v for v in col) if col else g(0.03), "Anton", bold=False)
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
    c.save(); c.translate(0, -330); c.scale(1, 0.30); c.arc(0, 0, 214, 0, 7); c.restore(); c.set_source_rgb(*(g(0.02) if not col else tuple(0.75 * v for v in col))); c.fill_preserve(); c.set_source_rgb(*g(0.6)); c.set_line_width(16); c.stroke()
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
