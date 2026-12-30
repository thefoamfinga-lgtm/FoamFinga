"""George Chapman (Severin Klosowski), Hastings and London, 1897. Accent: red. Second person = Mary Spink (not named in the video).

Sources (checked 12/30/2026): casebook.org "George Chapman" (born in Poland, apprenticed to a surgeon; fake marriage; a 500-pound legacy handed to him; the "musical shaves": she played the piano while he shaved; tartar emetic bought from
the chemist Davidson on 3 April 1897; Christmas Day 1897, he cried, then opened the pub; "phthisis"; Bessie Taylor; Maud Marsh; the bodies looked fresh because of the antimony; eleven minutes; hanged 7 April 1903; Abberline);
The Times, 17 March 1903 (first day of the trial: lived as Mr. and Mrs. Chapman; the poison book signed in his name, the chemist's label found at his house; the mother tasted the brandy and it burned her throat; her features "as if
the body had only been placed in the coffin that very day"); executedtoday.com, 7 April 2012 (stomach pains late in 1897, he never left her side, no gain from the deaths, Abberline "headed the Ripper investigation" and suspected him).
The Ripper idea is told as an unproven suspicion.
"""
import math

from .. import crime as X, hunt as HU, ink as I, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (1.0, 0.18, 0.12)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="long", hair_v=0.20, tone=0.90, top=0.58, jaw=0.88, age=0.3, bags=0.8, brow=8, build=0.86, collar=False),
    "bess": dict(hair="long", hair_v=0.44, tone=0.88, top=0.30, jaw=0.94, age=0.2, brow=9, build=0.90),
    "maud": dict(hair="long", hair_v=0.08, tone=0.92, top=0.70, jaw=0.84, age=0.0, brow=6, build=0.80, collar=False),
    "mum": dict(hair="long", hair_v=0.60, tone=0.84, top=0.18, jaw=0.98, age=0.9, bags=1.1, brow=10, build=0.96),
    "doc": dict(hair="slick", hair_v=0.5, tone=0.86, top=0.12, jaw=0.94, age=0.7, bags=0.9, mustache=True),
    "c1": dict(hair="short", hair_v=0.10, tone=0.84, top=0.3, jaw=1.06, age=0.4),
    "c2": dict(hair="bald", hair_v=0.5, tone=0.80, top=0.3, jaw=0.96, age=0.8, bags=1.1),
    "c3": dict(hair="slick", hair_v=0.24, tone=0.88, top=0.3, jaw=0.92, age=0.2),
    "cop": dict(hair="short", hair_v=0.08, tone=0.80, top=0.10, pants=0.08, jaw=1.04, age=0.4, mustache=True),
}
K = "chapman"
CANDLE = (1, 0.96, 0.84)


def pub(c):
    X.saloon(c, "PRINCE OF WALES")


def shaves(c, t, d):
    HU.figure(c, K, 690, 700, 1.06, q=0.18 * S.ease(t / d), lit=False); X.customer(c, 400, 1080, 1.0, C["c1"], look=(0.2, -0.2))


def plays(c, t, d):
    X.piano(c, 540, 980, 1.05, C["you"], t, CANDLE); M.notes(c, t, (0.95, 0.95, 0.95), 9, 760, 300)


def happy(c, t, d):
    person(c, C["you"], 540, 960, 1.72, legs=False, look=(0.6 * math.sin(t * 1.3), 0) if t < d * 0.65 else (0, 0), **S.mood("happy", S.ease(t / d))); M.notes(c, t, (0.95, 0.95, 0.95), 14, 1400, 300)


def by_the_sea(c, t, d):
    HU.figure(c, K, 660, 820, 0.98, q=0.18, lit=False); person(c, C["you"], 380, 860, 0.94, look=(0.4, 0), **S.mood("happy", 0.35)); X.pole(c, 930, 900, 1.05, t)


def queue(c, t, d):
    for k, (w, x) in enumerate((("c2", 210), ("c1", 540), ("c3", 870))):
        X.customer(c, x, 960 + 30 * (k == 1), 0.80, C[w], "happy", look=(0.5 * math.sin(t * 2 + k), -0.1))
    M.notes(c, t, (0.95, 0.95, 0.95), 10, 700, 290, seed=5)


def medicine(c, t, d):
    HU.figure(c, K, 540, 720, 1.18, q=0.18 * S.ease(t / d), lit=False, legs=False); M.counter(c, 1170)
    for k, (x, l) in enumerate(((250, "SALTS"), (540, "ETHER"), (830, "TONIC"))):
        X.jar(c, x, 1370, 0.62, l)


