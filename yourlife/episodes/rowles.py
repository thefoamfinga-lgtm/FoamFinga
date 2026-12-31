"""Snowy Rowles and the Murchison murders, Western Australia, 1929-30. Accent: the orange of a campfire. Second person = Louis Carron, the third man (not named in the video), a grown, married man from New Zealand.

Sources (checked 12/31/2026): Wikipedia "Murchison Murders" (Arthur Upfield, a boundary rider on the rabbit-proof fence, could not think of a way to get rid of a body for his novel; George Ritchie had one; on 5 October 1929 it was talked over at the Camel Station homestead with Rowles in the
room, used in court later; 8 December 1929 Rowles left with James Ryan and George Lloyd, was met alone in the car, "walking through the scrub", on Christmas Eve he said Ryan had lent him his truck; Carron, a New Zealander, had been in the area since 1929, wrote regularly to friends; the wedding
ring recut by a jeweller in Auckland with 9-carat solder in an 18-carat ring, "unique"; hanged 13 June 1932; "I have been found guilty of a crime that has never been committed"; The Sands of Windee, 1931); Amusing Planet, "The Perfect Crime: The Murchison Murders", August 2023 (Ritchie and
Rowles, the method was well known all over the Murchison, that is why the police looked at fires; Carron quit his job in May 1930 and left with Rowles; the other two could never be proven); Otago Daily Times, 21 March 1932, p. 7, Papers Past (the jeweller travelled 5,000 miles, the ring from the ashes,
guilty after twelve days). Left out on purpose: how the plan worked. Left out because the sources disagree: whether the remains at the other two fires were human.
"""
import math

from .. import crime as X, hunt as HU, ink as I, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (1.0, 0.46, 0.06)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="short", hair_v=0.14, tone=0.88, top=0.62, pants=0.24, jaw=0.98, age=0.25, bags=0.8, brow=9, build=0.96),
    "writer": dict(hair="slick", hair_v=0.10, tone=0.84, top=0.34, pants=0.20, jaw=0.92, age=0.6, bags=1.0, mustache=True, build=0.92),
    "friend": dict(hair="bald", hair_v=0.50, tone=0.74, top=0.22, pants=0.14, jaw=1.08, age=0.8, bags=1.2, stubble=True, build=1.06),
    "m1": dict(hair="short", hair_v=0.10, tone=0.78, top=0.48, pants=0.16, jaw=1.06, age=0.5, bags=1.0, stubble=True),
    "m2": dict(hair="short", hair_v=0.40, tone=0.86, top=0.26, pants=0.22, jaw=0.94, age=0.2, bags=0.8),
    "pal": dict(hair="short", hair_v=0.24, tone=0.82, top=0.40, pants=0.16, jaw=1.0, age=0.4, bags=1.0, mustache=True),
    "cop": dict(hair="short", hair_v=0.10, tone=0.80, top=0.12, pants=0.10, jaw=1.06, age=0.4),
}
K = "rowles"
DARK_FIRE = (1, 0.97, 0.90)


def asks(c, t, d):
    person(c, C["writer"], 300, 740, 1.16, legs=False, look=(0.7, 0.1), **S.mood("calm", 0.5)); person(c, C["friend"], 800, 770, 1.12, legs=False, look=(-0.7, 0.1), **S.mood("calm", 0.7)); M.counter(c, 1130); X.typewriter(c, 530, 1180, 0.74, t)


def listens(c, t, d):
    HU.figure(c, K, 540, 720, 1.18, q=0.16 * S.ease((t - d * 0.55) / 0.8), lit=False, legs=False); M.counter(c, 1090)
    person(c, C["writer"], 70, 1010, 1.55, "back", legs=False); person(c, C["friend"], 1010, 1030, 1.55, "back", legs=False)


