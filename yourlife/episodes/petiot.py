"""Doctor Marcel Petiot, Paris, 1944. Accent: cold blue.

Sources (checked 12/29/2026): Wikipedia "Marcel Petiot", French justice ministry (criminocorpus / justice.gouv.fr), Time 1944, The Lineup, stewross.com ("Dr. Eugene": 25,000 francs for a way out
to South America; bring valuables; an inoculation; the small soundproof room at 21 rue Le Sueur with a viewing lens; smoke for five days before 11 March 1944; the stove and at least ten people's
remains in the basement; he came on a bicycle, said the dead were Germans and traitors, and was let go; 72 suitcases; a beard, the name Henri Valeri and a post hunting collaborators; recognised at a
Metro station on 31 October 1944; admitted 19, claimed 63 as enemies; convicted of 26, guillotined 25 May 1946; the real number is not known).
"""
import math
import random

from .. import hunt as HU, ink as I, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

BLU = (0.20, 0.72, 1.0)
ACCENT, LEAD = BLU, 0.12
C = {
    "you": dict(hair="short", hair_v=0.08, tone=0.82, top=0.34, jaw=0.98, age=0.4, bags=1.1),
    "friend": dict(hair="slick", hair_v=0.3, tone=0.80, top=0.18, jaw=0.94, age=0.7, bags=1.0),
    "cop": dict(hair="short", hair_v=0.08, tone=0.80, top=0.10, pants=0.08, jaw=1.04, age=0.4, mustache=True),
    "fire": dict(hair="short", hair_v=0.10, tone=0.78, top=0.16, jaw=1.08, age=0.3, stubble=True),
    "lady": dict(hair="long", hair_v=0.2, tone=0.88, top=0.5, jaw=0.86, age=0.3, brow=7, build=0.82),
    "old": dict(hair="bald", hair_v=0.8, tone=0.84, top=0.4, jaw=0.92, age=1.0, bags=1.3),
    "beard": dict(hair="slick", hair_v=0.05, tone=0.86, top=0.22, pants=0.16, jaw=0.94, age=0.4, bags=1.5, brow=14, stubble=True),
}
K = "petiot"


def beam(c, t, d):
    x = 540 + 700 * math.cos(t * 1.1 + 0.6)
    c.set_source_rgba(*BLU, 0.34); I.trace(c, [(x - 40, -60), (x + 40, -60), (x * 0.6 + 460, 2000), (x * 0.6 - 60, 2000)]); c.fill()


def hiding(c, t, d):
    person(c, C["you"], 540, 900, 1.5, legs=False, look=(0.9 * math.sin(t * 2.2), -0.1), **S.mood("fear", S.ease(t / d))); beam(c, t, d)


def secret(c, t, d):
    person(c, C["friend"], 300, 900, 1.45, legs=False, tilt=0.12, look=(0.9, 0), opn=1.1, mouth_open=0.2 + 0.2 * math.sin(t * 9) ** 2, brow=0.4)
    person(c, C["you"], 800, 960, 1.45, legs=False, tilt=-0.05, look=(-0.8, 0), **S.mood("fear", 0.3))


def francs(c, t, d):
    r = random.Random(6); n = int(18 * min(1, t / (d * 0.6)))
    for k in range(18):
        if k < n:
            c.save(); c.translate(r.uniform(250, 830), 1190 - k * 24); c.rotate(r.uniform(-0.25, 0.25)); shape(c, [(-190, -70), (190, -70), (190, 70), (-190, 70)], g(0.88 - 0.2 * (k % 2)), 7, smooth=False, salt=k)
            c.arc(-100, 0, 40, 0, 7); c.set_source_rgb(*g(0.4)); c.fill(); S.K.text(c, "1000", 60, 28, 76, g(0.05), "Anton", bold=False); c.restore()


def valuables(c, t, d):
    shape(c, [(170, 1230), (150, 800), (930, 800), (910, 1230)], g(0.16), 12, smooth=False); shape(c, [(210, 1190), (196, 840), (884, 840), (870, 1190)], g(0.42), 7, smooth=False)
    shape(c, [(150, 800), (190, 520), (890, 520), (930, 800)], g(0.24), 12, smooth=False)
    light(c, 540, 1010, 480, BLU, 0.75); r = random.Random(9)
    for k in range(9):
        c.save(); c.translate(r.uniform(280, 800), r.uniform(900, 1150)); c.rotate(r.uniform(-0.4, 0.4)); shape(c, [(-80, -36), (80, -36), (80, 36), (-80, 36)], g(0.85), 6, smooth=False, salt=k); c.restore()
    for k in range(3):
        c.arc(330 + k * 200, 1010 + 40 * (k % 2), 54, 0, 7); c.set_source_rgb(*g(0.95)); c.set_line_width(18); c.stroke()
        shape(c, [(330 + k * 200 - 26, 960 + 40 * (k % 2)), (330 + k * 200, 910 + 40 * (k % 2)), (330 + k * 200 + 26, 960 + 40 * (k % 2)), (330 + k * 200, 984 + 40 * (k % 2))], BLU, 6, smooth=False)


