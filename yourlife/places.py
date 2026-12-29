"""Detailed sets for the scary-history channel, drawn behind the people (noir.py engraves, lights and moves them as a separate layer).

Box is a real one-point-perspective room: proj(X, Y, z) with X, Y in -1..1 (left/right, ceiling/floor) and z from 1 (us) to Z (far wall).
"""
import math
import random

import cairocffi as cairo

from . import ink as I
from .ink import brush, g, shape

W, H = 1080, 1920


def fill(c, pts, v, a=1.0):
    I.trace(c, pts); c.set_source_rgba(*g(v), a); c.fill()


def grad(c, x0, y0, x1, y1, v0, v1, pts=None):
    gr = cairo.LinearGradient(x0, y0, x1, y1)
    gr.add_color_stop_rgb(0, *g(v0)); gr.add_color_stop_rgb(1, *g(v1))
    c.set_source(gr)
    if pts:
        I.trace(c, pts); c.fill()
    else:
        c.paint()


def blob(c, x, y, r, v, a, sy=1.0):
    c.save(); c.translate(x, y); c.scale(1, sy)
    gr = cairo.RadialGradient(0, 0, 0, 0, 0, r)
    gr.add_color_stop_rgba(0, *g(v), a); gr.add_color_stop_rgba(1, *g(v), 0)
    c.set_source(gr); c.arc(0, 0, r, 0, 7); c.fill(); c.restore()


