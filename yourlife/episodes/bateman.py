"""Mary Bateman, the Yorkshire Witch, Leeds, England, 1806. Accent: a violet as cheap as her magic. Second person = Rebecca Perigo of Bramley (not named in the video).

Sources (checked 12/30/2026): York Museums Trust, "Prisoner stories: Mary Bateman" (a penny to see the hen, letters from "Mrs or Miss Blyth" by post, money sewn into the mattress, no doctor allowed, powder mixed into a pudding, the husband managed
one spoonful, she died 24 May 1807, a week later; he sent his late wife's dresses; pennies, farthings and scrap paper in the charms; the jury needed minutes; hanged 20 March 1809; three pence to see the body); Mental Floss, "The Terrible Crimes and
False Wonders of Mary Bateman" ("Crist is coming" etched with vinegar, the eggs pushed back into the hen, an "evil wish", bags sewn into the bed for eighteen months, the three Kitchin women, the plague); Wikipedia "Mary Bateman" (the hen of Leeds, a
penny, eggs put back, hanged at York 1809, 3d a head at the infirmary); IFLScience (vinegar, a penny, the end of the world); The Lineup (the Kitchins, eighteen months). The hen is dated 1805 or 1806. Left out because sources disagree: how the hen was found out,
what was in the bottle, her pregnancy claim.
"""
import math

from .. import crime as X, hunt as HU, ink as I, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (0.78, 0.36, 1.0)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="long", hair_v=0.40, tone=0.90, top=0.56, jaw=0.90, age=0.6, bags=1.1, brow=8, build=0.86, collar=False),
    "will": dict(hair="short", hair_v=0.30, tone=0.80, top=0.30, pants=0.18, jaw=1.04, age=0.7, bags=1.2, stubble=True),
    "v1": dict(hair="bald", hair_v=0.5, tone=0.82, top=0.20, pants=0.14, jaw=1.0, age=0.8, bags=1.0),
    "v2": dict(hair="long", hair_v=0.14, tone=0.88, top=0.36, jaw=0.92, age=0.3, brow=8, build=0.86),
    "v3": dict(hair="short", hair_v=0.10, tone=0.78, top=0.46, pants=0.20, jaw=1.06, age=0.4, mustache=True),
    "k1": dict(hair="long", hair_v=0.10, tone=0.90, top=0.26, jaw=0.88, age=0.3, brow=8, build=0.84),
    "k2": dict(hair="long", hair_v=0.24, tone=0.88, top=0.34, jaw=0.92, age=0.4, brow=8, build=0.88),
    "k3": dict(hair="long", hair_v=0.70, tone=0.84, top=0.16, jaw=0.94, age=1.0, bags=1.2, brow=8, build=0.90),
}
K = "bateman"
WORDS = ("CHRIST", "IS", "COMING")


def nest(c, x, y, s):
    M.straw(c, y, 60, 5, 60 * s)


def lays(c, t, d):
    X.hen(c, 540, 860, 1.12, t); nest(c, 540, 1010, 1.0)
    for k, (x, y, a) in enumerate(((285, 1175, -0.24), (545, 1190, 0.08), (805, 1172, 0.26))):
        if t > d * (0.14 + 0.18 * k):
            X.egg(c, x, y, 0.46, WORDS, None, a)


def reads_egg(c, t, d):
    X.egg(c, 540, 830, 1.36, WORDS, None, 0.04 * math.sin(t), u=min(1, t / (d * 0.55)))


def penny_show(c, t, d):
    HU.figure(c, K, 560, 700, 1.02, q=0.24 * S.ease(t / d), lit=False, legs=False); M.counter(c, 1090); X.hen(c, 290, 1040, 0.62, t); X.egg(c, 800, 1040, 0.34, WORDS, None, 0.1)
    for k, x in enumerate((160, 540, 930)):
        person(c, C[("v1", "v2", "v3")[k]], x, 1330 + 30 * (k == 1), 0.98, "back")
    for k in range(3):
        X.coin(c, 330 + k * 200, 1160 + 14 * (k % 2), 0.8, 0.9, k) if k != 1 else None


def cursed(c, t, d):
    HU.figure(c, K, 750, 780, 1.10, q=0.20 * S.ease((t - d * 0.4) / 0.5), lit=False); person(c, C["you"], 310, 850, 1.06, arms="hold", look=(0.7, 0.1), **S.mood("sick", 0.7 * S.ease(t / d)))


def sews(c, t, d):
    X.mattress(c, 540, 850, 0.88, 0.0, seam=S.ease(t / (d * 0.7))); u = min(1.0, t / (d * 0.7)); x = 276 + 528 * u; y = 850 + 26 * math.sin(t * 7)
    for k in range(3):
        if u < 0.4 + 0.2 * k:
            X.coin(c, 600 + k * 100, 850, 0.9, 0.9, k)
    c.save(); c.translate(x + 40, y + 60); c.rotate(-2.6); I.hand(c, 0, -90, 0, 0.88, 1.9, 1, 0.1, 4); c.restore(); brush(c, [(x - 34, y + 34), (x, y), (x + 44, y - 40)], 9, X.WHITE, taper=0.2)


def powdered(c, t, d):
    M.counter(c, 1130); X.pudding(c, 540, 1080, 1.05, t, d)


def dead(c, t, d):
    M.bed(c, None, y=1010, sheet=True); person(c, C["will"], 190, 960, 1.20, "back", legs=False)


