"""Centralia, Pennsylvania, 1962 to now. Accent: fire orange.

Sources (checked 12/28/2026): Wikipedia "Centralia mine fire" and "Centralia, Pennsylvania" (trash burned at the strip-mine landfill 27 May 1962, coal seam;
172 F gasoline found by the mayor in 1979; sinkhole 14 Feb 1981: a 12-year-old, 4 ft wide, 150 ft deep, tree root, pulled out by his 14-year-old cousin,
lethal carbon monoxide in the plume; more than $42 million for relocation 1984; ZIP code revoked 2002; one resident as of 2024; could burn over 250 years);
centraliapa.org (he saw wisps of smoke and walked over to check); AOL/Atlas Obscura (snow melting in patches over the hot ground).
"""
import math
import random

from .. import elevator as lift, ink as I, places as PL, stock as S
from ..ink import CAST as K, brush, g, light, person, shape

FIRE = (1.0, 0.42, 0.06)
ACCENT, LEAD = FIRE, 0.12
C = {
    "you": dict(hair="slick", hair_v=0.20, tone=0.80, top=0.42, jaw=1.04, age=0.5, bags=0.9),
    "wife": dict(hair="long", hair_v=0.35, tone=0.88, top=0.7, jaw=0.84, age=0.3, brow=7, build=0.82),
    "mayor": dict(hair="bald", hair_v=0.6, tone=0.82, top=0.22, age=0.9, jaw=1.0, mustache=True),
    "boy": dict(hair="short", hair_v=0.30, tone=0.88, top=0.6, jaw=0.86, age=0.0, bags=0.2, build=0.78),
    "cousin": dict(hair="short", hair_v=0.10, tone=0.84, top=0.3, jaw=0.9, age=0.0, bags=0.2, build=0.82),
    "old": dict(hair="bald", hair_v=0.8, tone=0.86, top=0.5, age=1.0, long=1.05, jaw=0.92),
}


def dump(c, t, d):
    S.smoke(c, 540, 1180, 120, 1100, t)
    S.fire(c, 540, 1270, 520, 330, t, FIRE)
    person(c, C["you"], 215, 780, 1.0, "back", shade=-1); person(c, C["mayor"], 880, 760, 1.05, "back")


def seam(a, b):
    """The coal burning from fraction a to b of its length."""
    def f(c, t, d):
        n = 14
        u = a + (b - a) * S.ease(t / (d * 0.85))
        light(c, 540, 1240, 200 + 800 * u, FIRE, 0.5 * u)
        for k in range(n):
            if k / n <= u:
                x = 60 + k * 74
                S.fire(c, x, 1330 + 30 * math.sin(k), 100, 190, t + k, FIRE, 4, k)
        if a == 0:
            for k in range(6):
                if t > k * 0.12:
                    light(c, 90 + 8 * math.sin(k), 600 + k * 105, 90, FIRE, 0.9)
            S.fire(c, 90, 590, 130, 170, t, FIRE, 5, 40)
    return f


def ground_glow(c, t, d):
    light(c, 540, 1900, 1100, FIRE, 0.7 + 0.1 * math.sin(t * 5))


def snowy(c):
    S.street(c, snowy=True)


def patch(c, t, d):
    shape(c, [(250, 1420), (420, 1330), (680, 1340), (860, 1440), (780, 1580), (520, 1640), (300, 1560)], g(0.05), 9)
    S.smoke(c, 540, 1470, 90, 900, t, 0.6, 26)
    light(c, 540, 1490, 330, FIRE, 0.45)


