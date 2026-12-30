"""H. H. Holmes and the Pitezel family, America, 1894. Accent: orange. Second person = Carrie Pitezel (not named in the video). The children are never shown hurt.

Sources (checked 12/29/2026): Wikipedia "H. H. Holmes" (10,000 dollar policy, staged lab explosion, parallel routes under aliases, a few blocks apart in Detroit; arrested in Boston in November 1894; 27 confessed, some
verifiably alive; nine confirmed; the hotel stories were invented by newspapers, so they are left out; hanged 7 May 1896; coffin in concrete, afraid of body snatchers); Wikipedia "Frank Geyer" and spacing.ca (letters
never sent, kept in a box; Toronto); crimelibrary.org (three blocks; the borrowed spade "to plant potatoes in the cellar"); SparkNotes / LitCharts on Larson (the route, homesick letters).
"""
import math
import random

from .. import crime as X, hunt as HU, ink as I, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (1.0, 0.46, 0.08)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="slick", hair_v=0.20, tone=0.85, top=0.26, jaw=0.90, age=0.6, bags=1.2, brow=9, build=0.86, collar=False),
    "man": dict(hair="short", hair_v=0.14, tone=0.80, top=0.34, jaw=1.04, age=0.5, bags=1.0, mustache=True),
    "girl": dict(hair="long", hair_v=0.24, tone=0.90, top=0.66, jaw=0.84, age=0.0, brow=6, build=0.74, collar=False),
    "girl2": dict(hair="long", hair_v=0.10, tone=0.90, top=0.46, jaw=0.84, age=0.0, brow=6, build=0.72, collar=False),
    "boy": dict(hair="short", hair_v=0.12, tone=0.90, top=0.56, jaw=0.86, age=0.0, build=0.74),
    "det": dict(hair="short", hair_v=0.10, tone=0.80, top=0.16, jaw=1.08, age=0.5, mustache=True),
    "nb": dict(hair="bald", hair_v=0.75, tone=0.86, top=0.5, jaw=0.94, age=1.0, bags=1.2),
}
K = "holmes"
STOPS = [("CINCINNATI", 330, 1240), ("INDIANAPOLIS", 250, 960), ("DETROIT", 620, 700), ("TORONTO", 860, 460)]


def kids(c, x, y, s, m="calm", u=0.4, look=(0, 0), n=3):
    for k, (w, dx, q) in enumerate(((C["girl"], -170, 0.92), (C["girl2"], 0, 0.84), (C["boy"], 170, 0.78))[:n]):
        person(c, w, x + dx * s, y + 60 * k * s, s * q, look=look, **S.mood(m, u))


def at_window(c, t, d):
    kids(c, 540, 800, 1.0, "sick", 0.25, (0.5 * math.sin(t), -0.1))


def plan(c, t, d):
    HU.figure(c, K, 770, 720, 1.10, q=0.22, lit=False, legs=False); person(c, C["man"], 310, 740, 1.12, legs=False, look=(0.7, 0.1), **S.mood("happy", 0.4)); M.counter(c, 1180); X.bills(c, 6, 380, 700, 1220, 1290)


def plays_dead(c, t, d):
    S.lying(c, C["man"], 330, 1340, 0.95, 1, "sleep" if t < d * 0.5 else "calm"); M.shade(c, K, 780, 720, 0.8, COL, eyes=0)


def burned(c, t, d):
    S.smoke(c, 540, 1150, 260, 700, t, 0.12, 30, 5, 0.1, 0.4); light(c, 540, 1250, 640, COL, 0.8); S.sheeted(c, 540, 1190, 1.9, 0.7)


def trip(c, t, d):
    HU.figure(c, K, 300, 760, 1.10, q=0.22, lit=False); kids(c, 720, 880, 0.95, "happy", 0.3, (-0.4, 0))


def no_mail(c, t, d):
    person(c, C["you"], 540, 720, 1.3, legs=False, look=(0.5 * math.sin(t), 0.4), **S.mood("sick", 0.4)); M.counter(c, 1210)


def three_blocks(c, t, d):
    """Two lit windows far apart, the same street."""
    u = S.ease(t / d)
    for x, y, w, who in ((150, 560, 270, "k"), (670, 980, 270, "y")):
        shape(c, [(x - 26, y - 26), (x + w + 26, y - 26), (x + w + 26, y + 396), (x - 26, y + 396)], g(0.4), 9, smooth=False); shape(c, [(x, y), (x + w, y), (x + w, y + 370), (x, y + 370)], g(0.9), 8, smooth=False)
        light(c, x + w / 2, y + 180, 320, COL, 0.6 * u)
        c.save(); I.trace(c, [(x, y), (x + w, y), (x + w, y + 370), (x, y + 370)]); c.clip()
        if who == "k":
            for q, z in ((C["girl"], 80), (C["girl2"], 190)):
                person(c, q, x + z, y + 290, 0.55, legs=False, look=(0.4, 0.3), **S.mood("sick", 0.4))
        else:
            person(c, C["you"], x + 135, y + 300, 0.72, legs=False, look=(-0.6, -0.3), **S.mood("sick", 0.4))
        c.restore()


def arrested(c, t, d):
    X.police(C["det"], hat=lambda *a: None)(c, t, d); HU.figure(c, K, 545, 860, 1.15, q=0.12, lit=False)


