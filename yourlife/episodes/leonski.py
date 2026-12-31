"""Eddie Leonski, the Brownout Strangler, Melbourne, 1942. Accent: a sea green nobody else has had. Second person = Pauline Thompson (not named in the video).

Sources (checked 12/31/2026): Public Record Office Victoria, "Afraid of the darkness" (from the court file: Thompson, 31, worked the evening switchboard of a radio station, married to a policeman, met him in a restaurant; "She was singing in my ear"; found on her doorstep on 9 May;
Gladys Hosking last seen sharing her umbrella with an American soldier, 18 May; a soldier covered in mud walking back to camp; his tent searched, muddy clothes; Gallo: "I killed, Gallo, I killed"; "She had a lovely voice. I wanted that voice"); Australian Dictionary of
Biography (fair-haired, cheerful, boyish; "I wanted that voice. I choked her"; none of the women was sexually assaulted; reduced street lighting; a soldier he had confided in; United States court martial; hanged at Pentridge on 9 November 1942); Wikipedia "Eddie Leonski" (born
12 December 1917, 24 years old; brownout against air raids; Ivy McLeod found 3 May, her purse still there; Thompson six days later); State Library Victoria, Ergo (the mud, the muddy trench near the camp). The words about the voice were said about the third woman; that he said the
second had "a nice voice" is in the same file. Left out: another attack that is only alleged, his talk about two personalities.
"""
import math

from .. import crime as X, hunt as HU, ink as I, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (0.08, 0.92, 0.74)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="long", hair_v=0.16, tone=0.92, top=0.40, pants=0.2, jaw=0.88, age=0.2, bags=0.8, brow=8, build=0.86, collar=False),
    "sings": dict(hair="long", hair_v=0.16, tone=0.92, top=0.40, pants=0.2, jaw=0.88, age=0.2, bags=0.8, brow=8, build=0.86, collar=False, sing=True),
    "third": dict(hair="long", hair_v=0.34, tone=0.90, top=0.24, pants=0.16, jaw=0.90, age=0.5, bags=0.9, brow=8, build=0.84, collar=False),
    "gallo": dict(hair="short", hair_v=0.08, tone=0.72, top=0.54, pants=0.34, jaw=1.0, age=0.2, bags=0.9),
    "s1": dict(hair="short", hair_v=0.12, tone=0.84, top=0.52, pants=0.34, jaw=1.08, age=0.1),
    "s2": dict(hair="short", hair_v=0.40, tone=0.90, top=0.56, pants=0.34, jaw=0.94, age=0.1, brow=9),
    "cop": dict(hair="short", hair_v=0.10, tone=0.80, top=0.10, pants=0.08, jaw=1.04, age=0.5, mustache=True),
}
K = "leonski"


def soldier(c, w, x, y, s, **k):
    person(c, C[w], x, y, s, **k)
    if not I.HIDE[0]:
        c.save(); c.translate(x, y + 3.5 * s * math.sin(I._time[0] * 1.9 + x * 0.013)); c.scale(s, s); c.translate(0, -220); HU.BACK[0] = True; HU.wear(c, "leonski"); HU.BACK[0] = False; c.restore()


def walk_home(c, t, d):
    u = S.ease(t / d); s = 1.02 - 0.20 * u; y = 860 - 40 * u; X.back_of(c, K, 690, y + 6 * abs(math.sin(t * 6)), s); person(c, C["you"], 690 - 330 * s, y + 40 + 6 * abs(math.sin(t * 6 + 1)), s * 0.94, "back")


def voice(c, t, d):
    a = 0.35 + 0.35 * abs(math.sin(t * 5)); M.shade(c, K, 800, 830, 1.5, COL, eyes=0.0); person(c, C["sings"], 440, 1030, 1.62, legs=False, look=(-0.3, -0.5), opn=1.0, smile=0.0, brow=0.4, mouth_open=a, tilt=-0.05); X.sings(c, t, 440, 800, 9, 0.97, -1, 4, -430, 200, 220)


