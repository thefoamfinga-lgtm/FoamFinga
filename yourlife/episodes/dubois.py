"""Emile Dubois (Louis Amadeo Brihier Lacroix), Valparaiso, Chile, 1905-07. Accent: the pink of paper flowers. Second person = Charles Davies, the dentist who fought back and lived (not named in the video).

Sources (checked 12/31/2026): Wikipedia "Emile Dubois (murderer)" (the four in Chile: Ernesto Lafontaine, found at his desk in Santiago, Reinaldo Tillmanns, Gustavo Titius, Isidoro Challe; the dentist in June 1906, the crowd caught him; the gold watch of Lafontaine; after the earthquake he was found under a
stack of canned food, clean-shaven; shot by four riflemen in 1907; a folk saint, the dead were called usurers); Meganoticias, 15 October 2024 (elegant clothes, posed as an engineer; hundreds of prisoners ran away; "Gracias por el favor concedido" on marble plates; people ask for work, health and good
grades); Diario La Voz, 8 September 2013 (at the dentist's door he denied bad intentions, then a blow on the head that did not stun him, he shouted, people ran after the man; lock picks; visiting cards of a mining engineer; the Waltham watch that gave him away; found "under some tins"; "I die
innocent"); Atlas Obscura, "Cementerio Numero 3 de Playa Ancha" (hundreds of plates); executedtoday.com, 26 March 2013 (the claim of innocence, the four-man squad); Memoria Chilena (all foreigners, "popularly taken for usurers"). Left out because the sources disagree: the day of the execution, the dentist's
nationality, whether his bones lie under the shrine. La Voz says Challe recovered; the other sources say he died.
"""
import math
import random

from .. import crime as X, hunt as HU, ink as I, kit as KT, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (1.0, 0.24, 0.72)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="slick", hair_v=0.30, tone=0.90, top=0.90, pants=0.20, jaw=0.98, age=0.55, bags=0.9, mustache=True, build=0.98),
    "p1": dict(hair="long", hair_v=0.08, tone=0.76, top=0.52, pants=0.2, jaw=0.90, age=0.4, bags=0.9, brow=8, build=0.88, collar=False),
    "p2": dict(hair="short", hair_v=0.10, tone=0.72, top=0.36, pants=0.16, jaw=1.02, age=0.5, bags=1.0, mustache=True),
    "p3": dict(hair="long", hair_v=0.62, tone=0.78, top=0.26, pants=0.2, jaw=0.94, age=1.0, bags=1.1, brow=8, build=0.92, collar=False),
    "p4": dict(hair="short", hair_v=0.06, tone=0.80, top=0.66, pants=0.24, jaw=0.94, age=0.2, bags=0.8, build=0.94),
    "sold": dict(hair="short", hair_v=0.08, tone=0.80, top=0.22, pants=0.12, jaw=1.02, age=0.2, bags=0.8),
}
K = "dubois"


def halo(c, x, y, s, a=0.0, col=None):
    if col:
        light(c, x, y, 320 * s, col, 0.9)
    c.save(); c.translate(x, y); c.rotate(a); c.scale(s, 0.30 * s)
    for lw, v in ((54, None), (34, 1)):
        c.arc(0, 0, 160, 0, 7); c.set_source_rgb(*(I.INK if v is None else col or g(0.96))); c.set_line_width(lw); c.stroke()
    c.restore()


def shrine(c, t, d):
    X.thanks(c, t + 0.4, d * 0.8); person(c, C["p4"], 230, 1330, 1.05, "back", legs=False); person(c, C["p1"], 880, 1350, 1.0, "back", legs=False)


def no_saint(c, t, d):
    M.shade(c, K, 540, 850, 1.45, COL, eyes=0, v=0.02); u = S.ease((t - d * 0.40) / 0.45); halo(c, 540 + 90 * u, 400 + 60 * u * u, 0.95, 0.9 * u)


def dentist(c, t, d):
    X.tooth_chair(c, 790, 1560, 1.05); person(c, C["you"], 360, 800, 1.12, look=(0.5 * math.sin(t * 1.2), 0), **S.mood("calm", 0.4))


