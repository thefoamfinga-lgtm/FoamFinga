"""Frank Butler (Richard Ashe), the Blue Mountains, New South Wales, Australia, 1896. Accent: gold. Second person = Captain Lee Weller (his name is not said).

Sources (checked 12/30/2026): Dictionary of Sydney, "Australia's first serial killer" (Burgess, Preston and Weller; he made companions "dig their own graves (telling them they were digging for gold)"; signed on the Swanhilda as Weller; arrested in San
Francisco, February 1897; trial at Darlinghurst from 14 June 1897; hanged 16 July 1897); hunterlivinghistories.com, David Murray, 27 March 2017 (the advertisement: "wants agreeable mate, prospecting; mining experience unnecessary, equal shares"; Weller, 38, a
master mariner, found in a grave in a gully at Glenbrook, 6 December 1896; "I am Lee Weller"); historyparkes.org, "Yarrabandai", 27 November 2020, with Robert Travers and The Irish Times (partners on equal shares, detectives arrived before the ship, up to
fifteen other murders suspected); Evening Star, 15 June 1897, on paperspast.natlib.govt.nz (Weller's landlady: he took money and jewellery to Glenbrook; on the ship Butler showed Weller's certificate as his own and "Mrs Weller's photo" as his wife); Simon & Schuster,
Jason K. Foster, The Dark Man (each man answered an advertisement and dug his own grave). Left out because sources disagree: whether he confessed, the day of the hanging. The hole "as long as you are" = it was his grave.
"""
import math

from .. import crime as X, hunt as HU, ink as I, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (1.0, 0.86, 0.20)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="short", hair_v=0.12, tone=0.82, top=0.84, pants=0.20, jaw=1.0, age=0.4, bags=0.9, mustache=True),
    "wife": dict(hair="long", hair_v=0.20, tone=0.92, top=0.40, jaw=0.86, age=0.1, bags=0.6, brow=7, build=0.82, collar=False),
    "land": dict(hair="long", hair_v=0.62, tone=0.86, top=0.20, jaw=0.94, age=0.9, bags=1.1, brow=8, build=0.94),
    "bur": dict(hair="short", hair_v=0.30, tone=0.86, top=0.50, pants=0.24, jaw=0.96, age=0.2),
    "pre": dict(hair="slick", hair_v=0.08, tone=0.90, top=0.30, pants=0.18, jaw=0.92, age=0.0, bags=0.6, brow=9),
    "cop": dict(hair="short", hair_v=0.08, tone=0.80, top=0.10, pants=0.08, jaw=1.04, age=0.4, mustache=True),
    "s1": dict(hair="short", hair_v=0.10, tone=0.72, top=0.56, pants=0.14, jaw=1.06, age=0.4, stubble=True),
    "s2": dict(hair="bald", hair_v=0.4, tone=0.80, top=0.20, pants=0.18, jaw=0.98, age=0.7, bags=1.1),
}
K = "butler"


def cap(c, x, y, s):
    if not I.HIDE[0]:
        M.kepi(c, x, y, s)


def digging(c, t, d):
    HU.figure(c, K, 790, 720, 0.86, q=0.0, lit=False); X.trench(c, 420, 1240, 620, 190, heap=False); X.in_hole(c, C["you"], 400, 1330, 0.98, "calm", 0.4, (0.1, 0.8), dig=0.20, t=t, w=560, h=150); X.soil(c, 830, 1560, 0.62)


def fits(c, t, d):
    """From above: a hole, and he fits into it."""
    shape(c, [(290, 300), (780, 290), (800, 1660), (276, 1670)], g(0.0), 15, smooth=False)
    for k in range(3):
        shape(c, [(290 + k * 7, 300 + k * 12), (780 - k * 7, 290 + k * 12), (784 - k * 7, 330 + k * 12), (292 + k * 7, 340 + k * 12)], g(0.26 - 0.07 * k), 5, smooth=False, salt=k)
    X.shovel(c, 900, 900, 1.15, 0.06); person(c, C["you"], 540, 690, 0.86, look=(0.3 * math.sin(t * 1.4), -0.3), **S.mood("calm", S.ease(t / d)))


def captain(c, t, d):
    X.tall_ship(c, 790, 1010, 0.62, t); person(c, C["you"], 370, 830, 1.08, look=(0.6 * math.sin(t * 1.1), -0.1), **S.mood("happy", 0.4)); cap(c, 370, 830 + 0, 1.08)


def leave(c, t, d):
    u = S.ease(t / d)
    for w, x in ((None, 720), ("you", 380)):
        s = 0.90 - 0.18 * u; y = 960 - 40 * u + 6 * abs(math.sin(t * 6 + (0 if w else 1)))
        if w:
            person(c, C["you"], x + 40 * u, y, s, "back"); M.suitcase(c, x + 40 * u - 175 * s, y + 700 * s, s, 0.45)
        else:
            HU.figure(c, K, x - 40 * u, y - 30 * s, s, q=0.24 * S.ease((t - d * 0.4) / 0.6), lit=False)


def waits(c, t, d):
    person(c, C["land"], 540, 850, 1.02, look=(0.7 * math.sin(t * 0.9), 0), **S.mood("fear", 0.4 * S.ease(t / d))); X.xcandle(c, 770, 1190, 1.0, t)


