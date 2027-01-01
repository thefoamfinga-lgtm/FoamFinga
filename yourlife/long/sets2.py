"""More widescreen places (1920x1080): streets, water, jail, trains."""
import math, random

from .. import crime as X, ink as I, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape
from ..wide import RED, ease, text
from . import sets as Z

W, H, R = Z.W, Z.H, Z.R


def poly(c, p, v, lw=8, **k):
    shape(c, p, g(v), lw, smooth=False, **k)


def snow(c, t, n=170, seed=5):
    r = random.Random(seed)
    for k in range(n):
        q = r.uniform(3, 9); x, y = (r.uniform(0, W) + 40 * math.sin(t * 0.8 + k) + t * 40) % W, (r.uniform(0, H) + t * r.uniform(110, 260)) % H; c.arc(x, y, q, 0, 7); c.set_source_rgba(0.96, 0.96, 0.97, 0.95); c.fill()


def rain(c, t, n=150, seed=6):
    r = random.Random(seed)
    for k in range(n):
        x, y, L = r.uniform(-60, W + 60), (r.uniform(0, H) + t * 1700 * r.uniform(0.8, 1.2)) % (H + 200) - 100, r.uniform(50, 130); brush(c, [(x, y), (x - L * 0.06, y + L / 2), (x - L * 0.12, y + L)], r.uniform(3, 5), g(0.72), j=0)


def bricks(c, x0, y0, x1, y1, v=0.26, h=46, w=104, seed=3, lw=4):
    r = random.Random(seed); j = 0; y = y0
    while y < y1:
        x = x0 - (w / 2 if j % 2 else 0)
        while x < x1:
            a, b = max(x, x0), min(x + w, x1)
            if b - a > 8:
                R(c, a + 2, y + 2, b - a - 4, min(h, y1 - y) - 4, v * r.uniform(0.75, 1.3), lw, salt=int(x + y))
            x += w
        y += h; j += 1


def winter(c):
    """behind a building on a winter morning"""
    bricks(c, -20, -20, 1940, 760, 0.24); R(c, 1260, 200, 300, 560, 0.10, 10); R(c, 1290, 232, 240, 240, 0.05, 6); R(c, 1290, 500, 240, 230, 0.07, 6)
    for x in (200, 640):
        R(c, x, 90, 220, 300, 0.05, 9); R(c, x - 20, 392, 260, 26, 0.45, 6); brush(c, [(x + 110, 92), (x + 111, 240), (x + 110, 388)], 8, g(0.3), taper=0.02); shape(c, [(x - 20, 392), (x + 50, 372), (x + 160, 378), (x + 240, 392)], g(0.95), 4)
    shape(c, [(-60, 770), (300, 742), (800, 764), (1300, 740), (1980, 768), (1980, 1140), (-60, 1140)], g(0.86), 8); r = random.Random(4)
    for k in range(60):
        x, y = r.uniform(0, W), r.uniform(800, 1070); brush(c, [(x, y), (x + 40, y - 7), (x + 90, y)], 4, g(0.55), taper=0.6, salt=k)


def basket(c, x, y, s, v=0.52):
    """a half-bushel basket with a cloth over it"""
    c.save(); c.translate(x, y); c.scale(s, s); poly(c, [(-170, -170), (170, -170), (130, 0), (-130, 0)], v, 9)
    for k in range(8):
        q = -150 + k * 43; brush(c, [(q, -168), (q * 0.9, -84), (q * 0.78, -4)], 7, g(v * 0.35), taper=0.02, salt=k)
    for y_ in (-120, -52):
        brush(c, [(-158 - y_ * 0.05, y_), (0, y_ + 12), (158 + y_ * 0.05, y_)], 20, g(v * 1.45), taper=0.02)
    shape(c, [(-190, -160), (-176, -214), (-80, -240), (20, -226), (120, -244), (184, -206), (194, -150), (120, -132), (40, -146), (-50, -128), (-130, -140)], g(0.80), 9)
    for k in range(5):
        brush(c, [(-130 + k * 62, -222), (-120 + k * 60, -180), (-130 + k * 62, -146)], 5, g(0.45), salt=k)
    c.restore()


