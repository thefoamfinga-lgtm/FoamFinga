"""The Thames torso killer and the Whitehall mystery, London, 1888. Accent: the green of gaslight in fog. Never caught: the face is made up. Second person = the carpenter who found her (Frederick Wildborn, not named in the video).

Sources (checked 12/31/2026): the inquest of 8 and 22 October 1888 as printed in the Daily Telegraph, casebook.org (the carpenter kept his tools in the vault over the weekend, "I always placed my tools there"; "very dark there, even in the middle of the day"; Monday 6 am "what I took to be an
old coat", 5.30 pm he struck a match, "no smell, not in the least"; the assistant foreman; a labourer thought "some old bacon"; the strings were cut; a labourer had looked for a hammer there on Saturday and "nothing was in the vault then"; a stranger could not reach the vaults without a
light); "The Whitehall Murder", newspaper of 3 October 1888, Wikisource (a stranger would be in danger of not finding his way out again; no night watchman; over the hoarding); Wikipedia "Whitehall Mystery" and "Thames Torso Murders" (2 October 1888; a reporter, Jasper Waring, had a dog search
the site on 17 October, it found what the police had not; four cases 1887 to 1889 filed together, one victim identified, Elizabeth Jackson; the police did not think it was the Ripper; never solved); crimereads.com, "The Torso Murderer"; Wikipedia "Norman Shaw Buildings" (police headquarters
from 1890 to 1967 = 77 years). Left out on purpose: what exactly was found, that one of the women was pregnant, the name of a man accused in a 2026 TV programme.
"""
import math

from .. import crime as X, hunt as HU, ink as I, kit as KT, murder as M, places as PL, stock as S
from ..ink import brush, g, light, person, shape

COL = (0.42, 1.0, 0.30)
ACCENT, LEAD = COL, 0.12
C = {
    "you": dict(hair="short", hair_v=0.10, tone=0.84, top=0.15, pants=0.18, jaw=1.0, age=0.5, bags=1.0, mustache=True, build=1.0),
    "w1": dict(hair="bald", hair_v=0.30, tone=0.78, top=0.30, pants=0.14, jaw=1.10, age=0.7, bags=1.2, stubble=True, build=1.10),
    "w2": dict(hair="short", hair_v=0.40, tone=0.88, top=0.17, pants=0.20, jaw=0.92, age=0.2, bags=0.8, build=0.92),
    "boss": dict(hair="slick", hair_v=0.24, tone=0.84, top=0.16, pants=0.10, jaw=1.02, age=0.7, bags=1.0, mustache=True),
    "rep": dict(hair="slick", hair_v=0.10, tone=0.88, top=0.34, pants=0.18, jaw=0.92, age=0.3, bags=0.8, brow=9, build=0.92, collar=False),
    "cop": dict(hair="short", hair_v=0.10, tone=0.80, top=0.10, pants=0.08, jaw=1.06, age=0.5, mustache=True),
    "a": dict(hair="long", hair_v=0.10, tone=0.90, top=0.40, pants=0.2, jaw=0.90, age=0.3, bags=0.9, brow=8, build=0.86, collar=False),
    "b": dict(hair="long", hair_v=0.40, tone=0.88, top=0.24, pants=0.2, jaw=0.94, age=0.5, bags=1.0, brow=8, build=0.90, collar=False),
    "c": dict(hair="long", hair_v=0.20, tone=0.86, top=0.54, pants=0.2, jaw=0.86, age=0.25, bags=0.8, brow=8, build=0.84, collar=False),
    "d": dict(hair="long", hair_v=0.06, tone=0.84, top=0.32, pants=0.2, jaw=0.92, age=0.6, bags=1.0, brow=9, build=0.88, collar=False),
}
K = "whitehall"
dark = lambda c: X.vault(c, True)


