"""The Bloody Benders, Kansas, 1873. Accent: yellow. Second person = one of the travellers.

Sources (checked 12/29/2026): Wikipedia "Bloody Benders" (Mrs. Fitts felt something move behind the canvas and left; the seat and the hammer are conjecture, so the video says "they think"; Alexander York stayed for dinner on
28 March 1873; about 75 people at the schoolhouse; the empty inn, unfed animals, the smell and the trap door, no bodies under the house; 1,000 + 2,000 dollars, never claimed; fate unknown); legendsofamerica.com (both
Bender men at the meeting; the psychic); kansashistory.gov (canvas curtain, inn and grocery on the Osage Trail); historynet.com (the sunken shapes in the orchard, Dr. York found first); Mental Floss.
"""
import math
import random

from .. import crime as X, hunt as HU, ink as I, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (1.0, 0.80, 0.10)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="short", hair_v=0.16, tone=0.80, top=0.38, jaw=1.04, age=0.4, bags=1.0, stubble=True),
    "sen": dict(hair="slick", hair_v=0.30, tone=0.82, top=0.12, jaw=1.02, age=0.6, mustache=True),
    "a": dict(hair="short", hair_v=0.12, tone=0.76, top=0.26, jaw=1.08, age=0.5, stubble=True),
    "b": dict(hair="bald", hair_v=0.7, tone=0.82, top=0.46, jaw=0.96, age=0.9, bags=1.2),
    "w": dict(hair="long", hair_v=0.24, tone=0.86, top=0.5, jaw=0.88, age=0.4, brow=8, build=0.84, collar=False),
    "pa": dict(hair="bald", hair_v=0.4, tone=0.70, top=0.14, pants=0.08, jaw=1.12, age=1.0, bags=1.5, stubble=True, build=1.08),
    "ma": dict(hair="slick", hair_v=0.45, tone=0.78, top=0.18, pants=0.10, jaw=1.06, age=1.0, bags=1.3, build=1.06, collar=False),
}
K = "bender"


def chair(c, t, d):
    c.save(); c.translate(540, 1130); c.scale(1.35, 1.35)
    shape(c, [(-120, 0), (120, 0), (150, 60), (-150, 60)], g(0.62), 9, smooth=False)
    for x0, x1, y1 in ((-140, -150, 330), (140, 150, 330), (-104, -108, 230), (104, 108, 230)):
        brush(c, [(x0, 50), ((x0 + x1) / 2, (50 + y1) / 2), (x1, y1)], 24, g(0.5), taper=0.05)
    for x in (-112, 112):
        brush(c, [(x, 6), (x * 0.98, -170), (x * 0.94, -330)], 24, g(0.55), taper=0.05)
    for y in (-310, -220, -130):
        shape(c, [(-106, y - 22), (106, y - 22), (108, y + 22), (-108, y + 22)], g(0.68), 7, smooth=False)
    c.restore()


