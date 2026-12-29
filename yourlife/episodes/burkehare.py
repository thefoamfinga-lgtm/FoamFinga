"""Burke and Hare, Edinburgh, 1828. Accent: sick green.

Sources (checked 12/29/2026): Wikipedia "Burke and Hare murders", National Library of Scotland, Undiscovered Scotland (Hare's lodging house; the first body was a lodger who died in November 1827
owing £4, sold to Dr Knox for £7 10s; then sixteen people in about ten months of 1828, up to £10 each; whisky, then smothered; students recognised James Wilson, Knox said it was not him and removed
the head and feet first; the lodgers found the last body under the straw after 31 October; Hare got immunity; Burke hanged 28 January 1829 before up to 25,000 and dissected in the class;
his skeleton is in the university's anatomical museum, a book said to be bound in his skin at Surgeons' Hall; what became of Hare is not known).
"""
import math
import random

from .. import hunt as HU, ink as I, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

GRN = (0.62, 0.95, 0.22)
ACCENT, LEAD = GRN, 0.12
C = {
    "you": dict(hair="long", hair_v=0.55, tone=0.82, top=0.30, jaw=0.90, age=1.0, bags=1.3, brow=8, build=0.84, collar=False),
    "doc": dict(hair="bald", hair_v=0.3, tone=0.84, top=0.08, jaw=0.98, age=0.7, bags=1.0, pants=0.08),
    "st1": dict(hair="short", hair_v=0.10, tone=0.84, top=0.30, jaw=0.94, age=0.0),
    "st2": dict(hair="slick", hair_v=0.24, tone=0.82, top=0.16, jaw=0.98, age=0.1),
    "st3": dict(hair="short", hair_v=0.35, tone=0.86, top=0.48, jaw=0.9, age=0.0),
    "lodger": dict(hair="short", hair_v=0.2, tone=0.78, top=0.32, jaw=1.0, age=0.5, stubble=True),
    "wife": dict(hair="long", hair_v=0.15, tone=0.84, top=0.42, jaw=0.86, age=0.4, brow=7, build=0.84, collar=False),
}
K = "burkehare"


def door_light(c, t, d):
    HU.figure(c, K, 540, 760, 1.12, q=0.18 * S.ease(t / d), glow=0.0, col=GRN, lit=t > d * 0.55)
    M.bottle(c, 540, 1240, 0.55)


def coins(c, t, d):
    S.casket(c, 540, 1000, 1.35, 0.5)
    r = random.Random(3); n = int(7 * min(1, t / (d * 0.6)))
    for k in range(7):
        if k < n:
            x, y = 270 + k * 90, 1200 + 20 * math.sin(k * 2)
            c.save(); c.translate(x, y); c.scale(1, 0.5); c.arc(0, 0, 44, 0, 7); c.set_source_rgb(*GRN); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(10); c.stroke(); c.restore()


def lecture(c, t, d):
    person(c, C["doc"], 540, 640, 1.2, legs=False, **S.mood("calm", 0.3))
    M.counter(c, 1180, 0.4); c.save(); c.translate(540, 1230); c.scale(1.7, 0.9); c.rotate(math.pi / 2); S.sheeted(c, 0, 60, 0.9, 0.9); c.restore()


def turn(c, t, d):
    lit = t > d * 0.5
    HU.figure(c, K, 540, 1130, 1.75, q=0.9 * S.ease((t - d * 0.5) / 0.35), glow=0.8 if lit else 0, col=GRN, lit=lit, legs=False)


def pour(c, t, d):
    u = min(1, t / (d * 0.75))
    M.bottle(c, 800, 560, 1.15, -1.95)
    if u < 1:
        brush(c, [(462, 690), (440, 860), (444, 1100)], 22, tuple(0.2 + 0.8 * v for v in GRN), taper=0.2)
    M.glass(c, 440, 1090, 1.25, 0.15 + 0.75 * u, GRN); light(c, 440, 1100, 360, GRN, 0.5)


def smother(c, t, d):
    """What you see last: two faces, then a palm."""
    u = S.ease((t - d * 0.42) / (d * 0.45))
    HU.figure(c, K, 540, 1060 + 80 * S.ease(t / d), 1.5 + 0.3 * S.ease(t / d), q=0.25, glow=0.6, col=GRN, lit=True, legs=False)
    if u > 0:
        s = 3 + 13 * u
        c.save(); c.translate(560, 2050 - 1250 * u); c.scale(1, -1); I.hand(c, 0, -60 * s, 0.0, 0.55 * (1 - 0.7 * u), s, 1, 0.5, 3); c.restore()
        c.set_source_rgba(0, 0, 0, u ** 3); c.paint()


