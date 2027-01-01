"""Baba Anujka (Ana di Pistonja), the witch of Vladimirovac in the Banat, Yugoslavia, tried in 1929. Accent: poison green. Second person = a farmer whose wife bought her "magic water".

Sources (checked 1/1/2027): Wikipedia "Baba Anujka" (the question "How heavy is that problem?" = what does he weigh, to work out the dose; "magic water" with a little arsenic; married women gave it to their husbands, who usually died after about eight days; also mixtures for soldiers; the wives said they had not
known there was poison in it; at least 50, maybe 150 dead; arrested 1928, 15 years as an accomplice, free in 1936 after eight years, died 1 September 1938); Danas / BBC News Serbian, 20 September 2024, with the local historian Simon Djarmati (she asked for the weight of the victim and said how many days it would
take; people came from all over the region; at least 50; "I am completely innocent"; she died at home two years after she was let go); Index.hr, 1 June 2020 (how heavy the problem was; "after the eighth day you will no longer have a problem"; in court she pretended not to hear unpleasant questions; about 90,
dead at 100); The Sun, Auckland, 17 August 1929 (arsenic, Serbian wives, at least 50 men, denied everything). No source names a child among the dead. Left out because the sources disagree: her exact age (born between 1836 and 1844, so "almost ninety" and "they say"), the month of the arrest, prices, the relations
in the Momirov family, the girl who was tried with her (16, not guilty).
"""
import math

from .. import crime as X, hunt as HU, ink as I, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (0.66, 1.0, 0.14)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="short", hair_v=0.12, tone=0.76, top=0.70, pants=0.14, jaw=1.10, cheek=1.06, age=0.5, bags=1.0, mustache=True, build=1.14),
    "wife": dict(hair="long", hair_v=0.10, tone=0.86, top=0.44, pants=0.2, jaw=0.88, age=0.3, bags=1.0, brow=8, build=0.88, collar=False),
    "w2": dict(hair="long", hair_v=0.24, tone=0.84, top=0.22, pants=0.2, jaw=0.92, age=0.5, bags=1.1, brow=8, build=0.90, collar=False),
    "w3": dict(hair="long", hair_v=0.50, tone=0.88, top=0.58, pants=0.2, jaw=0.86, age=0.7, bags=1.2, brow=7, build=0.86, collar=False),
    "sol": dict(hair="short", hair_v=0.16, tone=0.82, top=0.42, pants=0.3, jaw=1.0, age=0.0, bags=0.8),
    "man": dict(hair="slick", hair_v=0.30, tone=0.80, top=0.24, pants=0.12, jaw=1.02, age=0.6, bags=1.0),
    "judge": dict(hair="bald", hair_v=0.60, tone=0.86, top=0.07, pants=0.06, jaw=1.06, age=0.8, bags=1.1, mustache=True, collar=False),
    "cop": dict(hair="short", hair_v=0.08, tone=0.78, top=0.14, pants=0.10, jaw=1.08, age=0.4, mustache=True),
}
K = "anujka"


def wife(c, x, y, s, m="calm", u=0.5, look=(0, 0), w="wife", v=0.26, **k):
    person(c, C[w], x, y, s, look=look, **S.mood(m, u), **k); X.kerchief(c, x, y, s, v)
    if k.get("legs", True):
        X.skirted(c, x, y, s, 0.14, 0.7 if w == "wife" else None)


def you(c, x, y, s, m="calm", u=0.5, look=(0, 0), **k):
    """A heavy man in a waistcoat."""
    person(c, C["you"], x, y, s, look=look, **S.mood(m, u), **k)
    if not I.HIDE[0]:
        c.save(); c.translate(x, y); c.scale(s * 1.14, s)
        for sx in (-1, 1):
            shape(c, [(sx * 40, 4), (sx * 104, 20), (sx * 148, 120), (sx * 146, 478), (sx * 10, 486), (sx * 10, 220)], g(0.16), 7, smooth=False, salt=sx)
        for q in range(4):
            c.arc(0, 262 + q * 58, 8, 0, 7); c.set_source_rgb(*g(0.85)); c.fill()
        c.restore()


def tells(c, t, d):
    HU.figure(c, K, 760, 760, 1.06, q=0.12 * S.ease(t / d), lit=False, legs=False); wife(c, 290, 760, 1.08, "fear", 0.3, (0.8 if t < d * 0.7 else 0.0, 0), legs=False); M.counter(c, 1180, 0.22); X.xcandle(c, 530, 1220, 0.7, t)