def crack(c, x, y, a, n, r, w=5, v=0.0):
    pts = [(x, y)]
    for _ in range(n):
        a += r.uniform(-0.7, 0.7)
        L = r.uniform(24, 70)
        x, y = x + math.cos(a) * L, y + math.sin(a) * L
        pts.append((x, y))
        if r.random() < 0.25 and n > 3:
            crack(c, x, y, a + r.choice((-1, 1)) * 0.9, n // 2, r, w * 0.6, v)
    if len(pts) > 2:
        brush(c, pts, w, g(v), j=0.4, taper=0.5)


class Box:
    def __init__(s, vx=540, vy=820, hw=700, up=1000, dn=1150, Z=5.0):
        s.vx, s.vy, s.hw, s.up, s.dn, s.Z = vx, vy, hw, up, dn, Z

    def p(s, X, Y, z):
        return s.vx + X * s.hw / z, s.vy + Y * (s.dn if Y > 0 else s.up) / z

    def wall(s, sx, y0, y1, z0, z1):
        return [s.p(sx, y0, z0), s.p(sx, y0, z1), s.p(sx, y1, z1), s.p(sx, y1, z0)]

    def flat(s, Y, x0, x1, z0, z1):
        return [s.p(x0, Y, z0), s.p(x1, Y, z0), s.p(x1, Y, z1), s.p(x0, Y, z1)]

    def shell(s, c, left=0.30, right=0.20, floor=0.22, ceil=0.16, back=0.30, fade=0.35):
        n = 0.86
        for pts, v in ((s.wall(-1, -1, 1, n, s.Z), left), (s.wall(1, -1, 1, n, s.Z), right)):
            grad(c, pts[0][0], 0, pts[1][0], 0, v, v * fade, pts)
        for pts, v in ((s.flat(1, -1, 1, n, s.Z), floor), (s.flat(-1, -1, 1, n, s.Z), ceil)):
            grad(c, 0, pts[0][1], 0, pts[2][1], v, v * fade, pts)
        fill(c, [s.p(-1, -1, s.Z), s.p(1, -1, s.Z), s.p(1, 1, s.Z), s.p(-1, 1, s.Z)], back)

    def edges(s, c, w=7):
        for X in (-1, 1):
            for Y in (-1, 1):
                a, b = s.p(X, Y, 0.86), s.p(X, Y, s.Z)
                brush(c, [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b], w, taper=0.15)
        q = [s.p(-1, -1, s.Z), s.p(1, -1, s.Z), s.p(1, 1, s.Z), s.p(-1, 1, s.Z)]
        for k in range(4):
            a, b = q[k], q[(k + 1) % 4]
            brush(c, [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b], w * 0.8, taper=0.1)

    def line(s, c, a, b, w=3, v=0.02, al=1.0):
        c.move_to(*s.p(*a)); c.line_to(*s.p(*b)); c.set_source_rgba(*g(v), al); c.set_line_width(w); c.stroke()

    def zs(s, step=0.35, grow=1.13):
        z, o = 0.9, []
        while z < s.Z:
            o.append(z); z += step; step *= grow
        return o

    def tiles(s, c, y0=0.0, y1=1.0, rows=5, v=0.03, miss=0.10, seed=1):
        """Wall tiles on both sides; some have fallen off."""
        r = random.Random(seed)
        zs = s.zs(0.22, 1.10) + [s.Z]
        for sx in (-1, 1):
            for a, b in zip(zs, zs[1:]):
                for k in range(rows):
                    h0, h1 = y0 + (y1 - y0) * k / rows, y0 + (y1 - y0) * (k + 1) / rows
                    if r.random() < miss:
                        fill(c, s.wall(sx, h0, h1, a, b), 0.04)
                    elif r.random() < 0.25:
                        fill(c, s.wall(sx, h0, h1, a, b), r.choice((0.0, 0.6)), 0.12)
                s.line(c, (sx, y0, a), (sx, y1, a), 4 / a + 1.2, v)
            for k in range(rows + 1):
                h = y0 + (y1 - y0) * k / rows
                s.line(c, (sx, h, 0.86), (sx, h, s.Z), 3.0, v)

    def floor(s, c, cols=6, v=0.02, check=0.0, seed=2, step=0.3):
        r = random.Random(seed)
        zs = s.zs(step, 1.12) + [s.Z]
        for q, (a, b) in enumerate(zip(zs, zs[1:])):
            for k in range(cols):
                x0, x1 = -1 + 2 * k / cols, -1 + 2 * (k + 1) / cols
                if check and (k + q) % 2:
                    fill(c, s.flat(1, x0, x1, a, b), 0.0, check)
                if r.random() < 0.07:
                    fill(c, s.flat(1, x0, x1, a, b), 0.0, 0.6)
            s.line(c, (-1, 1, a), (1, 1, a), 4 / a + 1, v)
        for k in range(cols + 1):
            x = -1 + 2 * k / cols
            s.line(c, (x, 1, 0.86), (x, 1, s.Z), 3, v)

    def boards(s, c, n=9, v=0.02, seed=4):
        r = random.Random(seed)
        for k in range(n):
            x0, x1 = -1 + 2 * k / n, -1 + 2 * (k + 1) / n
            fill(c, s.flat(1, x0, x1, 0.86, s.Z), r.choice((0.0, 0.0, 0.8)), r.uniform(0.02, 0.14))
            s.line(c, (x0, 1, 0.86), (x0, 1, s.Z), 5, v)
            for _ in range(2):
                z = r.uniform(1, s.Z)
                s.line(c, (x0, 1, z), (x1, 1, z), 5 / z + 1, v)

    def door(s, c, sx, z0, z1, top=-0.30, open_=False, v=0.16):
        fill(c, s.wall(sx, top - 0.05, 1, z0 - 0.06, z1 + 0.08), v * 2.0)
        fill(c, s.wall(sx, top, 1, z0, z1), 0.0 if open_ else v)
        shape(c, s.wall(sx, top, 1, z0, z1), None, 6, smooth=False, j=0.5)
        if not open_:
            m = (z1 - z0) * 0.18
            for a, b in ((top + 0.10, 0.22), (0.36, 0.88)):
                shape(c, s.wall(sx, a, b, z0 + m, z1 - m), g(v * 0.7), 4, smooth=False, j=0.5)
            k = s.p(sx, 0.32, z0 + m * 0.5); c.arc(*k, 9 / z0 + 2, 0, 7); c.set_source_rgb(*g(0.8)); c.fill()

    def lamp(s, c, z, on=0.9, w=0.16, l=0.32):
        fill(c, s.flat(-1, -w * 1.25, w * 1.25, z - 0.05, z + l + 0.08), 0.03)
        fill(c, s.flat(-1, -w, w, z, z + l), on)

    def grime(s, c, seed=3, n=14):
        """Damp, peeling plaster and cracks."""
        r = random.Random(seed)
        for _ in range(n):
            sx = r.choice((-1, 1)); z = r.uniform(1.0, s.Z * 0.8); y = r.uniform(-0.95, 0.2)
            x0, y0 = s.p(sx, y, z)
            blob(c, x0, y0, 190 / z, 0.0, 0.55, r.uniform(1, 2.4))
            if r.random() < 0.6:                              # a patch of bare wall with a curled lip
                q = 80 / z * r.uniform(0.7, 1.5)
                pts = [(x0 + math.cos(a) * q * r.uniform(0.5, 1.0) * 0.55, y0 + math.sin(a) * q * r.uniform(0.8, 1.4)) for a in [k * 0.785 for k in range(8)]]
                shape(c, pts, g(0.05), 3, smooth=False, j=0.4)
                brush(c, [pts[5], pts[6], pts[7], pts[0]], 5 / z + 1, g(0.34), taper=0.4)
            if r.random() < 0.7:
                crack(c, x0, y0, r.uniform(0, 6.3), 6, r, 6 / z + 1)
        for _ in range(9):                                    # drips running down
            sx = r.choice((-1, 1)); z = r.uniform(1.05, s.Z * 0.7); y = r.uniform(-0.9, 0.0)
            a, b = s.p(sx, y, z), s.p(sx, y + r.uniform(0.15, 0.5), z)
            brush(c, [a, ((a[0] + b[0]) / 2 + 3, (a[1] + b[1]) / 2), b], 9 / z + 1, g(0.02), taper=0.8)

    def litter(s, c, n=30, seed=6, big=1.0):
        r = random.Random(seed)
        for _ in range(n):
            z = r.uniform(0.95, s.Z * 0.8); x, y = s.p(r.uniform(-0.98, 0.98), 1, z)
            q = r.uniform(12, 44) / z * big
            a = r.uniform(0, 6.3)
            pts = [(x + math.cos(a + k) * q * r.uniform(0.6, 1.2), y + math.sin(a + k) * q * 0.45) for k in (0, 1.4, 2.7, 4.2)]
            shape(c, pts, g(r.choice((0.12, 0.35, 0.65))), 3, smooth=False, j=0.3)


def sky(c, v0=0.02, v1=0.26, y1=1150, moon=None, seed=2, clouds=22):
    grad(c, 0, 0, 0, y1, v0, v1)
    r = random.Random(seed)
    if moon:
        x, y, q = moon
        blob(c, x, y, q * 5, 0.8, 0.45)
        c.arc(x, y, q, 0, 7); c.set_source_rgb(*g(0.97)); c.fill()
        for _ in range(6):
            a, d = r.uniform(0, 6.3), r.uniform(0, 0.7) * q
            blob(c, x + math.cos(a) * d, y + math.sin(a) * d, q * r.uniform(0.15, 0.35), 0.45, 0.6)
    for _ in range(clouds):
        x, y = r.uniform(-100, W + 100), r.uniform(0.05, 0.85) * y1
        blob(c, x, y, r.uniform(140, 380), r.choice((0.0, 0.0, 0.55)), r.uniform(0.18, 0.4), r.uniform(0.16, 0.34))


def tree(c, x, y, L, a=-1.57, w=30, r=None, depth=0, v=0.02):
    r = r or random.Random(int(x))
    x1, y1 = x + math.cos(a) * L, y + math.sin(a) * L
    mx, my = (x + x1) / 2 + r.uniform(-0.12, 0.12) * L, (y + y1) / 2
    I.limb(c, [(x, y), (mx, my), (x1, y1)], w, w * 0.62, g(v), int(x), 0)
    if depth < 6 and L > 16:
        for k in range(2 if depth else 3):
            tree(c, x1, y1, L * r.uniform(0.62, 0.82), a + r.uniform(-0.75, 0.75), w * 0.6, r, depth + 1, v)


def bricks(c, y0=-60, y1=H + 60, v=0.24, h=62, w=150, seed=5):
    r = random.Random(seed)
    c.set_source_rgb(*g(0.03)); c.paint()
    for row in range(int((y1 - y0) / h) + 1):
        x = -90 - (row % 2) * w / 2
        while x < W + 60:
            q = v * r.uniform(0.55, 1.35)
            if r.random() > 0.03:
                y = y0 + row * h
                shape(c, [(x + 4, y + 4), (x + w - 5, y + 3), (x + w - 4, y + h - 5), (x + 3, y + h - 4)], g(q), 0, smooth=False, j=1.5, salt=int(x) + row * 31)
            x += w
    for _ in range(16):
        blob(c, r.uniform(0, W), r.uniform(0, H), r.uniform(150, 380), 0.0, 0.5, r.uniform(0.7, 1.8))
    for _ in range(4):
        crack(c, r.uniform(0, W), r.uniform(0, 900), 1.5, 10, r, 7)


def plaster(c, v=0.20, seed=8):
    r = random.Random(seed)
    c.set_source_rgb(*g(v)); c.paint()
    for _ in range(26):
        blob(c, r.uniform(0, W), r.uniform(0, H), r.uniform(120, 420), 0.0, r.uniform(0.25, 0.6), r.uniform(0.6, 2.0))
    for _ in range(7):
        crack(c, r.uniform(0, W), r.uniform(0, H * 0.7), r.uniform(0, 6.3), 11, r, 8)


def wallpaper(b, c, v=0.05, n=9):
    """Striped paper on the far wall of a Box, coming off in strips."""
    r = random.Random(4)
    for k in range(n * 2):
        x0 = -1 + k / n
        if k % 2:
            fill(c, [b.p(x0, -1, b.Z), b.p(x0 + 1 / n, -1, b.Z), b.p(x0 + 1 / n, 0.62, b.Z), b.p(x0, 0.62, b.Z)], v, 0.55)
    a, e = b.p(-1, 0.62, b.Z), b.p(1, 0.62, b.Z)
    brush(c, [a, ((a[0] + e[0]) / 2, a[1]), e], 12, g(0.5), taper=0.05)
    for _ in range(4):
        x = r.uniform(-0.85, 0.85); y = r.uniform(-0.8, 0.0)
        p, q = b.p(x, y, b.Z), b.p(x + 0.09, y + r.uniform(0.2, 0.4), b.Z)
        shape(c, [p, (q[0], p[1] + 8), (q[0] - 6, q[1]), ((p[0] + q[0]) / 2, q[1] - 24), (p[0], q[1] - 6)], g(0.05), 3, smooth=False)
        brush(c, [(p[0], q[1] - 6), ((p[0] + q[0]) / 2, q[1] + 22), (q[0], q[1])], 5, g(0.25), taper=0.4)


def window(c, x, y, w, h, night=0.03, bars=(1, 2), v=0.42):
    shape(c, [(x - 22, y - 22), (x + w + 22, y - 22), (x + w + 22, y + h + 22), (x - 22, y + h + 22)], g(v), 6, smooth=False)
    grad(c, 0, y, 0, y + h, night, night + 0.10, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)])
    for k in range(1, bars[0] + 1):
        q = x + w * k / (bars[0] + 1); shape(c, [(q - 7, y), (q + 7, y), (q + 7, y + h), (q - 7, y + h)], g(v), 3, smooth=False)
    for k in range(1, bars[1] + 1):
        q = y + h * k / (bars[1] + 1); shape(c, [(x, q - 7), (x + w, q - 7), (x + w, q + 7), (x, q + 7)], g(v), 3, smooth=False)
    shape(c, [(x - 40, y + h + 20), (x + w + 40, y + h + 20), (x + w + 48, y + h + 48), (x - 48, y + h + 48)], g(v * 1.2), 5, smooth=False)


