"""Vasili Komaroff, the Wolf of Moscow, 1923. Accent: the yellow of oats. Second person = a farmer who came to buy a horse.

Sources (checked 12/31/2026): Wikipedia "Vasili Komaroff" (sacks turned up every Thursday or Saturday, he went to the market every Wednesday and Friday, often without a horse; vodka; police came about illegal alcohol and found the last man under a stack of hay in the stable; out of a
window; "an awfully easy job"; confessed to 33; shot with his wife on 18 June 1923); Gateway to Russia, gw2ru.com, 13 December 2022 (a very cheap horse, "he badly needed the money", a drink to celebrate; oats at the bottom of some sacks; police watched somebody who only looked on at
the market and always had money; the pretext of an illegal still; the wife cleaned the room and washed the floor; both shot 18 June 1923); Pushkin House, Dr Mark Vincent, July 2018 (a market twice a week, bodies found in the days after it, traces of hay or oats, a regular who did little
business, the corpse in the hay, the open window, 33 men); Grunge, 23 December 2021 (found the day after the market; 33). Left out because sources disagree: the date of his arrest, how he killed, how much his wife did. The Moscow police counted 29.
"""
import math

from .. import crime as X, hunt as HU, ink as I, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (1.0, 0.74, 0.20)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="short", hair_v=0.24, tone=0.82, top=0.38, pants=0.20, jaw=1.04, age=0.4, bags=0.9, stubble=True, build=1.04, collar=False),
    "f1": dict(hair="bald", hair_v=0.60, tone=0.80, top=0.26, pants=0.16, jaw=1.0, age=1.0, bags=1.2, mustache=True),
    "f2": dict(hair="short", hair_v=0.12, tone=0.78, top=0.50, pants=0.16, jaw=1.08, age=0.3, mustache=True, collar=False),
    "f3": dict(hair="short", hair_v=0.62, tone=0.86, top=0.18, pants=0.14, jaw=0.92, age=0.2, brow=9),
    "f4": dict(hair="slick", hair_v=0.34, tone=0.74, top=0.34, pants=0.12, jaw=1.10, age=0.6, bags=1.1, stubble=True),
    "f5": dict(hair="bald", hair_v=0.14, tone=0.84, top=0.44, pants=0.16, jaw=0.96, age=0.6, bags=1.0, stubble=True, collar=False),
    "cop": dict(hair="short", hair_v=0.10, tone=0.80, top=0.16, pants=0.10, jaw=1.04, age=0.3),
}
K = "komaroff"


def cap(c, x, y, s, a=0.0):
    c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s); shape(c, [(-110, 0), (-124, -56), (-70, -104), (20, -112), (104, -84), (128, -30), (110, 6), (0, 22)], g(0.40), 9); shape(c, [(60, -6), (170, 6), (164, 34), (56, 26)], g(0.10), 8); brush(c, [(-80, -70), (0, -90), (80, -62)], 6, g(0.7)); c.restore()


def finds(c, t, d):
    X.sack(c, 560, 1500, 1.35, 0.5, 1); S.snow(c, t, 90, 6)
    for k in range(5):
        c.save(); c.translate(250 + 24 * k * (-1) ** k, 1680 - 74 * k); c.scale(1, 0.4); c.arc(0, 0, 26 - 3 * k, 0, 7); c.restore(); c.set_source_rgb(*g(0.28)); c.fill()


def days(c, t, d):
    X.calendar(c, 540, 830, 0.92, (3, 5), t, d * 0.8)


def farmer(c, t, d):
    person(c, C["you"], 540, 830, 1.12, arms="hold", look=(0.6 * math.sin(t * 1.2), 0), **S.mood("happy", 0.4 * S.ease(t / d))); c.save(); c.translate(540, 1240); c.scale(0.9, 0.9); shape(c, [(-60, 40), (-74, -20), (-30, -70), (30, -70), (74, -20), (60, 40), (0, 56)], g(0.66), 8); brush(c, [(-34, -66), (0, -58), (34, -66)], 13, g(0.15), taper=0.1); c.restore(); S.snow(c, t, 60, 9)


