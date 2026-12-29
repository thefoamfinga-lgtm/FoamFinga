"""The globe: an old engraved globe spins, the operator watches over the top of it, and one long finger drags it to a stop.
The opening (and the loop at the end) of the episodes since 12/29: `BEATS = globe.opening(...) + story + [globe.ending(...)]`.
python -m yourlife.globe --still OUT.png t1 t2 ...   (e1.5 = 1.5 s into the ending)

Map: Natural Earth 1:50m through the world-atlas package (public domain). The idea "a spinning globe picks the place" is common on TikTok;
the drawing, the character, the finger, the cracks and the words here are ours.
"""
import json
import math
import random
import sys
from pathlib import Path

import cairocffi as cairo
import cv2
import numpy as np

from . import dread, elevator as lift, ink as I, kit as K, noir, plate
from .ink import brush, g, light, shape

W, H, FPS = 1080, 1920, 30
CX, CY, R = 540, 1222, 418
ROLL = math.radians(-14)                                      # the axis leans, like a real globe
UP = math.radians(9)                                          # the finger lands a little above the middle
STOP = 2.6                                                    # the globe stands still, the second beat (place and year) begins
BRAKE, DIVE = STOP - 0.9, 0.70                                # finger touches; length of the dive into the crack at the end
TW, TH = 8192, 4096
ASK = ("WHERE DID YOU DIE", "IN YOUR PAST LIFE?")             # the pick (12/29), whispered by the narrator
_M = {}


def world():
    """(land 0..1, ink of coasts and borders 0..1, country number) as flat maps."""
    if "w" in _M:
        return _M["w"]
    f = Path(__file__).parents[1] / ".cache/globe.npz"
    if not f.exists():
        d = json.loads((Path(__file__).parents[1] / "assets/world/countries-50m.json").read_text())
        (sx, sy), (tx, ty) = d["transform"]["scale"], d["transform"]["translate"]
        arcs = [np.cumsum(np.array(a, float), 0) * (sx, sy) + (tx, ty) for a in d["arcs"]]
        land, ids, ink = np.zeros((TH, TW), np.uint8), np.zeros((TH, TW), np.uint8), np.zeros((TH, TW), np.uint8)
        px = lambda p: np.round(np.stack([(p[:, 0] + 180) / 360 * TW, (90 - p[:, 1]) / 180 * TH], 1) * 16).astype(np.int32)
        geo = d["objects"]["countries"]["geometries"]
        for n, q in enumerate(geo):
            for poly in ([q["arcs"]] if q["type"] == "Polygon" else q["arcs"]):
                rings = [px(np.concatenate([arcs[a] if a >= 0 else arcs[~a][::-1] for a in r])) for r in poly]
                cv2.fillPoly(ids, rings, n % 250 + 1, shift=4)
                cv2.fillPoly(land, rings, 255, cv2.LINE_AA, shift=4)
        for a in arcs:
            keep = np.abs(a[:, 0]) < 179.9
            for run in np.split(a, np.where(~keep)[0]):
                run = run[np.abs(run[:, 0]) < 179.9]
                if len(run) > 1:
                    cv2.polylines(ink, [px(run)], False, 255, 9, cv2.LINE_AA, shift=4)
        f.parent.mkdir(exist_ok=True); np.savez_compressed(f, land=land, ink=ink, ids=ids)
    z = np.load(f)
    _M["w"] = (z["land"], z["ink"], z["ids"])
    return _M["w"]


def sphere():
    if "s" not in _M:
        world()
        n = 2 * R + 8
        y, x = np.mgrid[0:n, 0:n].astype(np.float32)
        x, y = (x - n / 2) / R, (n / 2 - y) / R
        r2 = x * x + y * y
        z = np.sqrt(np.clip(1 - r2, 0, 1))
        _M["s"] = (x, y, z, np.clip((1 - np.sqrt(r2)) * R + 0.5, 0, 1))
    return _M["s"]


ease = lambda u: (lambda v: v * v * (3 - 2 * v))(min(1.0, max(0.0, u)))


def spin(t, frm=0):
    """Degrees still to go (0 = the place is under the finger)."""
    v = 640.0
    if t < BRAKE:
        return v * (BRAKE - t) + spin(BRAKE, frm)
    if t < STOP:                                              # the finger bites: it slows in jerks
        u = (t - BRAKE) / (STOP - BRAKE)
        return v * (STOP - BRAKE) / 3.0 * (1 - u) ** 3 + 3.0 * (1 - u) * math.sin(u * 40) * (u > 0.25)
    s = t - STOP
    return -4.5 * math.exp(-s * 9) * math.sin(s * 26)


