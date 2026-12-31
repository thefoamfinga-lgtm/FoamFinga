"""James P. "Bluebeard" Watson, Los Angeles, 1920. Accent: the blue of ink. Second person = Kathryn Wombacher, his last wife, who lived (not named in the video).

Sources (checked 12/31/2026): Vanity Fair, March 1935, "California's Bluebeard Watson" (scores of pages signed at the bottom with women's names, to be filled in later with wills or letters to relatives after they were dead; bank books in several names, marriage licenses; "Object matrimony.
Gentleman has nice bank account"; he confessed seven murders; prison instead of the rope); SFGate, Katie Dowd (a black satchel she could not open, a federal agent on secret trips, the detectives waited for a "business trip" and opened the bag: jewelry, marriage licenses, wills, some signed and
some blank; "about 19 in three years" was his own guess; arrested for bigamy, then he started to confess; he led them to a body); James Scott Bell, killzoneblog.com, 21 April 2024 (a widow, she went to the Nick Harris agency; he wrote love poems); Cranbrook Townsman, 1 November 2014 ("suspecting infidelity,
hired a private detective"; typewritten letters to the relatives of dead wives; life in San Quentin, died there in 1939); The Spokesman-Review, 23 April, 4, 5 and 6 May 2020, from its pages of 1920 (the grave in Imperial County; life instead of death for a guilty plea; "would have been one of the murder
victims"). Left out because sources disagree: his real name, how the women died, whether the letters were typed or only signed pages.
"""
import math

from .. import crime as X, hunt as HU, ink as I, kit as KT, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (0.30, 0.50, 1.0)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="long", hair_v=0.10, tone=0.92, top=0.66, pants=0.2, jaw=0.88, age=0.45, bags=0.9, brow=8, build=0.86, collar=False),
    "det": dict(hair="short", hair_v=0.10, tone=0.82, top=0.28, pants=0.16, jaw=1.08, age=0.5, bags=1.0, mustache=True, collar=False),
    "a": dict(hair="long", hair_v=0.30, tone=0.90, top=0.40, jaw=0.90, age=0.4, bags=0.9, brow=8, build=0.86, collar=False),
    "b": dict(hair="long", hair_v=0.62, tone=0.88, top=0.24, jaw=0.94, age=0.7, bags=1.1, brow=8, build=0.92, collar=False),
    "c": dict(hair="long", hair_v=0.16, tone=0.86, top=0.54, jaw=0.86, age=0.3, bags=0.8, brow=8, build=0.84, collar=False),
    "d": dict(hair="long", hair_v=0.08, tone=0.80, top=0.32, jaw=0.92, age=0.5, bags=1.0, brow=9, build=0.88, collar=False),
    "ma": dict(hair="long", hair_v=0.80, tone=0.88, top=0.34, jaw=0.92, age=1.0, bags=1.2, brow=8, build=0.90, collar=False),
    "pa": dict(hair="bald", hair_v=0.75, tone=0.84, top=0.26, pants=0.16, jaw=1.0, age=1.0, bags=1.2, mustache=True),
    "cop": dict(hair="short", hair_v=0.10, tone=0.80, top=0.10, pants=0.08, jaw=1.06, age=0.4),
}
K = "watson"


def his_bag(c, t, d):
    HU.figure(c, K, 540, 700, 1.16, q=0.22 * S.ease((t - d * 0.4) / 0.8), lit=False, legs=False); M.counter(c, 1080); X.black_bag(c, 540, 1270, 0.92)


def pages(c, t, d):
    for k, (x, y, a) in enumerate(((330, 600, -0.14), (750, 620, 0.12), (310, 960, 0.08), (770, 980, -0.10), (540, 800, 0.02))):
        u = S.ease((t - d * 0.12 * k) / 0.25)
        if u > 0:
            c.save(); c.translate(0, 300 * (1 - u)); X.signed(c, x, y, 0.86 if k == 4 else 0.74, 3 + k * 5, a, min(1, 1.6 * (t - d * 0.12 * k))); c.restore()


def married(c, t, d):
    X.with_him(K, C["you"], "happy", 0.45, 0.26)(c, t, d)


def trips(c, t, d):
    u = S.ease(t / d); s = 1.0 - 0.24 * u; X.back_of(c, K, 520, 860 - 30 * u + 6 * abs(math.sin(t * 6)), s); X.black_bag(c, 520 + 152 * s, 860 - 30 * u + 722 * s, 0.50 * s)