def pump(c, t, d):
    shape(c, [(150, 760), (390, 760), (400, 1500), (140, 1500)], g(0.42), 9, smooth=False)
    shape(c, [(185, 810), (355, 810), (355, 990), (185, 990)], g(0.9), 7, smooth=False)
    for k in range(3):
        shape(c, [(200 + k * 50, 850), (240 + k * 50, 850), (240 + k * 50, 940), (200 + k * 50, 940)], g(0.1), 4, smooth=False)
    c.arc(270, 690, 78, 0, 7); c.set_source_rgb(*g(0.85)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(9); c.stroke()
    brush(c, [(396, 900), (500, 1080), (470, 1330), (398, 1300)], 26, g(0.10), taper=0.1)
    person(c, C["mayor"], 730, 780, 1.2, arms="hold", look=(-0.5, 0.9), tilt=-0.12, **S.mood("fear", S.ease(t / d)))


def thermo(c, t, d):
    u = S.ease((t - 0.2) / (d * 0.6))
    shape(c, [(440, 330), (640, 330), (640, 1180), (440, 1180)], g(0.9), 12)
    c.arc(540, 1270, 150, 0, 7); c.set_source_rgb(*g(0.9)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(12); c.stroke()
    c.arc(540, 1270, 112, 0, 7); c.set_source_rgb(*FIRE); c.fill()
    top = 1150 - 740 * u
    shape(c, [(512, top), (568, top), (568, 1240), (512, 1240)], FIRE, 0, smooth=False)
    for k in range(17):
        y = 380 + k * 46
        c.move_to(600 if k % 4 else 580, y); c.line_to(632, y); c.set_source_rgb(*I.INK); c.set_line_width(7 if k % 4 == 0 else 4); c.stroke()
    light(c, 540, 1270, 520, FIRE, 0.7)


def yard_boy(near):
    def f(c, t, d):
        x = 560 + (90 if near else 0)
        S.smoke(c, 300, 1400 if near else 1240, 46 if near else 26, 1000 if near else 700, t, 0.6, 20)
        light(c, 300, 1420 if near else 1250, 260, FIRE, 0.35)
        u = S.ease(t / d)
        s = (1.35 + 0.12 * u) if near else 0.66
        person(c, C["boy"], x - 60 * u * near, 760 if near else 900, s, "back", tilt=-0.10 * u)
    return f


def opens(c, t, d):
    """Hush: he stands there. When the line has been said, he isn't there."""
    s0 = t - (d - 1.0)
    k = S.ease(s0 / 0.16) if s0 > 0 else 0.0
    if s0 <= 0:
        person(c, C["boy"], 540, 800, 0.95, opn=1.25, look=(0, 0.9 if t > 0.5 else 0), smile=-0.2, brow=0.4)
    else:
        r = random.Random(4)
        shape(c, [(540 + math.cos(a) * 250 * k * r.uniform(0.85, 1.15), 1430 + math.sin(a) * 96 * k * r.uniform(0.85, 1.15)) for a in [m * 0.449 for m in range(14)]], g(0.0), 12, smooth=False)
        light(c, 540, 1440, 420 * k, FIRE, 0.9)
        S.smoke(c, 540, 1420, 130, 1300, t, 0.65, 30, lean=0.1)
        for sx in (-1, 1):                                    # only his hands
            c.save(); c.translate(540 + sx * 120, 1390); c.scale(1, -1); I.hand(c, 0, 0, sx * 0.25, 0.88, 0.9, sx, 0.5, 70 + sx * 9); c.restore()


def root(c, t, d):
    light(c, 540, 1950, 1300, FIRE, 1.0)
    for pts, w in (([(1140, 380), (820, 520), (560, 560), (330, 700), (160, 660)], 74), ([(820, 520), (700, 700), (740, 860)], 40), ([(560, 560), (470, 430), (300, 400)], 36)):
        brush(c, pts, w, g(0.34), taper=0.35)
    j = 8 * math.sin(t * 17)
    I.limb(c, [(420, 1980), (470, 1450), (520 + j, 900)], 190, 120, g(C["boy"]["top"]), 1, 9)
    c.save(); c.translate(520 + j, 880); c.scale(1, -1); I.hand(c, 0, 0, 0.05, 0.9, 2.7, 1, 0.25, 5); c.restore()
    S.smoke(c, 700, 1900, 220, 1700, t, 0.5, 22, lean=0.0, a=0.25)


def pull(c, t, d):
    u = S.ease(t / d)
    light(c, 540, 1950, 1000, FIRE, 0.7)
    I.limb(c, [(300, 2000), (400, 1500), (505, 1130 - 160 * u)], 180, 112, g(C["boy"]["top"]), 1, 9)
    c.save(); c.translate(505, 1120 - 160 * u); c.scale(1, -1); I.hand(c, 0, 0, 0.12, 0.9, 2.3, 1, 0.2, 5); c.restore()
    I.limb(c, [(1000, -60), (820, 320), (620, 720 - 160 * u)], 190, 116, g(C["cousin"]["top"]), 2, 9)
    I.hand(c, 610, 730 - 160 * u, 0.42, 0.82, 2.4, -1, 0.2, 25)


def hole(c, t, d):
    r = random.Random(4)
    shape(c, [(540 + math.cos(a) * 420 * r.uniform(0.85, 1.12), 1130 + math.sin(a) * 250 * r.uniform(0.85, 1.12)) for a in [m * 0.393 for m in range(16)]], g(0.0), 16, smooth=False)
    light(c, 540, 1200, 620, FIRE, 0.75)
    S.smoke(c, 540, 1150, 260, 1400, t, 0.7, 40, lean=0.05, a=0.45)


def falling(c, t, d):
    """The street loses its houses one after the other."""
    n = 7
    gone = t / d * (n + 0.6)
    for k in range(n):
        x, y, w = ((40, 1090, 200), (820, 1110, 210), (250, 1060, 150), (690, 1070, 150), (-60, 1330, 330), (780, 1360, 340), (330, 1500, 420))[k]
        if gone < k:
            S.house(c, x, y, w, w * 1.05, 0.44)
        elif gone < k + 0.7:
            u = gone - k
            r = random.Random(k)
            for m in range(22):
                a, q = r.uniform(-1, 1), r.uniform(20, w * 0.35)
                px, py = x + w * r.random(), y - w * r.random() * (1 - u) ** 2
                shape(c, [(px - q, py - q * a), (px + q, py + q * a), (px + q, py + q * a + 14), (px - q, py - q * a + 14)], g(r.uniform(0.2, 0.65)), 4, smooth=False, salt=m)


def zipcode(c, t):
    S.words("17927", 280, 480)(c, t)
    if t > 0.9:
        u = S.ease((t - 0.9) / 0.15)
        brush(c, [(120, 470), (540, 400), (120 + 840 * u, 350)], 46, FIRE, taper=0.2)


def lonely(c, t, d):
    ground_glow(c, t, d)
    person(c, C["old"], 555, 1000, 0.42, opn=1.2, smile=0.1)


def road(c, t, d):
    for x, y, q in ((560, 1000, 200), (560, 1230, 300), (620, 1440, 420), (560, 1700, 500)):
        light(c, x, y, q, FIRE, 0.75 + 0.15 * math.sin(t * 4 + y))
    S.smoke(c, 580, 1250, 90, 1100, t, 0.6, 24); S.smoke(c, 560, 1650, 130, 1300, t, 0.6, 20, 8)


SPEC, BEATS = S.episode("centralia", FIRE, C["you"], [
    S.shot(dump, PL.yard, cam="slow", sfx=[("drag", 0.0)]),
    S.shot(seam(0, 0.12), S.under, cam="down", music=0, shadow=(0, 0, 1.0), calm=True, pool=(540, 900, 1300, 1.0)),
    S.shot(seam(0.1, 1.0), S.under, cam="slow", music=2, sfx=[("rub2", 0.4)], shadow=(0, 0, 1.0), calm=True, pool=(540, 900, 1300, 0.9), out="bury"),
    S.group([(C["old"], 170, 690, 0.95, 0.04), (C["boy"], 880, 800, 0.85, -0.03), (C["wife"], 720, 760, 1.12, -0.05), (C["you"], 390, 800, 1.25, 0.05)], "happy", S.street, extra=ground_glow, cam="push"),
    S.shot(patch, snowy, over=lambda c, t: S.snow(c, t, 130), cam="left", calm=True, music=-2, shadow=(0, 0, 1.0)),
    S.shot(pump, S.street, cam="right", pulse=48),
    S.shot(thermo, PL.rays, cam="shake", over=S.words("172°F", 210, 250, t0=1.3), pulse=60, swell=0.6, music=3, pool=(540, 800, 900, 0.5), out="burn", pause=0.6),
    S.shot(yard_boy(0), S.pasture, cam="push", music=-4, sfx=[("creak", 0.2)], pool=(540, 900, 1100, 0.8)),
    S.shot(yard_boy(1), S.pasture, cam="slow", music=-3, pool=(540, 900, 1100, 0.7)),
    S.shot(opens, S.pasture, hush=0.8, pause=1.0, cam="slam", sfx=[("hit", 0.0, 1.2), ("gong", 0.0)], music=5, pool=(540, 1100, 1100, 0.8)),
    S.shot(root, PL.rays, cam="dutch", pulse=84, swell=0.8, music=5, pool=(540, 1500, 900, 0.8)),
    S.shot(pull, PL.rays, cam="up", music=3, pulse=84, pool=(540, 1500, 900, 0.7)),
    S.shot(hole, S.pasture, cam="push", music=1, sfx=[("bow", 0.0)], shadow=(0, 0, 1.0), pool=(540, 1100, 1100, 0.8), out="ink"),
    S.crowd({k: C[k] for k in ("you", "wife", "mayor", "cousin", "old")}, "back", S.street, cam="pull", music=0, y0=760, rows=4, dy=190, n0=7),
    S.shot(falling, S.street, cam="shake", calm=True, sfx=[("slam", 0.3, 0.6), ("slam", 1.2, 0.8)], music=2, pool=(540, 1000, 1300, 0.55), shadow=(0, 0, 1.0)),
    S.empty(S.street, cam="slow", over=zipcode, music=-3, sfx=[("creak", 0.9)], out="lid", pause=0.6),
    S.group([(C["old"], 540, 720, 1.15, 0.0), (C["wife"], 200, 860, 1.2, 0.06), (C["mayor"], 880, 860, 1.2, -0.06)], "calm", S.street, look=(0, 0), extra=ground_glow, cam="push", music=-2),
    S.shot(lonely, S.street, cam="pull", music=-6, over=S.words("1", 420, 480), pause=0.7, lurk=dict(x=250, y=930, s=0.22, v=0.7)),
    S.shot(road, S.cracked, cam="slow", music=3, sfx=[("rub2", 0.0)], out="bloom", at=(560, 1400), pause=0.5),
    S.shot(seam(0.9, 1.0), S.under, cam="pull", swell=0.8, music=4, calm=True, shadow=(0, 0, 1.0), out="drop", pause=0.7, over=S.words("250 YEARS", 190, 380, t0=0.9)),
], outside=lift.fire, first="dark")
