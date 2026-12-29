"""The opening of every scary-history episode: a claw machine packed with living heads.

It always starts the same way (claw in the middle, every eye on it) but the claw wanders a different path and drops on a different
head each time. Whoever it picks is who you are this episode.

    spec = dict(place="GOIÂNIA", year="1987", who=CAST dict, slot=0..9, seed=int, color=BLUE)
"""
import math
import random

import cairocffi as cairo

from . import ink as I, kit as K
from .ink import brush, g, light, shape

W, H = 1080, 1920
STOP, DROP, GRAB, LIFT, SLAM = 1.35, 1.60, 1.80, 1.95, 2.55       # seconds
END = 2.95
PLACES = ["LAKE NYOS 1986", "CENTRALIA 1962", "KYSHTYM 1957", "DONORA 1948", "GOIÂNIA 1987", "MINAMATA 1956", "HALIFAX 1917",
          "BHOPAL 1984"]
SLOTS = [(x, 1010) for x in (215, 390, 560, 720, 880)] + [(x, 1150) for x in (165, 320, 480, 640, 800, 930)]


def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def face(seed):
    r = random.Random(seed)
    hair = r.choice(["short", "slick", "long", "bald", "short", "long"])
    return dict(hair=hair, hair_v=r.choice([0.07, 0.12, 0.3, 0.6]), tone=r.uniform(0.55, 0.9), jaw=r.uniform(0.84, 1.1), cheek=r.uniform(0.9, 1.0),
                long=r.uniform(0.95, 1.08), age=r.uniform(0.1, 1.0), bags=r.uniform(0.5, 1.5), brow=r.uniform(7, 14), eye=r.uniform(0.9, 1.15),
                mustache=hair != "long" and r.random() < 0.2, stubble=hair != "long" and r.random() < 0.25)


def path(spec, t):
    """Claw x over time: same start, then a path that depends on the episode."""
    r = random.Random(spec["seed"])
    x1 = SLOTS[spec["slot"]][0]
    stops = [540, r.uniform(190, 420), r.uniform(660, 900), x1] if r.random() < 0.5 else [540, r.uniform(660, 900), r.uniform(190, 420), x1]
    ts = [0.12, 0.52, 0.95, STOP]
    if t <= ts[0]:
        return stops[0]
    for a, b, u, v in zip(stops, stops[1:], ts, ts[1:]):
        if t < v:
            return a + (b - a) * ease((t - u) / (v - u))
    return x1


def claw(c, x, y, opn, sway=0.0):
    """Steel claw hanging from the top; y = the hub. opn 0 closed .. 1 open."""
    c.set_source_rgb(*g(0.05)); c.set_line_width(20); c.move_to(x - sway * 2, 200); c.line_to(x, y - 90); c.stroke()
    c.set_source_rgb(*g(0.55)); c.set_line_width(9); c.move_to(x - sway * 2, 200); c.line_to(x, y - 90); c.stroke()
    c.save(); c.translate(x, y); c.rotate(-sway * 0.002)
    w = 92 + 46 * opn
    for sx in (-1, 1):
        shape(c, [(sx * 26, -30), (sx * (w + 24), 34), (sx * (w + 34), 120), (sx * (w * 0.62 + 6), 214), (sx * (w * 0.62 - 16), 200),
                  (sx * (w + 2), 116), (sx * (w - 8), 56), (sx * 16, -2)], g(0.74 if sx < 0 else 0.42), 7, smooth=False, salt=sx + 3)
        c.arc(sx * (w + 14), 62, 11, 0, 7); c.set_source_rgb(*g(0.2)); c.fill()
    shape(c, [(-52, -96), (52, -96), (66, -34), (40, 8), (-40, 8), (-66, -34)], g(0.66), 7, smooth=False)
    shape(c, [(10, -94), (50, -94), (64, -34), (38, 6), (14, 6)], g(0.34), 0, smooth=False)
    shape(c, [(-9, 0), (9, 0), (13, 34 + 70 * opn), (0, 62 + 120 * opn), (-13, 34 + 70 * opn)], g(0.5), 6, smooth=False)
    c.restore()


