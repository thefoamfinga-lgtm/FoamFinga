"""Wladyslaw Mazurkiewicz, the "elegant murderer" of Krakow, 1943-55. Accent: a cold light blue. Second person = Stanislaw Lopuszynski, the man who survived (not named in the video).

Sources (checked 1/1/2027): RMF24, "Krakowski playboy okazal sie morderca", 17 October 2017 (September 1955, a trip to Zakopane to meet a man who sold watches; he dozed off, a bang woke him, a firecracker, he was told, as a joke; days later a hospital X-ray showed a bullet in the back of his head; one of the
first private cars in Krakow after the war; the first search of house and garage found nothing, the second found the two sisters under the concrete of the garage floor; he had said they had fled to the West; six murders and two attempts proven, up to 30 suspected); Histmag.org, Michal Turajski, 2011/2024 (he
dozed and did not know he had been shot; X-ray because of headaches days later; rumours that the security police protected him, so people kept quiet; hanged 29 January 1957); Tygodnik Powszechny, 17 January 2016 (he came to Krakow to buy watches, the "firecracker"; the list of the dead and the money they
carried; spectators with passes and opera glasses); Wprost 18/2013 ("piekny Wladzio", dressed very well, the bullet found in hospital); Wikipedia "Wladyslaw Mazurkiewicz (serial killer)" (six victims, sentence 30 August 1956). All victims were adults. Left out because the sources disagree: on which leg of the trip
it happened, his last words, the exact sums. "Wladek" is the short form of his name ("Piekny Wladek" in the press).
"""
import math

from .. import crime as X, hunt as HU, ink as I, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (0.20, 0.74, 1.0)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="short", hair_v=0.20, tone=0.84, top=0.42, pants=0.20, jaw=1.02, age=0.5, bags=1.0),
    "doc": dict(hair="slick", hair_v=0.72, tone=0.88, top=0.92, pants=0.3, jaw=0.94, age=0.8, bags=1.1, long=1.03),
    "s1": dict(hair="long", hair_v=0.12, tone=0.90, top=0.60, pants=0.2, jaw=0.86, age=0.4, bags=0.9, brow=7, build=0.86, collar=False),
    "s2": dict(hair="long", hair_v=0.34, tone=0.88, top=0.26, pants=0.2, jaw=0.90, age=0.5, bags=1.0, brow=7, build=0.88, collar=False),
    "w1": dict(hair="short", hair_v=0.12, tone=0.80, top=0.30, pants=0.16, jaw=1.06, age=0.6, bags=1.1, stubble=True),
    "w2": dict(hair="long", hair_v=0.58, tone=0.88, top=0.50, pants=0.2, jaw=0.88, age=0.7, bags=1.1, brow=8, build=0.88, collar=False),
    "m1": dict(hair="slick", hair_v=0.08, tone=0.82, top=0.24, pants=0.14, jaw=0.98, age=0.5, bags=1.0, mustache=True),
    "m2": dict(hair="bald", hair_v=0.40, tone=0.84, top=0.44, pants=0.16, jaw=1.06, age=0.7, bags=1.1),
    "m3": dict(hair="short", hair_v=0.50, tone=0.78, top=0.34, pants=0.16, jaw=1.00, age=0.4, bags=0.9),
    "m4": dict(hair="slick", hair_v=0.26, tone=0.86, top=0.54, pants=0.16, jaw=0.94, age=0.6, bags=1.0),
    "cop": dict(hair="short", hair_v=0.10, tone=0.80, top=0.12, pants=0.10, jaw=1.06, age=0.4),
}
K = "mazurkiewicz"


def car(c):
    X.car_inside(c, 0.4)


