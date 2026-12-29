"""The Axeman of New Orleans, 1918-1919. Accent: amber.

Sources (checked 12/29/2026): Wikipedia "Axeman of New Orleans", The Historic New Orleans Collection, Mental Floss (May 1918 to October 1919; mostly Italian grocers attacked in bed; a panel
chiselled out of the back door; usually their own axe; nothing taken; letter dated "Hell, March 13, 1919" printed in the papers: "They have never caught me and they never will", not a human being
but a spirit, would pass over the city at 12:15 the next Tuesday night and spare any house with a jazz band playing; dance halls full and bands in hundreds of homes that night, nobody killed;
Steve Boca attacked 10 August 1919; Mike Pepitone's wife saw a large man with an axe flee on 27 October 1919; never identified).
"""
import math
import random

from .. import hunt as HU, ink as I, murder as M, places as PL, stock as S
from ..ink import g, light, person, shape

AMB = (1.0, 0.62, 0.10)
ACCENT, LEAD = AMB, 0.12
C = {
    "you": dict(hair="slick", hair_v=0.07, mustache=True, tone=0.80, top=0.80, jaw=1.02, age=0.5, bags=0.9),
    "wife": dict(hair="long", hair_v=0.07, tone=0.86, top=0.8, jaw=0.86, age=0.3, brow=8, build=0.84, collar=False),
    "ed": dict(hair="bald", hair_v=0.5, tone=0.84, top=0.7, jaw=0.94, age=0.8, bags=1.1),
    "band": dict(hair="short", hair_v=0.04, tone=0.42, top=0.10, jaw=1.0, age=0.2),
    "band2": dict(hair="short", hair_v=0.04, tone=0.50, top=0.14, jaw=0.94, age=0.5, mustache=True),
}
K = "axeman"


def store(c, t, d):
    person(c, C["you"], 540, 760, 1.25, legs=False, **S.mood("happy", 0.4 * S.ease(t / d)))
    M.counter(c, 1230)
    for k, x in enumerate((230, 850)):
        shape(c, [(x - 60, 1230), (x - 66, 1110), (x + 66, 1110), (x + 60, 1230)], g(0.7 - 0.3 * k), 8, smooth=False)


def window(c, t, d):
    HU.figure(c, K, 540, 900, 1.15, q=0, col=AMB, lit=t > d * 0.35)


def f_frame(c, t, d):
    S.f_window(c, t, d)


def chisel(c, t, d):
    M.back_door(c, S.ease((t - 0.4) / (d * 0.7)))
    a = 14 * math.sin(t * 22)
    if t < d * 0.8:
        c.save(); c.translate(420 - 60 * math.cos(t * 2), 1000 + 420 * S.ease((t - 0.4) / (d * 0.7)) + a); c.rotate(-0.5)
        shape(c, [(-20, -20), (20, -20), (16, 170), (-16, 170)], g(0.95), 7, smooth=False); shape(c, [(-34, 170), (34, 170), (30, 330), (-30, 330)], g(0.4), 8, smooth=False); c.restore()


def in_hall(c, t, d):
    M.shade(c, K, 540, 860, 0.62 + 0.10 * S.ease(t / d), AMB, eyes=S.ease((t - 0.25) / 0.2))


def on_wall(c, t, d):
    up = S.ease((t - d * 0.55) / 0.5)
    for q in (-1, 1):
        shape(c, [(540 + q * 90 - 14, 980), (540 + q * 90 + 14, 980), (540 + q * 90 + 14, 1050), (540 + q * 90 - 14, 1050)], g(0.75), 6, smooth=False)
    M.axe(c, 540, 860 - 900 * up ** 2, 1.35, 0.25)
    if t > d * 0.4:
        y = 1150 - 900 * up ** 2 + 700 * (1 - S.ease((t - d * 0.4) / 0.3))
        I.limb(c, [(980, y + 900), (800, y + 380), (560, y + 30)], 210, 120, g(0.10), 5, 9); c.save(); c.translate(540, y + 30); c.scale(1, -1); I.hand(c, 0, 0, 0.2, 0.7, 2.4, 1, 0.1, 7); c.restore()


def cash(c, t, d):
    shape(c, [(230, 1160), (250, 900), (830, 900), (850, 1160)], g(0.25), 9, smooth=False)
    r = random.Random(3)
    for k in range(12):
        x, y, a = r.uniform(320, 760), r.uniform(900, 1010), r.uniform(-0.5, 0.5)
        c.save(); c.translate(x, y); c.rotate(a); shape(c, [(-90, -44), (90, -44), (90, 44), (-90, 44)], g(0.85), 6, smooth=False, salt=k); c.arc(0, 0, 25, 0, 7); c.set_source_rgb(*g(0.45)); c.fill(); c.restore()
    shape(c, [(230, 1040), (850, 1040), (850, 1230), (230, 1230)], g(0.36), 9, smooth=False)
    S.K.text(c, "$", 540, 1190, 130, g(0.95), "Anton", bold=False)


