"""Liu Pengli, king of Jidong in China, 144-116 BC. Accent: a hard red. Second person = the son of one of the dead, who wrote to the emperor (his name is not known).

Sources (checked 1/1/2027): Wikipedia "Liu Pengli", after Sima Qian, Records of the Grand Historian (Shiji), chapter 58 (made king in the sixth year of the middle era of Emperor Jing, 144 BC; went out with tens of slaves and young men hiding from the law; people were afraid to leave their homes at night;
more than a hundred victims; the son of one of them accused him to the emperor; the court asked for his death; the emperor could not bear to have a relative killed; made a commoner and banished to Shangyong; some call him the first serial killer, this is not agreed on); The Historian's Hut, 13 April 2019, after
Burton Watson's translation ("murdering people and seizing their belongings for sheer sport"; twenty or thirty followers; the letter came around 116 BC, in the 29th year of his rule; the emperor's own people found over a hundred dead; the kingdom was dissolved); The Lineup, Orrin Grey, 9 August 2021 (the whole
story rests on one book). No source names a victim or an age, none mentions children. Left out because the sources disagree: which emperor it was in the end, whether he was the emperor's cousin or nephew ("family"), whether the charges were political. The signs on the bamboo strips are scribbles.
"""
import math
import random

from .. import crime as X, hunt as HU, ink as I, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (1.0, 0.20, 0.10)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="slick", hair_v=0.08, tone=0.84, top=0.44, pants=0.24, jaw=0.98, age=0.1, bags=0.8),
    "f": dict(hair="slick", hair_v=0.74, tone=0.80, top=0.38, pants=0.22, jaw=0.98, age=1.0, bags=1.2, build=0.94),
    "v1": dict(hair="slick", hair_v=0.14, tone=0.80, top=0.30, pants=0.2, jaw=1.04, age=0.5, bags=1.0),
    "v2": dict(hair="slick", hair_v=0.06, tone=0.88, top=0.56, pants=0.3, jaw=0.86, age=0.3, bags=0.9, brow=7, build=0.86),
    "v3": dict(hair="slick", hair_v=0.60, tone=0.84, top=0.34, pants=0.2, jaw=0.92, age=0.9, bags=1.2, build=0.90),
    "v4": dict(hair="slick", hair_v=0.10, tone=0.76, top=0.46, pants=0.2, jaw=1.08, age=0.6, bags=1.1, stubble=True),
    "g1": dict(hair="slick", hair_v=0.06, tone=0.66, top=0.16, pants=0.1, jaw=1.10, age=0.5, bags=1.3, stubble=True, build=1.10, brow=17),
    "g2": dict(hair="slick", hair_v=0.10, tone=0.72, top=0.22, pants=0.1, jaw=0.94, age=0.2, bags=1.2, brow=15),
    "g3": dict(hair="bald", hair_v=0.10, tone=0.62, top=0.18, pants=0.1, jaw=1.04, age=0.6, bags=1.3, stubble=True, build=1.04, brow=16),
    "j1": dict(hair="slick", hair_v=0.50, tone=0.86, top=0.12, pants=0.1, jaw=0.96, age=0.8, bags=1.1),
    "j2": dict(hair="slick", hair_v=0.16, tone=0.82, top=0.12, pants=0.1, jaw=1.04, age=0.5, bags=1.0),
    "emp": dict(hair="slick", hair_v=0.08, tone=0.90, top=0.10, pants=0.1, jaw=0.98, age=0.4, bags=0.9, build=1.04),
}
V = dict(you=0.44, f=0.38, v1=0.30, v2=0.58, v3=0.36, v4=0.46, g1=0.15, g2=0.22, g3=0.18)
K = "pengli"


def h(c, w, x, y, s, m="calm", u=0.5, look=(0, 0), **k):
    X.han(c, C[w], x, y, s, m, u, look, V.get(w, 0.12), **k)


def all_know(c, t, d):
    """Everybody looks the same way, then at us."""
    lk = -0.9 if t < d * 0.55 else 0.0
    for w, x, y, s in (("v3", 200, 700, 0.84), ("v1", 540, 660, 0.88), ("v4", 870, 700, 0.84), ("v2", 350, 900, 1.02), ("you", 730, 910, 1.04)):
        h(c, w, x, y, s, "fear", 0.3, (lk, -0.3 if lk else 0))