def curtain(c, x, y, w, h, side=1, v=0.30):
    shape(c, [(x, y), (x + w, y), (x + w * (0.75 if side > 0 else 1.05), y + h * 0.55), (x + w * 0.9, y + h), (x - w * 0.05, y + h), (x + w * (0.05 if side > 0 else 0.3), y + h * 0.55)], g(v), 5)
    for k in range(5):
        q = x + w * (k + 0.5) / 5
        brush(c, [(q, y), (q + 6, y + h * 0.5), (q - 4, y + h)], 7, g(0.05), salt=k)


def frame(c, x, y, w, h, tilt=0.0, face=True):
    c.save(); c.translate(x, y); c.rotate(tilt)
    shape(c, [(-w, -h), (w, -h), (w, h), (-w, h)], g(0.5), 6, smooth=False)
    shape(c, [(-w * .78, -h * .82), (w * .78, -h * .82), (w * .78, h * .82), (-w * .78, h * .82)], g(0.14), 4, smooth=False)
    if face:                                                  # a portrait whose face has been scratched out
        c.arc(0, -h * 0.15, w * 0.34, 0, 7); c.set_source_rgb(*g(0.6)); c.fill()
        shape(c, [(-w * .55, h * .8), (-w * .3, h * .3), (w * .3, h * .3), (w * .55, h * .8)], g(0.42), 0)
        r = random.Random(int(x))
        for _ in range(9):
            brush(c, [(r.uniform(-.4, .0) * w, r.uniform(-.5, .2) * h), (0, -h * .15), (r.uniform(.0, .4) * w, r.uniform(-.5, .2) * h)], 4)
    c.restore()


