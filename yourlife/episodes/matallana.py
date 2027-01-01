"""Nepomuceno Matallana, "Doctor Mata", the false lawyer of Bogota, 1936-47. Accent: hot pink. Second person = the merchant Alfredo Forero Vanegas (not named in the video).

Sources (checked 1/1/2027): Banco de la Republica, Credencial Historia 169, Mario Aguilera Pena, December 2003 (cards "abogado titulado e inscrito"; clients: rich people who were alone; telegrams and forged letters in the name of people who had disappeared; August 1947 to the moor of Calderitas, where he wanted
signatures; his helper Hipolito Herrera fired and later led the police to the body; about 30 dead according to the press, one proven; 24 years); El Tiempo, 20 November 2018 (for months after a client was gone long letters came "from him"; power of attorney over everything; convicted only of this one; died in
prison 25 January 1960); El Heraldo, 12 April 2014 (a cheap piece of land; Mercedes Lopez, who worked for him and was secretly his partner, pressed judges and newspapers; Herrera was tortured and then showed the place); Las2orillas, 18 March 2014 (Herrera tied to a post while soup was cooked in front of him;
Merceditas Lopez); Wikipedia "Nepomuceno Matallana" (he showed where the body was in exchange for broth; one conviction); Infobae, 9 July 2023 (the diploma was forged). "Mata" is Spanish for "he kills". Left out because the sources disagree or only one has it: when the university of his diploma had closed, who
gave the order to fire, the finger and the ring, the number of other cases, his years in hiding.
"""
import math

from .. import crime as X, hunt as HU, ink as I, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (1.0, 0.30, 0.62)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="bald", hair_v=0.78, tone=0.82, top=0.30, pants=0.18, jaw=1.00, age=1.0, bags=1.2, mustache=True, build=0.94),
    "mer": dict(hair="long", hair_v=0.06, tone=0.76, top=0.58, pants=0.2, jaw=0.88, age=0.25, bags=0.8, brow=8, build=0.86, collar=False),
    "help": dict(hair="short", hair_v=0.06, tone=0.68, top=0.52, pants=0.20, jaw=1.06, age=0.5, bags=1.1, stubble=True, build=1.04),
    "fam1": dict(hair="long", hair_v=0.40, tone=0.84, top=0.20, pants=0.2, jaw=0.88, age=0.7, bags=1.1, brow=8, build=0.88, collar=False),
    "fam2": dict(hair="slick", hair_v=0.10, tone=0.80, top=0.44, pants=0.2, jaw=0.98, age=0.2, bags=0.8),
    "judge": dict(hair="slick", hair_v=0.66, tone=0.84, top=0.06, pants=0.06, jaw=1.04, age=0.8, bags=1.2, collar=False),
    "ed": dict(hair="short", hair_v=0.16, tone=0.82, top=0.86, pants=0.14, jaw=0.96, age=0.4, bags=1.0),
    "cop": dict(hair="short", hair_v=0.08, tone=0.72, top=0.14, pants=0.10, jaw=1.06, age=0.4, mustache=True),
}
K = "matallana"


def rack(c, t, d):
    X.hat_rack(c, 540, 1500, 1.06, 5, None, 0.0, t)


def envelopes(c, t, d, n=13, y1=1900, seed=3, k0=0.0):
    import random
    r = random.Random(seed)
    for k in range(n):
        x, w, a, q = r.uniform(90, 990), r.uniform(0.34, 0.56), r.uniform(-0.6, 0.6), r.random(); y = -200 + ((q + t * 0.16 + k0) % 1) * (y1 + 300)
        c.save(); c.translate(x + 26 * math.sin(t * 1.2 + k), y); c.rotate(a + 0.3 * math.sin(t + k)); X.envelope(c, 0, 0, w, 0.9, k); c.restore()


def read_letter(c, t, d):
    lk = (0, 0.9) if t < d * 0.55 else (0, 0); person(c, C["fam1"], 320, 700, 1.10, legs=False, look=(0.3 if t < d * 0.55 else 0, lk[1]), **S.mood("fear", 0.3)); person(c, C["fam2"], 780, 720, 1.10, legs=False, look=(-0.3 if t < d * 0.55 else 0, lk[1]), **S.mood("fear", 0.2)); M.counter(c, 1210, 0.20)
    c.save(); c.translate(540, 1090); c.rotate(-0.04); shape(c, [(-230, -270), (230, -266), (226, 250), (-232, 248)], g(0.95), 11, smooth=False)
    for q in range(7):
        if t > d * 0.05 * q:
            brush(c, [(-190, -200 + q * 50), (-60, -206 + q * 50), (70, -196 + q * 50), (190 - 110 * (q == 6), -200 + q * 50)], 8, g(0.30), taper=0.05, salt=q)
    X.autograph(c, 0, 190, 180, 4, S.ease((t - d * 0.40) / 0.5), COL if t > d * 0.6 else None); c.restore()