def globe(t, s, turn=spin):
    """The ball itself -> (BGR float 0..1, alpha, light map of the accent)."""
    land, ink, ids = world()
    x, y, z, al = sphere()
    c, si = math.cos(-ROLL), math.sin(-ROLL)
    X, Y = x * c - y * si, x * si + y * c                     # axis upright
    far = ease((STOP - t) / 2.2)
    lat0 = math.radians(s["lat"]) - UP + math.radians(14) * far * (1 if s["lat"] < 25 else -1)
    clat, slat = math.cos(lat0), math.sin(lat0)
    lat = np.arcsin(np.clip(Y * clat + z * slat, -1, 1))
    lon = np.arctan2(X, z * clat - Y * slat)
    v = (TH * (0.5 - lat / math.pi)).astype(np.float32)
    speed = abs(turn(t) - turn(t + 1 / FPS))
    n = int(min(14, max(1, speed / 1.2)))
    A = np.zeros(x.shape, np.float32); B = np.zeros(x.shape, np.float32)
    for k in range(n):                                        # motion blur
        go = turn(t + (k / n) * 0.45 / FPS)
        u = ((np.degrees(lon) + s["lon"] - go + 180) % 360 / 360 * TW).astype(np.float32)
        A += cv2.remap(land, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); B += cv2.remap(ink, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    A /= 255 * n; B /= 255 * n
    on = ease((t - STOP) / 0.25)
    lam = np.clip(-0.50 * x + 0.55 * y + 0.67 * z, 0, 1)
    dim = 1 - 0.45 * on
    tone = (0.10 + 0.95 * lam ** 1.1) * (0.20 + 0.66 * A) * dim
    tone += (1 - z) ** 4 * 0.10 * (x > 0)                      # a thin rim on the dark side
    blur = min(1.0, speed / 9)
    B = np.minimum(1, B * 1.35)
    wob = plate.noise(*x.shape, 60, 11) * 0.10 + plate.noise(*x.shape, 22, 12 + int(t * 8) % 3) * 0.035
    # lines run round the ball like cut copper; a second family crosses them on the shaded land
    p1 = np.arcsin(np.clip(Y, -1, 1)) * 58 + wob * 3
    p2 = np.arctan2(X, z + 0.05) * 40 + Y * 14 + wob * 3
    duty = np.interp(tone, [0, 0.03, 0.12, 0.35, 0.62, 0.86, 1], [0, 0.03, 0.26, 0.52, 0.78, 0.98, 1.16]).astype(np.float32)
    a = plate.lines(p1, duty, 0.30)
    cross = np.interp(tone, [0, 0.10, 0.26, 0.48, 0.60], [0.6, 0.66, 0.78, 0.96, 1.2]).astype(np.float32)
    a = a * (1 - A * (1 - plate.lines(p2, cross, 0.30)))
    val = a * np.clip(0.30 + 0.95 * np.sqrt(np.clip(tone, 0, 1)), 0, 1) * 0.86 + tone * 0.14
    val *= 1 - B * 0.96
    val *= 1 - 0.85 * np.clip((0.04 - (1 - np.sqrt(np.clip(x * x + y * y, 0, 1)))) / 0.03, 0, 1) * 0.8          # dark outline
    out = np.repeat(val[:, :, None], 3, 2)
    L = np.zeros_like(out)
    if on:
        q = (X * 0 + math.sin(UP) * Y + math.cos(UP) * z)      # closeness to the finger
        dist = np.arccos(np.clip(q, -1, 1))
        bgr = np.float32(s["col"][::-1])
        u = ((np.degrees(lon) + s["lon"] - spin(t, 0) + 180) % 360 / 360 * TW)
        me = ids[int(TH * (0.5 - s["lat"] / 180)), int((s["lon"] + 180) / 360 * TW)]
        near = ids[np.clip(v, 0, TH - 1).astype(int), np.clip(u, 0, TW - 1).astype(int)] == me
        mine = cv2.GaussianBlur((near & (me > 0)).astype(np.float32), (0, 0), 1.0)
        pulse = 0.88 + 0.12 * math.sin((t - STOP) * 7)
        reach = 0.95 * ease((t - STOP) / 0.6)
        glow = np.exp(-(dist / (0.10 + 0.34 * reach)) ** 2) * 0.85 + np.exp(-dist / 0.6) * 0.30
        out = out * (1 - 0.6 * mine[:, :, None] * on) + (mine * on * (0.30 + 0.55 * a) * (1 - B))[:, :, None] * bgr
        L = (glow * on * pulse)[:, :, None] * bgr
        out = out + L * (0.26 + 0.9 * val[:, :, None]) * (1 - 0.75 * mine[:, :, None])
    return np.clip(out, 0, 1), al * (1 if blur >= 0 else 1)


def tip(t):
    """Where the fingertip is."""
    r = R * math.sin(UP)
    x, y = CX + r * math.sin(ROLL) * -1, CY - r * math.cos(ROLL)
    if t < BRAKE:
        u = ease((t - BRAKE + 0.34) / 0.34)
        return x + 190 * (1 - u), y - 330 * (1 - u)
    u = min(1.0, (t - BRAKE) / (STOP - BRAKE))
    j = random.Random(int(t * 30)).uniform(-1, 1)
    drag = 46 * math.sin(math.pi * min(1, u * 1.15)) * (1 - u) ** 0.5 if u < 1 else 0
    s = t - STOP
    k = -14 * math.exp(-s * 9) * math.sin(s * 26) if s > 0 else 0
    return x + drag + 7 * j * (0 < u < 1) + k, y + 4 * j * (0 < u < 1)


def finger(c, t):
    """His arm from the upper right; the index finger is far too long."""
    if t < BRAKE - 0.5:
        return
    x, y = tip(t)
    press = ease((t - BRAKE) / 0.1)
    sk = g(0.93)
    c.save(); c.translate(x, y)
    I.limb(c, [(760, -640), (520, -520), (322, -380)], 210, 128, g(0.26), 700, 9)                      # sleeve
    I.limb(c, [(350, -400), (300, -362), (262, -330)], 104, 92, g(0.80), 701, 6)                        # cuff
    I.limb(c, [(300, -366), (236, -304), (196, -262)], 62, 74, sk, 702, 6)                               # wrist
    for k, (a, b, m) in enumerate((((196, -196), (150, -120), (206, -92)), ((222, -204), (186, -118), (240, -96)), ((246, -220), (224, -138), (272, -124)))):   # curled under
        I.limb(c, [a, b, m], 42 - 3 * k, 27, g(0.80 - 0.08 * k), 703 + k, 5)
    shape(c, [(214, -300), (278, -254), (272, -196), (214, -168), (160, -192), (146, -246), (172, -290)], sk, 6, salt=707)
    I.limb(c, [(160, -236), (92, -204 - 14 * press), (52, -122 - 10 * press), (4, -8)], 45, 19, sk, 708, 6)      # the finger
    I.limb(c, [(172, -286), (96, -296), (52, -262)], 40, 25, g(0.88), 709, 5)                             # thumb
    for (px, py), w in (((97, -200 - 14 * press), 17), ((52, -120 - 10 * press), 14)):                  # knuckle creases
        for d in (-7, 0, 7):
            brush(c, [(px - w, py + d - 5), (px, py + d + 4), (px + w * 0.8, py + d - 3)], 3, salt=int(px + d))
    shape(c, [(20, -46), (6, -44), (-9, 2), (-3, 9), (10, -4)], g(0.60), 4, salt=712)                     # nail
    for k in range(3):
        brush(c, [(180 + k * 26, -262 + k * 14), (168 + k * 26, -228 + k * 12), (176 + k * 24, -196 + k * 8)], 4, salt=714 + k, alpha=0.7)
    c.restore()


def pulse(t, d):
    """1 on a cello stroke (the stop, and the dive), dying away. d = how long the place stays."""
    v = t - STOP
    return 0.0 if v < 0 else math.exp(-(v - (d - DIVE if v >= d - DIVE else 0)) * 4.0)


def grin(c, u, col):
    """Ear to ear, far too many teeth. Head coordinates; u 0..1.15."""
    w, up = 40 + 62 * u, 88 * u                               # the corners climb toward the ears
    y = 96
    top = [(-w, y - up), (-w * 0.62, y - up * 0.34), (0, y - 4), (w * 0.62, y - up * 0.34), (w, y - up)]
    bot = [(w * 0.84, y - up * 0.30 + 12 * u), (w * 0.48, y + 40 * u), (0, y + 60 * u), (-w * 0.48, y + 40 * u), (-w * 0.84, y - up * 0.30 + 12 * u)]
    T, B = I.curve(top, False), I.curve(bot, False)
    c.save()
    I.trace(c, T + B); c.set_source_rgb(*g(0.02)); c.fill_preserve(); c.clip()
    ty = lambda x: np.interp(x, [q[0] for q in T], [q[1] for q in T])
    by = lambda x: np.interp(x, [q[0] for q in B[::-1]], [q[1] for q in B[::-1]])
    n = 17
    for row in (0, 1):
        for k in range(n):
            a, b = -w + 2 * w * k / n, -w + 2 * w * (k + 1) / n
            m0, m1 = (ty(a) + by(a)) / 2, (ty(b) + by(b)) / 2
            e = random.Random(k * 3 + row).uniform(-0.8, 0.8)
            pts = [(a + 1, ty(a) - 4), (b - 1, ty(b) - 4), (b - 2.2, m1 - 1 + e), (a + 2.2, m0 - 1 + e)] if row == 0 else [(a + 2.2, m0 + 2 + e), (b - 2.2, m1 + 2 + e), (b - 1, by(b) + 4), (a + 1, by(a) + 4)]
            I.trace(c, pts); c.set_source_rgb(*g(1.0 if row == 0 else 0.86)); c.fill()
    c.restore()
    brush(c, top, 8, taper=0.3, salt=760); brush(c, bot, 7, taper=0.3, salt=761)
    for sx in (-1, 1):                                        # skin pushed up into folds
        for k in range(3):
            q = 9 + k * 9
            brush(c, [(sx * (w - 14 + q * 0.4), y - up - 20 - q * 0.5), (sx * (w + q * 0.5), y - up + 2), (sx * (w * 0.92 + q * 0.4), y - up + 26 + q)], 5 - k, salt=762 + k)


def watcher(c, s, up=0.0, hit=0.0, lit=0.0):
    """He looks straight at you, always. up 0 = half hidden behind the globe, 1 = risen and grinning."""
    c.save()
    c.translate(CX - 40, 716 - 142 * up - 12 * hit); c.rotate(-0.03 + 0.13 * up)
    z = 1.16 + 0.12 * up + 0.03 * hit; c.scale(z, z)
    q = min(1, up)
    I.limb(c, [(10, 90), (30, 260), (60, 460)], 84, 110, g(0.42), 720, 6)
    I.head(c, lift.OPERATOR, opn=1.18 + 0.32 * q, smile=0.0, look=(0, 0), brow=0.2 + 0.6 * q, glow=0.75 * q * lit, col=s["col"], eye_col=s["col"] if lit > 0.3 else None, shade=-1)
    if up > 0.02:
        c.save(); I.clip(c, [(x * 1.10, y) for x, y in I._outline(lift.OPERATOR)]); grin(c, min(1.12, up) + 0.05 * hit, s["col"]); c.restore()
    lift.cap(c)
    c.restore()


def stand(c):
    """Brass ring and foot."""
    c.save(); c.translate(CX, CY); c.rotate(-ROLL)
    for r, w, v in ((R + 34, 34, 0.0), (R + 34, 24, 0.62)):
        c.arc(0, 0, r, -math.pi / 2, math.pi / 2); c.set_source_rgb(*g(v)); c.set_line_width(w); c.stroke()
    for k in range(37):
        a = -math.pi / 2 + k * math.pi / 36
        q = R + (24 if k % 3 else 21)
        c.move_to(math.cos(a) * q, math.sin(a) * q); c.line_to(math.cos(a) * (R + 40), math.sin(a) * (R + 40)); c.set_source_rgb(*I.INK); c.set_line_width(3.5); c.stroke()
    for sy in (-1, 1):
        shape(c, [(-15, sy * (R + 2)), (15, sy * (R + 2)), (19, sy * (R + 58)), (-19, sy * (R + 58))], g(0.8), 6, smooth=False)
    c.restore()
    shape(c, [(CX - 26, CY + R + 36), (CX + 34, CY + R + 36), (CX + 48, CY + 526), (CX - 40, CY + 526)], g(0.55), 8, smooth=False)
    shape(c, [(CX - 62, CY + 476), (CX + 70, CY + 476), (CX + 58, CY + 508), (CX - 50, CY + 508)], g(0.72), 7, smooth=False)
    shape(c, [(CX - 210, CY + 590), (CX - 120, CY + 526), (CX + 128, CY + 526), (CX + 218, CY + 590), (CX + 210, CY + 622), (CX - 202, CY + 622)], g(0.46), 9, smooth=False)


def table(c):
    c.set_source_rgb(*g(0.05)); c.paint()
    gr = cairo.RadialGradient(CX, 760, 60, CX, 820, 900)
    gr.add_color_stop_rgb(0, 0.34, 0.34, 0.34); gr.add_color_stop_rgb(1, 0.03, 0.03, 0.03)
    c.set_source(gr); c.rectangle(0, 0, W, CY + 526); c.fill()
    shape(c, [(-60, CY + 526), (1140, CY + 526), (1300, 2000), (-220, 2000)], g(0.30), 9, smooth=False)
    for k in range(9):
        brush(c, [(-40 + k * 140, CY + 536), (-60 + k * 145, 1800), (-90 + k * 152, 1930)], 6, g(0.12), salt=k)
    c.save(); c.translate(CX, CY + 622); c.scale(1, 0.16); c.arc(0, 0, 300, 0, 7); c.restore(); c.set_source_rgba(0, 0, 0, 0.7); c.fill()


def cracks(c, t, s):
    """The ground breaks open where he points: thin, hard, forked lines with the light coming through."""
    u = (t - STOP) / 0.5
    if u <= 0:
        return
    x0, y0 = tip(STOP + 9)
    r = random.Random(s["name"])
    hot = tuple(min(1, 0.35 + 0.75 * q) for q in s["col"])
    lines = []

    def run(x, y, a, L, w, deep, t0=0.0):
        pts, n = [(x, y, w)], max(3, int(L / 26))
        for k in range(n):
            b = a + r.choice((-1, 1)) * r.uniform(0.25, 0.85)
            q = L / n * r.uniform(0.6, 1.4)
            x += math.cos(b) * q; y += math.sin(b) * q
            if math.hypot(x - CX, y - CY) > R - 12:
                break
            pts.append((x, y, w * (1 - (k + 1) / (n + 0.5))))
            if deep and r.random() < 0.34:
                run(x, y, a + r.choice((-1, 1)) * r.uniform(0.6, 1.1), L * r.uniform(0.25, 0.45), w * 0.55, deep - 1, t0 + (k + 1) / n * (1 - t0))
        lines.append((pts, t0))

    for k in range(8):
        run(x0, y0, k * math.pi / 4 + r.uniform(-0.3, 0.3), r.uniform(150, 340), 13, 2)
    c.set_line_cap(cairo.LINE_CAP_BUTT); c.set_line_join(cairo.LINE_JOIN_MITER)
    for extra, col in ((9, I.INK), (0, hot), (-6, (1, 1, 1))):
        for pts, t0 in lines:
            m = 1 + (len(pts) - 1) * min(1, max(0.0, (u - t0) / max(0.2, 1 - t0)))
            for k in range(1, int(m)):
                w = pts[k - 1][2] + extra
                if w > 0.8:
                    c.move_to(*pts[k - 1][:2]); c.line_to(*pts[k][:2]); c.set_source_rgb(*col); c.set_line_width(w); c.stroke()


def sparks(c, t, s):
    """Dust thrown off the nail while it brakes, chips when it stops."""
    x, y = tip(t)
    for k in range(46):
        r = random.Random(k * 7 + 1)
        t0 = BRAKE + r.random() * 0.8 if k < 26 else STOP
        q = t - t0
        if 0 < q < 0.6:
            a, v = (r.uniform(-0.9, 0.2), r.uniform(300, 800)) if k < 26 else (r.uniform(0, 6.28), r.uniform(200, 900))
            c.arc(x + math.cos(a) * v * q, y + math.sin(a) * v * q + 900 * q * q, r.uniform(2, 7) * (1 - q), 0, 7)
            c.set_source_rgba(*(g(0.95) if k < 26 else tuple(min(1, 0.3 + v2) for v2 in s["col"])), 1 - q / 0.6); c.fill()


def layer(fn, kw, lights=False):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    fn(cairo.Context(s)); s.flush()
    m = np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4).copy()
    return plate.engrave(m, I._boil[0], **kw) if kw is not None else m.astype(np.float32) / 255


