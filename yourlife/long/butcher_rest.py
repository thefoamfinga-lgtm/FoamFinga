"""Case file 1, shots 21 to 90 (the sources are in butcher_long.py)."""
import math, random

from .. import crime as X, ink as I, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape
from ..wide import RED, ease, text
from . import sets as Z, sets2 as Y

DARK = tuple(0.76 * v for v in RED)
C = {
    "ness": dict(hair="slick", hair_v=0.12, tone=0.88, top=0.34, pants=0.16, jaw=0.98, age=0.25, bags=0.8, brow=11, collar=False),
    "man": dict(hair="short", hair_v=0.26, tone=0.78, top=0.20, pants=0.14, jaw=1.10, cheek=1.06, age=0.8, bags=1.4, build=1.14),
    "fronek": dict(hair="short", hair_v=0.10, tone=0.80, top=0.30, pants=0.2, jaw=0.9, cheek=0.90, age=0.6, bags=1.3, stubble=True, build=0.84),
    "cowles": dict(hair="bald", hair_v=0.75, tone=0.88, top=0.42, pants=0.2, jaw=0.92, cheek=0.9, age=1.0, bags=1.2, brow=8, build=0.86),
    "sheriff": dict(hair="short", hair_v=0.5, tone=0.84, top=0.30, pants=0.1, jaw=1.14, cheek=1.1, age=0.7, bags=0.9, build=1.16),
    "dolezal": dict(hair="short", hair_v=0.34, tone=0.80, top=0.42, pants=0.24, jaw=1.04, age=0.8, bags=1.3, mustache=True, build=0.98),
    "merylo": dict(hair="slick", hair_v=0.16, tone=0.82, top=0.28, pants=0.12, jaw=1.10, age=0.5, bags=1.1, brow=12, collar=False, build=1.02),
    "gerber": dict(hair="slick", hair_v=0.22, tone=0.90, top=0.92, pants=0.3, jaw=0.92, age=0.45, bags=0.7, brow=9, build=0.9),
    "prof": dict(hair="bald", hair_v=0.5, tone=0.86, top=0.55, pants=0.3, jaw=0.9, age=0.8, bags=0.8, mustache=True, build=0.9),
    "a": dict(hair="short", hair_v=0.10, tone=0.82, top=0.30, jaw=0.95, age=0.3), "b": dict(hair="long", hair_v=0.10, tone=0.84, top=0.4, jaw=0.9, age=0.4, build=0.88, collar=False), "c": dict(hair="bald", hair_v=0.3, tone=0.8, top=0.26, jaw=1.05, age=0.7),
    "cop": dict(hair="short", hair_v=0.10, tone=0.80, top=0.12, pants=0.08, jaw=1.06, age=0.4),
}


def suited(c, k, x, y, s, m="calm", u=0.5, hat=False, v=0.28, **kw):
    person(c, C[k], x, y, s, legs=False, **kw, **S.mood(m, u))
    if not I.HIDE[0]:
        X.suit(c, x, y, s, v)
        if hat:
            X.fedora(c, x, y, s, kw.get("tilt", 0))


def alpha(c, u, f):
    if u > 0:
        c.push_group(); f(); c.pop_group_to_source(); c.paint_with_alpha(min(1, u))


def stamp(c, s, x, y, size=124, r=-0.1, u=1.0):
    if u > 0:
        from .. import kit as K
        w = K.text_width(c, s, size, "Anton", False) + 50; c.save(); c.translate(x, y); c.rotate(r); c.scale(2 - min(1, u), 2 - min(1, u)); c.set_source_rgb(*RED); c.set_line_width(size * 0.09); c.rectangle(-w / 2, -size * 0.66, w, size * 1.06); c.stroke(); text(c, s, 0, size * 0.28, size, RED, "Anton", "center"); c.restore()


def cross(c, x, y, r, u=1.0, w=26):
    for k, (a, b) in enumerate((((-r, -r), (r, r)), ((r, -r), (-r, r)))):
        q = max(0, min(1, u * 2 - k))
        if q > 0:
            brush(c, [(x + a[0], y + a[1]), (x + a[0] + (b[0] - a[0]) * q / 2, y + a[1] + (b[1] - a[1]) * q / 2), (x + a[0] + (b[0] - a[0]) * q, y + a[1] + (b[1] - a[1]) * q)], w, RED, taper=0.15)


def words(c, x, y, *lines, size=70, v=0.06, font="Anton"):
    for k, l in enumerate(lines):
        text(c, l, x, y + k * size * 1.24, size, v if isinstance(v, tuple) else g(v), font, "center", font != "Anton")


# ------------------------------------------------------------------ what we know
def polillo(c, t, d):
    Y.basket(c, 980, 960, 1.05); Y.basket(c, 1370, 990, 1.15, 0.46); Y.snow(c, t)


def last_name(c, t, d):
    for k, (x, a, b) in enumerate(((560, "EDWARD", "ANDRASSY"), (1360, "FLORENCE", "POLILLO"))):
        Z.card(c, x, 540, 600, 520, (-0.03, 0.025)[k]); words(c, 0, -40, a, b, size=128); c.restore(); Z.pin(c, x, 310)
    Z.string(c, [(560, 310), (1360, 310)], ease(t / 0.8))


def tattoo(c, t, d):
    X.tattoos(c, t, d, 660, 560, 0.86)
    for k, (s, y, r) in enumerate((("HELEN + PAUL", 260, 0.03), ("W.C.G.", 520, -0.03), ("J.D.", 780, 0.02))):
        alpha(c, ease((t - d * (0.42 + 0.19 * (k == 1) + 0.38 * (k == 2)) / 1.0) / 0.25) if k != 1 else ease((t - d * 0.50) / 0.25), lambda: (Z.card(c, 1420, y, 560, 190, r), words(c, 0, 30, s, size=74, font="Courier Prime"), c.restore(), Z.pin(c, 1420, y - 76)))


def fair(c, t, d):
    X.plaster(c, 960, 430, 1.0); light(c, 960, 420, 640, (1, 1, 0.94), 0.7)
    for k in range(13):
        x = 40 + k * 156 + 14 * math.sin(t * 0.8 + k * 2); y = 940 + 40 * (k % 2); Z.silhouette(c, C["abc"[k % 3]], x, y, 0.50 + 0.12 * (k % 2), 0.02)


def pond(c, t, d):
    for k, (x, s) in enumerate(((420, 0.95), (760, 0.84), (1180, 0.9))):
        a = 0.1 * math.sin(t * 1.4 + k); brush(c, [(x + 30, 700), (x + 150 + 40 * a, 800), (x + 280 + 90 * a, 900)], 11, g(0.6), taper=0.05); Z.silhouette(c, C["a"], x, 700, 0.52 * s, 0.02); X.fedora(c, x, 700, 0.52 * s, 0, False, 0.05)
        if k == 1:
            M.lantern(c, x - 70, 800, 0.7)
        for q in range(3):
            z = ((t * 0.5 + q / 3 + k * 0.2) % 1); c.save(); c.translate(x + 280 + 90 * a, 905); c.scale(1, 0.25); c.arc(0, 0, 20 + 130 * z, 0, 7); c.restore(); c.set_source_rgba(0.9, 0.9, 0.9, 0.7 * (1 - z)); c.set_line_width(5); c.stroke()


def clinic(c, t, d):
    Z.hang_lamp(c, 560, 120, 0.9, 0.5); Z.hang_lamp(c, 1360, 120, 0.9, 0.5)
    P = ("gerber", "cop", "prof", "ness", "merylo", "cowles", "a", "sheriff", "c", "prof")
    for r, (y, s, n) in enumerate(((430, 0.42, 11), (560, 0.55, 9), (740, 0.74, 7))):
        for k in range(n):
            x = 960 + (k - (n - 1) / 2) * (1780 / n) + 30 * (r % 2); q = P[(k * 3 + r * 4) % 10]; m = ("calm", "fear", "sick")[(k + r) % 3]
            if q == "cop":
                M.cop(c, C["cop"], x, y, s, m, 0.3, M.kepi, legs=False, look=(0.3 * math.sin(k), 0.1))
            else:
                suited(c, q, x, y, s, m, 0.3, v=0.2 + 0.05 * (k % 3), look=(0.5 * math.sin(k * 1.7 + r), 0.1))
    Z.table(c, 940, 260, 1660, 0.4)