def safe(c, x, y, s, u=1.0):
    """An iron safe; u = how far the door is open. Nothing in it."""
    c.save(); c.translate(x, y); c.scale(s, s); shape(c, [(-230, 0), (-230, -480), (230, -480), (230, 0)], g(0.24), 12, smooth=False); shape(c, [(-180, -46), (-180, -434), (180, -434), (180, -46)], g(0.02), 9, smooth=False)
    for y0 in (-300, -170):
        shape(c, [(-176, y0), (176, y0), (176, y0 + 12), (-176, y0 + 12)], g(0.42), 5, smooth=False)
    w = 360 * (1 - 1.62 * u); shape(c, [(180, -434), (180 - w, -434 - 60 * u), (180 - w, -46 + 60 * u), (180, -46)], g(0.36), 11, smooth=False); q = 180 - w * 0.5
    c.save(); c.translate(q, -240); c.scale(max(0.15, abs(w) / 360), 1); c.arc(0, 0, 54, 0, 7); c.set_source_rgb(*g(0.8)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(9); c.stroke()
    for k in range(6):
        a = k * 1.047; brush(c, [(math.cos(a) * 20, math.sin(a) * 20), (math.cos(a) * 34, math.sin(a) * 34), (math.cos(a) * 46, math.sin(a) * 46)], 7, g(0.1), taper=0.05)
    c.restore(); c.restore()


def desk(c, t, d):
    safe(c, 790, 1100, 0.96, 0.55 + 0.45 * S.ease(t / d)); shape(c, [(250, 1120), (236, 640), (300, 590), (430, 590), (494, 640), (480, 1120)], g(0.13), 11)      # his chair, nobody in it
    for k in range(3):
        brush(c, [(290 + k * 74, 650), (292 + k * 74, 820), (290 + k * 74, 1080)], 6, g(0.40), taper=0.05)
    M.counter(c, 1090, 0.36); c.save(); c.translate(360, 1180); c.rotate(1.35); shape(c, [(-70, 40), (-50, -40), (50, -40), (70, 40)], g(0.75), 9, smooth=False); brush(c, [(0, 40), (2, 110), (0, 170)], 15, g(0.5), taper=0.03); c.restore(); r = random.Random(5)
    for k in range(9):
        c.save(); c.translate(r.uniform(200, 860), r.uniform(1140, 1270)); c.rotate(r.uniform(-0.7, 0.7)); shape(c, [(-66, -42), (66, -42), (66, 42), (-66, 42)], g(r.uniform(0.75, 0.96)), 6, smooth=False, salt=k); brush(c, [(-44, -14), (0, -12), (40, -14)], 6, g(0.4), taper=0.02); c.restore()


def at_door(c, t, d):
    HU.figure(c, K, 540, 770, 1.12, q=0.30 * S.ease((t - d * 0.45) / 0.8), lit=False)


def chase(c, t, d):
    u = S.ease(t / d); X.back_of(c, K, 560, 860 - 30 * u + 12 * abs(math.sin(t * 9)), 0.56 - 0.14 * u)
    for k, (w, x, y, s) in enumerate((("p2", 190, 1050, 0.74), ("p1", 900, 1060, 0.72), ("p4", 330, 1130, 0.80), ("you", 90, 1290, 1.0), ("p3", 745, 1320, 0.98), ("p2", 1010, 1290, 1.0))):
        person(c, C[w], x + 6 * math.sin(t * 9 + k), y + 16 * abs(math.sin(t * 9 + k * 1.3)), s, "back", legs=k < 3)


def pockets(c, t, d):
    M.counter(c, 560, 0.30); u = S.ease(t / 0.4); X.card(c, 450, 760 - 400 * (1 - u), 0.98, ["E. DUBOIS", "MINING ENGINEER"], -0.07); v = S.ease((t - d * 0.55) / 0.35)
    if v > 0:
        X.picks(c, 590, 1160 + 500 * (1 - v), 0.94)


def watch(c, t, d):
    X.pocket_watch(c, 540, 850, 1.18, t, COL)


def quake(c, t, d):
    dy = 14 * math.sin(t * 31) * math.exp(-t * 0.5); r = random.Random(3)
    for k in range(15):
        q = (r.random() + t * 0.16) % 1.0; s = 0.30 + 0.62 * q; x = 540 + (r.uniform(-1, 1)) * (60 + 520 * q); y = 960 + 470 * q
        person(c, C[("p2", "sold", "p4")[k % 3]], x, y + dy + 12 * abs(math.sin(t * 9 + k)), s, look=(0.5 * r.uniform(-1, 1), 0), **S.mood("fear", 0.5))


def under_cans(c, t, d):
    u = S.ease((t - d * 0.42) / 0.7); HU.figure(c, "dubois2", 540, 1010 - 70 * u, 1.04, q=0.5 * u, glow=0.7 * u, col=COL, lit=u > 0.3, legs=False); X.cans(c, 540, 1420, 1.08, 0.72 * u)


def squad(c, t, d):
    for k in range(4):
        x = 165 + k * 250; person(c, C["sold"], x, 800 + 16 * (k % 2), 0.98, look=(0, 0), **S.mood("calm", 0.6))
        if not I.HIDE[0]:
            M.kepi(c, x, 800 + 16 * (k % 2), 0.98)
            for q in range(5):
                c.arc(x, 890 + 16 * (k % 2) + q * 80, 10, 0, 7); c.set_source_rgb(*g(0.9)); c.fill()


def saint(c, t, d):
    u = S.ease((t - d * 0.62) / 0.4); HU.figure(c, K, 540, 660, 0.86, q=0.4 * u, glow=0.7 * u, col=COL, lit=u > 0.3); shape(c, [(330, 1560), (350, 1330), (730, 1330), (750, 1560)], g(0.52), 11, smooth=False); shape(c, [(310, 1330), (770, 1330), (760, 1290), (320, 1290)], g(0.70), 9, smooth=False)
    if u > 0:
        halo(c, 540, 330 - 60 * (1 - u), 0.72 * u, 0, COL)
    for w, x, s in (("p3", 150, 1.05), ("p2", 420, 0.98), ("p1", 690, 0.96), ("p4", 950, 1.05)):
        person(c, C[w], x, 1400 + 10 * math.sin(t * 2 + x), s, "back", legs=False)


def four_names(c, t, d):
    for k, n in enumerate(("ERNESTO", "REINALDO", "GUSTAVO", "ISIDORO")):
        x, y = 310 + 460 * (k % 2), 800 + 440 * (k // 2); u = S.ease((t - d * (0.34 + 0.15 * k)) / 0.3); c.save(); c.translate(x, y)
        shape(c, [(-190, 60), (-190, -230), (-150, -310), (0, -350), (150, -310), (190, -230), (190, 60)], g(0.50), 11, salt=k); shape(c, [(-220, 60), (220, 60), (230, 96), (-230, 96)], g(0.30), 9, smooth=False, salt=k)
        if u > 0:
            light(c, 0, -130, 260, COL, 0.8 * u); KT.text(c, n, 0, -100, min(92, 92 * 320 / max(1.0, KT.text_width(c, n, 92, "Anton", False))), g(0.03), "Anton", bold=False, alpha=u)
        brush(c, [(0, -290), (0, -256), (0, -214)], 11, g(0.12), taper=0.05); brush(c, [(-26, -262), (0, -262), (26, -262)], 11, g(0.12), taper=0.05); c.restore()


SPEC, BEATS = S.episode("dubois", COL, C["you"], [
    S.shot(shrine, PL.graves, cam="push", music=-3, sfx=[("rub", 0.5)]),
    S.shot(no_saint, PL.concrete, cam="slam", music=2, sfx=[("bow", 0.2), ("hit", "end", 1.1), ("gong", "end")], pause=0.9),
    S.shot(dentist, X.dentist, cam="slow", music=-4),
    S.shot(desk, PL.home, cam="slow", music=-2, sfx=[("creak", 0.4), ("gong_soft", "end")], pause=0.6),
    S.shot(at_door, PL.hallway, cam="push", music=-1, sfx=[("door", 0.2, 0.4)]),
    S.face(C["you"], "scream", cam="crash", music=3, sfx=[("slam", 0.5, 0.8), ("hit", "end", 1.0)], pause=0.8),
    S.shot(chase, S.street, cam="shake", music=2, sfx=[("rub2", 0.1)]),
    S.shot(pockets, PL.concrete, cam="slow", music=-1, calm=True, sfx=[("creak", 1.2)]),
    S.shot(watch, PL.rays, cam="slam", music=3, calm=True, sfx=[("scrape", 0.3), ("hit", "end", 1.0), ("gong", "end")], out="bloom", at=(540, 850), pause=0.9),
    S.shot(quake, X.fallen_prison, cam="shake", music=3, sfx=[("thunder", 0.1, 1.0), ("slam", 0.5, 0.7)], out="drop", pause=0.6),
    S.shot(under_cans, X.fallen_prison, cam="push", music=1, sfx=[("rub", 0.3), ("door", 1.6, 0.4), ("gong_soft", "end")], pause=0.7),
    S.shot(squad, PL.concrete, cam="slow", music=0, sfx=[("slam", "end", 1.0)], out="dark", pause=0.8),
    S.shot(saint, X.church, cam="up", music=0, sfx=[("bow", 0.5), ("gong_soft", "end")], pause=0.7),
    S.shot(four_names, PL.graves, cam="slow", music=-2, sfx=[("creak", 0.4), ("gong_soft", "end")], out="lid", pause=0.9),
])