def dark_city(c, t, d):
    for x, a, sp in ((230, -1.9, 0.5), (640, -1.25, 0.4), (900, -1.75, 0.6)):
        b = a + 0.12 * math.sin(t * sp + x); c.save(); I.trace(c, [(x, 700), (x + math.cos(b - 0.05) * 900, 700 + math.sin(b - 0.05) * 900), (x + math.cos(b + 0.05) * 900, 700 + math.sin(b + 0.05) * 900)]); c.set_source_rgba(1, 1, 1, 0.30); c.fill(); c.restore()
    for k in range(3):                                        # bombers, far up
        x, y = 160 + k * 170 + t * 46, 430 + 60 * (k % 2); shape(c, [(x - 74, y + 8), (x, y - 12), (x + 74, y + 8), (x, y + 14)], g(0.03), 0, smooth=False); shape(c, [(x - 9, y - 46), (x + 9, y - 46), (x + 7, y + 50), (x - 7, y + 50)], g(0.03), 0, smooth=False); shape(c, [(x - 26, y + 42), (x + 26, y + 42), (x + 22, y + 54), (x - 22, y + 54)], g(0.03), 0, smooth=False)


def dinner(c, t, d):
    for w, x, y in (("s1", 190, 640), ("s2", 900, 650)):
        soldier(c, w, x, y, 0.70, look=(0.3 if x < 540 else -0.3, 0), **S.mood("happy", 0.5))
    HU.figure(c, K, 730, 800, 1.10, q=0.40 * S.ease((t - d * 0.35) / 0.8), lit=False, legs=False); person(c, C["you"], 330, 850, 1.02, legs=False, look=(0.7, 0), **S.mood("happy", 0.4)); X.cloth_table(c, 1210)


def ear(c, t, d):
    a = 0.25 + 0.35 * abs(math.sin(t * 5)); HU.figure(c, K, 700, 900, 1.36, q=0.26 * S.ease(t / d), lit=False, tilt=-0.10); person(c, C["sings"], 330, 990, 1.26, look=(0.9, -0.2), tilt=0.13, opn=1.0, smile=0.1, brow=0.4, mouth_open=a); X.sings(c, t, 400, 620, 6, 0.97, 1, 6, -250, 70, 40)


def doorstep(c, t, d):
    M.cop(c, C["cop"], 250, 800, 1.0, "calm", 0.6, M.kepi, look=(0.6, 0.95)); light(c, 620, 1160, 460, (1, 1, 0.94), 0.8); X.lady_hat(c, 640, 1168, 0.95, 0.06); X.heel(c, 850, 1172, 0.85, 0.0); X.heel(c, 540, 1240, 0.85, -0.04)


def first(c, t, d):
    shape(c, [(300, 1330), (300, 520), (780, 520), (780, 1330)], g(0.03), 13, smooth=False); shape(c, [(240, 1330), (840, 1330), (880, 1380), (200, 1380)], g(0.52), 9, smooth=False)
    for x in (-60, 820):
        shape(c, [(x, 560), (x + 320, 560), (x + 320, 1200), (x, 1200)], g(0.12), 11, smooth=False)
        for k in range(2):
            brush(c, [(x + 60 + k * 70, 1140), (x + 120 + k * 80, 860), (x + 200 + k * 84, 600)], 7, g(0.4), salt=k)
    u = S.ease((t - d * 0.35) / 0.4); light(c, 540, 1230, 460, (1, 1, 0.95), 0.9 * u); X.purse(c, 540, 1310, 1.0)


def in_rain(c, t, d):
    S.rain(c, t, 90); HU.figure(c, K, 690, 900, 1.0, q=0.20 * S.ease((t - d * 0.5) / 0.8), lit=False); person(c, C["third"], 380, 910, 0.96, look=(0.6, 0), **S.mood("calm", 0.6)); X.umbrella(c, 540, 1020, 1.02, t); S.rain(c, t + 0.31, 40, 9)


def mud(c, t, d):
    u = S.ease(t / d); s = 0.86 + 0.20 * u; y = 860; HU.figure(c, K, 540, y + 6 * abs(math.sin(t * 5)), s, q=0.0, lit=False)
    if not I.HIDE[0]:
        X.muddy(c, 540, y + 120 * s, s, 40, 5, 130, 330, 0.05); X.muddy(c, 540, y + 520 * s, s, 34, 8, 92, 470, 0.05); X.muddy(c, 540, y + 960 * s, s, 14, 3, 90, 60, 0.45)