def three_things(c, t, d):
    for k, (a, at) in enumerate((("1.  HE IS STRONG", 0.24), ("2.  HE KNOWS HOW A BODY IS PUT TOGETHER", 0.42), ("3.  HE HAS A PRIVATE PLACE TO WORK", 0.72))):
        u = max(0, min(1, (t - d * at) / (0.03 * len(a)))); s = a[:int(len(a) * u + 0.5)]
        if s:
            text(c, s, 190, 320 + k * 210, 88, g(0.95) if k < 2 else RED, "Anton")


def river(c, t, d):
    b = 8 * math.sin(t * 1.1); shape(c, [(560, 900 + b), (1160, 900 + b), (1080, 990 + b), (640, 990 + b)], g(0.16), 9, smooth=False); brush(c, [(566, 902 + b), (860, 906 + b), (1154, 902 + b)], 13, g(0.5), taper=0.02)
    for x in (740, 940):
        Z.silhouette(c, C["a"], x, 760 + b, 0.42, 0.02); X.fedora(c, x, 760 + b, 0.42, 0, False, 0.05)
    M.lantern(c, 1060, 850 + b, 0.9); Y.rain(c, t)


def dump(c, t, d):
    for k in range(4):
        light(c, 640 + 170 * k + 30 * math.sin(t + k * 2), 700 + 12 * (k % 2), 70, (1, 1, 0.9), 0.9); Z.silhouette(c, C["a"], 620 + 170 * k, 690, 0.13, 0.02)
    Z.man_back(c, C["ness"], 1500, 700, 1.25)
    u = ease((t - d * 0.62) / 0.5)
    if u > 0:
        c.save(); c.translate(900, 730); c.scale(1, 0.4); c.arc(0, 0, 330, -1.6, -1.6 + 6.3 * u); c.restore(); c.set_source_rgb(*RED); c.set_line_width(12); c.stroke()


def grid(c, t, d, names=True, red=(), gone=()):
    N = {0: "ANDRASSY", 2: "POLILLO", 7: "WALLACE?"}
    for k in range(12):
        r, q = divmod(k, 6); x, y = 300 + q * 264, 320 + r * 430; Z.card(c, x, y, 216, 350, 0.03 * math.sin(k * 2.3)); Z.R(c, -88, -156, 176, 220, 0.34 if k not in red else 0.5, 5)
        if k not in gone:
            c.save(); c.rectangle(-88, -156, 176, 220); c.clip(); Z.silhouette(c, C["abc"[(k * 2) % 3]], 0, 52, 0.50); c.restore()
        at = {0: 0.34, 2: 0.42, 7: 0.74}.get(k); on = names and at and t > d * at; text(c, N[k] if on else "?", 0, 132 if on else 150, 42 if on else 84, DARK if k == 7 or not on else g(0.05), "Anton", "center"); c.restore(); Z.pin(c, x, y - 160)


def two_names(c, t, d):
    grid(c, t, d)


def raid(c, t, d):
    for k in range(9):
        x = -260 + k * 190 + 300 * t / d; y = 820 + 26 * (k % 3); s = 0.50 + 0.05 * (k % 3); b = 8 * abs(math.sin(t * 4 + k)); Z.silhouette(c, C["cop"], x, y - b, s, 0.03); M.kepi(c, x, y - b, s, 0, False)
        if k % 2 == 0:
            X.torch(c, x + 60, y + 90 - b, 0.42, -0.08 + 0.10 * math.sin(t * 1.3 + k), L=620, w=0.13)


def burn(c, t, d):
    u = ease(t / (d * 0.5))
    for x, y, w, h in ((240, 740, 380, 520), (690, 700, 300, 420), (1120, 720, 340, 480), (1600, 760, 420, 600)):
        Y.fire(c, x, y, w, h * (0.35 + 0.65 * u), t, int(x)); light(c, x, y - h * 0.3, 620, (1, 0.96, 0.9), 0.8); S.smoke(c, x, y - h * 0.7, 90, 420, t, 0.3, 12, int(x) % 7 + 1, 0.4, 0.4)
    for k in range(7):
        x = 330 + k * 210 + 60 * t / d; Z.silhouette(c, C["abc"[k % 3]], x, 900 + 22 * (k % 2), 0.46, 0.015)


def torn(c, t, d):
    u = ease((t - d * 0.62) / 0.35)
    def page(c):
        Z.R(c, -460, -430, 920, 900, 0.92, 10); text(c, "EDITORIAL", 0, -320, 74, g(0.10), "Courier Prime", "center", True); [brush(c, [(-420, y), (0, y + 1), (420, y)], 5, g(0.2), taper=0.02) for y in (-290, -278)]; text(c, "ELIOT NESS", 0, -110, 190, g(0.04), "Anton", "center"); r = random.Random(4)
        for q in range(3):
            for k in range(17):
                x = -416 + q * 288; y = -50 + k * 28; brush(c, [(x, y), (x + 120, y + 1), (x + (250 if r.random() < 0.8 else 140), y)], 8, g(0.5), taper=0.02, salt=q * 20 + k)
    zig = [(20 * (-1) ** k, -440 + k * 46) for k in range(21)]
    for q in (-1, 1):
        c.save(); c.translate(960 + q * 90 * u, 540 + 40 * u); c.rotate(-0.03 + q * 0.10 * u); I.trace(c, zig + [(q * 600, 500), (q * 600, -460)]); c.clip(); page(c); c.restore()


def stops(c, t, d):
    for k, x in enumerate((420, 860)):
        X.tag(c, x, 420, 0.95, "No.", str(11 + k), None, 0.05 * math.sin(t * 1.2 + k))
    u = ease((t - d * 0.22) / 0.4); a = 0.07 * math.sin(t * 1.5 + 2); c.save(); c.translate(1380, 180); c.rotate(a); brush(c, [(0, -200), (3, -60), (0, 60)], 8, g(0.6), taper=0.02); c.arc(0, 90, 34, -1.3, 2.6); c.set_source_rgb(*g(0.75)); c.set_line_width(11); c.stroke(); c.restore()
    alpha(c, ease((t - d * 0.72) / 0.3), lambda: text(c, "?", 1380, 620, 360, RED, "Anton", "center"))


# ------------------------------------------------------------------ chapter pages
def chapter(num, lines, prop):
    def f(c, t, d):
        u = ease(t / 0.45); c.save(); c.translate(-90 * (1 - u), 0)
        if num:
            text(c, "THEORY", 200, 330, 92, g(0.85), "Courier Prime", bold=True); text(c, str(num), 190, 830, 560, RED, "Anton")
        x = 560 if num else 190
        for k, l in enumerate(lines):
            text(c, l, x, 560 + k * 200 - 60 * (len(lines) - 1), 168, g(0.97), "Anton")
        c.restore(); prop(c, t, d)
    return f


def black(c):
    PL.grad(c, 0, 0, 0, Z.H, 0.03, 0.10)
    for k in range(60):
        a = k * 6.283 / 60; brush(c, [(1500 + 420 * math.cos(a), 560 + 420 * math.sin(a)), (1500 + 900 * math.cos(a), 560 + 900 * math.sin(a)), (1500 + 1700 * math.cos(a), 560 + 1700 * math.sin(a))], 9, g(0.16), salt=k)


