"""Doctor Thomas Neill Cream, London, 1891-92. Accent: magenta. Second person = Lou Harvey (not named in the video).

Sources (checked 12/29/2026): crimelibrary.org "Dr. Thomas Neill Cream" (wine at the Northumberland, two capsules on the Embankment, thrown away when he looked away, meeting at eleven that he never came to; the blackmail
letters); vauxhallhistory.org (top hat; pills "for rashes or spots"; John Haynes; two names nobody had linked to the poisonings; Harvey alive); Wikipedia (5+ victims, hanged 15 November 1892; tour for the New York
policeman); Papers Past NZTR19071019 (Clover's certificate: delirium tremens; no inquest); The Spectator, 23 July 1892 (Harvey only pretended to swallow them; strychnine). Clover's grave was opened in May 1892.
"""
import math
import random

from .. import crime as X, hunt as HU, ink as I, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (1.0, 0.26, 0.76)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="long", hair_v=0.12, tone=0.84, top=0.34, jaw=0.88, age=0.2, bags=1.1, brow=8, build=0.84, collar=False),
    "mat": dict(hair="long", hair_v=0.34, tone=0.88, top=0.52, jaw=0.86, age=0.2, bags=1.0, brow=7, build=0.82, collar=False),
    "third": dict(hair="slick", hair_v=0.10, tone=0.86, top=0.22, jaw=0.88, age=0.3, bags=1.0, brow=7, build=0.84, collar=False),
    "doc": dict(hair="bald", hair_v=0.6, tone=0.82, top=0.12, jaw=1.0, age=0.8, mustache=True),
    "ny": dict(hair="short", hair_v=0.12, tone=0.80, top=0.26, jaw=1.08, age=0.4, mustache=True),
    "cop": dict(hair="short", hair_v=0.08, tone=0.80, top=0.10, pants=0.07, jaw=1.06, age=0.4, mustache=True),
}
K = "cream"


def alive(c, t, d):
    person(c, C["you"], 540, 860, 1.25, look=(0, 0), **S.mood("fear", 0.3 + 0.4 * S.ease(t / d))); S.mist(c, t, 1200, 1650, 0.5, 16, a=0.25)


def wine(c, t, d):
    X.with_him(K, C["you"], table=1230)(c, t, d); M.glass(c, 330, 1200, 0.62, 0.6, (0.6, 0.6, 0.6)); M.glass(c, 740, 1190, 0.62, 0.6, (0.6, 0.6, 0.6))


def leans(c, t, d):
    HU.figure(c, K, 540, 860 + 60 * S.ease(t / d), 1.45 + 0.12 * S.ease(t / d), q=0.16, lit=False, legs=False)


def watching(c, t, d):
    HU.figure(c, K, 540, 1080, 1.95, q=0.10 + 0.25 * S.ease(t / d), lit=False, legs=False, tilt=0.03)


def waits(c, t, d):
    person(c, C["you"], 380, 930, 0.86, look=(0.8 * math.sin(t * 1.6), 0), **S.mood("calm", 0.5)); M.lamp_post(c, 820, 1420, 1.0)


def believes(c, t, d):
    u = S.ease((t - d * 0.4) / 0.4)
    HU.figure(c, K, 540, 860, 1.30, q=0.75 * u, glow=0.7 * u, col=COL, lit=t > d * 0.42)


def swallowed(c, t, d):
    for k, (w, x, y, s) in enumerate(((C["mat"], 240, 790, 1.0), (C["third"], 840, 790, 1.0), (C["mat"], 540, 900, 1.12))):
        person(c, w if k != 2 else dict(w, hair_v=0.06, top=0.3), x, y, s, look=(0, 0), **S.mood("happy", 0.3))


def in_bed(c, t, d):
    M.bed(c, C["mat"], "sick", 1010); light(c, 540, 1010, 700, COL, 0.6 * S.ease(t / d))


def clock_run(c, t, d):
    M.bed(c, C["mat"], "fear", 1080); light(c, 540, 1000, 600, COL, 0.5)
    c.save(); c.translate(540, 560); c.scale(0.5, 0.5); c.translate(-540, -800); M.clock(c, 3, 300 * t / d); c.restore()


def certificate(c, t, d):
    person(c, C["doc"], 540, 640, 1.2, legs=False, look=(0, 0.8), **S.mood("calm", 0.4)); M.counter(c, 1130)
    c.save(); c.translate(540, 1270); c.scale(1.0, 0.72); M.paper(c, ["CAUSE OF DEATH", "drink"], t - d * 0.35, x=0, y=0, w=760, h=360, size=78, rate=14, tilt=0.0); c.restore()


