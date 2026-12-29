"""Minamata, Japan, 1956. Accent: the green water.

Sources (checked 12/28/2026): Wikipedia "Minamata disease" (convulsing "dancing" cats from about 1950, crows falling, fish floating dead; first patient a five-year-old girl
examined 21 April 1956, her sister two days later; numb hands and feet, slurred speech; homes disinfected and patients shunned as contagious; the factory hospital's director
fed the wastewater to cats, cat 400 fell ill after 78 days in 1959, the company ordered him to stop and told no one; discharge until 1968; babies born with it,
certified in 1962; methylmercury in the fish and shellfish; more than 17,000 applied for certification, 2,265 certified by 2001).
"""
import math
import random

from .. import ink as I, places as PL, stock as S
from ..ink import brush, g, light, person, shape

SEA = (0.10, 0.88, 0.62)
ACCENT, LEAD = SEA, 0.12
C = {
    "you": dict(hair="short", hair_v=0.05, tone=0.82, top=0.38, jaw=0.98, age=0.35, bags=0.7),
    "wife": dict(hair="long", hair_v=0.04, tone=0.88, top=0.72, jaw=0.86, age=0.25, brow=7, build=0.80),
    "grandpa": dict(hair="bald", hair_v=0.8, tone=0.80, top=0.24, age=1.0, jaw=0.92, build=0.88),
    "doctor": dict(hair="slick", hair_v=0.35, tone=0.84, top=0.92, age=0.7, jaw=0.94, pants=0.5),
    "boss": dict(hair="slick", hair_v=0.06, tone=0.80, top=0.10, jaw=1.04, age=0.5, bags=0.6),
    "boss2": dict(hair="bald", hair_v=0.3, tone=0.78, top=0.14, jaw=1.06, age=0.7),
    "neigh": dict(hair="slick", hair_v=0.05, tone=0.84, top=0.5, jaw=0.9, age=0.4, build=0.85),
}


def from_girl(c, x, y, s, sway=0.0):
    from .goiania import girl
    girl(c, x, y, s, sway)


def one_cat(c, t, d):
    S.cat(c, 540, 1090, 1.5, t, 0.0, eye=None)
    if t > d * 0.55:
        light(c, 540, 930, 420, SEA, 0.6)


def cats(c, t, d):
    u = S.ease(t / (d * 0.45))
    fall = S.ease((t - d * 0.62) / (d * 0.2))
    for k, (x, y, s) in enumerate(((250, 900, 0.62), (820, 960, 0.70), (520, 1060, 0.85), (230, 1370, 1.05), (840, 1420, 1.12))):
        c.save(); c.translate(x, y); c.rotate((1.45 if k % 2 else -1.45) * fall)
        S.cat(c, 0, 0, s, t + k, u * (1 - fall), v=0.20 + 0.06 * (k % 3))
        c.restore()


def floating(c, t, d):
    r = random.Random(9)
    u = S.ease(t / (d * 0.8))
    light(c, 540, 1500, 1200, SEA, 0.6)
    for k in range(26):
        y = r.uniform(180, 1780)
        S.fish(c, r.uniform(40, 1040), y + 420 * (1 - u) * r.uniform(0.5, 1.2), r.uniform(0.55, 1.2) * (1 if k % 2 else -1) * (0.7 + 0.3 * u) or 1, t, k)