def how_heavy(c, t, d):
    HU.figure(c, K, 540, 640, 1.16, q=0.34 * S.ease((t - d * 0.4) / 0.6), lit=False, legs=False); M.counter(c, 1240, 0.18); X.scale(c, 540, 640, 0.62, 0.30 * math.sin(t * 1.5))


def fight(c, t, d):
    lk = 0.0 if t > d * 0.55 else 1.0; you(c, 300, 830, 1.00, "sick", 0.1, (-0.8 * lk, 0)); wife(c, 800, 850, 0.98, "fear", 0.3, (0.8 * lk, 0))


def herbs(c, t, d):
    HU.figure(c, K, 480, 760, 1.10, q=0.22 * S.ease((t - d * 0.4) / 0.8), lit=False); X.basket(c, 790, 1240, 0.92)


def bottle(c, t, d):
    M.counter(c, 1180, 0.20); X.vial(c, 540, 990, 1.10, 0.8); X.pointing(c, 300 + 60 * S.ease(t / d), 1440, 0.34, 0.94, 0.84, 0.34)


def sick(c, t, d):
    u = S.ease((t - d * 0.45) / 0.6); you(c, 540, 720, 1.24, "sick", 0.3 + 0.5 * u, (0, 0.2 * u), legs=False, tilt=0.12 * u + 0.03 * u * math.sin(t * 2.4)); M.counter(c, 1210, 0.26); M.glass(c, 800, 1160, 0.9, 0.9 * (1 - 0.8 * S.ease(t / (d * 0.4))), (0.6, 0.6, 0.6))


def eight_days(c, t, d):
    X.tallies(c, 330, 400, 1.05, min(8, 1 + int(8 * t / (d * 0.62))), 0.95, COL); M.bed(c, C["you"], "dead" if t > d * 0.5 else "sick", 1010)


def weighed(c, t, d):
    """He is in one pan, the little bottle in the other, and the bottle is enough."""
    u = S.ease((t - d * 0.36) / (d * 0.36)); tip = -0.9 + 1.7 * u
    X.scale(c, 540, 560, 0.94, tip, you_in_pan, lambda c: X.vial(c, 0, -112, 0.46, 1.0, COL), COL)


def you_in_pan(c):
    """Only from the chest up: he sits in it."""
    you(c, 0, -222, 0.50, "fear", 0.4, (0, 0), legs=False)


def arsenic(c, t, d):
    HU.figure(c, K, 540, 740, 1.34, q=0.6 * S.ease(t / d), glow=0.7, col=COL, lit=True, legs=False); M.counter(c, 1180, 0.16)
    for k in range(5):
        on = S.ease((t - d * 0.13 * k) / 0.3); X.vial(c, 130 + k * 205, 1180 - 10 * (k % 2), 0.58 + 0.07 * k, 0.35 + 0.14 * k, tuple(0.5 + (q - 0.5) * on for q in COL) if on > 0 else None)


def queue(c, t, d):
    """They all want to see her. The last one is a policeman."""
    for k, (w, x, y, s) in enumerate((("w3", 130, 800, 0.48), ("man", 262, 792, 0.57), ("w2", 420, 780, 0.68), ("sol", 606, 770, 0.82))):
        if w in ("w2", "w3"):
            wife(c, x, y, s, "calm", 0.5, (0, 0), w, 0.5 if w == "w3" else 0.20)
        elif w == "sol":
            M.cop(c, C[w], x, y, s, "calm", 0.5, M.kepi)
        else:
            person(c, C[w], x, y, s, look=(0, 0), **S.mood("calm", 0.5)); X.fedora(c, x, y, s, v=0.3) if not I.HIDE[0] else None
    u = S.ease((t - d * 0.68) / 0.4)
    if u > 0:
        M.cop(c, C["cop"], 850 + 360 * (1 - u), 750, 1.04, "calm", 0.6, M.helmet, look=(0, 0))


def fifty(c, t, d):
    """Men's hats on nails, more and more of them."""
    n = 0
    for q in range(6):
        for k in range(5 - q % 2):
            x = 540 + (k - (4 - q % 2) / 2) * 196; y = 640 + q * 132; u = S.ease((t - d * 0.022 * ((n * 11) % 27)) / 0.2); n += 1
            if u > 0:
                c.save(); c.translate(x, y + 150); c.scale(0.50, 0.50); X.fedora(c, 0, 0, 1.0, 0.06 * math.sin(n), v=(0.16, 0.46, 0.28, 0.60)[n % 4]); c.restore()


