"""Ways out of a scene. Rule: never the same one twice in an episode, and it should come from the story.

    out="eye"     fall into the pupil                       out="doors"   elevator doors shut and open on the next place
    out="dark"    the lights die; only eyes= stay lit       out="lid"     a riveted lead lid drops over the picture
    out="ink"     black ooze closes in                      out="bury"    earth piles up over the lens
    out="burn"    the film burns through to the next scene  out="drop"    the whole floor falls away, the next one arrives
    out="bloom"   the glow at at=(x, y) swallows everything
    out="bars"    an iron gate drops in front of the lens   out="shut"    a plank door slams shut on us, and opens on the next place
"""
import math
import random

import cairocffi as cairo
import cv2
import numpy as np

from . import ink as I, plate
from .ink import brush, g, shape

W, H = 1080, 1920
OUT = dict(eye=0.55, dark=0.62, ink=0.42, burn=0.75, bloom=0.55, doors=0.40, lid=0.40, bury=0.80, drop=0.62, bars=0.34, shut=0.40)
IN = dict(eye=0.40, dark=0.55, ink=0.45, burn=0.0, bloom=0.60, doors=0.50, lid=0.0, bury=0.55, drop=0.30, bars=0.42, shut=0.45)
_C = {}
TINT = [(255, 215, 120), (225, 165, 45)]                  # BGR: ember edge, bloom; noir.py sets them to the episode's colour


def tint(col):
    r, g_, b = (min(1.0, v) for v in col)
    TINT[0] = tuple(int(255 * (0.35 + 0.65 * v)) for v in (b, g_, r))
    TINT[1] = tuple(int(225 * v + 12) for v in (b, g_, r))


def check(beats):
    used = [b["out"] for b in beats if b.get("out")]
    twice = {o for o in used if used.count(o) > 1}
    if twice:
        raise ValueError(f"scene changes used more than once: {sorted(twice)}")


def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def keep(name, fn):
    if name not in _C:
        _C[name] = fn()
    return _C[name]


def field(seed, cx, cy, fine=0.2):
    """Smooth noise 0..1."""
    def make():
        r = np.random.default_rng(seed)
        f = sum(k * cv2.resize(r.normal(0, 1, (H // (cy // q) + 2, W // (cx // q) + 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
                for k, q in ((1.0, 1), (0.45, 3), (fine, 9)))
        return (f - f.min()) / (f.max() - f.min())
    return keep(("f", seed), make)


def drawn(fn, pitch=15.0, ang=0.12, calm=1.0):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    c.set_source_rgb(0.02, 0.02, 0.025); c.paint()
    fn(c)
    s.flush()
    a = np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4)[:, :, :3].copy()
    return (np.clip(plate.engrave(a, 0, pitch=pitch, ang=ang, calm=calm), 0, 1) * 255).astype(np.uint8)


def mul(img, k):
    return cv2.convertScaleAbs(img, alpha=max(0.0, float(k)))


# ------------------------------------------------------------------ eye
def eye(img, p, u):
    z, q = math.exp(3.9 * u ** 1.9), ease(u * 1.5)
    M = np.float32([[z, 0, p[0] * (1 - q) + W / 2 * q - z * p[0]], [0, z, p[1] * (1 - q) + 860 * q - z * p[1]]])
    return mul(cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REPLICATE), 1 - ease((u - 0.72) / 0.26))


def arrive(img, v):
    z = 1 + 0.45 * (1 - ease(v)) ** 2
    M = np.float32([[z, 0, W / 2 * (1 - z)], [0, z, 820 * (1 - z)]])
    return mul(cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REPLICATE), ease(v * 1.3))


# ------------------------------------------------------------------ dark: the lights die, the eyes don't
def stare(img, pts):
    for x, y in pts:
        cv2.circle(img, (int(x), int(y)), 7, (250, 250, 250), -1, cv2.LINE_AA)
    return img