def follows(c, t, d):
    X.route(STOPS, COL, 0.85)(c, t, d)


def neighbor(c, t, d):
    X.two(C["nb"], C["det"])(c, t, d)


def shovel(c, t, d):
    HU.figure(c, K, 470, 800, 1.15, q=0.28 * S.ease((t - d * 0.4) / 0.6), lit=False)
    c.save(); c.translate(790, 1100); c.rotate(0.08); shape(c, [(-14, -420), (14, -420), (14, 200), (-14, 200)], g(0.45), 6, smooth=False); shape(c, [(-76, 190), (76, 190), (66, 380), (0, 430), (-66, 380)], g(0.75), 8); c.restore()


def soft(c, t, d):
    light(c, 540, 1560, 620, COL, 0.65 * S.ease((t - d * 0.3) / 0.5)); person(c, C["det"], 540, 800, 1.25, look=(0, 0.95), **S.mood("fear", S.ease(t / d))); M.lantern(c, 800, 1330, 0.9, (1, 0.95, 0.85), 0.6)
    c.save(); c.translate(540, 1640); c.scale(1.9, 0.42); c.arc(0, 0, 210, 0, 7); c.restore(); c.set_source_rgb(*g(0.02)); c.fill()


def cement(c, t, d):
    S.casket(c, 540, 1130, 1.5, 0.45)
    u = S.ease((t - d * 0.35) / (d * 0.5))
    if u > 0:
        y = 1300 - 420 * u
        shape(c, [(110, 1420), (110, y + 10), (330, y - 12), (560, y + 14), (780, y - 10), (970, y + 8), (970, 1420)], g(0.62), 11, smooth=False)


def dug(c, t, d):
    u = S.ease(t / d)
    M.shade(c, K, 540, 900, 1.0, COL, eyes=S.ease((t - d * 0.4) / 0.4)); S.mist(c, t, 1100, 1650, 0.5, 26, a=0.34)


SPEC, BEATS = S.episode("holmes", COL, C["you"], [
    S.shot(at_window, PL.home, cam="slow", music=-3),
    M.killer(K, COL, PL.hallway, x=540, y=830, s=1.05, q=(0.0, 0.24), lit=False, cam="push", music=0, sfx=[("creak", 0.4)], pause=0.6),
    S.shot(plan, PL.home, cam="slow", music=-3),
    S.shot(plays_dead, PL.office, cam="slow", music=-2, over=S.words("$10,000", 210, 420, COL, t0=2.6)),
    S.shot(burned, S.cellar, cam="down", music=1, calm=True, sfx=[("rub2", 0.0)], out="burn"),
    S.shot(X.with_him(K, C["you"], "sick", 0.3), PL.home, cam="push", music=-2),
    S.shot(trip, X.platform, cam="slow", music=-1, sfx=[("engine", 0.4)], pause=0.5),
    S.shot(X.walks_away(C["you"], carry=M.suitcase), X.platform, cam="slow", music=-2),
    S.shot(no_mail, PL.home, cam="push", music=-4, pause=0.5),
    S.shot(X.box_of(X.envelope, 10, "H. H. HOLMES", COL), PL.office, cam="push", music=1, calm=True, sfx=[("creak", 0.2)], pause=0.6),
    S.shot(three_blocks, M.lane, cam="pull", music=0, sfx=[("gong_soft", "end")], pause=0.6, out="dark"),
    S.shot(arrested, M.lane, cam="slow", music=0, sfx=[("slam", 0.5, 0.6)]),
    S.shot(follows, PL.concrete, cam="slow", music=0, calm=True, sfx=[("rub", 0.4)]),
    S.shot(X.reads(C["det"], lambda c, t, d: X.envelope(c, 540, 1310, 1.0, 0.8, 2)), PL.office, cam="push", music=-1),
    S.shot(neighbor, M.lane, cam="slow", music=-1),
    S.shot(shovel, PL.home, cam="push", music=2, sfx=[("bow", 0.8)], out="lid", pause=0.6),
    S.shot(soft, S.cellar, cam="slam", music=4, sfx=[("drag", 0.4), ("hit", "end", 1.1), ("gong", "end")], pause=1.0),
    S.shot(X.fade(C["man"], "dead"), PL.graves, cam="slow", music=-1, sfx=[("groan", 0.6)]),
    S.shot(X.people([C["you"], C["girl"], dict(C["you"], hair="long", top=0.6, age=0.1)], 8, dark=range(8), t0=0.35), M.lane, cam="pull", music=1, sfx=[("rub2", 0.4)]),
    M.close(K, COL, q=(0.0, 1.0), over=M.count(27, COL, y=430, dur=1.2), music=3, sfx=[("bow", 0.6)], out="ink"),
    S.empty(PL.graves, cam="slow", over=S.words("9", 340, 440, COL, t0=0.2), music=0, pulse=50, pool=(540, 800, 1300, 1.5)),
    S.shot(cement, S.cellar, cam="push", music=-1, calm=True, sfx=[("scrape", 1.8)]),
    S.shot(dug, PL.graves, cam="slow", music=2, swell=0.5, sfx=[("gong_soft", "end")], out="bury", pause=0.9),
])