def seated(m, u=0.5, look=(0, 0.2)):
    def f(c, t, d):
        person(c, C["you"], 540, 930, 1.25, legs=False, look=look, **S.mood(m, u * S.ease(t / d))); M.counter(c, 1320, 0.42)
        c.save(); c.translate(540, 1390); c.scale(1, 0.36); c.arc(0, 0, 120, 0, 7); c.set_source_rgb(*g(0.85)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(12); c.stroke(); c.restore()
    return f


def rider(c, t, d):
    u = S.ease(t / d)
    person(c, C["you"], 640 + 20 * u, 1000 - 30 * u, 0.52 - 0.07 * u, "back"); M.suitcase(c, 760, 1390, 0.42, 0.4)


def family(c, t, d):
    person(c, C["pa"], 190, 730, 1.0, look=(0.3, 0), **S.mood("calm", 0.2)); person(c, C["ma"], 890, 760, 0.98, look=(-0.3, 0), **S.mood("calm", 0.2)); HU.figure(c, K, 540, 850, 1.12, q=0.16 * S.ease(t / d), lit=False)


def kate(q=0.24, y=800, s=1.2, legs=True):
    return lambda c, t, d: None if I.HIDE[0] else HU.man(c, "kate", 540, y, s, q=q * S.ease((t - d * 0.3) / 0.7), legs=legs)


def candles(c, t, d):
    if not I.HIDE[0]:
        HU.man(c, "kate", 540, 860, 1.4, q=0.20, legs=False)
    M.counter(c, 1280)
    for x in (250, 830):
        light(c, x, 1120, 260, COL, 0.7); shape(c, [(x - 26, 1280), (x - 26, 1150), (x + 26, 1150), (x + 26, 1280)], g(0.9), 7, smooth=False); shape(c, [(x - 15, 1148), (x + 7 * math.sin(t * 9), 1070), (x + 15, 1148)], COL, 0)


def talking(c, t, d):
    X.behind_curtain("benderson", COL, 330, 860, 1.12)(c, t, d); person(c, C["you"], 330, 1010, 1.12, legs=False, look=(0.8, 0), **S.mood("happy", 0.3))
    if not I.HIDE[0]:
        HU.man(c, "kate", 800, 960, 1.10, q=0.24, legs=False)
    M.counter(c, 1370, 0.42)


def empty_chair(c, t, d):
    chair(c, t, d); light(c, 540, 1100, 500, COL, 0.4 * S.ease((t - d * 0.3) / 0.6))


def lost(c, t, d):
    M.suitcase(c, 520, 1500, 0.7, 0.45, 2); S.mist(c, t, 1050, 1600, 0.6, 22, a=0.28)


def brother(c, t, d):
    person(c, C["sen"], 540, 780, 1.25, look=(0, 0), **S.mood("fear", 0.35 * S.ease(t / d)))


def dinner(c, t, d):
    if not I.HIDE[0]:
        HU.man(c, "kate", 800, 830, 1.08, q=0.20, legs=False)
    person(c, C["sen"], 310, 890, 1.14, legs=False, look=(0.6, 0.3), **S.mood("calm", 0.4)); M.counter(c, 1290, 0.42)


def meeting(there):
    def f(c, t, d):
        ppl = [C["a"], C["w"], C["b"], C["you"], C["sen"]]
        for k in range(9):
            r, q = k // 3, k % 3
            x, y, s = 200 + q * 340 + 40 * (r % 2), 720 + r * 270, 0.78 + 0.16 * r
            if there and k in (4, 5):
                if not I.HIDE[0]:
                    if k == 4:
                        HU.man(c, "benderson", x, y, s, q=0.5 * S.ease((t - d * 0.45) / 0.4), glow=0.7 * S.ease((t - d * 0.4) / 0.4), col=COL, lit=t > d * 0.45)
                    else:
                        on = S.ease((t - d * 0.4) / 0.4); person(c, C["pa"], x, y, s, look=(0, 0), glow=0.7 * on, col=COL, eye_col=COL if on > 0.2 else None, **S.mood("calm", 0.2))
            else:
                person(c, ppl[(k * 2) % 5], x, y, s, look=((540 - x) / 700, 0.1), **S.mood("calm", 0.5))
    return f


def trapdoor(c, t, d):
    u = S.ease((t - d * 0.45) / 0.4)
    light(c, 540, 1420, 520, COL, 0.8 * u); shape(c, [(330, 1310), (750, 1310), (830, 1560), (250, 1560)], g(0.01) if u > 0.05 else g(0.30), 12, smooth=False)
    if u > 0.05:
        shape(c, [(330, 1310), (750, 1310), (740, 1310 - 330 * u), (340, 1310 - 330 * u)], g(0.36), 11, smooth=False)
        for k in range(3):
            brush(c, [(340 + 100 * (k + 1), 1306), (342 + 98 * (k + 1), 1310 - 160 * u), (344 + 97 * (k + 1), 1310 - 324 * u)], 6, g(0.1))
    else:
        for k in range(3):
            brush(c, [(330 + 105 * (k + 1), 1312), (300 + 118 * (k + 1), 1430), (250 + 145 * (k + 1), 1556)], 6, g(0.1))


def looks_down(c, t, d):
    M.pit_view(c, [(C["a"], 380, 980, 1.15, 0.05), (C["b"], 720, 960, 1.05, -0.06)], t, d, "sick")


def sees_it(c, t, d):
    X.graves_in(3, COL, y0=1250, cols=3, t1=0.95)(c, t - d * 0.35, d); person(c, C["sen"], 300, 800, 0.9, look=(0.5, 0.9), **S.mood("fear", S.ease(t / d)))


def hammer(c, t, d):
    X.behind_curtain("benderson", COL, 600, 850, 1.35)(c, t + d * 0.3, d); u = S.ease((t - d * 0.45) / 0.5)
    if u > 0 and not I.HIDE[0]:
        c.push_group(); c.save(); c.translate(860, 760 - 90 * u); c.rotate(0.35); shape(c, [(-17, -60), (17, -60), (17, 380), (-17, 380)], g(0), 0, smooth=False); shape(c, [(-110, -150), (90, -150), (110, -100), (90, -50), (-110, -50)], g(0), 0, smooth=False); c.restore()
        p = c.pop_group(); c.set_source_rgba(0.02, 0.02, 0.025, 0.7 * u); c.mask(p)
    person(c, C["you"], 470, 1080, 1.2, legs=False, look=(0.6, 0), **S.mood("happy", 0.25)); M.counter(c, 1430, 0.42)


def loot(c, t, d):
    M.counter(c, 1180); X.bills(c, int(12 * min(1, t / (d * 0.5))), 280, 800, 1220, 1310)
    for k, x in enumerate((300, 540, 790)):
        M.suitcase(c, x, 1170, 0.8, 0.3 + 0.12 * k, k)


def four(c, t, d):
    u = S.ease(t / d)
    for k, (w, dx) in enumerate(((C["pa"], -220), (C["ma"], -80), ("benderson", 70), ("kate", 210))):
        a = w if isinstance(w, dict) else HU.WHO[w]
        person(c, {q: v for q, v in a.items() if q not in ("wear", "coat")}, 640 + dx * (1 - 0.35 * u), 960 - 30 * u, 0.50 - 0.16 * u, "back")
    S.mist(c, t, 1000, 1500, 0.6, 24, a=0.3)


SPEC, BEATS = S.episode("bender", COL, C["you"], [
    S.shot(chair, X.inn, cam="push", music=-2, calm=True, sfx=[("creak", 0.4)]),
    S.shot(lambda c, t, d: (X.behind_curtain("benderson", COL, 700, 850, 1.1)(c, t, d), seated("fear", 0.8, (0.8, -0.1))(c, t, d)), X.inn, cam="push", music=1, sfx=[("bow", 1.4)], pause=0.6),
    S.shot(rider, X.prairie, cam="slow", music=-4, sfx=[("creak", 0.6)]),
    S.empty(X.prairie, cam="push", music=-3, shadow=(0, 0, 1.0), pool=(640, 950, 1300, 1.2)),
    S.shot(family, X.inn, cam="slow", music=-2),
    S.shot(candles, X.inn, cam="push", music=-1, sfx=[("rub", 0.6)]),
    S.shot(talking, X.inn, cam="slow", music=2, sfx=[("bow", 2.6)], pulse=60, out="dark", pause=0.6),
    S.shot(empty_chair, X.inn, cam="slam", music=-2, calm=True, sfx=[("hit", "end", 1.0), ("gong", "end")], pause=1.0),
    S.empty(X.prairie, lost, cam="slow", music=-5, sfx=[("creak", 0.6)]),
    S.shot(brother, X.prairie, cam="push", music=-1),
    S.shot(dinner, X.inn, cam="slow", music=-2, sfx=[("creak", 1.2)], pause=0.5),
    S.shot(meeting(False), S.hutroom, cam="slow", music=-1),
    S.shot(meeting(True), S.hutroom, cam="crash", music=3, sfx=[("bow", 0.4), ("gong_soft", "end")], out="ink", pause=0.8),
    S.empty(X.prairie, lambda c, t, d: S.mist(c, t, 1000, 1500, 0.55, 18, a=0.25), cam="push", music=-3, sfx=[("door", 1.2)]),
    S.shot(trapdoor, X.inn, cam="down", music=2, calm=True, sfx=[("creak", 1.6)], pause=0.5),
    S.shot(looks_down, PL.rays, cam="slow", music=0, sfx=[("rub2", 0.2)]),
    S.shot(sees_it, X.orchard, cam="push", music=2, sfx=[("bow", 2.4)], out="drop", pause=0.6),
    S.shot(X.graves_in(11, COL, y0=1060, dy=150, cols=4), X.orchard, cam="pull", music=3, calm=True, over=M.count(11, COL, y=430, t0=0.6, dur=1.8), sfx=[("drag", 0.4), ("gong_soft", "end")], pause=0.6),
    S.shot(hammer, X.inn, cam="push", music=4, pulse=72, sfx=[("bow", 1.4)], out="shut", pause=0.6),
    S.shot(loot, S.hutroom, cam="slow", music=-1, calm=True),
    S.shot(X.news("$3,000", "REWARD", name="KANSAS, 1873", col=COL, size=190), PL.concrete, cam="push", music=0, calm=True),
    S.shot(four, X.prairie, cam="slow", music=2, swell=0.6, sfx=[("groan", 0.6)], out="bury", pause=0.9),
])
