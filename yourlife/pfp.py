"""Profile pictures for the.floor.below, in the episode style: python -m yourlife.pfp OUTDIR"""
import sys
from pathlib import Path

import cairocffi as cairo
import cv2
import numpy as np

from . import elevator as E, ink as I, plate
from .ink import BLUE, g, light, shape

S = 1080


def canvas():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S)
    c = cairo.Context(s)
    c.set_source_rgb(0.015, 0.015, 0.02); c.paint()
    return s, c


def arr(s):
    s.flush()
    return np.frombuffer(s.get_data(), np.uint8).reshape(S, S, 4)[:, :, :3].copy()


def face(c, x, y, s, tilt, glow=1.0, look=(0, 0.05)):
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s, s)
    I.head(c, dict(E.OPERATOR, iris=8.5), opn=1.4, smile=1.35, mouth_open=0.75, look=look, brow=0.2, shade=1, glow=glow, eye_col=BLUE)
    E.cap(c)
    c.restore()


def neck(c, x0, y0, x1, y1, w0, w1):
    I.limb(c, [(x0, y0), ((x0 + x1) / 2 - 20, (y0 + y1) / 2), (x1, y1)], w0, w1, g(0.42), 1, 9)
    for k in range(7):
        u = k / 7
        x, y, w = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, (w0 + (w1 - w0) * u) / 2
        I.brush(c, [(x - w, y), (x, y + 18), (x + w, y - 4)], 8, salt=k)


def close(c):                                                 # 1: his face, lit from the floor below
    neck(c, 480, 1200, 520, 860, 330, 270)
    face(c, 548, 615, 2.45, 0.16)


def behind(c):                                                # 2: looking out between the elevator doors
    neck(c, 560, 1200, 545, 800, 270, 215)
    face(c, 542, 590, 1.92, 0.18)


def doors(c):
    for sx, x0, x1, v in ((-1, -20, 238, 0.36), (1, 842, 1100, 0.26)):
        shape(c, [(x0, -20), (x1, -20), (x1, 1100), (x0, 1100)], g(v), 10, smooth=False)
        a, b = (x0 + 50, x1 - 55) if sx < 0 else (x0 + 55, x1 - 50)
        shape(c, [(a, 70), (b, 70), (b, 1010), (a, 1010)], g(v * 0.75), 7, smooth=False)
        e = x1 if sx < 0 else x0
        shape(c, [(e - 9, -20), (e + 9, -20), (e + 9, 1100), (e - 9, 1100)], (0.25, 0.75, 0.95), 0, smooth=False)
        for k in range(4):                                    # his fingers round the edge of the door
            y = 640 + k * 62 if sx < 0 else 560 + k * 62
            I.limb(c, [(e + sx * 34, y - 6), (e - sx * 26, y), (e - sx * 92, y + 12)], 46, 32, g(0.88), 60 + k + 9 * sx, 6)


def finish(im):
    f = np.clip(im, 0, 1).astype(np.float32)
    f = f + cv2.GaussianBlur(f, (0, 0), 16) * 0.22 + cv2.GaussianBlur(f, (0, 0), 60) * 0.16
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    r = np.sqrt((xx - 540) ** 2 + (yy - 540) ** 2) / 540
    f = f * np.clip(1.18 - 0.75 * r ** 3, 0.1, 1)[:, :, None]
    f = f + np.random.default_rng(2).normal(0, 0.012, (S, S, 1)).astype(np.float32)
    return (np.clip(f, 0, 1) * 255).astype(np.uint8)


def layer(fn, **kw):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); fn(cairo.Context(s)); s.flush()
    d = np.frombuffer(s.get_data(), np.uint8).reshape(S, S, 4)
    return plate.engrave(d[:, :, :3].copy(), 1, **kw), d[:, :, 3:].astype(np.float32) / 255


def main():
    out = Path(sys.argv[-1]); out.mkdir(parents=True, exist_ok=True)
    I._boil[0] = 1
    for name, fig, front, lamp in (("pfp_1_face", close, None, (540, 1080, 900, 0.95)), ("pfp_2_doors", behind, doors, (540, 860, 820, 1.0))):
        s, c = canvas(); light(c, *lamp[:3], BLUE, lamp[3])
        im = plate.engrave(arr(s), 1, ang=0.12, pitch=22.0, calm=1.0)              # quiet behind, coarse lines on him: it is seen fingernail-sized
        f, a = layer(fig, ang=0.34, pitch=13.0)
        im = im * (1 - 0.8 * cv2.GaussianBlur(a[:, :, 0], (0, 0), 22)[:, :, None]) * (1 - a) + f * a
        if front:
            f, a = layer(front, ang=0.15, pitch=16.0)
            im = im * (1 - 0.7 * cv2.GaussianBlur(a[:, :, 0], (0, 0), 26)[:, :, None]) * (1 - a) + f * a
        cv2.imwrite(str(out / f"{name}.png"), finish(im))


if __name__ == "__main__":
    main()