def market_days(c, t, d):
    X.calendar(c, 540, 830, 0.92, (3, 5), 99.0, d, COL, (2, 4)) if t > d * 0.34 else X.calendar(c, 540, 830, 0.92, (3, 5), 99.0, d)


def offers(c, t, d):
    X.cab_horse(c, 290, 1010, 1.02, t, 1, 0.32); HU.figure(c, K, 800, 780, 1.08, q=0.26 * S.ease((t - d * 0.3) / 0.7), lit=False)


def pours(c, t, d):
    HU.figure(c, K, 600, 690, 1.18, q=0.30 * S.ease(t / d), lit=False, legs=False); M.counter(c, 1110); u = S.ease((t - d * 0.40) / 0.7)
    for x in (330, 800):
        c.save(); c.translate(x, 1270); c.scale(0.62, 0.62); shape(c, [(-62, 70 - 130 * u), (62, 70 - 130 * u), (54, 90), (-54, 90)], g(0.75), 0, smooth=False) if u > 0.05 else None; M.wire(c, [(-78, -110), (78, -110), (60, 100), (-60, 100)], 12, g(0.95)); c.restore()
    M.bottle(c, 560, 1130, 0.62, 0.0 if t < d * 0.35 or t > d * 0.8 else -0.30, v=0.34)


def no_horse(c, t, d):
    M.counter(c, 1030); c.save(); c.translate(280, 1210); c.scale(1, 0.26); c.arc(0, 0, 170, 0, 7); c.restore(); c.set_source_rgb(*g(0.55)); c.fill(); c.save(); c.translate(400, 1150); c.rotate(1.45); c.scale(1.05, 1.05); M.wire(c, [(-78, -110), (78, -110), (60, 100), (-60, 100)], 12, g(0.95)); c.restore(); cap(c, 750, 1170, 1.35, 0.06)


def with_oats(c, t, d):
    X.sack(c, 540, 1230, 1.42, 0.5, 4); X.oats(c, 540, 1340, 1.15, 90, 4, COL if t > d * 0.50 else None, S.ease((t - d * 0.35) / (d * 0.3)))


def watches(c, t, d):
    HU.figure(c, K, 640, 760, 0.92, q=0.16 * S.ease((t - d * 0.5) / 0.8), lit=False); X.cab_horse(c, 210, 960, 0.80, t, 1, 0.26, 2); person(c, C["cop"], 890, 1330, 1.35, "back", legs=False); M.kepi(c, 890, 1330, 1.35, 0, False); S.snow(c, t, 70, 3)


def knocks(c, t, d):
    M.back_door(c, 0, y=900, s=1.06); k = 7 * math.sin(t * 22) * (1 if (t * 1.3) % 1 < 0.35 else 0)
    for q, x in enumerate((250, 830)):
        person(c, C["cop"], x, 1050 + 20 * q, 1.12, "back"); M.kepi(c, x, 1050 + 20 * q, 1.12, 0, False)
    I.limb(c, [(360, 1140), (440, 1060), (478 + k, 930)], 84, 60, g(0.16), 5, 7); shape(c, [(440 + k, 940), (436 + k, 880), (480 + k, 856), (524 + k, 874), (528 + k, 930), (484 + k, 952)], g(0.82), 7)


def stable(c):
    X.open_window(c)


def escapes(c, t, d):
    u = S.ease(t / (d * 0.55))
    c.save(); c.rectangle(302, 472, 476, 626); c.clip(); X.back_of(c, K, 560 + 60 * u, 800 + 60 * u, 0.74 - 0.38 * u, 0.06 * math.sin(t * 9)); c.restore()
    X.hay(c, 540, 1660, 520, 420, 3, 150); cap(c, 520, 1262, 0.95, -0.12)
    if t > d * 0.52:
        light(c, 520, 1250, 420, COL, 0.9 * S.ease((t - d * 0.52) / 0.25))


def admits(c, t, d):
    X.dock(K, COL, 0.95, lit=True, y=880)(c, t, d)


