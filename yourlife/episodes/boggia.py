"""Antonio Boggia, the Monster of Milan (Stretta Bagnera), 1849-62. Accent: the yellow of an oil lamp. Second person = Ester Maria Perrocchio, the owner of the house (not named in the video).

Sources (checked 12/31/2026): Wikipedia "Antonio Boggia" (the house with her as landlady; people saw him carry bricks, sand and mortar to his storeroom in Stretta Bagnera; her son went to the judge Crivelli; the false power of attorney; the file about Giovanni Comi, attacked with an axe in 1851, three months in
an asylum; her body in a niche there; three men before her: Ribbone, 1849, Meazza, Marchesotti, false powers of attorney again; hanged 8 April 1862); Focus.it, "Cold case: chi e stato il primo serial killer italiano" (quiet, above suspicion; people said she had moved to Lake Como; walled in);
breradesigndistrict.it, "The Monster of Milan" (76 years old, not heard from for several months, he ran the house in her place and raised the rent, bricks and sand); milanosegreta.co (neighbours liked him, "exact observer of religious practices"; seen at night with sacks and mason's tools; police
broke into the cellar, bodies walled up; the last civilian death sentence carried out in Milan until World War II); milanofree.it (church, gifts for the poor, a respected man; his lawyer said he was insane); mentelocale.it ("a few months" in the Senavra asylum); Il Giorno, 21 October 2025 (the narrowest
street in Milan, still there, a sharp bend). Left out because the sources disagree: her exact age (70 or 76), whether she lay under the stairs or in the cellar in the lane, the day of the hanging, what happened to his skull.
"""
import math
import random

from .. import crime as X, hunt as HU, ink as I, kit as KT, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (1.0, 0.84, 0.16)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="long", hair_v=0.80, tone=0.86, top=0.14, pants=0.2, jaw=0.94, age=1.0, bags=1.1, brow=8, build=0.90, collar=False),
    "son": dict(hair="slick", hair_v=0.14, tone=0.84, top=0.34, pants=0.18, jaw=1.0, age=0.5, bags=1.0, mustache=True),
    "judge": dict(hair="bald", hair_v=0.70, tone=0.86, top=0.08, pants=0.06, jaw=1.02, age=0.9, bags=1.1, brow=12, collar=False),
    "n1": dict(hair="long", hair_v=0.16, tone=0.84, top=0.44, pants=0.2, jaw=0.92, age=0.5, bags=1.0, brow=8, build=0.92, collar=False),
    "n2": dict(hair="long", hair_v=0.40, tone=0.88, top=0.28, pants=0.2, jaw=0.88, age=0.7, bags=1.1, brow=8, build=0.86, collar=False),
    "m1": dict(hair="short", hair_v=0.10, tone=0.78, top=0.30, pants=0.16, jaw=1.06, age=0.6, bags=1.1, stubble=True),
    "m2": dict(hair="slick", hair_v=0.24, tone=0.84, top=0.50, pants=0.18, jaw=0.96, age=0.5, bags=1.0, mustache=True),
    "m3": dict(hair="bald", hair_v=0.30, tone=0.80, top=0.22, pants=0.14, jaw=1.02, age=0.7, bags=1.2),
    "cop": dict(hair="short", hair_v=0.10, tone=0.80, top=0.10, pants=0.08, jaw=1.06, age=0.4, mustache=True),
}
K = "boggia"


def shawl(c, x, y, s, v=0.52):
    """A knitted shawl over the shoulders, so that she reads as an old lady."""
    if I.HIDE[0]:
        return
    c.save(); c.translate(x, y); c.scale(s, s)
    for sx in (1, -1):
        shape(c, [(sx * 34, -46), (sx * 96, -2), (sx * 172, 84), (sx * 168, 250), (sx * 60, 330), (-sx * 20, 380), (sx * 14, 150)], g(v + 0.08 * (sx < 0)), 7, salt=sx)
        for k in range(4):
            brush(c, [(sx * (64 + k * 26), 14 + k * 18), (sx * (70 + k * 20), 160), (sx * (18 + k * 32), 330 - k * 18)], 5, g(v * 0.5), salt=k + sx)
    c.restore()


def you(c, x, y, s, m="calm", u=0.5, look=(0, 0), **k):
    person(c, C["you"], x, y, s, look=look, **S.mood(m, u), **k); shawl(c, x, y, s)


def carries(c, t, d):
    x = 460 + 160 * S.ease(t / d); y = 800 + 9 * abs(math.sin(t * 5)); HU.figure(c, K, x, y, 1.02, q=0.16, lit=False)
    if not I.HIDE[0]:
        X.hod(c, x - 196, y + 830, 0.86); X.hod(c, x + 196, y + 840, 0.86)


