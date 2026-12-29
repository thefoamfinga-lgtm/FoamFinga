"""Donora, Pennsylvania, 26 to 31 October 1948. Accent: the yellow fog.

Sources (checked 12/28/2026): Wikipedia "1948 Donora smog" (zinc works and steel mill, 20 dead during it, about 50 more within a month, firefighters ran out of oxygen,
plants shut down Sunday 6 am and restarted the next morning, rain on Sunday, death rates still higher ten years later); Smithsonian "A Darkness in Donora" and
"Deadly Donora Smog" (couldn't see their own feet; parade as "shadows"; players ran because nobody could see the ball; yellow fog; caskets ran out);
KUER, a survivor (names called over the P.A., "wanted home", some found their family dead; undertakers ran out of caskets); Atlas Obscura (hotel basement as morgue).
"""
import math
import random

from .. import elevator as lift, ink as I, places as PL, stock as S
from ..ink import brush, g, light, person, shape

FOG = (0.93, 0.80, 0.12)
ACCENT, LEAD = FOG, 0.12
C = {
    "you": dict(hair="short", hair_v=0.12, tone=0.82, top=0.34, jaw=1.0, age=0.35, bags=0.8),
    "wife": dict(hair="long", hair_v=0.28, tone=0.88, top=0.75, jaw=0.84, age=0.3, brow=8, build=0.82),
    "miner": dict(hair="bald", hair_v=0.4, tone=0.76, top=0.22, jaw=1.08, age=0.7, stubble=True, bags=1.1),
    "fire1": dict(hair="slick", hair_v=0.1, tone=0.82, top=0.12, jaw=1.04, age=0.5, mustache=True),
    "kid": dict(hair="short", hair_v=0.3, tone=0.9, top=0.6, jaw=0.86, age=0.0, bags=0.2, build=0.78),
    "old": dict(hair="slick", hair_v=0.8, tone=0.86, top=0.45, age=1.0, long=1.05, jaw=0.92, bags=1.4),
}


def fog(y0, y1, n=40, a=0.42, lit=0.6):
    def f(c, t, d):
        S.mist(c, t, y0, y1, 0.72, n, a=a)
        light(c, 540, (y0 + y1) / 2, 1000, FOG, lit)
    return f


def creep(c, t, d):
    u = S.ease(t / d)
    S.mist(c, t, 1150 - 420 * u, 1500, 0.72, int(12 + 34 * u), a=0.42)
    light(c, 540, 1350, 900, FOG, 0.55 * u)


def feet(c, t, d):
    person(c, C["you"], 540, 780, 1.22, look=(0, 0.95), tilt=0.05, **S.mood("fear", S.ease(t / d)))
    fog(1080, 1900, 60, 0.5)(c, t, d)


def ghost(c, x, y, s, kind, t, k, v=0.05):
    """A costume, as a shadow in the fog."""
    c.save(); c.translate(x, y + 10 * math.sin(t * 4 + k * 2)); c.rotate(0.05 * math.sin(t * 2 + k)); c.scale(s, s)
    c.set_source_rgb(*g(v))
    def p(pts, sm=True):
        I.trace(c, I.curve(pts) if sm else pts); c.fill()
    if kind == 0:                                             # sheet ghost
        p([(0, -260), (80, -230), (110, -120), (130, 80), (170, 420), (90, 380), (40, 430), (-30, 385), (-90, 430), (-170, 400), (-130, 80), (-110, -120), (-80, -230)])
        for sx in (-1, 1):
            c.arc(sx * 34, -150, 17, 0, 7); c.set_source_rgb(*g(0.85)); c.fill()
        c.set_source_rgb(*g(v))
    elif kind == 1:                                           # witch
        p([(0, -470), (64, -250), (170, -226), (0, -200), (-170, -226), (-64, -250)], False)
        c.arc(0, -170, 66, 0, 7); c.fill(); p([(-50, -120), (50, -120), (150, 420), (-150, 420)], False)
        c.set_line_width(18); c.move_to(-150, -180); c.line_to(-190, 420); c.stroke()
    elif kind == 2:                                           # horns
        c.arc(0, -170, 74, 0, 7); c.fill()
        for sx in (-1, 1):
            p([(sx * 30, -220), (sx * 90, -330), (sx * 74, -196)], False)
        p([(-60, -110), (60, -110), (130, 60), (90, 430), (20, 430), (0, 200), (-20, 430), (-90, 430), (-130, 60)])
    else:                                                     # pumpkin head
        p([(0, -290), (120, -270), (150, -170), (110, -80), (0, -64), (-110, -80), (-150, -170), (-120, -270)])
        p([(-44, -70), (44, -70), (110, 80), (80, 430), (-80, 430), (-110, 80)])
        c.set_source_rgb(*FOG)
        for sx in (-1, 1):
            p([(sx * 30, -160), (sx * 84, -160), (sx * 56, -210)], False)
        p([(-70, -130), (70, -130), (40, -100), (-40, -100)], False)
    c.restore()