def bang(c, t, d):
    hit = d * 0.463; u = S.ease((t - hit) / 0.16); HU.figure(c, K, 780, 930, 1.00, q=0.0, lit=False, legs=False)
    person(c, C["you"], 300, 950 - 14 * u, 1.00, legs=False, tilt=-0.30 * (1 - u), look=(0.5 * u, 0), **S.mood("wake" if u > 0 else "sleep", u)); X.dashboard(c, t, 780)
    if 0 <= t - hit < 0.20 and not I.HIDE[0]:
        a = 1 - (t - hit) / 0.20; light(c, 560, 760, 900, (1, 1, 1), 0.95 * a)


def joke(c, t, d):
    HU.figure(c, K, 790, 850, 1.24, q=0.44 * S.ease((t - d * 0.35) / 0.6), lit=False, legs=False, tilt=-0.05); person(c, C["you"], 285, 960, 1.06, legs=False, look=(0.9, -0.1), **S.mood("fear", 0.35)); X.dashboard(c, t, 780)


def watches(c, t, d):
    person(c, C["you"], 540, 640, 1.16, legs=False, look=(0, 0.9), **S.mood("happy", 0.25)); shape(c, [(-60, 1010), (1140, 1010), (1260, 1990), (-180, 1990)], g(0.13), 10, smooth=False)
    for k, (x, y, a) in enumerate(((225, 1190, 0.16), (432, 1170, -0.07), (645, 1186, 0.08), (858, 1176, -0.18))):
        u = S.ease((t - d * 0.10 * k) / 0.3); X.wristwatch(c, x, y + 50 * (1 - u), 0.66, a, t, 0.95, None, 1.2 + k)


def his_car(c, t, d):
    X.sedan(c, 540, 1290, 0.98, 0.50); HU.figure(c, K, 560, 740, 1.08, q=0.30 * S.ease((t - d * 0.4) / 0.8), lit=False)


def whisper(c, t, d):
    M.shade(c, K, 540, 700, 0.86, COL, eyes=0.0, v=0.02); lk = 0.8 if t < d * 0.55 else 0.0
    person(c, C["w1"], 262, 830, 1.14, tilt=0.10, look=(lk, 0), **S.mood("fear", 0.3)); person(c, C["w2"], 826, 850, 1.10, tilt=-0.10, look=(-lk, 0), **S.mood("fear", 0.3))


def hurts(c, t, d):
    w = 0.05 * math.sin(t * 2.2); person(c, C["you"], 540, 900, 1.24, legs=False, tilt=0.12 + w, look=(0, 0.3), **S.mood("sick", 0.35))
    if not I.HIDE[0]:                                         # it throbs
        for k in range(3):
            q = (t * 0.8 + k / 3) % 1; c.arc(600, 560, 170 + 210 * q, 4.3, 5.9); c.set_source_rgba(0.96, 0.96, 0.96, 0.9 * (1 - q)); c.set_line_width(11 - 6 * q); c.stroke()


def doctor(c, t, d):
    X.xray(c, 700, 800, 0.66); person(c, C["doc"], 250, 850, 1.10, look=(0.9 if t < d * 0.6 else 0.0, -0.1), **S.mood("fear", 0.5 * S.ease(t / d)))


def found(c, t, d):
    X.xray(c, 540, 850, 1.0, S.ease((t - d * 0.34) / 0.25), COL)


def cops(c, t, d):
    u = S.ease((t - d * 0.71) / (d * 0.16)); X.broken_floor(c, 540, 1290, 0.92, u, None) if u > 0 else None
    for sx in (-1, 1):
        M.cop(c, C["cop"], 540 + sx * 330, 720, 0.84, "calm", 0.6, M.kepi, look=(-0.6 * sx, 0.9 if u > 0 else 0.0), legs=True)


def sisters(c, t, d):
    u = S.ease((t - d * 0.10) / 0.4); light(c, 540, 1180, 620, COL, 0.55 * u)
    for w, x in (("s1", 342), ("s2", 738)):
        person(c, C[w], x, 790, 1.14, look=(0, 0), glow=0.8 * u, col=COL, **S.mood("calm", 0.6)); X.skirted(c, x, 790, 1.14, 0.16)
    for k, x in enumerate((128, 952)):                        # packed for a trip they never made
        M.suitcase(c, x, 1500, 0.95, 0.5 + 0.2 * k, k)