def bulb(c, x, y, s=1.0, on=1.0):
    brush(c, [(x + 4, -40), (x - 3, y / 2), (x, y - 40 * s)], 6, g(0.35), taper=0.05)
    shape(c, [(x - 13 * s, y - 44 * s), (x + 13 * s, y - 44 * s), (x + 15 * s, y - 14 * s), (x - 15 * s, y - 14 * s)], g(0.3), 4, smooth=False)
    c.arc(x, y + 8 * s, 27 * s, 0, 7); c.set_source_rgb(*g(0.25 + 0.75 * on)); c.fill()
    blob(c, x, y, 620 * s, 0.9, 0.30 * on)


def junk(c, x, y, w, h, seed=1, n=70):
    """A heap of real scrap: pipes, wheels, sheets, gears, springs, a bed frame."""
    r = random.Random(seed)
    top = lambda q: y - h * max(0, 1 - abs(q) ** 1.7)
    shape(c, [(x - w, y + 60)] + [(x + q / 5 * w, top(q / 5) + 30) for q in range(-5, 6)] + [(x + w, y + 60)], g(0.06), 0)
    for k in range(n):
        q = r.uniform(-0.95, 0.95)
        px, py = x + q * w, top(q) + (y - top(q)) * (k / n) ** 0.8 + r.uniform(-10, 10)
        s, a = r.uniform(26, 76), r.uniform(-1.2, 1.2)
        v = r.uniform(0.18, 0.75)
        kind = r.randrange(6)
        c.save(); c.translate(px, py); c.rotate(a)
        if kind == 0:
            I.limb(c, [(-s * 2, 0), (0, r.uniform(-9, 9)), (s * 2, 0)], 20, 20, g(v), k, 4)
            c.arc(s * 2, 0, 10, 0, 7); c.set_source_rgb(*g(0.02)); c.fill()
        elif kind == 1:
            for q2, vv in ((1, 0.10), (0.62, v), (0.2, 0.03)):
                c.arc(0, 0, s * q2, 0, 7); c.set_source_rgb(*g(vv)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(4); c.stroke()
            for m in range(6):
                c.move_to(0, 0); c.line_to(math.cos(m * 1.047) * s * .6, math.sin(m * 1.047) * s * .6)
            c.stroke()
        elif kind == 2:
            shape(c, [(-s, -s * .7), (s * .9, -s * .8), (s, s * .6), (-s * .5, s * .8)], g(v), 5, smooth=False, salt=k)
            for m in range(5):
                brush(c, [(-s * .8 + m * s * .4, -s * .7), (-s * .75 + m * s * .4, 0), (-s * .7 + m * s * .4, s * .65)], 5, g(v * 0.35))
        elif kind == 3:
            pts = [(math.cos(m * .393) * s * (0.95 if m % 2 else 0.70) * .8, math.sin(m * .393) * s * (0.95 if m % 2 else 0.70) * .8) for m in range(16)]
            shape(c, pts, g(v), 4, smooth=False, salt=k); c.arc(0, 0, s * .22, 0, 7); c.set_source_rgb(*g(0.02)); c.fill()
        elif kind == 4:
            shape(c, [(-s * .5, -s * .7), (s * .5, -s * .7), (s * .5, s * .7), (-s * .5, s * .7)], g(v), 5, smooth=False, salt=k)
            for m in (-.35, .3):
                brush(c, [(-s * .5, s * m), (0, s * m + 5), (s * .5, s * m)], 6)
        else:
            pts = [(-s * 1.4 + m * s * .28, (-1) ** m * s * .3) for m in range(11)]
            c.set_source_rgb(*g(v)); c.set_line_width(7); c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.stroke()
        c.restore()


def fence(c, y0, y1, v=0.20, step=36):
    """Corrugated metal."""
    for k, x in enumerate(range(-40, W + 60, step)):
        fill(c, [(x, y0 + (k * 37 % 23)), (x + step, y0 + (k * 37 % 23)), (x + step, y1), (x, y1)], v * (1.35 if k % 2 else 0.55))
    r = random.Random(3)
    for _ in range(12):
        blob(c, r.uniform(0, W), r.uniform(y0, y1), r.uniform(80, 220), 0.0, 0.6, 1.4)


# ------------------------------------------------------------------ whole sets
def clinic(c):
    b = Box(500, 760, 760, 1000, 1300, 6.5)
    b.shell(c, 0.36, 0.22, 0.30, 0.20, 0.42, 0.42)
    b.tiles(c, 0.05, 1.0, 5, miss=0.13)
    b.floor(c, 6, check=0.45)
    for z in (1.3, 2.5, 4.2):
        b.lamp(c, z, 0.95 if z == 2.5 else 0.08)
    b.door(c, -1, 1.45, 2.0, open_=True); b.door(c, 1, 2.1, 2.9); b.door(c, -1, 3.1, 4.1); b.door(c, 1, 4.0, 5.2, open_=True)
    b.grime(c, 3, 18)
    b.edges(c)
    p = [b.p(-0.45, -0.30, b.Z), b.p(0.45, -0.30, b.Z), b.p(0.45, 1, b.Z), b.p(-0.45, 1, b.Z)]
    shape(c, p, g(0.0), 6, smooth=False)
    for x in (-0.6, 0.35, 0.7):                               # ceiling panels hanging by their wires
        a = b.p(x, -1, 1.7)
        brush(c, [a, (a[0] + 14, a[1] + 120), (a[0] - 6, a[1] + 210)], 5, g(0.05))
        shape(c, [(a[0] - 60, a[1] + 190), (a[0] + 60, a[1] + 230), (a[0] + 48, a[1] + 262), (a[0] - 66, a[1] + 220)], g(0.5), 5, smooth=False)
    b.litter(c, 46, 6)


def yard(c):
    sky(c, 0.03, 0.34, 1000, moon=(820, 250, 74), seed=4)
    fence(c, 760, 1260)
    grad(c, 0, 1200, 0, H, 0.16, 0.05, [(-60, 1210), (W + 60, 1210), (W + 60, H + 60), (-60, H + 60)])
    junk(c, 60, 1330, 470, 620, 2, 95)
    junk(c, 1040, 1330, 460, 720, 7, 95)
    brush(c, [(300, -40), (305, 200), (300, 380)], 9, g(0.4), taper=0.05)
    brush(c, [(300, 380), (345, 420), (318, 476), (268, 452), (276, 420)], 17, g(0.5), taper=0.25)       # a hook


def home(c, win=True):
    b = Box(540, 800, 800, 1000, 1150, 2.0)
    b.shell(c, 0.24, 0.16, 0.26, 0.10, 0.27, 0.6)
    b.boards(c)
    wallpaper(b, c)
    b.grime(c, 9, 6)
    b.edges(c, 6)
    if win:
        window(c, 725, 420, 170, 270, bars=(1, 1)); curtain(c, 660, 380, 78, 400, 1); curtain(c, 880, 380, 78, 400, -1)
    frame(c, 255, 510, 62, 84, -0.09)
    frame(c, 420, 440, 44, 56, 0.05)
    bulb(c, 540, 200, 1.0, 0.5)


def hallway(c):
    """The house at night: one long corridor, one lit door at the end."""
    b = Box(540, 830, 640, 900, 1150, 7.0)
    b.shell(c, 0.24, 0.17, 0.24, 0.10, 0.80, 0.55)
    b.boards(c, 7)
    b.door(c, -1, 1.25, 1.75); b.door(c, 1, 1.7, 2.4, open_=True); b.door(c, -1, 2.7, 3.7, open_=True); b.door(c, 1, 3.6, 4.9)
    b.grime(c, 21, 10)
    b.edges(c)


def alley(c):
    bricks(c, v=0.26)
    grad(c, 0, 1330, 0, H, 0.20, 0.03, [(-60, 1340), (W + 60, 1310), (W + 60, H + 60), (-60, H + 60)])
    brush(c, [(-60, 1342), (540, 1322), (1140, 1310)], 9)
    for k in range(5):
        shape(c, [(60 + k * 26, -40), (78 + k * 26, -40), (78 + k * 26, 1320), (60 + k * 26, 1320)] if k in (0, 3) else [(0, 0), (1, 0), (1, 1)], g(0.40), 5, smooth=False)
    window(c, 800, 250, 170, 230, bars=(2, 0), v=0.34)
    r = random.Random(4)
    for _ in range(30):
        x, y = r.uniform(0, W), r.uniform(1360, 1850)
        blob(c, x, y, r.uniform(40, 130), 0.6, 0.25, 0.22)


def ward(c):
    b = Box(540, 700, 800, 900, 1350, 4.2)
    b.shell(c, 0.32, 0.24, 0.30, 0.16, 0.36, 0.5)
    b.tiles(c, -0.1, 1.0, 6, miss=0.03, seed=9)
    b.floor(c, 6, check=0.35, seed=8)
    for z in (1.3, 2.3, 3.3):
        b.lamp(c, z, 0.95)
    b.edges(c, 6)
    for sx in (-1, 1):                                        # iron beds with stained sheets, running away from us
        for z in (3.2, 2.3, 1.55):
            x0, x1 = sx * 0.97, sx * 0.50
            m = [b.p(x0, 0.42, z), b.p(x1, 0.42, z), b.p(x1, 0.42, z + 0.42), b.p(x0, 0.42, z + 0.42)]
            f = [b.p(x0, 0.42, z), b.p(x1, 0.42, z), b.p(x1, 0.68, z), b.p(x0, 0.68, z)]
            shape(c, m, g(0.72), 5, smooth=False); shape(c, f, g(0.45), 5, smooth=False)
            for x in (x0, x1):
                b.line(c, (x, 0.18, z), (x, 1, z), 13 / z, 0.55)
            for h in (0.18, 0.30):
                b.line(c, (x0, h, z), (x1, h, z), 9 / z, 0.55)
            q = b.p((x0 + x1) / 2, 0.42, z + 0.2); blob(c, q[0], q[1], 60 / z, 0.0, 0.8, 0.5)


def bus(c):
    b = Box(540, 760, 660, 760, 1050, 4.4)
    b.shell(c, 0.30, 0.22, 0.24, 0.34, 0.28, 0.6)
    b.floor(c, 9, seed=3, step=0.5)
    for sx in (-1, 1):
        z = 0.95
        while z < 4.0:
            e = z * 1.32
            shape(c, b.wall(sx, -0.62, 0.10, z, e), g(0.02), 7, smooth=False)
            a, d = b.p(sx, -0.62, z + (e - z) * .3), b.p(sx, 0.10, z + (e - z) * .7)
            brush(c, [a, ((a[0] + d[0]) / 2, (a[1] + d[1]) / 2), d], 14 / z, g(0.28), alpha=0.7)
            z = e * 1.05
        b.line(c, (sx * 0.55, -0.86, 0.86), (sx * 0.55, -0.86, 4.4), 9, 0.75)
        for z in (1.1, 1.5, 2.1, 3.0):                        # straps
            p = b.p(sx * 0.55, -0.86, z); q = 120 / z
            brush(c, [p, (p[0] + 5, p[1] + q * .6), (p[0], p[1] + q)], 9 / z, g(0.5), taper=0.1)
            c.arc(p[0], p[1] + q + 22 / z, 22 / z, 0, 7); c.set_source_rgb(*g(0.6)); c.set_line_width(7 / z); c.stroke()
    shape(c, [b.p(-0.8, -0.6, 4.4), b.p(0.8, -0.6, 4.4), b.p(0.8, 0.1, 4.4), b.p(-0.8, 0.1, 4.4)], g(0.02), 6, smooth=False)
    b.lamp(c, 1.3, 0.95, 0.10, 0.5); b.lamp(c, 2.5, 0.95, 0.10, 0.9)
    b.edges(c, 6)


def office(c):
    b = Box(540, 780, 800, 1000, 1150, 1.9)
    b.shell(c, 0.24, 0.16, 0.16, 0.10, 0.30, 0.6)
    q0, q1 = b.p(-1, 0.0, b.Z), b.p(1, 1.0, b.Z)
    for k in range(12):
        x = q0[0] + (q1[0] - q0[0]) * k / 11
        c.move_to(x, q0[1]); c.line_to(x, q1[1])
    for k in range(9):
        y = q0[1] + (q1[1] - q0[1]) * k / 8
        c.move_to(q0[0], y); c.line_to(q1[0], y)
    c.set_source_rgb(*g(0.05)); c.set_line_width(4); c.stroke()
    shape(c, [(165, 330), (430, 330), (430, 830), (165, 830)], g(0.40), 7, smooth=False)       # medicine cabinet
    shape(c, [(188, 354), (408, 354), (408, 806), (188, 806)], g(0.05), 5, smooth=False)
    r = random.Random(5)
    for row in range(4):
        y = 460 + row * 112
        shape(c, [(188, y), (408, y), (408, y + 9), (188, y + 9)], g(0.5), 0, smooth=False)
        x = 200
        while x < 385:
            w, h = r.uniform(16, 32), r.uniform(34, 76)
            shape(c, [(x, y), (x, y - h * .7), (x + w * .3, y - h * .8), (x + w * .3, y - h), (x + w * .7, y - h), (x + w * .7, y - h * .8), (x + w, y - h * .7), (x + w, y)], g(r.uniform(.3, .9)), 3, smooth=False)
            x += w + r.uniform(5, 14)
    window(c, 690, 380, 200, 300, bars=(0, 0))
    for k in range(13):                                       # blinds
        y = 384 + k * 23
        shape(c, [(690, y), (890, y + (k % 5 == 2) * 9), (890, y + 14), (690, y + 12)], g(0.5), 3, smooth=False)
    b.grime(c, 14, 6)
    b.edges(c, 6)


def bowl(c):
    """The stadium at night."""
    sky(c, 0.02, 0.14, 700, seed=6)
    for q in range(9):
        y = 420 + q * 46
        shape(c, [(-60, y + 80), (260, y + 10), (540, y), (820, y + 10), (1140, y + 80), (1140, y + 150), (-60, y + 150)], g(0.10 + 0.018 * q), 4)
    r = random.Random(3)
    for _ in range(420):
        x, y = r.uniform(0, W), r.uniform(450, 830)
        c.arc(x, y, r.uniform(3, 6), 0, 7); c.set_source_rgb(*g(r.uniform(0.2, 0.6))); c.fill()
    for x in (150, 930):
        for a in (-26, 26):
            brush(c, [(x + a * 1.6, 560), (x + a, 300), (x + a * .6, 120)], 12, g(0.40), taper=0.05)
        for k in range(8):
            y = 160 + k * 48
            brush(c, [(x - 34, y), (x, y + 22), (x + 34, y + 44)], 6, g(0.35), taper=0.1)
        shape(c, [(x - 120, 40), (x + 120, 40), (x + 120, 160), (x - 120, 160)], g(0.12), 6, smooth=False)
        for k in range(8):
            c.arc(x - 84 + (k % 4) * 56, 72 + (k // 4) * 54, 22, 0, 7); c.set_source_rgb(*g(1)); c.fill()
        blob(c, x, 100, 560, 0.9, 0.55)


def graves(c):
    sky(c, 0.02, 0.36, 900, seed=12, clouds=30)
    tree(c, 130, 900, 210, -1.45, 44, random.Random(4)); tree(c, 990, 880, 190, -1.7, 40, random.Random(11))
    r = random.Random(8)
    for row, (y, s, v) in enumerate(((700, 0.55, 0.20), (770, 0.8, 0.28), (870, 1.1, 0.40))):
        grad(c, 0, y, 0, y + 260, 0.14, 0.05, [(-60, y + 60), (300, y + 40), (760, y + 56), (1140, y + 38), (1140, H), (-60, H)])
        x = -20 + row * 40
        while x < W + 40:
            c.save(); c.translate(x, y + 60); c.rotate(r.uniform(-0.12, 0.12)); c.scale(s, s)
            if r.random() < 0.65:
                shape(c, [(-14, -190), (14, -190), (14, -140), (58, -140), (58, -112), (14, -112), (14, 10), (-14, 10), (-14, -112), (-58, -112), (-58, -140), (-14, -140)], g(v), 5, smooth=False)
            else:
                shape(c, [(-56, 10), (-56, -80), (-34, -122), (0, -134), (34, -122), (56, -80), (56, 10)], g(v), 5)
            c.restore()
            x += r.uniform(110, 190) * s


def river(c):
    sky(c, 0.02, 0.30, 880, moon=(250, 260, 62), seed=9)
    r = random.Random(4)
    for row, (h, v) in enumerate(((230, 0.12), (130, 0.05))):
        x = -60
        while x < W + 40:
            w, q = r.uniform(56, 130), h * r.uniform(0.45, 1.25)
            shape(c, [(x, 900), (x, 900 - q), (x + w, 900 - q), (x + w, 900)], g(v), 0, smooth=False)
            for _ in range(3):
                a, b = x + r.uniform(8, w - 14), 900 - r.uniform(20, max(22, q - 12))
                c.rectangle(a, b, 7, 10); c.set_source_rgb(*g(0.55)); c.fill()
            x += w + r.uniform(0, 12)
    grad(c, 0, 890, 0, H, 0.03, 0.12, [(-60, 896), (W + 60, 896), (W + 60, H + 60), (-60, H + 60)])


def rays(c, x=540, y=800, n=80, v=0.30, seed=3):
    """Nothing but light scratched outwards from behind someone's head."""
    c.set_source_rgb(*g(0.01)); c.paint()
    r = random.Random(seed)
    for k in range(n):
        a = k / n * 6.283 + r.uniform(-.03, .03)
        r0, r1 = r.uniform(300, 520), r.uniform(800, 1500)
        brush(c, [(x + math.cos(a) * r0, y + math.sin(a) * r0), (x + math.cos(a) * (r0 + r1) / 2, y + math.sin(a) * (r0 + r1) / 2), (x + math.cos(a) * r1, y + math.sin(a) * r1)],
              r.uniform(8, 26), g(v * r.uniform(.5, 1.2)), taper=0.8)


def concrete(c):
    plaster(c, 0.26, 5)
    for y in (330, 1010, 1690):
        brush(c, [(-40, y), (540, y + 14), (1120, y - 6)], 10, g(0.02), taper=0.1)
    for x in (120, 900):
        brush(c, [(x, -40), (x + 10, 900), (x - 6, 1960)], 9, g(0.02), taper=0.1)