def tag(c, t, d):
    S.sheeted(c, 540, 1150, 2.1, 0.86)
    c.save(); c.translate(760, 1330); c.rotate(0.14 + 0.05 * math.sin(t * 2)); brush(c, [(-150, -60), (-110, -40), (-70, 0)], 7, g(0.6))
    shape(c, [(-70, -60), (150, -60), (150, 80), (-70, 80), (-100, 10)], g(0.96), 8, smooth=False); S.K.text(c, "£10", 40, 50, 104, tuple(0.5 * v for v in GRN), "Anton", bold=False); c.restore()


def sixteen(c, t, d):
    n = int(16 * min(1, t / (d * 0.65)) + 0.01)
    for k in range(16):
        row, col = k // 4, k % 4
        if k < n:
            S.sheeted(c, 150 + col * 260, 800 + row * 280, 0.62 + 0.05 * row, 0.8)


def students(m, look=(0, 0.9)):
    def f(c, t, d):
        for w, x, y, s, tl in ((C["st3"], 540, 600, 1.0, 0.0), (C["st1"], 230, 700, 1.15, 0.08), (C["st2"], 850, 700, 1.15, -0.08)):
            person(c, w, x, y, s, legs=False, look=((540 - x) / 700, look[1]), tilt=tl, **S.mood(m, S.ease(t / d)))
        M.counter(c, 1240, 0.4); u = S.ease((t - d * 0.3) / 0.4)
        c.save(); c.translate(540, 1300); c.scale(1.9, 0.9); c.rotate(math.pi / 2); S.sheeted(c, 0, 60, 0.9, 0.92); c.restore(); light(c, 540, 1240, 520, GRN, 0.6 * u)
    return f


def knox(c, t, d):
    person(c, C["doc"], 540, 1380, 2.5, legs=False, look=(0, 0), **S.mood("calm", 0.4))
    a = S.ease(t / (d * 0.6))
    c.save(); c.translate(870, 1650 - 520 * a); c.rotate(0.12); shape(c, [(-26, 0), (26, 0), (30, 330), (-30, 330)], g(0.2), 9, smooth=False)
    shape(c, [(-26, 0), (26, 0), (30, -330), (4, -400), (-30, -340)], g(0.98), 9, smooth=False); c.restore()


def straw(c, t, d):
    for w, x, y, s in ((C["lodger"], 330, 660, 1.15), (C["wife"], 780, 690, 1.1)):
        person(c, w, x, y, s, look=(0.1, 0.95), **S.mood("scream", S.ease((t - d * 0.6) / 0.4)))
    u = S.ease((t - d * 0.5) / 0.4); light(c, 540, 1480, 600, GRN, 0.7 * u)
    M.straw(c, 1500, 170, 5, 170)
    c.save(); c.translate(570, 1540); c.rotate(-0.5); I.limb(c, [(60, 260), (30, 130), (0, 10)], 90, 60, g(0.3), 2); c.scale(1, -1); I.hand(c, 0, 0, 0, 0.92, 1.9 * (0.6 + 0.4 * u), 1, 0.4, 3); c.restore(); M.straw(c, 1720, 60, 9, 70)


def tells(c, t, d):
    u = S.ease((t - d * 0.45) / 0.4)
    HU.man(c, "burke", 320, 800, 1.2, q=0, glow=0, col=GRN)
    if u > 0:
        for k in range(6):
            x = 90 + k * 92; shape(c, [(x - 12, -60 + 0), (x + 12, -60), (x + 12, -60 + 2000 * u), (x - 12, -60 + 2000 * u)], g(0.5), 6, smooth=False, salt=k)
    HU.man(c, "hare", 800 + 60 * u, 840, 1.15, q=0.7 * u, glow=0.6 * u, col=GRN, lit=u > 0.3)
    c.save(); c.translate(700, 1080); I.limb(c, [(40, -120), (-20, -40), (-120, -60)], 74, 50, g(0.3), 4); I.hand(c, -120, -60, 1.5, 0.8, 1.0, 1, 0.05, 6); c.restore()