def needle(c, t, d, lit=True):
    HU.figure(c, K, 470, 860, 1.5, q=0.18, glow=0.3 if lit else 0.0, col=BLU, lit=lit, legs=False)
    y = 1120 - 60 * S.ease(t / d)
    c.save(); c.translate(800, y); c.rotate(0.10)
    shape(c, [(-34, -200), (34, -200), (34, 90), (-34, 90)], g(0.92), 9, smooth=False); shape(c, [(-28, -80), (28, -80), (28, 84), (-28, 84)], BLU, 0, smooth=False)
    brush(c, [(0, -200), (0, -290), (0, -380)], 9, g(0.95), taper=0.7); shape(c, [(-58, 90), (58, 90), (58, 112), (-58, 112)], g(0.6), 7, smooth=False); shape(c, [(-12, 112), (12, 112), (12, 210), (-12, 210)], g(0.6), 6, smooth=False)
    I.hand(c, 6, 60, 0.3, 0.86, 2.0, 1, 0.1, 4); c.restore(); light(c, 800, y - 40, 260, BLU, 0.6)


def sleeve(c, t, d):
    person(c, C["you"], 540, 800, 1.45, legs=False, look=(-0.8, 0.8), **S.mood("calm", 0.4))
    u = S.ease(t / (d * 0.7))
    I.limb(c, [(130, 1900), (250, 1540), (330, 1130)], 190, 120, g(0.86), 6, 10); I.limb(c, [(110, 1960), (170 + 20 * (1 - u), 1760 - 260 * (1 - u)), (216 + 90 * (1 - u), 1640 - 400 * (1 - u))], 236, 200, g(0.34), 8, 10)
    c.save(); c.translate(330, 1130); c.scale(1, -1); I.hand(c, 0, 0, 0.1, 0.86, 2.2, 1, 0.3, 5); c.restore()


def alone(c, t, d):
    shape(c, [(430, 1240), (650, 1240), (670, 1290), (410, 1290)], g(0.4), 7, smooth=False)
    person(c, C["you"], 540, 960, 0.72, look=(0.6 * math.sin(t * 1.4), -0.2), **S.mood("fear", 0.4 * S.ease(t / d)))


def chimney(c, t, d):
    S.smoke(c, 560, 640, 150, 900, t, 0.03, 60, 4, 0.30, 0.75); S.smoke(c, 560, 660, 90, 700, t, 0.12, 24, 9, 0.30, 0.5)
    shape(c, [(490, 900), (490, 640), (630, 640), (630, 900)], g(0.30), 10, smooth=False); light(c, 560, 660, 260, BLU, 0.7)


def day(c, t):
    S.words(f"DAY {min(5, 1 + int(t * 1.7))}", 230, 420, BLU)(c, 9)


def basement(c, t, d):
    M.stove(c, 560, 900, 1.05, t, BLU)
    c.save(); c.translate(230, 1500); c.restore()


def ten(c, t, d):
    S.smoke(c, 540, 1700, 500, 1500, t, 0.4, 30, 8, 0.0, 0.35)
    ppl = [C[k] for k in ("lady", "old", "friend", "you", "lady", "friend", "old", "you", "friend", "lady")]
    for k, w in enumerate(ppl):
        row = 0 if k < 4 else 1 if k < 7 else 2
        x = (150 + k * 260, 230 + (k - 4) * 310, 150 + (k - 7) * 390)[row]; y = (640, 800, 990)[row]; s = (0.74, 0.92, 1.12)[row]
        person(c, w, x, y, s, look=(0, 0), glow=0.7, col=BLU, **S.mood("dead", 1))
    light(c, 540, 1700, 1100, BLU, 0.6)


def believe(c, t, d):
    u = S.ease(t / d)
    M.cop(c, C["cop"], 230, 760, 1.15, "calm", 0.4, M.kepi, look=(0.8, 0)); M.cop(c, C["cop"], 860, 760, 1.15, "calm", 0.4, M.kepi, look=(-0.8, 0))
    HU.figure(c, K, 545, 900, 1.25, q=0.55 * S.ease((t - d * 0.5) / 0.6), glow=0.4 * u, col=BLU, lit=True)


