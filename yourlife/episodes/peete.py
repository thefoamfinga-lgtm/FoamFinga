"""Louise Peete, Los Angeles, 1920 and 1944. Accent: orange, like a warm evening in California. Second person = Jacob C. Denton (not named in the video).

Sources (checked 12/30/2026): executedtoday.com, 11 April 2016, "Louise Peete, tiger woman" (she moved into Denton's mansion, he vanished days later, she signed his checks, the "Spanish woman" and the amputated arm, life sentence, the Logans, executed 11 April 1947);
the Wikipedia text "Louise Peete" as mirrored on cavac.at (a mysterious Spanish-looking woman shot him, his arm was amputated and he was ashamed; the bank noticed the signature, she said he signed with his left hand; a load of dirt for mushrooms in the
basement; his daughter hired an attorney, a detective found him under the stairs; Margaret Logan believed she was innocent); unknownmisandry.blogspot.com, September 2011, with 1920s-40s newspapers (moved in, he was gone about a week later, "dreadfully ashamed"; paroled in 1939
after 18 years; "did not want anyone to see her because of the disfiguring injuries"; the June, July and August parole reports in another handwriting; the grave at the foot of the avocado tree); Calisphere / Los Angeles Public Library (a ton of soil for the basement,
Denton's favorite mushrooms); Palisadian-Post, 30 October 2014 (forged signatures of Margaret Logan on the parole reports, found 20 December 1944, facial injuries as the excuse). Left out because sources disagree: the exact days, how they died, her husbands,
the other deaths around her.
"""
import math

from .. import crime as X, hunt as HU, ink as I, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (1.0, 0.50, 0.08)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="slick", hair_v=0.40, tone=0.84, top=0.46, pants=0.18, jaw=1.02, age=0.6, bags=1.0, brow=12),
    "nb1": dict(hair="long", hair_v=0.16, tone=0.88, top=0.62, jaw=0.90, age=0.3, brow=8, build=0.86),
    "nb2": dict(hair="short", hair_v=0.10, tone=0.80, top=0.28, pants=0.16, jaw=1.04, age=0.5, mustache=True),
    "det": dict(hair="short", hair_v=0.08, tone=0.80, top=0.20, pants=0.12, jaw=1.06, age=0.5, bags=1.1),
    "girl": dict(hair="long", hair_v=0.10, tone=0.92, top=0.70, jaw=0.86, age=0.0, bags=0.6, brow=9, build=0.80, collar=False),
    "marg": dict(hair="long", hair_v=0.74, tone=0.90, top=0.58, jaw=0.92, age=0.8, bags=1.0, brow=8, build=0.88),
    "cop": dict(hair="short", hair_v=0.08, tone=0.80, top=0.10, pants=0.08, jaw=1.04, age=0.4),
}
K = "peete"


def gossip(c, t, d):
    for q, (w, x) in enumerate((("nb1", 215), ("nb2", 520))):
        person(c, C[w], x, 1290 + 20 * q, 0.80, "back", tilt=(0.08 if q == 0 else -0.08) * S.ease((t - d * 0.3) / 0.5))


def upstairs(c):
    X.mansion(c, (1,))


def both(c, t, d):
    X.soil(c, 330, 1330, 0.72); person(c, C["you"], 500, 800, 1.02, arms="float", look=(0.3 * math.sin(t), 0), **S.mood("fear", 0.6 * S.ease(t / d)))


def moves_in(c, t, d):
    HU.figure(c, K, 740, 800, 1.06, q=0.24 * S.ease((t - d * 0.4) / 0.6), lit=False); M.suitcase(c, 520, 1560, 1.05, 0.45); M.suitcase(c, 960, 1580, 0.95, 0.30, 2); person(c, C["you"], 270, 850, 1.04, look=(0.8, -0.1), **S.mood("happy", 0.5))


def her_story(c, t, d):
    X.one_arm(c, C["you"], 540, 780, 1.18, "sick", 0.6, (0.2 * math.sin(t), 0.4))


def signs_it(c, t, d):
    M.counter(c, 560, 0.24); X.cheque(c, 540, 900, 0.96, u=min(1.0, t / (d * 0.72)), wobble=1.0)


def orders(c, t, d):
    u = S.ease(t / (d * 0.6)); X.soil(c, 400, 1350, 1.0, u, S.ease((t - d * 0.6) / (d * 0.35))); HU.figure(c, K, 830, 830, 0.96, q=0.24 * S.ease((t - d * 0.4) / 0.6), lit=False)


def under_stairs(c, t, d):
    a = 0.22 * math.sin(t * 2.6); person(c, C["girl"], 180, 930, 0.88, look=(0.8, 0.5), **S.mood("fear", 0.5)); person(c, C["det"], 480, 820, 1.02, look=(0.6, 0.9), **S.mood("calm", 0.5)); X.stetson(c, 480, 820, 1.02, 0.0, False) if not I.HIDE[0] else None
    X.soil(c, 830, 1420, 0.62); X.shovel(c, 700, 1100, 0.95, 0.30 + a); M.lantern(c, 350, 1300, 0.9)


