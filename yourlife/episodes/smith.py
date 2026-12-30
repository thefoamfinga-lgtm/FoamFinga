"""George Joseph Smith, the Brides in the Bath, London, 1914. Accent: turquoise. Second person = Margaret Lofty (not named in the video).

Sources (checked 12/29/2026): Wikipedia "George Joseph Smith" (700 pounds of insurance three days before the wedding; will and savings on 18 December 1914, about three hours before she died; Charles Burnham saw the News of
the World; Crossley's letter of 3 January 1915; the diver, half an hour to revive her; one legal and seven bigamous marriages; the jury took about 20 minutes; hanged 13 August 1915); Camden New Journal, 13 March 2008 (the
landlady Mrs. Blatch: he wanted to know if there was a bath; splashing; "Nearer My God to Thee" on the harmonium; he went out for tomatoes); Papers Past AS19150324 and Mental Floss (he refused rooms without a bath).
"""
import math
import random

from .. import crime as X, hunt as HU, ink as I, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (0.10, 0.92, 0.80)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="slick", hair_v=0.18, tone=0.87, top=0.44, jaw=0.90, age=0.5, bags=1.0, brow=8, build=0.84, collar=False),
    "lady": dict(hair="slick", hair_v=0.55, tone=0.84, top=0.20, jaw=0.98, age=0.9, bags=1.1, brow=9, build=0.98),
    "dad": dict(hair="bald", hair_v=0.6, tone=0.80, top=0.24, jaw=1.06, age=0.9, bags=1.2, mustache=True),
    "alice": dict(hair="long", hair_v=0.14, tone=0.90, top=0.64, jaw=0.86, age=0.1, brow=7, build=0.86, collar=False),
    "bess": dict(hair="long", hair_v=0.30, tone=0.88, top=0.30, jaw=0.88, age=0.3, brow=7, build=0.84, collar=False),
    "det": dict(hair="short", hair_v=0.10, tone=0.80, top=0.14, jaw=1.06, age=0.5, mustache=True),
    "diver": dict(hair="short", hair_v=0.08, tone=0.86, top=0.10, jaw=0.90, age=0.1, brow=8, build=0.88, collar=False),
}
K = "smith"


def asks(c, t, d):
    HU.figure(c, K, 560, 790, 1.12, q=0.2 * S.ease(t / d), lit=False); person(c, C["you"], 230, 880, 1.0, look=(0.5, 0), **S.mood("happy", 0.35)); person(c, C["lady"], 890, 850, 1.0, look=(-0.8, 0), **S.mood("calm", 0.4))


def bath(col=None, **k):
    return lambda c, t, d: X.tub(c, 540, 1180, 1.12, col=col, **k)


def downstairs(c, t, d):
    person(c, C["lady"], 540, 900, 1.35, legs=False, look=(0.2, -0.95) if t > d * 0.45 else (0, 0.4), **S.mood("fear", 0.35 * S.ease((t - d * 0.4) / 0.6)))


def plays(c, t, d):
    X.organ(c, 640, 1010, 0.92); light(c, 640, 1000, 520, COL, 0.45)
    if not I.HIDE[0]:
        a = {q: v for q, v in HU.WHO[K].items() if q not in ("wear", "coat")}
        person(c, a, 420, 1020, 1.05, "back")
    M.notes(c, t, COL, 9, 700, 250)