def parade(near):
    def f(c, t, d):
        n = 9 if not near else 4
        for k in range(n):
            s = 0.62 + 0.06 * (k % 3) if not near else 1.35
            x = ((k * (1300 / n) + t * (70 if not near else 150)) % 1500) - 200
            ghost(c, x, (1080 + 60 * (k % 3)) if not near else 1080, s, (k * 3 + k // 4) % 4, t, k, 0.22 - 0.06 * (k % 3) if not near else 0.04)
        S.mist(c, t, 760, 1700, 0.72, 44 if not near else 30, a=0.36)
        light(c, 540, 1000, 1100, FOG, 0.75)
    return f


def game(c, t, d):
    r = random.Random(6)
    for k in range(9):
        x, y, s = r.uniform(40, 1040), r.uniform(980, 1330), 0
        s = 0.5 + (y - 980) / 520
        x += 34 * math.sin(t * 3 + k)
        c.save(); c.translate(x, y); c.scale(s, s); c.rotate(r.uniform(-0.2, 0.2)); c.set_source_rgb(*g(0.05 + 0.1 * (1 - s)))
        I.trace(c, I.curve([(0, -230), (74, -200), (84, -120), (40, -76), (-40, -76), (-84, -120), (-74, -200)])); c.fill()
        I.trace(c, I.curve([(-60, -84), (60, -84), (170, -40), (170, 30), (104, 60), (90, 230), (-90, 230), (-104, 60), (-170, 30), (-170, -40)])); c.fill()
        for sx in (-1, 1):
            I.limb(c, [(sx * 44, 210), (sx * (74 + 30 * math.sin(t * 9 + k)), 360), (sx * 60, 500)], 70, 44, g(0.05 + 0.1 * (1 - s)), 0, 0)
        c.restore()
    u = (t / d) % 1
    c.save(); c.translate(120 + 840 * u, 760 - 260 * math.sin(3.14 * u)); c.rotate(t * 7); c.scale(1, 0.6)
    c.arc(0, 0, 44, 0, 7); c.set_source_rgb(*g(0.1)); c.fill(); c.restore()
    S.mist(c, t, 640, 1600, 0.74, 26, a=0.34)
    light(c, 540, 980, 1100, FOG, 0.75)


def horn(c, t, d):
    shape(c, [(500, 900), (560, 900), (580, 2000), (480, 2000)], g(0.2), 9, smooth=False)
    k = 1 + 0.02 * math.sin(t * 50)
    c.save(); c.translate(560, 760); c.scale(k, k)
    shape(c, [(180, -60), (60, -84), (-160, -190), (-330, -300), (-360, 0), (-330, 300), (-160, 190), (60, 84), (180, 60)], g(0.55), 12)
    c.save(); c.translate(-336, 0); c.scale(0.34, 1); c.arc(0, 0, 300, 0, 7); c.set_source_rgb(*g(0.08)); c.fill_preserve(); c.set_source_rgb(*g(0.8)); c.set_line_width(26); c.stroke()
    c.arc(0, 0, 90, 0, 7); c.set_source_rgb(*g(0.4)); c.fill(); c.restore()
    c.restore()
    for q in range(3):
        u = (t * 1.1 + q / 3) % 1
        c.save(); c.translate(180 - 200 * u, 760); c.scale(0.45, 1); c.arc(0, 0, 240 + 340 * u, 2.2, 4.1); c.set_source_rgba(*FOG, 0.9 * (1 - u)); c.set_line_width(20); c.stroke(); c.restore()
    S.mist(c, t, 1200, 1900, 0.72, 26, a=0.4)


def late(c, t, d):
    S.lying(c, C["wife"], 170, 1560, 1.2, 1)
    if t > d * 0.30:
        person(c, C["you"], 740, 720, 0.98, look=(-0.3, 0.8), **S.mood("fear", S.ease((t - d * 0.3) / (d * 0.5))))


def tank(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    shape(c, [(-54, -150), (-30, -206), (30, -206), (54, -150), (54, 220), (-54, 220)], g(0.62), 8)
    shape(c, [(-20, -250), (20, -250), (20, -200), (-20, -200)], g(0.3), 6, smooth=False)
    brush(c, [(-54, -90), (0, -84), (54, -90)], 9);
    S.K.text(c, "O2", 0, 50, 62, g(0.05), "Anton", bold=False)
    c.restore()


def firemen(c, t, d):
    b = 10 * abs(math.sin(t * 6))
    for who, x, y, s in ((C["miner"], 800, 720, 1.1), (C["fire1"], 330, 760, 1.32)):
        person(c, who, x, y + b, s, arms="hold", look=(0.2, 0.1), **S.mood("fear", 0.5))
        shape(c, [(x - 150 * s, y - 300 * s + b), (x - 100 * s, y - 380 * s + b), (x, y - 420 * s + b), (x + 100 * s, y - 380 * s + b), (x + 150 * s, y - 300 * s + b), (x, y - 330 * s + b)], g(0.10), 8)
        tank(c, x, y + 470 * s + b, 1.0 * s)
    fog(1200, 1800, 26, 0.36, 0.4)(c, t, d)


def gauge(c, t, d):
    u = S.ease(t / (d * 0.75))
    c.arc(540, 800, 380, 0, 7); c.set_source_rgb(*g(0.92)); c.fill_preserve(); c.set_source_rgb(*g(0.3)); c.set_line_width(46); c.stroke()
    for k in range(11):
        a = math.pi * (0.80 + 1.4 * k / 10)
        c.move_to(540 + math.cos(a) * 270, 800 + math.sin(a) * 270); c.line_to(540 + math.cos(a) * 336, 800 + math.sin(a) * 336)
        c.set_source_rgb(*(FOG if k < 2 else I.INK)); c.set_line_width(24 if k < 2 else 12); c.stroke()
    a = math.pi * (0.80 + 1.4 * (0.8 * (1 - u)))
    brush(c, [(540 - math.cos(a) * 60, 800 - math.sin(a) * 60), (540 + math.cos(a) * 150, 800 + math.sin(a) * 150), (540 + math.cos(a) * 300, 800 + math.sin(a) * 300)], 24, taper=0.15)
    c.arc(540, 800, 34, 0, 7); c.set_source_rgb(*I.INK); c.fill()
    S.K.text(c, "OXYGEN", 540, 1010, 78, g(0.05), "Anton", bold=False)


def shelves(c, t, d):
    left = 9 - int(t / (d * 0.8) * 9.99)
    for k in range(9):
        x, y, s = 210 + (k % 3) * 330, 760 + (k // 3) * 300, 0.62
        shape(c, [(x - 160, y + 74), (x + 160, y + 74), (x + 160, y + 92), (x - 160, y + 92)], g(0.4), 5, smooth=False)
        if k < left:
            S.casket(c, x, y, s, 0.6)


def morgue(c, t, d):
    for k in range(12):
        q = k // 2
        S.sheeted(c, 270 + (k % 2) * 540, 780 + q * 235, 0.52 + 0.12 * q)


def works(c, t, d):
    for k, (x, h) in enumerate(((120, 560), (260, 640), (400, 600), (690, 700), (850, 620), (990, 660))):
        S.smoke(c, x, 1130 - h, 60, 620, t, 0.7, 14, k + 3, 0.5, 0.45)
    light(c, 540, 1130, 900, FOG, 0.7 + 0.1 * math.sin(t * 6))


def die(c, t, d):
    light(c, 540, 1130, 900, FOG, 0.8 * (1 - S.ease(t / (d * 0.7))))
    creep(c, d, d)


def tally(c, t):
    S.words("20", 420, 480)(c, t)
    if t > 1.5:
        S.words("+ 50", 200, 720, FOG, t0=1.5)(c, t)


SPEC, BEATS = S.episode("donora", FOG, C["you"], [
    S.empty(S.mill, creep, cam="slow", music=-1, sfx=[("bow", 0.3)]),
    S.group([(C["miner"], 190, 700, 1.0, 0.04), (C["kid"], 880, 820, 0.86, -0.03), (C["wife"], 740, 780, 1.15, -0.05), (C["you"], 380, 800, 1.28, 0.05)], "happy", S.street, extra=fog(1150, 1800, 30, 0.36), cam="push"),
    S.empty(S.mill, works, cam="up", sfx=[("rub2", 0.0)], music=1, shadow=(0, 0, 1.0), pool=(540, 800, 1400, 1.2)),
    S.shot(feet, S.street, cam="down", music=0, out="bloom", at=(540, 1400)),
    S.shot(parade(0), S.street, cam="left", music=1, shadow=(0, 0, 1.0), sfx=[("whisper:trick or treat. trick or treat.", 0.4)]),
    S.shot(parade(1), S.street, cam="slow", music=2, shadow=(0, 0, 1.0), pause=0.5),
    S.shot(game, S.pasture, cam="right", music=1, shadow=(0, 0, 1.0), pool=(540, 900, 1400, 0.9)),
    S.shot(horn, S.mill, cam="push", music=0, pool=(540, 900, 1200, 0.6), calm=True),
    S.shot(late, PL.home, hush=0.7, cam="dutch", sfx=[("gong_soft", 0.0)], music=-3, pause=0.8, out="ink"),
    S.shot(firemen, S.alleyway, cam="shake", pulse=72, music=3),
    S.shot(gauge, PL.rays, cam="slow", pulse=80, swell=0.8, music=4, pool=(540, 800, 900, 0.5), out="dark"),
    S.shot(shelves, S.cellar, cam="slow", sfx=[("slam", 0.5, 0.4), ("slam", 1.2, 0.5)], music=1, pool=(540, 900, 1100, 0.9)),
    S.shot(morgue, S.cellar, cam="pull", music=-2, sfx=[("rub", 0.2)], pause=0.5, lurk=dict(x=540, y=560, s=0.24, v=0.75), pool=(540, 700, 1100, 1.4), out="lid"),
    S.empty(S.mill, works, hush=0.8, cam="slam", sfx=[("hit", 0.0, 1.2), ("engine", 0.0)], music=5, pause=1.0, shadow=(0, 0, 1.0), pool=(540, 800, 1400, 1.2)),
    S.empty(S.mill, die, cam="pull", music=0, shadow=(0, 0, 1.0), sfx=[("door", 0.9)]),
    S.face(C["you"], "wake", S.street, look=(0, -0.5), over=lambda c, t: S.rain(c, t), cam="slow", music=-4, sfx=[("drops", 0.0)], out="doors"),
    S.empty(PL.graves, cam="slow", over=tally, music=-2, pulse=46, pause=0.6, pool=(540, 800, 1300, 1.5)),
    S.empty(S.mill, works, cam="push", sfx=[("slam", 0.0), ("engine", 0.3)], swell=0.8, music=4, shadow=(0, 0, 1.0), pool=(540, 800, 1400, 1.2), out="burn", pause=0.6),
    S.group([(C["old"], 540, 640, 1.0, 0.10), (C["miner"], 210, 820, 1.2, 0.14), (C["wife"], 870, 820, 1.2, -0.14)], "sick", S.street, look=(0, 0), extra=fog(1300, 1850, 20, 0.3, 0.4), cam="pull", music=0, out="drop", pause=0.7),
], outside=lift.fog, first="bury")
