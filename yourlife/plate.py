"""Turns a flat ink drawing into an engraved, scratched-out-of-black plate.

Ideas learned from Lemo-Opuscar (github.com/lemomo-ai/lemo-opuscar: Copperplate Engraving, Scratch Film) and claude-drawing-skill
(github.com/cloveric/claude-drawing-skill: linocut, ballpoint); this code is our own:
  tone is made of lines, never of flat fills; every line swells and tapers and bends around the form it sits on; one light direction;
  colour is a transparent dye and a glow; the hand trembles between drawings.
"""
import cv2
import numpy as np

_N = {}


def noise(h, w, cell, seed):
    k = (h, w, cell, seed)
    if k not in _N:
        r = np.random.default_rng(seed)
        n = cv2.resize(r.normal(0, 1, (h // cell + 3, w // cell + 3)).astype(np.float32), (w + 2 * cell, h + 2 * cell), interpolation=cv2.INTER_CUBIC)
        _N[k] = n[cell:cell + h, cell:cell + w]
    return _N[k]


def _grid(h, w):
    if ("g", h, w) not in _N:
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        _N[("g", h, w)] = (x, y)
    return _N[("g", h, w)]


def lines(phase, duty, soft):
    """Light lines whose width follows duty (0 = black, 1 = solid light)."""
    tri = 1 - np.abs(phase - np.floor(phase) - 0.5) * 2          # 0 at the edge of a period, 1 in the middle
    return np.clip((tri - (1 - duty)) / soft + 0.5, 0, 1)


def engrave(img, boil=0, pitch=9.0, ang=0.32, relief=1.0, keep=0.16, gain=1.0, calm=0.0):
    """img: uint8 BGR (or premultiplied BGRA) -> float32 0..1 of the same shape. keep = how much flat tone stays under the lines.
    calm 0..1: for surroundings: one family of wide quiet lines over soft tone, so the people stand out."""
    h, w = img.shape[:2]
    f = img[:, :, :3].astype(np.float32) / 255
    v = f.max(2)
    x, y = _grid(h, w)
    # form: every area between ink lines is treated as a pillow
    half = cv2.resize(v, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    ink = (half > 0.055).astype(np.uint8)
    dist = np.minimum(cv2.distanceTransform(ink, cv2.DIST_L2, 3), 1000.0) * 2
    R = 78.0
    q = np.clip(dist / R, 0, 1)
    dome = cv2.GaussianBlur(np.sqrt(np.clip(1 - (1 - q) ** 2, 0, 1)), (0, 0), 5)
    gx, gy = cv2.Sobel(dome, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(dome, cv2.CV_32F, 0, 1, ksize=3)
    lam = cv2.GaussianBlur(np.clip((gx * 0.75 + gy * 0.65) * 3.2, -1, 1), (0, 0), 4)            # light from the upper left
    dome, lam = cv2.resize(dome, (w, h)), cv2.resize(lam, (w, h))
    tone = cv2.GaussianBlur(v, (0, 0), 1.6)
    tone = tone * (1 + 0.55 * relief * lam) - 0.05 * relief * (1 - dome)
    tone = np.clip(tone * gain, 0, 1)
    wob = noise(h, w, 90, 5) * 3.2 + noise(h, w, 26, 40 + boil % 3) * 0.75 * (1 - 0.7 * calm)       # long drift + the tremble of the hand
    tone = np.clip(tone + noise(h, w, 34, 60 + boil % 3) * 0.045 * (1 - calm) * np.clip(tone * 4, 0, 1), 0, 1)
    ca, sa = np.cos(ang), np.sin(ang)
    p1 = (x * sa + y * ca + dome * 34 * relief + wob) / pitch
    p2 = (x * np.sin(ang + 1.05) + y * np.cos(ang + 1.05) - dome * 26 * relief + wob) / (pitch * 1.08)
    duty = np.interp(tone, [0, 0.035, 0.12, 0.35, 0.62, 0.86, 1], [0, 0.02, 0.22, 0.50, 0.75, 0.97, 1.16]).astype(np.float32)
    a = lines(p1, duty, 0.26)
    cross = np.interp(tone, [0, 0.10, 0.26, 0.48, 0.60], [0.55, 0.62, 0.74, 0.95, 1.2]).astype(np.float32)      # a second family cuts the half-tones
    if calm < 0.5:
        a = a * lines(p2, cross, 0.30)
    fine = np.clip(1.15 - cv2.GaussianBlur(dome, (0, 0), 7) * 1.9, 0, 1) * np.clip((tone - 0.12) * 5, 0, 1)      # eyes, lips, small faces: keep them readable
    a = a * (1 - 0.72 * fine) + np.clip(tone * 1.25, 0, 1) * 0.72 * fine
    keepink = np.clip((v - 0.02) / 0.10, 0, 1)                                   # drawn ink lines stay crisp black
    a = a * keepink
    lev = np.clip(0.30 + 0.95 * np.sqrt(np.clip(tone, 0, 1)), 0, 1)              # the light lines are dimmer in the dark
    if calm:                                                                     # quiet lines: light and dark strokes closer together
        soft = np.clip(tone * 1.05, 0, 1)
        lineart = a * lev
        val = soft * (1 - 0.34 * calm) * keepink + lineart * 0.34 * calm * np.clip(tone * 6, 0, 1)
    else:
        val = a * lev * (1 - keep) + tone * keep
    hue = f / np.maximum(v, 1e-3)[:, :, None]
    sat = (1 - hue.min(2))[:, :, None]
    out = val[:, :, None] * hue
    dye = f * sat                                                               # coloured light also sits softly under the lines
    out = np.maximum(out, dye * 0.42) + dye * 0.10
    if img.shape[2] == 4:
        out = np.dstack([out, img[:, :, 3].astype(np.float32) / 255])
    return out
