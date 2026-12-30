"""Eugen Weidmann, Paris and La Celle-Saint-Cloud, France, 1937. Accent: cold flash blue. Second person = the dancer Jean de Koven (not named in the video).

Sources (checked 12/30/2026): Wikipedia "Eugen Weidmann" (de Koven, 22, dancer from New York, with her aunt Ida Sackheim; "I have just met a charming German of keen intelligence", she will visit him tomorrow at his villa; she took photos
of him with her new camera; letter asking the aunt for $500; the chauffeur Couffy hired for a trip to the Riviera, the nurse Janine Keller lured with a job offer, the producer LeBlond, Fritz Frommer, the estate agent Lesobre; the business card left
in Lesobre's office; two unarmed policemen waiting at his house overpowered him; the camera found beside her body with photos of her killer; hers was the only murder he said he regretted; executed 17 June 1939 at Versailles, the last public
execution in France); Wikipedia "Jean de Koven" (disappeared 23 July 1937, found 8 December 1937 under the front porch of the villa, first of six victims); Gizmodo, Cheryl Eddy, 19 November 2015 (the camera "produced photos that helped
ID her killer", last public guillotining); actu-juridique.fr, "L'affaire Weidmann" (buried under the front steps, six victims, confessed to all, trial at Versailles, last public execution). Left out because sources disagree: the name he gave her, how
the police found the house first. The two policemen were hurt; the video does not show it.
"""
import math

from .. import crime as X, hunt as HU, ink as I, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (0.16, 0.80, 1.0)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="long", hair_v=0.08, tone=0.92, top=0.66, jaw=0.84, age=0.0, bags=0.5, brow=8, build=0.80, collar=False),
    "aunt": dict(hair="long", hair_v=0.52, tone=0.86, top=0.20, jaw=0.94, age=0.8, bags=1.1, brow=9, build=0.92),
    "driver": dict(hair="short", hair_v=0.10, tone=0.80, top=0.12, pants=0.10, jaw=1.04, age=0.5, mustache=True),
    "nurse": dict(hair="long", hair_v=0.30, tone=0.90, top=0.92, pants=0.80, jaw=0.88, age=0.4, brow=8, build=0.86),
    "agent": dict(hair="slick", hair_v=0.10, tone=0.84, top=0.34, pants=0.20, jaw=0.98, age=0.5, bags=1.0),
    "young": dict(hair="short", hair_v=0.16, tone=0.88, top=0.50, pants=0.24, jaw=0.94, age=0.1),
    "fritz": dict(hair="short", hair_v=0.34, tone=0.86, top=0.28, pants=0.20, jaw=0.92, age=0.2),
    "cop": dict(hair="short", hair_v=0.08, tone=0.80, top=0.10, pants=0.08, jaw=1.04, age=0.4, mustache=True),
}
K = "weidmann"


def through_lens(c, t, d):
    HU.figure(c, K, 540, 790, 0.98, q=0.26 * S.ease(t / (d * 0.5)), lit=False)


def snaps(c, t, d):
    person(c, C["you"], 540, 760, 1.20, arms="hold", look=(0.2 * math.sin(t * 2), 0.1), **S.mood("happy", 0.7)); X.camera(c, 540, 1190, 0.66)
    for sx in (-1, 1):                                        # her fingers around it
        for k in range(4):
            I.limb(c, [(540 + sx * 196, 1130 + k * 34), (540 + sx * 166, 1126 + k * 34), (540 + sx * 138, 1132 + k * 34)], 30, 24, g(0.90 if sx < 0 else 0.62), k + sx, 5) if not I.HIDE[0] else None


def tourists(c, t, d):
    person(c, C["aunt"], 215, 900, 0.98, look=(0.6, -0.1), **S.mood("calm", 0.5)); person(c, C["you"], 510, 880, 1.02, look=(0.7 * math.sin(t * 1.1), -0.4), **S.mood("happy", 0.6)); M.suitcase(c, 760, 1640, 1.05, 0.5)


