"""Bela Kiss, Cinkota near Budapest, Hungary, 1916. Accent: petrol yellow. Second person = his housekeeper, Mrs. Jakubec (not named in the video).

Sources (checked 12/30/2026): Wikipedia "Bela Kiss" (tinsmith; told the town police the drums held fuel for the war; conscripted in 1914, left the house to his housekeeper; the landlord opened a drum; a woman in each of seven drums, 24
bodies in all; detective chief Nagy suspected the housekeeper, who swore she knew nothing; the locked room; letters from 74 women; he ran ads and got money from the women; October 1916: a letter from a Serbian hospital, another soldier's
body in his bed; 1932 a New York homicide detective believed he saw him leaving the Times Square subway; never caught); mentalfloss.com, Deanna Cioppa (seven soldered drums, neighbours liked him, women who were not local came and nobody
knew their names, she had the key and was told never to enter, savings, the hospital bed); aetv.com, Barbara Maranzani (polite and well read, gasoline stockpiled for the war, at least 24 bodies, savings, a dead soldier in the bed, New
York sightings); crimelibrary.org (July 1916, the detective chief, the first drum). Left out because sources disagree or call it legend: marks on the bodies, his wife, the Foreign Legion.
"""
import math
import random

from .. import crime as X, hunt as HU, ink as I, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (1.0, 0.70, 0.16)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="long", hair_v=0.56, tone=0.86, top=0.26, jaw=0.94, age=0.9, bags=1.1, brow=8, build=0.94),
    "w1": dict(hair="long", hair_v=0.10, tone=0.90, top=0.60, jaw=0.86, age=0.1, brow=7, build=0.84, collar=False),
    "w2": dict(hair="long", hair_v=0.34, tone=0.88, top=0.34, jaw=0.92, age=0.4, brow=8, build=0.90),
    "w3": dict(hair="long", hair_v=0.20, tone=0.84, top=0.74, jaw=0.88, age=0.3, brow=9, build=0.86, collar=False),
    "lord": dict(hair="bald", hair_v=0.5, tone=0.82, top=0.24, jaw=1.10, age=0.8, bags=1.1, mustache=True, build=1.10),
    "det": dict(hair="slick", hair_v=0.10, tone=0.80, top=0.14, jaw=1.0, age=0.5, bags=1.2, mustache=True),
    "cop": dict(hair="short", hair_v=0.08, tone=0.80, top=0.10, pants=0.08, jaw=1.04, age=0.4, mustache=True),
    "s1": dict(hair="short", hair_v=0.10, tone=0.84, top=0.34, pants=0.30, jaw=0.96, age=0.1),
    "s2": dict(hair="short", hair_v=0.20, tone=0.78, top=0.34, pants=0.30, jaw=1.06, age=0.3, stubble=True),
}
K = "kiss"
DRUMS = [(168 + k * 248, 900, 0.57) for k in range(4)] + [(270 + k * 270, 1330, 0.66) for k in range(3)]


def seven(open_=False, lit=0.0):
    def f(c, t, d):
        for k, (x, y, s) in enumerate(DRUMS):
            on = open_ and t > d * (0.30 + 0.07 * k)
            X.drum(c, x, y, s, COL if on else None, open_=on, t=t)
    return f


def says(c, t, d):
    HU.figure(c, K, 720, 790, 1.08, q=0.26 * S.ease((t - d * 0.3) / 0.6), lit=False); M.cop(c, C["cop"], 250, 800, 1.06, "calm", 0.5, M.kepi, look=(0.8, 0.1)); X.drum(c, 480, 1480, 0.80, open_=False)


def sweeps(c, t, d):
    a = 0.10 * math.sin(t * 2.2); person(c, C["you"], 480, 830, 1.08, look=(0.4 * math.sin(t * 1.1), 0.4), **S.mood("calm", 0.5)); X.broom(c, 720, 1180, 0.95, a)


def tin(c, t, d):
    HU.figure(c, K, 540, 710, 1.18, q=0.20 * S.ease(t / d), lit=False, legs=False); M.counter(c, 1180)
    for k, (x, s) in enumerate(((210, 0.62), (450, 0.46), (820, 0.72))):
        X.pot(c, x, 1390, s)