def look_down(c, t, d):
    M.pit_view(c, [(C["cop"], 380, 980, 1.15, 0.05), (C["s2"], 720, 960, 1.05, -0.06)], t, d, "fear", dirt=False)


def own_grave(c, t, d):
    M.shade(c, K, 540, 610, 0.72, COL, eyes=S.ease((t - d * 0.40) / 0.3)); X.shovel(c, 735, 960, 0.80, 0.08); X.trench(c, 540, 1470, 860, 300, COL, S.ease((t - d * 0.4) / 0.4), heap=False)


def two_more(c, t, d):
    for k, (w, x, y, s) in enumerate((("bur", 285, 1250, 0.96), ("pre", 800, 1290, 1.00))):
        u = S.ease((t - d * (0.45 + 0.14 * k)) / 0.3); X.in_hole(c, C[w], x, y, s, "dead" if u > 0.4 else "calm", 0.5, (0, 0.6 * (1 - u)), dig=0.16 * (1 - u), t=t + k, w=420, h=130, glow=0.9 * u, col=COL)


def wife_photo(c, t, d):
    for q, (w, x, y) in enumerate((("s1", 190, 830), ("s2", 900, 850))):
        person(c, C[w], x, y, 0.92, look=(0.7 if q == 0 else -0.7, 0.4), **S.mood("happy", 0.4))
    HU.figure(c, K, 540, 720, 1.00, q=0.25 + 0.3 * S.ease((t - d * 0.4) / 0.5), glow=0.6, col=COL, lit=True, legs=False)
    X.photo(c, 540, 1190, 0.50, lambda c: person(c, C["wife"], 0, 150, 0.98, legs=False, look=(0, 0), **S.mood("happy", 0.4)), 0.05, v=0.36)
    if not I.HIDE[0]:
        for sx in (-1, 1):
            I.limb(c, [(540 + sx * 150, 820), (540 + sx * 236, 1010), (540 + sx * 204, 1226)], 84, 56, g(0.62 if sx < 0 else 0.34), 5 + sx, 7)
            for k in range(3):
                I.limb(c, [(540 + sx * 206, 1212 + k * 30), (540 + sx * 176, 1208 + k * 30), (540 + sx * 142, 1212 + k * 30)], 30, 24, g(0.66), k + sx, 5)


def ahead(c, t, d):
    u = S.ease(t / d); X.tall_ship(c, 640 - 60 * u, 1010, 0.40 + 0.16 * u, t, -1); person(c, C["cop"], 215, 1010, 1.10, "back"); person(c, C["s2"], 860, 1040, 1.12, "back")
    if not I.HIDE[0]:
        M.helmet(c, 215, 1010, 1.10, 0.0, False); M.helmet(c, 860, 1040, 1.12, 0.0, False)


def many(c, t, d):
    X.graves_in(15, COL, x0=300, dx=190, y0=1090, dy=165, cols=5, t1=0.7)(c, t, d)


SPEC, BEATS = S.episode("butler", COL, C["you"], [
    S.shot(digging, X.mountains, cam="slow", music=-1, sfx=[("scrape", 0.3), ("scrape", 1.6)]),
    S.shot(fits, lambda c: X.earth(c), cam="push", music=1, sfx=[("gong_soft", "end")], pause=0.8),
    S.shot(captain, S.harbor, cam="slow", music=-4),
    S.shot(X.news("AGREEABLE", "MATE WANTED", "EQUAL SHARES", name="SYDNEY, 1896", size=96), PL.office, cam="push", music=-3, calm=True),
    S.shot(leave, X.mountains, cam="slow", music=-2, sfx=[("creak", 0.5)]),
    S.shot(waits, PL.hallway, cam="slow", music=-3, pool=(640, 900, 800, 1.3), sfx=[("creak", 0.8)], out="dark"),
    S.shot(look_down, PL.rays, cam="push", music=1, sfx=[("drag", 0.3), ("gong_soft", "end")], pause=0.7),
    S.shot(own_grave, X.mountains, cam="slam", music=4, sfx=[("hit", "end", 1.1), ("gong", "end")], out="bury", pause=1.0),
    S.shot(two_more, X.woods, cam="slow", music=0, sfx=[("scrape", 0.4)]),
    S.shot(X.signs(title="CERTIFICATE", sum_="CAPTAIN", col=COL), X.deck, cam="slow", music=-1, calm=True, sfx=[("scrape", 0.6)]),
    S.shot(wife_photo, X.deck, cam="push", music=1, sfx=[("creak", 0.3), ("bow", 0.8)], pause=0.7),
    S.shot(ahead, X.open_sea, cam="slow", music=0, sfx=[("engine", 0.2)], out="doors", pause=0.6),
    M.close(K, COL, q=(0.0, 1.05), music=3, sfx=[("bow", 0.4), ("gong", "end")], out="bars", pause=0.9),
    S.shot(many, lambda c: X.prairie(c, house=False), cam="pull", music=1, over=M.count(15, COL, y=430, dur=1.6, pre="+"), sfx=[("rub2", 0.4), ("gong_soft", "end")], out="ink", pause=0.9),
])
