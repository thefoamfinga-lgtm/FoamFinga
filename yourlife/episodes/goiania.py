"""Goiania, Brazil, 1987. Accents: caesium blue, hazard yellow.

Sources (checked 12/28/2026)
- Wikipedia "Goiania accident": unit taken 13 Sep 1987 from an abandoned clinic by two men, sold to a junkyard owner 18 Sep; he saw the blue
  glow that night, took it into his house, showed friends and family over three days and gave grains away; his brother spread dust on
  a concrete floor; the brother's daughter, six, ate an egg on that floor and put the powder on her body; the owner's wife took the
  material to a hospital 28 Sep; a physicist confirmed radiation 29 Sep; 249 contaminated; four died, including the wife and the girl;
  lead-lined coffin; more than 2,000 rioted at the cemetery, blocking the road with stones and bricks; about 93 g of caesium chloride.
- OSTI (REAC/TS report): the physicist's monitor went off scale; triage at the Olympic Stadium, a soccer stadium.
- IAEA Bulletin 30-4: a station in a stadium screened more than 112,000 people.
- IAEA "The Radiological Accident in Goiania" (Pub 815) and timelines drawn from it: he thought the powder might be valuable or supernatural; the
  wife took the bag by bus and told the doctor it was "killing her family"; the physicist thought his meter was defective and fetched another;
  he arrived just in time to stop the fire brigade throwing the source into a river.
- Wikipedia (12/21 copy): the clinic's guard did not show up on 13 Sep; both men were vomiting that evening; the girl showed the glow to her mother;
  she got 6.0 Gy, the owner got 7 Gy and survived (died 1994); she and the wife both died 23 Oct 1987; about 7 of 50.9 TBq unaccounted for.
- IAEA Bulletin 49-2 / iaea.org: 3,000 cubic metres of waste, buried in two green hills outside the city; 300 years before the land can be used.
"""
import math
import random

import cairocffi as cairo

from .. import elevator as lift, globe, ink as I, kit as K, places as PL
from ..ink import BLUE, YELLOW, CAST as C, brush, g, light, person, shape

W, H = 1080, 1920
ACCENT = BLUE
LEAD = 0.12
C.update({
    "t1": dict(hair="bald", hair_v=0.1, tone=0.58, top=0.20, jaw=1.1, age=0.35, stubble=True, bags=1.0),
    "t2": dict(hair="short", hair_v=0.10, tone=0.76, top=0.50, jaw=0.88, cheek=0.92, long=1.06, age=0.2, bags=1.1),
})
SPEC = dict(place="GOIÂNIA", year="1987", who=C["you"], color=BLUE)


def ease(u):
    u = max(0, min(1, u))
    return u * u * (3 - 2 * u)


def poly(c, pts, v):
    I.trace(c, pts)
    c.set_source_rgb(*g(v))
    c.fill()


def room(c, back=0.13, fl=0.07, y=1250):
    c.rectangle(0, 0, W, y); c.set_source_rgb(*g(back)); c.fill()
    c.rectangle(0, y, W, H - y); c.set_source_rgb(*g(fl)); c.fill()
    r = random.Random(3)
    for _ in range(26):
        x, yy = r.uniform(0, W), r.uniform(0, y)
        brush(c, [(x, yy), (x + 30, yy + 4), (x + r.uniform(60, 170), yy)], 3, g(back * 0.55), salt=int(x))
    brush(c, [(-20, y), (540, y + 3), (1100, y)], 7)


def beam(c, x, w, v=0.24, y1=1500):
    gr = cairo.LinearGradient(0, 0, 0, y1)
    gr.add_color_stop_rgba(0, 1, 1, 1, v)
    gr.add_color_stop_rgba(1, 1, 1, 1, 0.02)
    I.trace(c, [(x - 60, -10), (x + 60, -10), (x + w, y1), (x - w, y1)])
    c.set_source(gr)
    c.fill()