def hires(c, t, d):
    person(c, C["you"], 290, 830, 1.08, legs=False, look=(0.7, 0), **S.mood("sick", 0.3)); x, y, s = 780, 780, 1.12; person(c, C["det"], x, y, s, legs=False, look=(-0.7, 0.1), **S.mood("calm", 0.5))
    if not I.HIDE[0]:
        X.suit(c, x, y, s, 0.24); X.fedora(c, x, y, s, 0, False, 0.24)
    M.counter(c, 1190)


def opens(c, t, d):
    x, y, s = 350, 770, 1.12; u = S.ease((t - d * 0.55) / 0.4); person(c, C["det"], x, y, s, legs=False, look=(0.7, 0.9), **S.mood("fear", 0.3 * u))
    if not I.HIDE[0]:
        X.suit(c, x, y, s, 0.24); X.fedora(c, x, y, s, 0, False, 0.24)
    M.counter(c, 1130); X.black_bag(c, 700, 1330, 0.80, u); X.torch(c, 420, 960, 0.7, 0.72, L=460, w=0.26)


def licence(c, x, y, s, a, k):
    c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s); shape(c, [(-190, -130), (190, -130), (190, 130), (-190, 130)], g(0.94), 8, smooth=False, salt=k); shape(c, [(-172, -112), (172, -112), (172, 112), (-172, 112)], None, 4, smooth=False, salt=k)
    KT.text(c, "MARRIAGE", 0, -48, 62, g(0.06), "Courier Prime", bold=True)
    for q in range(3):
        brush(c, [(-140, -8 + q * 32), (0, -6 + q * 32), (140 - 60 * (q == 2), -8 + q * 32)], 6, g(0.45), taper=0.02)
    c.arc(128, 74, 24, 0, 7); c.set_source_rgb(*g(0.30)); c.fill(); c.restore()


def papers(c, t, d):
    X.black_bag(c, 540, 1290, 0.98, 1.0)
    for k, (x, y, a) in enumerate(((300, 520, -0.16), (760, 560, 0.12), (270, 760, 0.10), (800, 800, -0.10), (540, 660, 0.03), (520, 890, -0.06))):
        u = S.ease((t - d * (0.30 + 0.09 * k)) / 0.35)
        if u > 0:
            licence(c, 540 + (x - 540) * u, 1040 + (y - 1040) * u, 0.4 + 0.42 * u, a * u, k)
    for k, (x, y) in enumerate(((330, 1010), (520, 1030), (700, 1000))):
        c.arc(x, y, 34, 0, 7); c.set_source_rgb(*g(0.92)); c.set_line_width(12); c.stroke(); shape(c, [(x - 20, y - 46), (x, y - 72), (x + 20, y - 46), (x, y - 30)], X.WHITE, 5, smooth=False)


def nineteen(c, t, d):
    who = [C[q] for q in ("a", "b", "c", "d", "you")]; X.people(who, 19, (), 0.6, 5, 640, 200, 0.46)(c, t, d)


def trip(c, t, d):
    u = S.ease((t - d * 0.38) / 0.5); x = 250 + 400 * S.ease((t - d * 0.40) / (d * 0.58)); X.black_car(c, x, 1240, 0.80)
    if u < 1:
        c.save(); c.translate(0, -1500 * u); c.translate(540, 850); c.rotate(-0.03); shape(c, [(-360, -480), (360, -476), (356, 500), (-364, 496)], g(0.90), 10, smooth=False); KT.text(c, "PERSONAL", 0, -380, 74, g(0.06), "Courier Prime", bold=True); shape(c, [(-300, -310), (300, -310), (300, 190), (-300, 190)], None, 11, smooth=False)
        for k, (l, z) in enumerate((("OBJECT", 130), ("MATRIMONY.", 116), ("Gentleman has", 50), ("nice bank account", 50))):
            KT.text(c, l, 0, (-180, -40, 60, 134)[k], z, g(0.03), "Anton" if k < 2 else "Courier Prime", bold=k > 1)
        for q in range(6):
            brush(c, [(-300, 250 + q * 36), (0, 251 + q * 36), (300 - 90 * (q % 2), 250 + q * 36)], 7, g(0.5), taper=0.02)
        c.restore()


