"""Lake Nyos, Cameroon, 21 August 1986. Accent: the red the lake turned.

Sources (checked 12/28/2026): Wikipedia "Lake Nyos disaster" (1,746 dead, 3,500 livestock, CO2 heavier than air, red iron-rich water, Monoun two years
earlier, pipe able to run without power since 2019, Kivu about 2,000 times larger); Smithsonian "Defusing Africa's Killer Lakes" (rumble around
9 pm, white mist, "the shouting of many voices", silence, no flies because the flies were dead too, a survivor trying to shake her father awake);
Scientific American, History of Geology (market day, most went to bed early; huts untouched, no injuries on the bodies, insects not spared).
"""
import math
import random

from .. import elevator as lift, ink as I, places as PL, stock as S
from ..ink import brush, g, light, person, shape

RED = (0.95, 0.14, 0.08)
ACCENT, LEAD = RED, 0.12
C = {
    "you": dict(hair="short", hair_v=0.05, tone=0.44, top=0.62, jaw=1.0, age=0.35, bags=0.7, pants=0.2),
    "wife": dict(hair="slick", hair_v=0.05, tone=0.40, top=0.80, jaw=0.86, age=0.2, brow=8, build=0.84, pants=0.6),
    "father": dict(hair="bald", hair_v=0.75, tone=0.38, top=0.34, age=1.0, jaw=0.94, build=0.92),
    "son": dict(hair="short", hair_v=0.04, tone=0.42, top=0.5, jaw=0.86, age=0.0, bags=0.2, build=0.8),
    "n1": dict(hair="short", hair_v=0.06, tone=0.48, top=0.28, jaw=1.08, age=0.5, stubble=True),
    "n2": dict(hair="slick", hair_v=0.06, tone=0.36, top=0.7, jaw=0.88, age=0.4, build=0.86),
}


def rise(c, t, d):
    u = S.ease(t / d)
    S.mist(c, t, 1180 - 420 * u, 1330, n=int(12 + 26 * u), a=0.42)


def roll(c, t, d):
    u = S.ease(t / d)
    S.mist(c, t, 700 + 200 * u, 900 + 560 * u, n=40, a=0.46, drift=110)


def drown(c, t, d):
    S.mist(c, t, 820, 1500, n=54, a=0.48, drift=90)


def drop(c, t, d):
    u = max(0.0, (t - d * 0.42) / 0.42)
    f = min(1.0, u * u)
    c.save(); c.translate(470, 1560); c.rotate(-1.45 * f); c.translate(-470, -1560)
    person(c, C["you"], 470, 640, 1.05, opn=1.3 - 1.0 * f, smile=-0.3, mouth_open=0.3, brow=0.7, arms="limp" if f else "down")
    c.restore()
    S.mist(c, t, 1150, 1650, n=34, a=0.40)


def asleep(c, t, d):
    for k, x, y, s, fl in (("father", 200, 1230, 0.72, 1), ("son", 860, 1390, 0.70, -1), ("wife", 160, 1620, 0.98, 1)):
        S.lying(c, C[k], x, y, s, fl)


def shake(c, t, d):
    j = 9 * math.sin(t * 13) * (t < d * 0.6)
    person(c, C["you"], 600, 860, 1.25, arms="hold", legs=False, look=(-0.2, 0.9 if t < d * 0.62 else 0), tilt=0.12, **S.mood("fear", S.ease(t / d)))
    S.lying(c, C["father"], 170 + j, 1560, 1.15, 1)


def herd(c, t, d):
    for x, y, s, f in ((250, 960, 0.42, 1), (820, 1000, 0.48, -1), (560, 1150, 0.66, 1), (260, 1400, 0.92, -1), (820, 1640, 1.15, 1)):
        S.cow(c, x, y, s, f)


def rows(c, t, d):
    n = int(6 + 30 * S.ease(t / (d * 0.7)))
    for k in range(n):
        q = k // 6
        S.sheeted(c, 110 + (k % 6) * 172 + (q % 2) * 24, 900 + q * 165, 0.42 + 0.05 * q)


def redlake(c, t, d):
    u = S.ease(t / (d * 0.55))
    light(c, 540, 1160, 900, RED, 0.95 * u); light(c, 300, 1080, 520, RED, 0.7 * u); light(c, 860, 1050, 460, RED, 0.6 * u)


def bubbles(c, t, d):
    r = random.Random(4)
    light(c, 540, 1900, 1300, RED, 0.55)
    for k in range(90):
        q = r.uniform(8, 44)
        y = 1950 - ((r.random() + t * r.uniform(0.10, 0.4)) % 1) * 2000 * S.ease(t / 0.8 + 0.25)
        x = r.uniform(0, 1080) + 24 * math.sin(t * 3 + k)
        c.arc(x, y, q, 0, 7); c.set_source_rgba(0.9, 0.9, 0.92, 0.16); c.fill_preserve(); c.set_source_rgb(*g(0.85)); c.set_line_width(5); c.stroke()
        brush(c, [(x - q * .5, y - q * .2), (x - q * .4, y - q * .55), (x, y - q * .65)], 5, g(1))