def farmers(c, t, d):
    who = [C[q] for q in ("f1", "f2", "f3", "f4", "f5", "you")]
    for k in range(12):                                       # one after the other they are not there any more
        r, q = k // 4, k % 4; a = 1 - 0.96 * S.ease((t - d * (0.10 + 0.045 * ((k * 7) % 12))) / 0.30)
        c.push_group(); person(c, who[(k * 5 + r) % 6], 150 + q * 260 + 30 * (r % 2), 700 + r * 250, 0.62 + 0.07 * r, look=(0, 0), **S.mood("calm", 0.6)); c.pop_group_to_source(); c.paint_with_alpha(a)


def floors(c, t, d):
    for k in range(7):                                        # a wet floor
        x, y = 190 + k * 118, 1500 + 46 * (k % 3); c.save(); c.translate(x, y); c.scale(1, 0.22); c.arc(0, 0, 120, 0, 7); c.restore(); c.set_source_rgba(*g(0.75), 0.5); c.fill()
    light(c, 540, 1500, 520, COL, 0.5); X.broom(c, 780, 1020, 0.95, 0.16); c.save(); c.translate(400, 1470); c.scale(1.15, 1.15)
    c.arc(0, -210, 128, math.pi, 0); c.set_source_rgb(*g(0.6)); c.set_line_width(11); c.stroke(); shape(c, [(-140, -210), (140, -210), (108, 40), (-108, 40)], g(0.46), 11, smooth=False)
    for y in (-150, -20):
        brush(c, [(-134, y), (0, y + 12), (130, y)], 15, g(0.16), taper=0.03)
    c.save(); c.scale(1, 0.24); c.arc(0, -876, 138, 0, 7); c.restore(); c.set_source_rgb(*g(0.08)); c.fill_preserve(); c.set_source_rgb(*g(0.7)); c.set_line_width(9); c.stroke(); c.restore()


SPEC, BEATS = S.episode("komaroff", COL, C["you"], [
    S.shot(finds, X.moscow, cam="push", music=-2, calm=True, sfx=[("creak", 0.6)]),
    S.shot(days, PL.concrete, cam="slam", music=1, calm=True, sfx=[("hit", "end", 1.0), ("gong", "end")], pause=0.9),
    S.shot(farmer, X.horse_market, cam="slow", music=-4),
    S.shot(market_days, PL.concrete, cam="crash", music=1, calm=True, sfx=[("rub2", 0.2), ("gong_soft", "end")], pause=0.9),
    S.shot(offers, X.moscow, cam="slow", music=-3, sfx=[("creak", 0.5)]),
    S.shot(pours, S.hutroom, cam="push", music=-2, sfx=[("drops", 1.2)]),
    S.shot(no_horse, S.hutroom, cam="slam", music=3, calm=True, sfx=[("hit", "end", 1.1), ("gong", "end")], out="dark", pause=1.0),
    S.shot(with_oats, PL.alley, cam="slow", music=-3, calm=True, sfx=[("rub", 0.6)]),
    S.shot(watches, X.horse_market, cam="right", music=-1, sfx=[("creak", 0.8)]),
    S.shot(knocks, PL.concrete, cam="shake", music=1, sfx=[("door", 0.1, 0.7), ("door", 1.5, 0.6)], out="doors", pause=0.7),
    S.shot(escapes, X.open_window, cam="slow", music=2, sfx=[("slam", 0.1, 0.4), ("gong_soft", "end")], pause=0.8),
    S.shot(admits, X.court, cam="slam", music=4, sfx=[("hit", "end", 1.1), ("gong", "end")], over=M.count(33, COL, 400, 260, 0.3, 0.9), out="bars", pause=1.0),
    S.shot(farmers, X.horse_market, cam="pull", music=0, sfx=[("rub2", 0.2)], out="ink", pause=0.7),
    S.shot(floors, S.hutroom, cam="slow", music=0, calm=True, sfx=[("drops", 0.2), ("gong_soft", "end")], out="drop", pause=0.9),
])
