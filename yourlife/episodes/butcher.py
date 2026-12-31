"""The Cleveland torso murders (the Mad Butcher of Kingsbury Run), Ohio, 1936. Accent: the red of fairground lights. Never caught: the face is made up. Second person = somebody who lives in a hut by the tracks.

Sources (checked 12/31/2026): CBS News, 22 August 2024 (the plaster head and pictures of the tattoos at the Great Lakes Exposition of 1936, more than 100,000 people saw them, nobody knew him; six tattoos, "Helen" and "Paul"; at least 12 people 1935 to 1938, ten without a name; the DNA
work); DNA Doe Project, Kingsbury Run John Doe #4 (found 5 June 1936 by the tracks, 20 to 23 years old, the list of the tattoos; still "undergoing testing" on 20 October 2025); Encyclopedia of Cleveland History, Case Western Reserve University (12 bodies, most of them people from
the shantytowns, Ness had these burned to the ground, "which ended the torso murders"; the murderer was never discovered; postcards to Ness); Mental Floss, 29 September 2020 (the fourth in under a year, plaster cast and tattoo drawing at the fair, the shantytown burned two days after the last find in
August 1938, Ness suspected a doctor and for years got postcards from him); Wikipedia "Cleveland Torso Murderer" (death mask shown at the fair; he wanted possible victims out of the area). Left out: the names of the suspects, the state of the bodies, everything about the one man who was arrested
and died in jail (he was cleared later).
"""
import math

from .. import crime as X, hunt as HU, ink as I, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (0.98, 0.16, 0.10)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="short", hair_v=0.20, tone=0.80, top=0.30, pants=0.16, jaw=1.0, age=0.6, bags=1.3, stubble=True, build=0.96),
    "m1": dict(hair="bald", hair_v=0.40, tone=0.80, top=0.24, pants=0.14, jaw=1.02, age=0.8, bags=1.2, stubble=True),
    "w1": dict(hair="long", hair_v=0.12, tone=0.88, top=0.46, pants=0.2, jaw=0.90, age=0.4, bags=1.0, brow=8, build=0.88, collar=False),
    "w2": dict(hair="long", hair_v=0.44, tone=0.66, top=0.30, pants=0.2, jaw=0.94, age=0.5, bags=1.0, brow=8, build=0.88, collar=False),
    "m2": dict(hair="slick", hair_v=0.10, tone=0.86, top=0.52, pants=0.18, jaw=1.06, age=0.3),
    "m3": dict(hair="short", hair_v=0.10, tone=0.62, top=0.40, pants=0.14, jaw=0.96, age=0.4, mustache=True),
    "ness": dict(hair="slick", hair_v=0.14, tone=0.88, top=0.32, pants=0.16, jaw=0.98, age=0.2, bags=0.8, brow=11, collar=False),
    "art": dict(hair="bald", hair_v=0.60, tone=0.84, top=0.86, pants=0.20, jaw=0.96, age=0.9, bags=1.1, brow=9),
    "cop": dict(hair="short", hair_v=0.10, tone=0.80, top=0.10, pants=0.08, jaw=1.06, age=0.4),
}
K = "butcher"


def on_show(c, t, d):
    X.plaster(c, 540, 800, 1.30, None)


def stared_at(c, t, d):
    pass


def alone(c, t, d):
    person(c, C["you"], 540, 880, 0.98, look=(0.5 * math.sin(t * 1.1), 0.1), **S.mood("sick", 0.35))


def by_tracks(c, t, d):
    for sx in (-1, 1):
        M.cop(c, C["cop"], 540 + sx * 330, 720, 0.98, "calm", 0.6, M.kepi, look=(-0.6 * sx, 0.95))
    c.save(); c.translate(540, 1270); shape(c, [(-300, 40), (-280, -50), (-190, -96), (-60, -80), (80, -104), (210, -76), (290, -20), (310, 44), (0, 74)], g(0.90), 10)
    for k in range(7):
        brush(c, [(-240 + k * 78, -52 - 14 * (k % 2)), (-250 + k * 82, 0), (-262 + k * 86, 46)], 7, g(0.42), salt=k)
    c.restore(); M.lantern(c, 540, 1060, 0.9)


def drawing(c, t, d):
    X.tattoos(c, t, d * 0.9, 540, 810, 0.92)


def casting(c, t, d):
    a = 0.05 * math.sin(t * 2.2); person(c, C["art"], 540, 610, 1.14, legs=False, arms="hold", look=(0, 0.95), **S.mood("calm", 0.6)); M.counter(c, 1170); c.save(); c.translate(540, 1000); c.rotate(a); X.plaster(c, 0, 0, 0.72, None, False); c.restore()


def pins(c, t, d):
    X.city_map(c, t, d, 9, COL, 540, 800)