def tomatoes(c, t, d):
    HU.figure(c, K, 500, 800, 1.2, q=0.24, lit=False); y = 1290
    shape(c, [(690, y - 150), (900, y - 150), (880, y + 60), (710, y + 60)], g(0.62), 8, smooth=False)
    for k, (dx, dy) in enumerate(((740, -160), (800, -176), (855, -158), (775, -205), (828, -208))):
        c.arc(dx, y + dy, 36, 0, 7); c.set_source_rgb(*g(0.30)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(7); c.stroke(); brush(c, [(dx - 13, y + dy - 30), (dx, y + dy - 38), (dx + 14, y + dy - 30)], 6, g(0.9))


def finds(c, t, d):
    X.tub(c, 540, 1240, 1.12, col=COL)
    HU.figure(c, K, 540, 690, 0.86, q=0.0 if t < d * 0.6 else 0.35 * S.ease((t - d * 0.6) / 0.5), lit=False, legs=False) if False else None


def father(c, t, d):
    person(c, C["dad"], 540, 700, 1.3, legs=False, look=(0, 0.85) if t < d * 0.6 else (0, 0), **S.mood("fear", 0.6 * S.ease(t / d))); M.counter(c, 1210)
    c.save(); c.translate(540, 1330); c.scale(0.62, 0.30); c.translate(-540, -850); X.news("BRIDE DEAD", "IN BATH", name="NEWS OF THE WORLD")(c, t, d); c.restore()


def daughter(c, t, d):
    on = t > d * 0.62
    X.tub(c, 540, 1240, 1.05, col=COL) if on else person(c, C["alice"], 540, 830, 1.2, look=(0, 0), **S.mood("happy", 0.6))


def writes(c, t, d):
    person(c, C["dad"], 540, 700, 1.3, legs=False, look=(0, 0.8), **S.mood("sick", 0.3)); M.counter(c, 1210); M.paper(c, [], x=540, y=1310, w=460, h=240, tilt=0.03)


def three(c, t, d):
    n = 1 + (t > d * 0.3) + (t > d * 0.6)
    for k in range(n):
        X.tub(c, 540 + (60 if k % 2 else -60), 640 + k * 350, 0.66, col=COL if k == 2 else None)


def puzzled(c, t, d):
    X.tub(c, 660, 1330, 0.9); person(c, C["det"], 330, 780, 1.15, look=(0.6, 0.8), **S.mood("calm", 0.5))


def pulls(c, t, d):
    u = S.ease((t - d * 0.70) / 0.12)
    X.tub(c, 480, 1240, 1.05, who=C["diver"] if u < 0.9 else None, u=1 - u, feet=u > 0.4, col=COL if u > 0.4 else None)
    person(c, C["det"], 880, 760, 1.05, look=(-0.7, 0.8), **S.mood("fear" if u > 0.4 else "calm", 0.6))


def out_cold(c, t, d):
    S.lying(c, C["diver"], 250, 1430, 0.95, 1, "sleep"); person(c, C["det"], 760, 760, 1.15, look=(-0.4, 0.95), **S.mood("fear", 0.9)); light(c, 540, 1450, 520, COL, 0.4)


def brides(c, t, d):
    X.people([C["you"], C["alice"], C["bess"], C["lady"]], 8, dark=(1, 4, 6), t0=0.55, col=COL)(c, t, d)


SPEC, BEATS = S.episode("smith", COL, C["you"], [
    S.shot(asks, PL.hallway, cam="slow", music=-3),
    S.shot(bath(), X.bathroom, cam="push", music=0, calm=True, sfx=[("drops", 0.0), ("gong_soft", "end")], pause=0.6),
    S.shot(X.alone(C["you"], "sick", y=860, s=1.0), M.lane, cam="slow", over=lambda c, t: S.rain(c, t), music=-4, sfx=[("drops", 0.0)]),
    S.shot(X.him(K, q=0.26), M.lane, cam="push", music=-2),
    S.shot(X.signs(title="LIFE INSURANCE", sum_="£700", col=COL), PL.office, cam="push", music=-1, calm=True, sfx=[("scrape", 1.2)]),
    S.shot(X.with_him(K, C["you"], table=1220), PL.office, cam="slow", music=0, sfx=[("creak", 0.4)]),
    S.shot(X.money(14), PL.office, cam="slow", music=-1, calm=True, out="shut"),
    S.shot(X.at(0.42, lambda c, t, d: X.tub(c, 540, 1180, 1.12, who=C["you"]), downstairs), X.bathroom, cam="slow", music=-2, sfx=[("drops", 0.0)]),
    S.shot(plays, PL.home, cam="push", music=1, sfx=[("bow", 1.2)], pause=0.6),
    S.shot(tomatoes, M.shop, cam="slow", music=-3, pause=0.5),
    S.shot(bath(COL), X.bathroom, cam="slam", music=3, calm=True, sfx=[("drops", 0.0), ("hit", "end", 1.1), ("gong", "end")], pause=1.0),
    S.shot(X.news("BRIDE FOUND", "DEAD IN BATH", name="NEWS OF THE WORLD"), PL.home, cam="push", music=-2, calm=True),
    S.shot(father, PL.home, cam="crash", music=0, sfx=[("rub", 0.6)], pause=0.5),
    S.shot(daughter, PL.home, cam="slow", music=0, sfx=[("bow", 3.0)], out="ink", pause=0.6),
    S.shot(writes, PL.home, cam="slow", music=0, sfx=[("scrape", 1.0)]),
    S.shot(three, X.bathroom, cam="pull", music=3, calm=True, over=S.words("3", 300, 400, COL, t0=1.9), sfx=[("slam", 0.3, 0.4), ("gong_soft", "end")], pause=0.6),
    S.shot(puzzled, X.bathroom, cam="slow", music=-3),
    S.shot(pulls, X.bathroom, cam="shake", music=3, pulse=70, sfx=[("bow", 1.4)], out="drop", pause=0.5),
    S.shot(out_cold, PL.office, cam="push", music=1),
    M.close(K, COL, q=(0.0, 1.0), over=M.count(8, COL, y=430, t0=2.4, dur=0.6), music=3, sfx=[("bow", 1.0)]),
    S.shot(brides, M.lane, cam="pull", music=1, sfx=[("gong_soft", 2.4)], out="bars", pause=0.6),
    S.shot(X.dock(K, COL, 0.0), X.court, cam="push", music=-1, over=S.words("20 MINUTES", 200, 400, COL, t0=0.4), sfx=[("slam", "end", 1.0)], out="bury", pause=0.9),
])
