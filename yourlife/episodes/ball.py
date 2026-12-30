"""Joe Ball, Elmendorf, Texas, 1938. Accent: swamp green. Second person = Hazel Brown (not named in the video).

Sources (checked 12/30/2026): Wikipedia "Joe Ball" (the Sociable Inn, a pond with five alligators, people paid to see them, above all at feeding time; Hazel Brown fell for a customer and wanted to stop working for him; the handyman
Wheeler led the police to both women, two years as an accessory; his wife's disappearance was wrongly blamed on him; the alligators went to the San Antonio Zoo; only two murders proven); crimelibrary.org "Joe Ball" 3 and 4 (a hole
behind the bar, cemented, a ten-foot fence, one big and four small, Saturdays; Minnie Gotthardt gone in summer 1937, he said she had left town; his wife lost an arm in a car crash in January 1938 and rumours blamed an alligator, gone in
April; the barrel behind his sister's barn; he asked to close up first; the "NO SALE" button); txtruecrimeblog (Maiya Beeson, after Texas Monthly and the San Antonio papers: Minnie left all her clothes behind; barrel reported on 23
September 1938, gone the next day; Hazel threatened to tell the police about Minnie; a bluff near the San Antonio River; digging near Ingleside 27 September to 14 October; no human remains in the pool).
The alligator story is told as what it is: a rumour that nobody could prove. His death is said, not shown.
"""
import math
import random

from .. import crime as X, hunt as HU, ink as I, kit as KT, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (0.16, 0.90, 0.40)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="long", hair_v=0.42, tone=0.90, top=0.62, jaw=0.84, age=0.0, brow=7, build=0.82, collar=False),
    "wife": dict(hair="long", hair_v=0.08, tone=0.86, top=0.34, jaw=0.88, age=0.2, bags=0.9, brow=8, build=0.84),
    "min": dict(hair="long", hair_v=0.24, tone=0.84, top=0.20, jaw=0.98, age=0.4, bags=1.0, brow=9, build=1.0, collar=False),
    "boy": dict(hair="slick", hair_v=0.16, tone=0.86, top=0.44, jaw=1.0, age=0.1, brow=10),
    "dep": dict(hair="short", hair_v=0.10, tone=0.80, top=0.52, pants=0.12, jaw=1.06, age=0.4, bags=0.9),
    "dep2": dict(hair="short", hair_v=0.2, tone=0.76, top=0.46, pants=0.12, jaw=1.0, age=0.5, mustache=True),
    "man": dict(hair="bald", hair_v=0.5, tone=0.78, top=0.30, jaw=0.94, age=0.9, bags=1.2, stubble=True),
    "handy": dict(hair="short", hair_v=0.08, tone=0.70, top=0.20, pants=0.16, jaw=0.94, age=0.6, bags=1.4, stubble=True, build=0.92),
}
K = "ball"
WATER = ((300, 1300, 0.62, 1), (800, 1380, 0.66, -1), (420, 1480, 0.78, 1), (820, 1570, 0.72, -1), (300, 1640, 0.9, 1))


def five(c, t, d):
    for k, (x, y, s, f) in enumerate(WATER):
        u = S.ease((t - d * 0.10 * k) / (d * 0.25))
        if u > 0:
            c.save(); c.rectangle(-200, -200, 1500, 200 + y + 44 * s); c.clip(); X.gator(c, x, y + 90 * (1 - u), s, t, f, COL, u); c.restore()


def dresses(c, t, d):
    shape(c, [(120, 560), (960, 560), (960, 584), (120, 584)], g(0.55), 7, smooth=False)
    for k, (x, v, L) in enumerate(((250, 0.86, 560), (440, 0.34, 640), (640, 0.60, 520), (830, 0.18, 600))):
        w = 6 * math.sin(t * 1.2 + k)
        c.arc(x, 602, 20, math.pi * 0.9, math.pi * 2.3); c.set_source_rgb(*g(0.85)); c.set_line_width(8); c.stroke(); brush(c, [(x - 66, 668), (x, 622), (x + 66, 668)], 13, g(0.7), taper=0.05)
        shape(c, [(x - 30, 642), (x - 74, 672), (x - 56, 820), (x - 112 + w, 660 + L), (x + 112 + w, 660 + L), (x + 56, 820), (x + 74, 672), (x + 30, 642), (x, 676)], g(v), 9, salt=k)
        for q in range(4):
            brush(c, [(x - 36 + q * 24, 830), (x - 50 + q * 34 + w * 0.6, 830 + L * 0.35), (x - 78 + q * 52 + w, 640 + L)], 5, g(v * 0.4), salt=q + k * 5)
    for q in (-1, 1):
        shape(c, [(540 + q * 60 - 44, 1440), (540 + q * 60 + 30, 1440), (540 + q * 60 + 52, 1470), (540 + q * 60 + 52, 1490), (540 + q * 60 - 48, 1490)], g(0.10), 7)