def parcel_dress(c, t, d):
    X.dress(c, 730, 820, 1.02, 0.80); person(c, C["will"], 310, 850, 1.06, look=(0.7, 0.1), **S.mood("sick", 0.5))


def unpicked(c, t, d):
    u = S.ease((t - d * 0.40) / 0.3); X.mattress(c, 540, 700, 0.88, u); X.scraps(c, 540, 850, 330, 190, 26, 4, 9, S.ease((t - d * 0.48) / 0.7))


def writes(c, t, d):
    HU.figure(c, K, 540, 700, 1.24, q=0.3 + 0.75 * S.ease((t - d * 0.5) / 0.3), glow=0.9, col=COL, lit=True, legs=False); M.counter(c, 1080)
    M.paper(c, ["My dear friends,", "Miss Blythe"], t, x=540, y=1225, w=640, h=240, size=54, rate=22, tilt=0.02)


def back_in(c, t, d):
    u = S.ease((t - d * 0.45) / 0.8); X.hen(c, 640, 860, 1.08, t, 1, fright=0.2 + 0.8 * u); nest(c, 540, 1040, 1.0); x, y = 40 + 210 * u, 880
    X.egg(c, x, y, 0.40, WORDS, COL, -1.4); I.limb(c, [(-260, 1500), (-160, 1160), (x - 90, y + 70)], 150, 90, g(0.58), 3, 9); c.save(); c.translate(x - 90, y + 64); c.rotate(-1.9); I.hand(c, 0, 0, 0, 0.84, 1.9, -1, 0.25, 5); c.restore()


def three(c, t, d):
    for k, (w, x, y, s) in enumerate((("k1", 230, 830, 0.96), ("k3", 850, 830, 0.96), ("k2", 540, 890, 1.04))):
        u = S.ease((t - d * (0.35 + 0.14 * k)) / 0.3); person(c, C[w], x, y, s, look=(0, 0), glow=0.9 * u, col=COL, **S.mood("dead" if u > 0.4 else "calm", 0.5))


def three_pence(c, t, d):
    light(c, 540, 800, 620, COL, 0.55); shape(c, [(150, 900), (930, 900), (960, 950), (120, 950)], g(0.40), 9, smooth=False)
    shape(c, [(170, 902), (180, 800), (230, 742), (300, 748), (350, 806), (440, 770), (560, 776), (700, 822), (820, 838), (856, 774), (892, 790), (910, 902), (900, 1010), (760, 990), (560, 1012), (340, 990), (180, 1010)], g(0.93), 10)
    for k in range(9):                                        # folds
        brush(c, [(230 + k * 76, 850), (222 + k * 77, 920), (232 + k * 76, 996)], 7, g(0.45), salt=k)
    shape(c, [(330, 420), (750, 420), (750, 560), (330, 560)], g(0.93), 9, smooth=False); X.K.text(c, "3 PENCE", 540, 526, 104, g(0.04), "Anton", bold=False)
    for k, x in enumerate((130, 420, 690, 960)):
        person(c, C[("v3", "v2", "v1", "k1")[k]], x, 1240 + 40 * (k % 2), 1.02, "back")


SPEC, BEATS = S.episode("bateman", COL, C["you"], [
    S.shot(lays, X.coop, cam="slow", music=-1, calm=True, sfx=[("creak", 0.3)]),
    S.shot(reads_egg, PL.rays, cam="push", music=1, calm=True, sfx=[("scrape", 0.2), ("gong_soft", "end")], pause=0.8),
    S.shot(penny_show, X.cottage, cam="pull", music=-3),
    S.shot(cursed, M.lane, cam="slow", music=-2, sfx=[("rub", 0.8)]),
    S.shot(lambda c, t, d: M.paper(c, ["My dear friends,", "you will take", "an illness", "in May"], t, size=66, rate=17, h=760), PL.rays, cam="slow", music=-2, calm=True, pitch=14, sfx=[("scrape", 0.3)]),
    S.shot(sews, PL.concrete, cam="slow", music=-2, calm=True, sfx=[("creak", 0.5)]),
    S.shot(powdered, X.cottage, cam="push", music=0, calm=True, sfx=[("drops", 0.2), ("gong_soft", "end")], out="bloom", at=(540, 900), pause=0.7),
    S.shot(dead, X.inn, cam="slam", music=2, sfx=[("hit", "end", 1.0)], out="dark", pause=0.9),
    S.shot(parcel_dress, S.hutroom, cam="slow", music=-4, sfx=[("rub2", 0.6)]),
    S.shot(unpicked, PL.concrete, cam="slow", music=0, calm=True, sfx=[("scrape", 0.6), ("slam", 1.7, 0.3)], pause=0.6),
    S.shot(writes, X.cottage, cam="slam", music=4, sfx=[("hit", "end", 1.1), ("gong", "end")], out="eye", pause=1.0),
    S.shot(back_in, X.coop, cam="slow", music=-2, calm=True, sfx=[("creak", 0.6), ("creak", 1.8)]),
    S.shot(three, X.church, cam="pull", music=1, sfx=[("gong_soft", "end")], out="burn", pause=0.7),
    S.shot(three_pence, M.cell_room, cam="slow", music=0, sfx=[("bow", 0.3), ("gong_soft", "end")], out="lid", pause=0.9),
])