def plan(c, t, d):
    for sx in (-1, 1):
        M.cop(c, C["cop"], 540 + sx * 270, 720, 1.10, "calm", 0.6, look=(-0.5 * sx, 0.8), legs=False)
    M.counter(c, 1090); c.save(); c.translate(540, 1080); c.rotate(-0.02); c.scale(0.92, 0.92)
    shape(c, [(-380, -190), (380, -196), (400, 210), (-396, 214)], g(0.90), 11, smooth=False); KT.text(c, "NEW SCOTLAND YARD", 0, -118, 62, g(0.05), "Courier Prime", bold=True); u = S.ease(t / (d * 0.7))
    L = [((-260, 170), (-260, -20)), ((-260, -20), (-130, -80)), ((-130, -80), (130, -80)), ((130, -80), (260, -20)), ((260, -20), (260, 170)), ((-260, 170), (260, 170)), ((-260, 60), (260, 60)), ((-90, 170), (-90, -80)), ((90, 170), (90, -80))]
    for k, (a, b) in enumerate(L):
        q = max(0.0, min(1.0, u * len(L) - k))
        if q > 0:
            brush(c, [a, ((a[0] + (b[0] - a[0]) * q / 2), a[1] + (b[1] - a[1]) * q / 2), (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)], 9, g(0.16), taper=0.02, salt=k)
    c.restore()


def already(c, t, d):
    a = S.ease((t - d * 0.25) / 0.5); c.push_group(); X.bundle(c, 540, 1240, 0.66); c.pop_group_to_source(); c.paint_with_alpha(0.25 + 0.75 * a)


def saw(c, x, y, s, a):
    c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s); shape(c, [(-20, -60), (330, -26), (330, 14), (-20, 50)], g(0.88), 8, smooth=False)
    for k in range(12):
        brush(c, [(k * 27, 50 - 3 * k), (k * 27 + 10, 66 - 3 * k), (k * 27 + 22, 48 - 3 * k)], 6, g(0.88), taper=0.05)
    shape(c, [(-20, -76), (-110, -70), (-134, 0), (-110, 66), (-20, 62)], g(0.36), 9); shape(c, [(-44, -34), (-84, -30), (-94, 2), (-80, 30), (-44, 26)], g(0.04), 7); c.restore()


def hammer(c, x, y, s, a):
    c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s); shape(c, [(-14, -200), (14, -200), (18, 200), (-18, 200)], g(0.52), 8, smooth=False); shape(c, [(-90, -250), (60, -250), (96, -214), (60, -190), (-90, -190)], g(0.80), 9, smooth=False); c.restore()


def builder(c, t, d):
    person(c, C["you"], 540, 850, 1.06, look=(0.4 * math.sin(t * 1.4), 0), **S.mood("calm", 0.4))
    if not I.HIDE[0]:
        saw(c, 745, 1370, 0.80, 1.25)


def tools(c, t, d):
    u = S.ease((t - d * 0.40) / 0.3); hold = t > d * 0.40; person(c, C["you"], 540, 700, 1.12, legs=False, arms="hold" if hold else "down", look=(0.1, 0.5), **S.mood("calm", 0.5))
    if hold:
        X.match(c, 560, 940, 0.80 * u, t, a=-0.05, held=False)
    saw(c, 330, 1340, 0.86, -0.10); hammer(c, 800, 1300, 0.74, 1.2)


def a_coat(c, t, d):
    X.bundle(c, 700, 1330, 0.72); person(c, C["you"], 300, 740, 1.10, look=(0.7, 0.8), **S.mood("calm", 0.7))


def still_there(c, t, d):
    u = S.ease((t - d * 0.12) / 0.3); X.bundle(c, 560, 1330, 1.02); X.match(c, 640, 620, 0.98 * max(0.05, u), t)


