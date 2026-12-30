"""John George Haigh, the acid bath murderer, London / Crawley, 1949. Accent: acid green. Second person = Olive Durand-Deacon (not named in the video).

Sources (checked 12/29/2026): Wikipedia "John Haigh" (Onslow Court Hotel, Crawley workshop, acid and drums; the dry cleaner's receipt for the Persian lamb coat; dentures identified by her dentist; six confirmed, nine
confessed; hanged 10 August 1949); Time 1949 (the hotel dining room, "an inventor", plastic nails, the drive to Crawley); sussexlive.co.uk and serialsdiary (he drove Constance Lane to the police; Sergeant Lambourne did not
trust him; his record; "no longer exists"; the gallstone); capitalpunishmentuk.org (gallstone and false teeth; "You can't prove a murder without a body"; 17 minutes); Papers Past CHRONL19490719 (asked her friend about her).
"""
import math
import random

from .. import crime as X, hunt as HU, ink as I, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (0.56, 1.0, 0.14)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="slick", hair_v=0.75, tone=0.88, top=0.16, jaw=0.96, age=1.0, bags=1.1, brow=8, build=0.98, collar=False),
    "friend": dict(hair="short", hair_v=0.65, tone=0.86, top=0.46, jaw=0.90, age=0.9, bags=1.1, brow=8, build=0.86),
    "wpc": dict(hair="short", hair_v=0.14, tone=0.87, top=0.10, pants=0.08, jaw=0.90, age=0.3, brow=10, build=0.88),
    "cop": dict(hair="short", hair_v=0.10, tone=0.80, top=0.12, pants=0.08, jaw=1.06, age=0.5),
    "exp": dict(hair="slick", hair_v=0.35, tone=0.84, top=0.90, jaw=0.96, age=0.6, bags=1.0),
    "v1": dict(hair="short", hair_v=0.10, tone=0.82, top=0.26, jaw=1.0, age=0.3),
    "v2": dict(hair="long", hair_v=0.14, tone=0.88, top=0.54, jaw=0.86, age=0.3, brow=7, build=0.84, collar=False),
}
K = "haigh"


def fur(c, x, y, s):
    """A dark curly fur coat over her shoulders."""
    r = random.Random(5)
    for k in range(150):
        a, q = r.uniform(-1, 1), r.random()
        px, py = x + a * (130 + 90 * q) * s, y + (-6 + 560 * q) * s + 46 * abs(a) * s
        c.arc(px, py, r.uniform(16, 27) * s, 0, 7); c.set_source_rgb(*g(r.uniform(0.05, 0.20))); c.fill_preserve(); c.set_source_rgb(*g(0.34)); c.set_line_width(3 * s); c.stroke()


def drum_acid(c, t, d):
    X.bottles(c, 540, 1420, 0.9, 3, (0.4, 0.4, 0.4)); X.drum(c, 540, 960, 0.95, None if t < d * 0.35 else COL, t=t)


def tables(c, t, d):
    X.cloth_table(c, 1230); HU.figure(c, K, 760, 820, 1.02, q=0.22 * S.ease((t - d * 0.4) / 0.6), lit=False, legs=False); person(c, C["you"], 300, 870, 1.04, legs=False, look=(0.7, 0), **S.mood("happy", 0.25)); X.cloth_table(c, 1270)