def arrested(c, t, d):
    HU.figure(c, K, 540, 780, 1.10, q=0.14 * S.ease((t - d * 0.6) / 0.6), lit=False)
    for sx in (-1, 1):
        M.cop(c, C["cop"], 540 + sx * 340, 800, 1.06, "calm", 0.5, M.kepi, look=(-0.7 * sx, 0))


def grave(c, t, d):
    HU.figure(c, K, 850, 600, 0.74, q=0.75 * S.ease((t - d * 0.6) / 0.4), glow=0.8, col=COL, lit=True)
    M.cop(c, C["cop"], 220, 600, 0.76, "calm", 0.5, M.kepi, look=(0.6, 0.9)); X.shovel(c, 385, 960, 0.60, 0.10); X.trench(c, 560, 1270, 560, 180, COL, S.ease((t - d * 0.50) / 0.3))


def writes(c, t, d):
    u = S.ease((t - d * 0.10) / (d * 0.72)); X.signed(c, 540, 800, 1.34, 13, 0.02, 1.0, u, COL); k = min(10, int(u * 11)); x, y = 270 + 470 * ((u * 11) % 1), 800 + 1.34 * (-270 + k * 40)
    if u < 1:
        c.save(); c.translate(x, y); c.rotate(0.55); shape(c, [(-3, 0), (12, -40), (14, -230), (-14, -230), (-12, -40)], g(0.12), 5, smooth=False); I.hand(c, 6, -110, 0.2, 0.66, 1.5, 1, 0.1, 4); c.restore()


def family(c, t, d):
    person(c, C["ma"], 310, 780, 1.06, legs=False, look=(0.5, 0.8), **S.mood("happy", 0.6)); person(c, C["pa"], 770, 770, 1.08, legs=False, look=(-0.5, 0.8), **S.mood("happy", 0.4)); M.counter(c, 1170); X.signed(c, 540, 1130, 0.62, 13, -0.03, 1.0, 1.0)


def next_one(c, t, d):
    u = S.ease((t - d * 0.40) / 0.4); M.shade(c, K, 790, 760, 1.44, COL, eyes=u); person(c, C["you"], 410, 900, 1.22, legs=False, look=(0.0 if u > 0.5 else -0.5, 0.1), glow=0.35 * u, col=COL, **S.mood("fear", 0.2 + 0.5 * u)); X.signed(c, 420, 1190, 0.52, 3, 0.03, name=False)


SPEC, BEATS = S.episode("watson", COL, C["you"], [
    S.shot(his_bag, PL.home, cam="push", music=-2, sfx=[("creak", 0.5)]),
    S.shot(pages, PL.rays, cam="slam", music=2, calm=True, sfx=[("scrape", 0.2), ("hit", "end", 1.0), ("gong", "end")], pause=0.9),
    S.shot(married, X.garden, cam="slow", music=-4),
    S.shot(trips, X.platform, cam="slow", music=-3, sfx=[("engine", 0.2)]),
    S.shot(hires, PL.office, cam="slow", music=-3),
    S.shot(opens, PL.hallway, cam="push", music=0, sfx=[("creak", 0.4), ("creak", 1.6)], out="doors", pause=0.6),
    S.shot(papers, lambda c: PL.home(c, False), cam="slow", music=0, calm=True, sfx=[("rub2", 0.6)]),
    S.shot(nineteen, PL.concrete, cam="slam", music=3, sfx=[("hit", "end", 1.1), ("gong", "end")], over=M.count(19, (0.98, 0.98, 0.98), 400, 250, 1.2, 1.0), out="dark", pause=1.0),
    S.shot(trip, S.lake, cam="right", music=-2, sfx=[("engine", 0.9), ("gong_soft", "end")], pause=0.6),
    S.shot(arrested, X.mansion, cam="slow", music=-1, sfx=[("door", 0.2, 0.7)]),
    S.shot(grave, X.desert, cam="slam", music=4, sfx=[("bow", 0.3), ("hit", "end", 1.1), ("gong", "end")], out="bury", pause=1.0),
    S.shot(writes, PL.rays, cam="push", music=1, calm=True, pitch=13, sfx=[("scrape", 0.6), ("gong_soft", "end")], out="ink", pause=0.8),
    S.shot(family, X.kitchen, cam="slow", music=-4, pause=0.6),
    S.shot(next_one, M.cell_room, cam="crash", music=2, sfx=[("bow", 0.3), ("gong", "end")], out="eye", pause=0.9),
])
