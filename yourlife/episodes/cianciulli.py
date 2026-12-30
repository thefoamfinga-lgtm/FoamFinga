"""Leonarda Cianciulli, the Soap-Maker of Correggio, Italy, 1940. Accent: coral. Second person = Francesca Soavi (not named in the video).

Sources (checked 12/30/2026): Wikipedia "Leonarda Cianciulli" (small shop, well liked; Soavi: a job at a girls' school in Piacenza, postcards written in advance, drugged wine, 5 September 1940; Virginia Cacioppo, a former soprano,
told to tell nobody, 30 September 1940; the sister-in-law last saw her entering the house and went to the police; she confessed when suspicion fell on her son Giuseppe; her son was about to join the army; "I gave bars to neighbours and
acquaintances"; the palm reader; 30 years in prison and 3 in a criminal asylum; died 15 October 1970 in the asylum at Pozzuoli); TIME, 24 June 1946, "A Copper Ladle" (14 children, fortune teller, the opera singer, drugged wine, she set
the prosecutor right on certain details); Focus.it, 8 February 2010 (14 births, four children alive, she told fortunes, goodbye cards, a relative did not believe the card; doubts about the soap); Gizmodo, 23 June 2015 (all three wrote
postcards to family and friends, the palm reader). The soap rests on her own words, so the video says "she said".
"""
import math

from .. import crime as X, hunt as HU, ink as I, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (1.0, 0.44, 0.50)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="long", hair_v=0.36, tone=0.88, top=0.46, jaw=0.90, age=0.6, bags=1.0, brow=8, build=0.86),
    "singer": dict(hair="long", hair_v=0.40, tone=0.90, top=0.12, jaw=0.92, age=0.7, bags=0.9, brow=7, build=0.94, collar=False),
    "sis": dict(hair="long", hair_v=0.12, tone=0.84, top=0.28, jaw=0.98, age=0.5, bags=1.0, brow=11, build=0.90),
    "fr1": dict(hair="long", hair_v=0.22, tone=0.86, top=0.60, jaw=0.88, age=0.4, brow=8, build=0.84, collar=False),
    "fr2": dict(hair="bald", hair_v=0.6, tone=0.82, top=0.30, jaw=0.96, age=0.9, bags=1.1, mustache=True),
    "son": dict(hair="short", hair_v=0.06, tone=0.88, top=0.36, pants=0.30, jaw=0.94, age=0.0, brow=9),
    "cop": dict(hair="short", hair_v=0.08, tone=0.80, top=0.10, pants=0.08, jaw=1.04, age=0.4, mustache=True),
}
K = "cianciulli"


def writes(c, t, d):
    X.postcard(c, 540, 800, 0.98, ("I have moved.", "I am well.", "Don't worry."), -0.05, u=min(1, t / (d * 0.75)))
    c.save(); c.translate(560 + 40 * math.sin(t * 3), 1010); c.rotate(0.5); shape(c, [(-3, 0), (12, -40), (14, -230), (-14, -230), (-12, -40)], g(0.12), 5, smooth=False); I.hand(c, 6, -110, 0.2, 0.88, 1.6, 1, 0.1, 4); c.restore()


def her_kitchen(c, t, d):
    HU.figure(c, K, 770, 760, 0.98, q=0.20 * S.ease((t - d * 0.4) / 0.6), lit=False)
    person(c, C["you"], 330, 880, 1.10, legs=False, look=(0.5, 0.3) if t < d * 0.6 else (0, 0), **S.mood("calm", 0.4)); M.counter(c, 1290); X.postcard(c, 420, 1400, 0.42, (), 0.06)


def fortune(c, t, d):
    HU.figure(c, K, 540, 720, 1.18, q=0.24 * S.ease(t / d), lit=False, legs=False); M.counter(c, 1160); X.cards(c, 540, 1360, 0.86, t)


def good_news(c, t, d):
    HU.figure(c, K, 730, 790, 1.08, q=0.30 * S.ease((t - d * 0.3) / 0.5), lit=False); person(c, C["you"], 330, 850, 1.04, look=(0.8, -0.1), **S.mood("happy", 0.8 * S.ease(t / d)))


