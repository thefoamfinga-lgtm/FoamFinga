"""Christa Lehmann, Worms, Germany, 1954. Accent: the pink of a chocolate wrapper. Second person = Eva Ruh, who was meant to die and lived (not named in the video).

Sources (checked 12/31/2026): Wikipedia "Christa Lehmann" (14 February 1954, a Sunday; Eva Ruh would not eat hers and put it away; the next day Annie Hamann, a war widow, bit into it, it was bitter, she spat it out, the dog ate the rest, both dead when the doctor
came; the doctor told the police; husband died 27 September 1952, "perforated ulcer", father-in-law on his bicycle 14 October 1953, "heart attack"; both dug up on 19 March 1954, the same poison in both; meant for the mother; life, out after 23 years under a new identity);
PTA in der Apotheke, September 2019, pp. 72-73, diepta.de ("trotz Drängens" she would not eat it; the white spitz died as fast as Annie, that is why the doctor wanted an autopsy; no test for this poison existed in 1954; 23 years, a false identity);
encyclopedia.com, Dictionary of Women Worldwide (a chocolate meant for Eva Ruh, eaten by the daughter and the dog; confessed 23 February 1954; the poison was new). Left out on purpose: the name of the poison and how she did it. Left out because sources disagree: cupboard
or refrigerator (the video says "save it"), when the test was made.
"""
import math

from .. import crime as X, hunt as HU, ink as I, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (1.0, 0.30, 0.56)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="short", hair_v=0.74, tone=0.90, top=0.30, pants=0.14, jaw=0.90, age=0.9, bags=1.2, brow=8, build=0.92, collar=False),
    "annie": dict(hair="long", hair_v=0.12, tone=0.92, top=0.62, pants=0.2, jaw=0.86, age=0.15, bags=0.8, brow=8, build=0.84, collar=False),
    "man": dict(hair="slick", hair_v=0.10, tone=0.84, top=0.26, pants=0.16, jaw=1.04, age=0.4, stubble=True),
    "father": dict(hair="bald", hair_v=0.70, tone=0.84, top=0.40, pants=0.16, jaw=1.0, age=1.0, bags=1.2, mustache=True),
    "doc": dict(hair="slick", hair_v=0.50, tone=0.86, top=0.90, pants=0.30, jaw=0.94, age=0.7, bags=1.0, brow=10),
    "cop": dict(hair="short", hair_v=0.10, tone=0.80, top=0.12, pants=0.10, jaw=1.06, age=0.4),
    "sold": dict(hair="short", hair_v=0.10, tone=0.88, top=0.36, jaw=1.0, age=0.1),
}
K = "lehmann"


def gives(c, t, d):
    HU.figure(c, K, 560, 700, 1.24, q=0.28 * S.ease(t / d), lit=False, legs=False); M.counter(c, 1050); u = S.ease(t / (d * 0.45)); X.praline(c, 540, 1130 + 50 * u, 0.62 + 0.26 * u)


