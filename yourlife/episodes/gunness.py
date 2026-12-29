"""Belle Gunness, La Porte, Indiana, 1908. Accent: rose.  Second person = Andrew Helgelien (not named in the video).

Sources (checked 12/29/2026): HistoryNet "Belle Gunness' poisonous pen" (80 letters to Helgelien; money, tell nobody; his brother wrote to her and did not believe her answers); Mental Floss,
Legends of America (letter of 13 January 1908: "Come prepared to stay forever."); All That's Interesting (a guest named Anderson woke up with her leaning over his bed and ran; digging in the hog
pen at night); Wikipedia "Belle Gunness" (more than a dozen trunks left in the house; the fire of 28 April 1908 and the headless woman, thought too small to be her; the brother noticed soft
ground; at least eleven more people found; DNA test in 2008 inconclusive).
"""
import math
import random

from .. import hunt as HU, ink as I, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

ROSE = (1.0, 0.16, 0.36)
ACCENT, LEAD = ROSE, 0.12
C = {
    "you": dict(hair="short", hair_v=0.16, tone=0.80, top=0.42, jaw=1.04, age=0.5, bags=0.9, mustache=True),
    "bro": dict(hair="short", hair_v=0.22, tone=0.80, top=0.26, jaw=1.06, age=0.5, bags=1.0, stubble=True),
    "guest": dict(hair="bald", hair_v=0.3, tone=0.82, top=0.88, jaw=0.94, age=0.5),
    "sheriff": dict(hair="slick", hair_v=0.3, tone=0.80, top=0.12, jaw=1.04, age=0.7, mustache=True),
    "lab": dict(hair="long", hair_v=0.1, tone=0.86, top=0.92, jaw=0.86, age=0.2, build=0.85),
}
K = "gunness"


def lonely(c, t, d):
    person(c, C["you"], 540, 640, 1.2, legs=False, arms="hold", look=(0, 0.9), **S.mood("sick", 0.3))
    M.counter(c, 1200); c.save(); c.translate(540, 1150); c.scale(0.62, 0.42)
    M.paper(c, ["PERSONAL", "Comely widow", "owns farm"], x=0, y=0, w=760, h=700, size=84, tilt=0.0); c.restore()


def envelope(c, x, y, s, v, k):
    c.save(); c.translate(x, y); c.rotate(0.12 * math.sin(k * 2.7)); c.scale(s, s)
    shape(c, [(-150, -90), (150, -90), (150, 90), (-150, 90)], g(0.72 + 0.2 * (k % 2)), 7, smooth=False, salt=k)
    brush(c, [(-148, -88), (0, 20), (148, -88)], 7, g(0.15)); c.arc(0, 14, 22, 0, 7); c.set_source_rgb(*ROSE); c.fill(); c.restore()


def bank(c, t, d):
    HU.figure(c, K, 540, 700, 1.3, q=0.22 * S.ease(t / d), glow=0.3, col=ROSE, lit=True, legs=False)
    M.counter(c, 1240)
    r = random.Random(4)
    for k in range(int(14 * min(1, t / (d * 0.6)))):
        c.save(); c.translate(r.uniform(260, 820), r.uniform(1270, 1360)); c.rotate(r.uniform(-0.4, 0.4)); c.scale(1, 0.6)
        shape(c, [(-90, -44), (90, -44), (90, 44), (-90, 44)], g(0.85), 6, smooth=False, salt=k); c.arc(0, 0, 25, 0, 7); c.set_source_rgb(*g(0.45)); c.fill(); c.restore()


def arrive(c, t, d):
    u = S.ease(t / d)
    person(c, C["you"], 560 - 20 * u, 1010 - 40 * u, 0.86 - 0.1 * u, "back")
    M.trunk(c, 800 - 20 * u, 1560 - 60 * u, 0.62, 0.45)