def pours(c, t, d):
    person(c, C["you"], 540, 700, 1.25, legs=False, look=(0.4 * math.sin(t), 0.5), **S.mood("calm", 0.5)); M.counter(c, 1200)
    for k, x in enumerate((300, 560, 800)):
        X.beer(c, x, 1350, 0.95 if k != 1 else 1.1)


def boss(c, t, d):
    HU.figure(c, K, 540, 740, 1.22, q=0.22 * S.ease(t / d), lit=False, legs=False); M.counter(c, 1200); X.beer(c, 840, 1340, 0.9)


def look_in(c, t, d):
    for k, x in enumerate((140, 400, 680, 940)):
        person(c, C[("boy", "wife", "man", "dep2")[k]], x, 1010 + 40 * (k % 2), 0.98, "back", tilt=0.03 * math.sin(t + k))


def feeding(c, t, d):
    u = S.ease((t - d * 0.30) / 0.25) * (1 - 0.25 * S.ease((t - d * 0.7) / 0.3))
    c.save(); c.rectangle(-300, -300, 1800, 300 + 1390); c.clip(); X.gator(c, 660, 1270 - 90 * u, 1.45, t, 1, None, 0, jaw=0.15 + 0.95 * u); c.restore()
    r = random.Random(int(t * 12))
    for k in range(int(26 * u)):
        a = r.uniform(-2.7, -0.4); q = r.uniform(80, 420); c.arc(470 + math.cos(a) * q, 1400 + math.sin(a) * q * 0.8, r.uniform(4, 13), 0, 7); c.set_source_rgb(*g(0.9)); c.fill()


def one_arm(c, x, y, s, m="calm", u=0.5, look=(0, 0), legs=True):
    c.save(); c.rectangle(x - 600, y - 800, 600 + 126 * s, 2600); c.clip(); person(c, C["wife"], x, y, s, look=look, legs=legs, **S.mood(m, u)); c.restore()
    if not I.HIDE[0]:
        c.save(); c.translate(x, y); c.scale(s, s); shape(c, [(100, 30), (146, 62), (164, 130), (150, 232), (112, 240), (104, 140)], g(0.30), 8); brush(c, [(116, 206), (134, 212), (152, 206)], 9, g(0.95)); c.restore()


def whisper(c, t, d):
    person(c, C["man"], 170, 720, 0.86, look=(0.9, 0.2), **S.mood("fear", 0.3)); person(c, C["dep2"], 930, 720, 0.86, look=(-0.9, 0.2), **S.mood("fear", 0.3)); one_arm(c, 540, 860, 1.12, look=(0, 0.5) if t < d * 0.6 else (0, 0))


def she_fades(c, t, d):
    c.push_group(); one_arm(c, 540, 830, 1.1, "sick", 0.3); c.pop_group_to_source(); c.paint_with_alpha(1 - 0.96 * S.ease((t - d * 0.3) / (d * 0.5)))


def asks(c, t, d):
    HU.figure(c, K, 540, 720, 1.1, q=0.26 * S.ease((t - d * 0.4) / 0.6), lit=False, legs=False); M.counter(c, 1190); person(c, C["dep2"], 200, 1180, 1.25, "back"); person(c, C["man"], 900, 1210, 1.2, "back")


def barrel(c, t, d):
    X.drum(c, 540, 1150, 0.95, open_=False)
    r = random.Random(3)
    for k in range(26):
        a, q = r.uniform(0, 6.28) + t * r.uniform(-2.2, 2.2), r.uniform(120, 390); S.fly(c, 540 + math.cos(a) * q, 860 + math.sin(a * 1.3) * q * 0.7, r.uniform(0.45, 0.8), a, False)