def arrives(c, t, d):
    x = 320 + 260 * S.ease(t / d); person(c, C["you"], x, 900 + 5 * abs(math.sin(t * 6)), 0.84, look=(0.6, 0), **S.mood("happy", 0.35))
    if not I.HIDE[0]:                                         # his things, rolled up over the shoulder
        c.save(); c.translate(x + 150, 1010); c.rotate(-0.5); shape(c, [(-58, -190), (58, -190), (66, 0), (58, 190), (-58, 190), (-66, 0)], g(0.62), 9)
        for q in (-110, 0, 110):
            brush(c, [(-62, q), (0, q + 14), (62, q)], 12, g(0.12), taper=0.02)
        c.restore()


def spreads(c, t, d):
    for k, (x, y, q) in enumerate(((430, 985, 0.10), (660, 975, 0.08), (560, 1040, 0.17), (330, 1080, 0.22))):      # one fire after the other
        if t > d * (0.62 + 0.07 * k):
            X.campfire(c, x, y, q, t + k, DARK_FIRE, 1.0, 0.7)
    for w, x, lx, u in (("friend", 225, 0.8, 0.7), ("m1", 860, -0.8, 0.4)):
        person(c, C[w], x, 780, 1.04, look=(lx, 0.1), **S.mood("calm", u))
    X.campfire(c, 545, 1340, 0.62, t, DARK_FIRE, 1.0, 0.35)


def drives(c, t, d):
    if t < d * 0.58:                                          # three of them leave
        x = 250 + 620 * S.ease(t / (d * 0.62)); person(c, C["m1"], x - 268, 950, 0.52, legs=False, look=(0.7, 0), **S.mood("calm", 0.5)); person(c, C["m2"], x - 140, 965, 0.50, legs=False, look=(0.7, 0), **S.mood("happy", 0.4)); f = 1
    else:                                                     # one comes back
        x = 1000 - 480 * S.ease((t - d * 0.58) / (d * 0.30)); f = -1
    X.truck(c, x, 1240, 0.92, f, 0.30, lambda c: HU.figure(c, K, 60, -205, 0.36, lit=False, legs=False))


def excuse(c, t, d):
    X.truck(c, 760, 1210, 0.62, 1, 0.26); HU.figure(c, K, 700, 830, 1.16, q=0.34 * S.ease((t - d * 0.35) / 0.8), lit=False); person(c, C["writer"], 265, 880, 1.08, look=(0.8, -0.1), **S.mood("calm", 0.6))


def ride(c, t, d):
    x = 540 + 10 * math.sin(t * 5); y = 1220 + 5 * math.sin(t * 13); X.truck(c, x - 90, y, 1.55, 1, 0.34, lambda c: (person(c, C["you"], 26, -176, 0.42, legs=False, look=(0.5, 0), **S.mood("happy", 0.5)), HU.figure(c, K, 104, -178, 0.42, q=0.2, lit=False, legs=False)))


def letters(c, t, d):
    person(c, C["pal"], 540, 700, 1.22, legs=False, look=(0, 0.9), **S.mood("sick", 0.4 * S.ease(t / d))); M.counter(c, 1130)
    for k in range(6):                                        # one after the other, then none
        u = S.ease((t - d * 0.07 * k) / 0.2); x = 190 + k * 140
        if k < 4 and u > 0:
            X.envelope(c, x, 1240 - 260 * (1 - u), 0.46, 0.8, k)
        elif k >= 4 and t > d * 0.5:
            c.set_dash([16, 14]); c.rectangle(x - 66, 1200, 132, 82); c.set_source_rgb(*g(0.55)); c.set_line_width(5); c.stroke(); c.set_dash([])


def search(c, t, d):
    a = 0.22 * math.sin(t * 1.2); M.cop(c, C["cop"], 260, 690, 0.94, "calm", 0.5, M.kepi, look=(0.7, 0.8)); M.cop(c, C["cop"], 830, 710, 0.94, "calm", 0.6, M.kepi, look=(-0.7, 0.8)); X.campfire(c, 540, 1360, 0.95, t, None, 0.0); X.torch(c, 330, 1010, 0.6, 0.95 + a, L=430, w=0.26)