def bearded(c, x, y, s, t, lit=False, q=0.0, look=(0, 0)):
    a = C["beard"]
    person(c, a, x, y, s, look=look, opn=1.12, smile=q, brow=0.3, glow=0.6 if lit else 0, col=BLU, eye_col=BLU if lit else None)
    if I.HIDE[0]:
        return
    c.save(); c.translate(x, y - 70 * s); c.scale(s, s); c.translate(0, -150)
    shape(c, [(-96, 20), (-70, 60), (-40, 44), (0, 34), (40, 44), (70, 60), (96, 20), (88, 120), (44, 176), (0, 186), (-44, 176), (-88, 120)], g(0.06), 5)
    shape(c, [(-34, 74), (0, 66), (34, 74), (0, 88)], g(0.35), 4)
    shape(c, [(-132, -110), (-120, -176), (-20, -206), (110, -190), (150, -150), (112, -108), (0, -92)], g(0.05), 6); c.restore()


def station(c, t, d):
    for k, (w, x, y, s) in enumerate(((C["lady"], 170, 700, 0.95), (C["old"], 900, 700, 0.95), (C["friend"], 740, 660, 0.85))):
        person(c, w, x, y, s, "back" if k != 1 else "front", **({} if k != 1 else S.mood("calm", 0.3)))
    on = t > d * 0.38
    bearded(c, 480, 820, 1.25, t, on, look=(0, 0) if on else (-0.8, 0.1))
    if on:
        light(c, 480, 620, 620, BLU, 0.7)


def tally(c, t):
    S.words("19", 380, 470)(c, t)
    if t > 1.7:
        S.words("63", 380, 860, BLU, t0=1.7)(c, t)


def chair(c, t, d):
    c.save(); c.translate(540, 1180)
    shape(c, [(-120, 0), (120, 0), (150, 60), (-150, 60)], g(0.55), 9, smooth=False)
    for x0, x1, y1 in ((-140, -150, 330), (140, 150, 330), (-104, -108, 230), (104, 108, 230)):
        brush(c, [(x0, 50), ((x0 + x1) / 2, (50 + y1) / 2), (x1, y1)], 24, g(0.45), taper=0.05)
    for x in (-112, 112):
        brush(c, [(x, 6), (x * 0.98, -170), (x * 0.94, -330)], 24, g(0.5), taper=0.05)
    for y in (-310, -220, -130):
        shape(c, [(-106, y - 22), (106, y - 22), (108, y + 22), (-108, y + 22)], g(0.6), 7, smooth=False)
    c.restore(); u = S.ease((t - d * 0.4) / 0.5)
    c.arc(810, 640, 46, 0, 7); c.set_source_rgb(*g(0.0)); c.fill_preserve(); c.set_source_rgb(*g(0.6)); c.set_line_width(14); c.stroke()
    if u > 0:
        light(c, 810, 640, 240, BLU, 0.9 * u); c.arc(810, 640, 19, 0, 7); c.set_source_rgb(*BLU); c.fill()


def trapped(c, t, d):
    for x in (170, 910):
        M.cop(c, C["cop"], x, 790, 0.66, facing="back", hat=M.kepi)
    person(c, C["you"], 540, 880, 1.25, look=(0.7 * math.sin(t * 1.8), 0), **S.mood("fear", S.ease(t / d)))


def pay(c, t, d):
    h = d * 0.42
    M.counter(c, 1200); francs(c, t, h) if t < h else valuables(c, t - h, d - h)


def made_it(c, t, d):
    for w, x, y, s in ((C["friend"], 320, 760, 1.18), (C["lady"], 770, 790, 1.10)):
        person(c, w, x, y, s, legs=False, look=((540 - x) / 500, 0), **S.mood("happy", 0.5))
    M.counter(c, 1240)
    for x in (400, 680):
        M.glass(c, x, 1170, 0.62, 0.6, (0.5, 0.5, 0.5))


def writes(c, t, d):
    bearded(c, 540, 770, 1.22, t, look=(0, 0.8)); M.counter(c, 1190); M.paper(c, [], x=520, y=1290, w=420, h=230, tilt=0.03)
    c.save(); c.translate(610 + 40 * math.sin(t * 6), 1250 + 12 * math.sin(t * 13)); c.rotate(0.6)
    shape(c, [(-9, 60), (9, 60), (12, -130), (-12, -130)], g(0.1), 5, smooth=False); I.hand(c, 6, -120, 0.2, 0.86, 1.3, 1, 0.1, 4); c.restore()


def verdict(c, t):
    S.words("26", 380, 470)(c, t)
    if t > 3.2:
        S.words("63", 380, 760, BLU, t0=3.2)(c, t)


def man_only(c, t, d):
    HU.figure(c, K, 540, 790, 1.18, q=0.20 * S.ease(t / d), lit=False)


def kind_needle(c, t, d):
    needle(c, t, d, False)