def merchant(c, t, d):
    person(c, C["you"], 500, 820, 1.02, look=(0.4 * math.sin(t * 1.1), 0), **S.mood("calm", 0.5))
    if not I.HIDE[0]:
        X.suit(c, 500, 820, 1.02, 0.34, 0.1); X.fedora(c, 500, 820, 1.02, v=0.46)
        brush(c, [(700, 1330), (704, 1600), (708, 1890)], 17, g(0.10), taper=0.05); brush(c, [(664, 1322), (700, 1300), (736, 1330)], 21, g(0.10), taper=0.1)


def office(c, t, d):
    HU.figure(c, K, 470, 690, 1.16, q=0.30 * S.ease((t - d * 0.45) / 0.8), lit=False, legs=False); M.counter(c, 1110, 0.18); X.card(c, 640, 1215, 0.54, ("N. MATALLANA", "ABOGADO TITULADO", "E INSCRITO"), -0.05)


def plan(c, t, d):
    M.counter(c, 560, 0.20); X.land_plan(c, 540, 930, 0.94, S.ease(t / (d * 0.55))); X.pointing(c, 800 - 80 * S.ease((t - d * 0.5) / 0.6), 1262, -0.30, 1.0, 0.84, 0.10)


def up_there(c, t, d):
    person(c, C["help"], 830, 830, 0.84, look=(-0.6, 0), **S.mood("calm", 0.5)); HU.figure(c, K, 560, 780, 0.98, q=0.26 * S.ease((t - d * 0.5) / 0.7), lit=False); person(c, C["you"], 215, 870, 0.90, look=(0.8, 0), **S.mood("fear", 0.3))
    if not I.HIDE[0]:
        X.suit(c, 215, 870, 0.90, 0.34, 0.1); X.fedora(c, 215, 870, 0.90, v=0.46)
    if t > d * 0.46:
        u = S.ease((t - d * 0.46) / 0.35); X.deed(c, 396, 1200 + 160 * (1 - u), 0.30, None, 1.0, title="PODER", tilt=0.08)


def gone(c, t, d):
    """Only his hat and his stick are left up there."""
    X.frailejon(c, 236, 1260, 0.92, 3, 0.36); X.frailejon(c, 910, 1210, 0.74, 5, 0.34); S.mist(c, t, 900, 1300, 0.92, 20, 9, 0.28)
    X.oval(c, 560, 1318, 260, 30, 0.02, 0); brush(c, [(300, 1366), (560, 1338), (850, 1300)], 23, g(0.03), taper=0.03); brush(c, [(300, 1364), (560, 1336), (850, 1298)], 9, g(0.62), taper=0.05); brush(c, [(292, 1330), (282, 1356), (304, 1380)], 23, g(0.03), taper=0.1)
    c.save(); c.translate(560, 1530); c.rotate(-0.08); c.scale(1.12, 1.12); X.fedora(c, 0, 0, 1.0, v=0.42); c.restore()


def secret(c, t, d):
    u = S.ease((t - d * 0.50) / 0.5); person(c, C["mer"], 420, 760, 1.12, legs=False, look=(0.5 if t < d * 0.45 else 0.0, 0), **S.mood("calm", 0.5)); M.counter(c, 1170, 0.26)
    X.photo(c, 800, 960, 0.60, lambda c: (person(c, C["you"], -70, 60, 0.62, legs=False, look=(0, 0), **S.mood("happy", 0.5)), person(c, C["mer"], 78, 70, 0.60, legs=False, look=(0, 0), **S.mood("happy", 0.5))) if not I.HIDE[0] else None, 0.05)
    for k, x in enumerate((250, 460)):                        # two cups
        X.oval(c, x, 1300, 74, 16, 0.35, 6); shape(c, [(x - 52, 1210), (x - 42, 1284), (x + 42, 1284), (x + 52, 1210)], g(0.90), 8, smooth=False); X.oval(c, x, 1210, 52, 12, 0.25, 6)
        for q in range(3):
            X.blob(c, x + 8 * math.sin(t * 2 + q + k), 1180 - q * 40 - 10 * math.sin(t), 26 + q * 8, 0.9, 0.16)