def bacon(c, x, y, s):
    """Two rashers."""
    c.save(); c.translate(x, y); c.scale(s, s); f = lambda q: 20 * math.sin(q * 0.032)
    for k, (yy, h) in enumerate(((-62, 46), (48, 46))):
        X0 = [-180 + m * 24 for m in range(16)]; pt = lambda lo, hi: [(q, yy + lo + f(q + k * 60)) for q in X0] + [(q, yy + hi + f(q + k * 60)) for q in X0[::-1]]
        shape(c, pt(-h, h), g(0.80), 9, salt=k); shape(c, pt(-h * 0.55, -h * 0.10), g(0.30), 0, salt=k); shape(c, pt(h * 0.30, h * 0.72), g(0.30), 0, salt=k)
    c.restore()


def workmen(c, t, d):
    person(c, C["w1"], 230, 800, 1.08, look=(0.6, 0), **S.mood("calm", 0.6)); person(c, C["w2"], 860, 830, 1.04, look=(-0.6, 0), **S.mood("happy", 0.25)); person(c, C["you"], 545, 900, 1.10, look=(0.6 * (1 if t > d * 0.4 else -1), 0), **S.mood("sick", 0.3))
    u = S.ease((t - d * 0.45) / 0.3)
    if u > 0:
        for k, (x, y, r) in enumerate(((760, 520, 16), (720, 470, 26))):
            c.arc(x, y, r * u, 0, 7); c.set_source_rgb(*g(0.98)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(7); c.stroke()
        c.save(); c.translate(560, 360); c.scale(u, u); shape(c, [(-220, 0), (-170, -110), (-40, -140), (120, -128), (214, -40), (190, 80), (60, 130), (-110, 120)], g(0.98), 10); bacon(c, -14, 0, 0.74); c.restore()


def strings(c, t, d):
    for w, x, y, s, lx in (("w1", 215, 640, 0.94, 0.6), ("boss", 540, 590, 0.92, 0.0), ("w2", 870, 650, 0.92, -0.6)):
        person(c, C[w], x, y, s, look=(lx, 0.9), **S.mood("fear", S.ease((t - d * 0.40) / 0.5)))
    X.bundle(c, 540, 1360, 1.16, min(1.0, max(0.0, (t - d * 0.12) / (d * 0.30))), COL if t > d * 0.42 else None)


def saturday(c, t, d):
    person(c, C["w2"], 330, 900, 1.10, arms="hold", look=(0.7, 0.7), **S.mood("calm", 0.4)); X.match(c, 372, 1110, 0.80, t, a=0.12, held=False); light(c, 760, 1280, 380, (1, 0.97, 0.88), 0.35)


def knows(c, t, d):
    u = S.ease(t / d); M.shade(c, K, 540, 960 - 60 * u, 0.86 + 0.34 * u, COL, eyes=S.ease((t - d * 0.55) / 0.4), v=0.02); S.mist(c, t, 1150, 1600, 0.5, 18, 4, 0.18)


def digs(c, t, d):
    person(c, C["rep"], 285, 700, 1.04, look=(0.6, 0.8), **S.mood("fear", 0.4 * S.ease(t / d)))
    if not I.HIDE[0]:
        X.suit(c, 285, 700, 1.04, 0.34); X.fedora(c, 285, 700, 1.04)
    M.cop(c, C["cop"], 850, 720, 0.98, "calm", 0.6, look=(-0.6, 0.8)); u = S.ease((t - d * 0.45) / 0.4); light(c, 700, 1330, 380 * u + 1, COL, 0.9 * u); X.soil(c, 745, 1400, 0.72); X.dog(c, 470, 1170, 0.98, t * 1.6, 0.9, 1)


def names(c, t, d):
    for k, (w, x, y) in enumerate((("a", 300, 640), ("b", 780, 640), ("c", 300, 1120), ("d", 780, 1120))):
        u = S.ease((t - d * (0.30 + 0.10 * k)) / 0.25); keep = k == 2
        if not keep and u > 0:
            c.push_group()
        person(c, C[w], x, y, 0.86, legs=False, look=(0, 0), glow=0.9 * u if keep else 0, col=COL, **S.mood("calm", 0.6))
        if not keep and u > 0:
            p = c.pop_group(); c.save(); c.set_source(p); c.paint_with_alpha(1 - u); c.set_source_rgba(0.012, 0.012, 0.015, u); c.mask(p); c.restore()
        if keep and u > 0.5:
            c.save(); c.translate(x, y + 170); shape(c, [(-170, -44), (170, -44), (170, 44), (-170, 44)], g(0.96), 8, smooth=False); KT.text(c, "ELIZABETH", 0, 18, 56, g(0.05), "Courier Prime", bold=True); c.restore()
        elif u > 0.5 and not I.HIDE[0]:
            KT.text(c, "?", x, y - 160, 210, g(0.75), "Anton", bold=False)


def ripper(c, t, d):
    X.news("JACK", "THE RIPPER", name="LONDON, 1888", size=150)(c, t, d); u = S.ease((t - d * 0.55) / 0.3)
    if u > 0:                                                 # not him
        for a, b in (((230, 560), (850, 1010)), ((850, 560), (230, 1010))):
            brush(c, [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)], 34, COL, taper=0.15)


