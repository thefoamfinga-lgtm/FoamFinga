"""Thumbnails for case file 1: python -m yourlife.long.thumb_butcher DIR"""
import math, random, sys
from pathlib import Path

import cairocffi as cairo
import cv2
import numpy as np

from .. import wide as WD, noir as N, ink as I, places as PL, stock as S
from ..ink import brush, g, light, person, shape
from ..wide import RED, text
from . import sets as Z
from .butcher_rest import C


OPN, BROW = 0.72, -0.9


def red_rays(c, cx=1360, cy=520):
    PL.grad(c, 0, 0, 0, 1080, 0.0, 0.0); p = cairo.RadialGradient(cx, cy, 120, cx, cy, 1150); p.add_color_stop_rgb(0, 1.0, 0.14, 0.08); p.add_color_stop_rgb(0.5, 0.72, 0.03, 0.02); p.add_color_stop_rgb(1, 0.06, 0, 0); c.set_source(p); c.paint()


def face(m, u, look=(0, 0), x=1385, y=1150, s=2.75, who="man", tilt=-0.05):
    def f(c, t, d):
        person(c, dict(C[who], tone=0.97, top=0.10, hair_v=0.50, jaw=1.22, cheek=1.12, bags=1.0, brow=17, age=1.0), x, y, s, legs=False, look=look, tilt=tilt, **{**S.mood(m, u), "opn": OPN, "brow": BROW})
    return f


def half(img, x0=1385, k=0.16):
    """one side of the face goes dark"""
    r = np.clip((np.arange(WD.W) - x0) / 130, 0, 1)[None, :, None]; yy, xx = np.mgrid[0:WD.H, 0:WD.W]; e = np.clip(1.25 - np.hypot((xx - x0) / 470, (yy - 500) / 640), 0, 1)[..., None]; e = np.clip(e * 4, 0, 1); return (img[:, :, :3] * (1 - (1 - k) * r * e)).astype(np.uint8)


def finish(img, paint, out):
    b = np.dstack([img, np.full(img.shape[:2], 255, np.uint8)]); s = cairo.ImageSurface.create_for_data(memoryview(bytearray(b.tobytes())), cairo.FORMAT_ARGB32, WD.W, WD.H, WD.W * 4); c = cairo.Context(s); paint(c); a = N.arr(s)[:, :, :3]; cv2.imwrite(str(out), cv2.resize(a, (1280, 720), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 93])


def big(c, s, x, y, size, col=(1, 1, 1)):
    text(c, s, x, y, size, col, "Anton", "left", outline=34)


def block(c, s, x, y, size):
    from .. import kit as K
    w = K.text_width(c, s, size, "Anton", False); c.save(); c.translate(x, y); c.rotate(-0.03); c.set_source_rgb(0, 0, 0); c.rectangle(-30, -size * 0.98, w + 84, size * 1.24); c.fill(); c.set_source_rgb(1, 0.86, 0.05); c.rectangle(-42, -size * 1.02, w + 84, size * 1.24); c.fill(); text(c, s, 0, 0, size, (0.03, 0.03, 0.03), "Anton"); c.restore()


def tag(c, s, x, y, size, back=(1, 1, 1), col=(0.03, 0.03, 0.03), r=0.03):
    """words on a card, x = the middle"""
    from .. import kit as K
    w = K.text_width(c, s, size, "Anton", False); c.save(); c.translate(x, y); c.rotate(r)
    for q, v in ((16, (0, 0, 0)), (0, back)):
        c.set_source_rgb(*v); c.rectangle(-w / 2 - 36 - q, -size * 0.98 - q, w + 72 + 2 * q, size * 1.20 + 2 * q); c.fill()
    text(c, s, 0, 0, size, col, "Anton", "center"); c.restore()


def arrow(c, p0, p1, p2, w=46, head=120, col=(1, 0.86, 0.05)):
    """a fat bent arrow from p0 to p2"""
    a = math.atan2(p2[1] - p1[1], p2[0] - p1[0]); e = (p2[0] - head * 0.8 * math.cos(a), p2[1] - head * 0.8 * math.sin(a))
    for q, v in ((20, (0, 0, 0)), (0, col)):
        c.set_source_rgb(*v); c.set_line_join(1); c.set_line_cap(1 if q else 0); c.move_to(*p0); c.curve_to(*[z + (k - z) * 0.667 for z, k in zip(p0, p1)], *[z + (k - z) * 0.667 for z, k in zip(e, p1)], *e); c.set_line_width(w + 2 * q); c.stroke()
        c.move_to(*p2); [c.line_to(p2[0] + head * 1.15 * math.cos(a + m * 2.56), p2[1] + head * 1.15 * math.sin(a + m * 2.56)) for m in (1, -1)]; c.close_path(); c.fill_preserve(); c.set_line_width(2 * q + 0.1); c.stroke()


YEL = (1, 0.86, 0.05)


def main(d):
    d.mkdir(parents=True, exist_ok=True); X0 = 1520
    img = N.shoot(N.draw(dict(scene=face("happy", 0.95, x=X0, y=1090, s=2.55), bg=lambda c: red_rays(c, X0 - 20, 480), pool=(X0, 460, 1500, 1.9), shadow=(70, -20, 1.04)), 1.0, 3.0), (1.0, 0, 0, 0)); img = half(img, X0)
    def pa(c):
        tag(c, "SERIAL KILLER", 536, 290, 182, YEL, r=-0.025); big(c, "12 DEAD", 66, 662, 300); tag(c, "NEVER CAUGHT", 478, 935, 158, (0.03, 0.03, 0.03), (1, 1, 1), -0.02)
        arrow(c, (1085, 190), (1290, 170), (1330, 405), col=(1, 1, 1)); tag(c, "THE MAD BUTCHER", 1440, 975, 112, r=0.02)
    finish(img, pa, d / "thumb_a.jpg")
    def pb(c):
        tag(c, "SERIAL KILLER?", 540, 280, 172, YEL, r=-0.025); big(c, "THEY LET", 66, 625, 262); big(c, "HIM GO", 66, 950, 322)
        arrow(c, (1085, 185), (1290, 170), (1330, 405), col=(1, 1, 1)); tag(c, "THE DOCTOR", 1460, 975, 124, r=0.02)
    finish(img, pb, d / "thumb_b.jpg")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
