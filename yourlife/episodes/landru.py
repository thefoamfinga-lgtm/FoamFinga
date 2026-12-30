"""Henri Landru, Paris / Gambais, 1917. Accent: violet. Second person = Celestine Buisson, then her sister (neither named in the video).

Sources (checked 12/29/2026): French justice ministry (justice.gouv.fr "Le proces Landru": Mlle Lacoste looking for her sister Celestine Buisson; one return and one single ticket in his papers; arrested 12 April 1919);
Wikipedia / Wikiwand "Henri Desire Landru" (the ad: widower with two children, 43, comfortable income, meets widow; 283 women, 72 never traced; police accepted that he was burning rubbish; executed 25 February 1922);
rtbf.be (she saw him with a lady in a shop on the rue de Rivoli); crimelibrary.org (bank accounts closed, fumes from the kitchen, the memorandum book, one-way and round-trip tickets); inkl.com (the list of ten women
and a youth, all missing); Papers Past AS19211124 (the stove and the bones in court); aetv.com (no bodies).
"""
import math
import random

from .. import crime as X, hunt as HU, ink as I, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (0.72, 0.36, 1.0)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="long", hair_v=0.16, tone=0.86, top=0.40, jaw=0.88, age=0.3, bags=0.9, brow=8, build=0.84, collar=False),
    "sis": dict(hair="long", hair_v=0.30, tone=0.86, top=0.18, jaw=0.90, age=0.4, bags=1.0, brow=9, build=0.84),
    "new": dict(hair="long", hair_v=0.08, tone=0.90, top=0.62, jaw=0.84, age=0.0, brow=7, build=0.82, collar=False),
    "cop": dict(hair="short", hair_v=0.08, tone=0.80, top=0.10, pants=0.08, jaw=1.04, age=0.4, mustache=True),
    "old": dict(hair="bald", hair_v=0.7, tone=0.84, top=0.44, jaw=0.94, age=1.0, bags=1.2),
}
K = "landru"


def buys(c, t, d):
    HU.figure(c, K, 700, 800, 1.10, q=0.18 * S.ease(t / d), lit=False); person(c, C["you"], 330, 900, 1.0, look=(0.8, -0.1), **S.mood("happy", 0.3))


def smoke_house(c, t, d):
    S.smoke(c, 615, 410, 120, 620, t, 0.03, 50, 4, 0.30, 0.8); light(c, 615, 430, 200, COL, 0.5 * S.ease(t / d))


def garbage(c, t, d):
    M.cop(c, C["cop"], 250, 800, 1.10, "calm", 0.4, M.kepi, look=(0.8, 0)); HU.figure(c, K, 760, 830, 1.12, q=0.26 * S.ease((t - d * 0.4) / 0.6), lit=False)


def searching(c, t, d):
    u = t / d
    person(c, C["sis"], 860 - 620 * u, 900 + 6 * abs(math.sin(t * 6)), 0.95, look=(-0.7 + 0.9 * math.sin(t * 2), 0), **S.mood("sick", 0.25))


def sees(c, t, d):
    HU.figure(c, K, 650, 700, 0.74, q=0.2, lit=False); person(c, C["new"], 890, 750, 0.68, look=(-0.6, 0), **S.mood("happy", 0.5))
    person(c, C["sis"], 300, 1250, 1.9, legs=False, look=(0.8, -0.3) if t < d * 0.6 else (0, 0), **S.mood("fear", S.ease(t / d)))


def book(c, t, d):
    c.save(); c.translate(540, 880); c.rotate(-0.06 + 0.02 * math.sin(t)); light(c, 0, 0, 620, COL, 0.55 * S.ease(t / d))
    shape(c, [(-250, -340), (250, -340), (256, 340), (-250, 340)], g(0.05), 14, smooth=False); shape(c, [(-214, -300), (-190, -300), (-190, 300), (-214, 300)], g(0.22), 5, smooth=False)
    shape(c, [(250, -326), (272, -318), (276, 330), (256, 336)], g(0.9), 6, smooth=False); brush(c, [(150, -340), (156, 0), (150, 340)], 20, g(0.3), taper=0.02); c.restore()


def ledger(c, t, d):
    M.paper(c, ["1 return", "1 single", "", "1 return", "1 single"], t, x=540, y=860, w=840, h=900, size=74, rate=16)