def machine(c, sign, lit, col):
    """Cabinet, sign and glass glints, drawn over the pit."""
    for x0, x1 in ((0, 62), (W - 62, W)):
        c.rectangle(x0, 0, x1 - x0, H); c.set_source_rgb(*g(0.16)); c.fill()
        brush(c, [((x0 or x1 - 62) + (62 if x0 == 0 else 0), -20), ((x1 if x0 == 0 else x0) + 2, 900), (x1 if x0 == 0 else x0, 1940)], 9, taper=0.1)
    c.rectangle(0, 0, W, 330); c.set_source_rgb(*g(0.16)); c.fill()
    brush(c, [(-20, 330), (540, 333), (1100, 330)], 10, taper=0.1)
    shape(c, [(110, 130), (970, 130), (970, 292), (110, 292)], g(0.03), 9, smooth=False)
    if lit:
        light(c, 540, 210, 560, col, 0.45)
    size = min(118, 118 * 790 / max(1, K.text_width(c, sign, 118, "Anton", False)))
    K.text(c, sign, 540, 211 + size * 0.37, size, tuple(min(1, v + 0.15) for v in col) if lit else (0.80, 0.80, 0.80), "Anton", bold=False)
    for x, w, a in ((150, 90, 0.07), (270, 34, 0.05), (820, 60, 0.05)):
        I.trace(c, [(x, 340), (x + w, 340), (x + w - 260, 1500), (x - 260, 1500)]); c.set_source_rgba(1, 1, 1, a); c.fill()