def arrives(c, t, d):
    M.shade(c, K, 540, 905, 0.21, COL, eyes=0.0); X.walks_away(C["you"], 0.86, 0.60, 540, 1010, carry=lambda c, x, y, s, v: (brush(c, [(x + 8 * s, y - 230 * s), (x - 60 * s, y - 330 * s), (x - 120 * s, y - 640 * s)], 9 * s, g(0.75), taper=0.02), X.camera(c, x + 4 * s, y - 170 * s, 0.34 * s, tilt=0.06)))(c, t, d)


def ransom(c, t, d):
    X.reads(C["aunt"], lambda c, t, d: M.paper(c, ["$500"], t, x=540, y=1255, w=560, h=300, size=150, tilt=-0.02, rate=5), "fear", s=1.22, y=690)(c, t, d)


def missing(c, t, d):
    for k, (w, x) in enumerate((("driver", 215), ("nurse", 540), ("agent", 865))):
        u = S.ease((t - d * (0.40 + 0.17 * k)) / 0.30); c.push_group()
        person(c, C[w], x, 850 + 20 * (k == 1), 0.96, look=(0, 0), **S.mood("calm", 0.5))
        if w == "driver" and not I.HIDE[0]:
            M.kepi(c, x, 850, 0.96)
        if u <= 0:
            c.pop_group_to_source(); c.paint()
        else:
            p = c.pop_group(); c.set_source(p); c.paint_with_alpha(1 - u); c.set_source_rgba(0.012, 0.012, 0.015, u); c.mask(p)


def promises(c, t, d):
    X.black_car(c, 545, 1190, 0.74, -1); HU.figure(c, K, 850, 800, 1.04, q=0.24 * S.ease(t / d), lit=False); person(c, C["nurse"], 215, 860, 1.00, look=(0.8, -0.1), **S.mood("happy", 0.5))


def left_card(c, t, d):
    M.counter(c, 1090); X.envelope(c, 250, 1290, 0.9, 0.7, 1); X.envelope(c, 850, 1230, 0.8, 0.6, 2); u = S.ease((t - d * 0.30) / 0.5); y, s = 1190 - 380 * u, 0.92 + 0.22 * u; X.card(c, 540, y, s, (), -0.05); X._name(c, 540 - 235 * s, y + 6 * s, s, 0.0, 1.0, w=13); brush(c, [(540 - 120 * s, y + 90 * s), (540, y + 86 * s), (540 + 120 * s, y + 78 * s)], 9, g(0.45), taper=0.05)


def caught(c, t, d):
    u = S.ease((t - d * 0.45) / 0.35); HU.figure(c, K, 540, 850, 1.02, q=0.0, lit=False)
    for q, x in enumerate((-1, 1)):
        M.cop(c, C["cop"], 540 + x * (440 - 185 * u), 820, 1.10, "calm", 0.5, M.kepi, look=(-0.8 * x, 0.1))
    for x in (-1, 1):
        if u > 0.6 and not I.HIDE[0]:
            I.limb(c, [(540 + x * 300, 1010), (540 + x * 230, 1130), (540 + x * 150, 1090)], 84, 56, g(0.10), 4 + x, 8); c.save(); c.translate(540 + x * 150, 1090); c.rotate(x * 1.6); I.hand(c, 0, 0, 0, 0.8, 1.05, x, 0.1, 7 + x); c.restore()


def digs(c, t, d):
    a = 0.24 * math.sin(t * 2.6)
    shape(c, [(330, 1190), (760, 1180), (840, 1400), (260, 1420)], g(0.0), 12); M.lantern(c, 840, 1130, 1.2); M.cop(c, C["cop"], 260, 760, 1.05, "calm", 0.5, M.kepi, look=(0.6, 0.9)); X.shovel(c, 520, 1010, 0.95, 0.35 + a)


def in_earth(c, t, d):
    X.camera(c, 540, 850, 1.22, col=COL if t > d * 0.55 else None, tilt=-0.22)
    for k in range(26):                                       # still half buried
        x, y = 200 + (k * 137) % 700, 1080 + (k * 71) % 150 - 60 * math.sin(k); q = 34 + (k * 13) % 40; shape(c, [(x + math.cos(a) * q, y + math.sin(a) * q * 0.7) for a in (0, 1.2, 2.4, 3.6, 5.0)], g(0.07 + 0.03 * (k % 5)), 5, smooth=False, salt=k)