def museum(c, t, d):
    shape(c, [(250, 1560), (250, 330), (830, 330), (830, 1560)], g(0.02), 14, smooth=False)
    light(c, 540, 800, 700, GRN, 0.45); M.skeleton(c, 540, 860, 0.92)
    shape(c, [(210, 330), (870, 330), (840, 260), (240, 260)], g(0.4), 9, smooth=False); shape(c, [(200, 1560), (880, 1560), (900, 1660), (180, 1660)], g(0.4), 9, smooth=False)
    for x in (250, 830):
        brush(c, [(x, 330), (x, 900), (x, 1560)], 16, g(0.6), taper=0.02)
    if t > d * 0.5:
        c.save(); c.translate(880, 1480); c.rotate(-0.1); shape(c, [(-110, -150), (110, -150), (110, 150), (-110, 150)], g(0.5), 10, smooth=False); shape(c, [(-84, -120), (84, -120), (84, 120), (-84, 120)], None, 5, smooth=False)
        S.K.text(c, "1829", 0, 18, 66, GRN, "Anton", bold=False); c.restore()


def gone(c, t, d):
    u = S.ease(t / d)
    M.shade(c, "hare", 540 + 10 * u, 980 - 30 * u, 0.62 - 0.22 * u, GRN, back=True); S.mist(c, t, 1000, 1500, 0.6, 26, a=0.34)


C["cop"] = dict(hair="short", hair_v=0.08, tone=0.80, top=0.10, pants=0.07, jaw=1.06, age=0.4, mustache=True)


def burke(c, x, y, s, **k):
    if not I.HIDE[0]:
        HU.man(c, "burke", x, y, s, **k)


def friendly(c, t, d):
    HU.figure(c, K, 540, 800, 1.15, q=0.26 * S.ease(t / d), lit=False)


def meets(c, t, d):
    burke(c, 740, 790, 1.12, q=0.24 * S.ease((t - d * 0.4) / 0.6)); person(c, C["you"], 320, 880, 1.05, look=(0.8, -0.1), **S.mood("calm", 0.5))


def invite(c, t, d):
    burke(c, 540, 790, 1.18, q=0.24); M.lantern(c, 790, 1290, 0.9, (1.0, 0.95, 0.85), 0.6)


def couple(c, t, d):
    for w, x, y, s in ((C["lodger"], 330, 740, 1.18), (C["wife"], 780, 770, 1.10)):
        person(c, w, x, y, s, look=(0.4 * math.sin(t * 1.5), 0), **S.mood("calm", S.ease(t / d)))


def guard(c, t, d):
    M.straw(c, 1480, 150, 5, 130); burke(c, 540, 760, 1.18, q=0.0, tilt=0.03)


def search_straw(c, t, d):
    u = S.ease(t / d)
    for w, x, y, s in ((C["lodger"], 330, 690, 1.15), (C["wife"], 780, 720, 1.1)):
        person(c, w, x, y + 40 * u, s, look=(0.1, 0.95), **S.mood("fear", 0.5 * u))
    light(c, 540, 1500, 520, GRN, 0.55 * u); M.straw(c, 1500, 200, 5, 170)


def paid(c, t, d):
    person(c, C["doc"], 540, 680, 1.25, legs=False, look=(0, 0.3), **S.mood("calm", 0.4)); M.counter(c, 1210, 0.4)
    for k in range(int(7 * min(1, t / (d * 0.5)))):
        c.save(); c.translate(280 + k * 86, 1300 + 16 * math.sin(k * 2)); c.scale(1, 0.5); c.arc(0, 0, 42, 0, 7); c.set_source_rgb(*GRN)
        c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(10); c.stroke(); c.restore()


def accident(c, t, d):
    M.shade(c, K, 540, 600, 0.90, GRN, eyes=S.ease((t - d * 0.3) / 0.4)); M.bed(c, sheet=True, y=1080)


def report(c, t, d):
    M.cop(c, C["cop"], 800, 740, 1.15, "calm", 0.5, look=(-0.7, 0.1))
    for w, x, y, s in ((C["lodger"], 200, 800, 1.0), (C["wife"], 440, 860, 0.96)):
        person(c, w, x, y, s, look=(0.8, -0.1), **S.mood("fear", 0.6))


def cages(c, t, d):
    for x, y, s in ((230, 1010, 0.66), (850, 1020, 0.66), (540, 1330, 1.15)):
        M.caged_grave(c, x, y, s)