def cash(c, t, d):
    who = ("m1", "s1", "m2", "m3", "s2", "m4")
    for k, w in enumerate(who):
        u = S.ease((t - d * (0.46 + 0.07 * k)) / 0.2); x, y, s = 220 + 320 * (k % 3), 640 + 420 * (k // 3), 0.80
        person(c, C[w], x, y, s, legs=False, look=(0, 0), glow=0.9 * u, col=COL, **S.mood("dead" if u > 0.5 else "calm", 0.5))
    X.bills(c, 26, 40, 1040, 1330, 1700, 4, 1.0)


def glasses(c, t, d):
    who = ("w1", "s1", "m2", "w2", "m3", "s2", "m1", "m4"); n = 0
    for q, (y, s, xs) in enumerate(((560, 0.66, (130, 345, 560, 775, 985)), (800, 0.82, (230, 520, 820)), (1090, 1.02, (350, 740)))):
        for k, x in enumerate(xs):
            w = C[who[n % 8]]; on = S.ease((t - d * (0.44 + 0.03 * ((n * 7) % 10))) / 0.18); n += 1; person(c, w, x, y, s, legs=False, look=(0, 0), **S.mood("calm", 0.6))
            if on > 0.5 and not I.HIDE[0] and n in (1, 3, 4, 6, 8, 9):
                X.holds_up(c, w, x, y, s, 1 if x < 540 else -1); X.opera_glasses(c, x, y, s, 0.0, COL)
    M.counter(c, 1290, 0.26)


def awake(c, t, d):
    person(c, C["you"], 300, 950, 1.00, legs=False, look=(0.8 if t < d * 0.6 else 0.0, 0), **S.mood("calm", 0.7)); X.dashboard(c, 0.0, 780); light(c, 780, 820, 300, COL, 0.5 * S.ease((t - d * 0.3) / 0.6))


SPEC, BEATS = S.episode(K, COL, C["you"], [
    S.shot(bang, car, cam="slow", music=-3, sfx=[("engine", 0.0, 0.5), ("slam", 2.0, 1.1)], pause=0.6),
    S.shot(joke, car, cam="push", music=-3, sfx=[("engine", 0.0, 0.5), ("rub", 0.6)], pause=0.7),
    S.shot(watches, M.shop, cam="slow", music=-4),
    S.shot(his_car, X.krakow, cam="slow", music=-3, sfx=[("engine", 0.3, 0.6)]),
    S.shot(whisper, M.lane, cam="push", music=-2, sfx=[("rub2", 0.4)]),
    S.shot(hurts, PL.home, cam="dutch", music=-2, sfx=[("bow", 0.3)]),
    S.shot(doctor, PL.office, cam="slow", music=-1, sfx=[("creak", 0.3)]),
    S.shot(found, PL.concrete, cam="slam", music=3, calm=True, sfx=[("bow", 0.1), ("hit", "end", 1.1), ("gong", "end")], out="dark", pause=1.0),
    M.close(K, COL, PL.rays, music=4, sfx=[("scrape", 0.3), ("hit", "end", 1.1), ("gong", "end")], out="eye", pause=0.9),
    S.shot(cops, X.garage, cam="push", music=0, sfx=[("door", 0.1, 0.6), ("slam", 3.62, 0.8)]),
    S.shot(sisters, PL.concrete, cam="slow", music=1, sfx=[("rub2", 0.3), ("gong_soft", "end")], out="bury", pause=0.8),
    S.shot(cash, S.cellar, cam="slow", music=0, sfx=[("rub", 0.6), ("gong_soft", "end")], out="lid", pause=0.7),
    S.shot(glasses, X.court, cam="left", music=-1, sfx=[("creak", 0.6)]),
    S.shot(awake, car, cam="push", music=1, sfx=[("door", 0.3, 0.5), ("gong_soft", "end")], out="shut", pause=0.9),
])