def table(c, t, d):
    ppl = [(C["grandpa"], 180, 690, 1.0, 0.04), (C["wife"], 890, 720, 1.05, -0.05), (C["you"], 540, 700, 1.25, 0.02)]
    for who, x, y, s, tl in ppl:
        person(c, who, x, y, s, legs=False, tilt=tl, arms="down", look=((540 - x) / 900, 0.55), **S.mood("happy", S.ease(t / d)))
    shape(c, [(-60, 1230), (1140, 1230), (1240, 1420), (-160, 1420)], g(0.32), 9, smooth=False)
    shape(c, [(-160, 1420), (1240, 1420), (1240, 2000), (-160, 2000)], g(0.12), 9, smooth=False)
    for k, x in enumerate((230, 540, 850)):
        c.save(); c.translate(x, 1310); c.scale(1, 0.34); c.arc(0, 0, 150, 0, 7); c.set_source_rgb(*g(0.9)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(9); c.stroke(); c.restore()
        S.fish(c, x, 1296, 0.82, 0, k)
        light(c, x, 1300, 170, SEA, 0.5)


def sisters(n):
    def f(c, t, d):
        u = S.ease(t / (d * 0.8))
        if n == 1:
            c.save(); c.translate(540, 1290); c.rotate(0.10 * math.sin(t * 9) * u + 0.42 * S.ease((t - d * 0.55) / 0.5)); c.translate(-540, -1290)
            from_girl(c, 540, 780, 0.95); c.restore()
        else:
            from_girl(c, 360, 760, 1.0, 0.10 * math.sin(t * 8))
            if t > d * 0.35:
                from_girl(c, 740, 900, 0.76, 0.12 * math.sin(t * 9 + 1))
        light(c, 540, 1500, 700, SEA, 0.35)
    return f


def hands(c, t, d):
    r = random.Random(int(t * 15))
    light(c, 540, 1750, 1000, SEA, 0.55)
    for sx in (-1, 1):
        jx, jy = r.uniform(-14, 14), r.uniform(-14, 14)
        I.limb(c, [(540 + sx * 420, 2000), (540 + sx * 330, 1560), (540 + sx * 225 + jx, 1160 + jy)], 230, 140, g(C["you"]["top"]), 420 + sx, 9)
        c.save(); c.translate(540 + sx * 220 + jx, 1160 + jy); c.rotate(sx * 0.10 + r.uniform(-0.05, 0.05)); c.scale(1, -1); I.hand(c, 0, 0, 0, 0.86, 3.1, sx, 0.45 + r.uniform(-0.2, 0.2), 430 + sx * 9); c.restore()


def twisted(c, t, d):
    r = random.Random(int(t * 12))
    person(c, C["you"], 540, 1420, 2.6, legs=False, opn=1.1, brow=0.8, look=(0, 0), smile=r.uniform(-0.9, 0.7), mouth_open=r.uniform(0.1, 0.9), tilt=r.uniform(-0.05, 0.05), glow=0.4, col=SEA)


def flow(c, t, d):
    r = random.Random(4)
    for k in range(60):
        u = (r.random() + t * r.uniform(0.35, 0.6)) % 1
        x, y = 780 - 60 * u + r.gauss(0, 24 + 120 * u), 1205 + 640 * u ** 1.3
        c.arc(x, y, r.uniform(6, 26) * (0.6 + u), 0, 7); c.set_source_rgb(*(min(1, v + 0.15) for v in SEA)); c.fill()
    light(c, 760, 1330, 520, SEA, 0.9); light(c, 600, 1650, 900, SEA, 0.7)


def feed(c, t, d):
    person(c, C["doctor"], 640, 640, 1.2, legs=False, arms="hold", look=(-0.5, 0.9), tilt=-0.10, **S.mood("calm", S.ease(t / d)))
    shape(c, [(-60, 1230), (1140, 1230), (1240, 1420), (-160, 1420)], g(0.42), 9, smooth=False)
    shape(c, [(-160, 1420), (1240, 1420), (1240, 2000), (-160, 2000)], g(0.16), 9, smooth=False)
    S.cat(c, 280, 1100, 0.86, t, 0.0, v=0.62)
    shape(c, [(470, 1230), (690, 1230), (664, 1310), (496, 1310)], g(0.85), 8, smooth=False)
    c.save(); c.translate(580, 1232); c.scale(1, 0.24); c.arc(0, 0, 110, 0, 7); c.set_source_rgb(*SEA); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(9); c.stroke(); c.restore()
    light(c, 580, 1230, 330, SEA, 0.8)


def cage(c, t, d):
    u = S.ease((t - d * 0.45) / (d * 0.25))
    S.cat(c, 540, 1080, 1.35, t, u, v=0.62)
    light(c, 540, 1100, 520, SEA, 0.5 * u)
    for k in range(9):
        x = 150 + k * 98
        shape(c, [(x - 9, 560), (x + 9, 560), (x + 9, 1500), (x - 9, 1500)], g(0.5), 5, smooth=False, salt=k)
    for y in (560, 1500):
        shape(c, [(110, y - 22), (970, y - 22), (970, y + 22), (110, y + 22)], g(0.42), 8, smooth=False)


def tag(c, t):
    S.words("No. 400", 190, 420)(c, t)
    n = int(min(78, max(0, (t - 0.9) * 44)))
    if t > 0.9:
        S.words(f"DAY {n}", 120, 560, SEA, t0=0.0)(c, 9)


def office(c, t, d):
    for who, x, y, s in ((C["boss2"], 230, 640, 0.95), (C["boss"], 540, 600, 1.05), (C["boss2"], 850, 640, 0.95)):
        person(c, who, x, y, s, legs=False, **S.mood("calm", 0.2))
    shape(c, [(-20, 1030), (1100, 1030), (1180, 1190), (-100, 1190)], g(0.30), 9, smooth=False)
    shape(c, [(-100, 1190), (1180, 1190), (1180, 2000), (-100, 2000)], g(0.12), 9, smooth=False)


def cradle(c, t, d):
    a = 0.16 * math.sin(t * 2.0)
    c.save(); c.translate(540, 1420); c.rotate(a)
    shape(c, [(-330, -260), (330, -260), (250, 60), (-250, 60)], g(0.46), 12)
    shape(c, [(-330, -260), (-330, -520), (-230, -580), (-120, -540), (-120, -260)], g(0.36), 10)
    for k in range(7):
        brush(c, [(-280 + k * 92, -250), (-262 + k * 86, -90), (-222 + k * 74, 50)], 8, g(0.12), salt=k)
    shape(c, [(-130, -262), (60, -330), (280, -300), (320, -250)], g(0.86), 9)
    brush(c, [(-300, 70), (0, 140), (300, 70)], 34, g(0.5), taper=0.1)
    c.restore()
    light(c, 520, 1140, 480, SEA, 0.75)


def drop_fish(c, t, d):
    S.fish(c, 560, 860, 3.1, t, 1)
    r = random.Random(3)
    light(c, 540, 900, 620, SEA, 0.55)
    for k in range(26):
        u = (r.random() + t * r.uniform(0.18, 0.34)) % 1
        x, q = r.uniform(200, 900), r.uniform(12, 36)
        y = 930 + 900 * u ** 1.6
        c.arc(x, y, q, 0, 7); c.set_source_rgb(*g(0.93)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(5); c.stroke()
        c.arc(x - q * 0.3, y - q * 0.3, q * 0.25, 0, 7); c.set_source_rgb(1, 1, 1); c.fill()


SPEC, BEATS = S.episode("minamata", SEA, C["you"], [
    S.shot(one_cat, S.alleyway, cam="push", music=-3, sfx=[("creak", 0.4)], pause=0.45),
    S.shot(cats, S.alleyway, cam="dutch", swell=0.7, music=3, sfx=[("scrape", 0.0)], out="dark"),
    S.empty(S.alleyway, S.fallen(S.crow, 13), cam="up", music=0, sfx=[("slam", 0.4, 0.4), ("slam", 0.9, 0.5), ("slam", 1.3, 0.4)]),
    S.shot(floating, S.water, cam="slow", music=1, shadow=(0, 0, 1.0), pool=(540, 900, 1300, 1.0)),
    S.shot(table, PL.home, cam="push", music=1, out="ink", lurk=dict(x=812, y=548, s=0.44, clip=[(725, 420), (895, 420), (895, 690), (725, 690)], v=0.75)),
    S.shot(sisters(1), PL.hallway, cam="slow", music=-4, sfx=[("rub", 0.2)], pause=0.5),
    S.shot(sisters(2), PL.hallway, cam="left", music=-3, pause=0.5, out="bloom", at=(540, 1100)),
    S.shot(hands, PL.rays, cam="shake", pulse=62, music=2),
    S.shot(twisted, PL.rays, cam="crash", pitch=10.5, pulse=66, music=3, sfx=[("bow", 0.0)], pool=(540, 700, 850, 0.7)),
    S.crowd({k: C[k] for k in ("neigh", "grandpa", "wife", "boss2")}, "stare", S.alleyway, cam="push", music=0, y0=760, rows=4, dy=190, n0=6, out="doors"),
    S.shot(flow, S.bay, cam="down", music=2, sfx=[("rub2", 0.0)], shadow=(0, 0, 1.0), pool=(540, 1000, 1400, 1.3)),
    S.shot(feed, PL.office, cam="slow", music=-1, calm=True),
    S.shot(cage, PL.office, cam="push", over=tag, pulse=58, music=2, pause=0.5),
    S.shot(office, PL.office, fg=S.behind(x=800, y=1340, s=1.7), cam="right", music=0, calm=True),
    S.face(C["boss"], "calm", PL.office, look=(0, 0), hush=0.8, cam="crash", sfx=[("hit", 0.0, 1.1), ("gong", 0.0)], music=4, pause=0.9),
    S.one(C["you"], "happy", PL.home, y=760, s=1.35, arms="hold", look=(0, 0.6), music=-5, cam="slow", extra=lambda c, t, d: (S.fish(c, 540, 1290, 1.15, 0, 1), light(c, 540, 1290, 380, SEA, 0.8)), out="lid"),
    S.shot(flow, S.bay, cam="push", swell=0.8, music=4, shadow=(0, 0, 1.0), pool=(540, 1000, 1400, 1.0), sfx=[("engine", 0.0)]),
    S.shot(cradle, PL.home, cam="slow", music=-5, sfx=[("creak", 0.0), ("creak", 1.2)], pool=(540, 900, 900, 0.7), pause=0.6, out="bury"),
    S.shot(drop_fish, PL.rays, cam="slow", music=1, pool=(540, 900, 900, 0.7)),
    S.crowd(C, "sick", S.alleyway, cam="pull", swell=0.8, music=3, out="drop", pause=0.7, over=S.words("17,000", 280, 420)),
], first="eye")