def too_big(c, t, d):
    """A small man of the law in front of a very big door."""
    X.han(c, C["j2"], 540, 1080, 0.50, back=True, v=0.14, long=True)


def bolt(c, t, d):
    lk = (0.0, 0) if t > d * 0.62 else (0.6, 0.1); h(c, "you", 300, 860, 1.06, "fear", 0.3, lk)


def room(c):
    X.han_room(c, 1.0)


def torches(c, t, d):
    """A crowd of outlines with fire in their hands, row behind row."""
    u = S.ease(t / d); light(c, 540, 900, 720, (1, 1, 0.94), 0.55)
    for row, (n, dx, y, s, v, L) in enumerate(((6, 186, 800, 0.36, 0.17, (0, 3, 5)), (4, 268, 950, 0.56, 0.085, (1, 3)), (3, 372, 1190, 0.88, 0.02, (0, 2)))):
        for k in range(n):
            x = 540 + (k - (n - 1) / 2) * dx; s2 = s * (0.94 + 0.10 * u); yy = y + 14 * (k % 2) + 5 * abs(math.sin(t * 4 + k)); side = 1 if x > 540 else -1; tx, ty = x + side * 196 * s2, yy - 300 * s2
            if k in L and not I.HIDE[0]:
                brush(c, [(x + side * 190 * s2, yy + 420 * s2), (x + side * 194 * s2, yy), (tx, ty)], 34 * s2, g(0.01), taper=0.03); brush(c, [(x + side * 190 * s2, yy + 410 * s2), (x + side * 194 * s2, yy), (tx, ty)], 17 * s2, g(0.50), taper=0.03); S.fire(c, tx, ty, 120 * s2, 330 * s2, t, (0.98, 0.98, 0.98), 5, k)
            c.push_group(); X.han(c, C[("g1", "g2", "g3")[(k + row) % 3]], x, yy, s2, v=0.1); p = c.pop_group(); c.set_source_rgb(v, v, v * 1.02); c.mask(p)
            if not I.HIDE[0]:
                for sx in (-1, 1):
                    c.save(); c.translate(x + sx * 47 * s2, yy - 232 * s2); c.scale(1, 0.55); c.arc(0, 0, 19 * s2, 0, 7); c.restore(); c.set_source_rgb(0.95, 0.95, 0.93); c.fill()


def band(c, t, d):
    for k, (w, x, y, s) in enumerate((("g2", 225, 800, 1.08), ("g3", 860, 800, 1.10), ("g1", 540, 850, 1.24))):
        h(c, w, x, y, s, "calm", 0.8, (0, 0))
        if not I.HIDE[0]:                                     # a cloth over the lower half of the face
            c.save(); c.translate(x, y - 70 * s); c.scale(s, s); c.translate(0, -150); shape(c, [(-112, 20), (0, 34), (112, 20), (104, 96), (50, 168), (0, 186), (-50, 168), (-104, 96)], g(0.10 + 0.05 * k), 7)
            for q in range(3):
                brush(c, [(-86, 54 + q * 32), (0, 70 + q * 34), (86, 54 + q * 32)], 5, g(0.42), salt=q)
            c.restore()


def old_book(c, t, d):
    X.slips(c, 540, 860, 1.0, 13, 1.0, COL if t > d * 0.55 else None, tilt=-0.03)


def late(c, t, d):
    """Two bowls, one of them untouched."""
    h(c, "you", 300, 880, 1.00, "calm", 0.6, (0.8 if t < d * 0.6 else 0.2, 0.0)); shape(c, [(440, 1230), (1000, 1230), (1060, 1340), (380, 1340)], g(0.34), 10, smooth=False); shape(c, [(400, 1340), (1040, 1340), (1030, 1380), (410, 1380)], g(0.18), 8, smooth=False)
    for x in (560, 860):
        shape(c, [(x - 74, 1216), (x - 40, 1280), (x + 40, 1280), (x + 74, 1216)], g(0.90), 8); X.oval(c, x, 1216, 74, 16, 0.30, 7)
    X.oil_lamp(c, 940, 1230, 0.34, t)


def morning(c, t, d):
    lk = (0.8, 0.8) if t < d * 0.52 else (0, 0); h(c, "you", 330, 800, 1.04, "fear", 0.6, lk); X.straw_hat(c, 775, 1280, 0.98, 0.10)