def cupboard(c, t, d):
    shape(c, [(130, 330), (950, 330), (950, 1390), (130, 1390)], g(0.42), 13, smooth=False); shape(c, [(176, 376), (904, 376), (904, 1344), (176, 1344)], g(0.05), 9, smooth=False)
    for y in (690, 1090):
        shape(c, [(176, y), (904, y), (904, y + 30), (176, y + 30)], g(0.50), 7, smooth=False)
    for k in range(4):                                        # cups above, plates below
        x = 270 + k * 180; shape(c, [(x - 56, 690), (x - 66, 580), (x + 66, 580), (x + 56, 690)], g(0.72 - 0.1 * (k % 2)), 7, smooth=False, salt=k); c.arc(x + 74, 632, 26, -1.5, 1.5); c.set_source_rgb(*g(0.62)); c.set_line_width(11); c.stroke()
        c.save(); c.translate(x, 1304); c.scale(1, 0.32); c.arc(0, 0, 80, 0, 7); c.restore(); c.set_source_rgb(*g(0.8)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(7); c.stroke()
    light(c, 540, 960, 480, (1, 0.98, 0.94), 0.75); X.praline(c, 540, 1000, 0.94)
    u = S.ease((t - d * 0.62) / 0.30); w = 408 * u            # the doors close
    if u > 0:
        for sx in (-1, 1):
            shape(c, [(540 + sx * 408, 336), (540 + sx * (408 - w), 336), (540 + sx * (408 - w), 1384), (540 + sx * 408, 1384)], g(0.36), 11, smooth=False, salt=sx); c.arc(540 + sx * (408 - w + 34), 860, 18, 0, 7); c.set_source_rgb(*g(0.9)); c.fill() if u > 0.4 else c.new_path()


def at_home(c, t, d):
    X.photo(c, 540, 560, 0.40, lambda c: (person(c, C["sold"], 0, 90, 1.15, legs=False, look=(0, 0), **S.mood("calm", 0.5)), M.kepi(c, 0, 90, 1.15, 0, False)), 0.02); brush(c, [(420, 430), (470, 400), (520, 420)], 26, g(0.02), taper=0.05)
    person(c, C["annie"], 290, 830, 1.06, legs=False, look=(0.4, -0.5), **S.mood("sick", 0.25)); person(c, C["you"], 790, 850, 1.02, legs=False, look=(-0.7, 0), **S.mood("calm", 0.5)); M.counter(c, 1190); X.xcandle(c, 540, 1290, 0.7, t)


def dancing(c, t, d):
    a = 0.07 * math.sin(t * 3.4); M.notes(c, t, g(0.92), 11, 1050, 330)
    c.save(); c.translate(540, 1300); c.rotate(a); c.translate(-540, -1300); HU.figure(c, K, 735, 800, 1.04, q=0.34 * S.ease(t / d), lit=False); person(c, C["annie"], 335, 820, 1.02, look=(0.5, 0), **S.mood("happy", 0.8)); c.restore()


def box(c, t, d):
    HU.figure(c, K, 540, 660 - 30 * S.ease(t / d), 1.34, q=0.30 + 0.12 * S.ease((t - d * 0.5) / 0.6), lit=False, legs=False); X.choc_box(c, 540, 1250, 1.06, 9)


def bites(c, t, d):
    u = S.ease((t - d * 0.26) / 0.3); person(c, C["annie"], 300, 610, 0.84, look=(0.4, 0.7), **S.mood("sick", 0.3 + 0.7 * u))
    if t > d * 0.28:
        X.praline(c, 560, 1318, 0.36, 1.0)
    X.dog(c, 800 + 420 * (1 - S.ease((t - d * 0.36) / 0.5)), 1125, 1.0, t, S.ease((t - d * 0.52) / 0.3), -1)


def gone(c, t, d):
    a = 1 - 0.96 * S.ease((t - d * 0.28) / (d * 0.40)); X.praline(c, 560, 1318, 0.36, 1.0); c.push_group(); person(c, C["annie"], 300, 610, 0.84, look=(0, 0), **S.mood("dead", 0.5)); X.dog(c, 800, 1125, 1.0, 0.0, 0.0, -1); c.pop_group_to_source(); c.paint_with_alpha(a)


def doctor(c, t, d):
    person(c, C["doc"], 540, 660, 1.16, legs=False, look=(-0.1, 0.95), tilt=0.03, **S.mood("fear", 0.45 * S.ease(t / d))); M.counter(c, 1050); X.dog(c, 420, 1150, 1.10, 0.0, 0.0, -1, True); X.phone(c, 860, 1160, 0.72, 0.45 * S.ease((t - d * 0.55) / 0.3))


def tin(c, t, d):
    M.counter(c, 1180, 0.36); X.bug_tin(c, 540, 900, 1.08, COL if t > d * 0.45 else None)
    for k, x in enumerate((190, 900, 300)):
        q = min(1.0, max(0.0, (t - d * (0.25 + 0.17 * k)) / 0.25)); c.save(); c.translate(x, 500 + (1290 + 30 * k - 500) * q * q); c.scale(1, -0.72 if q >= 1 else 1); S.fly(c, 0, 0, 1.7, 1.2 + k * 2.4 if q >= 1 else 5 * q + k, True); c.restore()


def husband(c, t, d):
    u = S.ease((t - d * 0.10) / (d * 0.5)); shape(c, [(210, 1120), (870, 1114), (980, 1420), (110, 1430)], g(0.0), 12, smooth=False)
    for sx in (-1, 1):
        M.cop(c, C["cop"], 540 + sx * 345, 700, 0.96, "calm", 0.5, M.kepi, look=(-0.7 * sx, 0.9))
        brush(c, [(540 + sx * 210, 1330 - 130 * u), (540 + sx * 250, 1210 - 40 * u), (540 + sx * 268, 1120)], 14, g(0.85), taper=0.05)
    c.save(); c.rectangle(-100, -100, 1300, 1520); c.clip(); S.casket(c, 540, 1330 - 130 * u, 1.30, 0.62); c.restore(); M.lantern(c, 540, 960, 0.9)


def on_bike(c, t, d):
    X.bike_down(c, 560, 1290, 1.15, t); shape(c, [(130, 1500), (180, 1440), (270, 1432), (330, 1480), (300, 1516), (160, 1524)], g(0.30), 9); shape(c, [(290, 1486), (390, 1500), (386, 1520), (290, 1518)], g(0.12), 7)


def same(c, t, d):
    for k, (w, x, y, s) in enumerate((("man", 230, 800, 1.0), ("father", 850, 800, 1.0), ("annie", 540, 900, 1.10))):
        u = S.ease((t - d * (0.12 + 0.20 * k)) / 0.2); person(c, C[w], x, y, s, look=(0, 0), glow=0.95 * u, col=COL, **S.mood("dead" if u > 0.4 else "calm", 0.5))


def leaves(c, t, d):
    PL.bricks(c, v=0.22); shape(c, [(280, 1500), (280, 720), (360, 520), (540, 440), (720, 520), (800, 720), (800, 1500)], g(0.97), 14); light(c, 540, 900, 760, COL, 0.55)
    for sx in (-1, 1):
        shape(c, [(540 + sx * 262, 1500), (540 + sx * 262, 700), (540 + sx * 470, 620), (540 + sx * 470, 1640)], g(0.12), 11, smooth=False, salt=sx)
        for k in range(4):
            brush(c, [(540 + sx * (300 + k * 46), 700 - 18 * k), (540 + sx * (300 + k * 46), 1100), (540 + sx * (300 + k * 46), 1500 + 30 * k)], 9, g(0.40), taper=0.05, salt=k)
    u = S.ease(t / d); s = 0.98 - 0.30 * u; X.back_of(c, K, 540, 900 - 40 * u + 5 * abs(math.sin(t * 6)), s, skirt=0.13); M.suitcase(c, 540 + 200 * s, 900 - 40 * u + 700 * s, 0.72 * s, 0.4)


SPEC, BEATS = S.episode("lehmann", COL, C["you"], [
    S.shot(gives, PL.home, cam="push", music=-2, sfx=[("creak", 0.4)]),
    S.shot(cupboard, PL.concrete, cam="slow", music=1, calm=True, sfx=[("door", "end", 0.8), ("gong_soft", "end")], out="shut", pause=0.8),
    S.shot(at_home, X.dining, cam="slow", music=-4),
    S.shot(dancing, X.saloon, cam="dutch", music=-3),
    S.shot(box, X.kitchen, cam="push", music=-1, sfx=[("rub", 0.6)]),
    S.shot(bites, PL.hallway, cam="slow", music=0, sfx=[("groan", 1.4)]),
    S.shot(gone, PL.hallway, cam="slam", music=3, sfx=[("hit", "end", 1.1), ("gong", "end")], out="dark", pause=1.0),
    S.shot(doctor, PL.office, cam="slow", music=-3, sfx=[("creak", 0.5)]),
    S.shot(tin, X.shed, cam="push", music=-1, calm=True, sfx=[("rub2", 0.6)]),
    S.shot(husband, PL.graves, cam="up", music=1, sfx=[("scrape", 0.5), ("creak", 1.4)], out="bury", pause=0.6),
    S.shot(on_bike, M.lane, cam="slow", music=-1, calm=True, sfx=[("creak", 0.4), ("creak", 1.6)]),
    S.shot(same, PL.ward, cam="slam", music=3, sfx=[("bow", 0.2), ("hit", "end", 1.0)], pause=0.9),
    M.close(K, COL, PL.rays, music=4, sfx=[("hit", "end", 1.1), ("gong", "end")], out="eye", pause=1.0),
    S.shot(leaves, PL.concrete, cam="slow", music=0, sfx=[("slam", 0.2, 0.4), ("gong_soft", "end")], out="lid", pause=0.9),
])