def keep_out(c, t, d):
    u = S.ease((t - d * 0.40) / 0.7)
    if u > 0 and not I.HIDE[0]:                               # somebody, far back, with a lamp
        M.shade(c, "hare", 800, 760 + 60 * (1 - u), 0.62, GRN, eyes=0); M.lantern(c, 905, 1090, 0.6, (1.0, 0.95, 0.85), 0.7 * u)
    M.caged_grave(c, 440, 1330, 1.35)


def dug_up(c, t, d):
    M.caged_grave(c, 270, 1290, 0.95)
    c.save(); c.translate(780, 1290); c.scale(1, 0.40); c.arc(0, 0, 190, 0, 7); c.restore(); c.set_source_rgb(0, 0, 0); c.fill_preserve(); c.set_source_rgb(*g(0.5)); c.set_line_width(14); c.stroke()
    light(c, 780, 1290, 260, GRN, 0.7 * S.ease(t / (d * 0.5)))
    shape(c, [(920, 1330), (980, 1230), (1060, 1300), (1100, 1360)], g(0.14), 8)


SPEC, BEATS = S.episode("burkehare", GRN, C["you"], [
    S.shot(cages, PL.graves, cam="push", music=-2, sfx=[("creak", 0.3)], calm=True),
    S.shot(keep_out, PL.graves, cam="slow", music=0, sfx=[("gong_soft", "end")], calm=True, pause=0.6),
    S.one(C["you"], "sick", M.lane, y=800, s=1.2, over=lambda c, t: S.rain(c, t), cam="slow", music=-3, sfx=[("drops", 0.0)]),
    S.shot(meets, M.shop, cam="push", music=-3),
    S.shot(invite, S.hutroom, cam="slow", music=-3, sfx=[("creak", 0.2)], out="shut"),
    S.shot(pour, PL.rays, cam="slow", music=-1, calm=True, pool=(540, 900, 900, 0.6), sfx=[("drops", 0.0)], out="dark", pause=0.6),
    S.shot(couple, S.hutroom, cam="push", music=-3),
    S.shot(guard, S.hutroom, cam="slow", music=0, sfx=[("creak", 0.6)], pause=0.5),
    S.shot(search_straw, S.hutroom, cam="down", music=2, sfx=[("creak", 0.4), ("bow", 2.0)], pause=0.5),
    S.face(C["you"], "dead", PL.rays, look=(0, 0), hush=0.5, cam="slam", music=3, sfx=[("hit", "end", 1.1), ("gong", "end")], pause=1.0),
    S.shot(lambda c, t, d: S.sheeted(c, 540, 1180, 2.0, 0.86), S.cellar, cam="push", over=S.words("WHY?", 300, 430, GRN, t0=2.4), music=-3, calm=True),
    S.shot(tag, S.cellar, cam="slow", music=0, calm=True, sfx=[("gong_soft", 0.4)], out="bars", pause=0.6),
    S.shot(lecture, PL.office, cam="right", music=-2),
    S.shot(dug_up, PL.graves, cam="slow", music=0, sfx=[("drag", 0.2)], calm=True, pause=0.5),
    S.shot(paid, PL.office, cam="push", music=-1),
    S.shot(accident, S.hutroom, cam="slow", music=1, sfx=[("bow", 1.2)]),
    S.shot(coins, S.cellar, cam="down", over=S.words("£7", 300, 430, GRN, t0=1.4), music=0, calm=True, sfx=[("slam", 0.3, 0.5)]),
    S.shot(turn, S.hutroom, cam="crash", music=3, sfx=[("bow", 0.8)], out="ink", pause=0.6),
    S.shot(smother, S.hutroom, cam="push", pulse=74, music=4, sfx=[("rub2", 0.4)], pause=0.6),
    S.shot(sixteen, S.cellar, cam="pull", music=2, over=M.count(16, GRN, dur=1.5), sfx=[("slam", 0.2, 0.4), ("slam", 0.8, 0.4)], pool=(540, 900, 1200, 1.2), pause=0.5),
    S.shot(report, M.lane, cam="slow", music=-1, out="lid"),
    S.shot(tells, PL.concrete, cam="slow", music=0, sfx=[("slam", 1.8, 0.9)]),
    S.shot(students("happy"), PL.office, cam="push", music=-1, pause=0.5),
    S.shot(museum, PL.concrete, cam="slow", music=2, sfx=[("rub", 0.2), ("gong_soft", 2.0)], calm=True, pool=(540, 800, 1000, 1.0), out="bury", pause=0.8),
])
