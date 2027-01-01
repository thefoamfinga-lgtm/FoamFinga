"""Widescreen places and things (1920x1080)."""
import math, random

from .. import ink as I, kit as K, places as PL, stock as S
from ..ink import brush, g, light, person, shape
from ..wide import RED, ease, text

W, H = 1920, 1080
R = lambda c, x, y, w, h, v, lw=6, **k: shape(c, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], g(v), lw, smooth=False, **k)


def sky(c, y1=620, v0=0.03, v1=0.34, moon=None, seed=4, clouds=26):
    PL.grad(c, 0, 0, 0, y1, v0, v1); r = random.Random(seed)
    if moon:
        x, y, q = moon; PL.blob(c, x, y, q * 5, 0.8, 0.45); c.arc(x, y, q, 0, 7); c.set_source_rgb(*g(0.97)); c.fill()
    for _ in range(clouds):
        PL.blob(c, r.uniform(-100, W + 100), r.uniform(0.05, 0.85) * y1, r.uniform(160, 420), r.choice((0.0, 0.0, 0.55)), r.uniform(0.15, 0.35), r.uniform(0.14, 0.30))


def skyline(c, y=600, v=0.10, seed=12):
    """Cleveland in the thirties: chimneys, one tower"""
    r = random.Random(seed); x = -40
    while x < W + 40:
        w, h = r.uniform(50, 120), r.uniform(40, 150); R(c, x, y - h, w, h, v, 5, salt=int(x))
        for _ in range(4):
            c.rectangle(x + r.uniform(8, w - 14), y - r.uniform(14, h - 10), 8, 11); c.set_source_rgb(*g(0.75)); c.fill()
        if r.random() < 0.28:
            R(c, x + w * 0.3, y - h - 110, 22, 112, v * 0.8, 5); S.smoke(c, x + w * 0.3 + 11, y - h - 112, 40, 210, 0, 0.5, 10, int(x) % 9 + 1, 0.5, 0.35)
        x += w + r.uniform(0, 16)
    shape(c, [(1240, y), (1240, y - 200), (1262, y - 200), (1262, y - 300), (1284, y - 322), (1296, y - 380), (1302, y - 430), (1308, y - 380), (1320, y - 322), (1342, y - 300), (1342, y - 200), (1364, y - 200), (1364, y)], g(v * 1.5), 6, smooth=False)


def room(c, wall=0.24, floor=0.16, hy=760, panel=True):
    """a hotel room: wallpaper, panelling, a curtained window, one lamp"""
    PL.grad(c, 0, 0, 0, hy, wall * 0.5, wall); c.rectangle(0, hy, W, H - hy); c.set_source_rgb(*g(floor)); c.fill()
    for k in range(25):
        x = k * 80; brush(c, [(x, 0), (x + 2, hy * 0.5), (x, hy)], 5, g(wall * 0.45), taper=0.02, salt=k)
        for j in range(6):
            shape(c, [(x + 40, 60 + j * 120), (x + 52, 78 + j * 120), (x + 40, 100 + j * 120), (x + 28, 78 + j * 120)], g(wall * 1.5), 2, smooth=False, salt=j)
    if panel:
        R(c, -20, hy - 150, W + 40, 150, wall * 0.7, 6); [R(c, 20 + k * 190, hy - 128, 150, 104, wall * 0.9, 5) for k in range(11)]; R(c, -20, hy - 166, W + 40, 22, wall * 1.5, 5)
    for k in range(7):
        brush(c, [(960 + (k - 3) * 180, hy), (960 + (k - 3) * 560, H)], 5, g(0.05), taper=0.02)


def hotel_room(c):
    room(c); PL.window(c, 1330, 130, 300, 380, 0.02, (1, 1), 0.36); PL.curtain(c, 1270, 90, 150, 540, 1, 0.30); PL.curtain(c, 1540, 90, 150, 540, -1, 0.30); R(c, 150, 120, 300, 560, 0.30, 8); R(c, 180, 152, 110, 230, 0.20, 5); R(c, 310, 152, 110, 230, 0.20, 5); R(c, 180, 410, 110, 240, 0.20, 5); R(c, 310, 410, 110, 240, 0.20, 5); c.arc(424, 410, 13, 0, 7); c.set_source_rgb(*g(0.8)); c.fill()


