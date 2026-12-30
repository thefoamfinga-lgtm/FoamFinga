"""Profile pictures for the serial-killer channel, in the episode style: python -m yourlife.pfp2 OUTDIR"""
import sys
from pathlib import Path

import cv2
import numpy as np

from . import globe as G, hunt as Hn, ink as I, plate
from .ink import brush, g, shape
from .pfp import S, arr, canvas, finish, layer

RED = (0.93, 0.07, 0.04)
MAN = dict(Hn.WHO["petiot"], hair="slick", tone=0.80, bags=1.5, age=0.6, jaw=0.95)        # invented, nobody from the row


def glow(cx, cy, r, k):
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    a = np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / r ** 2)) * k
    return a[:, :, None] * np.float32(RED[::-1])


def hat(c):
    shape(c, [(-94, -108), (-88, -190), (-40, -224), (0, -208), (40, -224), (88, -190), (94, -108), (0, -92)], g(0.06), 6, salt=1)
    shape(c, [(-93, -138), (0, -120), (93, -138), (94, -106), (0, -90), (-94, -106)], (0.55, 0.05, 0.04), 4, smooth=False, salt=2)
    shape(c, [(-200, -96), (-110, -116), (0, -102), (110, -116), (200, -96), (120, -70), (0, -56), (-120, -70)], g(0.05), 6, salt=3)


def man(c, x, y, s, grin=1.05, tilt=0.07):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.save(); c.translate(0, 205)
    shape(c, [(-58, -110), (58, -110), (70, 0), (120, 400), (-120, 400), (-70, 0)], g(0.62), 6, salt=60)          # neck, shirt, tie
    shape(c, [(-16, 6), (16, 6), (30, 300), (-30, 300)], g(0.04), 5, smooth=False, salt=61)
    shape(c, [(-70, -60), (-250, 40), (-330, 330), (-340, 700), (340, 700), (330, 330), (250, 40), (70, -60), (0, 60)], g(0.06), 7, salt=4)
    for sx in (-1, 1):
        shape(c, [(sx * 8, 100), (sx * 44, -36), (sx * 108, -84), (sx * 140, 0), (sx * 90, 80)], g(0.15), 6, salt=5 + sx)
        brush(c, [(sx * 70, -58), (sx * 180, 0), (sx * 262, 70), (sx * 318, 260)], 9, RED, salt=8 + sx)
    c.restore()
    c.rotate(tilt)
    I.head(c, MAN, look=(0, 0), opn=1.5, smile=0.0, brow=0.9, glow=0.75, col=RED, eye_col=RED, shade=-1)
    c.save(); I.clip(c, [(a * 1.10, b) for a, b in I._outline(MAN)]); G.grin(c, grin, RED); c.restore()
    hat(c)
    c.restore()


def bars(c):
    for k, x in enumerate((-40, 196, 884, 1120)):
        shape(c, [(x - 30, -20), (x + 30, -20), (x + 30, 1100), (x - 30, 1100)], g(0.42), 9, smooth=False, salt=20 + k)
        brush(c, [(x - 12, 0), (x - 12, 540), (x - 12, 1080)], 9, g(0.88), salt=30 + k, taper=0.1)
    for sx, x in ((-1, 196), (1, 884)):                       # his fingers round the bars
        for k in range(4):
            y = 770 + k * 50
            I.limb(c, [(x - sx * 62, y - 8), (x, y), (x + sx * 46, y + 8)], 46, 36, g(0.86), 60 + k + 9 * sx, 6)


def door(c):
    """A bedroom door that opens: the light from the hall, and somebody in it."""
    shape(c, [(215, 110), (865, 110), (865, 1100), (215, 1100)], (0.80, 0.06, 0.04), 12, smooth=False, salt=40)


def standing(c):
    c.save(); c.translate(540, 440); c.scale(1.45, 1.45)
    c.save(); c.translate(0, 60); c.scale(0.98, 1.0)
    shape(c, [(-34, -20), (-110, 24), (-164, 120), (-186, 430), (-176, 900), (176, 900), (186, 430), (164, 120), (110, 24), (34, -20)], g(0.03), 7, salt=41)
    c.restore()
    shape(c, [(-66, -90), (66, -90), (62, 10), (36, 54), (0, 64), (-36, 54), (-62, 10)], g(0.03), 5, salt=42)
    shape(c, [(-62, -90), (-58, -168), (0, -184), (58, -168), (62, -90)], g(0.03), 5, salt=43)
    shape(c, [(-126, -92), (0, -106), (126, -92), (80, -70), (0, -64), (-80, -70)], g(0.03), 5, salt=44)
    for sx in (-1, 1):
        shape(c, [(sx * 12, -30), (sx * 30, -46), (sx * 48, -34), (sx * 30, -20)], (1, 1, 1), 0, salt=45 + sx)
    c.restore()


def comp(im, fn, sh=0.75, r=24, **kw):
    f, a = layer(fn, **kw)
    return im * (1 - sh * cv2.GaussianBlur(a[:, :, 0], (0, 0), r)[:, :, None]) * (1 - a) + f * a


def main():
    out = Path(sys.argv[-1]); out.mkdir(parents=True, exist_ok=True)
    I._boil[0] = 1
    s, c = canvas()
    im = glow(540, 520, 520, 0.85)
    lines = plate.engrave((np.clip(im, 0, 1) * 255).astype(np.uint8), 1, ang=0.12, pitch=22.0, calm=1.0)
    im = comp(lines, lambda c: man(c, 540, 560, 2.15), ang=0.34, pitch=13.0)
    im = comp(im, bars, ang=0.15, pitch=16.0)
    cv2.imwrite(str(out / "next_victim_1_bars.png"), finish(im))
    im = glow(540, 560, 420, 0.22)
    im = plate.engrave((np.clip(im, 0, 1) * 255).astype(np.uint8), 1, ang=0.12, pitch=22.0, calm=1.0)
    im = comp(im, door, 0, ang=0.12, pitch=18.0, calm=1.0)
    im = comp(im, standing, 0.35, 14, ang=0.34, pitch=13.0)
    cv2.imwrite(str(out / "next_victim_2_door.png"), finish(im))


if __name__ == "__main__":
    main()
