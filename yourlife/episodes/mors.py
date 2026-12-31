"""Frederick Mors (Carl Menarik), the German Odd Fellows' Home, New York, 1914-15. Accent: violet. Second person = one of the old people in the home (75, the age of two of the dead).

Sources (checked 12/31/2026): Wikipedia "Frederick Mors" (from Vienna, came to New York in June 1914; a porter in a home with 100 old people and 250 orphans; white coat, stethoscope, "Herr Doktor"; the young ones liked him, the old ones were terrified; 17 deaths from September 1914 to January 1915; he
admitted eight, all between 65 and 78; never tried, Hudson River State Hospital, escaped in May 1916; a skeleton found in Connecticut in May 1923, taken to be his); Ephemeral New York, June 2015, after The New York Times of 1915 (he walked into the Bronx district attorney's office in a corduroy hunting
outfit and a feathered Alpine hat; "it's like putting a baby to sleep"; he said the superintendent had urged him on; the office was not convinced and sent him to be examined; the skeleton "may have been his"); Murderpedia "Carl Menarik" (2 February 1915; the deaths were listed as natural;
the people he accused were let go; never caught again); crimesolverscentral.com (the eight names and ages, no children; "probably" his bones). Wikipedia says the police came to him first; two sources say he came by himself. Left out on purpose: what he used and how, the names, the note in Connecticut.
"""
import math

from .. import crime as X, hunt as HU, ink as I, kit as KT, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (0.62, 0.36, 1.0)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="long", hair_v=0.82, tone=0.88, top=0.46, pants=0.3, jaw=0.92, age=1.0, bags=1.1, brow=8, build=0.86, collar=False),
    "o1": dict(hair="bald", hair_v=0.80, tone=0.84, top=0.24, pants=0.14, jaw=0.98, age=1.0, bags=1.3, build=0.92),
    "o2": dict(hair="short", hair_v=0.86, tone=0.82, top=0.36, pants=0.16, jaw=1.02, age=1.0, bags=1.2, mustache=True, build=0.96),
    "o3": dict(hair="long", hair_v=0.70, tone=0.90, top=0.16, pants=0.2, jaw=0.88, age=1.0, bags=1.2, brow=8, build=0.84, collar=False),
    "o4": dict(hair="bald", hair_v=0.60, tone=0.78, top=0.52, pants=0.18, jaw=0.94, age=1.0, bags=1.4, build=0.90),
    "k1": dict(hair="short", hair_v=0.14, tone=0.92, top=0.30, pants=0.16, jaw=0.90, cheek=1.08, age=0.0, bags=0.0, brow=7, build=0.86),
    "k2": dict(hair="long", hair_v=0.50, tone=0.94, top=0.62, pants=0.5, jaw=0.86, cheek=1.08, age=0.0, bags=0.0, brow=6, build=0.80, collar=False),
    "k3": dict(hair="short", hair_v=0.60, tone=0.90, top=0.44, pants=0.18, jaw=0.90, cheek=1.08, age=0.0, bags=0.0, brow=7, build=0.84),
    "da": dict(hair="slick", hair_v=0.30, tone=0.84, top=0.16, pants=0.10, jaw=1.04, age=0.6, bags=1.0, mustache=True),
    "da2": dict(hair="slick", hair_v=0.08, tone=0.88, top=0.30, pants=0.16, jaw=0.94, age=0.3, bags=0.9),
    "chief": dict(hair="bald", hair_v=0.50, tone=0.82, top=0.12, pants=0.08, jaw=1.10, age=0.8, bags=1.2, build=1.08),
    "cop": dict(hair="short", hair_v=0.10, tone=0.80, top=0.10, pants=0.08, jaw=1.06, age=0.4),
}
K, H = "mors", "morshunt"


def likes(c, t, d):
    HU.figure(c, K, 540, 650, 1.06, q=0.24 * S.ease(t / d), lit=False)
    for k, (w, x, y) in enumerate((("k1", 235, 1210), ("k2", 545, 1260), ("k3", 850, 1210))):
        person(c, C[w], x, y + 8 * abs(math.sin(t * 3 + k)), 0.66, look=((540 - x) / 500, -0.6), **S.mood("happy", 0.6))


def afraid(c, t, d):
    for w, x, y, s in (("o3", 210, 720, 0.98), ("o1", 860, 700, 1.0), ("o2", 540, 660, 1.0), ("o4", 380, 1010, 1.12), ("you", 730, 1020, 1.10)):
        person(c, C[w], x, y, s, look=(0, 0) if t > d * 0.4 else (0.8, 0), **S.mood("fear", S.ease((t - d * 0.3) / 0.5)))