def rich(c, t, d):
    person(c, C["you"], 540, 850, 1.25, legs=False, look=(0, 0), **S.mood("calm", 0.5)); X.cloth_table(c, 1270)
    if not I.HIDE[0]:
        for k in range(9):
            a = -0.9 + 1.8 * k / 8; c.arc(540 + 96 * math.sin(a), 905 + 60 * math.cos(a), 13, 0, 7); c.set_source_rgb(*g(0.97)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(5); c.stroke()


def nails(c, t, d):
    I.limb(c, [(540, 2000), (540, 1650), (540, 1400)], 250, 170, g(0.86), 5, 10); c.save(); c.translate(540, 1390); c.scale(1, -1); I.hand(c, 0, 0, 0.0, 0.88, 5.0, 1, 0.22, 4); c.restore()
    X.pebble(c, 0, -900, 0.1, COL)
    for k in range(5):
        if t > d * (0.35 + 0.09 * k):
            x = 260 + k * 140; y = 470 + 26 * math.sin(t * 2 + k); light(c, x, y, 130, COL, 0.6); shape(c, [(x - 32, y + 50), (x - 36, y - 10), (x, y - 58), (x + 36, y - 10), (x + 32, y + 50), (x, y + 62)], COL, 7)


def drives(c, t, d):
    u = t / d
    X.black_car(c, 430 + 210 * u, 1300 + 5 * math.sin(t * 13), 0.86); 


def lady_fur(c, t, d):
    person(c, C["you"], 540, 830, 1.2, look=(0, 0), **S.mood("happy", 0.3))
    if not I.HIDE[0]:
        fur(c, 540, 850, 1.2)


def in_shed(c, t, d):
    X.drum(c, 750, 1190, 0.82, COL if t > d * 0.72 else None, t=t); person(c, C["you"], 300, 900, 1.0, look=(0.8, 0.3), **S.mood("fear", 0.6 * S.ease(t / d)))
    if not I.HIDE[0]:
        fur(c, 300, 916, 1.0)


def empty_seat(c, t, d):
    X.cloth_table(c, 1230); light(c, 300, 1290, 300, COL, 0.35 * S.ease(t / d))


def worried(c, t, d):
    HU.figure(c, K, 740, 820, 1.08, q=0.0, lit=False, legs=False, tilt=0.03); person(c, C["friend"], 310, 890, 1.05, legs=False, look=(0.7, -0.1), **S.mood("fear", 0.5)); X.cloth_table(c, 1270)


def policewoman(c, t, d):
    M.cop(c, C["wpc"], 330, 850, 1.12, "calm", 0.5, M.kepi, look=(0.8, 0) if t < d * 0.6 else (0, 0)); HU.figure(c, K, 780, 800, 1.05, q=0.30, lit=False)


def record(c, t, d):
    M.paper(c, ["HAIGH, J. G.", "fraud", "fraud", "theft"], t, x=540, y=850, w=820, h=760, size=84, rate=22)


def receipt(c, t, d):
    M.paper(c, ["DRY CLEANING", "", "1 fur coat"], t - d * 0.35, x=540, y=870, w=640, h=700, size=78, rate=14, tilt=0.04); light(c, 540, 980, 460, COL, 0.45 * S.ease((t - d * 0.6) / 0.4))


def calm_man(c, t, d):
    u = S.ease((t - d * 0.5) / 0.5)
    X.police(C["cop"], hat=lambda *a: None)(c, t, d); HU.figure(c, K, 545, 890, 1.25, q=0.6 * u, glow=0.7 * u, col=COL, lit=t > d * 0.52)


def boils(c, t, d):
    X.drum(c, 540, 1230, 1.25, COL, t=t); M.shade(c, K, 540, 560, 0.85, COL, eyes=S.ease((t - d * 0.4) / 0.4)) if t < 0 else None


def wrong(c, t, d):
    HU.figure(c, K, 540, 900, 1.4, q=0.3 * (1 - S.ease((t - d * 0.4) / 0.4)), lit=False, legs=False)


def stone(c, t, d):
    if t < d * 0.45:
        person(c, C["exp"], 540, 740, 1.25, look=(0, 0.95), **S.mood("calm", 0.5)); light(c, 540, 1500, 420, COL, 0.4)
    else:
        X.pebble(c, 540, 960, 1.35, COL); X.tweezers(c, 540, 930, 1.0)


def dentist(c, t, d):
    person(c, C["exp"], 540, 720, 1.3, legs=False, look=(0, 0.85) if t < d * 0.6 else (0, 0), **S.mood("fear", 0.5 * S.ease(t / d))); M.counter(c, 1210); X.teeth(c, 540, 1310, 0.62, COL)


SPEC, BEATS = S.episode("haigh", COL, C["you"], [
    S.shot(drum_acid, X.shed, cam="push", music=-1, calm=True, sfx=[("rub", 1.0)]),
    S.shot(X.him(K, q=0.26), X.dining, cam="push", music=0, sfx=[("gong_soft", "end")], pause=0.6),
    S.shot(rich, X.dining, cam="slow", music=-4),
    S.shot(tables, X.dining, cam="slow", music=-3),
    S.shot(nails, PL.rays, cam="slow", music=-3, calm=True, pool=(540, 900, 1000, 0.7)),
    S.shot(X.with_him(K, C["you"], "happy", 0.5, legs=False, table=1240), X.dining, cam="push", music=-2),
    S.shot(X.at(0.5, drives, lady_fur), X.prairie, cam="slow", music=-1, sfx=[("engine", 0.1)]),
    S.shot(in_shed, X.shed, cam="push", music=2, sfx=[("creak", 0.2), ("bow", 2.4)], out="shut", pause=0.6),
    S.shot(empty_seat, X.dining, cam="slam", music=-4, calm=True, sfx=[("hit", "end", 1.0), ("gong", "end")], pause=1.0),
    S.shot(worried, X.dining, cam="slow", music=-2),
    S.shot(lambda c, t, d: X.black_car(c, 640 - 200 * t / d, 1360 + 5 * math.sin(t * 13), 0.86, -1), M.lane, cam="left", music=-1, sfx=[("engine", 0.1)]),
    S.shot(policewoman, PL.office, cam="push", music=0, pause=0.5),
    S.shot(record, PL.office, cam="slow", music=0, calm=True, sfx=[("scrape", 0.4)]),
    S.shot(receipt, X.shed, cam="push", music=1, calm=True, sfx=[("bow", 2.4)], out="ink", pause=0.5),
    S.shot(calm_man, PL.concrete, cam="crash", music=3, sfx=[("gong_soft", "end")], pause=0.6),
    S.shot(boils, X.shed, cam="dutch", music=3, calm=True, pulse=64, sfx=[("rub2", 0.0)]),
    S.shot(wrong, PL.concrete, cam="slow", music=-3, out="dark", pause=0.6),
    S.shot(stone, PL.yard, cam="push", music=1, sfx=[("creak", 0.8), ("bow", 3.2)], calm=False),
    S.shot(lambda c, t, d: X.teeth(c, 540, 930, 1.5, COL), PL.rays, cam="slam", music=4, calm=True, pool=(540, 900, 900, 0.5), sfx=[("hit", "end", 1.1), ("gong", "end")], pause=1.0),
    S.shot(dentist, PL.office, cam="push", music=0),
    S.shot(X.people([C["v1"], C["v2"], C["friend"]], 6, dark=range(6), t0=0.30, cols=3, y0=800, dy=330, s0=0.85, col=COL), M.lane, cam="pull", music=2, sfx=[("gong_soft", 1.4)], out="bars", pause=0.6),
    S.shot(X.dock(K, COL, 0.0), X.court, cam="push", music=-1, over=S.words("17 MINUTES", 200, 400, COL, t0=0.4), sfx=[("slam", "end", 1.0)], out="bury", pause=0.9),
])