def again(c, t, d):
    n = int(8 * min(1, t / (d * 0.7)) + 0.3)
    for k in range(8):
        if k < n:
            X.ticket(c, 330 + (k % 2) * 420, 520 + (k // 2) * 240, 0.62, "GAMBAIS", "RETURN" if k % 2 == 0 else "SINGLE", COL if k % 2 else None, 0.05 * math.sin(k * 2))


def women(c, t, d):
    X.people([C["you"], C["new"], C["sis"]], 12, dark=range(12), t0=0.25, col=COL)(c, t, d)


def ashes(c, t, d):
    M.stove(c, 540, 800, 0.9, t, COL)
    r = random.Random(3)
    for k in range(26):
        a, x, y, q = r.uniform(-0.5, 0.5), r.uniform(230, 850), r.uniform(1330, 1500), r.uniform(20, 46)
        shape(c, [(x - q, y - 8 + a * 20), (x + q, y - 8 - a * 20), (x + q, y + 10 - a * 20), (x - q, y + 10 + a * 20)], g(r.choice((0.1, 0.2, 0.92))), 4, salt=k)


def writes(c, t, d):
    person(c, C["you"], 540, 720, 1.3, legs=False, look=(0, 0.8), **S.mood("happy", 0.35)); M.counter(c, 1210); M.paper(c, [], x=540, y=1310, w=420, h=230, tilt=0.03)


def tells(c, t, d):
    X.with_him(K, C["you"], "happy", 0.4)(c, t, d); person(c, C["sis"], 160, 960, 0.98, look=(0.8, 0), **S.mood("calm", 0.4))


SPEC, BEATS = S.episode("landru", COL, C["you"], [
    S.shot(buys, X.platform, cam="slow", music=-2, sfx=[("engine", 0.2)]),
    S.shot(X.tickets("RETURN", "ONE WAY", COL), PL.rays, cam="push", music=0, calm=True, sfx=[("gong_soft", "end")], pause=0.6),
    S.crowd({"a": C["you"], "b": C["sis"], "c": C["old"]}, "stare", M.lane, cam="slow", music=-4, y0=760, rows=4, dy=190, n0=6),
    S.shot(X.news("WIDOWER, 43", "SEEKS WIFE", name="LE JOURNAL"), PL.home, cam="push", music=-3, calm=True),
    S.shot(X.him(K, q=0.18), PL.home, cam="slow", music=-2),
    S.shot(X.at(0.42, writes, tells), PL.home, cam="slow", music=-3),
    S.shot(X.with_him(K, C["you"], table=1220), PL.office, cam="push", music=-1, sfx=[("creak", 0.6)]),
    S.shot(lambda c, t, d: person(c, C["you"], 540, 1000 - 30 * S.ease(t / d), 0.80 - 0.08 * S.ease(t / d), "back"), M.farm, cam="slow", music=-1, sfx=[("creak", 0.2)], out="shut", pause=0.6),
    S.shot(X.reads(C["sis"], None, "sick"), PL.home, cam="slow", music=-5, sfx=[("gong_soft", "end")], pause=0.6),
    S.empty(M.farm, smoke_house, cam="up", music=1, sfx=[("rub2", 0.0)], shadow=(0, 0, 1.0), pool=(540, 900, 1400, 1.0)),
    S.shot(garbage, M.farm, cam="slow", music=-1, pause=0.5),
    S.shot(searching, M.lane, cam="left", music=-3, sfx=[("creak", 0.4)]),
    S.shot(sees, M.shop, cam="crash", music=3, sfx=[("bow", 0.8)], pulse=66, out="ink", pause=0.5),
    S.shot(book, PL.office, cam="push", music=0, calm=True, sfx=[("slam", 1.0, 0.4)]),
    S.shot(ledger, PL.rays, cam="slow", music=-1, calm=True, sfx=[("scrape", 0.4)], pool=(540, 800, 900, 0.8)),
    S.shot(again, PL.concrete, cam="pull", music=2, calm=True, sfx=[("slam", 0.3, 0.3), ("slam", 1.0, 0.3)], pause=0.6),
    S.shot(X.people([C["you"], C["new"], C["sis"], C["you"]], 11, dark=range(11), t0=0.62), M.lane, cam="pull", music=1, over=M.count(11, COL, y=430, dur=1.2), sfx=[("gong_soft", "end")], out="bars", pause=0.6),
    M.close(K, COL, q=(0.0, 0.95), over=M.count(283, COL, y=430, t0=1.6, dur=1.6), music=3, sfx=[("bow", 0.6)]),
    S.shot(ashes, S.cellar, cam="slam", music=4, calm=True, sfx=[("hit", "end", 1.1), ("gong", "end")], pause=1.0),
    S.shot(X.dock(K, COL, 0.35), X.court, cam="push", music=-2, sfx=[("creak", 0.4)], out="lid"),
    S.shot(X.people([C["you"], C["new"], C["sis"]], 12, dark=range(12), t0=0.35), PL.graves, cam="pull", music=1, over=S.words("72", 330, 430, COL, t0=2.0), sfx=[("groan", 1.2)], out="bury", pause=0.9),
])