def over(a, b):
    return a * (1 - b[:, :, 3:]) + b[:, :, :3]


_L = {}


def frame(s, t, d, i, end=None):
    """One finished picture. t = seconds since the opening began, d = how long the place stays on screen, i = frame number of the video.
    end = (seconds in, length) of the closing scene: the colour is gone, he sinks back, the globe starts to turn again."""
    if end:
        v, L = end
        t, a = 0.0, 640.0 / max(0.5, L - 0.9)
        turn = lambda q: -0.5 * a * max(0.0, v + q - 0.9) ** 2
        up = 1 - ease((v - 0.5) / 0.7)
    else:
        turn, v = spin, t - STOP
        up = 0.0 if v <= 0 else 1 - math.exp(-v * 16) * math.cos(v * 24)
    clock = end[0] + 50 if end else t
    key = (s["name"], int(clock * 15 + 1e-6))
    if _L.get("k") != key:                                    # the drawings are on twos, the globe on ones
        td = key[1] / 15
        I.boil(td)
        if "bg" not in _M:
            sf, c = noir.surface(); table(c); _M["bg"] = plate.engrave(noir.arr(sf), 0, ang=0.30, pitch=15, calm=1.0)
            _M["st"] = layer(stand, dict(ang=0.34, pitch=9.0))
        _L.update(k=key, man=layer(lambda c: watcher(c, s, up, pulse(t, d), 0.0 if end else ease((t - STOP) / 0.1)), dict(ang=0.34, pitch=9.0)))
    on = ease((t - STOP) / 0.3)
    col = np.float32(s["col"][::-1])
    hit = pulse(t, d)
    bg = _M["bg"] * (1 - 0.35 * on)
    if on:
        yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32) * 8
        q = cv2.resize(np.exp(-(((xx - CX) ** 2 + (yy - 900) ** 2) / 620 ** 2)), (W, H))
        bg = bg + (q * on * ((0.10 + 0.55 * _M["bg"].max(2)) * (0.75 + 0.75 * hit)))[:, :, None] * col
    man = _L["man"].copy(); man[:, :, :3] *= 0.50 + 0.50 * max(on, up if end else 0)
    f = over(bg, man)
    x0, y0, w = CX - R - 4, CY - R - 4, 2 * R + 8
    halo = np.zeros((H // 8, W // 8), np.float32); cv2.circle(halo, (CX // 8, CY // 8), R // 8 + 3, 0.8, -1)
    f = f * (1 - cv2.resize(cv2.GaussianBlur(halo, (0, 0), 3), (W, H)))[:, :, None]                 # the ball darkens what is behind it
    ball, al = globe(t, s, turn)
    f[y0:y0 + w, x0:x0 + w] = f[y0:y0 + w, x0:x0 + w] * (1 - al[:, :, None]) + ball * al[:, :, None]
    f = over(f, _M["st"] * np.float32([1 - .4 * on] * 3 + [1]))
    I.boil(int(clock * 15) / 15)
    f = over(f, layer(lambda c: (cracks(c, t, s), sparks(c, t, s)), None))
    if t > BRAKE - 0.5 and not end:
        hd = layer(lambda c: finger(c, t), dict(ang=0.34, pitch=8.0))
        sh = cv2.GaussianBlur(cv2.resize(hd[:, :, 3], (W // 4, H // 4)), (0, 0), 4)
        lift_ = 60 * (1 - ease((t - BRAKE + 0.3) / 0.3)) + 14
        sh = cv2.resize(cv2.warpAffine(sh, np.float32([[1, 0, lift_ / 4], [0, 1, lift_ / 3]]), (W // 4, H // 4)), (W, H))
        f = f * (1 - 0.62 * sh[:, :, None])
        f = over(f, hd)
        if on:                                                # the light from the crack under his hand
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            tx, ty = tip(t)
            q = np.exp(-(((xx - tx) ** 2 + (yy - ty) ** 2) / 250 ** 2)) * on * 0.55
            f = f + (q * (0.25 + hd[:, :, 3] * hd[:, :, :3].max(2)))[:, :, None] * col
    f = noir.u8(np.clip(f, 0, 1))
    # camera
    q = random.Random(i // 2)
    z, dx, dy, ro = 1.02 + 0.03 * ease(t / STOP), 2 * math.sin(t * 2), 2 * math.cos(t * 1.6), 0.0
    if BRAKE < t < STOP:
        a = 9 * (1 - (t - BRAKE) / (STOP - BRAKE)); dx += q.uniform(-a, a); dy += q.uniform(-a, a)
    if t >= STOP:
        e = math.exp(-(t - STOP) * 8); dx += q.uniform(-34, 34) * e; dy += 60 * e * math.cos((t - STOP) * 40); z += 0.05 * e; ro = 0.02 * e
    z += 0.055 * hit if t >= STOP else 0.0
    dy += 7 * hit * math.sin(t * 60)
    tx, ty = tip(STOP + 9)
    dive = max(0.0, (v - d + DIVE) / DIVE) ** 3 if not end else 0.0
    if dive:
        z *= 1 + 13 * dive
    px, py = CX + (tx - CX) * min(1, dive * 12), 1000 + (ty - 1000) * min(1, dive * 12)
    dy += 120 * (1 - min(1, dive * 12))                       # everything sits lower: TikTok covers the top 250 px
    M = cv2.getRotationMatrix2D((px, py), math.degrees(ro), z); M[:, 2] += (dx, dy)
    f = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    f = noir.finish(f, i)
    if t >= STOP and t - STOP < 0.07:
        f = cv2.addWeighted(f, 0.45, np.full_like(f, 235), 0.55, 0)
    if dive > 0.15:                                           # into the light, then black
        k = min(1, (dive - 0.15) / 0.5)
        f = cv2.addWeighted(f, 1 - k, np.uint8(np.clip(np.full((H, W, 3), 255.0) * (0.25 + 0.75 * col), 0, 255)), k, 0)
        if dive > 0.80:
            f = (f * max(0.0, 1 - (dive - 0.80) / 0.16)).astype(np.uint8)
    # words
    a4 = np.dstack([f, np.full((H, W), 255, np.uint8)])
    sf = cairo.ImageSurface.create_for_data(memoryview(bytearray(a4.tobytes())), cairo.FORMAT_ARGB32, W, H, W * 4)
    c = cairo.Context(sf)
    if end:
        pass
    elif t < STOP:
        for k, l in enumerate(ASK):
            K.text(c, l, CX, 345 + 92 * k, min(84, 84 * 780 / K.text_width(c, l, 84, "Anton", False)), (0.99, 0.99, 0.99), "Anton", bold=False, outline=28, ink=(0, 0, 0))
    elif v < d - DIVE + 0.25:
        u = 1 + 0.35 * math.exp(-(t - STOP) * 14)
        c.save(); c.translate(CX, 335); c.scale(u, u)
        K.text(c, s["name"], 0, 30, min(104, 104 * 780 / K.text_width(c, s["name"], 104, "Anton", False)), (0.99, 0.99, 0.99), "Anton", bold=False, outline=34, ink=(0, 0, 0)); c.restore()
        if v > 0.55:
            K.text(c, s["sub"], CX, 442, 58, tuple(0.2 + 0.8 * v for v in s["col"]), "Anton", bold=False, outline=26, ink=(0, 0, 0))
    return noir.arr(sf)[:, :, :3]


# ------------------------------------------------------------------ sound (into the episode's effects track, which makes room for the voice)
def _ticks(o, turn, d, db):
    tick = dread.tape("thunk", 1.7)[:int(0.10 * dread.SR)]
    tick = dread.filt(tick * dread.env(len(tick), 0.001, 0.07), lo=180)
    last = None
    for k in range(int(d * 1000)):
        q = math.floor(turn(k / 1000) / 24)
        if last is not None and q != last:
            dread.add(o, dread.lv(tick, db), k / 1000)
        last = q


def sound_spin(d, ticks=True):
    """The episodes' own cello lament, sinking with the globe like a record being stopped; ticks; the nail; then nothing for a tenth of a second."""
    from .score import bow, small_speaker
    SR, F, add, lv, tape, room = dread.SR, dread.filt, dread.add, dread.lv, dread.tape, dread.room
    o = np.zeros((int(d * SR), 2), np.float32)
    n = int((STOP + 1.5) * SR)
    c = np.zeros((n, 2), np.float32)
    add(c, bow(36, STOP + 1.4, 1, 0.10, 0.3) * 0.9, 0); add(c, bow(43, STOP + 1.4, 2, 0.4, 0.3) * 0.4, 0)
    for k, (a, t0, q) in enumerate(((51, 0.0, 1.0), (50, 0.80, 1.0), (48, 1.60, 1.9))):
        add(c, room(bow(a, q + 0.35, 200 + k, 0.10, 0.30, 18), 0.40, tail=0.8) * 0.85, t0)
        if k:
            add(c, room(bow(a + 1, q + 0.2, 300 + k, 0.2, 0.3, 26), 0.45, tail=0.8) * 0.14 * k, t0 + 0.05)
    c = np.stack([small_speaker(c[:, k]) for k in (0, 1)], 1)
    i = np.arange(int(STOP * SR)) / SR
    pos = np.cumsum(np.where(i < BRAKE, 1.0, 1 - 0.72 * np.clip((i - BRAKE) / (STOP - BRAKE), 0, 1) ** 1.3))
    c = np.stack([np.interp(pos, np.arange(len(c)), c[:, k]) for k in (0, 1)], 1).astype(np.float32)
    add(o, lv(c, -19), 0)
    if ticks:
        _ticks(o, spin, STOP, -25)
    w = STOP - BRAKE
    sc = F(dread.fit(tape("nails", 0.8), w), lo=300, hi=6500); kn = F(dread.fit(tape("knife_b", 0.45), w), lo=200, hi=5000)
    z = min(len(sc), len(kn)); sc = sc[:z] / np.abs(sc).max() + 0.8 * kn[:z] / np.abs(kn).max()
    add(o, lv(sc * dread.env(z, 0.02, 0.03), -24), BRAKE)
    o[int((STOP - 0.10) * SR):] = 0
    return o


def sound_land(d):
    """Every cello at once, as low as they go. d = how long the place stays; the second stroke is the dive."""
    from .score import bend, bow, small_speaker
    SR, add, lv, tape, room = dread.SR, dread.add, dread.lv, dread.tape, dread.room
    e = d + 1.6
    o = np.zeros((int((e + 0.5) * SR), 2), np.float32)
    x = np.zeros((int((e + 1) * SR), 2), np.float32)
    for at, notes, v0 in ((0.0, ((24, 1.0), (36, 1.0), (35, 0.7), (42, 0.55), (48, 0.35)), 1.0), (d - DIVE, ((23, 1.0), (35, 1.0), (34, 0.7), (41, 0.6), (47, 0.4)), 0.8)):
        for k, (a, v) in enumerate(notes):
            add(x, bow(a, d if at == 0 else e - at, 400 + k + int(at * 10), 0.012, 1.1, 16) * v * v0, at)
        for sp, v in ((0.75, 1.0), (0.375, 0.9), (0.795, 0.6)):  # the bow biting the string
            h = bend(dread.raw("cello_hit"), sp, 8, 7)[:int(2.4 * SR)]
            add(x, h / np.abs(h).max() * dread.env(len(h), 0.002, 1.2) * 1.5 * v * v0, at)
    x = np.stack([small_speaker(x[:, k]) for k in (0, 1)], 1)
    x = np.tanh(1.6 * x / np.abs(x).max())
    x = room(x.mean(1), 0.32, size=0.9, tail=0.5) * 0.6 + np.pad(x, ((0, int(0.5 * SR)), (0, 0))) * 0.6
    q = np.arange(len(x)) / SR                                # it crashes, then gets out of his way while he says the place and the year
    room_for_him = np.where(q < d - DIVE, 0.10 + 0.90 * np.exp(-np.maximum(0, q - 0.25) / 0.22), 0.9)
    x = x * np.convolve(np.pad(room_for_him, 400, mode="edge"), np.ones(801) / 801, "valid")[:, None].astype(np.float32)
    add(o, lv(x, -6), 0)
    boom = np.zeros(int(2.2 * SR), np.float32)
    for nm, q, k in (("slam", 0.6, 1.0), ("low_blast", 0.85, 1.0), ("cine_slam", 0.8, 0.8)):
        y = tape(nm, q)[:len(boom)]; boom[:len(y)] += y * k
    tb = np.arange(len(boom)) / SR
    add(o, lv(room(np.tanh(boom * 1.4) * np.exp(-tb / 0.28), 0.3, size=0.85, tail=1.0), -7), 0)
    add(o, lv(room(tape("gong", 0.8)[:int(3.4 * SR)], 0.3, tail=0.2), -22), 0)
    f = int(1.2 * SR)
    o[-f:] *= np.linspace(1, 0, f)[:, None]
    return o


def sound_end(d):
    o = np.zeros((int(d * dread.SR), 2), np.float32)
    a = 640.0 / max(0.5, d - 0.9)
    _ticks(o, lambda q: -0.5 * a * max(0.0, q - 0.9) ** 2, d, -23)
    return o


# ------------------------------------------------------------------ into an episode
def opening(name, place, year, lat, lon, col, say, pause=0.72):
    """Two beats: the whispered question while it spins; the place and the year, in the narrator's normal voice.
    Recordings: 00_0.ogg = the whisper (`murmur`; copy voice/globe/whisper/a.ogg), 01_*.ogg = place, country, year. say = how the narrator pronounces it."""
    s = dict(name=name, sub=f"{place.upper()}, {year}", lat=lat, lon=lon, col=col)
    return [dict(line="Where did you die in your past life?", nocap=True, raw=lambda t, d, i: frame(s, t, 99.0, i), sound=sound_spin, ends_at=STOP, music_from=True),
            dict(line=f"{name.title()}, {place}. {year}.", say=say, nocap=True, raw=lambda t, d, i: frame(s, STOP + t, d, i), sound=sound_land, wait=0.50, gap=[0.10, 0.22], pause=pause)]


def ending(name, lat, lon, col, line, say, over):
    s = dict(name=name, sub="", lat=lat, lon=lon, col=col)
    return dict(line=line, say=say, raw=lambda t, d, i: frame(s, 0.0, 99.0, i, end=(t, d)), sound=sound_end, over=over, min_dur=3.4)


def murmur(src, out):
    """A recorded line -> the same man really whispering it: no vocal cords at all, only breath."""
    import librosa
    import soundfile as sf
    y, sr = librosa.load(src, sr=None)
    sf.write(out, dread.air(librosa.effects.trim(y, top_db=40)[0], sr, -8, 3) * 0.8, 24000)


if __name__ == "__main__":
    s = dict(name="GOIÂNIA", sub="BRAZIL, 1987", lat=-16.68, lon=-49.26, col=I.BLUE)
    world()
    fs = [frame(s, float(t), 3.6, int(float(t) * FPS)) if t[0] != "e" else frame(s, 0.0, 99.0, 1, end=(float(t[1:]), 3.6)) for t in sys.argv[3:]]
    cv2.imwrite(sys.argv[2], cv2.resize(np.hstack(fs), None, fx=0.45, fy=0.45, interpolation=cv2.INTER_AREA))