def night(on0, on1, music=True):
    def f(c, t, d):
        if music:
            light(c, 540, 1100, 1300, AMB, 0.6); M.notes(c, t, AMB, 26, 1700, 200)
    return f


def players(c, t, d):
    b = 14 * abs(math.sin(t * 7))
    for w, x, y, s, a, fl in ((C["band2"], 800, 740, 1.05, -0.2, 1), (C["band"], 330, 780, 1.3, -0.3, 1)):
        person(c, w, x, y + b, s, legs=False, tilt=0.06 * math.sin(t * 7 + x), look=(0.3, 0), opn=0.5, smile=0.5, brow=0.7)
        M.trumpet(c, x + 10 * s, y - 165 * s + b, 0.72 * s, a + 0.06 * math.sin(t * 7), fl)
    light(c, 540, 1500, 1000, AMB, 0.6); M.notes(c, t, AMB, 9, 420, 60); M.notes(c, t, AMB, 9, 1250, 1000, 5)


def lights_out(c, t, d):
    n = int(10 * t / (d * 0.8))
    r = random.Random(8)
    for k in range(10):                                       # whole blocks going black, one after the other
        if k < n:
            x = r.uniform(-60, 900); y = 620 + k * 110
            c.rectangle(x - 220, y, 620, 420); c.set_source_rgba(0.02, 0.02, 0.025, 0.86); c.fill()


def listening(c, t, d):
    M.shade(c, K, 540, 950, 0.66, AMB, eyes=1); M.notes(c, t, AMB, 7, 1300, 500)


def hole(c, t, d):
    M.back_door(c, 1.0, s=1.55, x=700, y=820)
    u = S.ease((t - d * 0.45) / 0.3)
    if u > 0:
        for sx in (-1, 1):
            x, y = 483 + sx * 88, 1240
            light(c, x, y, 200, AMB, 0.8 * u); c.save(); c.translate(x, y); c.scale(1, 0.5 * u); c.arc(0, 0, 40, 0, 7); c.restore(); c.set_source_rgb(*AMB); c.fill()
            c.arc(x, y, 13, 0, 7); c.set_source_rgb(0, 0, 0); c.fill()


def she_saw(c, t, d):
    u = S.ease(t / d)
    M.shade(c, K, 300 - 60 * u, 760 - 10 * abs(math.sin(t * 9)), 0.95 - 0.12 * u, AMB, back=True)
    M.axe(c, 470 - 60 * u, 1010, 0.62, 0.3)
    person(c, C["wife"], 830, 1240, 1.55, legs=False, look=(-0.8, -0.1), **S.mood("scream", S.ease((t - 0.3) / 0.6)))


C["driver"] = dict(hair="short", hair_v=0.2, tone=0.82, top=0.60, jaw=0.96, age=0.2, stubble=True)
C["kid"] = dict(hair="short", hair_v=0.1, tone=0.88, top=0.6, jaw=0.86, age=0.0, build=0.78)


def bread(c, t, d):
    person(c, C["driver"], 540, 760, 1.25, arms="hold", look=(0.4 * math.sin(t * 2), 0), **S.mood("calm", 0.5))
    shape(c, [(330, 1230), (360, 1420), (720, 1420), (750, 1230)], g(0.45), 9, smooth=False)
    for k in range(4):
        x = 390 + k * 100
        shape(c, [(x - 44, 1240), (x - 36, 1130), (x, 1100), (x + 36, 1130), (x + 44, 1240)], g(0.78 - 0.1 * (k % 2)), 7, salt=k)


def in_back(c, t, d):
    u = S.ease(t / d)
    person(c, C["driver"], 540, 900 - 30 * u, 0.86 - 0.10 * u, "back")


def in_bed(c, t, d):
    M.bed(c, sheet=True); light(c, 540, 1100, 700, AMB, 0.55 * S.ease((t - d * 0.4) / 0.6))


def cut_door(c, t, d):
    M.back_door(c, 1.0); light(c, 400, 1220, 320, AMB, 0.45 * S.ease((t - d * 0.4) / 0.4))


def left_axe(c, t, d):
    light(c, 600, 1180, 460, AMB, 0.5 * S.ease((t - d * 0.4) / 0.4)); M.axe(c, 540, 1180, 1.15, 1.25)


def family(c, t, d):
    for w, x, y, s in ((C["ed"], 270, 720, 1.05), (C["wife"], 800, 740, 1.05), (C["kid"], 540, 930, 0.92)):
        person(c, w, x, y, s, look=((540 - x) / 900, 0.1), **S.mood("fear", S.ease(t / d)))


def lost(c, t, d):
    """Twelve people. Six go dark."""
    ppl = [C["you"], C["wife"], C["ed"], C["kid"]]
    for k in range(12):
        row, col = k // 4, k % 4
        dark = k in (1, 4, 6, 7, 9, 11) and t > d * 0.62 + 0.10 * (k % 6)
        if dark:
            c.push_group()
        person(c, ppl[(k * 3 + row) % 4], 165 + col * 250, 760 + row * 250, 0.60 + 0.07 * row, look=(0, 0), **S.mood("calm", 0.4))
        if dark:
            q = c.pop_group(); c.set_source_rgb(0.012, 0.012, 0.015); c.mask(q)


