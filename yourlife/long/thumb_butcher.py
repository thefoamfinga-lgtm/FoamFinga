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


def main(d):
    d.mkdir(parents=True, exist_ok=True); D = lambda sc, bg: N.draw(dict(scene=sc, bg=bg, pool=(1360, 460, 1500, 1.9), shadow=(70, -20, 1.04)), 1.0, 3.0)
    f = lambda sc, bg: N.shoot(D(sc, bg), (1.0, 0, 0, 0))
    a = half(f(face("happy", 0.95), red_rays))
    def pa(c):
        big(c, "THEY LET", 64, 450, 284); block(c, "HIM GO", 96, 850, 318)
    finish(a, pa, d / "thumb_a.jpg")
    def pen(c, t, dd):
        face("happy", 0.95)(c, t, dd)
    b = half(f(pen, red_rays))
    def pb(c):
        r = random.Random(3); P = [(0, 610)]; x = 0
        while x < 1920:
            x += 17; w = 1 if x < 260 else 7.5 if x < 1010 else 2.0; P.append((x, 610 + w * r.uniform(-27, 27)))
        for q, col in ((30, (0, 0, 0)), (13, (1, 1, 1))):
            c.move_to(*P[0]); [c.line_to(*z) for z in P[1:62]]; c.set_source_rgb(*col); c.set_line_width(q); c.set_line_join(1); c.stroke()
        big(c, "HE FAILED", 60, 340, 246); block(c, "TWICE", 100, 1010, 300)
    finish(b, pb, d / "thumb_b.jpg")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