def over_bed(c, t, d):
    u = S.ease(t / d)
    HU.figure(c, K, 540, 960 + 90 * u, 1.55 + 0.35 * u, q=0.0, glow=0.5 * u, col=ROSE, lit=t > d * 0.3, tilt=0.10 * u, legs=False)
    shape(c, [(-60, 1640), (200, 1560), (540, 1600), (880, 1550), (1140, 1640), (1140, 2100), (-60, 2100)], g(0.88), 10)
    for k in range(7):
        brush(c, [(60 + k * 160, 1640), (80 + k * 155, 1760), (50 + k * 165, 1920)], 7, g(0.35), salt=k)


def ran(c, t, d):
    b = 26 * abs(math.sin(t * 11))
    person(c, C["guest"], 500 + 30 * math.sin(t * 11), 700 - b, 1.15, look=(0.8, -0.2), tilt=0.07 * math.sin(t * 11), **S.mood("scream", 0.8))
    M.shade(c, K, 900, 930, 0.36, ROSE)


def asleep(c, t, d):
    M.shade(c, K, 860, 560, 0.95, ROSE, eyes=S.ease((t - d * 0.35) / 0.3)); M.bed(c, C["you"], "sleep", 1010)


def dig(c, t, d):
    M.lantern(c, 260, 1240, 0.9, (1.0, 0.85, 0.8), 0.6); M.digger(c, 600, 900, 0.72, t, ROSE)


def brother(c, t, d):
    person(c, C["bro"], 540, 660, 1.35, legs=False, arms="hold", look=(0, 0.85) if t < d * 0.6 else (0, 0), **S.mood("fear", 0.3 * S.ease(t / d)))
    M.paper(c, ["He left."], x=540, y=1200, w=460, h=330, size=76, t=t, rate=6)


def blaze(c, t, d):
    S.smoke(c, 500, 420, 300, 600, t, 0.3, 26); light(c, 500, 760, 1300, ROSE, 0.9); S.fire(c, 500, 610, 440, 420, t, ROSE, 9)
    for k, (x, y) in enumerate(((370, 765), (500, 765), (630, 765), (370, 885), (630, 885), (500, 912))):
        S.fire(c, x, y, 90, 150, t + k, ROSE, 5, k + 2)


def ashes(c, t, d):
    r = random.Random(5)
    for k in range(30):
        x, y, a, L = r.uniform(40, 1040), r.uniform(1180, 1640), r.uniform(-0.9, 0.9), r.uniform(60, 220)
        shape(c, [(x - math.cos(a) * L, y - math.sin(a) * L), (x + math.cos(a) * L, y + math.sin(a) * L), (x + math.cos(a) * L, y + math.sin(a) * L + 26), (x - math.cos(a) * L, y - math.sin(a) * L + 26)], g(r.uniform(0.03, 0.2)), 6, smooth=False, salt=k)
    for w, x, y, s in ((C["bro"], 250, 700, 1.0), (C["sheriff"], 820, 720, 1.05)):
        person(c, w, x, y, s, look=(0.2 if x < 500 else -0.2, 0.95), **S.mood("fear", S.ease(t / d)))
    light(c, 540, 1500, 700, ROSE, 0.6); S.smoke(c, 540, 1560, 120, 420, t, 0.4, 10, 7, 0.0, 0.3)


def soft(c, t, d):
    c.save(); c.translate(620, 1560); c.scale(1, 0.42); c.arc(0, 0, 330, 0, 7); c.restore(); c.set_source_rgb(*g(0.03)); c.fill()
    light(c, 620, 1540, 420, ROSE, 0.55 * S.ease(t / d))
    person(c, C["bro"], 400, 860, 1.05, look=(0.6, 0.95), **S.mood("fear", 0.4 * S.ease(t / d)))


def holes(c, t, d):
    n = int(12 * min(1, t / (d * 0.62)))
    for k in range(12):
        row, col = k // 3, k % 3
        x, y, s = 540 + (col - 1) * (270 + row * 46), 1130 + row * 160, 0.62 + 0.17 * row
        if k < n:
            c.save(); c.translate(x, y); c.scale(1.0, 0.40); c.arc(0, 0, 150 * s, 0, 7); c.set_source_rgb(0, 0, 0); c.fill_preserve(); c.set_source_rgb(*g(0.55)); c.set_line_width(14); c.stroke(); c.restore()
            light(c, x, y, 150 * s, ROSE, 0.55)