def ness(c, t, d):
    x, y, s = 540, 800, 1.24; person(c, C["ness"], x, y, s, legs=False, look=(0, 0), **S.mood("calm", 0.6)); X.suit(c, x, y, s, 0.28) if not I.HIDE[0] else None; X.fedora(c, x, y, s) if not I.HIDE[0] else None
    M.counter(c, 1210); fl = max(0.0, 1 - abs(t - d * 0.46) / 0.12) + max(0.0, 1 - abs(t - d * 0.78) / 0.12)
    for k, q in enumerate((210, 860)):
        person(c, C[("m2", "m3")[k]], q, 1440, 1.0, "back", legs=False); z = q + (150 if k == 0 else -150); brush(c, [(z, 1440), (z + 2, 1300), (z, 1170)], 20, g(0.5), taper=0.05); [(c.arc(z, 1130, q, 0, 7), c.set_source_rgb(*g(v)), c.fill_preserve(), c.set_source_rgb(*I.INK), c.set_line_width(7), c.stroke()) for q, v in ((66, 0.72), (46, 0.9), (20, 1.0))]
    if fl > 0:
        light(c, 540, 1100, 1500, (1, 1, 1), 0.9 * min(1, fl))


def nameless(c, t, d):
    X.files(c, [C[q] for q in ("m2", "w1", "m1", "w2", "m3", "you")], t, d, 12, (0, 1), COL, 800)


def burns(c, t, d):
    u = S.ease((t - d * 0.38) / (d * 0.3))
    if u > 0:
        for k, (x, y, w, h) in enumerate(((130, 1090, 340, 560), (330, 985, 200, 330), (800, 985, 200, 340), (985, 1100, 360, 600))):
            S.fire(c, x, y, w, h * u, t + k, COL, 8, k + 1)
    person(c, C["you"], 560, 960, 1.0, "back")


def slips_away(c, t, d):
    u = S.ease(t / d); s = 0.92 - 0.24 * u; X.back_of(c, K, 560, 800 + 30 * u, s); S.mist(c, t, 900, 1500, 0.62, 26, 4, 0.20 + 0.26 * u)


def cards(c, t, d):
    M.counter(c, 1020, 0.34)
    for k, (x, y, a, f) in enumerate(((330, 560, -0.16, True), (730, 690, 0.12, False), (380, 850, 0.08, False), (690, 1010, -0.10, True))):
        u = S.ease((t - d * (0.30 + 0.15 * k)) / 0.24)
        if u > 0:
            c.save(); c.translate(0, -700 * (1 - u)); X.postcard(c, x, y, 0.72, (), a, f, COL); c.translate(x, y); c.rotate(a)
            for m in range(0 if f else 4):                    # writing nobody can read
                p = [(-245 + q * 11, -110 + m * 62 + 11 * math.sin(q * 1.5 + m * 2)) for q in range(26 - 6 * (m == 3))]; c.move_to(*p[0]); [c.line_to(*z) for z in p[1:]]; c.set_source_rgb(*g(0.10)); c.set_line_width(7); c.stroke()
            c.restore()


def no_name(c, t, d):
    X.helix(c, 850, 900, 0.86, t, COL); X.helix(c, 230, 900, 0.86, t + 2, COL); X.plaster(c, 540, 820, 1.12, COL, False)


CROWD = {k: C[k] for k in ("m1", "w1", "m2", "w2", "m3", "you")}
SPEC, BEATS = S.episode("butcher", COL, C["you"], [
    S.shot(on_show, X.fair, cam="push", music=-2, sfx=[("creak", 0.4)]),
    {**S.crowd(CROWD, "stare", PL.rays, y0=560, rows=5, dy=190), **dict(cam="slam", music=2, sfx=[("rub2", 0.2), ("hit", "end", 1.0), ("gong", "end")], over=M.count(100000, (0.98, 0.98, 0.98), 420, 230, 0.2, 1.2), pause=0.9)},
    S.shot(alone, X.shanty, cam="slow", music=-4, sfx=[("engine", 0.3)]),
    S.shot(by_tracks, X.tracks, cam="push", music=1, sfx=[("gong_soft", "end")], out="dark", pause=0.7),
    S.shot(drawing, PL.concrete, cam="slow", music=-2, calm=True, pitch=13, sfx=[("scrape", 0.3)]),
    S.shot(casting, X.shed, cam="slow", music=-3, sfx=[("rub", 0.8)]),
    S.shot(pins, X.court, cam="slam", music=2, calm=True, sfx=[("creak", 0.5), ("hit", "end", 1.0)], pause=0.8),
    S.shot(ness, PL.office, cam="slow", music=-3, sfx=[("slam", 1.4, 0.2)]),
    S.shot(nameless, PL.concrete, cam="slam", music=3, calm=True, sfx=[("hit", "end", 1.1), ("gong", "end")], out="shut", pause=1.0),
    S.shot(burns, lambda c: X.shanty(c, False), cam="pull", music=2, sfx=[("thunder", 1.2, 0.7)], out="burn", pause=0.6),
    S.shot(slips_away, X.tracks, cam="slow", music=0, sfx=[("rub2", 0.4), ("gong_soft", "end")], pause=0.8),
    S.shot(cards, PL.office, cam="slow", music=-1, calm=True, sfx=[("creak", 0.9)]),
    S.shot(no_name, PL.rays, cam="push", music=1, calm=True, sfx=[("bow", 0.3), ("gong_soft", "end")], out="lid", pause=0.9),
])