def pages4(c, t, d):
    for k in range(4):
        Z.card(c, 1500 + (k - 1.5) * 70, 560 + 24 * k, 300, 440, -0.24 + 0.15 * k); text(c, str(k + 1), 0, 90, 280, DARK, "Anton", "center"); c.restore()


def few(c, t, d):
    for k, (x, s) in enumerate(((1300, 0.8), (1700, 0.78), (1500, 0.95))):
        light(c, x, 440, 300, (1, 1, 1), 0.35); Z.silhouette(c, C["cab"[k]], x, 620 + 60 * (k == 2), s, 0.0)


def wagon(c, t, d):
    c.save(); c.rectangle(1390, 0, 600, 1080); c.clip(); Y.train(c, 1420, 800, 0.95, 2, (0,), 0.24, 0); c.restore()


# ------------------------------------------------------------------ theory 1
def sweeney(c, t, d):
    suited(c, "man", 760, 640, 1.30, "calm", 0.6, v=0.34, look=(0.7 - 0.7 * ease((t - d * 0.45) / 0.4), 0.05)); 


def old_life(c, t, d):
    """on a table: the war, the bottle, the ring"""
    def soldier(c):
        PL.grad(c, -300, -360, -300, 360, 0.55, 0.25); poly = [(-260, 120), (-60, -200), (200, 120)]; shape(c, poly, g(0.75), 8, smooth=False); Z.R(c, -84, -60, 44, 130, 0.1, 0); Z.R(c, -126, -18, 128, 44, 0.1, 0); person(c, dict(C["man"], age=0.1, bags=0.3, hair_v=0.14), 90, 110, 0.74, legs=False, look=(0, 0), **S.mood("calm", 1)); shape(c, [(2, -128), (22, -196), (90, -218), (158, -198), (178, -128), (90, -148)], g(0.3), 7)
    Z.table(c, 830, 120, 1800); X.photo(c, 470, 450, 0.86, soldier, -0.07)
    alpha(c, ease((t - d * 0.34) / 0.3), lambda: (M.bottle(c, 1010, 640, 0.80, 0, 0.18, 0.35), M.glass(c, 1210, 760, 0.8, 0.5, (0.6, 0.6, 0.6))))
    u = ease((t - d * 0.78) / 0.5); alpha(c, u, lambda: (light(c, 1560, 700, 300, (1, 1, 0.9), 0.8), X.band(c, 1560, 850 + 40 * (1 - u), 0.55)))


def street(c, t, d):
    u = ease((t - d * 0.68) / 0.4)
    if u > 0:
        c.rectangle(930, 400, 520, 460); c.set_source_rgba(*RED, u); c.set_line_width(13); c.stroke()


def missing_room(c, t, d):
    brush(c, [(360, 250), (360, 420), (360, 470)], 22, g(0.55), taper=0.02); Z.R(c, 250, 560, 240, 130, 0.62, 9); shape(c, [(330, 300), (450, 300), (450, 350), (424, 350), (424, 326), (330, 326)], g(0.8), 7, smooth=False); w = 5 * math.sin(t * 20); brush(c, [(437, 352), (437 + w * 0.3, 450), (436, 560)], 15, g(0.97), taper=0.02)
    Z.hang_lamp(c, 980 + 20 * math.sin(t), 190, 1.0, 0.8); Z.table(c, 660, 620, 1320, 0.5)