def toll(c, t):
    S.words("12 ATTACKED" if t < 4.2 else "6 DEAD", 200, 420, (0.98, 0.98, 0.98) if t < 4.2 else AMB, t0=1.2 if t < 4.2 else 4.2)(c, t)


def loves_jazz(c, t, d):
    if t > d * 0.6:
        M.notes(c, t, AMB, 7, 1200, 100)


def lit_up(c, t, d):
    light(c, 540, 1100, 1300, AMB, 0.6); M.notes(c, t, AMB, 26, 1700, 300)


def awake(c, t, d):
    M.bed(c, C["you"], "wake", 1010); q = max(0.0, 1 - t / (d * 0.75))      # the music gets thin
    if q > 0:
        c.push_group(); M.notes(c, t, AMB, 9, 900, 250); c.pop_group_to_source(); c.paint_with_alpha(q)


def back_in_time(c, t, d):
    M.clock(c, 0, 15 - 300 * S.ease(t / d), col=tuple(0.8 * v for v in AMB))


SPEC, BEATS = S.episode("axeman", AMB, C["you"], [
    S.empty(M.roofs, lit_up, cam="slow", music=0, shadow=(0, 0, 1.0), pool=(540, 900, 1500, 1.5)),
    S.shot(awake, PL.home, cam="push", music=-2, sfx=[("gong_soft", "end")], pause=0.6),
    S.shot(back_in_time, PL.rays, cam="slow", music=0, calm=True, sfx=[("rub", 0.0)], pool=(540, 800, 900, 0.5)),
    S.shot(store, M.shop, cam="push", music=-3),
    S.shot(lambda c, t, d: M.bed(c, C["you"], "sleep"), PL.home, cam="slow", music=-3, sfx=[("creak", 0.4)]),
    S.shot(bread, M.lane, cam="slow", music=-3, sfx=[("slam", 2.2, 0.35), ("slam", 2.8, 0.35)], out="shut"),
    S.shot(in_back, PL.hallway, cam="push", music=-1, sfx=[("creak", 0.2)], pause=0.5),
    S.shot(in_bed, PL.home, cam="slam", sfx=[("hit", "end", 1.1), ("gong", "end")], music=3, calm=True, pause=1.0),
    M.table_with(cash, M.shop, cam="push", music=-3),
    S.shot(cut_door, PL.rays, fg=S.behind(x=960, y=1480, s=1.7), cam="slow", music=0, calm=True, sfx=[("scrape", 0.4)], pool=(540, 900, 900, 0.6)),
    S.shot(left_axe, S.hutroom, cam="down", music=1, sfx=[("creak", 0.4)], calm=True, out="lid", pause=0.5),
    S.shot(family, PL.home, cam="push", music=1, pulse=60),
    S.crowd({k: C[k] for k in ("you", "ed", "driver")}, "stare", M.shop, cam="pull", music=0, y0=760, rows=4, dy=190, n0=6),
    S.shot(in_hall, PL.hallway, cam="slam", sfx=[("hit", "end", 1.1), ("bow", 0.6)], music=4, pause=0.95, shadow=(0, 0, 1.0), out="ink"),
    M.letter(["", "", "The Axeman"], PL.office, size=96, rate=5, music=-1, sfx=[("rub", 0.1)], pause=0.5),
    M.close(K, AMB, q=(0.0, 0.8), extra=loves_jazz, music=3, sfx=[("gong_soft", 1.4)]),
    S.shot(players, PL.home, cam="dutch", music=1),
    S.empty(M.roofs, night(1, 1), cam="up", music=3, swell=0.6, shadow=(0, 0, 1.0), pool=(540, 900, 1500, 1.5), out="dark"),
    S.shot(listening, M.lane, cam="slow", music=-5, sfx=[("gong_soft", "end")], pause=0.95, shadow=(0, 0, 1.0)),
    S.shot(hole, PL.rays, cam="push", music=3, calm=True, sfx=[("scrape", 0.6), ("bow", 1.6)], pool=(540, 900, 900, 0.5), out="bars", pause=0.6),
    S.shot(she_saw, PL.hallway, cam="shake", pulse=80, music=5, sfx=[("bow", 0.0)], pause=0.5),
    S.shot(lost, M.lane, cam="pull", over=toll, music=1, sfx=[("gong_soft", 3.2)], pause=0.6),
    S.empty(M.lane, lambda c, t, d: (S.mist(c, t, 1000, 1600, 0.55, 26, a=0.3), M.axe(c, 540, 1340, 0.8, 1.35)), cam="pull", music=-1, sfx=[("groan", 0.2)], out="bury", pause=0.8),
])