def money(c, t, d):
    HU.figure(c, K, 730, 740, 1.08, q=0.24 * S.ease((t - d * 0.4) / 0.6), lit=False, legs=False); person(c, C["you"], 330, 790, 1.08, legs=False, look=(0.8, -0.1), **S.mood("happy", 0.2)); M.counter(c, 1190); X.bills(c, int(18 * min(1, t / (d * 0.7))), 330, 760, 1280, 1400, 4, 1.15)


def landlord(c, t, d):
    HU.figure(c, K, 690, 740, 1.14, q=0.2, lit=False, legs=False); person(c, C["you"], 300, 800, 1.02, legs=False, look=(0.5, 0), **S.mood("calm", 0.4)); M.counter(c, 1190)
    for x in (430, 860):
        X.beer(c, x, 1330, 0.86)


def ill(c, t, d):
    person(c, C["you"], 540, 730, 1.24, legs=False, look=(0, 0.7) if t < d * 0.55 else (0, 0), tilt=0.05 * S.ease(t / d), stretch=1 - 0.13 * S.ease(t / d), **S.mood("sick", 0.6 * S.ease(t / d))); M.counter(c, 1200)
    for x in (250, 840):
        X.beer(c, x, 1345, 0.88)


def by_bed(who):
    def f(c, t, d):
        HU.figure(c, K, 700, 640, 1.02, q=0.0, lit=False, tilt=-0.06, legs=False); c.save(); c.translate(-90, 170); M.bed(c, C[who], "sick", 1010); c.restore()
        M.glass(c, 880, 1050, 0.62, 0.55, (0.5, 0.5, 0.5))
    return f


def christmas(c, t, d):
    X.xmas(c, 880, 1190, 0.95, t); HU.figure(c, K, 250, 690, 0.98, q=0.0, lit=False, tilt=0.10, legs=False)
    c.save(); c.translate(0, 180); M.bed(c, None, y=1010, sheet=True); c.restore()
    if not I.HIDE[0]:
        for k in range(2):
            q = (t * 0.7 + k * 0.5) % 1; c.arc(250 + (34 if k else -52) * 1.0, 480 + 150 * q, 9, 0, 7); c.set_source_rgba(0.95, 0.97, 1.0, 1 - q); c.fill()


def opens(c, t, d):
    HU.figure(c, K, 540, 730, 1.24, q=0.42 * S.ease((t - d * 0.5) / 0.25), lit=False, legs=False); M.counter(c, 1200)
    for k, x in enumerate((230, 540, 850)):
        X.beer(c, x, 1345, 0.92)


def same_bed(c, t, d):
    M.bed(c, C["bess"], "sick", 1020) if t < d * 0.68 else M.bed(c, None, y=1020, sheet=True)


def maud(c, t, d):
    person(c, C["mum"], 830, 700, 1.02, legs=False, look=(-0.6, 0.6) if t < d * 0.75 else (0, 0), **S.mood("calm", 0.5)); c.save(); c.translate(-110, 180); M.bed(c, C["maud"], "sick", 1010); c.restore()


def sips(c, t, d):
    u = S.ease((t - d * 0.40) / 0.3); v = S.ease((t - d * 0.70) / 0.2)
    person(c, C["mum"], 560, 900, 1.70, legs=False, look=(0, 0.6) if t < d * 0.55 else (0, 0), **S.mood("fear" if v > 0 else "calm", v or 0.4)); x, y = 300 + 60 * u, 1310 - 190 * u + 130 * v
    I.limb(c, [(60, 2000), (110, 1700), (x - 40, y + 130)], 170, 100, g(0.18), 3, 9); M.glass(c, x, y, 0.95, 0.40, COL if v > 0.4 else (0.5, 0.5, 0.5)); c.save(); c.translate(x - 20, y + 60); c.rotate(-1.9); I.hand(c, 0, -40, 0, 0.82, 1.7, -1, 0.15, 9); c.restore()
    if v > 0.4:
        light(c, x, y, 330, COL, 0.8 * v)


def tested(c, t, d):
    u = S.ease((t - d * 0.62) / 0.2); person(c, C["doc"], 540, 700, 1.25, legs=False, look=(0.1, 0.85) if t < d * 0.8 else (0, 0), **S.mood("fear", 0.6 * u)); M.counter(c, 1200)
    for k in range(3):
        on = k == 1 and u > 0.3; x = 300 + k * 240
        if on:
            light(c, x, 1240, 420, COL, 0.95)
        shape(c, [(x - 40, 1130), (x + 40, 1130), (x + 40, 1400), (x + 24, 1436), (x - 24, 1436), (x - 40, 1400)], g(0.30), 9, smooth=False); shape(c, [(x - 32, 1250), (x + 32, 1250), (x + 32, 1396), (x + 20, 1426), (x - 20, 1426), (x - 32, 1396)], COL if on else g(0.62), 0, smooth=False); shape(c, [(x - 50, 1116), (x + 50, 1116), (x + 50, 1138), (x - 50, 1138)], g(0.92), 6, smooth=False)