def not_a_word(c, t, d):
    lk = 0.8 if t < d * 0.34 else 0.0; p = S.ease((t - d * 0.44) / 0.4)
    for w, x, hat in (("judge", 800, None), ("ed", 300, X.fedora)):
        person(c, C[w], x, 640, 0.92, legs=False, look=((540 - x) / 420, 0.5), **S.mood("calm", 0.6))
    if not I.HIDE[0]:
        for sx in (-1, 1):
            shape(c, [(800, 642), (800 + sx * 28, 650), (800 + sx * 36, 760), (800 + sx * 6, 760)], g(0.95), 6, smooth=False, salt=sx)
        X.fedora(c, 300, 640, 0.92, v=0.5)
    M.counter(c, 960, 0.30); person(c, C["mer"], 540, 980, 1.16, look=(0, 0), **S.mood("fear", 0.25))


def post(c, t, d):
    X.tied(c, C["help"], 360, 740, 0.96, "sick", 0.5, (0.9, 0.5)); M.cop(c, C["cop"], 935, 730, 0.80, "calm", 0.5, M.kepi, look=(-0.7, 0.3)); S.fire(c, 690, 1390, 190, 130, t, (0.98, 0.98, 0.98)); X.pot(c, 690, 1290, 0.66, None, t + 0.01)


def cup(c, t, d):
    M.counter(c, 1090, 0.18); X.soup(c, 520, 950, 1.0, t, COL, S.ease((t - d * 0.3) / 0.5))


def faked(c, t, d):
    envelopes(c, t, d, 11, 1900, 3, 0.1); HU.figure(c, K, 540, 860, 1.30, q=0.3 + 0.6 * S.ease(t / d), glow=0.8, col=COL, lit=True, legs=False); envelopes(c, t, d, 5, 1900, 8, 0.45)


def one_left(c, t, d, f=X.candles(30, 1, 0.20, 0.60, cols=6)):
    c.save(); c.translate(540, 520); c.scale(0.64, 0.64); c.translate(-540, -720); f(c, t, d); c.restore()


def prison(c, t, d):
    X.back_of(c, K, 540, 860, 0.98)


SPEC, BEATS = S.episode(K, COL, C["you"], [
    S.shot(rack, X.law_office, cam="push", music=-4, sfx=[("creak", 0.5)], pause=0.6),
    S.shot(read_letter, PL.home, cam="slam", music=1, calm=True, sfx=[("rub2", 0.2), ("hit", "end", 1.0), ("gong", "end")], pause=0.9),
    S.shot(merchant, X.bogota, cam="slow", music=-4),
    S.shot(office, X.law_office, cam="push", music=-3, sfx=[("creak", 0.4), ("gong_soft", "end")], pause=0.7),
    S.shot(plan, PL.concrete, cam="slow", music=-3, calm=True, sfx=[("rub", 0.3)]),
    S.shot(up_there, X.paramo, cam="left", music=-1, sfx=[("rub2", 0.5)]),
    S.shot(gone, X.paramo, cam="slam", music=2, hush=0.3, sfx=[("bow", 0.1), ("hit", "end", 1.0), ("gong", "end")], out="dark", pause=1.0),
    S.shot(secret, X.kitchen, cam="slow", music=-4, pause=0.6),
    S.shot(not_a_word, X.court, cam="push", music=-2, sfx=[("door", 0.1, 0.5)]),
    S.shot(post, lambda c: X.shed(c, False), cam="slow", music=-1, sfx=[("drops", 0.4, 0.6)]),
    S.shot(cup, PL.rays, cam="slam", music=3, calm=True, sfx=[("scrape", 0.3), ("hit", "end", 1.1), ("gong", "end")], out="burn", pause=0.9),
    S.shot(faked, PL.rays, cam="push", music=3, sfx=[("bow", 0.2), ("gong_soft", "end")], out="eye", pause=0.7),
    S.shot(one_left, PL.concrete, cam="slow", music=0, calm=True, sfx=[("rub", 0.5), ("gong_soft", "end")], out="shut", pause=0.9),
    S.shot(prison, M.cell_room, cam="push", music=0, fg=M.f_bars, sfx=[("door", 0.3, 0.8), ("gong_soft", "end")], out="bars", pause=0.9),
])