def believed(c, t, d):
    for w, x, y, s, v in (("w2", 215, 800, 1.02, 0.14), ("w3", 870, 800, 1.00, 0.56), ("wife", 540, 850, 1.14, 0.28)):
        wife(c, x, y, s, "calm" if t < d * 0.5 else "fear", 0.4, ((540 - x) / 500 if t < d * 0.5 else 0, 0), w, v, legs=False)
    M.counter(c, 1260, 0.24)


def deaf(c, t, d):
    u = S.ease((t - d * 0.48) / 0.4); person(c, C["judge"], 800, 560, 0.98, legs=False, look=(-0.7, 0.5), **S.mood("calm", 0.9)); M.counter(c, 890, 0.30)
    if not I.HIDE[0]:
        for sx in (-1, 1):
            shape(c, [(800, 562), (800 + sx * 28, 570), (800 + sx * 38, 690), (800 + sx * 6, 690)], g(0.95), 6, smooth=False, salt=sx)
    HU.figure(c, K, 400, 960, 1.14, q=0.30 * u, lit=False, tilt=0.10 * u, legs=False); shape(c, [(-60, 1370), (1140, 1370), (1140, 1990), (-60, 1990)], g(0.15), 9, smooth=False)
    if u > 0 and not I.HIDE[0]:                               # a hand behind her ear
        c.save(); c.translate(400 + 158, 960 - 236 + 260 * (1 - u)); c.scale(1.14, 1.14); I.limb(c, [(120, 420), (130, 200), (34, 50)], 78, 46, g(0.16), 9); shape(c, [(-20, 40), (-34, -20), (-26, -76), (4, -84), (34, -40), (40, 30), (20, 60)], g(0.84), 7)
        for q in range(3):
            brush(c, [(-24 + q * 16, -66 + q * 12), (-12 + q * 14, -20 + q * 10), (-8 + q * 12, 26)], 5, taper=0.2, salt=q)
        c.restore()


def home(c, t, d):
    off = S.ease((t - d * 0.72) / 0.5); X.banat(c, () if off > 0.5 else (6,)); M.shade(c, K, 560, 1010, 0.56, COL, eyes=S.ease((t - d * 0.40) / 0.4) * (1 - off), v=0.0)


SPEC, BEATS = S.episode(K, COL, C["you"], [
    S.shot(tells, X.herb_room, cam="push", music=-4, sfx=[("creak", 0.5)], pause=0.6),
    S.shot(how_heavy, X.herb_room, cam="slam", music=1, sfx=[("creak", 0.2), ("hit", "end", 1.0), ("gong", "end")], pause=0.9),
    S.shot(fight, X.banat, cam="slow", music=-4, sfx=[("door", 1.8, 0.5)]),
    S.shot(herbs, X.banat, cam="push", music=-3, sfx=[("rub", 0.5)]),
    S.shot(bottle, M.shop, cam="slow", music=-3, calm=True, sfx=[("drops", 0.4, 0.8)], pause=0.6),
    S.shot(sick, X.cottage, cam="dutch", music=-1, sfx=[("drops", 0.2, 0.7), ("bow", 0.7)]),
    S.shot(eight_days, S.hutroom, cam="slam", music=1, sfx=[("rub2", 0.1), ("hit", "end", 1.0), ("gong_soft", "end")], out="lid", pause=0.9),
    S.shot(weighed, PL.rays, cam="slam", music=3, sfx=[("scrape", 0.5), ("hit", "end", 1.1), ("gong", "end")], out="burn", pause=1.0),
    S.shot(arsenic, PL.concrete, cam="push", music=3, sfx=[("bow", 0.3), ("gong_soft", "end")], out="eye", pause=0.8),
    S.shot(queue, X.banat, cam="slow", music=-2, sfx=[("rub", 0.5), ("slam", "end", 0.6)], pause=0.6),
    S.shot(fifty, S.hutroom, cam="slow", music=0, over=M.count(50, (0.98, 0.98, 0.98), 420, 230, 0.4, 1.4, "", "+"), sfx=[("rub2", 0.3), ("gong_soft", "end")], out="dark", pause=0.8),
    S.shot(believed, X.church, cam="push", music=-2, sfx=[("creak", 0.4)]),
    S.shot(deaf, X.court, cam="slow", music=-2, sfx=[("creak", 0.3)], pause=0.8),
    S.shot(home, None, cam="push", music=1, sfx=[("door", 0.3, 0.6), ("gong_soft", "end")], out="shut", pause=0.9),
])