def three_cards(c, t, d):
    for k, (x, y, a) in enumerate(((470, 620, -0.10), (610, 890, 0.07), (470, 1170, -0.04))):
        u = S.ease((t - d * (0.05 + 0.22 * k)) / 0.25)
        if u > 0:
            X.postcard(c, x + 700 * (1 - u) * (-1 if k % 2 else 1), y, 0.72, (), a, front=True)


def farewell(c, t, d):
    HU.figure(c, K, 700, 740, 1.12, q=0.22, lit=False, legs=False); person(c, C["you"], 250, 830, 1.02, legs=False, look=(0.7, 0.4), **S.mood("happy", 0.35)); M.counter(c, 1190); u = S.ease((t - d * 0.25) / (d * 0.4))
    X.wine(c, 470, 1330, 0.95, u); c.save(); c.translate(620, 1130); c.rotate(-1.1 * S.ease((t - d * 0.1) / 0.3)); M.bottle(c, 0, 0, 0.72, 0, 0.14); c.restore()
    if 0.05 < u < 0.98:
        brush(c, [(472, 1046), (474, 1100), (471, 1160)], 13, g(0.25), taper=0.1)


def friends(c, t, d):
    X.two(C["fr1"], C["fr2"], "happy", "calm", table=1200)(c, t, d); X.postcard(c, 540, 1370, 0.56, (), 0.04, front=True)


def sings(c, t, d):
    person(c, C["singer"], 540, 830, 1.02, look=(0, -0.2), opn=1.0, smile=0.1, brow=0.5, mouth_open=0.35 + 0.35 * abs(math.sin(t * 2.6)))
    if not I.HIDE[0]:
        shape(c, [(430, 1180), (650, 1180), (760, 1880), (320, 1880)], g(0.10), 8)
    M.notes(c, t, (0.95, 0.95, 0.95), 10, 1000, 330)


def secret(c, t, d):
    HU.figure(c, K, 760, 1120, 1.75, q=0.26 * S.ease(t / d), lit=False, tilt=-0.10, legs=False); person(c, C["singer"], 270, 1160, 1.60, legs=False, look=(0.8, -0.1), tilt=0.05, **S.mood("calm", 0.5))
    if not I.HIDE[0]:                                         # a finger on her lips
        I.limb(c, [(980, 1700), (900, 1400), (772, 1050)], 120, 70, g(0.22), 7, 8); c.save(); c.translate(772, 1050); c.scale(1.5, -1.5); I.limb(c, [(0, 0), (-3, 70), (-6, 128)], 30, 20, g(0.86), 3, 5); shape(c, [(-44, -34), (44, -34), (50, 26), (-40, 30)], g(0.84), 7); c.restore()


def only_card(c, t, d):
    c.push_group(); person(c, C["singer"], 540, 700, 1.25, legs=False, look=(0, 0), **S.mood("calm", 0.4)); c.pop_group_to_source(); c.paint_with_alpha(1 - 0.95 * S.ease((t - d * 0.15) / (d * 0.4)))
    M.counter(c, 1190); X.postcard(c, 540, 1370, 0.62, ("Goodbye.",), -0.04)


def doubts(c, t, d):
    person(c, C["sis"], 540, 700, 1.32, legs=False, look=(0, 0.85) if t < d * 0.5 else (0, 0), opn=1.0, smile=-0.45, brow=-0.5 * S.ease((t - d * 0.4) / 0.3)); M.counter(c, 1210); X.postcard(c, 540, 1360, 0.50, ("Goodbye.",), 0.03)


def goes_in(c, t, d):
    u = S.ease(t / d)
    light(c, 540, 930, 330, (1, 0.97, 0.88), 0.7); X.walks_away(C["singer"], 0.80, 0.46, 540, 850)(c, t, d)


def the_son(c, t, d):
    for q, x in ((0, 190), (1, 890)):
        M.cop(c, C["cop"], x, 800, 1.10, "calm", 0.5, M.kepi, look=(0.8 if q == 0 else -0.8, 0.1))
    person(c, C["son"], 540, 880, 1.04, look=(0.4 * math.sin(t * 2), 0), **S.mood("fear", 0.6 * S.ease(t / d)))