def the_print(c, t, d):
    u = S.ease((t - d * 0.12) / (d * 0.5))
    def him(c):
        HU.man(c, K, 0, 130, 0.98, q=0.15 + 0.85 * S.ease((t - d * 0.55) / 0.3), glow=u, col=COL, lit=True, legs=False); c.set_source_rgba(0.9, 0.9, 0.92, 1 - u); c.paint()
    X.photo(c, 540, 830, 1.08, him, -0.04, v=0.12, col=COL)


def six(c, t, d):
    for k, (w, x, y, s) in enumerate((("driver", 180, 760, 0.62), ("nurse", 420, 750, 0.62), ("young", 660, 750, 0.62), ("fritz", 900, 760, 0.62), ("agent", 210, 1010, 0.74))):
        c.push_group(); person(c, C[w], x, y, s, look=(0, 0), **S.mood("calm", 0.4)); p = c.pop_group(); u = S.ease((t - d * 0.10 - 0.12 * k) / 0.2); c.set_source(p); c.paint_with_alpha(1 - u); c.set_source_rgba(0.012, 0.012, 0.015, u); c.mask(p)
    person(c, C["you"], 610, 1010, 0.92, look=(0, 0), glow=0.9 * S.ease((t - d * 0.5) / 0.4), col=COL, **S.mood("dead", 0.5))


def in_public(c, t, d):
    M.shade(c, K, 540, 660, 0.72, COL, eyes=1.0)
    if not I.HIDE[0]:
        for q in range(4):
            s = 0.62 + 0.14 * q
            for k in range(7 - q):
                x = (k + 0.5 * (q % 2)) * 1080 / (6 - q) + 10 * math.sin(k * 3 + q); y = 1000 + q * 165 + 4 * math.sin(t * 1.7 + k)
                c.save(); c.translate(x, y); c.scale(s, s); c.set_source_surface(S.sprite((C["aunt"], C["agent"], C["driver"], C["nurse"], C["young"])[(k * 3 + q) % 5], "back", COL), -210, -300); c.paint(); c.restore()


SPEC, BEATS = S.episode("weidmann", COL, C["you"], [
    S.shot(through_lens, X.villa, cam="slow", music=-1, over=lambda c, t: X.viewfinder(c, t, 3.4), sfx=[("creak", 0.4), ("gong_soft", "end")], pause=0.6),
    S.shot(snaps, S.street, cam="push", music=-3),
    S.shot(tourists, X.paris, cam="slow", music=-4),
    S.shot(lambda c, t, d: M.paper(c, ["I have just met", "a charming", "German ..."], t, size=74, rate=11, h=700), PL.rays, cam="slow", music=-3, calm=True, pitch=14, sfx=[("scrape", 0.3)]),
    S.shot(arrives, X.villa, cam="push", music=0, sfx=[("creak", 0.4), ("gong_soft", "end")], out="shut", pause=0.8),
    S.shot(ransom, X.dining, cam="slow", music=-2),
    S.shot(missing, S.alleyway, cam="pull", music=0, sfx=[("drag", 1.4)]),
    S.shot(promises, X.woods, cam="slow", music=-2, sfx=[("engine", 0.2)]),
    S.shot(left_card, PL.office, cam="push", music=0, calm=True, sfx=[("gong_soft", "end")]),
    S.shot(caught, PL.hallway, cam="crash", music=2, sfx=[("door", 1.3)], out="dark", pause=0.6),
    S.shot(digs, X.steps, cam="slow", music=0, sfx=[("scrape", 0.2), ("scrape", 1.4)], out="bury", pause=0.6),
    S.shot(in_earth, lambda c: X.earth(c), cam="push", music=1, calm=True, sfx=[("rub", 0.4)], out="bloom", at=(540, 860), pause=0.7),
    S.shot(the_print, PL.concrete, cam="slam", music=4, sfx=[("hit", "end", 1.1), ("gong", "end")], pause=1.0),
    S.shot(six, PL.graves, cam="pull", music=0, sfx=[("rub2", 0.3)], pause=0.7),
    S.shot(in_public, M.square, cam="push", music=2, sfx=[("bow", 0.3), ("gong", "end")], out="lid", pause=0.9),
])