def two_arms(c, t, d):
    u = S.ease((t - d * 0.35) / 0.4)
    for q, sx in enumerate((-1, 1)):
        x, y = 540 + sx * 215, 1010 + 560 * (1 - u); light(c, x, y - 60, 460, COL, 0.9 * u)
        I.limb(c, [(x + sx * 90, y + 900), (x + sx * 50, y + 520), (x + sx * 8, y + 60)], 230, 140, g(0.46), 30 + q, 9); shape(c, [(x - 84 + sx * 8, y + 110), (x + 84 + sx * 8, y + 110), (x + 80 + sx * 6, y + 50), (x - 80 + sx * 6, y + 50)], g(0.95), 7, smooth=False)
        c.save(); c.translate(x, y); c.rotate(sx * 0.12); c.scale(1, -1); I.hand(c, 0, 0, 0.0, 0.86, 4.3, -sx, 0.36, 40 + q * 9); c.restore()
    X.soil(c, 540, 1960, 1.5)


def life(c, t, d):
    HU.figure(c, K, 540, 960, 1.10, q=0.10 + 0.85 * S.ease((t - d * 0.55) / 0.4), glow=0.6, col=COL, lit=True)


def new_home(c, t, d):
    X.with_him(K, C["marg"], "happy", 0.5, q=0.26)(c, t, d); M.suitcase(c, 940, 1600, 0.95, 0.4)


def gone_too(c, t, d):
    c.push_group(); person(c, C["marg"], 300, 850, 1.02, look=(0, 0), **S.mood("calm", 0.4)); c.pop_group_to_source(); c.paint_with_alpha(1 - 0.96 * S.ease((t - d * 0.08) / (d * 0.32)))
    HU.figure(c, K, 730, 780, 1.12, q=0.26 * S.ease((t - d * 0.4) / 0.5), lit=False)


def same_hand(c, t, d):
    X.two_names(c, 540, 830, 1.0, 1.0, S.ease((t - d * 0.25) / (d * 0.45)), "PAROLE REPORT", COL)


def tree_grave(c, t, d):
    shape(c, [(470, 1270), (800, 1262), (880, 1440), (420, 1452)], g(0.0), 12, smooth=False); light(c, 640, 1330, 520, COL, 0.95 * S.ease((t - d * 0.5) / 0.3))
    M.cop(c, C["cop"], 165, 880, 0.94, "calm", 0.5, M.kepi, look=(0.6, 0.8)); X.shovel(c, 395, 1130, 0.95, 0.24 + 0.16 * math.sin(t * 2.6) * (t < d * 0.5)); person(c, C["det"], 940, 900, 0.90, look=(-0.6, 0.8), **S.mood("fear", 0.4))


def last_walk(c, t, d):
    u = S.ease(t / d); M.shade(c, K, 540, 900 + 20 * u, 0.86 - 0.36 * u, COL, eyes=0.0, back=True)


SPEC, BEATS = S.episode("peete", COL, C["you"], [
    S.shot(gossip, upstairs, cam="push", music=-1, sfx=[("creak", 0.5)]),
    S.shot(both, X.basement, cam="slow", music=1, sfx=[("drops", 0.1), ("gong_soft", "end")], pause=0.8),
    S.shot(moves_in, lambda c: X.mansion(c, (0, 1, 2)), cam="slow", music=-4),
    S.shot(X.fade(C["you"], "calm", 1.12, y=800, t0=0.15), X.dining, cam="slow", music=-2, sfx=[("rub", 0.3)], out="dark"),
    S.shot(her_story, PL.ward, cam="push", music=-2, sfx=[("rub2", 0.4)]),
    S.shot(signs_it, PL.office, cam="slow", music=-2, calm=True, sfx=[("scrape", 0.3)]),
    S.shot(orders, X.basement, cam="slow", music=-1, sfx=[("drag", 0.2)]),
    S.shot(under_stairs, X.basement, cam="push", music=0, sfx=[("scrape", 0.3), ("scrape", 1.7)], out="bury"),
    S.shot(two_arms, PL.rays, cam="slam", music=4, sfx=[("hit", "end", 1.1), ("gong", "end")], pause=1.0),
    S.shot(life, M.cell_room, cam="slow", music=0, fg=M.f_bars, over=S.words("18 YEARS", 210, 420, COL, t0=1.7), sfx=[("door", 0.9)], out="bars", pause=0.6),
    S.shot(new_home, PL.home, cam="slow", music=-3),
    S.shot(gone_too, PL.hallway, cam="slow", music=-1, sfx=[("rub", 0.5)]),
    S.shot(same_hand, PL.concrete, cam="slam", music=3, calm=True, sfx=[("scrape", 0.6), ("hit", "end", 1.0)], pause=0.9),
    S.shot(tree_grave, X.garden, cam="push", music=1, sfx=[("scrape", 0.3), ("gong", "end")], out="bloom", at=(640, 1330), pause=0.8),
    S.shot(last_walk, PL.hallway, cam="slow", music=0, sfx=[("gong_soft", "end")], out="shut", pause=0.9),
])