def moved_in(c, t, d):
    u = S.ease((t - d * 0.50) / 0.4); light(c, 540, 1040, 190 * u + 1, COL, 0.8 * u); c.save(); shape(c, [(480, 1126), (480, 1010), (492, 985), (514, 966), (540, 958), (566, 966), (588, 985), (600, 1010), (600, 1126)], g(0.0), 9, smooth=False)
    for sx in (-1, 1):                                        # somebody is still standing in the door
        c.save(); c.translate(540 + sx * 24, 1036); c.scale(1, 0.62); c.arc(0, 0, 15 * u + 0.1, 0, 7); c.restore(); c.set_source_rgb(*(0.4 + 0.6 * v for v in COL)); c.fill()
    c.restore()
    for sx in (-1, 1):
        M.cop(c, C["cop"], 540 + sx * 250, 1150, 0.50, "calm", 0.6, look=(0, 0))


SPEC, BEATS = S.episode("whitehall", COL, C["you"], [
    S.shot(plan, PL.office, cam="slow", music=-3, sfx=[("creak", 0.5)]),
    S.shot(already, dark, cam="slam", music=1, sfx=[("bow", 0.2), ("hit", "end", 1.0), ("gong", "end")], pause=0.9),
    S.shot(builder, X.scaffold, cam="up", music=-4, sfx=[("slam", 0.5, 0.2)]),
    S.shot(tools, dark, cam="slow", music=-3, sfx=[("rub", 0.8)]),
    S.shot(a_coat, X.vault, cam="push", music=-1, sfx=[("creak", 0.6)]),
    S.shot(still_there, dark, cam="push", music=0, sfx=[("rub2", 0.5), ("gong_soft", "end")], pause=0.6),
    S.shot(workmen, lambda c: X.shed(c, False), cam="slow", music=-4),
    S.shot(strings, X.vault, cam="slam", music=4, sfx=[("scrape", 0.4), ("hit", "end", 1.1), ("gong", "end")], out="dark", pause=1.0),
    S.shot(saturday, X.vault, cam="left", music=-2, over=S.words("SATURDAY", 170, 300), sfx=[("creak", 0.8)]),
    S.shot(knows, S.alleyway, cam="crash", music=2, sfx=[("bow", 0.3), ("hit", "end", 1.0)], out="ink", pause=0.8),
    S.shot(digs, lambda c: X.basement(c, False), cam="slow", music=-1, sfx=[("rub2", 0.4), ("gong_soft", "end")], out="bury", pause=0.6),
    S.shot(names, PL.river, cam="slow", music=1, sfx=[("rub", 0.4), ("gong_soft", "end")], pause=0.8),
    S.shot(ripper, PL.rays, cam="dutch", music=-1, calm=True, sfx=[("creak", 0.4)]),
    S.shot(moved_in, X.yard_house, cam="push", music=2, sfx=[("door", 0.3, 0.6), ("gong", "end")], out="doors", pause=0.9),
])