def glasses(c, t, d):
    for k, x in enumerate((260, 540, 820)):
        on = k == 1 and t > d * 0.6
        if on:
            light(c, x, 830, 520, COL, 0.95)
        X.wine(c, x, 1050, 1.18 if k == 1 else 0.98, 0.75, COL if on else (0.42, 0.42, 0.42))
    for k in range(3 if t > d * 0.6 else 0):
        q = (k * 0.33 + t * 0.4) % 1; PL.blob(c, 540 + 30 * math.sin(t * 2 + k), 690 - 260 * q, 40 + 80 * q, 0.9, 0.3 * (1 - q))


def war(c, t, d):
    person(c, C["son"], 330, 850, 1.02, look=(0.2, 0), **S.mood("fear", 0.4))
    if not I.HIDE[0]:
        M.kepi(c, 330, 850, 1.02)
    HU.figure(c, K, 730, 800, 1.10, q=0.15 + 0.55 * S.ease((t - d * 0.45) / 0.3), glow=0.8 * S.ease((t - d * 0.4) / 0.3), col=COL, lit=t > d * 0.45)


def shelf(c, t, d):
    light(c, 540, 1180, 620, COL, 0.55 * S.ease(t / d)); M.counter(c, 1500, 0.26); M.pile(X.soap, 15, 3, 1500, 272, 112, 1.0, 0.05, 0.7)(c, t, d)


def corrects(c, t, d):
    X.dock(K, COL, 0.45, lit=True)(c, t, d)


def cell(c, t, d):
    HU.figure(c, K, 540, 840, 1.08, q=0.25 + 0.4 * S.ease((t - d * 0.5) / 0.4), glow=0.7, col=COL, lit=True)


SPEC, BEATS = S.episode("cianciulli", COL, C["you"], [
    S.shot(writes, PL.rays, cam="push", music=-2, calm=True, sfx=[("creak", 0.4)]),
    S.shot(her_kitchen, X.kitchen, cam="slow", music=0, sfx=[("gong_soft", "end")], pause=0.7),
    S.shot(X.alone(C["you"], "calm", y=900, s=0.82), M.square, cam="slow", music=-4),
    S.shot(fortune, M.shop, cam="push", music=-3),
    S.shot(X.candles(14, 4), PL.concrete, cam="pull", music=-3, calm=True, sfx=[("rub2", 0.8)], out="dark", pause=0.6),
    S.shot(good_news, PL.home, cam="slow", music=-3),
    S.shot(three_cards, PL.rays, cam="slow", music=-2, calm=True, sfx=[("slam", 0.2, 0.25), ("slam", 0.9, 0.25)]),
    S.shot(farewell, X.kitchen, cam="push", music=0, sfx=[("drops", 0.2), ("gong_soft", "end")], out="bloom", at=(470, 1200), pause=0.8),
    S.shot(friends, PL.home, cam="slow", music=-5),
    S.shot(sings, X.stage, cam="pull", music=-2, pool=(540, 900, 1500, 1.4)),
    S.shot(secret, PL.hallway, cam="push", music=-1, sfx=[("bow", 0.3)]),
    S.shot(only_card, PL.home, cam="slow", music=-2, sfx=[("groan", 0.5)], pause=0.6),
    S.shot(doubts, PL.office, cam="push", music=-2),
    S.shot(goes_in, M.lane, cam="slow", music=0, fg=S.behind(long=True), sfx=[("creak", 0.5)], out="shut", pause=0.6),
    S.shot(the_son, M.square, cam="slow", music=0, pulse=58),
    M.close(K, COL, q=(0.0, 0.95), music=3, sfx=[("bow", 0.4), ("gong", "end")], out="eye", pause=0.9),
    S.shot(glasses, PL.concrete, cam="slam", music=3, calm=True, sfx=[("hit", "end", 1.1)], pause=1.0),
    S.shot(war, X.platform, cam="slow", music=0, sfx=[("engine", 0.3)]),
    S.shot(shelf, X.kitchen, cam="slam", music=3, calm=True, sfx=[("hit", "end", 1.0), ("gong", "end")], out="lid", pause=1.0),
    S.shot(corrects, X.court, cam="push", music=-2),
    S.shot(lambda c, t, d: X.palms(c, t, d, COL), PL.rays, cam="slow", music=0, sfx=[("rub", 0.2), ("gong_soft", "end")], pause=0.7),
    S.shot(cell, M.cell_room, cam="slow", music=0, fg=M.f_bars, sfx=[("door", 1.4)], out="bars", pause=0.9),
])