def lives(c, t, d):
    person(c, C["you"], 420, 960, 0.92, look=(0.4, 0), **S.mood("calm", 0.4)); person(c, C["k3"], 720, 1230, 0.58, look=(-0.5, -0.5), **S.mood("happy", 0.4)); brush(c, [(604, 1300), (612, 1480), (606, 1760)], 17, g(0.5), taper=0.02)


def helper(c, t, d):
    HU.figure(c, K, 540, 760, 1.26, q=0.30 * S.ease((t - d * 0.6) / 0.7), lit=False, legs=False); M.counter(c, 1230)


def herr(c, t, d):
    u = S.ease(t / d); HU.figure(c, K, 790, 610 + 30 * u, 1.12, q=0.36 * u, lit=False, tilt=-0.16 * u); X.wheelchair(c, 330, 930, 0.94, C["you"], "fear", (0.8, -0.4), 0.0, 0.3)


def beds(c, t, d):
    n = 0
    for q in range(6):
        for k in range(3):
            if q == 5 and k != 1:
                continue
            x, y = 210 + k * 330, 560 + q * 176; gone = t > d * (0.16 + 0.036 * ((n * 7) % 17)); who = C[("o1", "you", "o3", "o2", "o4")[n % 5]]; n += 1
            X.cot(c, x, y, 0.40, None if gone else who, "sleep", 1, COL if gone and n == 9 else None)


def certificate(c, x, y, s, a, k):
    c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s); shape(c, [(-290, -360), (290, -356), (286, 360), (-294, 356)], g(0.94), 10, smooth=False, salt=k); shape(c, [(-262, -332), (262, -330), (258, 332), (-266, 330)], None, 4, smooth=False, salt=k)
    KT.text(c, "CERTIFICATE", 0, -238, 66, g(0.06), "Courier Prime", bold=True); KT.text(c, "OF DEATH", 0, -168, 66, g(0.06), "Courier Prime", bold=True)
    for q in range(4):
        brush(c, [(-220, -90 + q * 46), (0, -88 + q * 46), (220 - 90 * (q % 2), -90 + q * 46)], 8, g(0.45), taper=0.02, salt=q)
    c.save(); c.translate(0, 190); c.rotate(-0.10); shape(c, [(-230, -76), (230, -76), (230, 76), (-230, 76)], None, 13, smooth=False, ink=g(0.16)); KT.text(c, "NATURAL", 0, 36, 106, g(0.16), "Anton", bold=False); c.restore(); c.restore()


def on_paper(c, t, d):
    for k, (x, y, a) in enumerate(((330, 640, -0.12), (770, 690, 0.10), (420, 1010, 0.07), (640, 890, -0.04))):
        u = S.ease((t - d * 0.13 * k) / 0.22)
        if u > 0:
            c.save(); c.translate(0, -900 * (1 - u)); certificate(c, x, y, 0.86, a, k); c.restore()


def visits(c, t, d):
    s = 0.92 + 0.22 * S.ease(t / d); HU.figure(c, H, 540, 690 + 60 * s, s, q=0.24 * S.ease((t - d * 0.6) / 0.6), lit=False); person(c, C["da"], 120, 1140, 1.42, "back", legs=False)


def doubt(c, t, d):
    lk = 0.8 if t < d * 0.55 else 0.0; person(c, C["da"], 315, 760, 1.14, legs=False, look=(lk, 0), **S.mood("sick", 0.4)); person(c, C["da2"], 775, 790, 1.10, legs=False, look=(-lk, 0), **S.mood("fear", 0.35)); M.counter(c, 1170); X.phone(c, 540, 1250, 0.62)


def boss(c, t, d):
    x, y, s = 310, 900, 1.02; c.push_group(); person(c, C["chief"], x, y, s, look=(0.7, 0), **S.mood("calm", 0.6)); c.pop_group_to_source(); c.paint(); u = S.ease((t - d * 0.45) / 0.4)
    if u > 0 and not I.HIDE[0]:                               # nobody can prove it
        KT.text(c, "?", x, 500 + 40 * (1 - u), 230, g(0.97), "Anton", bold=False, outline=24, alpha=u)
    HU.figure(c, H, 770, 850, 1.04, q=0.5, glow=0.6, col=COL, lit=True)


def asylum(c, t, d):
    HU.figure(c, H, 540, 900, 0.92, q=0.5 * S.ease((t - d * 0.5) / 0.5), glow=0.7, col=COL, lit=True); M.cop(c, C["cop"], 200, 930, 0.90, "calm", 0.5, M.kepi, look=(0.6, 0)); M.cop(c, C["cop"], 880, 930, 0.90, "calm", 0.5, M.kepi, look=(-0.6, 0))