def visitor(c, t, d):
    person(c, C["w1"], 560, 800, 0.90, look=(0.5 * math.sin(t * 1.2), 0) if t < d * 0.6 else (0, 0), **S.mood("happy", 0.3)); M.suitcase(c, 800, 1470, 1.0, 0.45)


def door(c, t, d):
    X.locked(c); u = S.ease((t - d * 0.55) / 0.3)
    if u > 0:
        X.big_key(c, 380, 1010 + 240 * (1 - u), 0.9, 0.18)


def leaves(c, t, d):
    for q, (w, x) in enumerate((("s1", 210), ("s2", 890))):
        person(c, C[w], x, 830, 0.98, look=(0, 0), **S.mood("fear", 0.3)); M.kepi(c, x, 830, 0.98) if not I.HIDE[0] else None
    HU.figure(c, K, 550, 860, 1.04, q=0.2 * S.ease((t - d * 0.5) / 0.5), lit=False); M.suitcase(c, 760, 1580, 0.95, 0.4, 2)


def winter(c, t, d):
    person(c, C["you"], 540, 900, 0.90, look=(0.3 * math.sin(t), -0.2), **S.mood("sick", 0.25)); S.snow(c, t)


def snowy(c):
    S.street(c, snowy=True)


def pries(c, t, d):
    a = 0.05 * math.sin(t * 7) * (t > d * 0.45); person(c, C["lord"], 540, 640, 1.16, legs=False, look=(0, 0.95), tilt=a, **S.mood("calm", 0.5)); X.drum(c, 540, 1420, 1.25, open_=False)
    c.save(); c.translate(690, 1010); c.rotate(-0.55 + 2 * a); shape(c, [(-16, -460), (16, -460), (18, 60), (40, 96), (20, 110), (-18, 70)], g(0.72), 8, smooth=False); I.hand(c, 0, -330, 0.1, 0.80, 1.35, 1, 0.1, 4); c.restore()


def crowd24(c, t, d):
    X.people([C["w1"], C["w2"], C["w3"]], 12, dark=range(12), t0=0.30, col=COL)(c, t, d)


def suspect(c, t, d):
    person(c, C["you"], 300, 880, 1.00, look=(0.8, -0.2), **S.mood("fear", 0.7 * S.ease(t / d))); person(c, C["det"], 760, 760, 1.22, look=(-0.8, 0.2) if t < d * 0.75 else (0, 0), opn=0.9, smile=-0.3, brow=-0.6)


def hands_key(c, t, d):
    I.limb(c, [(980, 2000), (820, 1660), (650, 1370)], 230, 150, g(0.2), 5, 10); c.save(); c.translate(580, 1300); c.rotate(-0.30); c.scale(1, -1); I.hand(c, 0, 0, 0.0, 0.86, 4.4, 1, 0.28, 4); c.restore()
    X.big_key(c, 490, 1090, 0.86, 1.15, COL)


def letters(c, t, d):
    light(c, 540, 1200, 700, COL, 0.5 * S.ease(t / d)); M.pile(X.envelope, 38, 5, 1500, 200, 92, 1.0, 0.0, 0.75)(c, t, d)


def visitors(c, t, d):
    u = S.ease((t - d * 0.45) / 0.4)
    for w, x, y, s in (("w3", 330, 800, 0.72), ("w2", 760, 800, 0.72), ("w1", 545, 890, 0.94)):
        person(c, C[w], x, y, s, look=(0, 0), glow=0.9 * u, col=COL, **S.mood("dead" if u > 0.4 else "happy", 0.4))
    M.suitcase(c, 800, 1530, 1.0, 0.45)


def bed_there(c, t, d):
    M.bed(c, None, y=1010, sheet=True); person(c, C["det"], 200, 1010, 1.25, "back", legs=False)


def not_him(c, t, d):
    M.shade(c, K, 850, 560, 0.62, COL, eyes=S.ease((t - d * 0.45) / 0.3)); M.bed(c, C["s2"], "sleep", 1060)