def pipe(c, t, d):
    r = random.Random(3)
    for k in range(150):
        u = (r.random() + t * r.uniform(0.7, 1.0)) % 1
        a = r.gauss(0, 0.16)
        x, y = 540 + math.sin(a) * 1500 * u * (0.5 + u), 1120 - 1750 * u * (1 - u * 0.62)
        c.arc(x, y, r.uniform(5, 20) * (0.5 + u), 0, 7); c.set_source_rgb(*g(r.uniform(0.65, 1))); c.fill()
    shape(c, [(490, 1110), (590, 1110), (600, 1180), (480, 1180)], g(0.5), 7, smooth=False)
    shape(c, [(400, 1170), (680, 1170), (720, 1230), (360, 1230)], g(0.34), 8, smooth=False)


def bigger(c, t, d):
    u = S.ease((t - d * 0.42) / 0.5)
    light(c, 540, 700, 900, RED, 0.35)
    c.arc(540, 700, 14, 0, 7); c.set_source_rgb(*RED); c.fill()
    if u > 0:
        R = 40 + 1700 * u
        shape(c, [(540 + math.cos(a) * R * (0.62 + 0.10 * math.sin(a * 3)), 1300 + math.sin(a) * R * (0.9 + 0.1 * math.sin(a * 5))) for a in [k * 0.349 for k in range(18)]], g(0.16), 12)
        c.arc(540, 700, 14, 0, 7); c.set_source_rgb(*RED); c.fill()


SPEC, BEATS = S.episode("nyos", RED, C["you"], [
    S.group([(C["father"], 210, 620, 0.95, 0.05), (C["son"], 540, 860, 0.82, 0), (C["wife"], 850, 640, 0.98, -0.05), (C["you"], 400, 900, 1.25, 0.06)], "happy", S.hutroom, cam="slow"),
    S.empty(S.lake, cam="push", sfx=[("rub2", 0.6)], music=-2, pause=0.5),
    S.face(C["you"], "fear", look=(0.9, 0.1), sfx=[("whisper:come here. come here. come here.", 0.1)], bg=S.hutroom),
    S.empty(S.lake, rise, cam="up", sfx=[("bow", 0.0)], music=1),
    S.empty(S.huts, roll, cam="down", music=1),
    S.empty(S.huts, drown, cam="left", music=2, lurk=dict(x=420, y=880, s=0.30, v=0.8, z=0.95)),
    S.shot(drop, S.hutroom, cam="dutch", sfx=[("slam", 1.2, 0.7)], out="dark", music=3, pause=0.45),
    S.face(C["you"], "wake", S.hutroom, look=(0, 0), music=-6, cam="slow"),
    S.shot(asleep, S.hutroom, hush=0.8, sfx=[("gong_soft", 0.0)], cam="pull", pause=0.9, music=-4),
    S.shot(shake, S.hutroom, cam="slow", music=0, out="ink"),
    S.empty(S.huts, cam="right", music=-7, pause=0.5),
    S.empty(PL.concrete, S.fallen(S.fly, 34), cam="slow", music=-5),
    S.shot(herd, S.pasture, cam="up", music=-1, shadow=(0, 30, 1.0), pool=(540, 900, 1400, 1.4)),
    S.face(C["wife"], "dead", S.hutroom, look=(0, 0), cam="push"),
    S.shot(rows, S.pasture, cam="pull", over=S.words("1,746", 300, 420), pulse=50, music=3, shadow=(0, 20, 1.0), pool=(540, 900, 1400, 1.2), out="lid", pause=0.6),
    S.shot(redlake, S.lake, cam="slow", music=2, sfx=[("rub", 0.0)]),
    S.shot(bubbles, S.water, cam="up", music=3, pulse=56, pool=(540, 900, 1200, 0.8)),
    S.empty(S.lake, rise, cam="left", over=S.words("1984", 260, 420), music=2, out="bloom", at=(540, 1100)),
    S.shot(pipe, S.lake, cam="slow", music=0),
    S.shot(bigger, PL.rays, cam="still", over=S.words("2,000 TIMES", 210, 1080, t0=1.9), swell=0.8, music=3, pool=(540, 700, 900, 0.5)),
    S.crowd(C, "awe", S.lake, col=RED, swell=1.0, cam="up", out="drop", pause=0.6, y0=700, rows=4, dy=190, music=4),
], outside=lift.fog)