# ------------------------------------------------------------------ ink
def ink(img, u):
    def make():
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        edge = np.minimum(np.minimum(xx, W - 1 - xx) / (W / 2), np.minimum(yy * 1.3, H - 1 - yy) / (H / 2))
        f = edge * 0.75 + 0.75 * field(5, 160, 380)
        return (f - f.min()) / (f.max() - f.min())
    f, th = keep("ink", make), -0.04 + 1.08 * u
    a = np.clip((f - th) / 0.012, 0, 1)
    rim = np.clip(1 - np.abs(f - th - 0.012) / 0.007, 0, 1) * 150 * (0.05 < u < 0.97)
    return np.clip(img * a[:, :, None] + rim[:, :, None], 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ burn
def burn(img, nxt, u):
    """A hole opens in the film and eats outwards. Its edge is char, then ember-bright in the episode's blue."""
    def make():
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.minimum(np.hypot((xx - 640) / 900, (yy - 760) / 1150), np.hypot((xx - 250) / 900, (yy - 1330) / 1150) + 0.22)
        f = r + 0.42 * (field(9, 150, 150) - 0.5)
        return f - f.min()
    f = keep("burn", make)
    th = -0.06 + 1.36 * u ** 1.25 * (0.72 + 0.28 * u)
    hole = np.clip((th - f) / 0.010, 0, 1)[:, :, None]
    char = np.clip(1 - (f - th) / 0.10, 0, 1)[:, :, None]
    glow = (np.clip(1 - np.abs(f - th - 0.008) / 0.012, 0, 1) + 0.45 * np.clip(1 - np.abs(f - th - 0.01) / 0.05, 0, 1))[:, :, None]
    out = img * (1 - 0.92 * char) * (1 - hole) + nxt * hole + glow * np.float32(TINT[0])
    return np.clip(out, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ bloom
def bloom(img, p, u):
    """Light grows out of one point until there is only light. It swells, it never flashes."""
    yy, xx = keep("grid", lambda: np.mgrid[0:H // 4, 0:W // 4].astype(np.float32) * 4)
    d = np.hypot(xx - p[0], yy - p[1])
    q = np.clip(1.30 * u ** 1.5 - d / (300 + 2100 * u) * (1 - 0.75 * ease(u)), 0, 1) ** 1.2
    q = cv2.resize(q, (W, H))[:, :, None]
    return np.clip(img * (1 - q) + q * np.float32(TINT[1]), 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ doors
def _doors(c):
    for s in (-1, 1):
        x0 = 0 if s < 0 else 540
        shape(c, [(x0, -20), (x0 + 540, -20), (x0 + 540, H + 20), (x0, H + 20)], g(0.42 if s < 0 else 0.34), 10, smooth=False)
        shape(c, [(x0 + 70, 130), (x0 + 470, 130), (x0 + 470, 1790), (x0 + 70, 1790)], g(0.33 if s < 0 else 0.26), 8, smooth=False)
        for k in range(5):
            x = x0 + 120 + k * 75
            brush(c, [(x, 200), (x + 5, 960), (x - 3, 1720)], 6, g(0.12), salt=k)
        e = 540 + s * 9
        shape(c, [(e - 8, -20), (e + 8, -20), (e + 8, H + 20), (e - 8, H + 20)], g(0.85 if s < 0 else 0.6), 0, smooth=False)
        for y in (60, 1860):
            for k in range(4):
                c.arc(x0 + 100 + k * 115, y, 11, 0, 7); c.set_source_rgb(*g(0.75)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(4); c.stroke()


def doors(img, shut, t=0.0):
    """shut 0..1"""
    d = keep("doors", lambda: drawn(_doors))
    out = img.copy()
    n = int(round(540 * max(0.0, min(1.0, shut))))
    if n > 0:
        out[:, :n] = d[:, 540 - n:540]
        out[:, W - n:] = d[:, 540:540 + n]
        for a in range(0, 50, 5):                             # their shadow on the scene behind
            for x in (n + a, W - n - a - 5):
                if n < 540 and 0 <= x < W - 5:
                    out[:, x:x + 5] = mul(out[:, x:x + 5], 0.35 + a / 77)
    return out


# ------------------------------------------------------------------ lid
def _lid(c):
    shape(c, [(-20, -20), (W + 20, -20), (W + 20, H + 20), (-20, H + 20)], g(0.36), 0, smooth=False)
    shape(c, [(110, 110), (970, 110), (970, 1810), (110, 1810)], g(0.27), 10, smooth=False)
    r = random.Random(4)
    for _ in range(26):
        x, y, a = r.uniform(0, W), r.uniform(0, H), r.uniform(-0.6, 0.6)
        L = r.uniform(60, 260)
        brush(c, [(x, y), (x + L / 2, y + L / 2 * a + 6), (x + L, y + L * a)], r.uniform(3, 7), g(r.choice((0.08, 0.6))))
    for k in range(9):
        for x, y in ((56, 60 + k * 225), (W - 56, 60 + k * 225), (56 + k * 121, 56), (56 + k * 121, H - 56)):
            c.arc(x, y, 20, 0, 7); c.set_source_rgb(*g(0.7)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(6); c.stroke()
    shape(c, [(-20, H - 26), (W + 20, H - 26), (W + 20, H + 20), (-20, H + 20)], g(0.85), 0, smooth=False)


def lid(img, u):
    d, n = keep("lid", lambda: drawn(_lid)), int(H * min(1.0, (u / 0.86) ** 2.4))
    out = mul(img, 1 - 0.55 * u)
    if n > 0:
        out[:n] = d[H - n:]
        m = min(120, H - n)
        if m > 0:
            out[n:n + m] = (out[n:n + m] * np.linspace(0.1, 1, m, dtype=np.float32)[:, None, None]).astype(np.uint8)
    return mul(out, 1 - ease((u - 0.90) / 0.10))


# ------------------------------------------------------------------ bury
def _earth(c):
    r = random.Random(7)
    c.set_source_rgb(*g(0.10)); c.paint()
    for k in range(620):
        x, y, q = r.uniform(-20, W + 20), r.uniform(-20, H + 20), r.uniform(10, 62) * r.uniform(0.5, 1)
        pts = [(x + math.cos(a) * q * r.uniform(0.7, 1.15), y + math.sin(a) * q * r.uniform(0.6, 1.0)) for a in (0, 1.1, 2.2, 3.3, 4.4, 5.4)]
        shape(c, pts, g(r.uniform(0.07, 0.36)), 5, smooth=k % 3 > 0, salt=k)


def bury(img, u, out_way=True):
    """u 0..1 how deep under we are."""
    d = keep("earth", lambda: drawn(_earth))
    n = keep("ridge", lambda: (field(31, 230, 230, 0.35)[300] * 300 + 60 * field(32, 60, 60)[900]))
    x = np.arange(W, dtype=np.float32)
    top = H + 60 - (H + 480) * (u ** 1.35) + n + 130 * np.sin((x / W - 0.1) * 3.1) * (1 - u)
    yy = keep("yy", lambda: np.mgrid[0:H, 0:W][0].astype(np.float32))
    a = np.clip((yy - top[None, :]) / 3, 0, 1)[:, :, None]
    sh = np.clip(1 - (top[None, :] - yy) / 150, 0, 1)[:, :, None] * (1 - a)
    out = img * (1 - a) * (1 - 0.7 * sh) + np.roll(d, 0 if out_way else int(500 * (1 - u)), 0) * a
    out = np.clip(out, 0, 255).astype(np.uint8)
    if out_way and u < 0.97:                                  # clods still falling
        r = random.Random(3)
        for k in range(46):
            t0, sp, q = r.uniform(-0.25, 0.8), r.uniform(1.6, 2.6), r.uniform(12, 46)
            y, cx = -80 + (u - t0) * sp * H, r.uniform(0, W)
            if u > t0 and y < float(top[int(min(W - 1, cx))]) + 30:
                w = r.uniform(0, 6) + u * r.uniform(-6, 6)
                pts = np.int32([[cx + math.cos(w + a2) * q * f, y + math.sin(w + a2) * q * f] for a2, f in ((0, 1), (1.1, .8), (2.2, 1.1), (3.3, .75), (4.4, 1), (5.4, .85))])
                v = r.randrange(26, 92)
                cv2.fillPoly(out, [pts], (v, v, v), cv2.LINE_AA); cv2.polylines(out, [pts], True, (8, 8, 8), 5, cv2.LINE_AA)
    return out


# ------------------------------------------------------------------ drop
def _slab(c):
    c.set_source_rgb(*g(0.05)); c.paint()
    shape(c, [(-20, 40), (W + 20, 40), (W + 20, 320), (-20, 320)], g(0.24), 8, smooth=False)
    for x in range(-60, W + 60, 170):
        shape(c, [(x, 90), (x + 34, 90), (x + 74, 270), (x + 40, 270)], g(0.5), 6, smooth=False)
    for y in (32, 328):
        shape(c, [(-20, y - 9), (W + 20, y - 9), (W + 20, y + 9), (-20, y + 9)], g(0.9), 0, smooth=False)


def drop(img, nxt, u):
    """We are still in the elevator: this floor shoots up, the concrete goes by, the next one arrives."""
    slab = keep("slab", lambda: drawn(_slab)[:360])
    e = u ** 2.6 / (u ** 2.6 + (1 - u) ** 2.0 + 1e-9)
    y = int(e * (H + 360))
    strip = np.vstack([img, slab, nxt])[y:y + H]
    v = abs((min(1, u + .02)) ** 2.6 / (min(1, u + .02) ** 2.6 + (1 - min(1, u + .02)) ** 2 + 1e-9) - e) / .02
    k = int(min(170, 62 * v)) | 1
    return cv2.blur(strip, (1, k)) if k > 3 else strip.copy()


# ------------------------------------------------------------------
def _gate(c):
    for k in range(8):
        x = 60 + k * 137
        shape(c, [(x - 24, -20), (x + 24, -20), (x + 24, H - 60), (x, H + 10), (x - 24, H - 60)], g(0.40), 9, smooth=False, salt=k)
        brush(c, [(x - 9, 20), (x - 8, 900), (x - 9, 1800)], 8, g(0.9), salt=k, taper=0.05)
    for y in (260, 960, 1660):
        shape(c, [(-20, y - 30), (W + 20, y - 30), (W + 20, y + 30), (-20, y + 30)], g(0.30), 10, smooth=False)
        for k in range(8):
            c.arc(60 + k * 137, y, 13, 0, 7); c.set_source_rgb(*g(0.8)); c.fill()


def gate(img, u):
    """u 0..1 how far it is down."""
    if "gate" not in _C:
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); _gate(cairo.Context(s)); s.flush()
        _C["gate"] = plate.engrave(np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4), 0, ang=0.12, pitch=11.0)
    n = int(round(H * max(0.0, min(1.0, u))))
    if n <= 0:
        return img
    p = _C["gate"][H - n:]; p = p.astype(np.float32) * (1.0 if p.dtype != np.uint8 else 1 / 255)
    out = img.copy(); a = p[:, :, 3:4]
    out[:n] = np.clip(img[:n] * (1 - a) * 0.75 + p[:, :, :3] * 255, 0, 255).astype(np.uint8)
    return out


def _planks(c):
    for k in range(6):
        x = k * 180
        shape(c, [(x, -20), (x + 180, -20), (x + 180, H + 20), (x, H + 20)], g(0.22 + 0.05 * (k % 2)), 10, smooth=False, salt=k)
        for q in range(5):
            brush(c, [(x + 24 + q * 32, -10), (x + 30 + q * 30, 900), (x + 22 + q * 33, H)], 5, g(0.10), salt=k * 7 + q)
    for y in (330, 1500):
        shape(c, [(-20, y - 60), (W + 20, y - 60), (W + 20, y + 60), (-20, y + 60)], g(0.38), 11, smooth=False)
        for k in range(12):
            c.arc(45 + k * 90, y, 12, 0, 7); c.set_source_rgb(*g(0.05)); c.fill()
    c.arc(960, 960, 44, 0, 7); c.set_source_rgb(*g(0.8)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(9); c.stroke()


def slam(img, u):
    """A door swinging shut from the left."""
    d = keep("planks", lambda: drawn(_planks))
    n = int(round(W * max(0.0, min(1.0, u))))
    if n < 2:
        return img
    out = img.copy()
    out[:, :n] = mul(cv2.resize(d, (n, H), interpolation=cv2.INTER_AREA), 0.45 + 0.55 * u)
    for x in range(n, min(W, n + 90), 6):
        out[:, x:x + 6] = mul(out[:, x:x + 6], 0.3 + 0.7 * (x - n) / 90)
    return out


def through(img, b, prev, t, d, M, eyes, nxt, before=None):
    """Apply the way out of this scene, or the way in from the last one."""
    at = lambda q: tuple(M @ np.float64([q[0], q[1], 1]))
    o = b.get("out")
    if o and d - t < OUT[o]:
        u = max(0.0, min(1.0, 1 - (d - t) / OUT[o]))
        if o == "eye":
            return eye(img, at(eyes[b.get("eye", -1)] if eyes else (540, 800)), u)
        if o == "dark":
            k = 1.0 if u < 0.12 else 0.25 if u < 0.24 else 0.85 if u < 0.40 else 0.0
            p = [at(q) for q in b.get("eyes", ())]
            return stare(mul(img, k), p) if k < 0.5 else img
        if o == "ink":
            return ink(img, u)
        if o == "burn":
            return burn(img, nxt(), u)
        if o == "bloom":
            return bloom(img, at(b.get("at", (540, 900))), u)
        if o == "doors":
            return doors(img, (u / 0.9) ** 2)
        if o == "lid":
            return lid(img, u)
        if o == "bury":
            return bury(img, u)
        if o == "drop":
            return drop(img, nxt(), u)
        if o == "bars":
            return gate(img, (u / 0.75) ** 2)
        if o == "shut":
            return slam(img, (u / 0.75) ** 2.4)
    o = prev and prev.get("out")
    if o and t < IN[o]:
        v = t / IN[o]
        if o == "eye":
            return arrive(img, v)
        if o == "dark":                                       # the eyes are still there. then the lights come back
            k = 0.0 if v < 0.40 else 0.5 if v < 0.52 else 0.10 if v < 0.70 else 1.0
            return stare(mul(img, k), [tuple(before @ np.float64([q[0], q[1], 1])) for q in prev.get("eyes", ())] if v < 0.40 and before is not None else ())
        if o == "ink":
            return ink(img, 1 - v)
        if o == "bloom":
            q = 1 - ease(v)
            return np.clip(img * (1 - q) + q * np.float32(TINT[1]), 0, 255).astype(np.uint8)
        if o == "doors":
            s = 1.0 if v < 0.22 else 1 - ease((v - 0.22) / 0.78)
            j = int(9 * math.sin(v * 90) * max(0, 1 - v / 0.22))
            return np.roll(doors(img, s), j, 0)
        if o == "bury":
            return bury(img, 1 - ease(v), False)
        if o == "bars":
            return gate(img, 1 - ease((v - 0.15) / 0.85))
        if o == "shut":
            return slam(img, 1 - ease((v - 0.12) / 0.88))
        if o == "drop":
            j = int(46 * math.exp(-v * 4) * math.sin(v * 13))
            return cv2.warpAffine(img, np.float32([[1, 0, 0], [0, 1, j]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    return img