def walks_out(c, t, d):
    u = S.ease(t / d)
    for w, x, y, s in (("s1", 210, 1000, 0.72), ("w2", 900, 980, 0.70)):
        person(c, dict(C[w], top=0.16), x, y, s, look=(-0.3, 0), **S.mood("calm", 0.4))
    M.shade(c, K, 540, 1150 - 210 * u, 0.86 + 0.10 * u, COL, eyes=u)


def gone(c, t, d):
    a = 1 - S.ease((t - d * 0.35) / (d * 0.5))
    c.push_group(); M.shade(c, K, 540, 850, 1.05, COL, eyes=1.0); c.pop_group_to_source(); c.paint_with_alpha(a); S.mist(c, t, 900, 1650, 0.55, 34, a=0.40)


SPEC, BEATS = S.episode("kiss", COL, C["you"], [
    S.shot(seven(), X.shed, cam="push", music=0, calm=True, sfx=[("creak", 0.2), ("gong_soft", "end")]),
    S.shot(says, X.shed, cam="slow", music=-1, pause=0.7),
    S.shot(sweeps, PL.home, cam="slow", music=-4, sfx=[("scrape", 0.2)]),
    S.shot(tin, M.shop, cam="push", music=-3),
    S.shot(visitor, PL.hallway, cam="slow", music=-2, fg=S.behind(x=170, y=1360, s=1.7, long=True), sfx=[("creak", 0.5)]),
    S.shot(door, PL.concrete, cam="push", music=0, calm=True, sfx=[("door", 0.4), ("gong_soft", "end")], out="shut", pause=0.6),
    S.shot(leaves, X.platform, cam="slow", music=-2, sfx=[("engine", 0.3)]),
    S.shot(winter, snowy, cam="pull", music=-4, over=S.words("1916", 260, 400, COL, t0=0.3), sfx=[("rub2", 0.3)]),
    S.shot(pries, X.shed, cam="push", music=0, sfx=[("creak", 0.3), ("scrape", 1.2)]),
    S.face(C["lord"], "fear", PL.rays, look=(0, 0.6), music=2, hush=0.6, sfx=[("gong", "end")], out="dark", pause=0.9),
    S.shot(seven(True), X.shed, cam="slam", music=4, calm=True, sfx=[("hit", "end", 1.1), ("gong", "end")], pause=1.0),
    S.shot(crowd24, PL.graves, cam="pull", music=1, over=M.count(24, COL, y=430, dur=1.2), sfx=[("drag", 0.4)], out="bury", pause=0.6),
    S.shot(suspect, PL.home, cam="push", music=-1, pulse=60),
    S.shot(hands_key, PL.rays, cam="slow", music=-1, sfx=[("creak", 0.4)]),
    S.shot(letters, PL.office, cam="slam", music=3, calm=True, over=M.count(74, COL, y=430, dur=1.4), sfx=[("rub", 0.2), ("hit", "end", 1.0)], pause=0.9),
    S.shot(X.news("MARRIAGE", "LONELY MAN", "SEEKS WIFE", name="BUDAPEST"), PL.home, cam="push", music=-3, calm=True),
    S.shot(visitors, PL.hallway, cam="slow", music=0, sfx=[("gong_soft", "end")], out="bloom", at=(545, 900), pause=0.7),
    M.close(K, COL, q=(0.0, 1.0), music=3, sfx=[("bow", 0.6)], out="eye"),
    S.shot(bed_there, PL.ward, cam="push", music=-2, pulse=66, sfx=[("creak", 0.4)]),
    S.shot(not_him, PL.ward, cam="slam", music=3, sfx=[("hit", "end", 1.0), ("gong", "end")], pause=1.0),
    S.shot(walks_out, X.subway, cam="slow", music=0, sfx=[("engine", 0.2)], out="doors"),
    S.shot(gone, S.alleyway, cam="slow", music=0, swell=0.5, sfx=[("gong_soft", "end")], out="ink", pause=0.9),
])