def fairground(c):
    Z.sky(c, 700, 0.02, 0.20, None, 8, 18); cx, cy = 1480, 400
    for k in range(12):
        a = k * math.pi / 6; brush(c, [(cx, cy), (cx + 150 * math.cos(a), cy + 150 * math.sin(a)), (cx + 300 * math.cos(a), cy + 300 * math.sin(a))], 7, g(0.45), taper=0.02)
        for q in (0.5, 0.25, 0):
            b = a + q * math.pi / 6; c.arc(cx + 306 * math.cos(b), cy + 306 * math.sin(b), 9, 0, 7); c.set_source_rgb(*g(0.98)); c.fill()
    poly(c, [(cx - 20, cy), (cx + 20, cy), (cx + 170, 760), (cx - 170, 760)], 0.14)
    for k, x in enumerate((-60, 200, 470)):
        poly(c, [(x, 760), (x + 20, 470), (x + 150, 340), (x + 280, 470), (x + 300, 760)], 0.20)
        for m in range(4):
            poly(c, [(x + 150, 340), (x + 20 + m * 65, 470), (x + 52 + m * 65, 470)], 0.66, 4)
        brush(c, [(x + 150, 342), (x + 150, 280), (x + 150, 250)], 6, g(0.5)); poly(c, [(x + 150, 250), (x + 220, 268), (x + 150, 288)], 0.85, 4)
    R(c, -20, 756, W + 40, 360, 0.42, 8)
    for k in range(34):
        x = 20 + k * 58; y = 230 + 34 * math.sin(k * 0.9) ** 2; c.arc(x, y, 9, 0, 7); c.set_source_rgb(*g(0.95)); c.fill()


def shore(c):
    """the railway bank and a pond, night"""
    Z.sky(c, 520, 0.03, 0.34, (1560, 170, 46), 9); Z.skyline(c, 470, 0.10, 9); shape(c, [(-60, 480), (500, 450), (1100, 462), (1980, 440), (1980, 640), (-60, 660)], g(0.20), 8)
    for k in range(4):
        x = 180 + k * 300; R(c, x, 356, 270, 100, 0.12, 7); R(c, x + 104, 372, 62, 84, 0.04, 5); [(c.arc(x + q, 462, 17, 0, 7), c.set_source_rgb(*g(0.05)), c.fill_preserve(), c.set_source_rgb(*g(0.5)), c.set_line_width(4), c.stroke()) for q in (40, 230)]
    R(c, -20, 640, W + 40, 480, 0.06, 8); r = random.Random(3)
    for k in range(130):
        x, y = r.uniform(-20, W), 650 + 420 * r.random() ** 1.4; L = 20 + (y - 640) * 0.3; brush(c, [(x, y), (x + L / 2, y + 4), (x + L, y)], 4 + (y - 640) / 120, g(r.choice((0.22, 0.34, 0.55))), salt=k)
    for k in range(9):
        y = 660 + k * 44; w = 90 - k * 4; brush(c, [(1560 - w, y), (1560, y + 3), (1560 + w, y)], 8, g(0.9), salt=k)


def bridge(c):
    """a high bridge over the river"""
    Z.sky(c, 760, 0.02, 0.30, (420, 190, 44), 12); Z.skyline(c, 640, 0.08, 7); R(c, -20, 300, W + 40, 46, 0.26, 8); R(c, -20, 270, W + 40, 16, 0.45, 5)
    for k in range(25):
        brush(c, [(k * 80, 276), (k * 80 + 1, 290), (k * 80, 304)], 7, g(0.45), taper=0.02)
    for x in (-160, 560, 1280):
        for q, w in ((0, 22), (40, 12)):
            P = [(x + 360 - (360 - q) * math.cos(a), 800 - (420 - q) * math.sin(a)) for a in [math.pi * m / 20 for m in range(21)]]; brush(c, P, w, g(0.34), taper=0.01)
        for m in range(1, 9):
            a = math.pi * m / 9; brush(c, [(x + 360 - 360 * math.cos(a), 346), (x + 360 - 360 * math.cos(a), 360), (x + 360 - 360 * math.cos(a), 800 - 420 * math.sin(a))], 8, g(0.30), taper=0.02)
    for x in (560, 1280):
        poly(c, [(x - 54, 340), (x + 54, 340), (x + 80, 900), (x - 80, 900)], 0.24)
    R(c, -20, 790, W + 40, 320, 0.05, 8); r = random.Random(5)
    for k in range(110):
        x, y = r.uniform(-20, W), r.uniform(800, 1070); brush(c, [(x, y), (x + 40, y + 5), (x + 90, y)], 5, g(r.choice((0.16, 0.30, 0.5))), salt=k)


