"""The serial-killer opening (12/29): a row of dark cells slides past under one swinging lamp, stops, a gate goes up, and he comes for you.
`BEATS = hunt.opening(spec) + story + [hunt.ending(...)]`; in script JSONs: "hunt": {id, first, last, where, color}.
python -m yourlife.hunt --still OUT.png ID t1 t2 ...    (n1.0 = 1 s into the name, c1.0 = into "cooked", e1.0 = into the ending)

A line-up that stops on somebody is a common format;
the cells, the lamp, the empty cell at the end, the drawing and the words around it are ours. Every face here is invented: none is drawn from a photograph or a portrait.
"""
import math
import random
import sys

import cairocffi as cairo
import cv2
import numpy as np

from . import dread, elevator as lift, globe as G, ink as I, kit as K, noir, plate
from .ink import brush, g, light, shape

W, H, FPS = 1080, 1920, 30
CW, FLOOR = 600, 1716                                         # width of a cell, the floor
STOP, COOK = 2.1, 0.92                                        # the row stands still; "cooked" is said this long after the beat starts
ease = G.ease
over = G.over
_M, _L = {}, {}

# ------------------------------------------------------------------ the row (invented faces)
ROW = ["holmes", "ripper", "dyer", "axeman", "landru", "gunness", "cream", "burkehare", "petiot"]
NAMES = dict(holmes="H. H. HOLMES", ripper="JACK THE RIPPER", dyer="AMELIA DYER", axeman="THE AXEMAN", landru="HENRI LANDRU", gunness="BELLE GUNNESS", cream="DR. CREAM",
             burkehare="BURKE & HARE", petiot="DR. PETIOT", bender="THE BENDERS", smith="G. J. SMITH", haigh="JOHN HAIGH",
             ball="JOE BALL", cianciulli="L. CIANCIULLI", gilligan="AMY GILLIGAN", chapman="G. CHAPMAN", kiss="BÉLA KISS",
             weidmann="E. WEIDMANN", hahn="ANNA HAHN", bateman="MARY BATEMAN", butler="FRANK BUTLER", peete="LOUISE PEETE",
             lehmann="C. LEHMANN", komaroff="V. KOMAROFF", leonski="EDDIE LEONSKI", butcher="THE BUTCHER", watson="JAMES WATSON",
             rowles="SNOWY ROWLES", whitehall="TORSO KILLER", dubois="EMILE DUBOIS", mors="FREDERICK MORS", boggia="ANTONIO BOGGIA",
             mazurkiewicz="W. MAZURKIEWICZ", gohl="BILLY GOHL", matallana="DOCTOR MATA", pengli="LIU PENGLI", anujka="BABA ANUJKA")
# two people in one cell: who, x, y, size, tilt (far one first)
PAIRS = {"burkehare": (("hare", 128, 26, 0.90, 0.06), ("burke", -104, 6, 0.95, -0.04)),
         "bender": (("benderson", 128, 0, 0.92, 0.05), ("kate", -100, 34, 0.93, -0.04))}
# a new killer: one entry here and one in NAMES. "wear" / "coat" = hat or clothes of somebody who is already drawn; opening() finds him a cell.
WHO = {
    "mazurkiewicz": dict(hair="slick", hair_v=0.30, tone=0.90, top=0.14, pants=0.10, jaw=0.96, cheek=0.98, age=0.3, bags=0.8, build=1.0, brow=12, long=1.02, collar=False),
    "gohl": dict(hair="short", hair_v=0.16, tone=0.76, top=0.09, pants=0.06, jaw=1.14, cheek=1.06, age=0.5, bags=1.1, stubble=True, build=1.16, brow=17, collar=False),
    "matallana": dict(hair="slick", hair_v=0.20, tone=0.84, top=0.10, pants=0.08, jaw=1.0, cheek=1.10, age=0.7, bags=1.2, build=1.02, brow=12, collar=False),
    "pengli": dict(hair="slick", hair_v=0.05, tone=0.90, top=0.12, pants=0.08, jaw=0.94, cheek=1.02, age=0.35, bags=1.0, build=1.02, brow=13, collar=False),
    "anujka": dict(hair="slick", hair_v=0.90, tone=0.84, top=0.18, pants=0.12, jaw=0.88, cheek=0.92, age=1.0, bags=1.4, build=0.82, brow=8, collar=False),
    "rowles": dict(hair="short", hair_v=0.62, tone=0.82, top=0.46, pants=0.24, jaw=1.02, cheek=1.02, age=0.1, bags=0.6, build=0.98, brow=12),
    "whitehall": dict(hair="short", hair_v=0.10, tone=0.66, top=0.10, pants=0.06, jaw=1.08, age=0.8, bags=1.4, stubble=True, build=1.10, brow=16, collar=False),      # nobody knows who he was: a made-up face
    "dubois": dict(hair="slick", hair_v=0.04, tone=0.86, top=0.08, pants=0.06, jaw=0.90, cheek=0.96, age=0.35, bags=1.1, build=0.94, brow=14, long=1.04, collar=False),
    "dubois2": dict(hair="slick", hair_v=0.04, tone=0.93, top=0.34, pants=0.20, jaw=0.90, cheek=0.94, age=0.35, bags=1.1, build=0.94, brow=14, long=1.04, collar=False),      # the same man, freshly shaved
    "mors": dict(hair="slick", hair_v=0.66, tone=0.95, top=0.93, pants=0.20, jaw=0.90, cheek=1.0, age=0.05, bags=1.0, build=0.90, brow=7, long=1.02, collar=False),
    "morshunt": dict(hair="slick", hair_v=0.66, tone=0.95, top=0.36, pants=0.26, jaw=0.90, cheek=1.0, age=0.05, bags=1.0, build=0.90, brow=7, long=1.02, collar=False),      # the same man in his hunting outfit
    "boggia": dict(hair="bald", hair_v=0.80, tone=0.86, top=0.30, pants=0.16, jaw=1.0, cheek=1.04, age=0.95, bags=1.1, build=1.0, brow=9, collar=False),
    "lehmann": dict(hair="slick", hair_v=0.32, tone=0.93, top=0.52, pants=0.14, jaw=0.88, cheek=0.96, age=0.1, bags=0.8, build=0.86, brow=7, collar=False),
    "komaroff": dict(hair="short", hair_v=0.34, tone=0.76, top=0.17, pants=0.10, jaw=1.10, age=0.8, bags=1.3, build=1.14, brow=17, collar=False),
    "leonski": dict(hair="short", hair_v=0.56, tone=0.95, top=0.55, pants=0.34, jaw=1.06, age=0.0, bags=0.5, build=1.06, brow=10),
    "butcher": dict(hair="short", hair_v=0.08, tone=0.70, top=0.15, pants=0.09, jaw=0.94, long=1.06, age=0.7, bags=1.5, brow=14, collar=False),      # nobody knows who he was: a made-up face
    "watson": dict(hair="slick", hair_v=0.40, tone=0.90, top=0.68, pants=0.42, jaw=0.84, cheek=0.93, age=0.6, bags=1.2, build=0.84, brow=8, long=1.05, collar=False),
    "weidmann": dict(hair="slick", hair_v=0.05, tone=0.92, top=0.60, pants=0.14, jaw=0.98, age=0.1, bags=0.7, brow=13, long=1.03, collar=False),
    "hahn": dict(hair="slick", hair_v=0.70, tone=0.93, top=0.16, pants=0.10, jaw=0.86, cheek=0.96, age=0.15, bags=0.7, build=0.86, brow=6, collar=False),
    "bateman": dict(hair="slick", hair_v=0.24, tone=0.84, top=0.34, pants=0.12, jaw=0.90, age=0.65, bags=1.3, build=0.92, brow=9, collar=False),
    "butler": dict(hair="short", hair_v=0.06, tone=0.66, top=0.62, pants=0.22, jaw=1.06, age=0.5, bags=1.1, stubble=True, build=1.06, brow=17, collar=False),
    "peete": dict(hair="slick", hair_v=0.07, tone=0.92, top=0.12, pants=0.08, jaw=0.90, age=0.35, bags=0.9, build=0.92, brow=8, collar=False),
    "ball": dict(hair="short", hair_v=0.10, tone=0.82, top=0.80, pants=0.12, jaw=1.08, age=0.45, bags=1.1, stubble=True, build=1.08, brow=14),
    "cianciulli": dict(hair="slick", hair_v=0.10, tone=0.84, top=0.20, pants=0.10, jaw=1.02, age=0.7, bags=1.2, build=1.06, brow=12, collar=False),
    "gilligan": dict(hair="slick", hair_v=0.34, tone=0.90, top=0.08, pants=0.08, jaw=0.84, age=0.5, bags=0.9, build=0.80, brow=7, collar=False),
    "chapman": dict(hair="slick", hair_v=0.05, tone=0.84, top=0.90, pants=0.10, jaw=1.0, age=0.3, bags=1.0, brow=15, collar=False),
    "kiss": dict(hair="short", hair_v=0.42, tone=0.86, top=0.34, pants=0.14, jaw=0.90, age=0.35, bags=1.0, brow=9, long=1.05),
    "kate": dict(hair="long", hair_v=0.30, tone=0.88, top=0.24, pants=0.12, jaw=0.90, age=0.2, bags=0.9, build=0.88, brow=8, collar=False, coat="gunness"),
    "benderson": dict(hair="short", hair_v=0.10, tone=0.72, top=0.16, pants=0.08, jaw=1.12, age=0.6, bags=1.2, stubble=True, build=1.10, brow=17, wear="slouch"),
    "smith": dict(hair="slick", hair_v=0.14, tone=0.82, top=0.13, pants=0.08, jaw=1.02, age=0.4, bags=1.1, mustache=True, brow=13, wear="bowler", coat="petiot"),
    "haigh": dict(hair="slick", hair_v=0.06, tone=0.88, top=0.30, pants=0.14, jaw=0.92, age=0.2, bags=0.9, mustache=True, brow=10),
    "ripper": dict(hair="slick", hair_v=0.10, tone=0.72, top=0.07, pants=0.05, jaw=0.92, age=0.4, bags=1.1, long=1.05, brow=15, collar=False),
    "axeman": dict(hair="short", hair_v=0.05, tone=0.62, top=0.13, pants=0.08, jaw=1.12, age=0.6, bags=1.2, stubble=True, build=1.16, brow=17),
    "gunness": dict(hair="slick", hair_v=0.16, tone=0.84, top=0.10, pants=0.08, jaw=1.04, age=0.7, bags=1.0, build=1.10, brow=9, collar=False),
    "burke": dict(hair="short", hair_v=0.12, tone=0.76, top=0.22, pants=0.14, jaw=1.02, age=0.5, bags=1.0, stubble=True),
    "hare": dict(hair="bald", hair_v=0.35, tone=0.80, top=0.36, pants=0.12, jaw=0.86, age=0.9, bags=1.3, build=0.86, long=1.08),
    "petiot": dict(hair="slick", hair_v=0.05, tone=0.86, top=0.90, pants=0.16, jaw=0.94, age=0.4, bags=1.5, brow=14),
    "holmes": dict(hair="slick", hair_v=0.07, tone=0.80, top=0.16, pants=0.10, jaw=0.96, age=0.3, mustache=True),
    "dyer": dict(hair="slick", hair_v=0.55, tone=0.80, top=0.20, pants=0.12, jaw=0.98, age=1.0, build=1.05, collar=False),
    "landru": dict(hair="bald", hair_v=0.10, tone=0.80, top=0.24, pants=0.12, jaw=0.92, age=0.8, brow=16),
    "cream": dict(hair="slick", hair_v=0.12, tone=0.82, top=0.12, pants=0.10, jaw=1.0, age=0.5, mustache=True),
}


BACK = [False]                                                # crime.back_of: the same hats from behind, without beards