def ring(c, t, d):
    c.save(); c.translate(540, 1500); c.scale(1, 0.32); c.arc(0, 0, 210, 0, 7); c.restore(); c.set_source_rgb(*g(0.02)); c.fill_preserve(); c.set_source_rgb(*g(0.45)); c.set_line_width(12); c.stroke()
    for k, (w, x) in enumerate((("dep", 270), ("dep2", 810))):
        M.cop(c, C[w], x, 790 + 20 * k, 1.05, "fear", 0.4, X.stetson, look=(0.4 if k == 0 else -0.4, 0.95))


def take_in(c, t, d):
    HU.figure(c, K, 540, 770, 1.12, q=0.20 * S.ease((t - d * 0.5) / 0.5), lit=False); M.cop(c, C["dep"], 190, 860, 1.05, "calm", 0.5, X.stetson, look=(0.8, -0.1)); M.cop(c, C["dep2"], 890, 870, 1.05, "calm", 0.5, X.stetson, look=(-0.8, -0.1))


def no_sale(c, t, d):
    M.counter(c, 1240); X.register(c, 540, 960, 1.12, "NO SALE", COL if t > d * 0.5 else None, S.ease((t - d * 0.45) / 0.12))


def hat_left(c, t, d):
    M.counter(c, 1190); c.save(); c.translate(540, 1395); c.scale(1.5, 1.5)
    shape(c, [(-92, -110), (-94, -196), (-58, -236), (-14, -206), (14, -206), (58, -236), (94, -196), (92, -110), (0, -94)], g(0.56), 6); shape(c, [(-93, -146), (0, -128), (93, -146), (93, -112), (0, -94), (-93, -112)], g(0.06), 4, smooth=False)
    shape(c, [(-190, -112), (-110, -106), (0, -96), (110, -106), (190, -112), (150, -78), (0, -62), (-150, -78)], g(0.50), 6); c.restore()


def talks(c, t, d):
    person(c, C["handy"], 540, 700, 1.3, legs=False, look=(0, 0.8) if t < d * 0.55 else (0.05, 0), **S.mood("fear", 0.35)); M.counter(c, 1210); M.cop(c, C["dep"], 170, 1130, 1.3, "calm", 0.5, X.stetson, facing="back", legs=False)


def spot(x, y, u, w=250):
    def f(c):
        light(c, x, y, 560, COL, 0.9 * u); c.save(); c.translate(x, y); c.scale(1, 0.34); c.arc(0, 0, w, 0, 7); c.restore(); c.set_source_rgb(*g(0.015)); c.fill_preserve(); c.set_source_rgb(*g(0.3)); c.set_line_width(12); c.stroke()
    return f


def hill(c, t, d):
    shape(c, [(-80, 1330), (240, 1180), (600, 1130), (900, 1190), (1160, 1300), (1160, 2000), (-80, 2000)], g(0.17), 9); u = S.ease((t - d * 0.45) / 0.3)
    person(c, C["handy"], 250, 830, 0.84, look=(0.6, 0.9), **S.mood("sick", 0.4)); M.cop(c, C["dep"], 830, 830, 0.86, "fear", 0.5 * u, X.stetson, look=(-0.5, 0.9), lamp=True); spot(540, 1500, u)(c)


def digging(c, t, d):
    for k, (w, x) in enumerate((("dep", 230), ("dep2", 850))):
        a = 0.16 * math.sin(t * 2.6 + 1.5 * k); M.cop(c, C[w], x, 820, 0.98, "calm", 0.5, X.stetson, tilt=a, look=(0.5 if k == 0 else -0.5, 0.95)); X.shovel(c, x + (130 if k == 0 else -130), 1240 + 40 * math.sin(t * 2.6 + 1.5 * k), 0.8, (-0.35 if k == 0 else 0.35) + a)
    spot(540, 1480, S.ease((t - d * 0.6) / 0.4), 300)(c)
    for q in (-1, 1):
        shape(c, [(540 + q * 330, 1540), (540 + q * 420, 1420), (540 + q * 560, 1390), (540 + q * 640, 1550)], g(0.45), 9)