def hang_lamp(c, x=960, y=170, s=1.0, a=0.8):
    brush(c, [(x, -20), (x + 2, y / 2), (x, y - 40 * s)], 7, g(0.3), taper=0.02); shape(c, [(x - 30 * s, y - 50 * s), (x + 30 * s, y - 50 * s), (x + 120 * s, y + 20 * s), (x - 120 * s, y + 20 * s)], g(0.20), 7, smooth=False); c.save(); c.scale(1, 0.25); c.arc(x, (y + 22 * s) * 4, 108 * s, 0, 7); c.restore(); c.set_source_rgb(*g(0.97)); c.fill(); light(c, x, y + 120 * s, 900 * s, (1, 1, 0.94), a)


def table(c, y=760, x0=420, x1=1500, v=0.34):
    shape(c, [(x0, y), (x1, y), (x1 + 120, y + 110), (x0 - 120, y + 110)], g(v), 8, smooth=False); R(c, x0 - 120, y + 110, x1 - x0 + 240, 34, v * 0.6, 7)
    for x in (x0 - 60, x1 + 20):
        R(c, x, y + 144, 40, 300, v * 0.5, 6)


def chair_back(c, x, y, s, v=0.16):
    c.save(); c.translate(x, y); c.scale(s, s)
    for q in (-1, 1):
        R(c, q * 150 - 14, -60, 28, 760, v, 6)
    for k in range(3):
        R(c, -150, -30 + 110 * k, 300, 44, v * 1.3, 6)
    c.restore()


def front(c):
    """the hotel at night, one window lit"""
    sky(c, H, 0.02, 0.12, seed=8); R(c, 330, 90, 1260, 1100, 0.17, 9); R(c, 290, 60, 1340, 46, 0.26, 8)
    r = random.Random(3)
    for j in range(7):
        for k in range(10):
            x, y = 400 + k * 116, 150 + j * 138
            if (j, k) != (3, 5):
                R(c, x, y, 66, 92, 0.03 if r.random() < 0.9 else 0.20, 5, salt=j * 10 + k); brush(c, [(x, y + 46), (x + 33, y + 46), (x + 66, y + 46)], 5, g(0.24), taper=0.02); R(c, x - 8, y + 94, 82, 12, 0.28, 4)
    for k in range(90):
        x, y = r.uniform(340, 1570), r.uniform(110, 1070); R(c, x, y, 40, 14, r.choice((0.10, 0.24)), 0)
    sk = [(-20, 1090), (-20, 640), (180, 620), (200, 1090)], [(1700, 1090), (1710, 540), (1940, 560), (1940, 1090)]; [shape(c, p, g(0.06), 7, smooth=False) for p in sk]


def lit_window(c, t, d):
    x, y = 400 + 5 * 116, 150 + 3 * 138; R(c, x, y, 66, 92, 0.98, 5); light(c, x + 33, y + 46, 330, (1, 1, 0.9), 0.55); a = 6 * math.sin(t * 0.9); shape(c, [(x + 22 + a, y + 92), (x + 20 + a, y + 62), (x + 28 + a, y + 54), (x + 27 + a, y + 38), (x + 36 + a, y + 32), (x + 45 + a, y + 38), (x + 44 + a, y + 54), (x + 54 + a, y + 62), (x + 54 + a, y + 92)], g(0.04), 2); brush(c, [(x + 33, y), (x + 33, y + 46), (x + 33, y + 92)], 5, g(0.2), taper=0.02); brush(c, [(x, y + 46), (x + 33, y + 46), (x + 66, y + 46)], 5, g(0.2), taper=0.02)


