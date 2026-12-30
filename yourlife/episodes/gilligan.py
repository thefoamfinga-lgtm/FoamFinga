"""Amy Archer-Gilligan, Windsor, Connecticut, 1914. Accent: periwinkle blue. Second person = Franklin Andrews (not named in the video).

Sources (checked 12/30/2026): Wikipedia "Amy Archer-Gilligan" (60 deaths 1907-1917, 48 of them from 1911 to 1916; Andrews working in the garden on 29 May 1914; gastric ulcer on the certificate; her letters asking for money; the
attorney ignored his sister, so she went to the Hartford Courant; five bodies exhumed, all poisoned; second husband dead after three months; new trial, life, asylum, died 23 April 1962); connecticuthistory.org "Windsor's Murder
Factory" (a lump sum for a lifetime of care, stained-glass window given to the church, 60 residents dead, 48 in the last five years, the 500-dollar loan, the play); newenglandhistoricalsociety.com (1,000 dollars flat or a weekly rate, a
robust 60-year-old, the undertaker always came in the dead of night, "so she didn't upset the other inmates", an obituary writer noticed, arsenic for rats); history.com, Becky Little (the obituary writer Carlan Goslee and the
drugstore, five exhumations, Broadway 1941). Counts differ a little between the sources; the video uses the ones that three of them share.
"""
import math

from .. import crime as X, hunt as HU, ink as I, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (0.44, 0.54, 1.0)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="short", hair_v=0.62, tone=0.86, top=0.50, pants=0.22, jaw=1.02, age=0.7, bags=0.9, mustache=True),
    "sis": dict(hair="long", hair_v=0.50, tone=0.86, top=0.18, jaw=0.90, age=0.7, bags=1.0, brow=9, build=0.86),
    "hus": dict(hair="slick", hair_v=0.30, tone=0.80, top=0.16, pants=0.12, jaw=1.10, age=0.6, bags=1.0, mustache=True, build=1.06),
    "o1": dict(hair="bald", hair_v=0.75, tone=0.86, top=0.44, jaw=0.94, age=1.0, bags=1.2),
    "o2": dict(hair="long", hair_v=0.72, tone=0.88, top=0.30, jaw=0.90, age=1.0, bags=1.1, brow=7, build=0.84),
    "o3": dict(hair="bald", hair_v=0.6, tone=0.80, top=0.24, jaw=1.04, age=1.0, bags=1.3, mustache=True),
    "att": dict(hair="slick", hair_v=0.12, tone=0.82, top=0.10, jaw=1.06, age=0.5, bags=0.8),
    "rep": dict(hair="short", hair_v=0.10, tone=0.86, top=0.70, jaw=0.92, age=0.2, brow=9),
    "drug": dict(hair="bald", hair_v=0.4, tone=0.84, top=0.90, jaw=0.96, age=0.7, mustache=True),
}
K = "gilligan"


def home_day(c):
    X.rest_home(c, 0.0, night=False)


def home_dark(c):
    X.rest_home(c, 0.12, seed=4)


def tags(c, t, d):
    w = 0.05 * math.sin(t * 1.6)
    X.tag(c, 330, 760, 0.92, "20 YEARS", "$1,000", tilt=-0.06 + w)
    if t > d * 0.5:
        z = 1 + 0.3 * math.exp(-(t - d * 0.5) * 9); X.tag(c, 740, 1010, 0.92 * z, "2 WEEKS", "$1,000", COL, 0.06 - w)


def alone(c, t, d):
    person(c, C["you"], 390, 860, 1.0, look=(0.7, 0.2) if t > d * 0.5 else (0, 0), **S.mood("calm", 0.4))
    c.save(); c.translate(770, 1250); shape(c, [(-90, -360), (90, -360), (96, 0), (-96, 0)], g(0.34), 9, smooth=False); shape(c, [(-120, 0), (120, 0), (130, 50), (-130, 50)], g(0.5), 8, smooth=False)
    for q in (-1, 1):
        shape(c, [(q * 112 - 12, 50), (q * 112 + 12, 50), (q * 118 + 10, 340), (q * 118 - 12, 340)], g(0.3), 6, smooth=False)
    c.restore()