def in_ashes(c, t, d):
    X.campfire(c, 540, 960, 1.75, t, None, 0.0); u = S.ease((t - d * 0.42) / 0.3)
    if u > 0:
        light(c, 560, 950, 420 * u, COL, 0.9); X.band(c, 560, 940, 0.34 * u, COL)
    for k, (x, y) in enumerate(((420, 1010), (690, 1000), (520, 860), (640, 1040))):
        brush(c, [(x - 60, y), (x, y - 18), (x + 64, y + 6)], 22, g(0.10 + 0.06 * k), salt=k)


def mended(c, t, d):
    X.band(c, 540, 830, 1.12 + 0.06 * S.ease(t / d), COL, S.ease((t - d * 0.32) / 0.3), 0.35)


def lazy(c, t, d):
    for k, (w, x) in enumerate((("m1", 235), ("m2", 850))):
        a = 1 - 0.95 * S.ease((t - d * (0.10 + 0.14 * k)) / (d * 0.22)); c.push_group(); person(c, C[w], x, 770, 0.94, look=(0, 0), **S.mood("calm", 0.5)); c.pop_group_to_source(); c.paint_with_alpha(a)
    u = S.ease((t - d * 0.62) / 0.3); person(c, C["you"], 540, 850, 1.12, look=(0, 0), glow=0.9 * u, col=COL, **S.mood("dead" if u > 0.4 else "calm", 0.5))


def on_sale(c, t, d):
    M.shade(c, K, 540, 860, 1.75, COL, eyes=S.ease((t - d * 0.62) / 0.35)); u = S.ease(t / (d * 0.3)); X.novel(c, 540, 1000 + 300 * (1 - u), 0.86, ["THE SANDS", "OF WINDEE"], -0.04, COL if t > d * 0.45 else None)


SPEC, BEATS = S.episode("rowles", COL, C["you"], [
    S.shot(asks, X.tin_hut, cam="push", music=-2, sfx=[("creak", 0.4)]),
    S.shot(listens, X.tin_hut, cam="slam", music=1, sfx=[("rub2", 0.3), ("hit", "end", 1.0), ("gong", "end")], pause=0.9),
    S.shot(arrives, X.outback, cam="right", music=-4),
    S.shot(spreads, lambda c: X.outback(c, False), cam="slow", music=-3, sfx=[("rub", 0.6)]),
    S.shot(drives, S.pasture, cam="still", music=-2, sfx=[("engine", 0.1), ("engine", 1.9), ("gong_soft", "end")], out="dark", pause=0.7),
    S.shot(excuse, S.street, cam="slow", music=-2),
    S.shot(ride, X.desert, cam="right", music=-3, sfx=[("engine", 0.1)]),
    S.shot(letters, X.kitchen, cam="slow", music=0, sfx=[("creak", 0.5), ("gong_soft", "end")], pause=0.6),
    S.shot(search, X.outback, cam="push", music=-1, sfx=[("rub2", 0.4)]),
    S.shot(in_ashes, X.earth, cam="slam", music=3, calm=True, sfx=[("bow", 0.2), ("hit", "end", 1.1), ("gong", "end")], out="burn", pause=1.0),
    S.shot(mended, PL.rays, cam="push", music=0, calm=True, sfx=[("scrape", 0.7)]),
    S.shot(lazy, lambda c: X.outback(c, False), cam="slow", music=2, sfx=[("rub", 0.2), ("hit", "end", 1.0)], out="bury", pause=0.8),
    S.shot(X.dock(K, COL, 0.9, True), X.court, cam="crash", music=2, sfx=[("door", 0.2, 0.6), ("gong", "end")], out="shut", pause=0.8),
    S.shot(on_sale, PL.home, cam="push", music=1, sfx=[("bow", 0.3), ("gong_soft", "end")], out="eye", pause=0.9),
])
