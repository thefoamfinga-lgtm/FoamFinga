"""Anna Marie Hahn, Cincinnati, Ohio, 1937. Accent: poison green. Second person = the coal dealer George Heis, who lived (not named in the video).

Sources (checked 12/30/2026): Murderpedia "Anna Marie Hahn", with Michael Newton, An Encyclopedia of Modern Serial Killers (Heis: a couple of house flies sampled the beer and dropped dead, she would not share the drink, he sent her away, he was
partly paralysed) and David Lohr (62 years old, met her a year earlier); executedtoday.com, 7 December 2015 (she refused to sample the beer, he sent her away and did not report her; first woman in Ohio's electric chair); The Cincinnati Enquirer,
Amber Hunt, February 2024, on aol.com (coal dealer, he wanted to marry her, about 2,000 dollars taken from his company for her, wheeled into the courtroom, "You did this to me"); TIME, 15 November 1937, "German Cooking" (late evening snack of beer and
pancakes, partial paralysis, horse races, the diamond rings missing from the Colorado hotel, old Obendoerfer died on the trip); Wikipedia "Anna Marie Hahn" (Ernst Kohler left her a house, Jacob Wagner his money, five dead men, arsenic, executed 7 December 1938).
Left out because sources disagree: the exact sums, the ages, which poison in which case.
"""
import math

from .. import crime as X, hunt as HU, ink as I, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (0.74, 0.98, 0.12)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="bald", hair_v=0.62, tone=0.84, top=0.40, pants=0.14, jaw=1.04, age=0.9, bags=1.1, mustache=True, build=1.04),
    "o1": dict(hair="bald", hair_v=0.80, tone=0.86, top=0.24, pants=0.16, jaw=0.94, age=1.0, bags=1.2, brow=9),
    "o2": dict(hair="short", hair_v=0.72, tone=0.82, top=0.34, pants=0.14, jaw=1.06, age=1.0, bags=1.1, mustache=True),
    "o3": dict(hair="bald", hair_v=0.55, tone=0.80, top=0.14, pants=0.20, jaw=1.0, age=1.0, bags=1.3, build=0.92),
    "o4": dict(hair="slick", hair_v=0.85, tone=0.88, top=0.46, pants=0.18, jaw=0.90, age=1.0, bags=1.0, brow=8, build=0.90),
    "o5": dict(hair="bald", hair_v=0.40, tone=0.84, top=0.30, pants=0.12, jaw=1.08, age=1.0, bags=1.2, stubble=True),
    "cop": dict(hair="short", hair_v=0.08, tone=0.80, top=0.10, pants=0.08, jaw=1.04, age=0.4),
}
K = "hahn"


def two_flies(c, t, d, at=((432, 1000), (560, 1010))):
    for k, (x, y) in enumerate(at):
        u = S.ease((t - d * (0.30 + 0.16 * k)) / 0.9); q = 1 - u
        S.fly(c, x + 420 * q * math.sin(4 * q + k * 2.4), y - 500 * q + 40 * math.sin(t * 9 + k) * q, 1.15, 0.5 - k + 2.5 * q, False)


def serves(c, t, d):
    HU.figure(c, K, 740, 760, 1.12, q=0.24 * S.ease(t / d), lit=False, legs=False); M.counter(c, 1150); X.beer(c, 470, 1230, 1.05); two_flies(c, t, d)


def dead_flies(c, t, d, y=1270):
    M.counter(c, 900, 0.34); X.beer(c, 540, 1010, 1.7)
    for k, x in enumerate((250, 830)):
        q = min(1.0, max(0.0, (t - d * (0.12 + 0.16 * k)) / 0.22)); c.save(); c.translate(x, 700 + (y - 700) * q * q); c.scale(1, -0.72 if q >= 1 else 1); S.fly(c, 0, 0, 2.5, 1.2 + k * 2.4 if q >= 1 else 5 * q + k, True); c.restore()


def coal_man(c, t, d):
    X.coal(c, 830, 1640, 1.0); person(c, C["you"], 420, 830, 1.06, look=(0.4 * math.sin(t), -0.1), **S.mood("happy", 0.6 * S.ease(t / d))); X.shovel(c, 700, 1230, 0.85, -0.12)


def late_dinner(c, t, d):
    HU.figure(c, K, 720, 770, 1.10, q=0.26 * S.ease((t - d * 0.2) / 0.8), lit=False, legs=False); person(c, C["you"], 290, 850, 1.04, legs=False, look=(0.7, 0.1), **S.mood("happy", 0.5)); M.counter(c, 1190); X.pancakes(c, 520, 1330, 0.84, t)


def lends(c, t, d):
    HU.figure(c, K, 750, 770, 1.08, q=0.22, lit=False, legs=False); person(c, C["you"], 300, 850, 1.04, legs=False, look=(0.5, 0.5), **S.mood("calm", 0.5)); M.counter(c, 1170); u = S.ease((t - d * 0.4) / 0.6)
    c.save(); c.translate(-150 + 300 * u, 0); X.bills(c, 12, 400, 680, 1240, 1330, 4, 1.15); c.restore()


def feels_ill(c, t, d):
    person(c, C["you"], 540, 760, 1.20, legs=False, look=(0.1, 0.9), tilt=0.05 * math.sin(t * 1.5), **S.mood("sick", 0.8 * S.ease(t / d))); M.counter(c, 1170); X.beer(c, 540, 1270, 0.95)
    for k, x in enumerate((330, 740)):
        c.save(); c.translate(x, 1330); c.scale(1, -0.75); S.fly(c, 0, 0, 1.5, 1.0 + 2 * k, True); c.restore()