def scene(c, t, spec, stop_at=None):
    """One drawing of the machine at time t. stop_at: keep the claw wandering (used for the ending loop)."""
    who, slot, col = spec["who"], spec["slot"], spec["color"]
    sx, sy = SLOTS[slot]
    idle = stop_at is not None
    if idle:                                                 # drifts, then settles exactly where the opening begins
        x = 540 + 260 * math.sin((stop_at - t) * 2.0) * ease((stop_at - t) / 0.7)
    else:
        x = path(spec, t)
    v = 0 if idle or t > STOP else (path(spec, t + 0.05) - path(spec, t - 0.05)) * 0.35
    y0 = 520
    down = sy - 205
    y = y0
    if not idle:
        if t > DROP:
            y = y0 + (down - y0) * ease((t - DROP) / (GRAB - DROP))
        if t > LIFT:
            y = down - (down - 640) * ease((t - LIFT) / 0.5)
    lift = 0 if idle or t < LIFT else (down - y)
    c.save()
    if not idle and t > SLAM:
        q = ease((t - SLAM) / 0.18)
        z = 1 + 2.0 * q
        fx, fy = sx, sy - lift                               # zoom into the lifted face
        c.translate(fx + (540 - fx) * q, fy + (800 - fy) * q); c.scale(z, z); c.translate(-fx, -fy)
    c.rectangle(-400, 0, W + 800, H); c.set_source_rgb(*g(0.12)); c.fill()
    gr = cairo.RadialGradient(540, 480, 40, 540, 700, 900)
    gr.add_color_stop_rgba(0, 1, 1, 1, 0.42); gr.add_color_stop_rgba(1, 1, 1, 1, 0.0)
    c.set_source(gr); c.rectangle(-400, 0, W + 800, H); c.fill()
    chosen_known = not idle and t > STOP + 0.05
    others = ease((t - LIFT) / 0.6) if not idle else 0
    r = random.Random(77)
    k = 0
    rows = [(1010, 0.60, [s for s in SLOTS if s[1] == 1010]), (1150, 0.66, [s for s in SLOTS if s[1] == 1150]),
            (1300, 0.74, [(x, 1300) for x in (110, 290, 470, 650, 830, 985)]), (1470, 0.84, [(x, 1470) for x in (190, 400, 610, 830, 1010)]),
            (1660, 0.92, [(x, 1660) for x in (110, 330, 560, 780, 990)]), (1850, 1.0, [(x, 1850) for x in (200, 450, 700, 950)])]
    for ry, s, xs in rows:
        for hx, hy in xs:
            k += 1
            tilt = r.uniform(-0.42, 0.42)
            f = face(k * 13 + 5)
            jx, jy = r.uniform(-14, 14), r.uniform(-16, 16)
            pick = (hx, hy) == (sx, sy) and not (idle)
            if pick:
                f = who
                u = ease((t - STOP) / 0.15)
                py = hy - lift
                if lift > 4:                                 # the neck just keeps coming
                    I.limb(c, [(hx, hy + 170), (hx + 10 * math.sin(t * 9), hy - lift * 0.4 + 90), (hx, py + 60)], 74, 62, g(f.get("tone", 0.8) * 0.5), 5, 6)
                    for q in range(int(lift // 34)):
                        yy = py + 118 + q * 34
                        if yy < hy + 120:
                            brush(c, [(hx - 30, yy), (hx, yy + 7), (hx + 30, yy)], 3.5, salt=q)
                c.save(); c.translate(hx, py); c.rotate(tilt * (1 - u)); c.scale(0.66, 0.66)
                a = math.atan2(y - hy, x - hx)
                lk = (0, 0) if chosen_known else (math.cos(a), math.sin(a))
                gl = ease((t - LIFT) / 0.3)
                I.hair_back(c, f)
                I.head(c, f, look=lk, opn=1.0 + 0.45 * u, smile=1.15 * ease((t - GRAB) / 0.5), mouth_open=0.55 * ease((t - GRAB) / 0.5), glow=gl,
                       col=col, eye_col=col if gl > 0.1 else None, brow=0.5 * u)
                c.restore()
                if gl:
                    light(c, hx, py, 430, col, 0.35 * gl)
                claw(c, x, y, 1 - ease((t - GRAB) / 0.12) if t > DROP - 0.15 else 0.25, v)
                continue
            tx, ty = (sx, sy - lift) if chosen_known else (x, y + 60)
            a = math.atan2(ty - hy, tx - hx)
            c.save(); c.translate(hx + jx, hy + jy); c.rotate(tilt); c.scale(s, s)
            sh = 1 if hx > 540 else -1
            I.hair_back(c, f)
            I.head(c, f, look=(math.cos(a - tilt), math.sin(a - tilt)), opn=1.0 + 0.3 * (0 if chosen_known else 1), smile=1.0 * others - 0.15,
                   mouth_open=0.35 * others if k % 3 == 0 else 0, brow=0.3, shade=sh)
            c.restore()
        c.rectangle(-400, 0, W + 800, H); c.set_source_rgba(0.02, 0.02, 0.025, 0.13 if ry < 1470 else 0); c.fill()
    if idle:
        claw(c, x, y, 0.25, 0)
    c.restore()
    if idle or t <= SLAM:
        i = int((t if not idle else stop_at - t) * 15)
        landed = not idle and t > GRAB
        machine(c, f"{spec['place']} {spec['year']}" if landed else PLACES[(i * 3 + 1) % len(PLACES)], landed, col)


def hook(spec):
    return lambda c, t, d: scene(c, t, spec)


def loop(spec):
    """Ending: the claw drifts back to where the opening starts, so the video loops."""
    return lambda c, t, d: scene(c, min(t, d - 0.02), spec, stop_at=d)


def title(spec):
    def s(c, t, d):
        light(c, 540, 1700, 1300, spec["color"], 0.5)
        I.person(c, spec["who"], 540, 1250, 2.1, legs=False, glow=0.9, col=spec["color"], smile=1.15 - 1.5 * ease((t - 0.5) / (d * 0.6)),
                 mouth_open=0.55 * (1 - ease((t - 0.5) / (d * 0.5))), opn=1.45, eye_col=spec["color"], tilt=-0.09 * ease(t / d), brow=0.3)
    return s


def title_over(spec):
    def o(c, t):
        s = 1.35 - 0.35 * ease(t / 0.12)
        size = min(230, 230 * 900 / max(1, K.text_width(c, spec["place"], 230, "Anton", False)))
        c.save(); c.translate(540, 345); c.scale(s, s)
        K.text(c, spec["place"], 0, 0, size, (0.98, 0.98, 0.98), "Anton", bold=False, outline=26, ink=(0, 0, 0))
        c.restore()
    return o


SFX = [("motor", 0.05, 1.0), ("clank", GRAB - 0.03, 1.0), ("sting", LIFT, 0.8), ("boom", SLAM, 0.8)]