def fresh(c, t, d):
    X.open_coffin(c, C["you"], 540, 880, 1.06, COL, S.ease((t - d * 0.45) / 0.3))


def poison_book(c, t, d):
    X.pages(c, [("3 April", "G. Chapman", "tartar emetic"), ("", "", ""), ("", "", ""), ("", "", "")], t, y=850, s=0.86, hot=0 if t > d * 0.5 else None, col=COL, title="POISONS SOLD, 1897", rate=16)
    for k in range(3):                                        # other customers: only lines
        for q, (x0, w) in enumerate(((-386, 140), (-205, 200), (60, 280))):
            brush(c, [(540 + 0.86 * x0, 850 + 0.86 * (-206 + (k + 1) * 118)), (540 + 0.86 * (x0 + w / 2), 850 + 0.86 * (-214 + (k + 1) * 118)), (540 + 0.86 * (x0 + w), 850 + 0.86 * (-204 + (k + 1) * 118))], 9, g(0.45), taper=0.2, salt=k * 3 + q)


def behind_you(c, t, d):
    M.shade(c, K, 800, 700, 1.05, COL, eyes=S.ease((t - d * 0.3) / 0.4)); X.piano(c, 440, 1020, 0.98, C["you"], t, CANDLE)


def two_shadows(c, t, d):
    u = S.ease((t - d * 0.25) / (d * 0.55))
    M.shade(c, "ripper", 540 - 230 * (1 - u) - 10, 820, 1.12, COL, eyes=1.0 - 0.5 * u); M.shade(c, K, 540 + 250 * (1 - u), 850, 1.08, COL, eyes=u); S.mist(c, t, 1150, 1700, 0.5, 26, a=0.32)


SPEC, BEATS = S.episode("chapman", COL, C["you"], [
    S.shot(X.at(0.48, shaves, plays), X.barbershop, cam="push", music=0, sfx=[("creak", 0.3)]),
    S.shot(happy, PL.rays, cam="push", music=-1, sfx=[("gong_soft", "end")], pause=0.7),
    S.shot(by_the_sea, S.harbor, cam="slow", music=-4),
    S.shot(queue, X.barbershop, cam="slow", music=-3),
    S.shot(medicine, PL.office, cam="push", music=-3),
    S.shot(money, PL.home, cam="slow", music=-3),
    S.shot(landlord, pub, cam="slow", music=-3, out="shut"),
    S.shot(ill, pub, cam="push", music=-1, sfx=[("rub2", 0.2)]),
    S.shot(by_bed("you"), PL.home, cam="slow", music=-1, sfx=[("creak", 0.4)], pause=0.5),
    S.shot(christmas, PL.home, cam="slow", music=-4, hush=0.6, sfx=[("groan", 0.8)], out="dark", pause=0.7),
    S.shot(opens, pub, cam="slam", music=2, sfx=[("hit", "end", 1.1), ("gong", "end")], pause=1.0),
    S.shot(X.with_him(K, C["bess"], "happy", 0.4), M.lane, cam="slow", music=-3),
    S.shot(same_bed, M.cell_room, cam="push", music=0, sfx=[("rub", 0.3)], out="lid", pause=0.6),
    S.shot(maud, X.bathroom, cam="slow", music=-3),
    S.shot(sips, PL.hallway, cam="push", music=1, sfx=[("bow", 0.8)], pulse=60),
    S.shot(tested, PL.office, cam="push", music=1, sfx=[("gong_soft", "end")], out="burn", pause=0.6),
    S.shot(fresh, PL.concrete, cam="slam", music=4, sfx=[("drag", 0.2), ("hit", "end", 1.1), ("gong", "end")], pause=1.0),
    M.close(K, COL, q=(0.0, 1.0), music=3, sfx=[("bow", 0.6)], out="eye"),
    S.shot(poison_book, PL.rays, cam="push", music=-1, calm=True, sfx=[("scrape", 0.4)], pause=0.5),
    S.shot(behind_you, X.barbershop, cam="slow", music=-5, hush=0.9, sfx=[("gong_soft", "end")], out="ink", pause=0.9),
    S.shot(X.dock(K, COL, 0.35, lit=True), X.court, cam="push", music=-1, over=S.words("11 MINUTES", 170, 1090, COL, t0=1.6), sfx=[("door", 1.8)]),
    S.shot(two_shadows, M.square, cam="slow", music=1, swell=0.5, sfx=[("rub2", 0.2), ("gong", "end")], out="bury", pause=0.9),
])