def small(c, t, d):
    M.shade(c, K, 330, 760, 1.22, ROSE, eyes=S.ease((t - d * 0.4) / 0.3), v=0.0)
    S.sheeted(c, 800, 1310, 1.15, 0.85)


def lab(c, t, d):
    person(c, C["lab"], 330, 860, 1.1, legs=False, look=(0.6, 0.7), **S.mood("calm", 0.5))
    M.counter(c, 1230, 0.5)
    for k in range(5):
        x = 560 + k * 90
        shape(c, [(x - 24, 1090), (x + 24, 1090), (x + 24, 1230), (x, 1256), (x - 24, 1230)], g(0.93), 6, smooth=False)
        shape(c, [(x - 20, 1170), (x + 20, 1170), (x + 20, 1230), (x, 1250), (x - 20, 1230)], ROSE, 0, smooth=False)


def in_love(c, t, d):
    person(c, C["you"], 540, 720, 1.3, legs=False, arms="hold", look=(0, 0.75), **S.mood("happy", S.ease(t / d)))
    envelope(c, 540, 1260, 1.15, 0, 2)


def farmer(c, t, d):
    person(c, C["you"], 540, 900, 0.95, look=(0.5 * math.sin(t), 0), **S.mood("sick", 0.35))


def widow(c, t, d):
    HU.figure(c, K, 620, 880, 0.95, q=0.20 * S.ease(t / d), lit=False)


def bills(c, n, x0, x1, y0, y1, seed=4):
    r = random.Random(seed)
    for k in range(n):
        c.save(); c.translate(r.uniform(x0, x1), r.uniform(y0, y1)); c.rotate(r.uniform(-0.4, 0.4)); c.scale(1, 0.6)
        shape(c, [(-90, -44), (90, -44), (90, 44), (-90, 44)], g(0.85), 6, smooth=False, salt=k)
        c.arc(0, 0, 25, 0, 7); c.set_source_rgb(*g(0.45)); c.fill(); c.restore()


def teller(c, t, d):
    HU.figure(c, K, 760, 760, 1.10, q=0.22 * S.ease((t - d * 0.4) / 0.6), lit=False, legs=False)
    person(c, C["you"], 330, 780, 1.12, legs=False, look=(0, 0.6), **S.mood("happy", 0.35))
    M.counter(c, 1220); bills(c, int(12 * min(1, max(0, t - d * 0.35) / (d * 0.4))), 300, 780, 1250, 1330)


def rules(c, t, d):
    M.counter(c, 1200); M.trunk(c, 540, 1230, 1.45, 0.42); bills(c, 9, 260, 820, 1250, 1320, 2)


def window_out(c, t, d):
    if t > d * 0.55:                                          # the one lit window goes dark
        shape(c, [(462, 672), (540, 672), (540, 768), (462, 768)], g(0.0), 0, smooth=False)