def friend(c, t, d):
    M.shade(c, K, 800, 800, 1.30, COL, eyes=0.0); soldier(c, "gallo", 380, 960, 1.44, legs=False, look=(0.85, 0), **S.mood("fear", 0.2 + 0.7 * S.ease(t / d)))


def tent_clothes(c, t, d):
    brush(c, [(180, 470), (540, 484), (900, 470)], 9, g(0.7), taper=0.05); X.shirt(c, 590, 720, 1.0, 0.58, True, COL if t > d * 0.45 else None, (210, 600)); person(c, C["cop"], 170, 1190, 1.20, "back", legs=False); M.kepi(c, 170, 1190, 1.20, 0, False)


def why(c, t, d):
    HU.figure(c, K, 540, 760, 1.16, q=0.12 * S.ease((t - d * 0.4) / 0.6), glow=0.5, col=COL, lit=True, legs=False); M.counter(c, 1190); c.save(); c.translate(540, -60); brush(c, [(0, 0), (1, 160), (0, 330)], 8, g(0.5), taper=0.02); shape(c, [(-120, 400), (-40, 322), (40, 322), (120, 400)], g(0.20), 8, smooth=False); c.restore(); light(c, 540, 380, 420, (1, 1, 0.95), 0.7)


def wants(c, t, d):
    u = S.ease((t - d * 0.34) / 0.35); HU.figure(c, K, 540, 1450, 2.7, q=0.10 + 0.95 * u, glow=0.4 + 0.6 * u, col=COL, lit=True, tilt=0.05 * u, legs=False)


def empty_cell(c, t, d):
    light(c, 540, 1080, 560, COL, 0.55); X.cot(c, 540, 1190, 1.12, None, col=None); c.save(); c.translate(600, 1330); c.scale(1.0, 1.0); HU.wear(c, K); c.restore()


SPEC, BEATS = S.episode("leonski", COL, C["you"], [
    S.shot(walk_home, X.brownout, cam="slow", music=-3),
    S.shot(voice, PL.rays, cam="slam", music=2, sfx=[("bow", 0.1), ("hit", "end", 1.0)], pause=0.9),
    S.shot(dark_city, lambda c: M.roofs(c, 0.0, 11), cam="up", music=-3, calm=True, sfx=[("engine", 0.4)]),
    S.shot(dinner, X.dining, cam="slow", music=-4),
    S.shot(ear, M.lane, cam="push", music=-2),
    S.shot(doorstep, X.porch, cam="slam", music=3, sfx=[("hit", "end", 1.1), ("gong", "end")], out="dark", pause=1.0),
    S.shot(first, PL.alley, cam="push", music=-1, calm=True, sfx=[("rub", 0.8)]),
    S.shot(in_rain, X.woods, cam="slow", music=-1, sfx=[("drops", 0.1), ("thunder", 0.6, 0.6)], out="shut", pause=0.6),
    S.shot(mud, X.camp, cam="slow", music=1, sfx=[("rub2", 0.4), ("drops", 0.2)]),
    S.shot(friend, PL.concrete, cam="dutch", music=0, over=S.words("I KILLED", 200, 420, (0.98, 0.98, 0.98), t0=1.9), sfx=[("gong_soft", "end")], pause=0.7),
    S.shot(tent_clothes, X.tent_in, cam="slow", music=0, sfx=[("creak", 0.3), ("door", "end", 0.6)], out="bars", pause=0.6),
    S.shot(why, M.cell_room, cam="push", music=-3, sfx=[("creak", 0.3)], pause=0.8),
    S.shot(wants, PL.rays, cam="crash", music=4, pitch=10.5, pool=(540, 700, 850, 0.7), sfx=[("bow", 0.2), ("hit", "end", 1.1), ("gong", "end")], out="eye", pause=1.0),
    S.shot(empty_cell, M.cell_room, cam="slow", music=0, calm=True, sfx=[("door", 0.2, 0.7), ("gong_soft", "end")], out="ink", pause=0.9),
])