def signs_up(c, t, d):
    HU.figure(c, K, 740, 730, 1.02, q=0.22 * S.ease(t / d), lit=False, legs=False); person(c, C["you"], 330, 760, 1.12, legs=False, look=(0.1, 0.85) if t < d * 0.6 else (0.6, 0), **S.mood("happy", 0.3)); M.counter(c, 1200)
    c.save(); c.translate(360, 1350); c.rotate(-0.05); shape(c, [(-190, -110), (190, -110), (210, 110), (-210, 110)], g(0.93), 8, smooth=False)
    for k in range(4):
        brush(c, [(-150, -66 + k * 38), (0, -65 + k * 38), (150 - 80 * (k == 3), -66 + k * 38)], 6, g(0.4), taper=0.02, salt=k)
    c.restore(); X.bills(c, int(12 * min(1, t / (d * 0.6))), 640, 880, 1290, 1390, 5, 1.0)


def beds(c, t, d):
    for k, w in enumerate(("o1", "o2", "o3")):
        gone = t > d * (0.35 + 0.25 * k) and k < 2
        X.cot(c, 540 + (20 if k % 2 else -20), (1000, 1190, 1500)[k], (0.40, 0.66, 1.08)[k], None if gone else C[w])


def night(c, t, d):
    X.hearse(c, 1120 - 620 * S.ease(t / d), 1330 + 3 * math.sin(t * 9), 0.95, -1)


def yard(c, t, d):
    person(c, C["you"], 500, 830, 1.05, look=(0.5 * math.sin(t * 1.4), 0.4), **S.mood("happy", 0.3)); rake(c, 760, 1180, 1.0, 0.10 * math.sin(t * 2.4))


def rake(c, x, y, s, a):
    c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s); shape(c, [(-12, -520), (12, -520), (12, 360), (-12, 360)], g(0.6), 6, smooth=False); shape(c, [(-130, 356), (130, 356), (130, 384), (-130, 384)], g(0.3), 6, smooth=False)
    for k in range(8):
        brush(c, [(-120 + k * 34, 384), (-122 + k * 35, 420), (-118 + k * 34, 452)], 10, g(0.3), taper=0.1)
    c.restore()


def rake_down(c, t, d):
    rake(c, 560, 1500, 1.0, 1.46)


def goes(c, t, d):
    if t < d * 0.72:
        yard(c, t, d)
    else:
        rake_down(c, t, d)


def asks_too(c, t, d):
    M.counter(c, 1190); person(c, C["rep"], 540, 690, 1.3, legs=False, look=(0, 0.8) if t < d * 0.5 else (0, 0), **S.mood("calm", 0.5)); M.counter(c, 1190)
    for k in range(5):                                        # death notices, black edges
        x, y = 210 + k * 165, 1350 + 26 * (k % 2); c.save(); c.translate(x, y); c.rotate(0.08 * math.sin(k * 3)); shape(c, [(-74, -100), (74, -100), (74, 100), (-74, 100)], g(0.04), 5, smooth=False); shape(c, [(-58, -84), (58, -84), (58, 84), (-58, 84)], g(0.92), 0, smooth=False)
        shape(c, [(-7, -64), (7, -64), (7, 4), (-7, 4)], g(0.05), 0, smooth=False); shape(c, [(-26, -44), (26, -44), (26, -32), (-26, -32)], g(0.05), 0, smooth=False)
        for q in range(3):
            brush(c, [(-40, 26 + q * 18), (0, 27 + q * 18), (40, 26 + q * 18)], 4, g(0.4), taper=0.02)
        c.restore()


def arsenic(c, t, d):
    person(c, C["drug"], 300, 760, 1.10, legs=False, look=(0.7, 0.3), **S.mood("fear", 0.35)); M.counter(c, 1190); u = t > d * 0.35; X.jar(c, 730, 1130, 1.25, "ARSENIC", COL if u else None)


def counted(c, t, d):
    X.people([C["o1"], C["o2"], C["o3"]], 12, dark=range(12), t0=0.35)(c, t, d)