def cops_smile(c, t, d):
    for x, a in ((230, 0.8), (860, -0.8)):
        M.cop(c, C["cop"], x, 760, 1.15, "calm", 0.4, M.kepi, look=(a, 0))
    HU.figure(c, K, 545, 900, 1.25, q=0.30 * S.ease((t - d * 0.6) / 0.6), lit=False)


def franc_words(c, t):
    if t < 2.6:
        S.words("25,000 FRANCS", 220, 420, BLU, t0=0.6)(c, t)


def cases(c, t, d):
    M.pile(M.suitcase, 28, 5, 1640, 212, 168, 0.76, t0=-2.0, t1=-1.0)(c, t, d)


def not_his(c, t, d):
    HU.figure(c, K, 720, 800, 1.15, q=0.20 * S.ease((t - d * 0.3) / 0.8), lit=False, legs=False)
    person(c, C["you"], 300, 880, 1.05, legs=False, look=(0.3, 0.9) if t < d * 0.6 else (0.8, -0.1), **S.mood("fear", 0.25))
    M.counter(c, 1290); M.suitcase(c, 540, 1300, 1.0, 0.45, 4)


SPEC, BEATS = S.episode("petiot", BLU, C["you"], [
    S.shot(cases, M.cell_room, cam="pull", music=-2, calm=True, sfx=[("creak", 0.4)]),
    S.shot(not_his, PL.office, cam="push", music=-1, sfx=[("rub", 0.4)], pause=0.6),
    S.shot(hiding, PL.home, cam="push", pulse=60, music=0, sfx=[("engine", 0.0)]),
    S.shot(trapped, M.lane, cam="slow", music=-1),
    S.shot(secret, PL.alley, cam="slow", music=-3),
    S.shot(pay, PL.home, cam="slow", over=franc_words, music=-2, calm=True, out="shut"),
    M.killer(K, BLU, PL.hallway, x=500, y=800, s=1.1, q=(0.0, 0.18), lit=False, cam="push", music=-4, sfx=[("creak", 0.4)]),
    S.shot(kind_needle, PL.office, cam="push", music=-1, sfx=[("rub", 1.0)], pause=0.5),
    S.shot(alone, M.cell_room, cam="slow", music=-5, sfx=[("door", "end")], out="dark", pause=1.0),
    S.shot(made_it, PL.home, cam="slow", music=-3, pause=0.5),
    S.empty(M.roofs, chimney, cam="up", music=1, shadow=(0, 0, 1.0), pool=(540, 900, 1400, 1.0), sfx=[("rub2", 0.0)], pause=0.5),
    S.shot(basement, S.cellar, cam="slam", fg=S.behind(x=150, y=1500, s=1.8), music=4, sfx=[("creak", 0.2), ("hit", "end", 1.1), ("gong", "end")], calm=True, pause=1.0),
    S.shot(lambda c, t, d: M.bicycle(c, 560 - 30 * S.ease(t / d), 900, 1.0, t, K, (1, 1, 1)), M.lane, cam="right", music=-2, sfx=[("creak", 0.1)]),
    S.shot(cops_smile, M.lane, cam="slow", music=-3, pause=0.5),
    M.close(K, BLU, q=(0.0, 1.1), cam="slam", sfx=[("hit", "end", 1.2), ("bow", 0.0)], music=5, pause=1.0, out="ink"),
    S.shot(lambda c, t, d: M.lens(c, t, d, BLU), PL.concrete, cam="push", music=3, sfx=[("scrape", 0.2)], swell=0.6, pause=0.5),
    S.shot(M.pile(M.suitcase, 28, 5, 1640, 212, 168, 0.76), M.cell_room, cam="pull", over=M.count(72, BLU, y=430, dur=1.5), music=1, calm=True, sfx=[("slam", 0.3, 0.4), ("slam", 1.0, 0.4)], pause=0.5),
    S.shot(lambda c, t, d: bearded(c, 540, 800, 1.35, t, t > d * 0.75, 0.5 * S.ease((t - d * 0.7) / 0.5)), PL.office, cam="push", music=0, sfx=[("creak", 0.6)], out="bars"),
    S.shot(writes, PL.home, cam="slow", music=-1, sfx=[("scrape", 0.6)]),
    S.shot(station, S.cellar, cam="crash", pulse=70, music=4, sfx=[("engine", 0.0)], out="burn", pause=0.5),
    S.empty(PL.graves, cam="slow", over=verdict, music=1, pulse=46, pause=0.6, pool=(540, 800, 1300, 1.5)),
    S.shot(chair, M.cell_room, cam="push", music=-4, sfx=[("creak", 0.4), ("gong_soft", "end")], calm=True, out="bury", pause=0.9),
])
