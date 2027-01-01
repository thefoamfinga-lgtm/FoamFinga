"""Billy Gohl, the "Ghoul of Grays Harbor", Aberdeen, Washington, 1903-10. Accent: sea green. Second person = a sailor who has just come in (1909).

Sources (checked 1/1/2027): Wikipedia "Billy Gohl" (official of the Sailors' Union of the Pacific; sailors came to his office for their mail and to put money aside; he asked about family and friends in the area; about 40 bodies in the water from 1905 to 1910, "the floater fleet"; Charles Hatberg / Hadberg, found
2 February 1910; guilty on 12 May 1910, life; died 1927); Washington State Library blog, "William Gohl - Not a Nice Man" (Charles's body known partly by a tattoo; the young sailor John Klingenberg confessed and said Gohl had given the order); UW Press blog, Aaron Goings, 9 September 2020, on his book "The Port
of Missing Men" (agent 1903-10, twice president of the labor council; on the day of the arrest the Aberdeen Daily World blamed him for "more than 40 bodies"; the employers wanted him silenced); The Daily World, 16 December 2020, review by John Larson (the "floater fleet" was the result of a dangerous
waterfront, drownings and drink; the town argued about paying detectives to help convict him); New Books Network (so many bodies that they were called the floater fleet); crimesolverscentral.com (most of them never identified; mail, dues, work; the trapdoor is a later legend). Left out because the sources
disagree or it is a legend: the trapdoor, 41 to 124 victims, one or two convictions, the second man (never found). All victims named anywhere are grown men.
"""
import math
import random

from .. import crime as X, hunt as HU, ink as I, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (0.06, 0.95, 0.70)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="short", hair_v=0.36, tone=0.82, top=0.18, pants=0.14, jaw=1.0, age=0.25, bags=0.8, stubble=True),
    "a": dict(hair="short", hair_v=0.10, tone=0.72, top=0.20, pants=0.14, jaw=1.08, age=0.5, bags=1.1, mustache=True),
    "b": dict(hair="bald", hair_v=0.40, tone=0.84, top=0.16, pants=0.14, jaw=1.02, age=0.7, bags=1.2),
    "c": dict(hair="slick", hair_v=0.58, tone=0.86, top=0.22, pants=0.14, jaw=0.94, age=0.2, bags=0.9),
    "d": dict(hair="short", hair_v=0.22, tone=0.60, top=0.18, pants=0.12, jaw=1.04, age=0.4, bags=1.0),
    "young": dict(hair="short", hair_v=0.66, tone=0.90, top=0.20, pants=0.16, jaw=0.92, age=0.0, bags=0.9),
    "r1": dict(hair="bald", hair_v=0.80, tone=0.88, top=0.08, pants=0.06, jaw=1.12, cheek=1.12, age=0.8, bags=1.3, build=1.14, mustache=True, collar=False),
    "r2": dict(hair="slick", hair_v=0.70, tone=0.84, top=0.10, pants=0.06, jaw=0.92, age=0.9, bags=1.2, collar=False),
    "r3": dict(hair="slick", hair_v=0.20, tone=0.86, top=0.07, pants=0.06, jaw=1.06, cheek=1.06, age=0.6, bags=1.0, build=1.06, mustache=True, collar=False),
    "cop": dict(hair="short", hair_v=0.10, tone=0.80, top=0.12, pants=0.10, jaw=1.06, age=0.4, mustache=True),
}
K = "gohl"


def port(c):
    X.timber_port(c)


def pier(c):
    X.timber_port(c, True)


def caps(c, t, d, n=7, lit=False):
    """Sailors' caps on black water."""
    r = random.Random(11); P = [(250, 620), (760, 560), (520, 800), (880, 900), (210, 1000), (610, 1100), (900, 1240), (330, 1290), (560, 560)]
    for k, (x, y) in enumerate(P[:n]):
        u = S.ease((t - d * 0.07 * k) / 0.5); on = lit and t > d * (0.34 + 0.06 * k)
        if u > 0:
            X.sea_cap(c, x + 22 * math.sin(t * 0.6 + k), y + 12 * math.sin(t * 0.9 + 2 * k), 0.95 * (0.7 + 0.3 * u), r.uniform(-0.5, 0.5) + 0.10 * math.sin(t * 0.7 + k), 0.92, COL if on else None, t % 1)


