"""Halifax, Canada, 6 December 1917. Accent: the burning ship.

Sources (checked 12/28/2026): Wikipedia "Halifax Explosion" (collision about 8:45 at about one knot; fire about 20 minutes, people gathered in streets and at
windows; TNT, picric acid, benzol, guncotton; 9:04:35; hundreds blinded by window glass, 249 eyes removed; wave up to 18 m / 59 ft; 1,782 named victims; 16 inches
of snow the next day; the last body found in summer 1919); Canadian Encyclopedia (children on their way to school watched); Maritime Museum of the Atlantic
(the dispatcher turned back to send "Guess this will be my last message. Good-bye boys."); University of Houston, Engines no. 3123 (anchor landed two miles away).
"""
import math
import random

from .. import elevator as lift, ink as I, places as PL, stock as S
from ..ink import brush, g, light, person, shape

GLOW = (1.0, 0.58, 0.14)
ACCENT, LEAD = GLOW, 0.12
C = {
    "you": dict(hair="long", hair_v=0.16, tone=0.88, top=0.7, jaw=0.84, age=0.25, brow=8, build=0.84, pants=0.6),
    "clerk": dict(hair="slick", hair_v=0.10, tone=0.84, top=0.30, jaw=0.98, age=0.5, mustache=True, bags=0.9),
    "kid1": dict(hair="short", hair_v=0.25, tone=0.9, top=0.4, jaw=0.86, age=0.0, bags=0.1, build=0.8),
    "kid2": dict(hair="long", hair_v=0.10, tone=0.9, top=0.65, jaw=0.84, age=0.0, bags=0.1, build=0.76),
    "man": dict(hair="bald", hair_v=0.3, tone=0.80, top=0.24, jaw=1.06, age=0.7, stubble=True),
    "man2": dict(hair="short", hair_v=0.08, tone=0.78, top=0.46, jaw=1.0, age=0.4),
    "old": dict(hair="slick", hair_v=0.7, tone=0.86, top=0.2, age=1.0, long=1.04, jaw=0.92),
}


def touch(c, t, d):
    u = min(1.0, t / (d * 0.62)); u = 1 - (1 - u) ** 2
    j = 7 * math.sin(t * 40) * math.exp(-max(0, t - d * 0.6) * 4) * (t > d * 0.6)
    S.ship(c, 1150 - 370 * u + j, 1010, 0.86, -1, 0.42)
    S.ship(c, -60 + 330 * u + j, 1130, 1.02, 1, 0.28)


def burning(s=1.0, x=540, y=1120):
    def f(c, t, d):
        S.smoke(c, x + 30, y - 220 * s, 130 * s, 1100, t, 0.16, 40, a=0.6)
        S.ship(c, x, y, 1.05 * s, 1, 0.24)
        S.fire(c, x + 40 * s, y - 70 * s, 520 * s, 420 * s * (0.6 + 0.4 * S.ease(t / d)), t, GLOW)
        light(c, x, y + 160 * s, 520 * s, GLOW, 0.5)
    return f


def kids(c, t, d):
    burning(0.62, 560, 960)(c, t, d)
    for k, x, y, s in (("kid1", 260, 1200, 0.86), ("kid2", 560, 1230, 0.80), ("kid1", 850, 1190, 0.90)):
        person(c, C[k], x, y, s, "back")
        shape(c, [(x + 90 * s, y + 330 * s), (x + 210 * s, y + 330 * s), (x + 210 * s, y + 460 * s), (x + 90 * s, y + 460 * s)], g(0.3), 6, smooth=False)