def office_view(c):
    """an office high up; the lake and a dump behind the glass"""
    Z.sky(c, 560, 0.20, 0.62, None, 4, 20); R(c, -20, 540, W + 40, 120, 0.42, 6); r = random.Random(3)
    for k in range(40):
        x = r.uniform(0, W); y = r.uniform(552, 640); brush(c, [(x, y), (x + 30, y + 3), (x + 70, y)], 4, g(0.75), salt=k)
    shape(c, [(-40, 650), (400, 630), (900, 656), (1400, 626), (1980, 660), (1980, 900), (-40, 900)], g(0.26), 8)
    for k in range(230):
        x = r.gauss(880, 190); y = 760 - max(0, 120 - abs(x - 880) * 0.5) * r.random() + r.uniform(0, 60); q = r.uniform(10, 30); poly(c, [(x - q, y), (x - q * 0.3, y - q), (x + q, y - q * 0.5), (x + q * 0.6, y + q * 0.5)], r.choice((0.08, 0.5, 0.25, 0.7)), 4, salt=k)
    for x in (560, 1210):
        R(c, x, -20, 44, 900, 0.08, 8)
    R(c, -20, 0, W + 40, 50, 0.08, 8); R(c, -20, 850, W + 40, 260, 0.13, 9); R(c, -20, 836, W + 40, 34, 0.34, 6); R(c, -20, 40, 120, 820, 0.10, 8); R(c, 1820, 40, 120, 820, 0.10, 8)


def huts(c):
    """the huts at night, from close"""
    Z.sky(c, 560, 0.01, 0.16, None, 6); Z.skyline(c, 540, 0.06, 4); shape(c, [(-60, 560), (600, 530), (1300, 560), (1980, 530), (1980, 1140), (-60, 1140)], g(0.13), 8)
    for k, (x, y, s, f) in enumerate(((240, 740, 1.0, 1), (690, 700, 0.8, -1), (1120, 720, 0.9, 1), (1600, 760, 1.15, -1))):
        X.hut(c, x, y, s, 0.24 + 0.03 * k, f, k % 2 == 0, k)
    Z.weeds(c, 90, 5, 800, ((-20, 1940),), (0.04, 0.3))


def jail(c, door=True):
    """a cell, seen from the passage"""
    bricks(c, -20, -20, 1940, 820, 0.16, 60, 150, 8); R(c, -20, 810, W + 40, 300, 0.12, 8)
    R(c, 1130, 120, 240, 190, 0.5, 9); [brush(c, [(1160 + k * 45, 122), (1160 + k * 45, 215), (1160 + k * 45, 308)], 13, g(0.05), taper=0.02) for k in range(5)]
    R(c, 520, 640, 760, 44, 0.42, 8); R(c, 560, 684, 34, 160, 0.2, 6); R(c, 1200, 684, 34, 160, 0.2, 6)


def bars(c, x0=60, x1=1860, n=13, v=0.34):
    for k in range(n):
        x = x0 + (x1 - x0) * k / (n - 1); R(c, x - 15, -30, 30, 1140, v, 7, salt=k); brush(c, [(x - 6, -20), (x - 5, 500), (x - 6, 1100)], 5, g(0.8), taper=0.02, salt=k)
    for y in (150, 900):
        R(c, x0 - 30, y, x1 - x0 + 60, 34, v * 0.8, 7)