def drifting(c, t, d):
    caps(c, t, d, 5)


def fleet(c, t, d):
    """In formation, like ships."""
    P = [(540, 560), (370, 720), (710, 720), (220, 890), (860, 890), (540, 900), (380, 1080), (700, 1080), (540, 1250)]
    for k, (x, y) in enumerate(P):
        on = t > d * (0.30 + 0.05 * k); yy = y - 46 * t / d; X.sea_cap(c, x + 8 * math.sin(t + k), yy, 0.86, 0.10 * math.sin(t * 0.8 + k), 0.92, COL if on else None, t % 1)


def arrives(c, t, d):
    X.tall_ship(c, 250, 980, 0.92, t, 1, 0.66); X.sailor(c, C["you"], 640, 760, 1.04, "happy", 0.25, (0.5 if t < d * 0.5 else 0, 0), bag=True)


def counter_(c, t, d):
    X.sailor(c, C["you"], 540, 690, 1.16, "calm", 0.5, (0, 0.7), legs=False); M.counter(c, 1140); u = S.ease((t - d * 0.12) / 0.35); v = S.ease((t - d * 0.56) / 0.35)
    if u > 0:
        X.envelope(c, 320, 1240 + 60 * (1 - u), 1.0, 0.94, 1)
    for k in range(7):
        w = S.ease((t - d * (0.56 + 0.04 * k)) / 0.2)
        if w > 0:
            X.coin(c, 700 + 74 * (k % 3) + 20 * (k // 3), 1300 - 24 * (k // 3) - 40 * (1 - w), 0.95, 0.92 - 0.1 * (k % 2), k)


def asks(c, t, d):
    HU.figure(c, K, 660, 690, 1.20, q=0.34 * S.ease((t - d * 0.35) / 0.8), lit=False, legs=False); M.counter(c, 1160); X.sailor(c, C["you"], 190, 1130, 1.30, legs=False, hat=True, facing="back")


def no(c, t, d):
    X.sailor(c, C["you"], 540, 600 + 300 * 2.1, 2.1, "calm", 0.5, (0, 0), legs=False)


def no_name(c, t, d):
    n = 0
    for q in range(3):
        for k in range(4):
            u = S.ease((t - d * (0.05 + 0.045 * ((n * 5) % 12))) / 0.2); n += 1
            if u > 0:
                X.tag(c, 168 + k * 248, 770 + q * 236, 0.44, "NO NAME", "?", COL if n in (3, 6, 12) else None, 0.07 * math.sin(t * 1.4 + n))


def drink(c, t, d):
    for k, (w, x, y) in enumerate((("a", 215, 720), ("d", 540, 690), ("b", 865, 720))):
        a = 1 - 0.95 * S.ease((t - d * 0.48) / 0.5) if k == 1 else 1.0
        if a > 0.06:
            c.push_group(); X.sailor(c, C[w], x, y, 1.04, "happy", 0.5, (0, 0), legs=False, hat=k != 2); c.pop_group_to_source(); c.paint_with_alpha(a)
    M.counter(c, 1120)
    for x in (215, 540, 865):
        X.beer(c, x + 40, 1180, 0.9)


def tattoo(c, t, d):
    X.tattoo_arm(c, 560, 850, 0.92, S.ease((t - d * 0.50) / 0.4), COL)


def talks(c, t, d):
    M.shade(c, K, 540, 560, 1.34, COL, eyes=S.ease((t - d * 0.52) / 0.4)); person(c, C["young"], 540, 900, 1.06, legs=False, look=(0.7 * math.sin(t * 1.4), 0.1), **S.mood("fear", 0.6)); M.counter(c, 1290)


def rich(c, t, d):
    for w, x, y, s, h in (("r2", 205, 800, 1.04, 190), ("r3", 880, 810, 1.06, 150), ("r1", 540, 860, 1.20, 130)):
        person(c, C[w], x, y, s, look=(0, 0) if t > d * 0.3 else (0.5 * (540 - x) / 330, 0), **S.mood("calm", 0.7))
        if not I.HIDE[0]:
            X.suit(c, x, y, s, 0.14, 0.5); X.topper(c, x, y, s, 0.0, 0.07, h)


def danger(c, t, d):
    """Nobody on the pier, one plank is missing."""
    shape(c, [(236, 1262), (844, 1262), (870, 1346), (210, 1346)], g(0.0), 8, smooth=False); X.sea_cap(c, 690, 1180, 0.80, 0.25, 0.92); S.mist(c, t, 860, 1240, 0.9, 20, 5, 0.34)


def nobody_knows(c, t, d):
    who = ("a", "c", "b", "d", "you"); n = 0
    for q in range(3):
        for k in range(4 - q % 2):
            x = 540 + (k - (3 - q % 2) / 2) * 262; y = 620 + q * 250; s = 0.74 + 0.10 * q; off = S.ease((t - d * (0.34 + 0.04 * ((n * 5) % 11))) / 0.35); w = C[who[(n * 2 + q) % 5]]; n += 1
            X.sailor(c, w, x, y, s, "calm", 0.6, (0, 0), legs=False, hat=bool((n + q) % 3))
            if off > 0 and not I.HIDE[0]:                     # a face that nobody remembers
                c.save(); c.translate(x, y - 215 * s); c.scale(s, s); c.scale(1, 1.22); c.arc(0, 18, 104, 0, 7); c.restore(); c.set_source_rgba(0.012, 0.012, 0.015, off); c.fill()


SPEC, BEATS = S.episode(K, COL, C["you"], [
    S.shot(drifting, X.dark_water, cam="slow", music=-3, calm=True, sfx=[("drops", 0.2, 0.9), ("creak", 1.4)], pause=0.6),
    S.shot(fleet, X.dark_water, cam="slam", music=2, calm=True, sfx=[("drops", 0.1, 0.7), ("hit", "end", 1.0), ("gong", "end")], pause=0.9),
    S.shot(arrives, port, cam="slow", music=-4, sfx=[("creak", 0.5)]),
    S.shot(counter_, X.union_office, cam="push", music=-4, sfx=[("rub", 0.4, 0.7)]),
    S.shot(asks, X.union_office, cam="slow", music=-3, sfx=[("creak", 0.6)], pause=0.7),
    S.shot(no, PL.concrete, cam="push", music=-2, hush=0.2, sfx=[("bow", 0.4), ("gong_soft", "end")], out="dark", pause=1.0),
    S.shot(no_name, X.vault, cam="slow", music=0, calm=True, sfx=[("creak", 0.4), ("rub2", 1.2)], over=M.count(40, (0.98, 0.98, 0.98), 420, 230, 0.2, 1.6), pause=0.7),
    S.shot(drink, X.saloon, cam="slow", music=-3, sfx=[("drops", 1.2, 0.8)]),
    S.shot(tattoo, PL.rays, cam="slam", music=2, sfx=[("scrape", 0.4), ("hit", "end", 1.0), ("gong_soft", "end")], out="ink", pause=0.9),
    S.shot(talks, M.cell_room, cam="push", music=1, sfx=[("bow", 0.3), ("gong_soft", "end")], pause=0.7),
    M.close(K, COL, PL.rays, music=4, fg=M.f_bars, sfx=[("door", 0.2, 0.8), ("hit", "end", 1.1), ("gong", "end")], out="bars", pause=1.0),
    S.shot(rich, X.dining, cam="slow", music=-2, sfx=[("rub", 0.5)]),
    S.shot(danger, pier, cam="push", music=-2, sfx=[("creak", 0.4), ("drops", 1.0)], pause=0.6),
    S.shot(nobody_knows, S.water, cam="push", music=1, sfx=[("bow", 0.2), ("gong_soft", "end")], out="lid", pause=0.9),
])