def wear(c, who):
    """Hats and hair, in head coordinates, over the head."""
    who = WHO[who].get("wear", who)
    if who == "bowler":
        shape(c, [(-92, -112), (-88, -170), (-54, -214), (0, -226), (54, -214), (88, -170), (92, -112), (0, -98)], g(0.09), 6, salt=860)
        shape(c, [(-91, -140), (0, -124), (91, -140), (93, -112), (0, -96), (-93, -112)], g(0.30), 4, smooth=False, salt=861)
        shape(c, [(-140, -130), (-92, -110), (0, -98), (92, -110), (140, -130), (128, -92), (0, -74), (-128, -92)], g(0.10), 6, salt=862)
    elif who == "slouch":                                     # a wide, worn farm hat
        shape(c, [(-90, -108), (-84, -190), (-44, -216), (0, -196), (44, -216), (84, -190), (90, -108), (0, -92)], g(0.30), 6, salt=863)
        shape(c, [(-91, -134), (0, -116), (91, -134), (93, -108), (0, -90), (-93, -108)], g(0.08), 4, smooth=False, salt=864)
        shape(c, [(-210, -76), (-120, -112), (0, -100), (120, -112), (212, -84), (130, -66), (0, -54), (-130, -62)], g(0.24), 6, salt=865)
    elif who == "ball":                                       # a pale felt hat, pinched at the front, with a dark band
        shape(c, [(-92, -110), (-94, -196), (-58, -236), (-14, -206), (14, -206), (58, -236), (94, -196), (92, -110), (0, -94)], g(0.56), 6, salt=866)
        shape(c, [(-93, -146), (0, -128), (93, -146), (93, -112), (0, -94), (-93, -112)], g(0.06), 4, smooth=False, salt=867)
        shape(c, [(-190, -112), (-110, -106), (0, -96), (110, -106), (190, -112), (150, -78), (0, -62), (-150, -78)], g(0.50), 6, salt=868)
    elif who == "cianciulli":                                 # a dark scarf, tied under the chin
        shape(c, [(0, -214), (86, -196), (136, -110), (138, 20), (112, 120), (60, 176), (24, 182), (72, 120), (100, 40), (104, -60), (74, -128), (0, -150),
                  (-74, -128), (-104, -60), (-100, 40), (-72, 120), (-24, 182), (-60, 176), (-112, 120), (-138, 20), (-136, -110), (-86, -196)], g(0.28), 6, salt=869)
        for sx in (-1, 1):
            shape(c, [(0, 172), (sx * 30, 160), (sx * 66, 236), (sx * 34, 250)], g(0.28), 5, smooth=False, salt=870 + sx)
            for k in range(3):
                brush(c, [(sx * (40 + k * 24), -188 + k * 22), (sx * (100 + k * 8), -90 + k * 20), (sx * (112 + k * 4), 30)], 4, g(0.55), salt=872 + k + sx)
    elif who == "gilligan":                                   # a flat black hat and a short widow's veil
        shape(c, [(-128, 40), (-140, -90), (-100, -150), (100, -150), (140, -90), (128, 40), (112, 30), (104, -80), (0, -128), (-104, -80), (-112, 30)], g(0.07), 5, salt=876)
        shape(c, [(-78, -150), (-70, -214), (0, -226), (70, -214), (78, -150)], g(0.10), 6, salt=877)
        shape(c, [(-170, -150), (0, -172), (170, -150), (150, -118), (0, -104), (-150, -118)], g(0.05), 6, salt=878)
        for k in range(5):
            c.arc(34 + k * 17, -168 - 9 * (k % 2), 15, 0, 7); c.set_source_rgb(*g(0.42)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(4); c.stroke()
    elif who == "chapman":                                    # a big waxed moustache
        for sx in (-1, 1):
            shape(c, [(0, 62), (sx * 30, 54), (sx * 72, 72), (sx * 104, 58), (sx * 122, 30), (sx * 116, 74), (sx * 76, 104), (sx * 30, 94), (0, 82)], g(0.05), 4, salt=880 + sx)
            brush(c, [(sx * 14, 72), (sx * 54, 82), (sx * 100, 66)], 4, g(0.4), salt=882 + sx)
    elif who == "kiss":                                       # a workman's flat cap and a fair moustache
        shape(c, [(-104, -108), (-126, -158), (-80, -206), (10, -214), (96, -198), (130, -150), (104, -108), (0, -92)], g(0.24), 6, salt=884)
        shape(c, [(-98, -118), (0, -104), (98, -118), (84, -76), (0, -56), (-84, -76)], g(0.09), 6, salt=885)
        for k in range(4):
            brush(c, [(-90 + k * 50, -190 + 6 * k), (-84 + k * 52, -150), (-90 + k * 54, -118)], 3, g(0.45), salt=886 + k)
        for sx in (-1, 1):
            shape(c, [(0, 60), (sx * 40, 62), (sx * 66, 84), (sx * 36, 92), (0, 80)], g(0.52), 4, salt=888 + sx)
    elif who == "weidmann":                                   # a dark forelock, combed over
        shape(c, [(-104, -96), (-112, -150), (-70, -206), (10, -218), (84, -196), (114, -140), (106, -92), (84, -126), (20, -152), (-40, -132), (-86, -120)], g(0.05), 5, salt=920)
        for k in range(6):
            brush(c, [(-88 + k * 12, -128 - k * 6), (-20 + k * 12, -178 - k * 3), (92 - k * 5, -140 - k * 9)], 4, g(0.42), salt=921 + k)
    elif who == "hahn":                                       # blond waves and a small tilted hat
        for sx in (-1, 1):
            shape(c, [(0, -196), (sx * 66, -188), (sx * 118, -136), (sx * 142, -70), (sx * 128, -16), (sx * 146, 30), (sx * 118, 84), (sx * 90, 70), (sx * 104, 20), (sx * 92, -26), (sx * 100, -70), (sx * 62, -122), (0, -140)], g(0.72), 5, salt=930 + sx)
            for k in range(4):
                brush(c, [(sx * (30 + k * 18), -176 + k * 12), (sx * (92 + k * 8), -110 + k * 16), (sx * (104 + k * 5), -40 + k * 22), (sx * (118 + k * 3), 30 + k * 8)], 4, g(0.30), salt=932 + k + sx)
        c.save(); c.rotate(-0.16)
        shape(c, [(-70, -176), (-62, -234), (0, -250), (66, -236), (76, -178), (0, -164)], g(0.09), 6, salt=938); shape(c, [(-108, -170), (0, -186), (112, -172), (92, -146), (0, -134), (-90, -146)], g(0.07), 5, salt=939)
        shape(c, [(-66, -196), (0, -186), (70, -196), (74, -178), (0, -166), (-70, -178)], g(0.62), 3, smooth=False, salt=940); c.restore()
    elif who == "bateman":                                    # a white frilled cap with a dark ribbon
        n = 15
        out = [(math.cos(math.pi * (1.16 - 1.32 * k / (n - 1))) * (150 + 12 * (k % 2)), -40 - math.sin(math.pi * (1.16 - 1.32 * k / (n - 1))) * (176 + 14 * (k % 2))) for k in range(n)]
        inn = [(math.cos(math.pi * (1.14 - 1.28 * k / 10)) * 100, -36 - math.sin(math.pi * (1.14 - 1.28 * k / 10)) * 108) for k in range(11)]
        shape(c, [(-116, -90), (-100, -210), (-40, -268), (40, -268), (100, -210), (116, -90), (0, -140)], g(0.80), 6, salt=944)
        shape(c, out + inn[::-1], g(0.96), 5, salt=945)
        for k in range(1, n - 1):
            a = math.pi * (1.16 - 1.32 * k / (n - 1)); brush(c, [(math.cos(a) * 104, -38 - math.sin(a) * 114), (math.cos(a) * 126, -40 - math.sin(a) * 144), (math.cos(a) * 146, -40 - math.sin(a) * 170)], 4, g(0.45), salt=946 + k)
        shape(c, [(-112, -140), (-60, -196), (0, -214), (60, -196), (112, -140), (108, -164), (60, -220), (0, -238), (-60, -220), (-108, -164)], g(0.12), 4, salt=962)
    elif who == "butler":                                     # a bushman's palm-leaf hat and a big hanging moustache
        shape(c, [(-90, -108), (-88, -200), (-50, -240), (50, -240), (88, -200), (90, -108), (0, -92)], g(0.70), 6, salt=964)
        shape(c, [(-91, -146), (0, -128), (91, -146), (93, -110), (0, -92), (-93, -110)], g(0.05), 4, smooth=False, salt=965)
        shape(c, [(-222, -104), (-120, -116), (0, -102), (120, -116), (222, -104), (150, -70), (0, -56), (-150, -70)], g(0.62), 6, salt=966)
        for k in range(5):
            brush(c, [(-180 + k * 18, -94 + k * 3), (-60 + k * 30, -78 + k * 2), (120 + k * 18, -86)], 3, g(0.28), salt=967 + k)
        for sx in (-1, 1):
            shape(c, [(0, 56), (sx * 34, 56), (sx * 72, 78), (sx * 88, 128), (sx * 74, 152), (sx * 58, 112), (sx * 30, 90), (0, 84)], g(0.05), 4, salt=973 + sx)
            brush(c, [(sx * 12, 70), (sx * 52, 84), (sx * 76, 134)], 4, g(0.36), salt=975 + sx)
    elif who == "peete":                                      # dark waves under a wide hat with a feather
        for sx in (-1, 1):
            shape(c, [(sx * 40, -150), (sx * 112, -126), (sx * 134, -50), (sx * 122, 0), (sx * 134, 44), (sx * 104, 78), (sx * 88, 50), (sx * 102, 0), (sx * 90, -60), (sx * 60, -110)], g(0.07), 5, salt=980 + sx)
            for k in range(3):
                brush(c, [(sx * (100 + k * 8), -104 + k * 10), (sx * (112 + k * 6), -40), (sx * (108 + k * 6), 46)], 3, g(0.40), salt=982 + k + sx)
        shape(c, [(-100, -116), (-96, -196), (-40, -232), (50, -228), (98, -190), (102, -116), (0, -100)], g(0.24), 6, salt=988)
        shape(c, [(-101, -146), (0, -128), (101, -146), (103, -114), (0, -98), (-103, -114)], g(0.80), 4, smooth=False, salt=989)
        shape(c, [(-212, -88), (-130, -126), (0, -112), (130, -126), (216, -110), (150, -68), (0, -62), (-140, -58)], g(0.20), 6, salt=990)
        shape(c, [(70, -130), (120, -230), (196, -290), (226, -270), (190, -200), (112, -126)], g(0.90), 5, salt=991); brush(c, [(80, -134), (150, -220), (214, -276)], 4, g(0.3), salt=992)
    elif who == "lehmann":                                    # short dark curls and a dotted band, knotted on top
        for k in range(13):
            a = math.pi * (1.17 - 1.34 * k / 12); x, y = math.cos(a) * 116, -54 - math.sin(a) * 126
            c.arc(x, y, 37 - 3 * (k % 2), 0, 7); c.set_source_rgb(*g(0.27 + 0.07 * (k % 2))); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(5); c.stroke()
            brush(c, [(x - 16, y + 8), (x - 4, y - 15), (x + 15, y - 3), (x + 2, y + 11)], 5, g(0.60), salt=1100 + k)
        if not BACK[0]:
            shape(c, [(-121, -70), (-104, -132), (-56, -174), (0, -186), (56, -174), (104, -132), (121, -70), (103, -62), (84, -108), (46, -136), (0, -144), (-46, -136), (-84, -108), (-103, -62)], g(0.90), 5, salt=1115)
            for k in range(9):
                a = math.pi * (0.93 - 0.86 * k / 8); c.arc(math.cos(a) * 104, -58 - math.sin(a) * 107, 6, 0, 7); c.set_source_rgb(*g(0.10)); c.fill()
            for sx in (-1, 1):
                shape(c, [(0, -168), (sx * 26, -222), (sx * 74, -226), (sx * 46, -178)], g(0.90), 5, salt=1116 + sx)
            shape(c, [(-17, -190), (17, -190), (19, -158), (-19, -158)], g(0.78), 5, salt=1119)
    elif who == "komaroff":                                   # a big fur hat, and a wild grey beard
        n = 30; r = random.Random(6)
        out = [(math.cos(math.pi * (1.10 - 1.20 * k / (n - 1))) * (150 + 15 * (k % 2)), -118 - math.sin(math.pi * (1.10 - 1.20 * k / (n - 1))) * (150 + 17 * (k % 2))) for k in range(n)]
        shape(c, out + [(96, -84), (0, -74), (-96, -84)], g(0.24), 6, smooth=False, salt=1120)
        for k in range(46):
            a, q = r.uniform(0.1, 3.04), r.uniform(0.25, 0.94); x, y = math.cos(a) * 146 * q, -112 - math.sin(a) * 146 * q
            brush(c, [(x, y), (x + math.cos(a) * 12, y - 12), (x + math.cos(a) * 20, y - 24)], 5, g(r.choice((0.08, 0.46, 0.60))), salt=1121 + k)
        if not BACK[0]:
            q = [(-106, 6), (-101, 60), (-84, 112), (-46, 143), (0, 150), (46, 143), (84, 112), (101, 60), (106, 6)]      # it leaves the grin free
            low = [(118 - 236 * k / 16, 96 + 152 * math.sin(math.pi * k / 16) + 20 * (k % 2)) for k in range(17)]
            shape(c, q + low, g(0.40), 5, smooth=False, salt=1170)
            for k in range(15):
                a = math.pi * (0.02 + 0.96 * k / 14); x, y = math.cos(a), math.sin(a); brush(c, [(x * 106, 44 + y * 112), (x * 112, 60 + y * 140), (x * 112, 74 + y * 168)], 4, g(0.74 if k % 3 else 0.12), salt=1171 + k)
            for sx in (-1, 1):
                shape(c, [(0, 54), (sx * 36, 50), (sx * 82, 66), (sx * 96, 92), (sx * 40, 78), (0, 74)], g(0.54), 4, salt=1185 + sx)
    elif who == "leonski":                                    # a soldier's side cap, tipped over one ear
        c.save(); c.rotate(-0.10)
        shape(c, [(-112, -104), (-84, -196), (-20, -252), (30, -250), (92, -196), (116, -116), (40, -128), (-40, -124)], g(0.44), 6, smooth=False, salt=1190)
        shape(c, [(-112, -104), (-96, -160), (0, -186), (100, -170), (116, -116), (40, -128), (-40, -124)], g(0.54), 5, smooth=False, salt=1191)
        brush(c, [(-84, -196), (-4, -214), (92, -196)], 4, g(0.12), taper=0.1, salt=1192)
        c.arc(-52, -146, 15, 0, 7); c.set_source_rgb(*g(0.95)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(4); c.stroke(); c.restore()
    elif who == "butcher":                                    # a dark hat, pulled down on one side
        c.save(); c.rotate(0.05)
        shape(c, [(-94, -104), (-92, -206), (-54, -246), (-6, -222), (44, -250), (90, -206), (94, -104), (0, -88)], g(0.15), 6, salt=1200)
        shape(c, [(-95, -142), (0, -124), (95, -142), (97, -106), (0, -88), (-97, -106)], g(0.46), 4, smooth=False, salt=1201)
        shape(c, [(-196, -72), (-126, -112), (0, -98), (126, -112), (204, -98), (146, -62), (0, -50), (-140, -44)], g(0.12), 6, salt=1202); c.restore()
    elif who == "watson":                                     # a straw boater and a thin moustache
        shape(c, [(-92, -108), (-90, -196), (90, -196), (92, -108), (0, -94)], g(0.88), 6, smooth=False, salt=1210)
        shape(c, [(-92, -152), (0, -140), (92, -152), (93, -108), (0, -94), (-93, -108)], g(0.10), 4, smooth=False, salt=1211)
        shape(c, [(-182, -116), (0, -134), (182, -116), (158, -92), (0, -78), (-158, -92)], g(0.93), 6, salt=1212)
        for k in range(5):
            brush(c, [(-80 + k * 4, -188 + k * 8), (0, -186 + k * 8), (80 - k * 4, -188 + k * 8)], 3, g(0.55), taper=0.05, salt=1213 + k)
        brush(c, [(-150, -104), (0, -92), (150, -104)], 3, g(0.50), taper=0.05, salt=1219)
        if not BACK[0]:
            for sx in (-1, 1):
                brush(c, [(sx * 4, 72), (sx * 26, 72), (sx * 52, 86)], 10, g(0.16), taper=0.4, salt=1220 + sx)
    elif who == "rowles":                                     # a stockman's hat: high, creased, one side of the brim turned up
        shape(c, [(-94, -106), (-98, -206), (-60, -252), (-10, -226), (40, -250), (92, -204), (96, -106), (0, -90)], g(0.66), 6, salt=1230)
        shape(c, [(-96, -144), (0, -126), (97, -144), (98, -108), (0, -90), (-96, -108)], g(0.20), 4, smooth=False, salt=1231)
        shape(c, [(-236, -78), (-140, -112), (0, -98), (110, -116), (196, -176), (214, -150), (150, -78), (0, -54), (-150, -52)], g(0.56), 6, salt=1232)
        brush(c, [(-190, -76), (-60, -72), (70, -78), (170, -128)], 4, g(0.30), salt=1233); brush(c, [(-12, -224), (-6, -190), (-10, -156)], 6, g(0.30), salt=1234)
    elif who == "whitehall":                                  # an oilskin hat, the kind they wear on the river
        shape(c, [(-104, -96), (-96, -176), (-52, -222), (0, -232), (52, -222), (96, -176), (104, -96), (0, -80)], g(0.13), 6, salt=1240)
        for k in range(4):
            brush(c, [(-66 + k * 44, -98), (-52 + k * 35, -170), (-14 + k * 9, -226)], 4, g(0.44), taper=0.1, salt=1241 + k)
        shape(c, [(-190, 6), (-176, -70), (-116, -118), (0, -98), (116, -118), (176, -70), (190, 6), (150, -26), (104, -66), (0, -58), (-104, -66), (-150, -26)], g(0.09), 6, salt=1246)
        brush(c, [(-168, -40), (-108, -88), (0, -76), (108, -88), (168, -40)], 4, g(0.42), taper=0.1, salt=1247)
    elif who == "dubois" and not BACK[0]:                     # a waxed moustache, a pointed beard, one grey streak
        for sx in (-1, 1):
            shape(c, [(0, 60), (sx * 34, 54), (sx * 74, 66), (sx * 112, 44), (sx * 134, 8), (sx * 128, 56), (sx * 84, 90), (sx * 34, 84), (0, 76)], g(0.05), 4, salt=1250 + sx); brush(c, [(sx * 16, 68), (sx * 62, 76), (sx * 112, 50)], 4, g(0.42), salt=1252 + sx)
        shape(c, [(-46, 146), (-22, 132), (22, 132), (46, 146), (26, 196), (0, 236), (-26, 196)], g(0.05), 5, salt=1254)
        for k in range(3):
            brush(c, [(-18 + k * 18, 144), (-12 + k * 12, 178), (-4 + k * 4, 214)], 4, g(0.42), salt=1255 + k)
    elif who == "mors" and not BACK[0]:                       # round glasses, a thin parting
        for sx in (-1, 1):
            c.arc(sx * 47, -10, 41, 0, 7); c.set_source_rgb(*g(0.16)); c.set_line_width(7); c.stroke(); brush(c, [(sx * 88, -14), (sx * 104, -18), (sx * 116, -14)], 6, g(0.16), taper=0.05, salt=1260 + sx)
        brush(c, [(-10, -14), (0, -20), (10, -14)], 6, g(0.16), taper=0.05, salt=1262)
    elif who == "morshunt":                                   # a felt hat from the Alps, a cord, a feather
        shape(c, [(-92, -108), (-84, -196), (-40, -242), (2, -222), (46, -246), (84, -200), (94, -108), (0, -92)], g(0.40), 6, salt=1264)
        for k in range(3):
            brush(c, [(-92, -124 + k * 11), (0, -108 + k * 11), (93, -124 + k * 11)], 6, g(0.94 if k != 1 else 0.12), taper=0.02, salt=1265 + k)
        shape(c, [(-150, -120), (-90, -106), (0, -92), (90, -106), (152, -124), (128, -76), (0, -56), (-128, -72)], g(0.34), 6, salt=1268)
        shape(c, [(72, -120), (92, -214), (130, -300), (170, -338), (176, -290), (150, -200), (104, -112)], g(0.92), 5, salt=1269); brush(c, [(84, -116), (124, -220), (168, -326)], 5, g(0.22), salt=1270)
        for k in range(5):
            brush(c, [(100 + k * 14, -170 - k * 30), (122 + k * 11, -168 - k * 31), (142 + k * 8, -178 - k * 30)], 3, g(0.45), salt=1271 + k)
        if not BACK[0]:
            for sx in (-1, 1):
                c.arc(sx * 47, -10, 41, 0, 7); c.set_source_rgb(*g(0.16)); c.set_line_width(7); c.stroke()
            brush(c, [(-10, -14), (0, -20), (10, -14)], 6, g(0.16), taper=0.05, salt=1277)
    elif who == "boggia":                                     # a flat velvet cap, white side whiskers
        shape(c, [(-104, -94), (-128, -140), (-110, -190), (-30, -218), (60, -212), (128, -176), (124, -126), (102, -94), (0, -80)], g(0.15), 6, salt=1280)
        shape(c, [(-103, -126), (0, -112), (103, -126), (102, -92), (0, -76), (-102, -92)], g(0.36), 5, smooth=False, salt=1281)
        c.arc(10, -214, 13, 0, 7); c.set_source_rgb(*g(0.46)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(5); c.stroke()
        if not BACK[0]:
            for sx in (-1, 1):
                shape(c, [(sx * 98, -66), (sx * 110, -20), (sx * 122, 14), (sx * 114, 30), (sx * 126, 52), (sx * 113, 66), (sx * 120, 92), (sx * 102, 100), (sx * 104, 126), (sx * 82, 122), (sx * 78, 100), (sx * 92, 54), (sx * 98, -10)], g(0.93), 5, smooth=False, salt=1282 + sx)
                for k in range(5):
                    brush(c, [(sx * (101 + k), -40 + k * 28), (sx * (108 - k * 2), -18 + k * 28), (sx * (106 - k * 5), 6 + k * 27)], 4, g(0.42), salt=1284 + k + sx)
    elif who == "mazurkiewicz":                               # a big combed wave, a thin moustache
        shape(c, [(-106, -62), (-120, -132), (-92, -200), (-26, -236), (54, -232), (112, -186), (118, -110), (100, -60), (94, -104), (58, -142), (-6, -128), (-60, -140), (-90, -106)], g(0.30), 5, salt=1500)
        for k in range(7):
            brush(c, [(-96 + k * 12, -116 - k * 5), (-50 + k * 14, -186 - k * 5), (28 + k * 10, -196 + k * 4), (104 - k * 4, -136 + k * 5)], 4, g(0.66), salt=1501 + k)
        if not BACK[0]:
            for sx in (-1, 1):
                shape(c, [(sx * 5, 60), (sx * 34, 56), (sx * 62, 68), (sx * 34, 66), (sx * 5, 70)], g(0.10), 3, smooth=False, salt=1510 + sx)
    elif who == "gohl":                                       # a captain's cap with a visor
        shape(c, [(-96, -112), (-142, -168), (-128, -214), (-40, -238), (50, -238), (132, -212), (142, -166), (98, -112), (0, -96)], g(0.13), 6, salt=1520)
        shape(c, [(-100, -142), (0, -124), (100, -142), (102, -100), (0, -80), (-102, -100)], g(0.05), 5, smooth=False, salt=1521)
        for k in range(2):
            brush(c, [(-99, -134 + k * 24), (0, -116 + k * 24), (99, -134 + k * 24)], 5, g(0.86), taper=0.03, salt=1522 + k)
        if not BACK[0]:
            shape(c, [(-98, -104), (0, -86), (98, -104), (108, -74), (60, -50), (0, -42), (-60, -50), (-108, -74)], g(0.03), 6, salt=1524); brush(c, [(-84, -72), (0, -56), (70, -70)], 5, g(0.5), salt=1525)
            shape(c, [(0, -142), (18, -126), (12, -102), (0, -94), (-12, -102), (-18, -126)], g(0.92), 4, smooth=False, salt=1526)
    elif who == "matallana":                                  # a black homburg, heavy round glasses, a grey moustache
        shape(c, [(-92, -108), (-94, -198), (-62, -234), (-10, -212), (12, -212), (62, -234), (94, -198), (92, -108), (0, -92)], g(0.07), 6, salt=1530)
        shape(c, [(-93, -140), (0, -122), (93, -140), (95, -108), (0, -90), (-95, -108)], g(0.30), 4, smooth=False, salt=1531)
        shape(c, [(-160, -124), (-104, -108), (0, -96), (104, -108), (160, -124), (150, -88), (110, -76), (0, -60), (-110, -76), (-150, -88)], g(0.09), 6, salt=1532)
        if not BACK[0]:
            for sx in (-1, 1):
                c.arc(sx * 47, -10, 43, 0, 7); c.set_source_rgb(*g(0.04)); c.set_line_width(13); c.stroke(); brush(c, [(sx * 90, -14), (sx * 104, -18), (sx * 116, -14)], 9, g(0.04), taper=0.05, salt=1533 + sx)
            brush(c, [(-8, -16), (0, -21), (8, -16)], 9, g(0.04), taper=0.05, salt=1535)
            for sx in (-1, 1):                                # a wide grey moustache
                shape(c, [(0, 54), (sx * 30, 50), (sx * 66, 66), (sx * 84, 92), (sx * 50, 86), (sx * 22, 74), (0, 72)], g(0.50), 4, salt=1536 + sx); brush(c, [(sx * 8, 62), (sx * 40, 68), (sx * 70, 82)], 3, g(0.15), salt=1538 + sx)
    elif who == "pengli":                                     # the tall cap of a king, a pin through it, ribbons
        shape(c, [(-72, -112), (-64, -210), (-52, -300), (20, -318), (74, -292), (78, -200), (74, -112), (0, -98)], g(0.07), 6, smooth=False, salt=1540)
        for k in range(4):
            brush(c, [(-50 + k * 33, -124), (-42 + k * 31, -210), (-34 + k * 30, -296)], 5, g(0.42), taper=0.05, salt=1541 + k)
        shape(c, [(-78, -144), (0, -128), (80, -144), (80, -108), (0, -92), (-78, -108)], g(0.90), 5, smooth=False, salt=1546); shape(c, [(-15, -136), (15, -136), (0, -102)], g(0.20), 4, smooth=False, salt=1547) if not BACK[0] else None
        shape(c, [(-132, -186), (132, -198), (132, -184), (-132, -172)], g(0.94), 4, smooth=False, salt=1548); c.arc(-134, -179, 12, 0, 7); c.set_source_rgb(*g(0.94)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(4); c.stroke()
        for sx in (-1, 1):
            brush(c, [(sx * 82, -110), (sx * 112, -20), (sx * 104, 80), (sx * 54, 152)], 8, g(0.86), taper=0.04, salt=1549 + sx)
    elif who == "anujka":                                     # a pale scarf with flowers, tied under the chin
        shape(c, [(0, -206), (84, -190), (138, -106), (146, 20), (122, 110), (66, 168), (22, 180), (70, 118), (98, 40), (100, -50), (70, -112), (0, -134),
                  (-70, -112), (-100, -50), (-98, 40), (-70, 118), (-22, 180), (-66, 168), (-122, 110), (-146, 20), (-138, -106), (-84, -190)], g(0.88), 6, salt=1560)
        for sx in (-1, 1):
            shape(c, [(0, 168), (sx * 34, 156), (sx * 84, 232), (sx * 60, 262), (sx * 30, 236)], g(0.84), 5, smooth=False, salt=1561 + sx)
            for q, (x, y) in enumerate(((44, -164), (104, -112), (122, -30), (124, 54), (92, 124))):
                for a in range(5):
                    c.arc(sx * x + 9 * math.cos(a * 1.257), y + 9 * math.sin(a * 1.257), 6, 0, 7); c.set_source_rgb(*g(0.16)); c.fill()
                c.arc(sx * x, y, 5, 0, 7); c.set_source_rgb(*g(0.9)); c.fill()
        if not BACK[0]:                                       # very old
            for sx in (-1, 1):
                for k in range(4):
                    brush(c, [(sx * (60 + k * 7), 18 + k * 11), (sx * (72 + k * 3), 40 + k * 13), (sx * (66 - k * 4), 70 + k * 11)], 4, g(0.16), salt=1566 + k + sx)
            for k in range(3):
                brush(c, [(-52, -88 + k * 15), (0, -98 + k * 15), (52, -88 + k * 15)], 4, g(0.16), salt=1572 + k)
            for k in range(6):
                brush(c, [(-25 + k * 10, 62), (-24 + k * 10, 72), (-26 + k * 10, 82)], 3, g(0.18), salt=1576 + k)
    if who in ("ripper", "cream"):
        h = 210 if who == "ripper" else 150
        shape(c, [(-84, -118), (-92, -118 - h), (92, -118 - h), (84, -118), (0, -106)], g(0.05), 6, smooth=False, salt=800)
        shape(c, [(-85, -146), (0, -132), (85, -146), (84, -118), (0, -104), (-84, -118)], g(0.34), 4, smooth=False, salt=801)
        shape(c, [(-150, -124), (-80, -112), (0, -106), (80, -112), (150, -124), (136, -96), (0, -78), (-136, -96)], g(0.09), 6, salt=802)
    elif who == "axeman":
        shape(c, [(-88, -112), (-82, -196), (-30, -226), (6, -206), (44, -228), (86, -190), (90, -112), (0, -96)], g(0.10), 6, salt=803)
        shape(c, [(-90, -134), (0, -116), (90, -134), (92, -108), (0, -90), (-92, -108)], g(0.40), 4, smooth=False, salt=804)
        shape(c, [(-196, -92), (-120, -118), (0, -104), (120, -118), (200, -70), (130, -76), (0, -58), (-126, -72)], g(0.08), 6, salt=805)
    elif who in ("holmes", "landru"):
        shape(c, [(-94, -112), (-90, -178), (-50, -222), (0, -232), (50, -222), (90, -178), (94, -112), (0, -98)], g(0.07), 6, salt=806)
        shape(c, [(-138, -120), (0, -100), (138, -120), (124, -92), (0, -76), (-124, -92)], g(0.12), 6, salt=807)
    elif who == "burke":
        shape(c, [(-86, -114), (-78, -250), (-10, -262), (88, -236), (86, -114), (0, -102)], g(0.20), 6, smooth=False, salt=808)
        shape(c, [(-134, -120), (0, -98), (134, -120), (118, -90), (0, -76), (-118, -90)], g(0.14), 6, salt=809)
        for sx in (-1, 1):
            shape(c, [(sx * 96, -60), (sx * 100, 20), (sx * 84, 66), (sx * 72, 20), (sx * 82, -50)], g(0.10), 3, salt=810 + sx)
    elif who == "gunness":                                    # parted hair and a heavy bun
        c.arc(0, -206, 66, 0, 7); c.set_source_rgb(*g(0.14)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(6); c.stroke()
        for sx in (-1, 1):
            shape(c, [(0, -172), (sx * 60, -168), (sx * 108, -118), (sx * 118, -30), (sx * 100, -20), (sx * 88, -84), (sx * 40, -122), (0, -138)], g(0.18), 5, salt=812 + sx)
            for k in range(4):
                brush(c, [(sx * 6, -164 + k * 7), (sx * (54 + k * 4), -150 + k * 9), (sx * (98 - k * 2), -96 + k * 12)], 3, g(0.5), salt=814 + k + sx)
    elif who == "dyer":
        shape(c, [(-122, 30), (-134, -90), (-70, -196), (0, -214), (70, -196), (134, -90), (122, 30), (98, -40), (70, -120), (0, -148), (-70, -120), (-98, -40)], g(0.12), 6, salt=820)
    if who == "landru":                                       # a big square beard
        shape(c, [(-92, 40), (-60, 78), (0, 70), (60, 78), (92, 40), (86, 150), (40, 226), (0, 236), (-40, 226), (-86, 150)], g(0.08), 5, salt=822)
    if who == "cream":
        for sx in (-1, 1):
            c.arc(sx * 47, -10, 42, 0, 7); c.set_source_rgb(*g(0.75)); c.set_line_width(6); c.stroke()


def coat(c, who):
    """Over the body; origin = pit of the neck."""
    who = WHO[who].get("coat", who)
    if who == "ripper":                                       # cape and a turned-up collar
        shape(c, [(-60, -40), (-150, 30), (-236, 260), (-262, 700), (-90, 740), (0, 700), (90, 740), (262, 700), (236, 260), (150, 30), (60, -40), (0, 90)], g(0.055), 7, salt=830)
        for sx in (-1, 1):
            shape(c, [(sx * 8, 96), (sx * 40, -30), (sx * 96, -92), (sx * 128, -10), (sx * 92, 60)], g(0.16), 6, salt=831 + sx)
            brush(c, [(sx * 120, 120), (sx * 168, 400), (sx * 176, 690)], 7, g(0.34), salt=833 + sx)
    elif who == "axeman":
        for sx in (-1, 1):
            shape(c, [(sx * 6, 150), (sx * 52, 4), (sx * 104, 30), (sx * 70, 130), (sx * 40, 250)], g(0.24), 5, smooth=False, salt=834 + sx)
    elif who in ("gunness", "dyer"):                          # a long black dress
        shape(c, [(-120, 330), (120, 330), (250, 1060), (-250, 1060)], g(0.09 if who == "gunness" else 0.16), 7, salt=836)
        for k in range(7):
            brush(c, [(-80 + k * 27, 360), (-120 + k * 40, 700), (-180 + k * 60, 1040)], 6, g(0.30), salt=837 + k)
        shape(c, [(-58, -46), (0, -30), (58, -46), (64, 4), (0, 26), (-64, 4)], g(0.78), 5, salt=845)
        c.arc(0, 6, 13, 0, 7); c.set_source_rgb(*g(0.4)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(4); c.stroke()
    elif who == "ball":                                       # suspenders
        for sx in (-1, 1):
            shape(c, [(sx * 62, 14), (sx * 90, 18), (sx * 84, 250), (sx * 92, 480), (sx * 62, 480), (sx * 56, 250)], g(0.08), 4, smooth=False, salt=890 + sx)
    elif who == "cianciulli":                                 # a long skirt and a white apron
        shape(c, [(-130, 330), (130, 330), (246, 1060), (-246, 1060)], g(0.14), 7, salt=892)
        shape(c, [(-92, 120), (92, 120), (112, 330), (176, 940), (-176, 940), (-112, 330)], g(0.90), 6, smooth=False, salt=893)
        for sx in (-1, 1):
            brush(c, [(sx * 84, 124), (sx * 70, 60), (sx * 40, 4)], 16, g(0.90), salt=894 + sx, taper=0.05)
        shape(c, [(-116, 318), (116, 318), (120, 352), (-120, 352)], g(0.72), 4, smooth=False, salt=896)
        for k in range(5):
            brush(c, [(-70 + k * 35, 370), (-90 + k * 45, 640), (-120 + k * 60, 920)], 4, g(0.55), salt=897 + k)
    elif who == "gilligan":                                   # black dress, a lace collar, a cross
        shape(c, [(-112, 330), (112, 330), (226, 1060), (-226, 1060)], g(0.06), 7, salt=902)
        for k in range(6):
            brush(c, [(-70 + k * 28, 360), (-104 + k * 42, 700), (-160 + k * 64, 1040)], 5, g(0.26), salt=903 + k)
        shape(c, [(-62, -40), (0, -22), (62, -40), (96, 34), (60, 58), (30, 48), (0, 66), (-30, 48), (-60, 58), (-96, 34)], g(0.92), 5, salt=909)
        for k in range(7):
            c.arc(-60 + k * 20, 30 + 8 * (k % 2), 4, 0, 7); c.set_source_rgb(*g(0.3)); c.fill()
        shape(c, [(-5, 90), (5, 90), (5, 170), (-5, 170)], g(0.85), 3, smooth=False, salt=910); shape(c, [(-24, 112), (24, 112), (24, 122), (-24, 122)], g(0.85), 3, smooth=False, salt=911)
    elif who == "chapman":                                    # a barber's white jacket, buttoned at the side
        shape(c, [(-60, -34), (0, -14), (60, -34), (70, 22), (0, 44), (-70, 22)], g(0.97), 5, salt=912)
        brush(c, [(70, 30), (84, 240), (80, 484)], 5, g(0.2), taper=0.05, salt=913)
        for k in range(5):
            c.arc(60, 76 + k * 88, 8, 0, 7); c.set_source_rgb(*g(0.25)); c.fill()
        shape(c, [(-128, 170), (-56, 170), (-58, 240), (-126, 240)], g(0.78), 4, smooth=False, salt=914)
        shape(c, [(-112, 120), (-72, 120), (-72, 178), (-112, 178)], g(0.12), 4, smooth=False, salt=915)
    elif who == "kiss":                                       # a tinsmith's leather apron
        shape(c, [(-84, 110), (84, 110), (118, 330), (140, 800), (-140, 800), (-118, 330)], g(0.13), 6, smooth=False, salt=916)
        for sx in (-1, 1):
            brush(c, [(sx * 78, 114), (sx * 66, 50), (sx * 44, 0)], 14, g(0.13), salt=917 + sx, taper=0.05)
        shape(c, [(-60, 400), (60, 400), (56, 520), (-56, 520)], g(0.20), 5, smooth=False, salt=919)
    elif who == "weidmann":                                   # a light double-breasted suit and a dark tie
        shape(c, [(-46, -30), (0, -8), (46, -30), (54, 60), (0, 200), (-54, 60)], g(0.96), 4, smooth=False, salt=1000)
        shape(c, [(-17, 6), (17, 6), (24, 60), (18, 220), (-18, 220), (-24, 60)], g(0.07), 4, smooth=False, salt=1001)
        for sx in (-1, 1):
            shape(c, [(sx * 44, -34), (sx * 92, 8), (sx * 118, 90), (sx * 74, 108), (sx * 96, 134), (sx * 16, 268), (sx * 4, 210)], g(0.74), 5, smooth=False, salt=1002 + sx)
        for k in range(2):
            for sx in (-1, 1):
                c.arc(sx * 46, 306 + k * 84, 10, 0, 7); c.set_source_rgb(*g(0.12)); c.fill()
        brush(c, [(10, 262), (26, 380), (20, 486)], 5, g(0.2), taper=0.05, salt=1004)
    elif who == "hahn":                                       # a dotted dress, a white collar and a bow
        shape(c, [(-112, 330), (112, 330), (214, 1010), (-214, 1010)], g(0.15), 7, salt=1010)
        r = random.Random(4)
        for k in range(16):
            for q in range(5):
                y = 100 + k * 56; w = 120 if y < 330 else 100 + (y - 330) * 0.15
                x = (q - 2 + 0.5 * (k % 2)) * w * 0.44
                if abs(x) < w and not (y < 190 and abs(x) < 70):
                    c.arc(x, y, 8, 0, 7); c.set_source_rgb(*g(0.82)); c.fill()
        shape(c, [(-104, 316), (104, 316), (108, 350), (-108, 350)], g(0.55), 4, smooth=False, salt=1011)
        shape(c, [(-62, -36), (0, -8), (62, -36), (104, 26), (52, 84), (0, 40), (-52, 84), (-104, 26)], g(0.97), 5, salt=1012)
        for sx in (-1, 1):
            shape(c, [(0, 58), (sx * 52, 34), (sx * 58, 92)], g(0.40), 4, smooth=False, salt=1013 + sx)
    elif who == "bateman":                                    # a long skirt, a shawl crossed over the chest
        shape(c, [(-122, 330), (122, 330), (246, 1060), (-246, 1060)], g(0.16), 7, salt=1020)
        for k in range(6):
            brush(c, [(-80 + k * 32, 360), (-116 + k * 46, 700), (-180 + k * 72, 1040)], 5, g(0.36), salt=1021 + k)
        for sx in (1, -1):
            shape(c, [(sx * 30, -50), (sx * 96, -6), (sx * 176, 80), (sx * 150, 210), (-sx * 40, 356), (-sx * 104, 330), (sx * 24, 160)], g(0.58 if sx > 0 else 0.68), 6, salt=1028 + sx)
            for k in range(4):
                brush(c, [(sx * (62 + k * 24), 10 + k * 16), (sx * (52 + k * 22), 140 + k * 14), (-sx * (30 - k * 22), 316 - k * 16)], 4, g(0.28), salt=1030 + k + sx)
        shape(c, [(-108, 322), (108, 322), (112, 352), (-112, 352)], g(0.9), 4, smooth=False, salt=1036)
    elif who == "butler":                                     # an open waistcoat, a knotted neckerchief, a belt
        for sx in (-1, 1):
            shape(c, [(sx * 66, 4), (sx * 142, 36), (sx * 168, 200), (sx * 144, 330), (sx * 150, 462), (sx * 58, 470), (sx * 40, 260)], g(0.14), 5, smooth=False, salt=1040 + sx)
        shape(c, [(-66, -40), (0, -14), (66, -40), (84, 14), (30, 44), (44, 128), (0, 96), (-40, 132), (-30, 44), (-84, 14)], g(0.30), 5, salt=1042)
        for k in range(6):
            c.arc(-50 + k * 20, 4 + 10 * (k % 2), 4, 0, 7); c.set_source_rgb(*g(0.95)); c.fill()
        shape(c, [(-150, 462), (150, 462), (152, 502), (-152, 502)], g(0.06), 5, smooth=False, salt=1043); shape(c, [(-26, 458), (26, 458), (26, 506), (-26, 506)], g(0.8), 4, smooth=False, salt=1044)
    elif who == "peete":                                      # a dark dress and two rows of pearls
        shape(c, [(-116, 330), (116, 330), (206, 1020), (-206, 1020)], g(0.10), 7, salt=1050)
        for k in range(5):
            brush(c, [(-66 + k * 33, 380), (-86 + k * 43, 700), (-130 + k * 65, 1000)], 5, g(0.34), salt=1051 + k)
        shape(c, [(-62, -20), (62, -20), (34, 90), (0, 150), (-34, 90)], g(0.80), 4, salt=1057)
        shape(c, [(-122, 316), (122, 316), (126, 372), (-126, 372)], g(0.30), 5, smooth=False, salt=1058)
        for m, (w, dp) in enumerate(((60, 74), (76, 176))):
            for k in range(13 + 6 * m):
                a = math.pi * k / (12 + 6 * m); c.arc(-math.cos(a) * w, -14 + math.sin(a) * dp, 9, 0, 7); c.set_source_rgb(*g(0.98)); c.fill_preserve(); c.set_source_rgb(*g(0.2)); c.set_line_width(3); c.stroke()
    elif who == "lehmann":                                    # a knitted jacket with pearl buttons over a dark dress
        shape(c, [(-132, 470), (132, 470), (212, 960), (0, 976), (-212, 960)], g(0.13), 7, smooth=False, salt=1300)
        for k in range(5):
            brush(c, [(-84 + k * 42, 500), (-104 + k * 52, 700), (-140 + k * 70, 940)], 5, g(0.32), salt=1301 + k)
        shape(c, [(-64, -36), (0, 6), (64, -36), (92, 20), (40, 70), (0, 44), (-40, 70), (-92, 20)], g(0.95), 5, salt=1307)
        shape(c, [(-128, 452), (128, 452), (130, 496), (-130, 496)], g(0.36), 5, smooth=False, salt=1308)
        brush(c, [(0, 60), (3, 260), (0, 470)], 6, g(0.12), taper=0.05, salt=1309)
        for k in range(5):
            c.arc(15, 112 + k * 80, 10, 0, 7); c.set_source_rgb(*g(0.98)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(4); c.stroke()
        for k in range(12):
            for sx in (-1, 1):
                brush(c, [(sx * 40, 100 + k * 30), (sx * 70, 104 + k * 30), (sx * 112, 98 + k * 30)], 3, g(0.30), salt=1310 + k + sx)
    elif who == "komaroff":                                   # a coachman's long coat, a fur collar, a rope for a belt
        shape(c, [(-168, 200), (-150, 40), (150, 40), (168, 200), (196, 960), (-196, 960)], g(0.15), 7, salt=1330)
        brush(c, [(20, 90), (34, 420), (26, 950)], 7, g(0.04), taper=0.05, salt=1331)
        for k in range(5):
            brush(c, [(-120 + k * 60, 470), (-134 + k * 67, 700), (-160 + k * 80, 940)], 6, g(0.34), salt=1332 + k)
        n = 22; r = random.Random(3)
        shape(c, [(math.cos(math.pi * 2 * k / n) * (150 + 14 * (k % 2)), 34 + math.sin(math.pi * 2 * k / n) * (76 + 12 * (k % 2))) for k in range(n)], g(0.32), 6, smooth=False, salt=1340)
        for k in range(26):
            a = r.uniform(0, 6.283); x, y = math.cos(a) * 118, 34 + math.sin(a) * 58; brush(c, [(x, y), (x + 9 * math.cos(a), y + 9), (x + 18 * math.cos(a), y + 20)], 5, g(r.choice((0.10, 0.60))), salt=1341 + k)
        for y in (386, 408):
            brush(c, [(-160, y), (0, y + 12), (160, y)], 13, g(0.66), taper=0.05, salt=1370 + y)
        brush(c, [(40, 404), (66, 470), (52, 548)], 13, g(0.66), taper=0.1, salt=1372)
    elif who == "leonski":                                    # an army shirt, the tie tucked in between two buttons
        shape(c, [(-15, 34), (15, 34), (24, 74), (16, 214), (-16, 214), (-24, 74)], g(0.22), 4, smooth=False, salt=1380)
        for sx in (-1, 1):
            shape(c, [(sx * 52, 150), (sx * 124, 146), (sx * 122, 236), (sx * 54, 240)], g(0.60), 5, smooth=False, salt=1381 + sx); shape(c, [(sx * 50, 146), (sx * 126, 142), (sx * 124, 172), (sx * 88, 186), (sx * 52, 176)], g(0.52), 4, smooth=False, salt=1383 + sx)
        shape(c, [(-152, 456), (152, 456), (152, 496), (-152, 496)], g(0.30), 5, smooth=False, salt=1386); shape(c, [(-24, 452), (24, 452), (24, 500), (-24, 500)], g(0.92), 4, smooth=False, salt=1387)
    elif who == "butcher":                                    # a heavy coat, the collar turned up
        shape(c, [(-160, 180), (-140, 40), (140, 40), (160, 180), (184, 900), (-184, 900)], g(0.12), 7, salt=1390)
        brush(c, [(16, 120), (30, 460), (24, 890)], 6, g(0.40), taper=0.05, salt=1391)
        for sx in (-1, 1):
            shape(c, [(sx * 4, 130), (sx * 34, 0), (sx * 78, -112), (sx * 132, -84), (sx * 136, 20), (sx * 92, 110)], g(0.22), 6, salt=1392 + sx); brush(c, [(sx * 80, -96), (sx * 112, -40), (sx * 98, 60)], 4, g(0.50), salt=1394 + sx)
            for k in range(3):
                c.arc(sx * 50 + 18, 200 + k * 110, 11, 0, 7); c.set_source_rgb(*g(0.45)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(4); c.stroke()
    elif who == "watson":                                     # a pale summer suit, a stiff collar, a narrow tie
        shape(c, [(-50, -36), (0, -14), (50, -36), (56, 14), (0, 30), (-56, 14)], g(0.98), 5, salt=1400)
        shape(c, [(-40, 20), (40, 20), (58, 250), (0, 330), (-58, 250)], g(0.40), 5, smooth=False, salt=1401)
        shape(c, [(-13, 14), (13, 14), (19, 60), (13, 180), (-13, 180), (-19, 60)], g(0.07), 4, smooth=False, salt=1402)
        for sx in (-1, 1):
            shape(c, [(sx * 42, -26), (sx * 90, 10), (sx * 112, 90), (sx * 70, 106), (sx * 92, 132), (sx * 18, 338), (sx * 40, 190)], g(0.80), 5, smooth=False, salt=1403 + sx)
        for k in range(2):
            c.arc(8, 370 + k * 74, 9, 0, 7); c.set_source_rgb(*g(0.14)); c.fill()
        shape(c, [(78, 168), (116, 160), (112, 126), (98, 146), (86, 122)], g(0.99), 4, smooth=False, salt=1406)
    elif who == "rowles":                                     # an open waistcoat, a dotted neckerchief, a belt
        for sx in (-1, 1):
            shape(c, [(sx * 58, 0), (sx * 138, 34), (sx * 160, 210), (sx * 142, 330), (sx * 146, 440), (sx * 66, 452), (sx * 46, 240)], g(0.20), 5, smooth=False, salt=1410 + sx)
        shape(c, [(-70, -44), (0, -16), (70, -44), (88, 12), (34, 46), (12, 120), (-10, 60), (-34, 46), (-88, 12)], g(0.88), 5, salt=1412)
        for k in range(7):
            c.arc(-60 + k * 20, 2 + 14 * (k % 2), 5, 0, 7); c.set_source_rgb(*g(0.10)); c.fill()
        shape(c, [(-150, 458), (150, 458), (152, 500), (-152, 500)], g(0.08), 5, smooth=False, salt=1413); shape(c, [(-30, 452), (30, 452), (30, 506), (-30, 506)], g(0.85), 4, smooth=False, salt=1414)
    elif who == "whitehall":                                  # a long oilskin coat, wet
        shape(c, [(-166, 180), (-146, 36), (146, 36), (166, 180), (206, 900), (-206, 900)], g(0.09), 7, salt=1420); brush(c, [(14, 100), (28, 460), (22, 890)], 6, g(0.42), taper=0.05, salt=1421)
        for sx in (-1, 1):
            shape(c, [(sx * 6, 104), (sx * 40, -20), (sx * 86, -76), (sx * 132, -40), (sx * 124, 50), (sx * 70, 118)], g(0.17), 6, salt=1422 + sx)
            for k in range(3):
                brush(c, [(sx * (70 + k * 32), 210 + k * 60), (sx * (76 + k * 33), 440), (sx * (92 + k * 34), 700 + k * 40)], 6, g(0.46 if k == 1 else 0.24), salt=1424 + k + sx)
        for k in range(4):
            shape(c, [(-14, 176 + k * 120), (44, 170 + k * 120), (44, 186 + k * 120), (-14, 194 + k * 120)], g(0.55), 4, smooth=False, salt=1430 + k)
    elif who == "dubois":                                     # evening clothes: a white front, a white bow, tails
        shape(c, [(-48, -34), (0, -10), (48, -34), (62, 40), (78, 300), (0, 372), (-78, 300), (-62, 40)], g(0.97), 5, smooth=False, salt=1440)
        for sx in (-1, 1):
            shape(c, [(sx * 46, -30), (sx * 96, 8), (sx * 126, 110), (sx * 92, 330), (sx * 30, 400), (sx * 66, 230)], g(0.22), 5, salt=1441 + sx); shape(c, [(0, 14), (sx * 50, -12), (sx * 54, 40)], g(0.86), 4, smooth=False, salt=1443 + sx)
        shape(c, [(-70, 330), (0, 380), (70, 330), (80, 420), (0, 452), (-80, 420)], g(0.88), 5, smooth=False, salt=1445)
        for k in range(3):
            c.arc(0, 90 + k * 76, 7, 0, 7); c.set_source_rgb(*g(0.10)); c.fill()
        brush(c, [(64, 366), (104, 412), (138, 380)], 5, g(0.95), taper=0.05, salt=1446)
    elif who == "mors":                                       # a white coat, a stethoscope
        shape(c, [(-44, -32), (0, -10), (44, -32), (52, 30), (0, 190), (-52, 30)], g(0.24), 5, smooth=False, salt=1450); shape(c, [(-14, 0), (14, 0), (18, 130), (0, 164), (-18, 130)], g(0.06), 4, smooth=False, salt=1451)
        for sx in (-1, 1):
            shape(c, [(sx * 42, -34), (sx * 96, 6), (sx * 112, 96), (sx * 70, 112), (sx * 10, 214), (sx * 34, 90)], g(0.86), 5, smooth=False, salt=1452 + sx); brush(c, [(sx * 58, -26), (sx * 84, 110), (sx * 34, 236)], 9, g(0.10), taper=0.03, salt=1454 + sx)
        brush(c, [(-34, 236), (-4, 268), (34, 236)], 9, g(0.10), taper=0.03, salt=1456); brush(c, [(0, 262), (10, 322), (-8, 372)], 9, g(0.10), taper=0.03, salt=1457)
        c.arc(-8, 388, 23, 0, 7); c.set_source_rgb(*g(0.62)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(7); c.stroke()
        shape(c, [(60, 300), (128, 300), (126, 384), (62, 384)], g(0.80), 4, smooth=False, salt=1458)
        for k in range(2):
            c.arc(14, 430 + k * 40, 7, 0, 7); c.set_source_rgb(*g(0.2)); c.fill()
    elif who == "morshunt":                                   # a corduroy jacket with horn buttons, a strap across the chest
        shape(c, [(-46, -32), (0, -8), (46, -32), (58, 40), (0, 150), (-58, 40)], g(0.92), 5, smooth=False, salt=1460); shape(c, [(-13, 2), (13, 2), (16, 108), (0, 134), (-16, 108)], g(0.10), 4, smooth=False, salt=1461)
        for k in range(12):
            x = -132 + k * 24
            if abs(x) > 60:
                brush(c, [(x, 90), (x * 0.96, 280), (x, 474)], 4, g(0.20), taper=0.05, salt=1462 + k)
        for sx in (-1, 1):
            shape(c, [(sx * 44, -34), (sx * 94, 8), (sx * 108, 88), (sx * 64, 104), (sx * 6, 180), (sx * 36, 80)], g(0.52), 5, smooth=False, salt=1475 + sx)
        for k in range(4):
            c.arc(14, 214 + k * 72, 11, 0, 7); c.set_source_rgb(*g(0.92)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(4); c.stroke()
        shape(c, [(-150, 60), (-116, 40), (150, 440), (118, 462)], g(0.10), 5, smooth=False, salt=1477)
    elif who == "boggia":                                     # a black waistcoat over a white shirt, a watch chain, a soft bow
        shape(c, [(-50, -36), (0, -12), (50, -36), (58, 20), (40, 180), (0, 230), (-40, 180), (-58, 20)], g(0.95), 5, smooth=False, salt=1480)
        for sx in (-1, 1):
            shape(c, [(sx * 48, -30), (sx * 104, 6), (sx * 118, 250), (sx * 112, 470), (sx * 4, 486), (sx * 4, 236), (sx * 44, 170)], g(0.11), 5, smooth=False, salt=1481 + sx); shape(c, [(0, 20), (sx * 58, -4), (sx * 74, 40), (sx * 40, 62)], g(0.24), 4, salt=1483 + sx); brush(c, [(sx * 6, 34), (sx * 26, 78), (sx * 20, 124)], 10, g(0.24), salt=1485 + sx)
        for k in range(4):
            c.arc(0, 262 + k * 56, 8, 0, 7); c.set_source_rgb(*g(0.72)); c.fill()
        brush(c, [(6, 316), (50, 372), (100, 330)], 6, g(0.92), taper=0.03, salt=1487)
    elif who == "mazurkiewicz":                               # an expensive pinstripe suit, a pale tie, a handkerchief
        for k in range(13):
            x = -144 + k * 24; brush(c, [(x, 70 + abs(x) * 0.1), (x * 0.95, 280), (x, 478)], 3, g(0.52), taper=0.03, salt=1600 + k)
        shape(c, [(-46, -32), (0, -8), (46, -32), (56, 60), (0, 250), (-56, 60)], g(0.97), 5, smooth=False, salt=1614); shape(c, [(-17, 4), (17, 4), (26, 70), (0, 240), (-26, 70)], g(0.55), 4, smooth=False, salt=1615)
        for k in range(5):
            brush(c, [(-20 + k * 1, 40 + k * 32), (18 - k * 3, 22 + k * 32)], 5, g(0.12), taper=0.05, salt=1616 + k)
        for sx in (-1, 1):
            shape(c, [(sx * 42, -36), (sx * 98, 4), (sx * 132, 96), (sx * 80, 108), (sx * 108, 136), (sx * 2, 300), (sx * 40, 90)], g(0.24), 6, smooth=False, salt=1622 + sx)
        shape(c, [(78, 160), (94, 138), (106, 156), (118, 136), (134, 162), (134, 178), (78, 178)], g(0.98), 4, smooth=False, salt=1625)
        for k in range(2):
            for sx in (-1, 1):
                c.arc(sx * 46, 332 + k * 78, 9, 0, 7); c.set_source_rgb(*g(0.85)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(4); c.stroke()
    elif who == "gohl":                                       # a heavy sea jacket over a wool sweater, two rows of brass buttons
        shape(c, [(-52, -66), (52, -66), (64, 10), (30, 150), (-30, 150), (-64, 10)], g(0.62), 6, smooth=False, salt=1630)
        for k in range(6):
            brush(c, [(-46 + k * 18, -60), (-48 + k * 19, -20), (-50 + k * 20, 10)], 4, g(0.28), taper=0.05, salt=1631 + k)
        for sx in (-1, 1):
            shape(c, [(sx * 50, -56), (sx * 116, -10), (sx * 152, 120), (sx * 88, 146), (sx * 12, 196), (sx * 44, 60)], g(0.19), 6, smooth=False, salt=1638 + sx)
            for k in range(4):
                c.arc(sx * 62, 216 + k * 76, 13, 0, 7); c.set_source_rgb(*g(0.90)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(5); c.stroke()
        brush(c, [(2, 194), (6, 340), (2, 486)], 5, g(0.35), taper=0.03, salt=1642)
    elif who == "matallana":                                  # a black three-piece suit, a striped tie, a folded paper in the pocket
        shape(c, [(-46, -34), (0, -8), (46, -34), (56, 30), (0, 180), (-56, 30)], g(0.96), 5, smooth=False, salt=1650); shape(c, [(-15, 2), (15, 2), (20, 110), (0, 160), (-20, 110)], g(0.20), 4, smooth=False, salt=1651)
        for k in range(4):
            brush(c, [(-16, 48 + k * 26), (16, 30 + k * 26)], 6, g(0.80), taper=0.05, salt=1652 + k)
        for sx in (-1, 1):
            shape(c, [(sx * 2, 176), (sx * 44, 100), (sx * 84, 130), (sx * 90, 450), (sx * 24, 486), (sx * 2, 440)], g(0.17), 5, smooth=False, salt=1656 + sx)
            shape(c, [(sx * 44, -36), (sx * 100, 6), (sx * 126, 100), (sx * 84, 116), (sx * 104, 140), (sx * 74, 300), (sx * 40, 90)], g(0.13), 6, smooth=False, salt=1658 + sx); brush(c, [(sx * 76, 300), (sx * 92, 400), (sx * 96, 484)], 6, g(0.34), taper=0.03, salt=1660 + sx)
        for k in range(4):
            c.arc(0, 222 + k * 56, 8, 0, 7); c.set_source_rgb(*g(0.8)); c.fill()
        brush(c, [(4, 282), (40, 332), (80, 296)], 6, g(0.92), taper=0.03, salt=1662); shape(c, [(112, 150), (150, 142), (156, 200), (118, 208)], g(0.95), 4, smooth=False, salt=1663)
    elif who == "pengli":                                     # the wide robe of a king, crossed over the chest, a sash
        shape(c, [(-76, -24), (-150, 30), (-206, 130), (-262, 420), (-272, 520), (-168, 548), (-148, 470), (-214, 1068), (214, 1068), (148, 470), (168, 548), (272, 520), (262, 420), (206, 130), (150, 30), (76, -24), (0, 60)], g(0.11), 7, smooth=False, salt=1670)
        for sx in (-1, 1):
            shape(c, [(sx * 168, 548), (sx * 272, 520), (sx * 270, 484), (sx * 160, 508)], g(0.84), 5, smooth=False, salt=1671 + sx); brush(c, [(sx * 150, 130), (sx * 166, 300), (sx * 150, 470)], 7, g(0.40), salt=1673 + sx)
            for q in range(3):                                # clouds woven into the cloth
                x, y = sx * (70 + 46 * (q % 2)), 620 + q * 130
                for a in (20, 34):
                    c.arc(x, y, a, 0.6 * q, 0.6 * q + 4.4); c.set_source_rgb(*g(0.62)); c.set_line_width(6); c.stroke()
        shape(c, [(-62, -34), (-30, -40), (26, 100), (4, 130)], g(0.88), 5, smooth=False, salt=1676); shape(c, [(62, -38), (30, -42), (-112, 290), (-72, 300)], g(0.92), 5, smooth=False, salt=1677)
        shape(c, [(-140, 286), (140, 286), (144, 356), (-144, 356)], g(0.74), 6, smooth=False, salt=1678); shape(c, [(-20, 356), (20, 356), (30, 660), (-30, 660)], g(0.70), 5, smooth=False, salt=1679); c.arc(0, 322, 24, 0, 7); c.set_source_rgb(*g(0.97)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(7); c.stroke()
        shape(c, [(-212, 1030), (212, 1030), (216, 1070), (-216, 1070)], g(0.84), 5, smooth=False, salt=1680)
    elif who == "anujka":                                     # a dark dress, a shawl, an apron with woven stripes
        shape(c, [(-124, 330), (124, 330), (226, 1060), (-226, 1060)], g(0.10), 7, salt=1690)
        shape(c, [(-96, 326), (96, 326), (150, 960), (-150, 960)], g(0.80), 6, smooth=False, salt=1691)
        for k in range(8):
            y = 400 + k * 72; w = 104 + k * 6.4; brush(c, [(-w, y), (0, y + 8), (w, y)], 15 if k % 2 else 7, g(0.14), taper=0.02, salt=1692 + k)
        for sx in (-1, 1):
            shape(c, [(sx * 30, -50), (sx * 92, 2), (sx * 166, 96), (sx * 160, 240), (sx * 46, 350), (-sx * 14, 392), (sx * 10, 150)], g(0.30 + 0.06 * (sx < 0)), 7, salt=1701 + sx)
            for k in range(6):
                x, y = sx * (160 - k * 29), 246 + k * 25; brush(c, [(x, y), (x - sx * 2, y + 22), (x, y + 46)], 5, g(0.55), salt=1704 + k + sx)
    elif who == "petiot":                                     # doctor: open coat over a dark waistcoat, bow tie
        shape(c, [(-34, 0), (34, 0), (62, 480), (-62, 480)], g(0.10), 6, smooth=False, salt=846)
        for sx in (-1, 1):
            shape(c, [(0, 22), (sx * 44, -4), (sx * 46, 46)], g(0.03), 4, smooth=False, salt=847 + sx)


def axe(c):
    c.save(); c.translate(196, 470); c.rotate(-0.16)
    shape(c, [(-13, -560), (13, -560), (16, 300), (-16, 300)], g(0.50), 6, smooth=False, salt=850)
    shape(c, [(-20, -540), (-20, -400), (60, -408), (150, -352), (176, -470), (150, -590), (60, -534)], g(0.80), 7, smooth=False, salt=851)
    shape(c, [(150, -590), (176, -470), (150, -352), (132, -470)], g(1.0), 4, smooth=False, salt=852)
    c.restore()


def man(c, who, x, y, s, q=0.0, glow=0.0, col=(1, 0, 0), tilt=0.0, legs=True, lit=False):
    """One of them. q 0 = blank stare, 1 = the grin. Always looking at you."""
    a = WHO[who]
    b = math.sin(I._time[0] * 1.7 + x * 0.01)
    c.save(); c.translate(x, y + 3 * b * s); c.scale(s, s)
    I.body(c, a, False, "down", -1, legs, 0.5 * glow, col)
    coat(c, who)
    if who == "axeman":
        axe(c); I.hand(c, 176 * 1.16, 476, 0.0, 0.62, 0.95, 1, 0.1, 5)
    c.translate(0, -70); c.rotate(tilt + 0.012 * math.sin(I._time[0] * 1.2 + x)); c.translate(0, -150)
    I.head(c, a, look=(0, 0), opn=1.12 + 0.40 * min(1, q), smile=0.0, brow=0.3 + 0.7 * min(1, q), glow=glow, col=col, eye_col=col if lit else None, shade=-1)
    if q > 0.02:
        c.save(); I.clip(c, [(x2 * 1.10, y2) for x2, y2 in I._outline(a)]); G.grin(c, min(1.12, q), col); c.restore()
    wear(c, who)
    if who in ("ripper", "axeman") and glow < 0.4:            # the hat keeps his face dark; the eyes don't care
        for sx in (-1, 1):
            I.eye(c, sx, a, (0, 0), 1.12, 0, None)
    c.restore()


def figure(c, id_, x, y, s, **k):
    if I.HIDE[0]:
        return
    if id_ in PAIRS:
        for who, dx, dy, q, tl in PAIRS[id_]:
            man(c, who, x + dx * s, y + dy * s, s * q, **{**k, "tilt": k.get("tilt", 0) + tl})
    else:
        man(c, id_, x, y, s, **k)


NECK, SIZE = 912, 0.76
LOW = 130                                                     # the whole picture sits lower: TikTok covers the top 250 px


# ------------------------------------------------------------------ the cells
def _paint(fn, w=CW, kw=None):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, H)
    fn(cairo.Context(s)); s.flush()
    m = np.frombuffer(s.get_data(), np.uint8).reshape(H, w, 4).copy()
    return plate.engrave(m, 0, **(kw or dict(ang=0.34, pitch=9.0)))


def cell(c, name, k):
    r = random.Random(k + 3)
    c.set_source_rgb(*g(0.20)); c.paint()
    for q in range(17):                                       # blocks of stone
        y = 440 + q * 84
        for p in range(-1, 4):
            x = p * 200 + (q % 2) * 100
            shape(c, [(x + 4, y + 4), (x + 196, y + 4), (x + 196, y + 80), (x + 4, y + 80)], g(0.24 + r.uniform(-0.06, 0.06)), 4, smooth=False, salt=k * 90 + q * 5 + p)
    gr = cairo.LinearGradient(0, 560, 0, FLOOR)
    for a, v in ((0, 0.05), (0.5, 0.15), (1, 0.09)):
        gr.add_color_stop_rgb(a, v, v, v)
    I.trace(c, [(62, FLOOR), (62, 640), (120, 572), (300, 546), (480, 572), (538, 640), (538, FLOOR)]); c.set_source(gr); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(16); c.stroke()
    for n, x in enumerate((110, 490)):                         # tally marks
        for q in range(3):
            for m in range(4):
                brush(c, [(x + m * 9 - 14, 760 + q * 70), (x + m * 9 - 12, 800 + q * 70)], 4, g(0.42), salt=n * 20 + q * 5 + m)
            brush(c, [(x - 20, 794 + q * 70), (x + 18, 766 + q * 70)], 4, g(0.42), salt=60 + n * 9 + q)
    shape(c, [(-10, FLOOR), (CW + 10, FLOOR), (CW + 10, H + 10), (-10, H + 10)], g(0.17), 9, smooth=False, salt=k)
    for q in range(5):
        brush(c, [(q * 150 - 20, FLOOR + 4), (q * 150 - 60, H)], 5, g(0.05), salt=q)
    shape(c, [(70, 446), (530, 446), (530, 530), (70, 530)], g(0.55), 7, smooth=False, salt=700 + k)
    for x in (88, 512):
        c.arc(x, 488, 7, 0, 7); c.set_source_rgb(*g(0.1)); c.fill()
    K.text(c, name, 300, 512, 62 if len(name) < 13 else 52, g(0.03), "Anton", bold=False)


def bars(c):
    for q in range(7):
        x = 86 + q * 71.4
        shape(c, [(x - 11, 540), (x + 11, 540), (x + 11, FLOOR + 6), (x - 11, FLOOR + 6)], g(0.44), 6, smooth=False, salt=880 + q)
        brush(c, [(x - 4, 560), (x - 4, 1100), (x - 4, 1700)], 4, g(0.85), salt=890 + q, taper=0.1)
    for y in (700, 1180, 1660):
        shape(c, [(66, y - 13), (534, y - 13), (534, y + 13), (66, y + 13)], g(0.36), 6, smooth=False, salt=897 + y)


def row():
    """(closed cells side by side, empty cells side by side, one gate)."""
    if "row" not in _M:
        I.boil(0)
        gate = _paint(bars)
        full, bare = [], []
        for k, n in enumerate(ROW):
            b = _paint(lambda c: cell(c, NAMES[n], k), kw=dict(ang=0.30, pitch=14, calm=1.0))
            b = b[:, :, :3] if b.ndim == 3 and b.shape[2] >= 3 else b
            f = _paint(lambda c: figure(c, n, 300, NECK, SIZE))
            sh = cv2.GaussianBlur(f[:, :, 3], (0, 0), 16)[:, :, None]
            full.append(over(over(b * (1 - 0.6 * sh), f), gate)); bare.append(b)
        _M["row"] = (np.concatenate(full, 1).astype(np.float32), np.concatenate(bare, 1).astype(np.float32), gate)
    return _M["row"]


def lamp(c, sw, lit=1.0, col=(1, 1, 1)):
    """A tin lamp on a wire, swinging."""
    c.save(); c.translate(540, -330); c.rotate(sw)
    brush(c, [(0, -100), (2, 200), (0, 640)], 7, g(0.4), taper=0.02)
    shape(c, [(-26, 610), (26, 610), (34, 650), (118, 706), (-118, 706), (-34, 650)], g(0.30), 7, smooth=False, salt=901)
    if lit > 0:
        c.arc(0, 716, 30, 0, 7); c.set_source_rgba(*(0.5 + 0.5 * v for v in col), lit); c.fill()
    c.restore()


def cone(sw, wide=430, floor_=0.24):
    """What the lamp reaches."""
    key = (round(sw, 3), wide)
    yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32) * 8
    cx = 540 - math.sin(sw) * (yy + 260)
    w = wide * (0.50 + 0.62 * yy / H)
    a = np.exp(-((xx - cx) / w) ** 2 * 1.5) * np.clip((yy - 330) / 110, 0, 1) * (1.50 - 0.45 * yy / H)
    return cv2.resize(floor_ + (1 - floor_) * a, (W, H))[:, :, None]


# ------------------------------------------------------------------ time
def gone(t):
    """Cells still to go before he is under the lamp."""
    v = 6.5
    b = STOP - 1.5
    if t < b:
        return v * (b - t) + gone(b)
    if t < STOP:
        u = (t - b) / (STOP - b)
        return v * (STOP - b) / 3.4 * (1 - u) ** 3.4
    s = t - STOP
    return -0.05 * math.exp(-s * 9) * math.sin(s * 26)


def picture(id_, back, n=1, dn=0.0, open_=False, src=None):
    """The row with cell `id_` shifted `back` cells to the right of the lamp. n, dn: motion blur."""
    full, bare, gate = row()
    a = bare if src == "bare" else full
    L = a.shape[1]
    x = ROW.index(id_) * CW + 300 - 540
    out = np.zeros((H, W, 3), np.float32)
    for k in range(n):
        i = int(round(x - (back + dn * k / n) * CW)) % L
        out += a[:, i:i + W] if i + W <= L else np.concatenate([a[:, i:], a[:, :i + W - L]], 1)
    return out / n


def sway(t):
    return 0.045 * math.sin(t * 2.6) + 0.02 * math.sin(t * 4.1)


def words(f, items):
    a4 = np.dstack([f, np.full((H, W), 255, np.uint8)])
    sf = cairo.ImageSurface.create_for_data(memoryview(bytearray(a4.tobytes())), cairo.FORMAT_ARGB32, W, H, W * 4)
    c = cairo.Context(sf)
    for txt, y, size, col, u in items:
        c.save(); c.translate(540, y); c.scale(u, u)
        K.text(c, txt, 0, 0, size, col, "Anton", bold=False, outline=max(16, size * 0.18), ink=(0, 0, 0)); c.restore()
    return noir.arr(sf)[:, :, :3]


WHITE = (0.99, 0.99, 0.99)


def warp(f, z, dx=0, dy=0, ro=0.0, at=(540, 960)):
    M = cv2.getRotationMatrix2D(at, math.degrees(ro), z); M[:, 2] += (dx, dy)
    return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def live(key, fn, pitch=9.0):
    if _L.get("k") != key:
        _L.update(k=key, im=G.layer(fn, dict(ang=0.34, pitch=pitch)))
    return _L["im"]


def spin(s, t, d, i):
    """1: the row slides past."""
    sp = abs(gone(t) - gone(t + 1 / FPS))
    f = picture(s["id"], -gone(t), int(min(10, max(1, sp * 26))), sp * 0.55)
    sw = sway(t) + 0.05 * min(1, sp * 4) * math.sin(t * 9)
    f = f * cone(sw)
    I.boil(int(t * 15) / 15)
    f = over(f, G.layer(lambda c: lamp(c, sw), dict(ang=0.3, pitch=9.0)))
    q = random.Random(i // 2)
    f = noir.u8(np.clip(f, 0, 1))
    j = 5 * min(1, sp * 5)
    f = noir.finish(warp(f, 1.02 + 0.02 * ease(t / STOP), q.uniform(-j, j), LOW + 46 + q.uniform(-j, j)), i)
    red = tuple(0.15 + 0.85 * v for v in (0.95, 0.10, 0.06))
    return words(f, [("SERIAL KILLERS", 484, 128, red, 1), ("ONE OF THESE", 356, 88, WHITE, 1), ("IS AFTER YOU.", 588, 88, WHITE, 1)])


def name(s, t, d, i):
    """2: the lamp turns his colour, the gate goes up, he is smiling. The camera goes to him."""
    col = np.float32(s["color"][::-1])
    td = int(t * 15 + 1e-6) / 15
    I.boil(td)
    z = 1 + 0.62 * ease((t - 0.10) / 0.75) + 0.05 * t / d
    up = 1 - math.exp(-max(0, t - 0.30) * 13) * math.cos(max(0, t - 0.30) * 20) if t > 0.30 else 0.0
    fl = 0.25 if (0.0 < t < 0.30 and int(t * 30) % 5 < 2) else 1.0
    at = (540, 800)
    dy = LOW + 90 * ease((t - 0.1) / 0.75)
    y1 = at[1] + (NECK - at[1]) * z + dy
    bg = picture(s["id"], 0, src="bare")
    side = picture(s["id"], 0)
    m = np.zeros((1, W, 1), np.float32); m[:, 240:840] = 1    # only his cell is open; the others are still behind bars
    bg = side * (1 - m) + bg * m
    bg = warp(bg * cone(sway(t), 330, 0.07), z, 0, dy, 0, at)
    on = ease(t / 0.12)
    yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32) * 8
    halo = cv2.resize(np.exp(-(((xx - 540) ** 2 + ((yy - 900) * 0.8) ** 2) / 560 ** 2)), (W, H))[:, :, None]
    bg = bg * (1 - 0.35 * on) + (bg.max(2, keepdims=True) * 0.9 + 0.10) * halo * on * col * 0.95
    him = live((s["id"], "n", td), lambda c: figure(c, s["id"], 540, y1, SIZE * z, q=up, glow=0.85 * on, col=s["color"], lit=True, tilt=0.05 * up))
    sh = cv2.GaussianBlur(cv2.resize(him[:, :, 3], (W // 4, H // 4)), (0, 0), 7)
    f = over(bg * (1 - 0.65 * cv2.resize(sh, (W, H)))[:, :, None], him)
    g_ = 1.0 - ease(t / 0.38)                                 # the gate
    if g_ > 0.01:
        gate = row()[2]
        full = np.zeros((H, W, 4), np.float32); full[:, 240:840] = gate
        full = np.roll(full, -int(1200 * (1 - g_)), 0)
        if g_ < 1:
            full[H - int(1200 * (1 - g_)):] = 0
        f = over(f, warp(full, z, 0, dy, 0, at))
    f = f * fl
    q = random.Random(i // 2)
    e = math.exp(-t * 7)
    f = noir.u8(np.clip(f, 0, 1))
    f = noir.finish(warp(f, 1.02 + 0.05 * e, q.uniform(-30, 30) * e, 46 * e * math.cos(t * 40)), i)
    if t < 0.07:
        f = cv2.addWeighted(f, 0.5, np.full_like(f, 235), 0.5, 0)
    u = 1 + 0.35 * math.exp(-t * 14)
    c2 = tuple(0.15 + 0.85 * v for v in s["color"])
    it = [(s["last"], 482, 136 if len(s["last"]) < 8 else 126, c2, u), (s["first"], 345, 68, WHITE, u)]
    if t > s.get("where_at", 0.85):
        it.append((s["where"], 1470, 74, WHITE, 1 + 0.3 * math.exp(-(t - s.get("where_at", 0.85)) * 14)))
    return words(f, it)


def cooked(s, t, d, i):
    """3: the light fails. Every time it comes back he is closer."""
    col = np.float32(s["color"][::-1])
    td = int(t * 15 + 1e-6) / 15
    I.boil(td + 40)
    stage = 0 if t < COOK * 0.46 else 1 if t < COOK else 2
    t0 = (0.0, COOK * 0.46, COOK)[stage]
    v = t - t0
    dark = stage < 2 and ((0.0, COOK * 0.46, COOK)[stage + 1] - t) < 0.10
    size = (1.30, 1.85, 2.75)[stage] * (1 + 0.035 * v)
    if s["id"] in PAIRS:
        size *= (0.95, 0.86, 0.72)[stage]
    ny = (1120, 1220, 1440 if s["id"] not in PAIRS else 1290)[stage]
    bg = picture(s["id"], 0, src="bare")
    bg = warp(bg * cone(0, 420, 0.05), (1.7, 1.9, 2.3)[stage], 0, 120, 0, (540, 800))
    bg = cv2.GaussianBlur(cv2.resize(bg, (W // 4, H // 4)), (0, 0), (1.2, 2.5, 5)[stage]); bg = cv2.resize(bg, (W, H))
    k = (0.55, 0.75, 1.25)[stage]
    bg = bg * 0.5 + (bg.max(2, keepdims=True) * 0.8 + 0.07) * col * k
    r = random.Random(i)
    j = (0.0, 2.0, 9.0 * math.exp(-v * 2.2) + 2)[stage]
    him = live((s["id"], "c", td), lambda c: figure(c, s["id"], 540, ny, size, q=1.0 + 0.10 * (stage == 2), glow=1.0, col=s["color"], lit=True, tilt=(0.05, -0.09, 0.03)[stage], legs=False),
               (9.0, 9.5, 11.0)[stage])
    f = over(bg, him)
    if stage < 2 and r.random() < 0.18:
        f = f * 0.45
    if dark:
        f = f * 0.02
    f = noir.u8(np.clip(f, 0, 1))
    e = math.exp(-v * 9) if stage else 0
    f = noir.finish(warp(f, 1.02 + 0.10 * e, r.uniform(-j, j), r.uniform(-j, j), 0.004 * j * r.uniform(-1, 1)), i)
    c2 = tuple(0.15 + 0.85 * q for q in s["color"])
    it = [("YOU ARE ABSOLUTELY" if t > COOK * 0.46 else "YOU ARE", 1335, 72, WHITE, 1)] if t > 0.06 else []
    if stage == 2:
        it.append(("COOKED.", 1500, 176, c2, 1 + 0.4 * math.exp(-v * 15)))
    f = words(f, it)
    left = d - t
    if left < 0.12:
        f = (f * 0.0).astype(np.uint8)
    return f


GO = 0.7                                                      # the row starts to move again


def closing(s, t, d, i):
    """The end: his cell is open and empty. Then the row starts to move again."""
    a = 8.5 / max(0.5, d - GO)
    sp = a * max(0.0, t - GO) / FPS
    off = 0.5 * a * max(0.0, t - GO) ** 2
    full, bare, _ = row()
    k = ROW.index(s["id"])
    if "open" not in _M or _M["open"][0] != k:
        x = full.copy(); x[:, k * CW:(k + 1) * CW] = bare[:, k * CW:(k + 1) * CW]; _M["open"] = (k, x)
    keep, _M["row"] = _M["row"], (_M["open"][1], bare, _)
    try:
        f = picture(s["id"], -off, int(min(10, max(1, sp * 26))), -sp * 0.55)
    finally:
        _M["row"] = keep
    sw = sway(t) + 0.10 * math.exp(-t * 0.8) * math.sin(t * 5)
    f = f * cone(sw)
    I.boil(int(t * 15) / 15)
    f = over(f, G.layer(lambda c: lamp(c, sw), dict(ang=0.3, pitch=9.0)))
    fl = 0.3 if t < 0.35 and int(t * 30) % 4 < 2 else 1.0
    return noir.finish(warp(noir.u8(np.clip(f * fl, 0, 1)), 1.02, 0, LOW), i)


# ------------------------------------------------------------------ sound
def _clanks(o, pos, d, db):
    """One iron clank for every cell that goes by."""
    c = dread.tape("chain", 1.0)[:int(0.16 * dread.SR)] if (dread.DIR / "chain.ogg").exists() else dread.tape("thunk", 1.2)[:int(0.12 * dread.SR)]
    c = dread.filt(c / np.abs(c).max() * dread.env(len(c), 0.001, 0.10), lo=250)
    t2 = dread.tape("thunk", 1.0)[:int(0.12 * dread.SR)]; t2 = t2 / np.abs(t2).max() * dread.env(len(t2), 0.001, 0.09)
    n = min(len(c), len(t2)); c = c[:n] * 0.6 + t2[:n]
    last = None
    for k in range(int(d * 1000)):
        q = math.floor(pos(k / 1000) * 2 + 0.5)
        if last is not None and q != last:
            dread.add(o, dread.lv(c, db), k / 1000)
        last = q


def sound_spin(d):
    keep = G.STOP, G.BRAKE
    G.STOP, G.BRAKE = STOP, STOP - 1.0
    try:
        o = G.sound_spin(d, ticks=False)
    finally:
        G.STOP, G.BRAKE = keep
    _clanks(o, gone, STOP, -22)
    o *= 0.45                                                 # his first words come first (12/30: most viewers left after one second)
    o[int((STOP - 0.10) * dread.SR):] = 0
    return o


def sound_name(d):
    o = G.sound_land(d + G.DIVE + 0.01)                       # the crash; its second stroke lands exactly as the light fails
    dread.add(o, dread.one("creak"), 0.05, 0.8)
    return o


def sound_cooked(d):
    SR = dread.SR
    o = np.zeros((int((d + 1.5) * SR), 2), np.float32)
    for at, db in ((COOK * 0.46 - 0.10, -20), (COOK - 0.10, -18)):      # the lamp dies
        y = dread.tape("snap", 0.7)[:int(0.2 * SR)]
        dread.add(o, dread.lv(y * dread.env(len(y), 0.001, 0.12), db), at)
    x = G.sound_land(max(0.6, d - COOK) + G.DIVE)[:int((d + 1.0 - COOK) * SR)]
    f = int(0.5 * SR); x[-f:] *= np.linspace(1, 0, f)[:, None]
    dread.add(o, x * 0.9, COOK)
    return o


def sound_end(d):
    o = np.zeros((int(d * dread.SR), 2), np.float32)
    a = 8.5 / max(0.5, d - GO)
    dread.add(o, dread.one("creak"), 0.1, 0.9)
    _clanks(o, lambda t: 0.5 * a * max(0.0, t - GO) ** 2, d, -24)
    return o[:int(d * dread.SR)]


# ------------------------------------------------------------------ into an episode
def opening(s, line, say):
    """Recordings: 00_0.ogg = whispered "One of these serial killers is after you." (voice/hunt/whisper/after.ogg), 01_* = name, place, year, 02_0 = "You are absolutely cooked." """
    if s["id"] not in ROW:                                    # somebody new gets one of the nine cells
        ROW[sum(map(ord, s["id"])) % len(ROW)] = s["id"]
    return [dict(line="One of these serial killers is after you.", nocap=True, raw=lambda t, d, i: spin(s, t, d, i), sound=sound_spin, ends_at=STOP, lift=2.6, music_from=2, music_at=2),
            dict(line=line, say=say, nocap=True, raw=lambda t, d, i: name(s, t, d, i), sound=sound_name, wait=0.10, gap=[0.18, 0.12], pause=0.22),
            dict(line="You are absolutely cooked.", nocap=True, raw=lambda t, d, i: cooked(s, t, d, i), sound=sound_cooked, wait=0.0, pause=0.75)]


def ending(s, line, say, ov):
    return dict(line=line, say=say, raw=lambda t, d, i: closing(s, t, d, i), sound=sound_end, over=ov, min_dur=2.9)


if __name__ == "__main__":
    import json
    from pathlib import Path
    s = json.loads((Path(__file__).parent / f"episodes/scripts/{sys.argv[3]}.json").read_text())["hunt"]
    F = []
    if s["id"] not in ROW:
        ROW[sum(map(ord, s["id"])) % len(ROW)] = s["id"]
    for a in sys.argv[4:]:
        fn, t, d = (name, a[1:], 4.2) if a[0] == "n" else (cooked, a[1:], 2.4) if a[0] == "c" else (closing, a[1:], 4.0) if a[0] == "e" else (spin, a, STOP)
        F.append(fn(s, float(t), d, int(float(t) * FPS)))
    cv2.imwrite(sys.argv[2], cv2.resize(np.hstack(F), None, fx=0.4, fy=0.4, interpolation=cv2.INTER_AREA))