def broadway(c, dark=0.0):
    """a street of old brick fronts: the doctor upstairs on the corner, the funeral home next door"""
    Z.sky(c, 400, 0.02, 0.24, None, 11)
    for k, (x, w, h, v) in enumerate(((-40, 330, 520, 0.16), (290, 620, 690, 0.25), (910, 560, 560, 0.33), (1470, 500, 640, 0.18))):
        bricks(c, x, 860 - h, x + w, 860, v, 34, 78, k + 2, 3); R(c, x - 10, 860 - h - 26, w + 20, 34, v * 1.7, 7)
        for m in range(max(2, w // 160)):
            q = x + 46 + m * (w - 60) / max(2, w // 160); lit = k == 1 and m == 2; R(c, q, 860 - h + 60, 86, 150, 0.95 if lit else 0.04, 7)
            if lit:
                light(c, q + 43, 860 - h + 130, 260, (1, 1, 0.9), 0.55)
    R(c, 330, 560, 540, 300, 0.08, 8); R(c, 560, 600, 110, 260, 0.20, 7); R(c, 360, 600, 170, 170, 0.14, 6); R(c, 700, 600, 140, 170, 0.14, 6); R(c, 400, 470, 400, 74, 0.90, 7); text(c, "PHYSICIAN", 600, 528, 58, g(0.05), "Anton", "center")
    R(c, 960, 520, 460, 340, 0.12, 8); R(c, 1130, 590, 130, 270, 0.30, 7); R(c, 990, 590, 110, 180, 0.05, 6); R(c, 1290, 590, 110, 180, 0.05, 6); R(c, 970, 430, 440, 78, 0.92, 7); text(c, "FUNERAL HOME", 1190, 490, 58, g(0.05), "Anton", "center")
    R(c, -20, 860, W + 40, 50, 0.44, 7); R(c, -20, 910, W + 40, 200, 0.12, 7)
    for y in (970, 1030):
        brush(c, [(-20, y), (960, y + 4), (1940, y)], 9, g(0.55), taper=0.02)
    if dark:
        c.rectangle(0, 0, W, H); c.set_source_rgba(0, 0, 0, dark); c.fill()


def backstairs(c):
    """the back of the same house: wooden stairs, one door at the top"""
    bricks(c, -20, -20, 1940, 900, 0.15, 44, 100, 6); R(c, -20, 896, W + 40, 220, 0.10, 8); R(c, 1160, 150, 200, 330, 0.95, 9); light(c, 1260, 320, 620, (1, 1, 0.9), 0.75)
    R(c, 960, 480, 560, 34, 0.5, 7)
    for k in range(12):
        x, y = 960 - k * 52, 500 + k * 36; R(c, x - 60, y, 86, 18, 0.60, 5, salt=k)
    for dy in (0, -130):
        brush(c, [(990, 496 + dy), (680, 710 + dy), (360, 930 + dy)], 20, g(0.42), taper=0.02)
    for k in range(7):
        x, y = 980 - k * 98, 500 + k * 68; brush(c, [(x, y), (x, y - 64), (x, y - 130)], 11, g(0.42), taper=0.02)
    for x in (1000, 1490):
        R(c, x, 514, 30, 390, 0.3, 7)
    for k in range(6):
        brush(c, [(980 + k * 104, 480), (980 + k * 104, 420), (980 + k * 104, 360)], 10, g(0.42), taper=0.02)
    brush(c, [(970, 360), (1240, 358), (1510, 360)], 15, g(0.5), taper=0.02); R(c, 180, 560, 190, 340, 0.05, 8)
    for x in (1620, 1740):
        R(c, x, 790, 96, 130, 0.36, 7); R(c, x - 8, 776, 112, 20, 0.5, 6)


def boxcar(c, moon=True):
    """inside an empty freight car, the door open on the night"""
    PL.grad(c, 0, 0, 0, H, 0.08, 0.18)
    for k in range(20):
        R(c, -20 + k * 100, -20, 98, 830, 0.15 + 0.05 * ((k * 7) % 3), 5, salt=k)
    R(c, 1060, 70, 560, 740, 0.02, 12); c.save(); c.rectangle(1066, 76, 548, 728); c.clip(); Z.sky(c, 700, 0.03, 0.45, (1450, 220, 44) if moon else None, 5, 14); shape(c, [(1000, 640), (1200, 600), (1420, 640), (1700, 596), (1700, 820), (1000, 820)], g(0.10), 6); c.restore()
    for x in (1040, 1606):
        R(c, x, 50, 34, 770, 0.34, 7)
    poly(c, [(-20, 810), (1940, 810), (1940, 1100), (-20, 1100)], 0.24)
    for k in range(7):
        y = 830 + k * k * 7; brush(c, [(-20, y), (960, y + 3), (1940, y)], 5, g(0.06), taper=0.02)
    r = random.Random(4)
    for k in range(190):
        x, y = r.uniform(40, 1000), r.uniform(880, 1060); a = r.uniform(-0.5, 0.5); brush(c, [(x, y), (x + 34 * math.cos(a), y + 30 * math.sin(a)), (x + 76 * math.cos(a), y + 60 * math.sin(a))], 5, g(r.choice((0.5, 0.75, 0.3))), salt=k)


def fields(c):
    Z.sky(c, 660, 0.02, 0.36, (330, 200, 52), 14, 30); shape(c, [(-60, 640), (400, 600), (1000, 636), (1500, 596), (1980, 630), (1980, 1140), (-60, 1140)], g(0.12), 8); Z.weeds(c, 120, 6, 930, ((-20, 1940),), (0.04, 0.4))


def train(c, x0, y, s, n=6, open_=(2,), v=0.17, t=0.0):
    """a row of freight cars"""
    for k in range(n):
        c.save(); c.translate(x0 + k * 700 * s, y); c.scale(s, s); R(c, 0, -330, 670, 290, v, 10, salt=k); R(c, -6, -356, 682, 34, v * 1.8, 7)
        for m in range(11):
            brush(c, [(30 + m * 61, -322), (31 + m * 61, -180), (30 + m * 61, -44)], 5, g(v * 0.4), taper=0.02, salt=m)
        R(c, 240, -316, 190, 270, 0.02 if k in open_ else v * 1.35, 8); R(c, -10, -42, 690, 26, 0.08, 6)
        for q in (90, 190, 480, 580):
            c.arc(q, 0, 42, 0, 7); c.set_source_rgb(*g(0.05)); c.fill_preserve(); c.set_source_rgb(*g(0.55)); c.set_line_width(7); c.stroke(); a = t * 9 + q; brush(c, [(q - 32 * math.cos(a), -32 * math.sin(a)), (q, 0), (q + 32 * math.cos(a), 32 * math.sin(a))], 6, g(0.45), taper=0.02)
        c.restore()
    brush(c, [(-20, y + 46 * s), (960, y + 48 * s), (1940, y + 46 * s)], 13, g(0.7), taper=0.01)


def yard(c):
    """three old freight cars at the end of a track"""
    Z.sky(c, 560, 0.06, 0.42, None, 21, 26); Z.skyline(c, 560, 0.12, 31); R(c, -20, 556, W + 40, 560, 0.19, 8); Z.weeds(c, 190, 9, 820, ((-20, 1940),), (0.05, 0.45))


def court(c):
    """an empty courtroom"""
    PL.grad(c, 0, 0, 0, 800, 0.10, 0.28)
    for k in range(13):
        R(c, -20 + k * 150, 60, 140, 700, 0.17, 6); R(c, 4 + k * 150, 90, 92, 640, 0.22, 4)
    R(c, -20, 780, W + 40, 330, 0.14, 8); poly(c, [(560, 420), (1360, 420), (1420, 800), (500, 800)], 0.34, 10); R(c, 530, 390, 860, 44, 0.56, 8); [R(c, 590 + k * 190, 480, 160, 270, 0.27, 6) for k in range(4)]; R(c, 870, 130, 180, 262, 0.10, 8); shape(c, [(870, 140), (960, 70), (1050, 140)], g(0.10), 8)
    for x in (380, 1500):
        R(c, x, 160, 20, 640, 0.44, 6); c.arc(x + 10, 150, 24, 0, 7); c.set_source_rgb(*g(0.9)); c.fill()
    for k in range(3):
        y = 900 + k * 76; R(c, -20, y, 800 - k * 60, 40, 0.24 + 0.05 * k, 8); R(c, 1140 + k * 60, y, 900, 40, 0.24 + 0.05 * k, 8)


def ice(c):
    """a frozen lake"""
    Z.sky(c, 470, 0.12, 0.66, None, 15, 26); R(c, -20, 466, W + 40, 640, 0.84, 7); r = random.Random(8)
    for k in range(13):
        x, y = r.uniform(0, W), r.uniform(500, 1040); a = r.uniform(-0.5, 0.5)
        for m in range(5):
            x1, y1 = x + r.uniform(60, 190) * math.cos(a), y + 60 * math.sin(a); brush(c, [(x, y), ((x + x1) / 2, (y + y1) / 2 + 5), (x1, y1)], 5, g(0.25), salt=k * 9 + m); x, y = x1, y1; a += r.uniform(-0.9, 0.9)
    shape(c, [(-40, 470), (200, 440), (420, 466), (420, 480), (-40, 490)], g(0.16), 6)
    for k in range(30):
        x, y = r.uniform(0, W), r.uniform(520, 1060); shape(c, [(x, y), (x + 60, y - 12), (x + 150, y), (x + 70, y + 10)], g(0.97), 0, salt=k)


def graves(c):
    Z.sky(c, 560, 0.05, 0.40, None, 17, 26)
    for x, L in ((170, 190), (1760, 220), (480, 100)):
        PL.tree(c, x, 640, L, -1.57, 34 if L > 150 else 18)
    shape(c, [(-60, 600), (500, 570), (1200, 600), (1980, 566), (1980, 1140), (-60, 1140)], g(0.20), 8); r = random.Random(6)
    for k in range(13):
        x, y = 60 + k * 152, 690 + 40 * (k % 2); s = 0.62 + 0.1 * (k % 2); shape(c, [(x - 46 * s, y), (x - 46 * s, y - 90 * s), (x, y - 130 * s), (x + 46 * s, y - 90 * s), (x + 46 * s, y)], g(0.50), 6)
    Z.weeds(c, 130, 12, 760, ((-20, 1940),), (0.05, 0.42))


def chalk(c):
    PL.grad(c, 0, 0, 0, H, 0.2, 0.12); R(c, 90, 50, 1740, 900, 0.10, 14); r = random.Random(9)
    for x, y, w, h in ((70, 30, 1780, 30), (70, 940, 1780, 36), (70, 30, 30, 940), (1822, 30, 30, 940)):
        R(c, x, y, w, h, 0.45, 7)
    for k in range(50):
        x, y = r.uniform(140, 1600), r.uniform(90, 900); brush(c, [(x, y), (x + 90, y + r.uniform(-14, 14)), (x + 200, y)], 15, g(0.15), alpha=0.5, salt=k)
    [R(c, 300 + k * 130, 924, 70, 16, 0.95, 4) for k in range(3)]


def tent_camp(c):
    Z.sky(c, 620, 0.06, 0.4, None, 19); R(c, -20, 616, W + 40, 500, 0.18, 8)


def bedroom(c):
    """a hospital room at night, the window wide open"""
    PL.grad(c, 0, 0, 0, 780, 0.12, 0.30); R(c, -20, 540, W + 40, 240, 0.22, 6); R(c, -20, 776, W + 40, 340, 0.15, 8); R(c, 1120, 110, 460, 560, 0.03, 12); c.save(); c.rectangle(1128, 118, 444, 544); c.clip(); Z.sky(c, 640, 0.03, 0.4, (1440, 230, 42), 3, 12); shape(c, [(1100, 560), (1300, 530), (1600, 560), (1600, 700), (1100, 700)], g(0.07), 6); c.restore()
    for q, x in ((-1, 1110), (1, 1590)):
        poly(c, [(x, 110), (x + q * 190, 60), (x + q * 190, 730), (x, 670)], 0.45, 9); poly(c, [(x + q * 26, 140), (x + q * 164, 104), (x + q * 164, 680), (x + q * 26, 640)], 0.08, 6)
    for k in range(13):
        brush(c, [(960 + (k - 6) * 150, 780), (960 + (k - 6) * 330, 1090)], 5, g(0.06), taper=0.02)


def rails_map(c, t, d, dots, names=True):
    """the line from Cleveland to Pittsburgh"""
    c.save(); c.translate(960, 560); c.scale(0.93, 0.93); R(c, -840, -470, 1680, 940, 0.88, 10); r = random.Random(2)
    shape(c, [(-834, -464), (200, -464), (20, -380), (-240, -300), (-520, -220), (-834, -180)], g(0.34), 9); text(c, "LAKE ERIE", -560, -350, 56, g(0.95), "Courier Prime", "center", True)
    for k in range(16):
        y = -160 + k * 40; brush(c, [(-820 + 20 * k, y + 10 * math.sin(k)), (0, y + 20 * math.sin(k * 2)), (820, y)], 3, g(0.74), taper=0.1, salt=k)
    brush(c, [(300, -464), (306, 0), (300, 464)], 6, g(0.35), taper=0.02); text(c, "OHIO", 60, 420, 50, g(0.4), "Courier Prime", "center", True); text(c, "PENNSYLVANIA", 580, 420, 50, g(0.4), "Courier Prime", "center", True)
    P = I.curve([(-470, -170), (-300, -60), (-60, -30), (160, 40), (400, 30), (520, 150), (640, 290)], False, 14)
    c.move_to(*P[0]); [c.line_to(*q) for q in P[1:]]; c.set_source_rgb(*g(0.08)); c.set_line_width(13); c.stroke()
    for k in range(2, len(P) - 1, 2):
        (x, y), (x1, y1) = P[k], P[k + 1]; a = math.atan2(y1 - y, x1 - x) + 1.57; brush(c, [(x - 20 * math.cos(a), y - 20 * math.sin(a)), (x, y), (x + 20 * math.cos(a), y + 20 * math.sin(a))], 7, g(0.08), taper=0.02)
    for x, y, n, al in ((-470, -170, "CLEVELAND", (40, -10)), (400, 30, "NEW CASTLE", (-30, -44)), (640, 290, "PITTSBURGH", (-250, 76))):
        c.arc(x, y, 22, 0, 7); c.set_source_rgb(*g(0.05)); c.fill(); c.arc(x, y, 9, 0, 7); c.set_source_rgb(*g(0.95)); c.fill(); text(c, n, x + al[0], y + al[1], 56, g(0.05), "Anton")
    for k, (x, y) in enumerate(dots):
        u = ease((t - d * (0.22 + 0.5 * k / max(1, len(dots)))) / 0.2)
        if u > 0:
            light(c, x, y, 90, RED, 0.5 * u); c.arc(x, y, 17 * (2 - u), 0, 7); c.set_source_rgb(*RED); c.fill()
    c.restore()


def fire(c, x, y, w, h, t, seed=1):
    """grey flames with a white heart"""
    for layer, (k, v, n) in enumerate(((1.0, 0.34, 8), (0.72, 0.64, 7), (0.42, 0.99, 6))):
        for i in range(n):
            q = random.Random(int(t * 10) * 31 + i * 7 + layer * 101 + seed); u = i / (n - 1) - 0.5; px = x + u * w * (0.55 + 0.45 * k); hh = h * k * q.uniform(0.6, 1.1) * (1 - 1.1 * abs(u)); b = w / n * 0.95; s = q.uniform(-0.7, 0.7) * b
            shape(c, [(px - b * 0.7, y + 12), (px - b, y - hh * 0.25), (px - b * 0.45 + s * 0.3, y - hh * 0.6), (px + s, y - hh), (px + b * 0.35 + s * 0.3, y - hh * 0.55), (px + b, y - hh * 0.22), (px + b * 0.7, y + 12)], g(v), 0, salt=i)
