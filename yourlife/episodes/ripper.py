"""Jack the Ripper, London, 1888. Accent: red.  Second person = Catherine Eddowes's last night (she is not named in the video).

Sources (checked 12/29/2026): Wikipedia "Catherine Eddowes" (arrested drunk 8:30 pm on 29 September, let go 1:00 am; PC Watkins crossed Mitre Square at 1:30 and saw nothing, found her
at 1:44; the night watchman next door, George Morris, heard nothing; a bloodstained piece of her apron in a doorway in Goulston Street at 2:55, not there at 2:20); Wikipedia "Jack the Ripper"
and "Elizabeth Stride" (found about 1:00 am the same night, throat cut); casebook.org ("From hell" letter, 16 October, to George Lusk, with half a human kidney; "tother piece I fried and ate";
whether it was hers is disputed; more than 2,000 people interviewed, 80 detained; last of the five on 9 November; never identified).
"""
import math

from .. import hunt as HU, ink as I, murder as M, places as PL, stock as S
from ..ink import light, person

RED = (0.95, 0.10, 0.06)
ACCENT, LEAD = RED, 0.12
C = {
    "you": dict(hair="long", hair_v=0.10, tone=0.86, top=0.34, jaw=0.90, age=0.5, bags=1.1, brow=8, build=0.86, collar=False),
    "cop": dict(hair="short", hair_v=0.08, tone=0.80, top=0.09, pants=0.07, jaw=1.06, age=0.4, mustache=True),
    "man": dict(hair="slick", hair_v=0.14, tone=0.78, top=0.26, jaw=0.96, age=0.5, stubble=True),
    "watch": dict(hair="bald", hair_v=0.7, tone=0.82, top=0.22, jaw=0.96, age=1.0, bags=1.2, mustache=True),
    "girl": dict(hair="long", hair_v=0.2, tone=0.88, top=0.5, jaw=0.86, age=0.2, brow=7, build=0.82),
}
K = "ripper"


def yard(c, t, d):
    light(c, 540, 1750, 900, RED, 0.75 * S.ease(t / d))
    person(c, C["man"], 540, 800, 1.4, look=(0, 0.95), tilt=0.06, **S.mood("fear", S.ease(t / d)))
    M.lantern(c, 800, 1360, 1.0)


def away(c, t, d):
    u = S.ease(t / d)
    M.shade(c, K, 540 + 10 * u, 990 - 40 * u, 0.62 - 0.20 * u, RED, back=True)
    S.mist(c, t, 1050, 1500, 0.6, 24, a=0.32)


def among(c, t, d):
    ppl = [(C["man"], 190, 740, 1.05), (C["girl"], 900, 760, 1.05)]
    for w, x, y, s in ppl:
        person(c, w, x, y, s, look=(0.7 if x < 500 else -0.7, 0), **S.mood("calm", 0.4))
    HU.figure(c, K, 545, 770, 1.12, q=0.55 * S.ease((t - d * 0.45) / 0.5), glow=0.5 * S.ease((t - d * 0.4) / 0.4), col=RED, lit=t > d * 0.42)
    M.cop(c, C["cop"], 180, 1130, 1.35, "calm", 0.5, look=(-0.8, 0)); M.cop(c, C["cop"], 910, 1150, 1.35, "calm", 0.5, look=(0.8, 0))


def blank(c, t, d):
    u = S.ease((t - d * 0.72) / 0.18)
    M.shade(c, K, 540, 1420, 2.5, RED, eyes=1 - u, v=0.0)


def poor(c, t, d):
    for w, x, y, s in ((C["man"], 180, 730, 0.92), (C["girl"], 900, 740, 0.92), (C["you"], 540, 860, 1.2)):
        person(c, w, x, y, s, look=(0, 0.3), **S.mood("sick", 0.6))


def stranger(c, t, d):
    """You and a man in a top hat. Nothing wrong with him, yet."""
    HU.figure(c, K, 740, 830, 1.08, q=0.10 * S.ease(t / d), lit=False)
    person(c, C["you"], 330, 920, 1.02, look=(0.7, -0.1), **S.mood("calm", 0.5))


def seen(c, t, d):
    HU.figure(c, K, 650, 930, 0.52, q=0, lit=False)
    person(c, C["you"], 470, 980, 0.50, look=(0.7, 0), **S.mood("calm", 0.4))
    S.mist(c, t, 1150, 1500, 0.5, 14, a=0.22)


def f_passers(c, t, d):
    for x, y, s in ((130, 1420, 1.6), (960, 1380, 1.7)):
        S.dark_head(c, x + 40 * t, y, s, 0.05, False)


def walk_off(c, t, d):
    u = t / d
    for k, (w, x) in enumerate(((C["man"], 330), (C["watch"], 560), (C["cop"], 780))):
        person(c, w, x, 860 + 6 * abs(math.sin(t * 6 + k)) - 40 * u, 0.86 - 0.12 * u, "back")


def follow(c, t, d):
    M.shade(c, K, 660, 760, 1.05 + 0.12 * S.ease(t / d), RED, eyes=S.ease((t - d * 0.3) / 0.4))
    person(c, C["girl"], 380, 900, 1.15, look=(0, 0), **S.mood("calm", 0.5))