def finds(c, t, d):
    person(c, C["bro"], 540, 700, 1.3, legs=False, look=(0, 0.9), **S.mood("fear", 0.5 * S.ease(t / d)))
    M.counter(c, 1210)
    for k in range(9):
        envelope(c, 250 + (k % 5) * 145, 1300 - 34 * (k // 5) - 10 * (k % 2), 0.62, 0, k)


def not_her(c, t, d):
    S.sheeted(c, 790, 1300, 1.15, 0.85)
    a = t < d * 0.45
    person(c, C["bro"], 350, 740, 1.2, look=(0.7, 0.6) if a else (0, 0), **S.mood("fear", 0.4))


def arrivals(c, t, d):
    ppl = [C["you"], C["guest"], C["sheriff"], C["bro"]]
    M.shade(c, K, 500, 850, 0.17, ROSE, eyes=1)
    for u, k in sorted(((t * 0.16 + k / 7) % 1, k) for k in range(7))[::-1]:      # far ones first
        x, y, s = 860 - 340 * u, 1330 - 400 * u, 0.80 - 0.62 * u
        person(c, ppl[k % 4], x, y, s, "back"); M.suitcase(c, x + 200 * s, y + 900 * s, 0.9 * s, 0.5, k)


def got_away(c, t, d):
    u = S.ease(t / d)
    M.shade(c, K, 540, 900 - 20 * u, 0.80 - 0.20 * u, ROSE, eyes=S.ease((t - d * 0.72) / 0.3))
    M.suitcase(c, 760 - 40 * u, 1560 - 130 * u, 0.85 - 0.2 * u, 0.45, 3)


def at_night(c, t, d):
    M.lantern(c, 260, 1240, 0.9, (1.0, 0.95, 0.85), 0.6); M.digger(c, 600, 900, 0.72, t, ROSE, eyes=0)


def garbage(c, t, d):
    HU.figure(c, K, 540, 760, 1.35, q=0.22 * S.ease((t - d * 0.2) / 0.8), lit=False, legs=False, tilt=0.03)


SPEC, BEATS = S.episode("gunness", ROSE, C["you"], [
    S.shot(at_night, M.farm, cam="slow", music=-2, sfx=[("drag", 0.2), ("drag", 1.8)], calm=True),
    S.shot(garbage, PL.home, cam="push", music=-1, sfx=[("creak", 0.6)], pause=0.6),
    S.shot(farmer, S.pasture, cam="slow", music=-4),
    S.shot(lonely, PL.home, cam="push", music=-3),
    S.shot(M.pile(envelope, 20, 4, 1560, 230, 175, 0.86), PL.rays, cam="slow", over=M.count(80, ROSE, y=430, t0=1.5, dur=1.8), music=0, calm=True, pool=(540, 900, 1000, 0.7)),
    S.shot(widow, M.farm, cam="push", music=-2),
    S.shot(rules, PL.home, cam="slow", music=-1, calm=True, sfx=[("creak", 1.2)], pause=0.5),
    M.letter(["Come", "prepared", "to stay", "forever."], PL.home, size=124, rate=12, ink=tuple(0.75 * v for v in ROSE), music=-2, sfx=[("rub", 0.2)], out="shut", pause=0.6),
    S.shot(teller, PL.office, cam="push", music=0),
    S.shot(window_out, M.farm, cam="slow", music=-4, sfx=[("gong_soft", "end")], out="dark", pause=0.9),
    S.shot(finds, PL.home, cam="push", music=-2),
    S.shot(brother, PL.home, cam="slow", music=-2, sfx=[("creak", 1.0)]),
    S.shot(blaze, M.farm, cam="shake", swell=0.6, music=5, sfx=[("engine", 0.0)], shadow=(0, 0, 1.0), out="burn"),
    S.shot(ashes, PL.graves, cam="slam", sfx=[("hit", "end", 0.9)], music=2, pause=1.0),
    S.shot(not_her, PL.graves, cam="push", music=-2),
    S.shot(soft, M.farm, cam="down", music=-2, sfx=[("creak", 0.8)], pause=0.5),
    S.shot(lambda c, t, d: M.pit_view(c, [(C["bro"], 560, 1000, 1.6, 0.06)], t, d, "scream"), PL.rays, cam="slam", sfx=[("bow", 0.1), ("hit", "end", 1.0), ("gong", "end")], music=3, pause=1.0, out="bury"),
    S.shot(holes, M.farm, cam="pull", music=2, over=M.count(11, ROSE, y=430, t0=0.6, dur=2.2), pulse=56, pause=0.5),
    S.shot(arrivals, M.farm, cam="slow", music=1, sfx=[("rub2", 0.0)], pause=0.5),
    S.shot(small, PL.concrete, cam="slow", music=0, sfx=[("rub", 0.2)], out="ink"),
    S.shot(lab, PL.office, cam="push", music=0, over=S.words("2008", 230, 370)),
    S.shot(got_away, M.lane, cam="slow", music=2, swell=0.6, sfx=[("groan", 0.6)], out="lid", pause=0.8),
])