def drum(c, x, y, s=1.0, lit=0.0, t=0):
    c.save()
    c.translate(x, y); c.scale(s, s)
    shape(c, [(-170, -110), (170, -110), (170, 150), (-170, 150)], g(0.34), 7, smooth=False)
    shape(c, [(40, -106), (166, -106), (166, 146), (70, 146)], g(0.15), 0, smooth=False)
    c.save(); I.clip(c, [(60, -106), (166, -106), (166, 146), (80, 146)], False); I.hatch(c, 40, -106, 170, 146, 12, 0.3, 3); c.restore()
    for y0 in (-60, 95):
        brush(c, [(-170, y0), (0, y0 + 8), (170, y0)], 8, salt=y0)
    c.save(); c.translate(0, -110); c.scale(1, 0.27)
    c.arc(0, 0, 170, 0, 7); c.set_source_rgb(*g(0.46)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(9); c.stroke()
    c.arc(0, 0, 66, 0, 7); c.set_source_rgb(*(g(0.03) if not lit else tuple(min(1, v + 0.45) for v in BLUE))); c.fill_preserve()
    c.set_source_rgb(*I.INK); c.stroke()
    c.restore()
    c.restore()
    if lit:
        k = lit * (0.92 + 0.08 * math.sin(t * 7))
        I.trace(c, [(x - 60 * s, y - 112 * s), (x + 60 * s, y - 112 * s), (x + 330 * s, y - 1100 * s), (x - 330 * s, y - 1100 * s)])
        gr = cairo.LinearGradient(0, y - 112 * s, 0, y - 1000 * s)
        gr.add_color_stop_rgba(0, *BLUE, 0.50 * k); gr.add_color_stop_rgba(1, *BLUE, 0)
        c.set_source(gr); c.fill()
        light(c, x, y - 115 * s, 520 * s, BLUE, 0.9 * k)


def grains(c, x, y, r, n, t, seed=1, sy=0.4, big=7):
    q = random.Random(seed)
    for _ in range(n):
        a, d = q.uniform(0, 6.3), abs(q.gauss(0, 0.5)) * r
        z = q.uniform(2, big) * (0.75 + 0.25 * math.sin(t * 6 + a * 9))
        gx, gy = x + math.cos(a) * d, y + math.sin(a) * d * sy
        c.arc(gx, gy, z, 0, 7)
        c.set_source_rgb(*(min(1, v + 0.4) for v in BLUE))
        c.fill()
    light(c, x, y, r * 1.6, BLUE, 0.75)


def girl(c, x, y, s=1.0, sway=0.0, glow=0.0, t=0):
    """The six-year-old, only ever seen from behind."""
    c.save()
    c.translate(x, y); c.scale(s, s); c.rotate(sway)
    for sx in (-1, 1):
        I.limb(c, [(sx * 36, 300), (sx * 38, 420), (sx * 38, 520)], 44, 34, g(0.40), 200 + sx)
        shape(c, [(sx * 16, 512), (sx * 58, 512), (sx * 64, 548), (sx * 14, 548)], g(0.05), 4, salt=203 + sx)
        I.limb(c, [(sx * 74, 50), (sx * 112, 170), (sx * 108, 285)], 42, 30, g(0.52), 206 + sx)
        I.hand(c, sx * 108, 290, 0, 0.5, 0.5, sx, 0.25, 210 + 9 * sx)
    shape(c, [(-20, -40), (20, -40), (26, 14), (-26, 14)], g(0.3), 4)
    shape(c, [(0, 0), (64, 14), (92, 50), (74, 170), (150, 372), (0, 392), (-150, 372), (-74, 170), (-92, 50), (-64, 14)], g(0.66), 6, salt=212)
    for k in range(5):
        brush(c, [(-50 + k * 25, 180), (-74 + k * 37, 280), (-104 + k * 52, 366)], 4, salt=214 + k)
    if glow:
        r = random.Random(9)
        for _ in range(60):
            sx = r.choice((-1, 1))
            c.arc(sx * (108 + r.gauss(0, 9)), r.uniform(80, 340), r.uniform(2, 6), 0, 7)
            c.set_source_rgb(*(min(1, v + 0.3) for v in BLUE)); c.fill()
        for sx in (-1, 1):
            light(c, sx * 108, 230, 230, BLUE, 0.85 * glow)
    c.translate(0, -118); c.scale(0.74, 0.74)
    I.head_rear(c, dict(hair="long", hair_v=0.09, tone=0.8))
    c.restore()


def trefoil(c, x, y, r, col=None, ring=True):
    if ring:
        c.arc(x, y, r * 1.28, 0, 7); c.set_source_rgb(*(col or YELLOW)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(r * 0.07); c.stroke()
    c.set_source_rgb(*I.INK)
    for k in range(3):
        a = math.radians(-90 + 120 * k)
        c.new_path(); c.arc(x, y, r, a - 0.52, a + 0.52); c.arc_negative(x, y, r * 0.3, a + 0.52, a - 0.52); c.close_path(); c.fill()
    c.arc(x, y, r * 0.19, 0, 7); c.fill()


# ------------------------------------------------------------------ story scenes
def s_junk(c, t, d):
    room(c, 0.16, 0.08, 1180)
    r = random.Random(5)
    for px, s in ((120, 1.25), (960, 1.4), (560, 0.8)):
        shape(c, [(px - 300 * s, 1240)] + [(px - 260 * s + k * 74 * s, 1240 - math.sin(math.pi * (k + 0.6) / 8.4) * 470 * s * r.uniform(0.75, 1.05))
                                          for k in range(8)] + [(px + 300 * s, 1240)], g(0.24), 6, smooth=False, salt=int(px))
        for k in range(26):
            x, y = px + r.gauss(0, 100) * s, 1200 - r.uniform(0, 330) * s
            a = r.uniform(-0.6, 0.6)
            q = r.uniform(30, 80) * s
            shape(c, [(x, y), (x + q, y + q * a), (x + q * 0.8, y + q * a + 26), (x - 6, y + 24)], g(r.uniform(0.2, 0.62)), 5, smooth=False, salt=k)
    beam(c, 540, 480, 0.22)
    person(c, C["you"], 540, 640, 0.86, opn=1.1, smile=-0.1, tilt=0.05 * ease(t / d))


def s_two_men(c, t, d):
    room(c, 0.12, 0.07)
    beam(c, 540, 560, 0.24)
    e = ease(t / d)
    person(c, C["t1"], 275, 700, 0.98, opn=1.15, smile=0.2 + 0.9 * e, tilt=0.10 * e, shade=-1)
    person(c, C["t2"], 805, 700, 0.98, opn=1.15, smile=0.2 + 0.9 * e, tilt=-0.10 * e)
    drum(c, 540, 1230, 1.05)


def s_glowing(c, t, d):
    a = ease((t - 0.25) / 0.6) if int(t * 15) % 7 else 0.6 * ease(t)
    room(c, 0.05, 0.03)
    person(c, C["you"], 540, 760, 1.12, legs=False, opn=0.9 + 0.5 * a, glow=a, look=(0, 0.9), mouth_open=0.35 * a, brow=a)
    drum(c, 540, 1330, 1.25, a + 0.02, t)


def s_blue(c, t, d):
    light(c, 540, 1900, 1500, BLUE, 0.8)
    person(c, C["you"], 540, 1270, 2.35, legs=False, glow=1, opn=1.35, brow=0.7, smile=0.9 * ease(t / d), eye_col=BLUE,
           look=(0, 0.7 * (1 - ease((t - 0.7) / 0.1))))


def table(c, y=1180):
    shape(c, [(150, y), (930, y), (1010, y + 90), (70, y + 90)], g(0.26), 7, smooth=False)
    for x in (120, 930):
        shape(c, [(x, y + 90), (x + 36, y + 90), (x + 30, y + 460), (x + 6, y + 460)], g(0.13), 6, smooth=False)


def s_house(c, t, d):
    room(c, 0.09, 0.05)
    shape(c, [(730, 330), (960, 330), (960, 640), (730, 640)], g(0.02), 9, smooth=False)
    brush(c, [(845, 330), (845, 640)], 7); brush(c, [(730, 485), (960, 485)], 7)
    # someone at the window
    c.save(); c.rectangle(736, 336, 218, 298); c.clip(); person(c, C["friend"], 845, 690, 0.52, legs=False, opn=1.2); c.restore()
    brush(c, [(845, 330), (845, 640)], 7); brush(c, [(730, 485), (960, 485)], 7)
    person(c, C["you"], 430, 730, 1.0, legs=False, arms="hold", glow=0.9, smile=0.8, opn=1.25, look=(0.3, 0.8))
    table(c)
    grains(c, 540, 1185, 90, 60, t)
    light(c, 540, 1185, 800, BLUE, 0.5)


def s_party(c, t, d):
    light(c, 540, 1400, 1100, BLUE, 0.6)
    e = ease(t / d)
    snap = 1 if t > d * 0.5 else 0
    L = (0, 0) if snap else (0, 1)
    rows = [("old", 180, 770, 0.95, 0.06), ("wife", 900, 770, 0.95, -0.07), ("friend", 540, 690, 0.92, 0)], \
           [("brother", 290, 1110, 1.12, 0.09), ("you", 790, 1110, 1.12, -0.06)]
    for row in rows:
        for k, x, y, s, tl in row:
            person(c, C[k], x, y, s, tilt=tl * (1 + e), legs=False, glow=1, smile=0.6 + 0.65 * e, mouth_open=0.0 if k == "you" else 0.5 * e,
                   opn=1.1 + 0.25 * snap, look=(L[0] + (0 if snap else (540 - x) / 600), L[1]), shade=1 if x > 540 else -1)
    light(c, 540, 1560, 760, BLUE, 1)


def s_gifts(c, t, d):
    room(c, 0.07, 0.04)
    e = ease(t / d)
    person(c, C["you"], 270, 720, 1.05, arms="hold", glow=0.8, smile=1.0, mouth_open=0.4, opn=1.25, look=(0.9, 0.2), shade=-1)
    person(c, C["brother"], 820, 720, 1.05, arms="hold", glow=0.8, smile=0.7 * e, opn=1.3, look=(-0.9, 0.6))
    x = 270 + 550 * e
    for q in (270, x):
        grains(c, q, 1090, 60, 40, t, seed=int(q == x) + 1)


def floor_dust(c, t, n=90):
    c.set_source_rgb(*g(0.13)); c.paint()
    for y in range(-100, H, 330):
        brush(c, [(-20, y), (540, y + 60), (1100, y + 20)], 6, g(0.05), salt=y)
    brush(c, [(700, -20), (640, 500), (730, 900), (690, 1500)], 5, g(0.05))
    q = random.Random(4)
    for k in range(7):
        grains(c, 540 + q.gauss(0, 240), 820 + q.gauss(0, 260), 90, n // 7, t, seed=k, sy=0.7)


def s_floor(c, t, d):
    floor_dust(c, t)
    x = 540 + 150 * math.sin(t * 2.2)
    I.limb(c, [(1150, 380), (900, 520), (x + 90, 760)], 150, 92, g(C["brother"]["top"]), 1, 8)
    I.hand(c, x + 90, 760, 0.95, 0.74, 1.9, 1, 0.8, 5)


def hall(c):
    poly(c, [(0, 0), (W, 0), (720, 560), (360, 560)], 0.17)
    poly(c, [(0, H), (W, H), (720, 1130), (360, 1130)], 0.20)
    poly(c, [(0, 0), (360, 560), (360, 1130), (0, H)], 0.12)
    poly(c, [(W, 0), (720, 560), (720, 1130), (W, H)], 0.085)
    c.rectangle(360, 560, 360, 570); c.set_source_rgb(*g(0.36)); c.fill()
    for a, b in (((0, 0), (360, 560)), ((W, 0), (720, 560)), ((0, H), (360, 1130)), ((W, H), (720, 1130))):
        brush(c, [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b], 6)


def s_girl(c, t, d):
    hall(c)
    girl(c, 540, 760, 0.86, 0.02 * math.sin(t * 1.5))


def s_egg(c, t, d):
    floor_dust(c, t, 120)
    c.push_group()                                           # a boiled egg, cut open; bites vanish between drawings
    shape(c, [(540, 560), (660, 660), (706, 830), (650, 980), (540, 1024), (430, 980), (374, 830), (420, 660)], g(0.95), 10)
    shape(c, [(610, 620), (690, 760), (690, 900), (620, 990), (560, 1016), (640, 860)], g(0.66), 0)
    shape(c, [(540, 740), (610, 780), (624, 850), (580, 910), (500, 910), (456, 850), (470, 780)], g(0.40), 7)
    n = int(t / 0.55)
    c.set_operator(cairo.OPERATOR_DEST_OUT)
    c.set_source_rgba(0, 0, 0, 1)
    for x, y, r in ((455, 600, 88), (560, 566, 92), (650, 640, 84), (430, 720, 74))[:n * 2]:
        c.arc(x, y, r, 0, 7); c.fill()
    c.set_operator(cairo.OPERATOR_OVER)
    c.pop_group_to_source(); c.paint()
    grains(c, 540, 860, 120, 40, t, seed=12, sy=0.9)


def s_skin(c, t, d):
    hall(c)
    a = ease(t / 1.0)
    girl(c, 540, 640, 1.12, 0.03 * math.sin(t * 1.5), glow=a, t=t)
    light(c, 540, 900, 800, BLUE, 0.35 * a)


def s_sick(c, t, d):
    room(c, 0.13, 0.07)
    beam(c, 540, 620, 0.16)
    e = ease(t / d)
    for k, x, y, s, tl in (("friend", 170, 720, 0.86, -0.2), ("old", 915, 720, 0.86, 0.24), ("wife", 720, 790, 1.0, 0.13), ("brother", 350, 790, 1.0, -0.16)):
        c2 = dict(C[k], bags=1.7, cheek=0.9, tone=C[k]["tone"] * 0.86)
        person(c, c2, x, y + 25 * e, s, tilt=tl * (0.5 + e), arms="limp", opn=0.62 - 0.12 * e, smile=-0.7, mouth_open=0.12, brow=0.5, look=(0, 0),
               shade=1 if x > 540 else -1)


def s_hospital(c, t, d):
    hall(c)
    for k in range(3):
        poly(c, [(430 - k * 90, 470 - k * 170), (650 + k * 90, 470 - k * 170), (660 + k * 100, 440 - k * 175), (420 - k * 100, 440 - k * 175)], 0.85 - 0.1 * k)
    e = ease(t / d)
    person(c, dict(C["wife"], bags=1.6), 540, 690 - 20 * e, 0.92 + 0.10 * e, arms="hold", opn=1.1, brow=0.5, smile=-0.5, tilt=0.04 * math.sin(t * 3))
    s = 0.92 + 0.1 * e
    y = 690 + 330 * s
    shape(c, [(440, y), (640, y), (668, y + 215), (412, y + 215)], g(0.50), 7, smooth=False)
    shape(c, [(440, y), (500, y - 18), (560, y - 4), (640, y), (610, y + 26), (470, y + 26)], g(0.32), 5, smooth=False)
    light(c, 540, y + 70, 330, BLUE, 0.85)


def s_meter(c, t, d):
    light(c, 540, 1700, 900, BLUE, 0.35)
    shape(c, [(150, 380), (930, 380), (930, 1170), (150, 1170)], g(0.30), 10, smooth=False)
    shape(c, [(215, 450), (865, 450), (865, 900), (215, 900)], g(0.90), 9, smooth=False)
    cx, cy = 540, 880
    for k in range(21):
        a = math.pi * (1.12 + 0.76 * k / 20)
        r0 = 330 if k % 5 else 295
        c.move_to(cx + math.cos(a) * r0, cy + math.sin(a) * r0); c.line_to(cx + math.cos(a) * 365, cy + math.sin(a) * 365)
        c.set_source_rgb(*I.INK); c.set_line_width(7 if k % 5 == 0 else 4); c.stroke()
    c.arc(cx, cy, 390, math.pi * 1.72, math.pi * 1.88); c.set_source_rgb(*YELLOW); c.set_line_width(28); c.stroke()
    u = ease((t - 0.35) / 0.5)
    a = math.pi * (1.13 + 0.81 * u) + (0.02 * math.sin(t * 90) if u >= 1 else 0)
    brush(c, [(cx, cy), (cx + math.cos(a) * 190, cy + math.sin(a) * 190), (cx + math.cos(a) * 385, cy + math.sin(a) * 385)], 15, taper=0.3)
    c.arc(cx, cy, 30, 0, 7); c.set_source_rgb(*I.INK); c.fill()
    for x in (330, 540, 750):
        c.arc(x, 1040, 48, 0, 7); c.set_source_rgb(*g(0.12)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(7); c.stroke()
        brush(c, [(x, 1040), (x + 14, 1016), (x + 26, 1000)], 8, g(0.8))


def s_trefoil(c, t, d):
    s = 1.25 - 0.25 * ease(t / 0.12)
    light(c, 540, 760, 900, YELLOW, 0.22)
    trefoil(c, 540, 760, 300 * s)


_SP = {}


def sprite(k, face, s=0.62):
    """Pre-drawn person (3 boil drawings), for crowds."""
    key = (k, face, s, I._boil[0] % 3)
    if key not in _SP:
        sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 420, 1000)
        c = cairo.Context(sf)
        kw = {"stare": dict(opn=1.25, smile=0), "glow": dict(opn=1.35, smile=0.2, eye_col=BLUE, glow=0.9),
              "yell": dict(opn=1.2, mouth_open=0.9, brow=-0.7)}[face]
        person(c, C[k], 210, 300, s, **kw)
        _SP[key] = sf
    return _SP[key]


def crowd(c, face, y0=470, rows=5, dy=170, alt=None, seed=2, x0=0):
    r = random.Random(seed)
    ks = list(C)
    for q in range(rows):
        s = 0.62 + 0.13 * q
        n = int(8 - q * 0.8)
        for i in range(n + 1):
            k = r.choice(ks)
            f = alt if alt and r.random() < 0.28 else face
            x = (i + (0.5 if q % 2 else 0)) * W / (n - 0.4) + r.uniform(-12, 12) + x0
            c.save(); c.translate(x, y0 + q * dy); c.scale(s, s); c.set_source_surface(sprite(k, f), -210, -300); c.paint(); c.restore()
        c.save()
        if I.LIGHTS[0] is not None:
            c.set_operator(cairo.OPERATOR_ATOP)               # darken the rows behind, not the set
        c.set_source_rgba(0.02, 0.02, 0.025, 0.20 if q < rows - 1 else 0)
        c.paint(); c.restore()


def stadium(c):
    c.set_source_rgb(*g(0.08)); c.paint()
    for x in (130, 950):
        brush(c, [(x, 520), (x, 300), (x, 110)], 16, g(0.02), taper=0.1)
        for k in range(8):
            c.arc(x - 78 + (k % 4) * 52, 90 + (k // 4) * 50, 19, 0, 7); c.set_source_rgb(*g(0.96)); c.fill()
        light(c, x, 110, 430, (1, 1, 1), 0.35)


def s_stadium(c, t, d):
    stadium(c)
    crowd(c, "stare")


def s_249(c, t, d):
    stadium(c)
    crowd(c, "stare", alt="glow" if t > d * 0.52 else None)


def big(txt, sub="", col=(0.98, 0.98, 0.98), y=360, size=330):
    def f(c, t):
        s = 1.25 - 0.25 * ease(t / 0.12)
        c.save(); c.translate(540, y); c.scale(s, s)
        K.text(c, txt, 0, 0, size, col, "Anton", bold=False, outline=26, ink=(0, 0, 0))
        if sub:
            K.text(c, sub, 0, 110, 84, (0.98, 0.98, 0.98), "Anton", bold=False, outline=18, ink=(0, 0, 0))
        c.restore()
    return f


def chair(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    for a, b in (((-80, -10), (-92, 230)), ((80, -10), (92, 230)), ((-62, -20), (-66, 170)), ((62, -20), (66, 170))):
        I.limb(c, [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b], 20, 15, g(0.20), int(a[0]), 5)
    shape(c, [(-76, -330), (-56, -330), (-56, -30), (-76, -30)], g(0.30), 5, smooth=False)
    shape(c, [(56, -330), (76, -330), (76, -30), (56, -30)], g(0.18), 5, smooth=False)
    for k in range(3):
        shape(c, [(-58, -318 + k * 82), (58, -318 + k * 82), (58, -276 + k * 82), (-58, -276 + k * 82)], g(0.34), 5, smooth=False, salt=k)
    shape(c, [(-84, -40), (84, -40), (104, 14), (-104, 14)], g(0.44), 6, smooth=False)
    c.restore()


def s_four(c, t, d):
    room(c, 0.12, 0.07)
    e = t / d
    if e < 0.45:
        beam(c, 540, 640, 0.2)
        for x in (150, 410, 670, 930):
            chair(c, x, 1060, 0.95)
    else:                                                    # the wife, fading into the dark
        c.set_source_rgb(0.02, 0.02, 0.025); c.paint()
        q = ease((e - 0.45) / 0.55)
        person(c, dict(C["wife"], bags=1.7), 540, 1180, 2.0, legs=False, opn=0.95 - 0.35 * q, smile=-0.35, brow=0.3)
        c.set_source_rgba(0.02, 0.02, 0.025, 0.80 * q); c.paint()


def s_small_chair(c, t, d):
    hall(c)
    beam(c, 540, 300, 0.30, 1300)
    chair(c, 540, 1000, 0.72)
    grains(c, 540, 985, 48, 26, t, sy=0.25)


def s_coffin(c, t, d):
    room(c, 0.10, 0.06, 1050)
    beam(c, 540, 480, 0.30)
    shape(c, [(330, 830), (750, 830), (860, 960), (750, 1190), (330, 1190), (220, 960)], g(0.20), 9, smooth=False)
    shape(c, [(330, 830), (750, 830), (860, 930), (750, 1060), (330, 1060), (220, 930)], g(0.55), 8, smooth=False)
    shape(c, [(375, 860), (705, 860), (790, 934), (705, 1030), (375, 1030), (290, 934)], g(0.42), 5, smooth=False)
    for k in range(8):
        a = k / 8 * 6.283
        c.arc(540 + math.cos(a) * 285, 945 + math.sin(a) * 102, 8, 0, 7); c.set_source_rgb(*I.INK); c.fill()
    K.text(c, "Pb", 540, 985, 110, g(0.18), "Anton", bold=False)


def s_riot(c, t, d):
    c.set_source_rgb(*g(0.15)); c.paint()
    r = random.Random(8)
    for k in range(9):
        x, y = 60 + k * 122, 440 + r.uniform(-40, 40)
        shape(c, [(x - 12, y - 170), (x + 12, y - 170), (x + 12, y + 90), (x - 12, y + 90)], g(0.34), 5, smooth=False, salt=k)
        shape(c, [(x - 52, y - 118), (x + 52, y - 118), (x + 52, y - 92), (x - 52, y - 92)], g(0.34), 5, smooth=False, salt=k + 20)
    crowd(c, "yell", y0=640, rows=4, seed=5)
    for k in range(9):
        u = (t * 0.8 + k / 9) % 1
        x, y = -80 + u * 1250, 900 - math.sin(u * 3.14) * (420 + 40 * (k % 4)) + 50 * (k % 3)
        q = 30 + 6 * (k % 3)
        shape(c, [(x - q, y - q * .5), (x + q * .4, y - q * .8), (x + q, y), (x + q * .3, y + q * .7), (x - q * .8, y + q * .5)], g(0.5), 6, smooth=False, salt=k)


def s_grams(c, t, d):
    light(c, 540, 760, 1000, BLUE, 0.4)
    shape(c, [(300, 960), (780, 960), (880, 1340), (200, 1340)], g(0.40), 10, smooth=False)
    shape(c, [(600, 964), (776, 964), (872, 1336), (660, 1336)], g(0.20), 0, smooth=False)
    c.arc(540, 1150, 150, 0, 7); c.set_source_rgb(*g(0.93)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(10); c.stroke()
    for k in range(12):
        a = k / 12 * 6.283
        c.move_to(540 + math.cos(a) * 122, 1150 + math.sin(a) * 122); c.line_to(540 + math.cos(a) * 140, 1150 + math.sin(a) * 140); c.stroke()
    a = -1.57 + 1.1 * ease(t / 0.5)
    K.text(c, "93 g", 540, 1240, 74, I.INK, "Anton", bold=False)
    brush(c, [(540, 1150), (540 + math.cos(a) * 60, 1150 + math.sin(a) * 60), (540 + math.cos(a) * 118, 1150 + math.sin(a) * 118)], 12, taper=0.3)
    shape(c, [(515, 880), (565, 880), (575, 962), (505, 962)], g(0.3), 7, smooth=False)
    shape(c, [(400, 850), (450, 760), (520, 700), (560, 705), (630, 765), (684, 850)], tuple(min(1, v + 0.2) for v in BLUE), 8)
    shape(c, [(180, 838), (900, 838), (800, 896), (280, 896)], g(0.62), 9, smooth=False)
    grains(c, 540, 795, 170, 90, t)


def barrel(c, x, y, s, k):
    c.save(); c.translate(x, y); c.scale(s, s)
    shape(c, [(-80, -110), (80, -110), (80, 110), (-80, 110)], g(0.62), 6, smooth=False, salt=k)
    shape(c, [(26, -106), (77, -106), (77, 107), (40, 107)], g(0.30), 0, smooth=False, salt=k)
    for y0 in (-50, 56):
        brush(c, [(-80, y0), (0, y0 + 6), (80, y0)], 6, salt=k + y0)
    trefoil(c, -8, 2, 30)
    c.restore()


def s_barrels(c, t, d):
    c.set_source_rgb(*g(0.05)); c.paint()
    n = int(min(1, t / (d * 0.6)) * 48) + 1
    for k in range(48):
        if k < n:
            q = k // 6
            barrel(c, 90 + (k % 6) * 180, 1330 - q * 150, 0.82, k)


def s_hills(c, t, d):
    gr = cairo.LinearGradient(0, 0, 0, 1200)
    gr.add_color_stop_rgb(0, 0.03, 0.03, 0.035); gr.add_color_stop_rgb(1, 0.34, 0.34, 0.35)
    c.set_source(gr); c.paint()
    for cx, v in ((300, 0.34), (790, 0.26)):
        pts = [(cx - 400, 1160), (cx - 270, 960), (cx - 110, 830), (cx + 60, 815), (cx + 230, 920), (cx + 400, 1160)]
        shape(c, pts + [(cx, 1260)], g(v), 8, salt=cx)
        for k in range(14):
            a = -300 + k * 45
            brush(c, [(cx + a, 1120 - (1 - (a / 380) ** 2) * 180), (cx + a + 9, 1090 - (1 - (a / 380) ** 2) * 180), (cx + a + 24, 1070 - (1 - (a / 380) ** 2) * 180)], 5, salt=k)
    poly(c, [(0, 1130), (W, 1130), (W, H), (0, H)], 0.08)
    for x in range(-20, 1120, 92):
        brush(c, [(x, 1250), (x + 2, 1130), (x, 1010)], 10, taper=0.1, salt=x)
    for y in (1040, 1100, 1160):
        brush(c, [(-20, y), (540, y + 14), (1100, y)], 4, salt=y)
    light(c, 540, 1190, 620, BLUE, 0.22 + 0.06 * math.sin(t * 3))
    trefoil(c, 540, 1100, 66)


def s_clinic(c, t, d):
    """The guard's empty chair at the end of a dead corridor."""
    hall(c)
    beam(c, 540, 330, 0.34 if int(t * 15) % 11 else 0.08, 1300)
    shape(c, [(405, 600), (675, 600), (675, 1130), (405, 1130)], g(0.02), 7, smooth=False)
    chair(c, 330, 1250, 1.0)
    q = ease((t - d * 0.45) / (d * 0.5))                     # two sets of eyes in the doorway
    for x, y in ((490, 800), (592, 770)):
        for e in (-15, 15):
            c.arc(x + e, y, 6.5, 0, 7); c.set_source_rgba(0.95, 0.95, 0.95, q); c.fill()


def s_carry(c, t, d):
    hall(c)
    k = 1 - 0.18 * ease(t / d)
    c.save(); c.translate(540, 800); c.scale(k, k); c.translate(-540, -800)
    b = 10 * abs(math.sin(t * 7))
    person(c, C["t1"], 270, 640 + b, 0.92, "back", tilt=0.05, shade=-1)
    person(c, C["t2"], 815, 640 - b + 10, 0.92, "back", tilt=-0.05)
    if t > d * 0.62:                                         # one of them looks back
        person(c, C["t2"], 815, 640 - b + 10, 0.92, "front", turn_body="back", tilt=-0.05, opn=1.3, smile=0.9, look=(-0.3, 0))
    drum(c, 540, 1060 + b, 0.80)
    c.restore()


def s_vomit(c, t, d):
    room(c, 0.10, 0.05)
    beam(c, 540, 600, 0.2)
    e = ease(t / d)
    j = 14 * max(0, math.sin(t * 6)) ** 4
    for k, x, tl in (("t1", 300, 0.30), ("t2", 790, -0.32)):
        c2 = dict(C[k], bags=1.9, tone=C[k]["tone"] * 0.88)
        person(c, c2, x, 800 + 40 * e + j, 1.12, tilt=tl * (0.4 + e), arms="limp", opn=0.75, smile=-0.8, mouth_open=0.25 + 0.55 * e, look=(0, 0.9), brow=0.7,
               shade=1 if x > 540 else -1)


def s_touch(c, t, d):
    """Glow on their own faces, and they love it."""
    light(c, 540, 1700, 1200, BLUE, 0.6)
    e = ease(t / d)
    person(c, C["wife"], 540, 1230, 2.05, legs=False, glow=1, opn=1.2 + 0.25 * e, smile=0.5 + 0.8 * e, mouth_open=0.5 * e, tilt=0.12 * math.sin(t * 1.4))
    q = random.Random(6)
    for k in range(int(150 * min(1, t / 0.9))):
        sx = q.choice((-1, 1))
        x, y = 540 + sx * (120 + q.gauss(0, 34)), 835 + q.gauss(0, 62)
        c.arc(x, y, q.uniform(2.5, 8), 0, 7); c.set_source_rgb(*(min(1, v + 0.35) for v in BLUE)); c.fill()
    for sx in (-1, 1):
        light(c, 540 + sx * 120, 835, 230, BLUE, 0.55)


def s_wife(c, t, d):
    room(c, 0.07, 0.04)
    e = ease(t / d)
    for k, x, tl in (("old", 160, -0.25), ("friend", 930, 0.28)):
        person(c, dict(C[k], bags=1.8, tone=C[k]["tone"] * 0.8), x, 860, 0.95, tilt=tl, opn=0.5, smile=-0.7, legs=False)
    c.set_source_rgba(0.02, 0.02, 0.025, 0.55 * e); c.paint()
    person(c, C["wife"], 540, 1180, 1.85, legs=False, opn=1.0 + 0.4 * e, smile=-0.4, brow=0.6 * e, look=(0, 0) if t > d * 0.55 else (0.9, 0.1))


def s_bus(c, t, d):
    c.set_source_rgb(*g(0.09)); c.paint()
    b = 7 * math.sin(t * 11)
    c.translate(0, b)
    poly(c, [(0, 0), (W, 0), (740, 330), (340, 330)], 0.22)
    poly(c, [(0, H), (W, H), (740, 1010), (340, 1010)], 0.12)
    for sx in (-1, 1):                                       # windows, with nothing outside
        for k in range(3):
            a, z = 540 + sx * (560 - k * 130), 540 + sx * (450 - k * 118)
            shape(c, [(a, 220 + k * 70), (z, 262 + k * 62), (z, 640 + k * 8), (a, 660 + k * 6)], g(0.02), 8, smooth=False, salt=k)
    brush(c, [(300, -10), (370, 200), (400, 330)], 12, g(0.55), taper=0.1); brush(c, [(780, -10), (710, 200), (680, 330)], 12, g(0.55), taper=0.1)
    turned = t > d * 0.4
    for k, x, y, s in (("doc", 350, 620, 0.52), ("friend", 730, 620, 0.52), ("t2", 215, 800, 0.70), ("old", 865, 800, 0.70)):
        person(c, C[k], x, y, s, legs=False, opn=1.25 if turned else 0.9, look=(0, 0) if turned else ((540 - x) / 400, 0.8), smile=0.1, shade=1 if x > 540 else -1)
        shape(c, [(x - 170 * s, y + 250 * s), (x + 170 * s, y + 250 * s), (x + 190 * s, y + 640 * s), (x - 190 * s, y + 640 * s)], g(0.24), 7, smooth=False, salt=x)
    person(c, C["wife"], 540, 800, 0.96, arms="hold", opn=1.1, smile=-0.45, brow=0.5)
    shape(c, [(438, 1110), (642, 1110), (668, 1330), (412, 1330)], g(0.5), 8, smooth=False)
    shape(c, [(438, 1110), (500, 1092), (560, 1106), (642, 1110), (610, 1138), (470, 1138)], g(0.3), 5, smooth=False)
    light(c, 540, 1210, 420, BLUE, 0.95)


def s_desk(c, t, d):
    room(c, 0.12, 0.05)
    beam(c, 540, 460, 0.25, 1300)
    person(c, C["doc"], 540, 700, 1.05, legs=False, opn=1.05 + 0.3 * ease(t / d), look=(0, 0.9 if t < d * 0.6 else 0), brow=0.5, glow=0.35)
    shape(c, [(60, 1110), (1020, 1110), (1080, 1230), (0, 1230)], g(0.34), 8, smooth=False)
    shape(c, [(0, 1230), (1080, 1230), (1080, 1700), (0, 1700)], g(0.17), 8, smooth=False)
    y = 1130 - 260 * (1 - ease(t / 0.25))
    shape(c, [(445, y - 210), (635, y - 210), (668, y + 20), (412, y + 20)], g(0.5), 8, smooth=False)
    shape(c, [(445, y - 210), (500, y - 230), (560, y - 214), (635, y - 210), (605, y - 184), (470, y - 184)], g(0.3), 5, smooth=False)
    light(c, 540, y - 90, 420, BLUE, 0.9)


def s_broken(c, t, d):
    light(c, 540, 1700, 900, BLUE, 0.3)
    person(c, C["doc"], 540, 1200, 1.9, legs=False, opn=0.8 + 0.6 * ease((t - d * 0.5) / 0.2), smile=-0.3, brow=0.5, look=(0, 0.9) if t < d * 0.5 else (0, 0), glow=0.3)


def s_meter2(c, t, d):
    s_meter(c, t + 0.6, d)
    light(c, 540, 760, 900, YELLOW, 0.10 + 0.10 * (int(t * 15) % 2))


def s_river(c, t, d):
    gr = cairo.LinearGradient(0, 0, 0, 1000)
    gr.add_color_stop_rgb(0, 0.02, 0.02, 0.025); gr.add_color_stop_rgb(1, 0.22, 0.22, 0.23)
    c.set_source(gr); c.paint()
    for k in range(16):
        x = -20 + k * 74
        h = 90 + (k * 53 % 110)
        shape(c, [(x, 860), (x, 860 - h), (x + 78, 860 - h), (x + 78, 860)], g(0.07), 0, smooth=False)
    c.rectangle(0, 860, W, H); c.set_source_rgb(*g(0.05)); c.fill()
    q = random.Random(2)
    for k in range(60):
        y = 880 + (k / 60) ** 1.4 * 700
        x = q.uniform(-50, W) + 30 * math.sin(t * 1.5 + k)
        brush(c, [(x, y), (x + 50 + k, y + 4), (x + 110 + 2 * k, y)], 3 + k * 0.06, g(0.34), salt=k)
    u = 40 * math.sin(t * 2)
    shape(c, [(438, 420 + u), (642, 420 + u), (668, 650 + u), (412, 650 + u)], g(0.5), 8, smooth=False)      # the bag, held out over the water
    I.limb(c, [(1160, 210), (900, 260), (610, 395 + u)], 170, 84, g(0.3), 1, 9)
    I.hand(c, 610, 385 + u, 0.9, 0.74, 1.35, 1, 0.3, 5)
    light(c, 540, 540 + u, 420, BLUE, 0.9)
    light(c, 540, 1080, 520, BLUE, 0.45)


def s_same_day(c, t, d):
    if t < d * 0.46:
        q = ease(t / (d * 0.46))
        person(c, dict(C["wife"], bags=1.8), 540, 1180, 2.0, legs=False, opn=0.95 - 0.35 * q, smile=-0.35, brow=0.3)
        c.set_source_rgba(0.02, 0.02, 0.025, 0.92 * q); c.paint()
    else:
        s_small_chair(c, t, d)


def s_survive(c, t, d):
    """Everyone else's chair is empty."""
    room(c, 0.11, 0.05)
    beam(c, 540, 420, 0.30)
    for x, s in ((130, 0.95), (330, 0.78), (760, 0.78), (950, 0.95)):
        chair(c, x, 1130 if s > 0.9 else 1050, s)
    e = ease(t / d)
    person(c, dict(C["you"], bags=1.9, age=1.0), 540, 720, 1.05, opn=1.25, smile=-0.4 + 0.1 * e, tilt=0.07 * e, look=(0, 0))


def s_city(c, t, d):
    """A sleeping street; one window is still glowing."""
    c.set_source_rgb(*g(0.05)); c.paint()
    q = random.Random(21)
    c.arc(850, 270, 60, 0, 7); c.set_source_rgb(*g(0.75)); c.fill()
    for row, (base, v) in enumerate(((900, 0.12), (1150, 0.17), (1420, 0.24))):
        x = -40
        while x < W:
            w, h = q.uniform(150, 240), q.uniform(170, 330) * (1 + row * 0.15)
            shape(c, [(x, base + 300), (x, base - h), (x + w / 2, base - h - 70), (x + w, base - h), (x + w, base + 300)], g(v), 7, smooth=False, salt=int(x) + row)
            for wx in (x + w * 0.18, x + w * 0.58):
                lit = False
                k = (0.6 + 0.4 * math.sin(t * 3)) * ease(t / 0.9)
                shape(c, [(wx, base - h + 60), (wx + w * 0.22, base - h + 60), (wx + w * 0.22, base - h + 130), (wx, base - h + 130)],
                      tuple(0.03 + v2 * k for v2 in BLUE) if lit else g(0.03), 6, smooth=False, salt=int(wx))
                if lit:
                    light(c, wx + w * 0.11, base - h + 95, 330, BLUE, 0.8 * k)
            x += w + q.uniform(4, 24)
    k = (0.65 + 0.35 * math.sin(t * 3)) * ease((t - 0.3) / 0.8)
    shape(c, [(410, 1700), (410, 1090), (545, 1000), (680, 1090), (680, 1700)], g(0.30), 8, smooth=False)
    shape(c, [(490, 1160), (600, 1160), (600, 1310), (490, 1310)], tuple(0.03 + v2 * k for v2 in BLUE), 8, smooth=False)
    c.save(); c.rectangle(494, 1164, 102, 142); c.clip()        # somebody small is standing in it
    if t > 1.0:
        c.translate(545, 1262); c.scale(0.24, 0.24); I.head_rear(c, dict(hair="long", hair_v=0.02, tone=0.1))
    c.restore()
    light(c, 545, 1235, 480, BLUE, 0.45 * k)


# ------------------------------------------------------------------ v5 staging: people only; the sets live in places.py
def dark_head(c, x, y, s, look="short", tilt=0.0, shoulders=True):
    """The back of somebody's head, close to the lens."""
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s, s); c.set_source_rgb(0.012, 0.012, 0.014)
    if look == "long":
        I.trace(c, I.curve([(0, -200), (95, -178), (136, -80), (140, 60), (150, 210), (0, 260), (-150, 210), (-140, 60), (-136, -80), (-95, -178)])); c.fill()
    else:
        I.trace(c, I.curve([(0, -196), (84, -176), (120, -90), (118, 10), (84, 110), (0, 150), (-84, 110), (-118, 10), (-120, -90), (-84, -176)])); c.fill()
        for sx in (-1, 1):
            c.arc(sx * 116, -4, 26, 0, 7); c.fill()
    if shoulders:
        I.trace(c, I.curve([(-60, 80), (60, 80), (80, 190), (250, 240), (330, 420), (350, 900), (-350, 900), (-330, 420), (-250, 240), (-80, 190)])); c.fill()
    c.restore()


def drool(c, x, y, n, t, seed=1):
    r = random.Random(seed)
    for k in range(n):
        a = r.uniform(-26, 26); L = r.uniform(60, 260) * min(1, t * 1.4)
        brush(c, [(x + a, y), (x + a + r.uniform(-8, 8), y + L * .5), (x + a + r.uniform(-14, 14), y + L)], r.uniform(8, 17), g(0.015), salt=k, taper=0.35)


def v_clinic(c, t, d):
    chair(c, 800, 1290, 1.35)
    q = ease((t - d * 0.5) / (d * 0.35))
    for x, y in ((478, 792), (545, 772)):                      # two sets of eyes at the far end
        for e in (-9, 9):
            c.arc(x + e, y, 5, 0, 7); c.set_source_rgba(1, 1, 1, q); c.fill()


def f_doorway(c, t, d):
    c.set_source_rgb(0.01, 0.01, 0.012)
    I.trace(c, [(-300, -200), (90, -200), (60, 2100), (-300, 2100)]); c.fill()
    I.trace(c, [(-200, -200), (1300, -200), (1300, 40), (-200, 90)]); c.fill()


def v_carry(c, t, d):
    k = 1.0 - 0.20 * ease(t / d)
    c.save(); c.translate(500, 760); c.scale(k, k); c.translate(-500, -760)
    b = 12 * abs(math.sin(t * 6.5))
    person(c, C["t1"], 230, 640 + b, 1.02, "back", tilt=0.10, shade=-1)
    look = t > d * 0.50
    person(c, C["t2"], 800, 650 - b + 10, 1.02, "front" if look else "back", turn_body="back", tilt=-0.08, opn=1.35, smile=1.0, mouth_open=0.35, look=(-0.2, 0))
    drum(c, 515, 1120 + b, 0.92)
    c.restore()


def v_vomit(c, t, d):
    e = ease(t / d)
    j = 22 * max(0, math.sin(t * 5.5)) ** 4
    for k, x, y, s, tl in (("t2", 845, 700, 0.92, -0.42), ("t1", 330, 860, 1.30, 0.40)):
        c2 = dict(C[k], bags=2.0, tone=C[k]["tone"] * 0.9, cheek=0.9)
        yy = y + 50 * e + j
        person(c, c2, x, yy, s, tilt=tl * (0.5 + 0.7 * e), arms="limp", opn=0.55, smile=-0.8, mouth_open=0.35 + 0.65 * e, look=(0, 0.9), brow=0.8,
               shade=1 if x > 540 else -1, head_dx=(26 if tl > 0 else -26))
        a = tl * (0.5 + 0.7 * e)
        mx, my = x + (26 if tl > 0 else -26) * s - math.sin(a) * (-20) * s, yy - 100 * s
        if t > 0.35:
            drool(c, mx + math.sin(-a) * 10, my + 60 * s, 7, t - 0.35, 3 + int(x))


def v_sell(c, t, d):
    e = ease(t / d)
    person(c, C["t2"], 790, 720, 1.10, opn=1.2, smile=0.2 + 1.1 * e, mouth_open=0.4 * e, tilt=-0.16 * e, look=(-0.35, 0.35))
    person(c, C["t1"], 320, 730, 1.24, opn=1.2, smile=0.2 + 1.1 * e, mouth_open=0.4 * e, tilt=0.14 * e, look=(0.25, 0.35), shade=-1)
    drum(c, 540, 1420, 1.25)


def f_you(c, t, d):
    dark_head(c, 965, 1360, 1.75, tilt=-0.05)


def v_glow(c, t, d):
    a = ease((t - 0.25) / 0.6) if int(t * 15) % 7 else 0.6 * ease(t)
    person(c, C["you"], 540, 810, 1.45, legs=False, opn=0.9 + 0.6 * a, glow=a, look=(0, 0.95), mouth_open=0.45 * a, brow=a, tilt=0.05 * math.sin(t))
    drum(c, 540, 1470, 1.55, 0.8 * a + 0.02, t)


def v_super(c, t, d):
    person(c, C["you"], 540, 1560, 3.3, legs=False, glow=1, opn=1.4, brow=0.7, smile=1.0 * ease(t / d), mouth_open=0.35 * ease(t / d), eye_col=BLUE,
           look=(0, 0.8 * (1 - ease((t - d * 0.45) / 0.1))))
    light(c, 540, 1900, 1200, BLUE, 0.55)


def v_house(c, t, d):
    brush(c, [(810, 420), (810, 690)], 12, g(0.4), taper=0.05); brush(c, [(725, 555), (895, 555)], 12, g(0.4), taper=0.05)
    person(c, C["you"], 420, 760, 1.18, legs=False, arms="hold", glow=0.9, smile=0.9, mouth_open=0.25, opn=1.3, look=(0.2, 0.9), tilt=0.08)
    table(c, 1290)
    grains(c, 540, 1290, 110, 70, t)
    light(c, 540, 1290, 900, BLUE, 0.35)


def v_party(c, t, d):
    e = ease(t / d)
    snap = 1 if t > d * 0.55 else 0
    for k, x, y, s, tl in (("old", 150, 640, 1.02, 0.10), ("wife", 930, 640, 1.02, -0.12), ("friend", 540, 540, 0.95, 0.02),
                           ("brother", 270, 960, 1.38, 0.15), ("you", 830, 960, 1.38, -0.13)):
        lk = (0, 0) if snap else ((540 - x) / 520, 1)
        person(c, C[k], x, y, s, tilt=tl * (0.8 + e), legs=False, glow=1, smile=0.6 + 0.7 * e, mouth_open=0.0 if k == "you" else 0.6 * e,
               opn=1.1 + 0.3 * snap, look=lk, shade=1 if x > 540 else -1)
    light(c, 540, 1650, 900, BLUE, 0.75)
    grains(c, 540, 1560, 150, 60, t)


def v_touch(c, t, d):
    e = ease(t / d)
    person(c, C["wife"], 540, 1420, 2.75, legs=False, glow=1, opn=1.2 + 0.3 * e, smile=0.5 + 0.9 * e, mouth_open=0.55 * e, tilt=0.12 * math.sin(t * 1.4))
    q = random.Random(6)
    for sx in (-1, 1):                                        # her own fingers dragging it down her cheeks
        y = 850 + 190 * e
        c.save(); c.translate(540 + sx * 300, y + 260); c.rotate(sx * -0.42); c.scale(1, -1); I.hand(c, 0, 0, 0, 0.86, 2.1, sx, 0.5, 400 + sx * 9); c.restore()
    for k in range(int(190 * min(1, t / 0.9))):
        sx = q.choice((-1, 1))
        x, y = 540 + sx * (165 + q.gauss(0, 42)), 840 + q.gauss(40, 110)
        c.arc(x, y, q.uniform(2.5, 9), 0, 7); c.set_source_rgb(*(min(1, v + 0.35) for v in BLUE)); c.fill()
    for sx in (-1, 1):
        light(c, 540 + sx * 165, 850, 300, BLUE, 0.5)


def v_girl(c, t, d):
    girl(c, 540, 770, 0.70, 0.02 * math.sin(t * 1.5))


def v_egg(c, t, d):
    c.push_group()
    c.translate(540, 760); c.scale(1.15, 1.15); c.translate(-540, -800)
    shape(c, [(540, 560), (660, 660), (706, 830), (650, 980), (540, 1024), (430, 980), (374, 830), (420, 660)], g(0.95), 10)
    shape(c, [(610, 620), (690, 760), (690, 900), (620, 990), (560, 1016), (640, 860)], g(0.60), 0)
    shape(c, [(540, 740), (610, 780), (624, 850), (580, 910), (500, 910), (456, 850), (470, 780)], g(0.40), 7)
    n = int(t / 0.6)
    c.set_operator(cairo.OPERATOR_DEST_OUT); c.set_source_rgba(0, 0, 0, 1)
    for x, y, r in ((455, 600, 88), (560, 566, 92), (650, 640, 84), (430, 720, 74))[:n * 2]:
        c.arc(x, y, r, 0, 7); c.fill()
    c.set_operator(cairo.OPERATOR_OVER)
    c.pop_group_to_source(); c.paint()
    for sx in (-1, 1):                                        # small hands, already covered in it
        I.limb(c, [(540 + sx * 420, 1700), (540 + sx * 330, 1420), (540 + sx * 205, 1180)], 170, 104, g(0.60), 420 + sx, 7)
        c.save(); c.translate(540 + sx * 200, 1180); c.rotate(sx * -0.42); c.scale(1, -1); I.hand(c, 0, 0, 0, 0.88, 2.15, sx, 0.3, 430 + sx * 9); c.restore()
    grains(c, 540, 900, 210, 80, t, seed=12, sy=0.9)
    grains(c, 330, 1130, 90, 40, t, seed=13, sy=1.2); grains(c, 750, 1130, 90, 40, t, seed=14, sy=1.2)


def v_skin(c, t, d):
    a = ease(t / 1.0)
    girl(c, 500, 700, 1.02, 0.03 * math.sin(t * 1.5), glow=0.7 * a, t=t)
    light(c, 500, 900, 800, BLUE, 0.35 * a)


def f_mother(c, t, d):
    dark_head(c, 905, 1230, 1.9, "long", tilt=-0.06 - 0.05 * ease(t / d))


def v_sick(c, t, d):
    e = ease(t / d)
    for k, x, y, s, tl in (("old", 840, 560, 0.86, 0.30), ("friend", 210, 600, 0.92, -0.26), ("wife", 660, 800, 1.18, 0.16), ("brother", 330, 980, 1.55, -0.24)):
        c2 = dict(C[k], bags=1.9, cheek=0.88, tone=C[k]["tone"] * 0.92)
        yy = y + 34 * e
        person(c, c2, x, yy, s, tilt=tl * (0.5 + e), arms="limp", opn=0.62 - 0.22 * e, smile=-0.8, mouth_open=0.15 + 0.35 * (k == "brother"), brow=0.6, look=(0, 0.2),
               shade=1 if x > 540 else -1)


def v_wife(c, t, d):
    e = ease(t / d)
    person(c, C["wife"], 540, 1420, 2.6, legs=False, opn=1.0 + 0.45 * e, smile=-0.45, brow=0.7 * e, look=(0, 0) if t > d * 0.5 else (0.95, 0.1))


def bag(c, x, y, s=1.0, a=0.9):
    c.save(); c.translate(x, y); c.scale(s, s)
    shape(c, [(-102, -110), (102, -110), (128, 110), (-128, 110)], g(0.5), 8, smooth=False)
    shape(c, [(-102, -110), (-40, -130), (20, -114), (102, -110), (70, -82), (-70, -82)], g(0.3), 5, smooth=False)
    for k in range(5):
        brush(c, [(-80 + k * 40, -80), (-88 + k * 44, 10), (-100 + k * 50, 100)], 5, g(0.16), salt=k)
    c.restore()
    light(c, x, y, 430 * s, BLUE, a)


def v_bus(c, t, d):
    b = 9 * math.sin(t * 11)
    c.translate(0, b)
    turned = t > d * 0.42
    for k, x, y, s in (("doc", 360, 660, 0.56), ("friend", 730, 660, 0.56), ("t2", 170, 800, 0.86), ("old", 915, 800, 0.86)):
        person(c, C[k], x, y, s, legs=False, opn=1.35 if turned else 0.8, look=(0, 0) if turned else ((540 - x) / 380, 0.9), smile=0.5 if turned else -0.1, shade=1 if x > 540 else -1)
        shape(c, [(x - 180 * s, y + 210 * s), (x + 180 * s, y + 210 * s), (x + 205 * s, y + 900 * s), (x - 205 * s, y + 900 * s)], g(0.26), 7, smooth=False, salt=int(x))
        shape(c, [(x - 180 * s, y + 210 * s), (x + 180 * s, y + 210 * s), (x + 184 * s, y + 250 * s), (x - 184 * s, y + 250 * s)], g(0.5), 4, smooth=False, salt=int(x) + 1)
    person(c, C["wife"], 540, 890, 1.32, arms="hold", legs=False, opn=1.15, smile=-0.5, brow=0.6, glow=0.4)
    shape(c, [(300, 1500), (780, 1500), (830, 2000), (250, 2000)], g(0.2), 7, smooth=False)
    bag(c, 540, 1400, 1.15, 0.7)


def v_desk(c, t, d):
    person(c, C["doc"], 540, 700, 1.32, legs=False, opn=1.05 + 0.4 * ease(t / d), look=(0, 0.95 if t < d * 0.55 else 0), brow=0.6, glow=0.6, mouth_open=0.25 * ease(t / d))
    shape(c, [(-40, 1250), (1120, 1250), (1200, 1400), (-120, 1400)], g(0.36), 8, smooth=False)
    shape(c, [(-120, 1400), (1200, 1400), (1200, 2050), (-120, 2050)], g(0.16), 8, smooth=False)
    y = 1220 - 320 * (1 - ease(t / 0.22))
    bag(c, 540, y, 1.15, 0.75)


def f_wife(c, t, d):
    dark_head(c, 80, 1330, 1.8, "long", tilt=0.05)


def v_meter(c, t, d):
    c.save(); c.translate(540, 780); c.rotate(-0.06); c.scale(1.14, 1.14); c.translate(-540, -780)
    s_meter(c, t, d)
    c.restore()


def v_meter2(c, t, d):
    s0 = t - (d - 1.03)                                      # the second meter: nothing. nothing. then all of it at once
    c.save(); c.translate(540, 760); c.rotate(0.05); c.scale(1.42, 1.42); c.translate(-560, -760)
    s_meter(c, 0.35 + s0 * 5 if s0 > 0 else 0.0, d)
    c.restore()
    if s0 > 0:
        light(c, 540, 700, 900, YELLOW, 0.16 + 0.14 * (int(t * 8) % 2))


def v_broken(c, t, d):
    q = ease((t - d * 0.5) / 0.2)
    person(c, C["doc"], 540, 1420, 2.6, legs=False, opn=0.8 + 0.65 * q, smile=-0.35, brow=0.3 + 0.6 * q, look=(0, 0.95) if t < d * 0.5 else (0, 0), glow=0.35, mouth_open=0.2 * q)


def v_river(c, t, d):
    q = random.Random(2)
    for k in range(80):
        y = 915 + (k / 80) ** 1.5 * 900
        x = q.uniform(-50, W) + 30 * math.sin(t * 1.5 + k)
        near = math.exp(-((x + 60 - 540) / 260) ** 2)
        brush(c, [(x, y), (x + 50 + k, y + 5), (x + 110 + 2 * k, y)], 4 + k * 0.08, g(0.25 + 0.5 * near), salt=k)
    u = 46 * math.sin(t * 2)
    I.limb(c, [(1200, 150), (930, 250), (640, 420 + u)], 230, 116, g(0.42), 1, 9)
    bag(c, 540, 660 + u, 1.25, 0.9)
    I.hand(c, 620, 420 + u, 0.75, 0.80, 1.75, 1, 0.35, 5)
    light(c, 540, 1250, 620, BLUE, 0.55)


def f_rail(c, t, d):
    c.set_source_rgb(0.01, 0.01, 0.012); c.rectangle(-200, 1660, 1600, 60); c.fill()
    for x in range(-150, 1400, 150):
        c.rectangle(x, 1660, 34, 500); c.fill()


def v_crowd(c, t, d):
    crowd(c, "stare", alt="glow" if t > d * 0.52 else None, y0=640)


def v_same_day(c, t, d):
    if t < 2.85:
        q = ease((t - 1.5) / 1.1)
        person(c, dict(C["wife"], bags=2.0, cheek=0.9, tone=0.86 * (1 - 0.86 * q)), 540, 1380, 2.5, legs=False, opn=0.9 - 0.5 * q, smile=-0.4, brow=0.3)
    else:
        chair(c, 540, 1190, 1.20)
        grains(c, 540, 1165, 80, 40, t, sy=0.25)
        light(c, 540, 1165, 420, BLUE, 0.4)


def v_coffin(c, t, d):
    y = 40 * (1 - ease(t / 0.18))
    c.translate(0, 150 - y); c.translate(540, 950); c.scale(1.2, 1.2); c.translate(-540, -950)
    shape(c, [(330, 830), (750, 830), (860, 960), (750, 1190), (330, 1190), (220, 960)], g(0.24), 9, smooth=False)
    shape(c, [(330, 830), (750, 830), (860, 930), (750, 1060), (330, 1060), (220, 930)], g(0.66), 8, smooth=False)
    shape(c, [(375, 860), (705, 860), (790, 934), (705, 1030), (375, 1030), (290, 934)], g(0.50), 5, smooth=False)
    for k in range(14):
        a = k / 14 * 6.283
        c.arc(540 + math.cos(a) * 285, 945 + math.sin(a) * 102, 9, 0, 7); c.set_source_rgb(*g(0.9)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(4); c.stroke()
    K.text(c, "Pb", 540, 985, 120, g(0.02), "Anton", bold=False)


def v_riot(c, t, d):
    crowd(c, "yell", y0=700, rows=4, dy=190, seed=5)
    for k in range(9):
        u = (t * 0.8 + k / 9) % 1
        x, y = -80 + u * 1250, 900 - math.sin(u * 3.14) * (520 + 50 * (k % 4)) + 50 * (k % 3)
        q = 34 + 9 * (k % 3); a = t * 6 + k
        pts = [(x + math.cos(a + z) * q * f, y + math.sin(a + z) * q * f) for z, f in ((0, 1), (1.2, .8), (2.4, 1.1), (3.5, .8), (4.9, 1))]
        shape(c, pts, g(0.6), 6, smooth=False, salt=k)


def f_fists(c, t, d):
    c.set_source_rgb(0.01, 0.01, 0.012)
    for k, x in enumerate((60, 420, 830, 1050)):
        y = 1500 + 70 * math.sin(t * 9 + k * 2)
        I.trace(c, I.curve([(x - 70, 2200), (x - 62, y + 160), (x - 82, y + 40), (x - 60, y - 60), (x + 20, y - 80), (x + 82, y - 40), (x + 78, y + 70), (x + 60, y + 180), (x + 70, 2200)])); c.fill()


def v_survive(c, t, d):
    for x, y, s in ((110, 1010, 0.62), (290, 960, 0.5), (790, 960, 0.5), (970, 1010, 0.62)):
        chair(c, x, y, s)
    e = ease(t / d)
    person(c, dict(C["you"], bags=2.0, age=1.0), 540, 760, 1.30, opn=1.35, smile=-0.45 + 0.1 * e, tilt=0.09 * e, look=(0, 0))


def b_hills(c):
    PL.sky(c, 0.02, 0.44, 1080, seed=17, clouds=34)
    PL.tree(c, 950, 1090, 200, -1.7, 40, random.Random(5))


def v_hills(c, t, d):
    for cx, v in ((790, 0.30), (290, 0.44)):
        pts = [(cx - 470, 1240), (cx - 300, 1010), (cx - 120, 860), (cx + 70, 845), (cx + 260, 960), (cx + 460, 1240)]
        shape(c, pts + [(cx, 1340)], g(v), 8, salt=cx)
        for k in range(46):
            q = random.Random(k + cx); a = q.uniform(-360, 360); top = 1240 - (1 - (abs(a) / 460) ** 2) * 380
            y = q.uniform(top + 30, 1230)
            brush(c, [(cx + a, y), (cx + a + 5, y - 20), (cx + a + 16, y - 34)], 5, salt=k)
    poly(c, [(-80, 1210), (W + 80, 1210), (W + 80, H + 80), (-80, H + 80)], 0.11)
    for x in range(-40, 1160, 104):
        brush(c, [(x, 1400), (x + 3, 1240), (x, 1080)], 13, g(0.55), taper=0.1, salt=x)
    for y in (1110, 1180, 1250, 1320):
        brush(c, [(-40, y), (540, y + 16), (1120, y)], 5, g(0.6), taper=0.05, salt=y)
        for x in range(-20, 1110, 74):
            brush(c, [(x, y - 9), (x + 6, y + 8), (x + 13, y + 20)], 4, g(0.7), salt=x)
    trefoil(c, 540, 1190, 92)
    light(c, 540, 1190, 480, YELLOW, 0.20)


def v_loop(c, t, d):
    lift.loop(SPEC)(c, t, d)


def o_search(c, t):
    q = "goiânia accident"
    c.save(); c.translate(540, 1310)
    K.rrect(c, -440, -78, 880, 156, 78); K.paint(c, (0.95, 0.95, 0.95), 9, ink=(0, 0, 0))
    c.arc(-360, -8, 27, 0, 7); c.set_source_rgb(0, 0, 0); c.set_line_width(9); c.stroke()
    c.move_to(-341, 13); c.line_to(-318, 38); c.stroke()
    K.text(c, q[:int(max(0, t - 0.1) * 16)], -285, 24, 72, (0, 0, 0), "Inter", bold=True, align="left")
    c.restore()


def B(line, scene, key=None, **k):
    return dict(line=line, scene=scene, key=key, pause=k.pop("pause", 0.22), **k)


BEATS = [
    *globe.opening("GOIÂNIA", "Brazil", 1987, -16.68, -49.26, BLUE, say="Goy-ahnia, Brazil. Nineteen eighty-seven."),
    B("An abandoned clinic. Today, the guard never shows up.", v_clinic, "never shows up", pause=0.35, sfx=[('creak', 0.3), ('groan', 2.0)], music=0, out="dark", eyes=[(469, 792), (487, 792), (536, 772), (554, 772)], calm=True, bg=PL.clinic, fg=f_doorway, flicker=0.12, still=2.6),
    B("Two men carry something out.", v_carry, "something", sfx=[('drag', 0.1)], calm=True, lurk=dict(x=508, y=775, s=0.17, clip=[(447, 714), (553, 714), (553, 960), (447, 960)], v=0.8), bg=PL.clinic, cam="pull"),
    B("By nightfall, they can't stop vomiting.", v_vomit, "vomiting", sfx=[('hit', 0.0, 0.6)], music=1, out="ink", bg=PL.alley, cam="dutch", shadow=(150, -40, 1.25)),
    B("They sell it to you anyway.", v_sell, "anyway", pause=0.4, calm=True, bg=PL.yard, fg=f_you, cam="right"),
    B("That night, something in your junkyard is glowing.", v_glow, "glowing", clicks=6, pause=0.35, sfx=[('groan2', 0.0)], calm=True, bg=PL.yard, cam="push", pool=(540, 600, 1000, 1.0)),
    B("You think it might be supernatural.", v_super, "supernatural", clicks=10, out="burn", bg=PL.rays, cam="crash", pitch=10.5),
    B("So you carry it into your home.", v_house, "home", clicks=12, pause=0.35, sfx=[('creak', 0.6)], calm=True, lurk=dict(x=812, y=548, s=0.44, clip=[(725, 420), (895, 420), (895, 690), (725, 690)], v=0.75), bg=PL.home, cam="slow", pool=(540, 600, 900, 1.3)),
    B("For three days, you invite everyone you love to come and look.", v_party, "everyone you love", clicks=18, music=1, bg=PL.home, cam="push", still=3.4, pool=(540, 500, 900, 1.0)),
    B("They rub it on their skin.", v_touch, "skin", clicks=24, pause=0.4, sfx=[('whisper:look at it. look at it.', 0.2)], music=2, bg=PL.rays, cam="slow", pitch=10.5),
    B("Your niece is six.", v_girl, "six", clicks=8, pause=0.4, sfx=[('rub', 0.3)], music=-3, lurk=dict(x=846, y=812, s=0.42, flip=-1, clip=[(916, 671), (806, 717), (806, 1309), (916, 1506)], v=0.7), bg=PL.hallway, cam="push", shadow=(0, 420, 1.0)),
    B("She sits in the dust and eats an egg.", v_egg, "egg", clicks=26, music=-1, bg=PL.concrete, cam="slow"),
    B("Then she shows her mother how she glows.", v_skin, "glows", clicks=34, pause=0.6, sfx=[('bow', 0.0), ('whisper:look at me. look at me.', 0.6)], music=1, out="bloom", at=(500, 900), bg=PL.hallway, fg=f_mother, cam="left"),
    B("One by one, the people around you get sick.", v_sick, "sick", pause=0.35, sfx=[('gong_soft', 0.0)], music=3, pulse=46, bg=PL.ward, cam="dutch", flicker=0.10),
    B("Only your wife works out why.", v_wife, "wife", pause=0.35, music=2, pulse=50, out="doors", bg=PL.ward, cam="crash", pitch=10.5, pool=(540, 700, 800, 0.6)),
    B("She puts it in a bag. And she takes the bus.", v_bus, "bus", clicks=22, pause=0.45, sfx=[('door', 0.0), ('engine', 0.6)], music=2, pulse=54, calm=True, bg=PL.bus, cam="push", still=2.4),
    B("She sets it on a doctor's desk. \"This is killing my family.\"", v_desk, "killing my family", clicks=16, pause=0.4, sfx=[('slam', 0.2, 0.7)], music=1, pulse=60, calm=True, bg=PL.office, fg=f_wife, cam="slow", still=3.0),
    B("A physicist's meter goes off the scale.", v_meter, "off the scale", clicks=90, music=4, swell=0.7, calm=True, bg=PL.office, cam="shake", pool=(540, 800, 800, 0.35)),
    B("He thinks it's broken. He gets another one.", v_broken, "broken", clicks=10, sfx=[('scrape', 0.0)], music=3, swell=1.0, pause=0.12, bg=PL.office, cam="crash", pitch=10.5, pool=(540, 700, 800, 0.7)),
    B("It wasn't broken.", v_meter2, "wasn't broken", clicks=140, accent=YELLOW, pause=1.15, sfx=[('hit', 0.0, 1.2), ('gong', 0.0)], music=5, hush=0.9, calm=True, bg=PL.concrete, cam="slam", pool=(540, 800, 800, 0.3)),
    B("The fire department was about to throw it in a river.", v_river, "river", clicks=8, sfx=[('drops', 0.0)], pool=(540, 500, 1400, 1.5), bg=PL.river, fg=f_rail, cam="down", shadow=(0, 900, 1.0)),
    B("112,000 people get checked. 249 of them are contaminated.", v_crowd, "249", clicks=20, music=3, bg=PL.bowl, cam="up", still=4.0, shadow=(20, -10, 1.02), pool=(540, 500, 1500, 1.05),
      say="A hundred and twelve thousand people get checked. Two hundred forty-nine of them are contaminated."),
    B("Your wife dies. The same day, so does the little girl.", v_same_day, "same day", pause=0.6, sfx=[('gong_soft', 0.0)], music=-6, hush=0.9, gap=[0.8, 0.3], out="lid", bg=PL.hallway, cam="slow", still=4.4, pool=(540, 800, 620, 0.9)),
    B("Her coffin is lined with lead.", v_coffin, "lead", sfx=[('slam', 0.0), ('rub2', 0.4)], music=-3, lurk=dict(x=812, y=640, s=0.30, clip=[(600, 300), (1000, 300), (1000, 800), (600, 800)], v=0.6), bg=PL.graves, cam="slow", shadow=(0, 60, 1.05), pool=(540, 800, 1300, 1.8)),
    B("More than 2,000 people try to block her burial.", v_riot, "block", say="More than two thousand people try to block her burial.", sfx=[('thunder', 0.0)], music=5, swell=0.9, pulse=76, bg=PL.graves, fg=f_fists, cam="shake", shadow=(20, -10, 1.02), pool=(540, 500, 1500, 1.7)),
    B("You got a bigger dose than she did. You survive.", v_survive, "You survive", pause=0.6, sfx=[('groan2', 1.4)], music=-6, out="bury", lurk=dict(x=235, y=640, s=0.40, clip=[(90, 300), (430, 300), (430, 925), (90, 925)], v=0.7), bg=PL.ward, cam="pull", flicker=0.12, still=2.8),
    B("What's left is buried under two hills, for 300 years.", v_hills, "300 years", accent=YELLOW, sfx=[('thunder', 0.0, 0.7)], calm=True, bg=b_hills, cam="slow", shadow=(0, 0, 1.0),
      say="What's left is buried under two hills, for three hundred years.", pause=0.35),
    B("But some of it was never accounted for.", s_city, "never accounted for", out="drop", clicks=5, pause=0.7, sfx=[('rub', 0.4), ('whisper:come and look. come and look.', 1.3)], music=1),
    dict(globe.ending("GOIÂNIA", -16.68, -49.26, BLUE, "Look up the Goiânia accident.", "Look up the Goy-ahnia accident.", o_search), key="Goiânia accident", music=1),
]