def armchair(c, x, y, s, v=0.30):
    c.save(); c.translate(x, y); c.scale(s, s); shape(c, [(-220, 0), (-236, -420), (-190, -620), (0, -680), (190, -620), (236, -420), (220, 0)], g(v), 13); shape(c, [(-160, -210), (-170, -440), (-130, -570), (0, -610), (130, -570), (170, -440), (160, -210)], g(v * 0.62), 9)
    for px, py in ((-70, -480), (70, -480), (0, -400), (-70, -320), (70, -320)):
        c.arc(px, py, 10, 0, 7); c.set_source_rgb(*g(v * 2)); c.fill()
    shape(c, [(-200, -40), (-190, -220), (190, -220), (200, -40)], g(v * 1.35), 11)
    for sx in (-1, 1):
        shape(c, [(sx * 170, 0), (sx * 176, -260), (sx * 210, -310), (sx * 270, -300), (sx * 290, -240), (sx * 264, 0)], g(v * 1.15), 11); shape(c, [(sx * 200, 0), (sx * 240, 0), (sx * 232, 70), (sx * 208, 70)], g(0.10), 7, smooth=False)
    c.restore()


def not_seen(c, t, d):
    armchair(c, 540, 1420, 1.06); c.save(); c.translate(540, 1200); c.scale(1.06, 1.06)      # her shawl and her knitting
    shape(c, [(-230, -330), (-150, -400), (150, -400), (230, -330), (190, -170), (60, -130), (-70, -140), (-200, -180)], g(0.40), 9)
    for k in range(6):                                        # knitted
        brush(c, [(-200 + 8 * k, -330 + k * 28), (0, -372 + k * 40), (200 - 8 * k, -330 + k * 28)], 8, g(0.72 if k % 2 else 0.22), taper=0.05, salt=40 + k)
    for k in range(12):
        brush(c, [(-190 + k * 34, -190 + 10 * (k % 2)), (-194 + k * 35, -150), (-198 + k * 36, -112)], 6, g(0.55), taper=0.05, salt=k)
    c.arc(30, -20, 62, 0, 7); c.set_source_rgb(*g(0.92)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(8); c.stroke()
    for k in range(5):
        c.arc(30, -20, 58 - k * 9, k * 0.7, k * 0.7 + 2.4); c.set_source_rgb(*g(0.42)); c.set_line_width(5); c.stroke()
    brush(c, [(-90, -90), (30, -30), (140, 40)], 9, g(0.98), taper=0.05); brush(c, [(140, -100), (40, -20), (-70, 44)], 9, g(0.98), taper=0.05); c.restore()


def owner(c, t, d):
    you(c, 540, 900, 0.96, "calm", 0.4, (0.4 * math.sin(t * 1.2), 0))


def liked(c, t, d):
    HU.figure(c, K, 540, 740, 1.10, q=0.22 * S.ease((t - d * 0.4) / 0.8), lit=False); person(c, C["n1"], 215, 850, 1.02, look=(0.7, -0.1), **S.mood("happy", 0.6)); person(c, C["m2"], 870, 850, 1.02, look=(-0.7, -0.1), **S.mood("happy", 0.4))


def rent(c, t, d):
    HU.figure(c, K, 540, 690, 1.20, q=0.42 * S.ease((t - d * 0.5) / 0.7), lit=False, legs=False); M.counter(c, 1120)
    for k in range(4):                                        # little piles, the last ones higher
        n = int((3 + 2 * k) * S.ease((t - d * 0.12 * k) / (d * 0.3)))
        for q in range(n):
            X.coin(c, 225 + k * 210, 1330 - q * 24, 1.05, 0.9 - 0.12 * (q % 3), q)


def gossip(c, t, d):
    person(c, C["n1"], 300, 760, 1.12, look=(0.8, 0), **S.mood("calm", 0.6)); person(c, C["n2"], 790, 790, 1.08, look=(-0.8, 0), **S.mood("fear", 0.2))


def to_judge(c, t, d):
    person(c, C["judge"], 780, 690, 1.16, legs=False, look=(-0.7, 0.2), **S.mood("calm", 0.6)); shape(c, [(520, 1090), (1100, 1090), (1100, 1960), (520, 1960)], g(0.30), 11, smooth=False); shape(c, [(490, 1050), (1120, 1050), (1120, 1096), (490, 1096)], g(0.46), 9, smooth=False); person(c, C["son"], 270, 860, 1.08, look=(0.8, -0.2), **S.mood("fear", 0.35))
    if not I.HIDE[0]:                                         # a judge's bands
        for sx in (-1, 1):
            shape(c, [(780, 690), (780 + sx * 30, 700), (780 + sx * 40, 830), (780 + sx * 6, 830)], g(0.95), 6, smooth=False, salt=sx)


def fake(c, t, d):
    X.deed(c, 540, 850, 1.08, COL if t > d * 0.62 else None, S.ease(t / (d * 0.5)), fake=S.ease((t - d * 0.66) / 0.25))


def old_file(c, t, d):
    M.counter(c, 460, 0.28); X.file_box(c, 590, 860, 1.0, "COMI", "1851", None, S.ease((t - d * 0.42) / 0.5), lambda c: (M.axe(c, 10, 60, 0.74, 0.55), X.card(c, -190, 190, 0.36, ["1851"], -0.08)))


def locked_up(c, t, d):
    HU.figure(c, K, 540, 850, 1.06, q=0.5 * S.ease((t - d * 0.62) / 0.6), lit=False)


def open_it(c, t, d):
    u = S.ease((t - d * 0.38) / (d * 0.50)); shape(c, [(200, 1400), (200, 520), (880, 520), (880, 1400)], g(0.0), 9, smooth=False); X.brickwork(c, 540, 1400, 690, 890, 1.0, 5, 0.86 * u, 0.46)
    for sx in (-1, 1):
        M.cop(c, C["cop"], 540 + sx * 400, 860, 0.98, "calm", 0.6, M.kepi, look=(-0.7 * sx, 0.2))
    M.lantern(c, 540, 1470, 0.8)


def behind_it(c, t, d):
    c.set_source_rgb(0, 0, 0); c.rectangle(-200, -200, 1500, 2400); c.fill(); X.brickwork(c, 540, 1560, 1240, 1500, 1.0, 5, 0.94, 0.40); u = S.ease((t - d * 0.12) / 0.6); v = S.ease((t - d * 0.55) / 0.5)
    for w, x, y, s in (("m1", 350, 760, 0.66), ("m2", 730, 760, 0.66), ("m3", 540, 690, 0.62)):
        if v > 0:
            c.push_group(); person(c, C[w], x, y, s, legs=False, look=(0, 0), glow=0.5, col=COL, **S.mood("dead", 0.5)); c.pop_group_to_source(); c.paint_with_alpha(0.55 * v)
    c.push_group(); you(c, 540, 870, 0.96, "dead", 0.5, legs=False, glow=0.7, col=COL); c.pop_group_to_source(); c.paint_with_alpha(u); X.brickwork(c, 540, 1560, 1240, 420, 1.0, 7, 0.0, 0.40)


def three(c, t, d):
    for k, (w, x) in enumerate((("m1", 215), ("m2", 540), ("m3", 865))):
        u = S.ease((t - d * (0.10 + 0.13 * k)) / 0.25); person(c, C[w], x, 700 + 30 * (k % 2), 0.98, legs=False, look=(0, 0), glow=0.8 * u, col=COL, **S.mood("dead" if u > 0.5 else "calm", 0.5))
    M.counter(c, 1090)
    for k in range(3):
        v = S.ease((t - d * (0.46 + 0.12 * k)) / 0.25)
        if v > 0:
            X.deed(c, 225 + k * 315, 1220 + 60 * (1 - v), 0.34, COL, 1.0, tilt=(-0.10, 0.03, 0.09)[k])


def the_bend(c, t, d):
    M.shade(c, K, 548, 1010, 0.30, COL, eyes=S.ease((t - d * 0.45) / 0.4), v=0.0)


SPEC, BEATS = S.episode("boggia", COL, C["you"], [
    S.shot(carries, X.courtyard, cam="right", music=-3, sfx=[("creak", 0.4), ("rub", 1.2)]),
    S.shot(not_seen, X.cottage, cam="slam", music=1, calm=True, sfx=[("rub2", 0.1), ("hit", "end", 1.0), ("gong", "end")], pause=0.9),
    S.shot(owner, X.courtyard, cam="slow", music=-4),
    S.shot(liked, X.church, cam="slow", music=-4),
    S.shot(rent, S.hutroom, cam="push", music=-2, sfx=[("slam", 0.8, 0.2)]),
    S.shot(gossip, S.lake, cam="slow", music=-3, sfx=[("rub", 0.4)]),
    S.shot(to_judge, X.court, cam="left", music=-3, sfx=[("door", 0.1, 0.4)]),
    S.shot(fake, PL.rays, cam="slam", music=2, calm=True, pitch=13, sfx=[("scrape", 0.5), ("hit", "end", 1.0), ("gong_soft", "end")], out="burn", pause=0.8),
    S.shot(old_file, PL.concrete, cam="push", music=-1, calm=True, sfx=[("creak", 1.0)]),
    S.shot(locked_up, M.cell_room, cam="slow", music=-1, fg=M.f_bars, sfx=[("door", 1.6, 0.6)], out="bars", pause=0.6),
    S.shot(open_it, X.vault, cam="push", music=1, sfx=[("slam", 0.9, 0.4), ("slam", 1.7, 0.6)]),
    S.shot(behind_it, PL.concrete, cam="slam", music=4, sfx=[("bow", 0.2), ("hit", "end", 1.1), ("gong", "end")], out="dark", pause=1.0),
    S.shot(three, X.shed, cam="slow", music=0, sfx=[("rub2", 0.4), ("gong_soft", "end")]),
    M.close(K, COL, PL.rays, music=3, sfx=[("hit", "end", 1.1), ("gong", "end")], out="shut", pause=0.9),
    S.shot(the_bend, X.slit, cam="push", music=1, sfx=[("creak", 0.4), ("gong_soft", "end")], out="eye", pause=0.9),
])