def hold(c, t, d):
    light(c, 540, 520, 800, GLOW, 0.35 + 0.1 * math.sin(t * 9))
    for k in range(24):
        q = k // 4
        x, y = 40 + (k % 4) * 262 - (q % 2) * 60, 1700 - q * 230
        shape(c, [(x, y), (x + 236, y), (x + 236, y + 206), (x, y + 206)], g(0.42 - 0.03 * (k % 3)), 8, smooth=False, salt=k)
        for m in range(3):
            brush(c, [(x + 8, y + 50 + m * 52), (x + 118, y + 54 + m * 52), (x + 228, y + 50 + m * 52)], 6, g(0.08), salt=m)
        S.K.text(c, "TNT" if k % 3 else "PICRIC", x + 118, y + 132, 72 if k % 3 else 50, g(0.03), "Anton", bold=False)


def leave(c, t, d):
    shape(c, [(760, 480), (1010, 480), (1010, 1420), (760, 1420)], g(0.95), 10, smooth=False)
    light(c, 885, 900, 600, GLOW, 0.8)
    person(c, C["clerk"], 440, 760, 1.3, look=(0.95, 0.1), glow=0.4, col=GLOW, **S.mood("fear", S.ease(t / d)))


def key(c, t, d):
    shape(c, [(-40, 1250), (1120, 1210), (1200, 2000), (-120, 2000)], g(0.26), 9, smooth=False)
    tap = 16 if int(t * 7) % 3 else 0
    shape(c, [(260, 1230), (820, 1210), (850, 1320), (240, 1340)], g(0.12), 8, smooth=False)
    shape(c, [(300, 1150 + tap * 0.3), (760, 1120 + tap), (762, 1156 + tap), (302, 1190 + tap * 0.3)], g(0.8), 7, smooth=False)
    c.arc(730, 1096 + tap, 58, 0, 7); c.set_source_rgb(*g(0.10)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(8); c.stroke()
    shape(c, [(430, 1160), (490, 1160), (500, 1240), (420, 1240)], g(0.6), 6, smooth=False)
    I.limb(c, [(1200, 640), (1010, 780), (850, 930 + tap)], 210, 124, g(C["clerk"]["top"]), 1, 9)
    I.hand(c, 840, 930 + tap, 0.55, 0.84, 1.75, -1, 0.2, 5)
    light(c, 150, 900, 500, GLOW, 0.5)


def clock(c, t, d):
    c.arc(540, 800, 400, 0, 7); c.set_source_rgb(*g(0.92)); c.fill_preserve(); c.set_source_rgb(*g(0.25)); c.set_line_width(44); c.stroke()
    for k in range(60):
        a = k * math.pi / 30
        r0 = 330 if k % 5 else 296
        c.move_to(540 + math.cos(a) * r0, 800 + math.sin(a) * r0); c.line_to(540 + math.cos(a) * 366, 800 + math.sin(a) * 366)
        c.set_source_rgb(*I.INK); c.set_line_width(5 if k % 5 else 15); c.stroke()
    m, h, s = (4.58 / 60, (9 + 4.58 / 60) / 12, (29 + int(t * 2) * 1.0) / 60)
    for u, L, w in ((h, 200, 34), (m, 300, 24)):
        a = u * 2 * math.pi - math.pi / 2
        brush(c, [(540 - math.cos(a) * 40, 800 - math.sin(a) * 40), (540 + math.cos(a) * L / 2, 800 + math.sin(a) * L / 2), (540 + math.cos(a) * L, 800 + math.sin(a) * L)], w, taper=0.15)
    a = s * 2 * math.pi - math.pi / 2
    brush(c, [(540, 800), (540 + math.cos(a) * 160, 800 + math.sin(a) * 160), (540 + math.cos(a) * 326, 800 + math.sin(a) * 326)], 9, GLOW, taper=0.1)
    c.arc(540, 800, 24, 0, 7); c.set_source_rgb(*I.INK); c.fill()


def glass(c, t, d):
    r = random.Random(8)
    u = min(1.0, t / 0.9)
    light(c, 540, 760, 1100, GLOW, 1.0 * (1 - 0.6 * u))
    for k in range(90):
        a, v = r.uniform(0, 6.28), r.uniform(0.25, 1.0)
        q = 40 + 1500 * v * (0.12 + 0.88 * u ** 0.7)
        x, y, z = 540 + math.cos(a) * q, 760 + math.sin(a) * q * 1.2, r.uniform(20, 70) * (0.5 + 1.6 * u * v)
        b = r.uniform(0, 6) + t * r.uniform(-3, 3)
        shape(c, [(x + math.cos(b + m) * z * w, y + math.sin(b + m) * z * w) for m, w in ((0, 1.3), (1.9, 0.5), (3.4, 0.9), (4.8, 0.4))], g(r.uniform(0.6, 1)), 4, smooth=False, salt=k)


def wave(c, t, d):
    u = S.ease(t / (d * 0.8))
    top = 1120 - 560 * u
    pts = [(-80, 2000), (-80, top + 160), (120, top + 40), (360, top - 10), (600, top - 60), (800, top - 150), (960, top - 90), (1010, top + 60), (900, top + 40), (850, top + 170), (960, top + 330), (1180, top + 420), (1180, 2000)]
    shape(c, pts, g(0.30), 12)
    r = random.Random(3)
    for k in range(60):
        x = r.uniform(-40, 1120); y = top + 120 + r.uniform(0, 1) ** 1.3 * 1200
        brush(c, [(x, y), (x + 30, y - 90), (x + 90, y - 190)], r.uniform(6, 16), g(r.choice((0.06, 0.62, 0.9))), salt=k)
    for k in range(70):
        x = r.uniform(-20, 1100); q = r.uniform(8, 34)
        c.arc(x, top + 60 - 190 * max(0.0, x / 1000) ** 1.5 + (0 if x < 950 else (x - 950) * 2.2) - r.uniform(-50, 70), q, 0, 7); c.set_source_rgb(*g(r.uniform(0.8, 1))); c.fill()
    S.house(c, 120, 1560, 170, 170, 0.55); S.house(c, 420, 1600, 190, 180, 0.6); S.house(c, 760, 1570, 170, 170, 0.5)


def anchor(c, t, d):
    u = min(1.0, t / (d * 0.55))
    c.save(); c.translate(-140 + 700 * u, 260 + 980 * u ** 2.2); c.rotate(5.2 * u + 0.5); c.scale(1.35, 1.35)
    brush(c, [(0, -260), (3, 0), (0, 250)], 62, g(0.5), taper=0.05)
    brush(c, [(-230, 90), (-150, 230), (0, 280), (150, 230), (230, 90)], 66, g(0.5), taper=0.35)
    brush(c, [(-120, -190), (0, -196), (120, -190)], 44, g(0.5), taper=0.1)
    c.arc(0, -300, 44, 0, 7); c.set_source_rgb(*g(0.5)); c.set_line_width(24); c.stroke()
    c.restore()
    if u >= 1:
        s0 = t - d * 0.55
        r = random.Random(2)
        for k in range(40):
            a, v = r.uniform(3.3, 6.1), r.uniform(200, 900)
            q = v * min(0.5, s0) * 1.6
            c.arc(560 + math.cos(a) * q, 1420 + math.sin(a) * q + 700 * s0 * s0, r.uniform(8, 32), 0, 7); c.set_source_rgb(*g(r.uniform(0.2, 0.7))); c.fill()


def eyes(c, t, d):
    who = dict(tone=0.9, eye=1.0, iris=12.5)
    r = random.Random(5)
    for k in range(6 * 11):
        x, y = 100 + (k % 6) * 176, 150 + (k // 6) * 165
        out = t > d * 0.35 + r.uniform(0, d * 0.62)
        c.save(); c.translate(x + 47 * 1.7, y); c.scale(1.7, 1.7)
        I.eye(c, -1, who, (0, 0), 0.0 if out else 1.25, 0, None if (k * 7) % 5 else GLOW)
        c.restore()


def dead(c, t, d):
    for k in range(18):
        q = k // 3
        S.sheeted(c, 250 + (k % 3) * 290 - (q % 2) * 20, 760 + q * 210, 0.44 + 0.09 * q)


def hand_up(c, t, d):
    shape(c, [(250, 1500), (420, 1440), (640, 1430), (840, 1510), (700, 1580), (380, 1580)], g(0.86), 7)
    c.save(); c.translate(545, 1450); c.scale(1, -1); I.hand(c, 0, 0, 0.12, 0.8, 1.5, 1, 0.6, 5); c.restore()


def last(c, t, d):
    S.casket(c, 540, 1230, 1.25, 0.6)


SPEC, BEATS = S.episode("halifax", GLOW, C["you"], [
    S.shot(touch, S.harbor, cam="slow", sfx=[("creak", 1.0)], shadow=(0, 30, 1.0), pool=(540, 900, 1400, 1.4)),
    S.shot(burning(), S.harbor, cam="push", sfx=[("rub2", 0.0)], shadow=(0, 0, 1.0), pool=(540, 900, 1400, 1.0)),
    S.crowd(C, "awe", S.harbor, col=GLOW, cam="up", music=1, extra=lambda c, t, d: light(c, 540, 1750, 1000, GLOW, 0.6)),
    S.shot(kids, S.harbor, cam="slow", music=-1, shadow=(0, 0, 1.0), pool=(540, 900, 1400, 1.0)),
    S.shot(burning(0.8, 560, 1130), S.harbor, fg=lambda c, t, d: (S.f_window(c, t, d), S.dark_head(c, 330, 1560, 1.5, 0.05, True)), cam="push", music=0, shadow=(0, 0, 1.0), out="doors"),
    S.shot(hold, S.cellar, cam="up", calm=True, pulse=52, music=2, pool=(540, 700, 900, 0.5), pause=0.45),
    S.shot(leave, PL.office, cam="right", pulse=58, music=2),
    S.shot(key, PL.office, cam="slow", pulse=64, music=2, pool=(540, 700, 900, 0.7)),
    S.face(C["clerk"], "calm", PL.office, look=(0, 0), glow=0.8, col=GLOW, cam="push", swell=1.0, music=3, pause=0.12),
    S.shot(clock, PL.rays, hush=0.9, cam="slow", pause=0.75, out="bloom", at=(540, 800), sfx=[("hit", 0.35, 1.3), ("gong", 0.35)], music=6, pool=(540, 800, 700, 0.4)),
    S.shot(glass, PL.home, cam="shake", sfx=[("slam", 0.0), ("thunder", 0.0)], music=6, pool=(540, 760, 900, 0.8)),
    S.face(C["you"], "scream", PL.home, look=(0, 0), glow=1.0, col=GLOW, cam="crash", out="dark", eyes=[], music=3, pause=0.7),
    S.shot(wave, S.harbor, cam="up", swell=0.9, music=5, calm=True, shadow=(0, -40, 1.05), sfx=[("thunder", 0.0)], out="ink"),
    S.shot(anchor, S.street, cam="shake", sfx=[("slam", 1.35)], music=2),
    S.shot(eyes, PL.concrete, cam="slow", music=-3, sfx=[("bow", 0.0)], over=S.words("249", 330, 620, t0=0.9), pause=0.6),
    S.shot(dead, S.cellar, cam="pull", pulse=46, music=0, out="lid", pause=0.6),
    S.empty(S.s_street, over=lambda c, t: S.snow(c, t, 220), cam="slow", music=-5),
    S.shot(hand_up, S.s_street, over=lambda c, t: S.snow(c, t, 170), cam="push", music=-6, sfx=[("rub", 0.0)], lurk=dict(x=800, y=900, s=0.26, v=0.6), pause=0.6),
    S.shot(last, S.pasture, cam="slow", music=-3, out="drop", pause=0.7, sfx=[("groan2", 0.4)]),
], outside=lift.shards, first="burn")