def two_graves(c, t, d):
    u = S.ease((t - d * 0.35) / 0.4)
    HU.figure(c, K, 760, 790, 1.02, q=0.3 + 0.6 * u, glow=0.9 * u, col=COL, lit=u > 0.1)
    c.push_group(); person(c, C["hus"], 330, 800, 1.08, look=(0.6, 0) if t < d * 0.5 else (0, 0), **S.mood("happy", 0.3)); c.pop_group_to_source(); c.paint_with_alpha(1 - 0.92 * S.ease((t - d * 0.5) / (d * 0.35)))


def comedy(c, t, d):
    X.mask(c, 540, 830 + 14 * math.sin(t * 2.2), 1.15, COL, 1, 0.05 * math.sin(t * 1.7))


SPEC, BEATS = S.episode("gilligan", COL, C["you"], [
    S.shot(X.signs(title="CARE FOR LIFE", sum_="$1,000", col=COL), PL.rays, cam="push", music=-1, calm=True, sfx=[("creak", 0.4)]),
    S.shot(tags, PL.concrete, cam="slow", music=0, calm=True, sfx=[("slam", 0.9, 0.3), ("gong_soft", "end")], pause=0.7),
    S.shot(alone, X.dining, cam="slow", music=-4),
    S.empty(X.rest_home, cam="push", music=-2, sfx=[("creak", 0.2)], pool=(540, 900, 1400, 1.4)),
    S.shot(X.him(K, x=540, y=850, s=1.10, q=0.2), X.church, cam="slow", music=-3),
    S.shot(signs_up, PL.office, cam="slow", music=-3),
    S.shot(beds, PL.hallway, cam="pull", music=-2, calm=True, sfx=[("rub2", 0.4)], pause=0.5),
    S.shot(night, home_dark, cam="slow", music=0, calm=True, sfx=[("drag", 0.2), ("creak", 1.2)], out="dark", pause=0.6),
    M.letter(["I need", "$500"], PL.home, size=150, rate=9, w=700, h=640, music=-2, sfx=[("scrape", 0.4)]),
    S.shot(goes, home_day, cam="slam", music=2, sfx=[("hit", "end", 1.1), ("gong", "end")], out="drop", pause=1.0),
    S.shot(lambda c, t, d: M.paper(c, ["Cause of death", "", "stomach ulcer"], t, w=760, h=620, size=74, rate=18), PL.office, cam="slow", music=-4, calm=True, pool=(540, 800, 900, 0.8)),
    S.shot(X.reads(C["sis"], lambda c, t, d: M.paper(c, ["$500"], 9, x=540, y=1330, w=420, h=230, size=110, tilt=0.03), "sick"), PL.home, cam="push", music=-3),
    S.shot(X.two(C["sis"], dict(C["att"]), "sick", "calm", table=1200), X.court, cam="slow", music=-3),
    S.shot(asks_too, PL.office, cam="push", music=-1, sfx=[("bow", 0.8)], pause=0.5),
    S.shot(arsenic, M.shop, cam="crash", music=3, sfx=[("bow", 0.4), ("gong_soft", "end")], out="ink", pause=0.7),
    S.shot(counted, PL.ward, cam="pull", music=1, over=M.count(60, COL, y=430, dur=1.4), sfx=[("rub", 0.3)], pause=0.6),
    S.shot(X.graves_in(5, COL, cols=3), X.orchard, cam="slam", music=3, calm=True, sfx=[("drag", 0.3), ("hit", "end", 1.0), ("gong", "end")], out="bury", pause=1.0),
    S.shot(two_graves, PL.home, cam="slow", music=0),
    M.close(K, COL, q=(0.0, 1.0), over=S.words("$1,000", 240, 430, COL, t0=1.8), music=3, sfx=[("bow", 0.6)], out="eye"),
    S.shot(X.dock(K, COL, 0.35, lit=True), X.court, cam="slow", music=-2, sfx=[("door", 1.6)], out="lid"),
    S.shot(comedy, X.stage, cam="slow", music=1, calm=True, pool=(540, 900, 1500, 1.4), sfx=[("gong_soft", "end")], pause=0.9),
])