def polygraph(c, x, y, s, t, wild=0.0, col=None, L=46):
    """a wooden case, a paper strip that runs, three pens"""
    c.save(); c.translate(x, y); c.scale(s, s); shape(c, [(-430, 150), (430, 150), (470, 250), (-470, 250)], g(0.20), 8, smooth=False); R(c, -430, -190, 860, 350, 0.30, 9); R(c, -396, -160, 560, 290, 0.93, 6); r = random.Random(5)
    c.save(); c.rectangle(-396, -160, 560, 290); c.clip()
    for k in range(9):
        q = -396 + ((k * 70 - t * 90) % 630); brush(c, [(q, -160), (q, 0), (q, 130)], 3, g(0.72), taper=0.02)
    for m, (yy, am, f) in enumerate(((-100, 20, 5.0), (-14, 12, 9.0), (76, 16, 3.2))):
        p = []
        for k in range(L * 2):
            u = k / (L * 2 - 1); z = t * 1.35 - (1 - u) * 4.2; w = wild * max(0.0, math.sin(z * 2.1 + m)) ** 2 * 3.0; p.append((-396 + 560 * u, yy + am * (1 + w) * math.sin(z * f) * (0.7 + 0.3 * math.sin(z * 1.7 + m)) + am * w * 0.8 * math.sin(z * 23 + m)))
        c.move_to(*p[0]); [c.line_to(*q) for q in p[1:]]; c.set_source_rgb(*(col if col and m == 1 else g(0.05))); c.set_line_width(5 if m != 1 else 7); c.stroke(); brush(c, [(300, yy - 16), (236, yy - 8), p[-1]], 9, g(0.15), taper=0.1); c.arc(304, yy - 16, 14, 0, 7); c.set_source_rgb(*g(0.6)); c.fill()
    c.restore()
    for k in range(3):
        c.arc(300, -96 + k * 88, 34, 0, 7); c.set_source_rgb(*g(0.12)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(6); c.stroke(); brush(c, [(300, -96 + k * 88), (316, -116 + k * 88)], 7, g(0.8), taper=0.05)
    c.restore()


def man_back(c, who, x, y, s, **k):
    person(c, who, x, y, s, "back", legs=False, **k)


def corridor(c):
    """a hospital corridor, doors on both sides"""
    PL.grad(c, 0, 0, 0, H, 0.10, 0.22); vx, vy = 960, 470; shape(c, [(0, 0), (W, 0), (vx + 150, vy - 130), (vx - 150, vy - 130)], g(0.30), 6, smooth=False); shape(c, [(0, H), (W, H), (vx + 150, vy + 190), (vx - 150, vy + 190)], g(0.34), 6, smooth=False); R(c, vx - 150, vy - 130, 300, 320, 0.50, 7); R(c, vx - 70, vy - 60, 140, 250, 0.86, 6)
    for q in (-1, 1):
        shape(c, [(vx + q * 960, 0), (vx + q * 150, vy - 130), (vx + q * 150, vy + 190), (vx + q * 960, H)], g(0.20), 7, smooth=False)
        for u0, u1 in ((0.10, 0.30), (0.42, 0.56), (0.66, 0.76), (0.84, 0.90)):
            f = lambda u, k: (vx + q * (960 + (150 - 960) * u), (vy - 130) * u + (H + (vy + 190 - H) * u - (0 + (vy - 130) * u)) * k); shape(c, [f(u0, 0.28), f(u1, 0.28), f(u1, 1.0), f(u0, 1.0)], g(0.10), 7, smooth=False); shape(c, [f(u0 + 0.02, 0.36), f(u1 - 0.02, 0.36), f(u1 - 0.02, 0.56), f(u0 + 0.02, 0.56)], g(0.40), 5, smooth=False)
    for k in range(7):
        u = k / 7; y = H + (vy + 190 - H) * u ** 0.55; brush(c, [(0, y), (vx, y), (W, y)], 5, g(0.08), taper=0.02)
    for u in (0.05, 0.4, 0.68, 0.85):
        w = 300 * (1 - u) + 40; y = (vy - 130) * u; R(c, vx - w / 2, y + 6, w, 30 * (1 - u) + 5, 0.98, 4)


def board(c):
    """the evidence wall"""
    PL.grad(c, 0, 0, 0, H, 0.10, 0.20); R(c, 40, 30, 1840, 1020, 0.13, 12); r = random.Random(2)
    for _ in range(420):
        x, y = r.uniform(60, 1860), r.uniform(50, 1030); brush(c, [(x, y), (x + r.uniform(4, 16), y + r.uniform(-5, 5))], 3, g(r.choice((0.06, 0.24))), taper=0.2)
    for x, y, w, h in ((30, 20, 1860, 26), (30, 1034, 1860, 26), (30, 20, 26, 1040), (1864, 20, 26, 1040)):
        R(c, x, y, w, h, 0.34, 6)


def pin(c, x, y, col=RED):
    c.arc(x, y, 15, 0, 7); c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(5); c.stroke(); c.arc(x - 5, y - 5, 4, 0, 7); c.set_source_rgb(1, 1, 1); c.fill()


def card(c, x, y, w, h, tilt=0.0, v=0.93):
    c.save(); c.translate(x, y); c.rotate(tilt); shape(c, [(-w / 2 + 12, -h / 2 + 16), (w / 2 + 12, -h / 2 + 16), (w / 2 + 12, h / 2 + 16), (-w / 2 + 12, h / 2 + 16)], g(0.02), 0, smooth=False); R(c, -w / 2, -h / 2, w, h, v, 7)


def string(c, pts, u=1.0, col=RED):
    n = len(pts) - 1; c.move_to(*pts[0]); z = u * n
    for k in range(n):
        q = max(0.0, min(1.0, z - k))
        if q > 0:
            (x0, y0), (x1, y1) = pts[k], pts[k + 1]; c.line_to(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q)
    c.set_source_rgb(*col); c.set_line_width(6); c.stroke()


def silhouette(c, who, x, y, s, v=0.03):
    c.push_group(); hide, I.HIDE[0] = I.HIDE[0], False; L, I.LIGHTS[0] = I.LIGHTS[0], None; person(c, who, x, y, s, legs=False); I.HIDE[0], I.LIGHTS[0] = hide, L; p = c.pop_group(); c.set_source_rgb(v, v, v); c.mask(p)


def run_set(c):
    """Kingsbury Run: rails in a deep cut, weeds, huts, the city above"""
    sky(c, 560, 0.03, 0.36, (330, 170, 46), 6); skyline(c, 560, 0.10); shape(c, [(-60, 600), (300, 560), (700, 590), (960, 640), (1300, 585), (1640, 555), (1980, 600), (1980, 1140), (-60, 1140)], g(0.15), 8); shape(c, [(-60, 600), (360, 575), (760, 700), (700, 1140), (-60, 1140)], g(0.22), 8); shape(c, [(1980, 600), (1560, 570), (1180, 700), (1260, 1140), (1980, 1140)], g(0.20), 8)
    for x0, x1 in ((930, 720), (954, 860), (975, 1060), (996, 1200)):
        brush(c, [(x0, 660), ((x0 + x1) / 2, 840), (x1, 1120)], 13, g(0.75), taper=0.1)
    for k in range(13):
        u = (k / 12) ** 1.8; y = 668 + u * 440; w = 36 + u * 260; brush(c, [(960 - w, y), (960, y + 2), (960 + w, y)], 5 + 15 * u, g(0.07), taper=0.02)
    weeds(c, 150, 2)


def weeds(c, n=150, seed=2, y0=700, xs=((-20, 720), (1210, 1940)), v=(0.05, 0.42)):
    r = random.Random(seed)
    for k in range(n):
        x = r.uniform(*r.choice(xs)); y = r.uniform(y0, 1080); q = 30 + 90 * (y - 600) / 480; b = r.uniform(-0.4, 0.4); brush(c, [(x, y), (x + b * q * 0.5, y - q * 0.6), (x + b * q, y - q)], 7, g(r.choice(v)), salt=k, taper=0.9)


def hill(c):
    """the slope called Jackass Hill, seen from the side"""
    sky(c, 470, 0.08, 0.50, None, 3, 30); skyline(c, 470, 0.20, 5); R(c, -20, 466, W + 40, 640, 0.17, 7)
    for k in range(3):                                        # the rails far below
        brush(c, [(560, 560 + k * 74), (1200, 600 + k * 96), (1980, 636 + k * 122)], 8 + 3 * k, g(0.62), taper=0.05); brush(c, [(560, 582 + k * 78), (1200, 626 + k * 100), (1980, 668 + k * 126)], 8 + 3 * k, g(0.62), taper=0.05)
    for k in range(34):
        x = 640 + k * 42; brush(c, [(x, 556 + (x - 560) * 0.05), (x + 26, 606 + (x - 560) * 0.07)], 6, g(0.05), taper=0.05)
    for k, (x, w) in enumerate(((1120, 230), (1372, 230), (1624, 250))):
        R(c, x, 560 + k * 12, w, 92, 0.11, 7); R(c, x + 90, 576 + k * 12, 52, 76, 0.05, 5); [(c.arc(x + 36 + q * (w - 72), 660 + k * 12, 17, 0, 7), c.set_source_rgb(*g(0.05)), c.fill_preserve(), c.set_source_rgb(*g(0.5)), c.set_line_width(4), c.stroke()) for q in (0, 1)]
    shape(c, [(-60, 300), (260, 320), (620, 420), (1020, 660), (1420, 860), (1980, 920), (1980, 1140), (-60, 1140)], g(0.26), 9); r = random.Random(7)
    for k in range(190):
        x = r.uniform(-20, 1940); top = 300 + 0.00016 * max(0, x - 100) ** 2 if x < 1000 else min(905, 470 + (x - 200) * 0.34); y = r.uniform(min(top + 60, 1060), 1075); q = r.uniform(26, 92); b = r.uniform(-0.3, 0.5); brush(c, [(x, y), (x + b * q * 0.5, y - q * 0.6), (x + b * q, y - q)], 7, g(r.choice((0.06, 0.46, 0.14))), salt=k, taper=0.9)


def hill_night(c):
    """the same slope in the dark"""
    hill(c); c.rectangle(0, 0, W, H); c.set_source_rgba(0, 0, 0.01, 0.62); c.fill(); PL.blob(c, 1500, 180, 260, 0.8, 0.4); c.arc(1500, 180, 44, 0, 7); c.set_source_rgb(*g(0.9)); c.fill()


def boy(c, x, y, s, t, flip=1, v=0.03, run=True):
    """a running boy, only an outline"""
    c.save(); c.translate(x, y - (14 * abs(math.sin(t * 9)) if run else 0)); c.scale(s * flip, s); a = math.sin(t * 9) if run else 0.12; c.arc(0, -210, 30, 0, 7); c.set_source_rgb(*g(v)); c.fill(); shape(c, [(-44, -232), (0, -250), (52, -228), (40, -218), (-34, -216)], g(v), 0); shape(c, [(-24, -176), (26, -176), (30, -80), (-26, -80)], g(v), 0)
    for q in (-1, 1):
        I.limb(c, [(0, -90), (q * a * 40 + 8, -48), (q * a * 66 - 10, 0)], 27, 17, g(v), 3 + q, 0); I.limb(c, [(0, -162), (q * -a * 40, -128), (q * -a * 58 + 20, -104)], 19, 12, g(v), 5 + q, 0)
    c.restore()


def tiled(c):
    """the room nobody found"""
    PL.grad(c, 0, 0, 0, 700, 0.05, 0.26); 
    for j in range(10):
        for k in range(23):
            x = k * 88 - 44 * (j % 2); R(c, x, j * 74 - 20, 86, 72, 0.24 + 0.05 * ((j * 7 + k * 5) % 3), 4, salt=j * 30 + k)
    shape(c, [(-20, 700), (1940, 700), (1940, 1100), (-20, 1100)], g(0.20), 8, smooth=False)
    for k in range(13):
        brush(c, [(960 + (k - 6) * 150, 700), (960 + (k - 6) * 330, 1090)], 5, g(0.07), taper=0.02)
    for y in (760, 840, 950):
        brush(c, [(-20, y), (960, y), (1940, y)], 5, g(0.07), taper=0.02)
    c.save(); c.translate(960, 1000); c.scale(1, 0.32); c.arc(0, 0, 74, 0, 7); c.restore(); c.set_source_rgb(*g(0.03)); c.fill_preserve(); c.set_source_rgb(*g(0.5)); c.set_line_width(6); c.stroke(); R(c, 1500, 150, 290, 560, 0.10, 9); R(c, 1510, 160, 200, 550, 0.30, 7); c.arc(1690, 440, 12, 0, 7); c.set_source_rgb(*g(0.8)); c.fill()


def print_(c, x, y, s, u=1.0, v=0.06, seed=3):
    """a fingerprint"""
    r = random.Random(seed); c.save(); c.translate(x, y); c.scale(s, s)
    for k in range(int(11 * u)):
        q = 14 + k * 13; p = [(q * 0.72 * math.cos(a), -q * 0.98 * math.sin(a) + 10 + (30 if a < 0 or a > math.pi else 0) * (k / 11)) for a in [(-0.5 + 4.15 * m / 16) for m in range(17)]]; p = [(x_ + r.uniform(-1.5, 1.5), y_ + r.uniform(-1.5, 1.5)) for x_, y_ in p]; brush(c, p, 7, g(v), taper=0.1, salt=k)
    c.restore()


def map_(c, t, d, hot=True):
    """Cleveland, 1938: the lake, the river, the Run"""
    c.save(); c.translate(960, 540); c.rotate(-0.008); R(c, -800, -470, 1600, 940, 0.88, 10); r = random.Random(4)
    for k in range(12):
        y = -210 + k * 62; brush(c, [(-790, y + 40), (0, y + r.uniform(-14, 14)), (790, y - 34)], 7, g(0.62), taper=0.02, salt=k)
    for k in range(20):
        x = -760 + k * 82; brush(c, [(x, -230), (x + 26, 120), (x + 50, 462)], 7, g(0.62), taper=0.02, salt=k + 20)
    shape(c, [(-794, -464), (794, -464), (794, -330), (560, -300), (250, -268), (-60, -214), (-330, -206), (-560, -170), (-794, -160)], g(0.34), 9); [brush(c, [(-700 + k * 210, -400 + 26 * (k % 3)), (-650 + k * 210, -412 + 26 * (k % 3)), (-600 + k * 210, -400 + 26 * (k % 3))], 6, g(0.7)) for k in range(7)]
    brush(c, [(-250, -214), (-290, -120), (-180, -60), (-280, 20), (-160, 90), (-230, 190), (-120, 270), (-170, 380), (-90, 466)], 42, g(0.34), taper=0.04)
    p = [(-196, 88), (-60, 60), (80, 92), (220, 60), (360, 110), (520, 190), (640, 300)]; u = ease((t - 0.3) / max(1.2, d * 0.45)); P = I.curve(p, False, 12); m = max(2, int(len(P) * u)); brush(c, p, 40, g(0.20), taper=0.1)
    if hot:
        c.move_to(*P[0]); [c.line_to(*q) for q in P[1:m]]; c.set_source_rgb(*RED); c.set_line_width(20); c.set_line_cap(1); c.stroke()
        light(c, P[m - 1][0], P[m - 1][1], 150, RED, 0.6)
    text(c, "LAKE ERIE", 260, -360, 62, g(0.95), "Courier Prime", "center", True); text(c, "DOWNTOWN", -470, -60, 44, g(0.12), "Courier Prime", "center", True)
    if u > 0.55:
        text(c, "KINGSBURY RUN", 300, 30, 74, tuple(0.72 * v for v in RED), "Anton", "center")
    c.restore()