def left_town(c, t, d):
    one_arm(c, 540, 830, 1.12, "happy", 0.5 * S.ease((t - d * 0.4) / 0.5)); M.suitcase(c, 300, 1560, 1.3, 0.5)


def close_gator(c, t, d):
    c.save(); c.rectangle(-300, -300, 1800, 300 + 1210); c.clip(); X.gator(c, 700, 1110, 1.75, t, 1, COL, 0.5 + 0.5 * S.ease(t / d)); c.restore()


def zoo(c, t, d):
    c.save(); c.rectangle(-300, -300, 1800, 300 + 1500); c.clip(); X.gator(c, 640, 1420, 1.35, t, 1, COL, 1.0); c.restore()


def sign(c, t):
    shape(c, [(250, 420), (830, 420), (830, 610), (250, 610)], g(0.93), 11, smooth=False); KT.text(c, "SAN ANTONIO ZOO", 540, 552, 82, g(0.04), "Anton", bold=False)


SPEC, BEATS = S.episode("ball", COL, C["you"], [
    S.shot(five, X.pond, cam="slow", music=0, calm=True, sfx=[("drops", 0.0), ("bow", 0.8)]),
    S.shot(dresses, PL.home, cam="push", music=-1, calm=True, sfx=[("gong_soft", "end")], pause=0.6),
    S.shot(pours, X.saloon, cam="slow", music=-4),
    S.shot(boss, X.saloon, cam="push", music=-3),
    S.shot(look_in, X.pond, cam="slow", music=-3, sfx=[("drops", 0.2)]),
    S.shot(feeding, X.pond, cam="crash", music=1, calm=True, sfx=[("drag", 0.3), ("slam", 0.9, 0.4)], out="ink", pause=0.5),
    S.shot(whisper, X.saloon, cam="slow", music=-2, sfx=[("creak", 0.5)]),
    S.shot(she_fades, X.saloon, cam="slow", music=-2, sfx=[("groan", 0.4)], pause=0.5),
    S.shot(X.two(C["you"], C["boy"], "happy", "happy"), S.pasture, cam="slow", music=-4),
    S.shot(X.at(0.60, X.with_him(K, C["you"], "fear", 0.3, side=1), X.him(K, x=740, y=790, s=1.1, q=0.1)), X.saloon, cam="push", music=0, sfx=[("gong_soft", "end")], out="shut", pause=0.7),
    S.shot(asks, X.saloon, cam="slow", music=-3),
    S.shot(barrel, M.farm, cam="push", music=0, calm=True, sfx=[("rub2", 0.0)]),
    S.shot(ring, M.farm, cam="slow", music=-1, sfx=[("creak", 0.4)]),
    S.shot(take_in, X.saloon, cam="slow", music=-1, pulse=56),
    S.shot(no_sale, X.saloon, cam="push", music=1, calm=True, sfx=[("creak", 0.3)], pause=0.6),
    S.empty(X.saloon, hat_left, cam="slow", music=-6, calm=True, hush=0.9, flicker=0.2, sfx=[("gong_soft", "end")], out="dark", pause=0.8),
    S.shot(talks, PL.office, cam="push", music=-3),
    S.shot(hill, S.lake, cam="slam", music=3, sfx=[("hit", "end", 1.1), ("gong", "end")], pool=(540, 1000, 1300, 1.4), pause=1.0),
    S.shot(digging, X.beach, cam="slow", music=0, sfx=[("drag", 0.4), ("drag", 1.6)], out="bury", pause=0.5),
    M.close(K, COL, q=(0.0, 1.0), music=3, sfx=[("bow", 0.6)], out="eye"),
    S.shot(left_town, X.platform, cam="slow", music=-3, sfx=[("engine", 0.3)], pause=0.6),
    S.shot(close_gator, S.water, cam="push", music=1, calm=True, sfx=[("rub", 0.2), ("gong_soft", "end")], pause=0.8),
    S.shot(zoo, X.pond, cam="pull", music=0, calm=True, fg=M.f_bars, over=sign, sfx=[("door", 1.8)], out="bars", pause=0.9),
])