def out_he_goes(c, t, d):
    light(c, 540, 860, 420, COL, 0.8 * S.ease(t / d)); w = 40 * math.sin(t * 2.2)
    for sx in (-1, 1):                                        # curtains in the wind
        out = [(540 + sx * (268 + 10 * math.sin(q * 1.1)), 410 + q * 76) for q in range(10)]; inn = [(540 + sx * (150 + 16 * math.sin(q * 0.9 + t)) - sx * 0 + w * (q / 9) ** 1.5, 410 + q * 80) for q in range(9, -1, -1)]
        shape(c, out + inn, g(0.90), 8, smooth=False, salt=sx)
        for k in range(4):
            x = 540 + sx * (170 + k * 26); brush(c, [(x, 420), (x + w * 0.3, 740), (x + w * 0.8, 1100 + 8 * k)], 7, g(0.42), taper=0.03, salt=k)
        shape(c, [(540 + sx * 130, 396), (540 + sx * 290, 396), (540 + sx * 290, 426), (540 + sx * 130, 426)], g(0.30), 7, smooth=False, salt=sx)
    X.cot(c, 540, 1420, 1.12, None)


def bones(c, t, d):
    M.cop(c, C["cop"], 250, 600, 0.86, "calm", 0.6, M.kepi, look=(0.6, 0.9)); person(c, C["da2"], 830, 620, 0.84, look=(-0.6, 0.9), **S.mood("fear", 0.3)); u = S.ease((t - d * 0.45) / 0.4)
    shape(c, [(20, 1270), (180, 1150), (560, 1110), (900, 1140), (1060, 1270), (900, 1400), (500, 1430), (160, 1390)], g(0.03), 10); light(c, 560, 1270, 520 * u + 1, COL, 0.8 * u); c.save(); c.translate(610, 1270); c.rotate(1.52); M.skeleton(c, 0, 0, 0.76); c.restore(); X.leaves(c, 190, 1290, 170, 70, 46, 5); X.leaves(c, 640, 1400, 420, 26, 60, 8); X.leaves(c, 560, 1150, 420, 22, 40, 9)


def right(c, t, d):
    M.shade(c, K, 540, 640, 1.30, COL, eyes=S.ease((t - d * 0.45) / 0.4)); a = 1 - 0.9 * S.ease((t - d * 0.55) / (d * 0.4))
    for k, (w, x, y) in enumerate((("o1", 180, 1080), ("o3", 420, 1120), ("you", 660, 1120), ("o2", 900, 1080))):
        c.push_group(); person(c, C[w], x, y, 0.86, look=(0, 0), **S.mood("calm", 0.6)); c.pop_group_to_source(); c.paint_with_alpha(a)


SPEC, BEATS = S.episode("mors", COL, C["you"], [
    S.shot(likes, PL.hallway, cam="push", music=-4, sfx=[("creak", 0.5)]),
    S.shot(afraid, X.dining, cam="slam", music=1, sfx=[("rub2", 0.2), ("hit", "end", 1.0), ("gong", "end")], pause=0.9),
    S.shot(lives, X.rest_home, cam="slow", music=-4),
    S.shot(helper, PL.office, cam="slow", music=-3, sfx=[("rub", 0.9)]),
    S.shot(herr, PL.ward, cam="push", music=-2, sfx=[("creak", 0.4)]),
    S.shot(beds, PL.concrete, cam="slow", music=2, calm=True, sfx=[("bow", 0.3), ("hit", "end", 1.1), ("gong", "end")], over=M.count(17, (0.98, 0.98, 0.98), 390, 230, 1.0, 4.0), out="dark", pause=1.0),
    S.shot(on_paper, PL.rays, cam="slow", music=-1, calm=True, sfx=[("slam", 0.5, 0.5)]),
    S.shot(visits, X.court, cam="slow", music=-3, sfx=[("door", 0.1, 0.5)], pause=0.6),
    M.close(H, COL, PL.rays, music=4, sfx=[("scrape", 0.3), ("hit", "end", 1.1), ("gong", "end")], out="eye", pause=1.0),
    S.shot(doubt, PL.home, cam="slow", music=-3),
    S.shot(boss, PL.concrete, cam="left", music=-1, sfx=[("rub", 0.4), ("gong_soft", "end")]),
    S.shot(asylum, lambda c: X.rest_home(c, 0.12, 5), cam="slow", music=0, fg=M.f_bars, sfx=[("door", "end", 0.7)], out="bars", pause=0.6),
    S.shot(out_he_goes, X.open_window, cam="push", music=1, calm=True, sfx=[("creak", 0.4), ("rub2", 0.8)], pause=0.6),
    S.shot(bones, X.woods, cam="slow", music=0, sfx=[("rub2", 0.4), ("gong_soft", "end")], out="bury", pause=0.8),
    S.shot(right, PL.ward, cam="push", music=1, sfx=[("bow", 0.2), ("gong_soft", "end")], out="lid", pause=0.9),
])