def five(c, t, d):
    for k, (x, y, s) in enumerate(((200, 860, 0.76), (880, 860, 0.76), (540, 840, 0.80), (330, 1060, 0.98), (760, 1060, 0.98))):
        q = S.ease((t - d * (0.12 + 0.13 * k)) / 0.3)
        person(c, C["girl"] if k % 2 else C["you"], x, y, s, look=(0, 0), glow=0.8 * q, col=RED, **S.mood("dead" if q > 0.5 else "calm", 1))
    light(c, 540, 1600, 900, RED, 0.5 * S.ease(t / d))


def box(c, t, d):
    if t < d * 0.42:
        M.counter(c, 1200); M.parcel(c, 540, 1090, 1.35, S.ease((t - 0.25) / 0.35), RED)
    else:
        M.paper(c, ["From hell."], t - d * 0.60, size=104, rate=9, w=820, h=560, ink=RED, y=800)


def sheets(c, t, d):
    for k, x in enumerate((320, 760)):
        if t > d * 0.30 + 0.35 * k:
            S.sheeted(c, x, 1200, 1.35, 0.85)


def corner(c, t, d):
    """He comes by, and he goes. The corner stays."""
    u = t / d
    M.cop(c, C["cop"], 980 - 760 * u, 960 + 6 * abs(math.sin(t * 6)), 0.92, "calm", 0.5, lamp=True, look=(-0.7, 0))


def after_him(c, t, d):
    person(c, C["you"], 330, 930, 0.98, look=(0, 0) if t < d * 0.6 else (0.8, 0), **S.mood("calm" if t < d * 0.6 else "fear", S.ease((t - d * 0.6) / 0.5)))
    M.shade(c, K, 800, 940, 0.50, RED, eyes=S.ease((t - d * 0.62) / 0.35))


SPEC, BEATS = S.episode("ripper", RED, C["you"], [
    S.shot(corner, M.square, cam="slow", over=S.words("EVERY 14 MINUTES", 210, 380), music=-3, sfx=[("creak", 0.4)]),
    S.shot(after_him, M.square, cam="push", music=0, sfx=[("bow", "end")], pause=0.6),
    S.shot(poor, M.lane, cam="push", over=lambda c, t: S.rain(c, t), music=-3, sfx=[("drops", 0.0)]),
    S.shot(lambda c, t, d: M.bed(c), S.hutroom, cam="slow", over=S.words("4 PENNIES", 200, 420, t0=0.8), music=-3, calm=True),
    S.one(C["you"], facing="back", bg=M.lane, y=980, s=0.98, cam="slow", music=-1, sfx=[("creak", 0.0)], out="shut"),
    S.shot(sheets, PL.alley, cam="down", music=0, calm=True, sfx=[("bow", 1.4)], pause=0.5),
    S.shot(stranger, M.lane, cam="push", music=-2),
    S.shot(lambda c, t, d: M.cop(c, C["cop"], 420, 1010, 1.05, "calm", 0.5, lamp=True, look=(0.7, 0)), M.square, cam="right", over=S.words("1:30", 230, 380), music=-3),
    S.shot(seen, M.square, fg=f_passers, cam="slow", over=S.words("1:35", 230, 380), pulse=58, music=0),
    S.shot(walk_off, M.lane, cam="slow", music=-3, sfx=[("creak", 0.5)], out="dark", pause=0.5),
    S.shot(lambda c, t, d: (light(c, 540, 1750, 1100, RED, 0.9 * S.ease((t - d * 0.35) / 0.5)), M.cop(c, C["cop"], 540, 1330, 2.2, "scream", S.ease((t - d * 0.40) / 0.5), look=(0, 0.9), legs=False)),
           M.square, over=lambda c, t: S.words("1:44", 230, 380, RED)(c, t) if t < 1.6 else None, cam="slam", sfx=[("hit", "end", 1.2), ("gong", "end")], pulse=66, music=4, pause=1.0),
    S.one(C["watch"], "calm", PL.home, x=420, y=800, s=1.25, cam="slow", music=-3, sfx=[("creak", 0.5)], lurk=dict(who=K, x=812, y=548, s=0.40, clip=[(725, 420), (895, 420), (895, 690), (725, 690)], v=0.9), pause=0.5),
    M.killer(K, RED, M.lane, y=800, s=1.25, q=(0.0, 0.45), cam="push", music=2, sfx=[("bow", 0.8)]),
    S.shot(follow, PL.alley, cam="push", music=1, sfx=[("rub2", 0.0)], out="ink", pause=0.5),
    S.shot(five, M.lane, cam="pull", music=3, swell=0.6, over=S.words("5", 340, 430, RED, t0=0.9), sfx=[("gong_soft", 1.0)]),
    M.table_with(lambda c, t, d: M.parcel(c, 540, 1090, 1.25), cam="push", music=-4, sfx=[("creak", 0.3)], out="bars"),
    S.shot(box, PL.home, cam="slow", sfx=[("bow", 0.2), ("scrape", 2.4)], music=3, calm=True, pause=0.6),
    S.one(C["man"], "fear", PL.home, y=760, s=1.3, legs=False, arms="hold", look=(0, 0.8), extra=lambda c, t, d: M.paper(c, [], x=540, y=1240, w=330, h=360), cam="slow", music=-1),
    S.crowd({k: C[k] for k in ("man", "girl", "watch")}, "stare", M.lane, cam="push", over=M.count(2000, (0.98, 0.98, 0.98)), music=1, pulse=70),
    S.shot(away, M.lane, cam="slow", music=-3, sfx=[("groan", 0.6)], out="burn", pause=0.6),
    M.close(K, RED, q=(0.0, 1.05), music=3, sfx=[("gong_soft", "end")], out="bury", pause=1.0),
])