def letters(c, t, d):
    HU.figure(c, K, 540, 700, 1.2, q=0.25, lit=False, legs=False); M.counter(c, 1180)
    for k in range(int(8 * min(1, t / (d * 0.6)))):
        X.envelope(c, 230 + (k % 5) * 155, 1290 - 40 * (k // 5) + 14 * (k % 2), 0.72, 0.8, k)


def tour(c, t, d):
    HU.figure(c, K, 700, 830, 1.0, q=0.35 * S.ease((t - d * 0.5) / 0.6), lit=False); person(c, C["ny"], 340, 860, 1.0, look=(0.7, 0), **S.mood("fear", 0.35 * S.ease(t / d)))


def names(c, t):
    S.words("MATILDA", 190, 400, t0=1.6)(c, t)
    if t > 2.6:
        S.words("???", 230, 640, COL, t0=2.6)(c, t)


def opens(c, t, d):
    c.save(); c.translate(540, 1330); c.scale(1.5, 0.52); c.arc(0, 0, 230, 0, 7); c.restore(); c.set_source_rgb(0, 0, 0); c.fill_preserve(); c.set_source_rgb(*g(0.45)); c.set_line_width(14); c.stroke()
    for w, x in ((C["cop"], 210), (C["doc"], 870)):
        person(c, w, x, 770, 1.05, look=((540 - x) / 500, 0.9), **S.mood("fear", 0.4 * S.ease(t / d)))
    light(c, 540, 1330, 420, COL, 0.9 * S.ease((t - d * 0.4) / 0.4)); S.casket(c, 540, 1340, 0.72, 0.5)


def walks_in(c, t, d):
    u = S.ease(t / d)
    person(c, C["you"], 540, 900, 0.72 + 0.30 * u, look=(0, 0), glow=0.5 * u, col=COL, **S.mood("calm", 0.6)); light(c, 540, 1000, 700, COL, 0.5 * u)


def in_dock(c, t, d):
    X.dock(K, COL, 0.0)(c, t, d)


def talks(c, t, d):
    HU.figure(c, K, 540, 1100, 2.0, q=0.55 + 0.35 * abs(math.sin(t * 7)), glow=0.7, col=COL, lit=True, legs=False)


SPEC, BEATS = S.episode("cream", COL, C["you"], [
    S.shot(X.pills(COL), PL.rays, cam="push", music=-1, calm=True, pool=(540, 900, 900, 0.7), sfx=[("creak", 0.6)]),
    S.shot(alive, M.lane, cam="push", music=0, sfx=[("gong_soft", "end")], pause=0.6),
    S.shot(X.alone(C["you"], "sick", y=900, s=0.92), M.lane, over=lambda c, t: S.rain(c, t), cam="slow", music=-4, sfx=[("drops", 0.0)]),
    S.shot(wine, M.shop, cam="slow", music=-3),
    S.shot(leans, M.lane, cam="push", music=-1),
    S.shot(X.pills(COL), PL.river, cam="slow", music=0, calm=True, sfx=[("rub", 0.6)]),
    S.shot(watching, PL.river, cam="push", music=2, sfx=[("bow", 0.6)], pause=0.5),
    S.shot(X.at(0.5, X.with_him(K, C["you"], "fear", 0.4), X.pills(COL, throw=True)), PL.river, cam="slow", music=1, pulse=62, calm=False, out="drop"),
    S.shot(waits, M.square, cam="slow", over=S.words("11:00", 230, 380), music=-4, sfx=[("creak", 0.8)]),
    S.shot(believes, PL.hallway, cam="slam", music=3, sfx=[("hit", "end", 1.0), ("gong", "end")], pause=0.9),
    S.shot(swallowed, M.lane, cam="slow", music=-3),
    S.shot(clock_run, PL.home, cam="dutch", music=2, sfx=[("rub2", 0.0)], out="ink", pause=0.6),
    S.shot(certificate, PL.office, cam="push", music=-2, sfx=[("scrape", 2.0)]),
    M.killer(K, COL, M.lane, x=560, y=850, s=0.95, q=(0.0, 0.5), cam="crash", music=2, sfx=[("bow", 0.4)], pause=0.6),
    S.shot(letters, PL.home, cam="slow", music=-1),
    S.shot(tour, M.lane, cam="right", music=-2, sfx=[("creak", 0.4)]),
    S.shot(lambda c, t, d: person(c, C["ny"], 540, 1250, 2.2, legs=False, look=(0.6, 0) if t < d * 0.5 else (0, 0), **S.mood("fear", 0.7 * S.ease(t / d))), M.square, over=names, cam="push", music=1, pause=0.5),
    S.shot(opens, PL.graves, cam="down", music=3, sfx=[("drag", 0.4), ("bow", 2.4)], out="lid", pause=0.6),
    S.face(C["you"], "fear", PL.rays, look=(0, 0), hush=0.5, cam="slam", music=3, sfx=[("hit", "end", 1.1), ("gong", "end")], pause=1.0),
    S.shot(X.at(0.45, in_dock, walks_in), X.court, cam="push", music=1, swell=0.5, pause=0.5),
    S.shot(X.people([C["mat"], C["third"], C["you"]], 5, dark=range(5), t0=0.15, cols=3, y0=800, dy=330, s0=0.85, col=COL), PL.graves, cam="pull", music=1, over=S.words("5+", 300, 430, COL, t0=0.6), sfx=[("gong_soft", 1.0)], out="bars"),
    S.shot(talks, PL.rays, cam="push", music=3, sfx=[("bow", 0.8)], out="bury", pause=0.9),
])