def meal(c, t, d):
    Z.hang_lamp(c, 800, 130, 1.0, 0.8); Z.man_back(c, C["man"], 1500, 560, 1.35); person(c, C["fronek"], 760, 600, 1.16, legs=False, look=(0.5 - 0.5 * math.cos(t * 0.8), -0.1 + 0.9 * (int(t * 0.7) % 2)), **S.mood("calm", 0.7)); Z.table(c, 860, 330, 1400)
    c.save(); c.translate(790, 905); c.scale(1, 0.3); c.arc(0, 0, 170, 0, 7); c.restore(); c.set_source_rgb(*g(0.95)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(8); c.stroke(); shape(c, [(690, 900), (730, 862), (800, 872), (880, 858), (900, 900), (800, 920)], g(0.38), 7); S.smoke(c, 800, 850, 30, 260, t, 0.8, 9, 4, 0.1, 0.35)


def sleeper(c, t, d):
    c.save(); c.translate(620, 620 + 4 * math.sin(t * 6)); c.rotate(0.10); person(c, C["fronek"], 0, 0, 0.98, legs=False, look=(0, 0.5), tilt=0.28, **S.mood("sleep", 1)); c.restore()
    I.limb(c, [(600, 950), (820, 850), (900, 1000)], 110, 74, g(0.2), 3, 8); I.limb(c, [(640, 1000), (900, 940), (1120, 1010)], 110, 70, g(0.2), 4, 8)


def driving(c, t, d):
    x = -100 + 1500 * t / d; X.black_car(c, x, 940 + 3 * math.sin(t * 11), 0.9); c.save(); c.rectangle(x - 27, 760, 24, 90); c.rectangle(x - 190, 762, 160, 90); c.clip(); person(c, C["fronek"], x - 92, 930, 0.44, legs=False, look=(-0.7 + 0.5 * math.sin(t * 2), -0.5), **S.mood("fear", 0.3)); c.restore()


def stairs(c, t, d):
    u = ease((t - d * 0.55) / 0.6)
    if u > 0:
        Z.silhouette(c, C["man"], 1260, 300, 0.40, 0.0); X.fedora(c, 1260, 300, 0.40, 0, False, 0.03)


def august(c, t, d):
    c.save(); c.translate(610, 590); c.scale(0.93, 0.93); c.rotate(-0.015); Z.R(c, -430, -440, 860, 880, 0.94, 11); Z.R(c, -430, -440, 860, 150, 0.10, 9); text(c, "AUGUST 1938", 0, -332, 104, g(0.97), "Anton", "center")
    for k, w in enumerate("MTWTFSS"):
        text(c, w, -345 + k * 115, -230, 44, g(0.35), "Courier Prime", "center", True)
    for n in range(31):
        q, k = divmod(n, 7); x, y = -345 + k * 115, -160 + q * 125; text(c, str(n + 1), x, y + 30, 56, g(0.08 if n < 16 else 0.6), "Courier Prime", "center", True)
    u = ease((t - d * 0.36) / 0.35); c.save(); c.translate(-230, 105); c.scale(1, 0.84); c.new_path(); c.arc(0, 0, 62, -1.5, -1.5 + 6.5 * u); c.restore(); c.set_source_rgb(*RED); c.set_line_width(12); c.stroke(); c.restore()
    for k, (at, a, b) in enumerate(((0.36, "AUGUST 16", ("THE LAST TWO", "ARE FOUND")), (0.66, "THE SAME MONTH", ("SWEENEY GOES", "TO THE HOSPITAL")))):
        alpha(c, ease((t - d * at) / 0.3), lambda: (Z.card(c, 1450, 310 + k * 430, 640, 340, 0.02 - 0.04 * k), text(c, a, 0, -66, 50, DARK, "Courier Prime", "center", True), words(c, 0, 32, *b, size=84), c.restore(), Z.pin(c, 1450, 160 + k * 430)))


def teller(c, t, d):
    Z.hang_lamp(c, 560, 130, 0.9, 0.7); suited(c, "cowles", 1080, 600, 1.25, "calm", 0.5, v=0.5, look=(-0.5 + 0.4 * math.sin(t * 0.7), 0.1))
    Z.table(c, 850, 320, 1660); c.save(); c.translate(560, 850); Z.R(c, -210, -150, 420, 170, 0.22, 9)          # a tape recorder
    for q in (-1, 1):
        c.save(); c.translate(q * 92, -72); c.rotate(t * 2.2); c.arc(0, 0, 62, 0, 7); c.set_source_rgb(*g(0.86)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(8); c.stroke(); [(c.save(), c.rotate(k * 2.094), shape(c, [(-12, -46), (12, -46), (7, -16), (-7, -16)], g(0.1), 0, smooth=False), c.restore()) for k in range(3)]; c.restore()
    c.arc(0, -6, 11, 0, 7); c.set_source_rgb(*RED); c.fill(); c.restore()


def no_link(c, t, d):
    Z.card(c, 430, 540, 480, 640, -0.02); Z.R(c, -190, -270, 380, 430, 0.34, 6); c.save(); c.rectangle(-190, -270, 380, 430); c.clip(); Z.silhouette(c, C["man"], 0, 130, 0.92); c.restore(); text(c, "SWEENEY", 0, 262, 92, g(0.05), "Anton", "center"); c.restore()
    for k, (a, y) in enumerate((("THE HILL", 220), ("THE RIVER", 540), ("THE DUMP", 860))):
        Z.card(c, 1480, y, 560, 230, (0.02, -0.02, 0.015)[k]); words(c, 0, 36, a, size=104); c.restore(); u = ease((t - d * (0.34 + 0.10 * k)) / 0.35); f = ease((t - d * (0.72 + 0.05 * k)) / 0.3); x1 = 450 + 790 * u; yy = 250 + (y - 20 - 250) * u
        if u > 0:
            c.move_to(450, 250); c.curve_to(450 + (x1 - 450) * 0.5, 250 + 520 * f, 450 + (x1 - 450) * (0.9 - 0.55 * f), yy + 700 * f, x1 - 700 * f, yy + 720 * f); c.set_source_rgb(*RED); c.set_line_width(7); c.stroke()
        Z.pin(c, 1240, y - 20)
    Z.pin(c, 450, 250)


def slipped(c, t, d):
    X.cot(c, 560, 830, 1.15); shape(c, [(430, 820), (470, 742), (620, 726), (800, 746), (900, 820)], g(0.84), 8)
    u = ease((t - d * 0.62) / 1.2); q = 30 * math.sin(t * 1.4); c.save(); c.rectangle(1128, 118, 444, 544); c.clip(); Z.boy(c, 1210 + 300 * u, 650, 1.15, t, 1, 0.0, u < 1 and u > 0) if u > 0 else None; c.restore(); Y.poly(c, [(1120, 80), (1230, 80), (1196 + q * 0.5, 300), (1180 + q, 520), (1206 + q * 1.6, 690), (1120, 690)], 0.66, 7); [brush(c, [(1140 + 24 * m, 90), (1136 + 20 * m + q * 0.5, 380), (1138 + 20 * m + q * 1.4, 680)], 6, g(0.3), taper=0.05, salt=m) for m in range(3)]


def postcards(c, t, d):
    for k in range(4):
        u = ease((t - 0.25 - 0.4 * k) / 0.35)
        if u > 0:
            x, y, r = ((520, 360, -0.20), (1420, 340, 0.16), (560, 780, 0.12), (1380, 790, -0.13))[k]; X.postcard(c, x + (x - 960) * (1 - u), y, 0.84, (), r, k % 2 == 0)
    u = ease((t - d * 0.52) / 0.35)
    if u > 0:
        c.save(); c.translate(960, 560 + 600 * (1 - u)); c.rotate(-0.03); Z.R(c, -520, -330, 1040, 660, 0.96, 11); text(c, "TO: ELIOT NESS", -470, -220, 50, g(0.25), "Courier Prime", bold=True)
        for k in range(3):
            pts = [(-460 + 900 * m / 40, -130 + 62 * k + 11 * math.sin(m * 1.7 + k * 2) * (1 if m % 6 else 0.2)) for m in range(int(41 * (1 if k < 2 else 0.6)))]; c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.set_source_rgb(*g(0.45)); c.set_line_width(6); c.stroke()
        s = "PARANOIDAL NEMESIS"; n = int(len(s) * max(0, min(1, (t - d * 0.66) / 1.3))); text(c, s[:n], -470, 210, 112, DARK, "Anton"); c.restore()


def reading(c, t, d):
    Z.hang_lamp(c, 960, 110, 0.9, 0.7); u = ease((t - d * 0.55) / 0.3); suited(c, "ness", 960, 620, 1.5, "fear", 0.25 + 0.3 * u, look=(-0.1, 0.9 - 0.9 * u)); Z.table(c, 900, 300, 1620)
    for k in range(5):
        c.save(); c.translate(560 + k * 200, 960 + 10 * (k % 2)); c.scale(1, 0.5); X.postcard(c, 0, 0, 0.26, (), -0.3 + 0.17 * k, k % 2 == 0); c.restore()


# ------------------------------------------------------------------ theory 2
def arrest(c, t, d):
    M.cop(c, C["sheriff"], 620, 640, 1.10, "happy", 0.3, X.stetson, look=(0.3, 0), legs=False); person(c, C["dolezal"], 1290, 650, 1.08, legs=False, look=(-0.8, 0.3), **S.mood("fear", 0.7))


def layer(c, t, d):
    u = ease(t / (d * 0.9)); X.brickwork(c, 1420, 1010, 760, 800, 0.35 + 0.5 * u, 5, 0, 0.42, 130, 66); X.hod(c, 1180, 1050, 0.8); person(c, C["dolezal"], 640, 600, 1.26, legs=False, look=(0.5 - 0.5 * ease((t - d * 0.3) / 0.4), 0.1), **S.mood("calm", 0.6))


def grilled(c, t, d):
    Z.hang_lamp(c, 960 + 30 * math.sin(t * 1.6), 70, 1.1, 0.6); person(c, C["dolezal"], 960, 700, 0.98, legs=False, look=(0, 0.6 - 0.6 * ease((t - d * 0.6) / 0.3)), tilt=0.06, **S.mood("sick", 0.5 + 0.5 * t / d)); Z.table(c, 860, 620, 1300)
    Z.silhouette(c, C["sheriff"], 300, 640, 1.5, 0.01); Z.silhouette(c, C["cop"], 1640, 620, 1.5, 0.01); X.fedora(c, 300, 640, 1.5, 0, False, 0.03); X.fedora(c, 1640, 620, 1.5, 0, False, 0.03)


def frozen(c, t, d):
    u = t / d; b = ease((t - d * 0.34) / 0.14)
    Z.boy(c, 400, 900, 1.9, 0, 1, 0.03, False); q = min(1, t / (d * 0.34)); x = 480 + 620 * q; y = 640 - 620 * q * (1 - q) + 190 * q; M.parcel(c, x, y, 0.62)
    if b > 0:
        for k in range(7):
            a = -0.2 + k * 0.57; L = 190 * b; brush(c, [(1100, 850), (1100 + L * 0.6 * math.cos(a), 850 + 0.3 * L * math.sin(a) + 6), (1100 + L * math.cos(a), 850 + 0.45 * L * math.sin(a))], 7, g(0.2), salt=k)


def chemists(c, t, d):
    a, b = t > d * 0.16, t > d * 0.80; person(c, C["c"], 420, 560, 1.02, legs=False, look=(0.7, 0.2), **S.mood("calm", 0.5)); person(c, C["prof"], 1500, 560, 1.02, legs=False, look=(-0.7, 0.2), **S.mood("calm", 0.5)); Z.table(c, 840, 260, 1660, 0.4)
    X.jar(c, 960, 690, 0.95, "STAIN")
    for on, x, s in ((a, 420, "BLOOD"), (b, 1500, "DIRT")):
        if on:
            Z.card(c, x, 940, 420, 180, 0.02); words(c, 0, 42, s, size=124, v=DARK if s == "BLOOD" else 0.05); c.restore()


def takes_back(c, t, d):
    c.save(); c.translate(960, 540); c.rotate(-0.03); Z.R(c, -400, -470, 800, 960, 0.94, 11); text(c, "CONFESSION", 0, -320, 130, g(0.05), "Anton", "center")
    for k in range(11):
        pts = [(-320 + 640 * m / 36, -220 + 50 * k + 9 * math.sin(m * 1.7 + k * 2) * (1 if m % 6 else 0.2)) for m in range(37 if k % 4 != 3 else 22)]; c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.set_source_rgb(*g(0.25)); c.set_line_width(6); c.stroke()
    X.autograph(c, -300, 400, 320, 6); cross(c, 0, 20, 360, ease((t - d * 0.28) / 0.5), 44); c.restore()


def ribs(c, t, d):
    Y.bars(c, v=0.26); u = ease((t - d * 0.58) / 0.35)
    if u > 0:
        c.save(); c.translate(960, 560 + 1000 * (1 - u)); c.scale(0.92, 0.92); c.rotate(0.015); Z.R(c, -470, -480, 940, 970, 0.94, 11); text(c, "AUTOPSY", 0, -345, 110, g(0.05), "Anton", "center"); brush(c, [(0, -300), (4, 60), (0, 420)], 40, g(0.30), taper=0.05); hot = {(-1, 2), (-1, 3), (-1, 4), (1, 3), (1, 4), (1, 5)}; n = 0
        for k in range(8):
            for q in (-1, 1):
                on = (q, k) in hot
                if on:
                    n += 1; on = t > d * 0.80 + 0.13 * n
                w = 170 + 46 * min(k, 4) - 16 * max(0, k - 5); y = -262 + k * 76; brush(c, [(0, y), (q * w * 0.7, y - 20), (q * w, y + 40), (q * w * 0.72, y + 82), (q * 90, y + 92)], 25, RED if on else g(0.36), taper=0.08, salt=k * 2 + (q > 0))
                if on:
                    brush(c, [(q * w * 0.93 - 20, y - 14), (q * w * 0.93 + 4, y + 10), (q * w * 0.93 + 26, y + 20)], 9, g(0.95), taper=0.02)
        c.restore()


def friends(c, t, d):
    Z.hang_lamp(c, 710, 90, 0.8, 0.5); Z.hang_lamp(c, 1210, 90, 0.8, 0.5)
    for k, (q, x, s) in enumerate((("fronek", 460, 1.0), ("b", 1460, 1.0), ("c", 960, 1.14))):
        person(c, C[q], x, 600, s, legs=False, look=(0, 0), **S.mood("fear" if k < 2 else "calm", 0.4))
    Z.table(c, 860, 240, 1680); [X.beer(c, x, 880, 0.62) for x in (560, 1330)]


def no_trial(c, t, d):
    Z.chair_back(c, 1560, 640, 0.9, 0.3); light(c, 1560, 620, 460, (1, 1, 0.92), 0.8)


def jail_door(c, t, d):
    Z.R(c, 600, 60, 720, 980, 0.13, 14); [Z.R(c, 640, 110 + k * 300, 640, 250, 0.20, 8) for k in range(3)]; Z.R(c, 800, 200, 320, 120, 0.02, 9); [brush(c, [(840 + k * 60, 202), (840 + k * 60, 260), (840 + k * 60, 318)], 13, g(0.5), taper=0.02) for k in range(5)]; c.arc(1240, 560, 26, 0, 7); c.set_source_rgb(*g(0.7)); c.fill(); Z.R(c, 604, 1036, 712, 12, 0.98, 0); light(c, 960, 1050, 560, (1, 1, 0.9), 0.55 + 0.3 * math.sin(t * 2.3)); q = (t / d * 1.3) % 1.3
    if q < 1:
        Z.R(c, 620 + 560 * q, 1034, 90, 16, 0.02, 0)


# ------------------------------------------------------------------ theory 3
def merylo(c, t, d):
    Z.hang_lamp(c, 1300, 130, 1.0, 0.8); suited(c, "merylo", 820, 600, 1.30, "calm", 0.5, True, 0.24, look=(0.6 - 0.6 * ease((t - d * 0.5) / 0.3), 0.1)); Z.table(c, 870, 240, 1680)
    for k in range(9):
        c.save(); c.translate(1360 + 6 * math.sin(k * 3), 930 - k * 26); c.rotate(0.02 * math.sin(k * 5)); Z.R(c, -190, -24, 380, 24, 0.5 + 0.3 * (k % 2), 6, salt=k); c.restore()


DOTS = [(-500, -120), (-430, -90), (-350, -70), (-400, -150 + 26), (-290, -10), (340, 74), (430, 78), (500, 88), (470, 150), (600, 215)]


def rails_pa(c, t, d):
    Y.rails_map(c, t, d, DOTS)


def train_bg(c):
    Y.fields(c)


def rider(c, t, d):
    """one freight car keeps pace with us; a man stands in its door"""
    b = 4 * math.sin(t * 13); c.save(); c.translate(0, b); Y.train(c, -780, 830, 1.45, 3, (1,), 0.17, t); x0 = -780 + 1.45 * 940; Z.R(c, x0, 380, 1.45 * 190, 1.45 * 262, 0.62, 9); light(c, x0 + 138, 560, 320, (1, 1, 1), 0.4); Z.boy(c, x0 + 150, 758, 1.36, 0, 1, 0.0, False); c.restore()
    for k in range(11):
        z = (k * 260 - t * 1700) % 2700 - 300; y = 940 + 14 * (k % 5); brush(c, [(z, y), (z + 130, y + 1), (z + 300, y)], 10, g((0.5, 0.3, 0.7)[k % 3]), salt=k)


def hobo(c, t, d):
    b = 5 * math.sin(t * 12); person(c, dict(C["merylo"], stubble=True, top=0.36), 600, 620 + b, 1.16, legs=False, look=(0.8 * math.sin(t * 1.1), 0.05), **S.mood("fear", 0.25)); X.fedora(c, 600, 620 + b, 1.16, 0.05, False, 0.22)
    if not I.HIDE[0]:
        for k, (x, y) in enumerate(((500, 790), (690, 850))):
            shape(c, [(x, y), (x + 70, y - 8), (x + 76, y + 64), (x + 6, y + 70)], g(0.62), 6, smooth=False, salt=k); [brush(c, [(x + q, y - 14), (x + q + 2, y), (x + q, y + 14)], 5, g(0.05)) for q in (14, 38, 60)]
    for k in range(3):
        Z.silhouette(c, C["abc"[k]], 1170 + 165 * k, 690 + b + 10 * (k % 2), 0.38, 0.0)


def three_cars(c, t, d):
    n = sum(t > d * q for q in (0.42, 0.52, 0.62)); Y.train(c, 40, 800, 0.88, 3, tuple(range(n)), 0.22, 0)
    for k in range(3):
        if k < n:
            light(c, 40 + k * 616 + 295, 690, 200, RED, 0.35)


def no_water(c, t, d):
    c.save(); c.translate(700, 960); shape(c, [(-120, 0), (-160, -210), (160, -210), (120, 0)], g(0.55), 10, smooth=False); c.save(); c.translate(0, -210); c.scale(1, 0.25); c.arc(0, 0, 158, 0, 7); c.restore(); c.set_source_rgb(*g(0.05)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(9); c.stroke(); brush(c, [(-156, -214), (0, -400), (156, -214)], 12, g(0.7), taper=0.03); c.restore(); light(c, 700, 760, 520, (1, 1, 0.92), 0.7)
    alpha(c, ease((t - d * 0.55) / 0.3), lambda: text(c, "?", 700, 560, 380, RED, "Anton", "center"))


def two_files(c, t, d):
    u = ease((t - d * 0.60) / 0.25)
    for k, (x, a, b) in enumerate(((480, "CLEVELAND", "1935 - 1938"), (1440, "NEW CASTLE", "FROM 1921"))):
        Z.card(c, x, 560, 680, 500, (-0.02, 0.02)[k]); words(c, 0, 10, a, size=130); text(c, b, 0, 130, 58, g(0.3), "Courier Prime", "center", True); c.restore(); Z.pin(c, x, 340)
    if u < 1:
        Z.string(c, [(480, 340), (1440, 340)], ease(t / 0.8))
    if u > 0:
        for q, x in ((1, 480), (-1, 1440)):
            c.move_to(x, 340); c.curve_to(x + q * 120, 420 + 200 * u, x + q * 90, 600, x + q * (60 + 200 * (1 - u)), 400 + 380 * u); c.set_source_rgb(*RED); c.set_line_width(7); c.stroke()
        stamp(c, "TWO KILLERS?", 960, 890, 130, -0.04, ease((t - d * 0.66) / 0.12))


def too_slow(c, t, d):
    """he runs after the train and does not catch it"""
    q = ease((t - d * 0.30) / (d * 0.7)); Y.train(c, -1500 + 2600 * q, 810, 1.1, 3, (0,), 0.40, t); a = t * (8 - 5 * q); x = 700 - 60 * q; b = 12 * abs(math.sin(a)); c.save(); c.translate(x, 0)
    for k in (-1, 1):
        I.limb(c, [(0, 850 - b), (k * 46 * math.sin(a) + 16, 930 - b), (k * 78 * math.sin(a) - 12, 1010)], 64, 34, g(0.02), 5 + k, 0); I.limb(c, [(0, 640 - b), (k * -70 * math.sin(a) + 20, 720 - b), (k * -90 * math.sin(a) + 60, 760 - b)], 48, 30, g(0.02), 8 + k, 0)
    shape(c, [(-70, 610 - b), (60, 606 - b), (104, 740 - b), (74, 866 - b), (-74, 866 - b), (-92, 740 - b)], g(0.02), 0); c.arc(14, 540 - b, 62, 0, 7); c.set_source_rgb(*g(0.02)); c.fill(); shape(c, [(-84, 512 - b), (-40, 500 - b), (-30, 446 - b), (60, 446 - b), (72, 500 - b), (116, 512 - b)], g(0.02), 0, smooth=False); c.restore(); light(c, x, 720, 460, (1, 1, 1), 0.45)


def either(c, t, d):
    s = 1 if t < d * 0.26 else 2 if t < d * 0.58 else 0
    for k, (x, n, a, b) in enumerate(((520, "1", "THE", "DOCTOR"), (1400, "3", "THE", "TRAIN"))):
        on = s in (0, k + 1); Z.card(c, x, 540, 520, 760, (-0.03, 0.03)[k], 0.93 if on else 0.35); text(c, n, 0, 0, 320, DARK if on else g(0.15), "Anton", "center"); words(c, 0, 140, a, b, size=110); c.restore(); Z.pin(c, x, 200)
    text(c, "OR", 960, 600, 170, g(0.97), "Anton", "center")


# ------------------------------------------------------------------ theory 4
def split(c, t, d):
    u = ease((t - d * 0.48) / 0.9); light(c, 960, 500, 700, (1, 1, 1), 0.5)
    for k in (-2, 2, -1, 1, 0):
        Z.silhouette(c, C["cabac"[k + 2]] if u > 0.5 else C["a"], 960 + k * 300 * u, 690 + 16 * abs(k), 1.0 - 0.06 * abs(k), 0.0)


def different(c, t, d):
    def open_(c):
        c.save(); c.scale(0.4, 0.4); c.translate(-960, -620); Z.hill(c); c.restore()
    def wet(c):
        c.save(); c.scale(0.42, 0.42); c.translate(-960, -700); Y.bridge(c); c.restore(); M.parcel(c, 0, 210 + 8 * math.sin(t * 1.3), 0.34)
    alpha(c, ease((t - d * 0.42) / 0.3), lambda: (X.photo(c, 500, 500, 0.92, open_, -0.03, w=380, h=300), text(c, "IN THE OPEN", 500, 970, 84, g(0.95), "Anton", "center")))
    alpha(c, ease((t - d * 0.68) / 0.3), lambda: (X.photo(c, 1420, 500, 0.92, wet, 0.03, w=380, h=300), text(c, "IN THE RIVER", 1420, 970, 84, g(0.95), "Anton", "center")))
    k = 1 - ease((t - d * 0.38) / 0.25)
    if k > 0:
        alpha(c, k, lambda: [Z.silhouette(c, C["abacb"[q]], 360 + 300 * q, 720, 0.84, 0.0) for q in range(5)])


def last_two(c, t, d):
    for k in range(12):
        r, q = divmod(k, 6); hot = k > 9 and t > d * 0.08; X.tag(c, 300 + q * 264, 330 + r * 430, 0.52 * (1.08 if hot else 1), "No.", str(k + 1), RED if hot else None, 0.05 * math.sin(t * 1.2 + k))


def wonders(c, t, d):
    suited(c, "ness", 1260, 620, 1.34, "calm", 0.6, look=(-0.8 + 0.8 * ease((t - d * 0.6) / 0.4), 0.1))
    light(c, 760, 730, 120, (1, 1, 0.9), 0.5)


def papers(c, t, d):
    for k in range(6):
        u = ease((t - 0.12 * k) / 0.3); Z.card(c, 360 + k * 90, 560 + 700 * (1 - u), 430, 620, -0.22 + 0.075 * k); text(c, "AUTOPSY", 0, -210, 84, g(0.05), "Anton", "center"); text(c, "No. " + str(k * 2 + 1), 0, -130, 54, DARK, "Courier Prime", "center", True); [brush(c, [(-170, -70 + 46 * m), (0, -68 + 46 * m), (170 - 70 * (m % 3 == 2), -70 + 46 * m)], 8, g(0.55), taper=0.02, salt=m) for m in range(8)]; c.restore()
    alpha(c, ease((t - d * 0.58) / 0.3), lambda: (Z.card(c, 1450, 500, 620, 440, 0.03), words(c, 0, -20, "ONE KILLER?", size=124), c.restore())); stamp(c, "NO PROOF", 1450, 620, 130, -0.08, ease((t - d * 0.74) / 0.12))


def gerber(c, t, d):
    Z.hang_lamp(c, 560, 150, 1.0, 0.85); person(c, C["gerber"], 1120, 590, 1.28, legs=False, look=(-0.5 + 0.5 * ease((t - d * 0.35) / 0.3), 0.05), **S.mood("calm", 0.3)); Z.table(c, 870, 280, 1660, 0.5); c.save(); c.translate(560, 905); c.rotate(-0.06); Z.R(c, -190, -16, 200, 26, 0.3, 7); shape(c, [(10, -16), (190, -20), (226, 0), (170, 14), (10, 10)], g(0.95), 6); c.restore(); light(c, 640, 890, 180, (1, 1, 1), 0.6)


def same_time(c, t, d):
    Z.map_(c, 99, 1, False); P = ((-150, 40), (30, 110), (200, 70), (400, 150), (-70, -40), (110, -50), (320, 190), (560, 240)); off = t > d * 0.86
    for k, (x, y) in enumerate(P):
        if t > d * (0.34 + 0.05 * k) and not off:
            light(c, 960 + x, 540 + y, 120, RED, 0.7); c.arc(960 + x, 540 + y, 20, 0, 7); c.set_source_rgb(*RED); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(6); c.stroke()
    if off:
        c.rectangle(0, 0, Z.W, Z.H); c.set_source_rgba(0, 0, 0, 0.45 * ease((t - d * 0.86) / 0.3)); c.fill()


# ------------------------------------------------------------------ the answer
def verdict(n, name, plus, minus, a, b, out=False):
    def f(c, t, d):
        Z.card(c, 430, 540, 540, 780, -0.02); text(c, str(n), 0, 0, 340, DARK, "Anton", "center"); words(c, 0, 140, *name, size=100); c.restore(); Z.pin(c, 430, 190)
        for k, (ls, at, v) in enumerate(((plus, a, 0.05), (minus, b, None))):
            y = 320 + k * 430; u = ease((t - d * at) / 0.3); alpha(c, u, lambda: (Z.card(c, 1380 + 60 * (1 - u), y, 880, 330, 0.012 - 0.024 * k), words(c, 0, (40 if len(ls) == 1 else -18), *ls, size=100 if len(ls) == 1 else 92), c.restore()))
            if u > 0:
                x0 = 820
                if k == 0:
                    brush(c, [(x0 - 60, y - 6), (x0 - 20, y + 50), (x0 + 66, y - 80)], 28, g(0.98), taper=0.1)
                else:
                    cross(c, x0, y, 58, ease((t - d * at) / 0.35), 28)
        if out:
            cross(c, 430, 540, 300, ease((t - d * 0.78) / 0.3), 40)
    return f


def doctor_faces(c, t, d):
    Z.hang_lamp(c, 960, 130, 1.1, 0.95); u = ease((t - d * 0.34) / 0.25); q = abs(math.cos(u * math.pi)) * 0.86 + 0.14
    if u < 0.5:
        person(c, C["man"], 960, 640, 1.36, "back", legs=False)
    else:
        person(c, C["man"], 960, 640, 1.36, legs=False, look=(0, 0), stretch=q, **S.mood("happy", 0.25 * ease((t - d * 0.7) / 0.5)))
    Z.chair_back(c, 960, 900, 1.25) if u < 0.5 else None


def dig(c, t, d):
    shape(c, [(820, 900), (1400, 900), (1520, 1020), (720, 1020)], g(0.01), 11, smooth=False); X.soil(c, 1660, 980, 0.9); X.shovel(c, 1610, 820, 0.9, 0.25)
    for x in (700, 1500):
        brush(c, [(x, 560), (x + 2, 760), (x, 960)], 15, g(0.6), taper=0.02); light(c, x, 560, 460, (1, 1, 0.94), 0.4); Z.R(c, x - 60, 530, 120, 60, 0.98, 8)
    for k, x in enumerate((950, 1270)):
        person(c, dict(C["gerber" if k else "b"], top=0.95, pants=0.9), x, 590, 0.62, look=(0.4 - 0.8 * k, 0.9), **S.mood("calm", 0.5))


def dna(c, t, d):
    X.helix(c, 1420, 560, 0.86, t, RED, 24); Z.card(c, 560, 540, 560, 780, -0.02); Z.R(c, -220, -320, 440, 460, 0.34, 7); c.save(); c.rectangle(-220, -320, 440, 460); c.clip(); Z.silhouette(c, C["a"], 0, 120, 1.02); c.restore(); text(c, "J.D.", 0, 250, 110, g(0.05), "Anton", "center"); text(c, "name: unknown", 0, 330, 50, DARK, "Courier Prime", "center", True); c.restore(); Z.pin(c, 560, 180)


def who_was_he(c, t, d):
    person(c, dict(C["a"], top=0.6), 960, 560 - 14 * t / d, 0.60, "back")
    for k, (x, s, at) in enumerate(((470, 0.56, 0.50), (1440, 0.58, 0.70), (210, 0.50, 0.85))):
        alpha(c, ease((t - d * at) / 0.5), lambda: (light(c, x, 560, 320, (1, 1, 1), 0.7), Z.silhouette(c, C["bca"[k]], x, 650, s, 0.0)))


def missing(c, t, d):
    u = ease((t - d * 0.60) / 0.6)
    for r, (y, s, n) in enumerate(((440, 0.44, 11), (620, 0.60, 8), (850, 0.82, 6))):
        for k in range(n):
            x = 960 + (k - (n - 1) / 2) * (1800 / n); hole = (r, k) == (2, 3)
            if hole:
                alpha(c, 1 - u, lambda: person(c, C["a"], x, y, s, legs=False, look=(0, 0), **S.mood("calm", 0.5)))
                if u > 0:
                    alpha(c, u, lambda: (light(c, x, y - 190, 420, (1, 1, 1), 0.5), Z.silhouette(c, C["a"], x, y, s * 1.04, 0.0), text(c, "?", x, y - 110, 250, RED, "Anton", "center")))
            else:
                person(c, C["abc"[(k * 2 + r) % 3]] if (k + r) % 4 else C["fronek"], x, y, s, legs=False, look=(0.0 if u < 0.3 else 0.9 * (1 if x < 1100 else -1), 0), **S.mood("calm", 0.5))


def names(c, t, d):
    for k, (s, x, at) in enumerate((("HELEN", 400, 0.02), ("PAUL", 960, 0.16), ("W.C.G.", 1520, 0.30))):
        alpha(c, ease((t - d * at) / 0.25), lambda: (Z.card(c, x, 540, 480, 400, (-0.04, 0.02, 0.04)[k]), words(c, 0, 50, s, size=140), c.restore(), Z.pin(c, x, 370)))


def open_file(c, t, d):
    """the four theories lie in the open file"""
    c.save(); c.translate(960, 560); shape(c, [(-880, -400), (-20, -420), (-20, 440), (-880, 460)], g(0.52), 11, smooth=False); shape(c, [(20, -420), (880, -400), (880, 460), (20, 440)], g(0.62), 11, smooth=False); c.restore()
    for k, (x, a, b) in enumerate(((310, "THE", "DOCTOR"), (720, "THE", "BRICKLAYER"), (1180, "THE MAN ON", "THE TRAIN"), (1600, "NO SINGLE", "KILLER"))):
        u = ease((t - 0.14 * k) / 0.3); hot = int(t * 1.6) % 4 == k and t < d * 0.6; Z.card(c, x, 480 + 600 * (1 - u), 370, 600, (-0.03, 0.02, -0.02, 0.03)[k], 1.0 if hot else 0.9); text(c, str(k + 1), 0, 0, 260, DARK, "Anton", "center"); words(c, 0, 120, a, b, size=70); c.restore()
    stamp(c, "STILL OPEN", 960, 925, 130, -0.04, ease((t - d * 0.66) / 0.12))


SH = lambda scene, bg=None, **k: dict(scene=scene, **({"bg": bg} if bg else {}), **k)
IN = {"in": "black"}
CH = dict(cam="slow", music=4, calm=True, min_dur=3.6, sfx=[("hit", 0.25, 0.9), ("gong_soft", 0.3)], out="black", **IN)
SHOTS = [
    SH(polillo, Y.winter, cam="slow", music=-3, label=("FLORENCE POLILLO", "January 26, 1936"), sfx=[("rub", 1.0, 0.6)], **IN),
    SH(last_name, Z.board, cam="push", music=-4, calm=True, pause=0.8),
    SH(tattoo, Z.board, cam="slow", music=-3, calm=True),
    SH(fair, Y.fairground, cam="push", music=-1, label=("GREAT LAKES EXPOSITION", "Cleveland, 1936"), pause=1.0),
    SH(pond, Y.shore, cam="slow", music=-3, sfx=[("drops", 0.3, 0.8)]),
    SH(clinic, Z.room, cam="pull", music=-2, label=("THE TORSO CLINIC", "September 15, 1936"), label_at=3.6),
    SH(three_things, Y.chalk, cam="still", music=-4, calm=True, pause=1.0),
    SH(river, Y.bridge, cam="slow", music=-1, sfx=[("drops", 0.2, 1.0), ("thunder", 2.0, 0.7)]),
    SH(dump, Y.office_view, cam="push", music=-1, label=("AUGUST 16, 1938", "the view from Ness's office"), pause=0.9),
    SH(two_names, Z.board, cam="slow", music=-3, calm=True, pause=0.8),
    SH(raid, Y.huts, cam="slow", music=0, label=("AUGUST 18, 1938", "after midnight"), sfx=[("rub2", 0.5, 0.7)]),
    SH(burn, Y.huts, cam="push", music=3, pause=1.2, sfx=[("rub", 0.3, 0.8), ("gong_soft", 4.0)]),
    SH(torn, Z.room, cam="slow", music=-3, calm=True, sfx=[("scrape", 3.6, 0.7)]),
    SH(stops, Z.run_set, cam="slow", music=-3, pause=1.2, sfx=[("creak", 1.0, 0.5)], out="black"),
    SH(chapter(1, ("THE DOCTOR",), lambda c, t, d: X.black_bag(c, 1560, 860, 0.72)), black, chapter="", **CH),
    SH(sweeney, Z.hill, cam="push", music=-3, label=("FRANCIS SWEENEY", "surgeon"), chapter="THEORY 1: THE DOCTOR", **IN),
    SH(old_life, Z.room, cam="slow", music=-4, calm=True),
    SH(street, Y.broadway, cam="push", music=-2, label=("BROADWAY AND PERSHING", "the doctor's office")),
    SH(missing_room, Z.tiled, cam="push", music=1, pause=1.1, sfx=[("drops", 0.2, 1.0), ("gong_soft", 3.0)]),
    SH(meal, Z.hotel_room, cam="slow", music=-3, label=("EMIL FRONEK", "1934")),
    SH(sleeper, Y.boxcar, cam="slow", music=-2, sfx=[("engine", 0.3, 0.9)]),
    SH(driving, lambda c: Y.broadway(c, 0.25), cam="still", music=-2, pause=1.0, sfx=[("engine", 0.1, 0.8)]),
    SH(stairs, Y.backstairs, cam="push", music=1, pause=1.0, sfx=[("creak", 1.6, 0.8), ("gong_soft", 2.4)]),
    SH(august, Z.board, cam="slow", music=-1, calm=True, pause=1.0),
    SH(teller, Z.room, cam="slow", music=-5, label=("DAVID COWLES", "told the story in 1983, aged 86"), label_at=2.0),
    SH(no_link, Z.board, cam="slow", music=-3, calm=True, pause=0.9),
    SH(slipped, Y.bedroom, cam="slow", music=-2, sfx=[("creak", 3.0, 0.6)]),
    SH(postcards, Z.board, cam="slow", music=-1, calm=True, pause=1.1, sfx=[("gong_soft", 3.2)]),
    SH(reading, Z.hotel_room, cam="push", music=1, pause=1.2, out="black"),
    SH(chapter(2, ("THE", "BRICKLAYER"), lambda c, t, d: X.hod(c, 1640, 900, 1.2)), black, chapter="", **CH),
    SH(arrest, Y.jail, cam="slow", music=-3, label=("JULY 1939", "the sheriff and his suspect"), chapter="THEORY 2: THE BRICKLAYER", sfx=[("slam", 0.3, 0.5)], **IN),
    SH(layer, Y.yard, cam="slow", music=-3, label=("FRANK DOLEZAL", "bricklayer, 52")),
    SH(grilled, Z.board, cam="push", music=0, pause=1.1, sfx=[("creak", 0.6, 0.6)]),
    SH(frozen, Y.ice, cam="slow", music=-3, calm=True, pause=1.0, sfx=[("slam", 1.7, 0.5)]),
    SH(chemists, Z.room, cam="slow", music=-4, calm=True),
    SH(takes_back, Z.board, cam="push", music=-2, calm=True, sfx=[("scrape", 0.9, 0.6)]),
    SH(ribs, Y.jail, cam="slow", music=0, calm=True, pause=1.0, sfx=[("door", 0.3, 0.7)]),
    SH(friends, Z.room, cam="push", music=-3, pause=0.9),
    SH(no_trial, Y.court, cam="slow", music=-4),
    SH(jail_door, Y.jail, cam="push", music=1, pause=1.4, sfx=[("creak", 2.2, 0.6), ("gong_soft", 4.0)], out="black"),
    SH(chapter(3, ("THE MAN ON", "THE TRAIN"), wagon), black, chapter="", **CH),
    SH(merylo, Z.hotel_room, cam="slow", music=-3, label=("PETER MERYLO", "detective, six years on the case"), chapter="THEORY 3: THE MAN ON THE TRAIN", **IN),
    SH(rails_pa, Z.board, cam="slow", music=-3, calm=True),
    SH(rider, train_bg, cam="still", music=1, sfx=[("engine", 0.1, 1.0)], pause=0.9),
    SH(hobo, Y.boxcar, cam="slow", music=-2, sfx=[("engine", 0.1, 0.8)]),
    SH(three_cars, Y.yard, cam="push", music=0, calm=True, label=("MCKEES ROCKS, PENNSYLVANIA", "May 3, 1940"), label_at=2.6, pause=1.1, sfx=[("door", 2.4, 0.6), ("gong_soft", 4.5)]),
    SH(no_water, lambda c: Y.boxcar(c, False), cam="push", music=-2, calm=True, pause=0.9, sfx=[("drops", 0.5, 0.9)]),
    SH(two_files, Z.board, cam="slow", music=-3, calm=True),
    SH(too_slow, train_bg, cam="still", music=-2, sfx=[("engine", 1.5, 0.9)], pause=0.9),
    SH(either, Z.board, cam="push", music=1, calm=True, pause=1.3, sfx=[("slam", 0.9, 0.4), ("slam", 2.0, 0.4)], out="black"),
    SH(chapter(4, ("THERE WAS NO", "MAD BUTCHER"), lambda c, t, d: None), black, chapter="", **CH),
    SH(split, Z.room, cam="slow", music=-1, chapter="THEORY 4: THERE WAS NO MAD BUTCHER", pause=0.8, **IN),
    SH(different, Z.board, cam="slow", music=-3, calm=True),
    SH(last_two, Z.board, cam="push", music=-1, calm=True),
    SH(wonders, Y.office_view, cam="slow", music=-3, pause=0.8),
    SH(papers, Z.board, cam="slow", music=-4, calm=True),
    SH(gerber, Z.tiled, cam="slow", music=-2, label=("SAMUEL GERBER", "the county coroner")),
    SH(same_time, Z.board, cam="push", music=1, calm=True, pause=1.3, sfx=[("gong_soft", 7.0)], out="black"),
    SH(chapter(0, ("SO WHO", "WAS IT?"), pages4), black, chapter="", **CH),
    SH(verdict(2, ("THE", "BRICKLAYER"), ("HE CONFESSED",), ("THAT IS ALL",), 0.50, 0.72, True), Z.board, cam="slow", music=-3, calm=True, chapter="SO WHO WAS IT?", **IN),
    SH(verdict(3, ("THE MAN ON", "THE TRAIN"), ("THE MOST BODIES",), ("THE WASHING",), 0.18, 0.60), Z.board, cam="slow", music=-3, calm=True),
    SH(verdict(4, ("NO SINGLE", "KILLER"), ("THE DIFFERENCES",), ("WHY IT ENDED",), 0.24, 0.66), Z.board, cam="slow", music=-3, calm=True),
    SH(verdict(1, ("THE", "DOCTOR"), ("THE ROOM, THE SKILL,", "THE ENDING"), ("NO PROOF",), 0.12, 0.56), Z.board, cam="slow", music=-1, calm=True, pause=0.9),
    SH(doctor_faces, Z.hotel_room, cam="push", music=2, pause=1.4, sfx=[("creak", 1.2, 0.7), ("gong_soft", 3.0)], out="black"),
    SH(dig, Y.graves, cam="slow", music=-3, label=("2024", "the graves of the unknown victims"), **IN),
    SH(dna, Z.board, cam="slow", music=-2, calm=True, pause=0.9),
    SH(who_was_he, Z.run_set, cam="slow", music=-1, pause=1.0),
    SH(missing, Z.room, cam="pull", music=1, pause=1.3),
    SH(names, Z.board, cam="slow", music=-2, calm=True, pause=1.1),
    SH(open_file, Z.room, cam="push", music=3, calm=True, pause=3.2, min_dur=8.0, sfx=[("hit", 4.4, 0.8), ("gong", 4.5, 0.7)], out="black"),
]
assert len(SHOTS) == 70, len(SHOTS)