def writes(c, t, d):
    u = 0.15 + 0.62 * S.ease(t / d); X.slips(c, 540, 830, 0.98, 13, u); n = u * 13; k = int(n); xx = 540 + 0.98 * (403 - 62 * (k + 0.5)); yy = 830 + 0.98 * (-350 + 700 * (n - k)); X.brush_hand(c, xx, yy + 10, 0.94, 0.84, 0.40)


def counted(c, t, d):
    for sx, w in ((-1, "j1"), (1, "j2")):
        X.han(c, C[w], 540 + sx * 250, 620, 0.62, "fear", 0.3, (0, 0.6), 0.12, cap=True, long=True)
    X.mounds(c, t, d, 24, COL, 0.55)


def family(c, t, d):
    X.oil_lamp(c, 120, 1420, 0.92, t); X.oil_lamp(c, 960, 1420, 0.92, t + 1); lk = (0, 0.4) if t < d * 0.62 else (0, 0)
    X.han(c, C["emp"], 540, 800, 1.04, "calm", 0.7, lk, 0.10, long=True)
    if not I.HIDE[0]:
        X.mian(c, 540, 800, 1.04, 0.0, t)
    for sx, w in ((-1, "j1"), (1, "j2")):
        X.han(c, C[w], 540 + sx * 290, 1150, 0.92, back=True, v=0.14, long=True)


def sent_away(c, t, d):
    """Without his crown, a servant of nobody, out of the country."""
    u = S.ease(t / d); X.han(c, HU.WHO[K], 430, 860 - 30 * u + 5 * abs(math.sin(t * 5)), 0.84 - 0.22 * u, v=0.12, back=True, long=True)
    c.save(); c.translate(830, 1385); c.rotate(0.22); c.scale(1.05, 1.05); c.rectangle(-240, -340, 480, 250); c.clip(); HU.wear(c, K); c.restore()


def last_light(c, t, d):
    h(c, "you", 330, 870, 1.04, "calm", 0.6, (0.7 if t < d * 0.55 else 0.0, 0)); X.slips(c, 820, 1210, 0.34, 13, 1.0, COL, tilt=0.06); light(c, 820, 1210, 260, COL, 0.5)


SPEC, BEATS = S.episode(K, COL, C["you"], [
    S.shot(all_know, X.han_lane, cam="slow", music=-4, sfx=[("rub2", 0.5)], pause=0.6),
    S.shot(too_big, X.han_gate, cam="slam", music=1, sfx=[("creak", 0.1), ("hit", "end", 1.0), ("gong", "end")], pause=0.9),
    S.shot(bolt, room, cam="push", music=-3, sfx=[("slam", 6.35, 0.7)]),
    S.shot(torches, X.han_lane, cam="push", music=-1, sfx=[("rub", 0.3), ("rub2", 1.4)], pause=0.6),
    S.shot(band, PL.concrete, cam="slow", music=-1, sfx=[("bow", 0.4)]),
    S.shot(old_book, PL.rays, cam="push", music=0, calm=True, sfx=[("scrape", 0.4), ("gong_soft", "end")], out="burn", pause=0.8),
    S.shot(late, room, cam="slow", music=-5, sfx=[("creak", 0.5)], pause=0.7),
    S.shot(morning, X.han_lane, cam="push", music=-1, hush=0.2, sfx=[("bow", 0.2), ("gong_soft", "end")], pause=0.8),
    M.close(K, COL, PL.rays, music=4, sfx=[("scrape", 0.3), ("hit", "end", 1.1), ("gong", "end")], out="eye", pause=1.0),
    S.shot(writes, PL.concrete, cam="slow", music=-3, calm=True, sfx=[("rub", 0.4)]),
    S.shot(counted, S.pasture, cam="slam", music=2, over=M.count(100, (0.98, 0.98, 0.98), 420, 230, 0.4, 1.3, "", "+"), sfx=[("rub2", 0.3), ("hit", "end", 1.0), ("gong", "end")], out="bury", pause=0.9),
    S.shot(family, X.han_hall, cam="slow", music=-1, sfx=[("creak", 0.5)]),
    S.shot(sent_away, S.pasture, cam="slow", music=-2, sfx=[("door", 0.1, 0.6), ("gong_soft", "end")], out="doors", pause=0.7),
    S.shot(last_light, lambda c: X.han_room(c, 0.0, 1.0), cam="push", music=1, sfx=[("creak", 0.4), ("gong_soft", "end")], out="lid", pause=0.9),
])