def you_first(c, t, d):
    HU.figure(c, K, 540, 1120, 1.95, q=0.0, lit=False, legs=False, tilt=0.03 * math.sin(t * 2)); X.beer(c, 260, 1330, 1.25); c.save(); c.translate(230, 1500); c.rotate(3.0); I.hand(c, 0, 0, 0, 0.84, 1.9, 1, 0.1, 4); c.restore()


def old_friends(c, t, d):
    person(c, C["o1"], 310, 800, 1.10, legs=False, look=(0.3, 0), **S.mood("happy", 0.5)); person(c, C["o2"], 770, 820, 1.08, legs=False, look=(-0.3, 0), **S.mood("happy", 0.4)); M.counter(c, 1180); X.big_key(c, 320, 1330, 0.55, 1.2); X.bills(c, 9, 680, 880, 1260, 1330, 6, 0.95)


FIVE = (("o1", 250, 740, 0.72), ("o2", 540, 720, 0.72), ("o3", 830, 740, 0.72), ("o4", 380, 1030, 0.86), ("o5", 715, 1030, 0.86))


def one_by_one(c, t, d):
    for k, (w, x, y, s) in enumerate(FIVE):
        c.push_group(); person(c, C[w], x, y, s, look=(0, 0), **S.mood("calm", 0.4)); p = c.pop_group(); u = S.ease((t - d * (0.15 + 0.15 * k)) / 0.22); c.set_source(p); c.paint_with_alpha(1 - u); c.set_source_rgba(0.012, 0.012, 0.015, u); c.mask(p)


def rings(c, t, d):
    M.counter(c, 1120); X.ringbox(c, 540, 1010, 1.05, 1 - S.ease((t - d * 0.62) / 0.3))


def opens_grave(c, t, d):
    shape(c, [(360, 1250), (720, 1244), (800, 1480), (280, 1490)], g(0.0), 12, smooth=False); light(c, 540, 1300, 620, COL, 0.9 * S.ease((t - d * 0.6) / 0.3))
    for q, x in enumerate((205, 880)):
        M.cop(c, C["cop"], x, 800, 1.04, "calm", 0.5, M.kepi, look=(0.7 if q == 0 else -0.7, 0.8))
    X.shovel(c, 330, 1160, 0.80, 0.18); M.lantern(c, 640, 1150, 0.95)


def races(c, t, d):
    for n, (y, s, sp) in enumerate(((1010, 0.62, 270), (1130, 0.78, 330), (1290, 0.98, 390))):
        X.horse(c, 120 + sp * t * 0.55 + 90 * n, y, s, t, n + 2, COL if n == 1 else None)


def wheeled_in(c, t, d):
    z = 0.78 + 0.22 * S.ease(t / d); X.wheelchair(c, 540, 800, z, C["you"], "sick", (0, 0), t * 1.5, 0.7)


def accused(c, t, d):
    X.dock(K, COL, 0.9, lit=True, y=800)(c, t, d); u = S.ease((t - d * 0.22) / 0.35)
    if u > 0:
        X.pointing(c, 250 - 150 * (1 - u), 1390 + 700 * (1 - u), 0.42, 0.98, C["you"]["tone"], 0.30)


def the_chair(c, t, d):
    X.straps_chair(c, 540, 1010, 1.06, COL)


SPEC, BEATS = S.episode("hahn", COL, C["you"], [
    S.shot(serves, X.kitchen, cam="push", music=-1, sfx=[("creak", 0.4)]),
    S.shot(dead_flies, PL.home, cam="slam", music=2, calm=True, sfx=[("hit", "end", 1.0), ("gong", "end")], pause=0.9),
    S.shot(coal_man, S.mill, cam="slow", music=-4),
    S.shot(late_dinner, X.dining, cam="slow", music=-3),
    S.shot(lends, PL.office, cam="slow", music=-3),
    S.shot(feels_ill, X.kitchen, cam="dutch", music=-1, sfx=[("groan", 0.4)]),
    S.shot(you_first, PL.hallway, cam="push", music=1, sfx=[("gong_soft", 0.9), ("door", "end")], out="shut", pause=0.8),
    S.shot(old_friends, M.shop, cam="slow", music=-3),
    S.shot(one_by_one, PL.ward, cam="pull", music=0, sfx=[("rub2", 0.2)], out="dark", pause=0.7),
    S.shot(rings, X.platform, cam="push", music=-1, calm=True, sfx=[("engine", 0.2)]),
    S.shot(opens_grave, PL.graves, cam="slam", music=3, sfx=[("scrape", 0.6), ("hit", "end", 1.0)], over=S.words("ARSENIC", 230, 420, COL, t0=2.75), out="bury", pause=0.9),
    S.shot(races, X.racetrack, cam="right", music=1, sfx=[("engine", 0.0)]),
    S.shot(wheeled_in, X.court, cam="slow", music=-3, sfx=[("creak", 0.3), ("creak", 1.5)], out="eye"),
    S.shot(accused, X.court, cam="crash", music=3, sfx=[("bow", 0.3), ("gong", "end")], pause=0.9),
    S.shot(the_chair, M.cell_room, cam="slow", music=0, calm=True, sfx=[("gong_soft", "end")], out="ink", pause=0.9),
])
