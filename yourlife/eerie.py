"""Dark / eerie add-ons for the yourlife cartoon kit: night sets, glowing things, meters, coffins, hills, a search bar.

Importing this module registers everything into sets.BACKGROUNDS / sets.PROPS, so scripts can use them by name.
Same flat style as the kit (navy ink, mitten hands), but colder colours and lots of shadow.
"""
import math
import random

import cairocffi as cairo

from . import kit as K, sets as S
from .kit import rgb, paint, line, rrect, ellipse, poly, blob, text

W, H = K.W, K.H
G = S.GROUND
GLOW = "#6EE7FF"


def _grad_rect(ctx, x, y, w, h, stops, vertical=True):
    g = cairo.LinearGradient(x, y, x, y + h) if vertical else cairo.LinearGradient(x, y, x + w, y)
    for off, col, *a in stops:
        g.add_color_stop_rgba(off, *rgb(col), a[0] if a else 1.0)
    ctx.rectangle(x, y, w, h)
    ctx.set_source(g)
    ctx.fill()


def glow(ctx, x, y, r, col=GLOW, a=0.7, t=0.0, pulse=True):
    k = 1.0 + (0.08 * math.sin(t * 5.0) if pulse else 0)
    g = cairo.RadialGradient(x, y, 0, x, y, r * k)
    c = rgb(col)
    g.add_color_stop_rgba(0, *c, a)
    g.add_color_stop_rgba(0.35, *c, a * 0.45)
    g.add_color_stop_rgba(1, *c, 0)
    ctx.save()
    ctx.set_operator(cairo.OPERATOR_ADD)
    ctx.arc(x, y, r * k, 0, 2 * math.pi)
    ctx.set_source(g)
    ctx.fill()
    ctx.restore()


def _sky(ctx, night):
    if night:
        _grad_rect(ctx, 0, 0, W, G, [(0, "#070B18"), (0.7, "#14203A"), (1, "#1E2C46")])
        rnd = random.Random(5)
        for _ in range(70):
            ellipse(ctx, rnd.uniform(0, W), rnd.uniform(0, G * 0.55), 2.2, 2.2)
            paint(ctx, "#DDE6FF", 0, alpha=rnd.uniform(0.3, 0.9))
        ellipse(ctx, 830, 260, 56, 56)
        paint(ctx, "#E9E4D0", 0, alpha=0.9)
    else:
        _grad_rect(ctx, 0, 0, W, G, [(0, "#8C8F8A"), (0.6, "#C2B49A"), (1, "#D8C7A4")])


def _ground(ctx, col, col2):
    _grad_rect(ctx, 0, G - 160, W, H - G + 160, [(0, col), (1, col2)])


# ------------------------------------------------------------------ backgrounds
def bg_junkyard(ctx, t, night=False, glow_at=None, **_):
    _sky(ctx, night)
    dim = 0.45 if night else 1.0
    # corrugated fence
    ctx.rectangle(0, 900, W, 300)
    paint(ctx, rgb("#7B6F63", dim), 0)
    for x in range(0, W, 36):
        line(ctx, [(x, 900), (x, 1200)], rgb("#5D534A", dim), 4)
    line(ctx, [(0, 900), (W, 900)], K.INK, 6)
    _ground(ctx, rgb("#6E5E4B", dim), rgb("#4A3E32", dim))
    rnd = random.Random(11)
    for px, py, s in ((170, 1240, 1.0), (880, 1210, 1.2), (520, 1150, 0.7)):     # scrap piles
        pts = [(px - 230 * s, py + 60)]
        for k in range(9):
            pts.append((px - 230 * s + k * 57 * s, py - rnd.uniform(60, 190) * s))
        pts.append((px + 230 * s, py + 60))
        poly(ctx, pts)
        paint(ctx, rgb("#7A6A5C", dim), 6)
        for k in range(6):          # bits of junk
            jx, jy = px + rnd.uniform(-160, 160) * s, py - rnd.uniform(10, 120) * s
            rrect(ctx, jx, jy, rnd.uniform(30, 90) * s, rnd.uniform(14, 40) * s, 4)
            paint(ctx, rgb(rnd.choice(["#9A4F2E", "#6F7A80", "#B9A27A", "#4F5A63"]), dim), 4)
    for tx, ty in ((80, 1380), (150, 1420), (960, 1390)):       # tyres
        ellipse(ctx, tx, ty, 62, 30)
        paint(ctx, rgb("#24211F", dim), 6)
        ellipse(ctx, tx, ty, 26, 12)
        paint(ctx, rgb("#5B4E42", dim), 4)
    if night and glow_at:
        glow(ctx, glow_at[0], glow_at[1], 520, GLOW, 0.55, t)


def bg_room(ctx, t, glow_amt=0.0, glow_x=540, glow_y=1180, night=True, **_):
    wall = "#2C3A4A" if night else "#B9A88E"
    _grad_rect(ctx, 0, 0, W, G, [(0, rgb(wall, 0.7)), (1, wall)])
    # window
    rrect(ctx, 640, 330, 300, 360, 8)
    paint(ctx, "#0B1428" if night else "#9CC3D8", 8)
    line(ctx, [(790, 330), (790, 690)], K.INK, 6)
    line(ctx, [(640, 510), (940, 510)], K.INK, 6)
    if night:
        ellipse(ctx, 870, 400, 26, 26)
        paint(ctx, "#E9E4D0", 0, alpha=0.8)
    # picture frame + shelf
    rrect(ctx, 170, 420, 210, 170, 6)
    paint(ctx, "#6B5A44", 7)
    rrect(ctx, 195, 445, 160, 120, 4)
    paint(ctx, "#8FA7B0", 4)
    _ground(ctx, "#5A4A3C", "#3E3229")
    line(ctx, [(0, G - 160), (W, G - 160)], K.INK, 6)
    # table
    rrect(ctx, 300, 1200, 480, 36, 6)
    paint(ctx, "#7A5A3A", 6)
    for lx in (340, 740):
        rrect(ctx, lx - 14, 1236, 28, 220, 4)
        paint(ctx, "#6A4C30", 5)
    if glow_amt > 0:
        glow(ctx, glow_x, glow_y, 900 * glow_amt, GLOW, 0.5 * glow_amt, t)


def bg_floor(ctx, t, dust=True, child_gone=False, **_):
    """Looking down at a concrete floor with glowing dust smeared on it."""
    _grad_rect(ctx, 0, 0, W, H, [(0, "#3A4148"), (1, "#22282E")])
    rnd = random.Random(3)
    for _ in range(40):         # concrete speckle
        ellipse(ctx, rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(3, 9), rnd.uniform(2, 6))
        paint(ctx, "#4D555C", 0, alpha=0.6)
    for y in (480, 1080, 1680):
        line(ctx, [(0, y), (W, y + 40)], "#1A1F24", 5)
    if dust:
        rnd = random.Random(8)
        for _ in range(26):
            x, y = 540 + rnd.gauss(0, 230), 980 + rnd.gauss(0, 260)
            r = rnd.uniform(20, 70)
            glow(ctx, x, y, r * 2.4, GLOW, 0.5, t + rnd.random() * 6)
            ellipse(ctx, x, y, r * 0.5, r * 0.3)
            paint(ctx, "#C9FBFF", 0, alpha=0.8)
    if child_gone:              # a half-eaten egg left on the floor
        p_egg(ctx, t, x=640, y=1240, scale=1.3, bitten=True)


def bg_hospital(ctx, t, **_):
    _grad_rect(ctx, 0, 0, W, G, [(0, "#8FA79A"), (1, "#B5C6B8")])
    for x in range(0, W, 120):
        line(ctx, [(x, 0), (x, G - 160)], "#9DB2A5", 3)
    rrect(ctx, 120, 260, 200, 260, 6)       # notice board
    paint(ctx, "#E9E2CF", 6)
    for k in range(5):
        line(ctx, [(150, 310 + k * 40), (290, 310 + k * 40)], "#9C9483", 5)
    ellipse(ctx, 860, 330, 80, 80)          # clock
    paint(ctx, "#F4F1EA", 7)
    line(ctx, [(860, 330), (860, 280)], K.INK, 6)
    line(ctx, [(860, 330), (900, 340)], K.INK, 6)
    _ground(ctx, "#C9C3B4", "#A39C8C")
    line(ctx, [(0, G - 160), (W, G - 160)], K.INK, 6)
    rrect(ctx, 520, 1080, 520, 240, 10)     # counter
    paint(ctx, "#E4DED0", 7)


def bg_stadium(ctx, t, **_):
    _grad_rect(ctx, 0, 0, W, 700, [(0, "#0C1222"), (1, "#26324A")])
    for fx in (120, 960):                   # floodlights
        line(ctx, [(fx, 700), (fx, 180)], "#1A1E28", 14)
        rrect(ctx, fx - 70, 130, 140, 70, 8)
        paint(ctx, "#F6F1DA", 6)
        glow(ctx, fx, 165, 300, "#FFF4C8", 0.35, t, pulse=False)
    for k in range(7):                      # bleachers
        y = 700 + k * 70
        ctx.rectangle(0, y, W, 70)
        paint(ctx, rgb("#5A6478", 0.6 + 0.06 * k), 0)
        line(ctx, [(0, y), (W, y)], K.INK, 4)
    K.crowd(ctx, 0, W, 760, rows=5, scale=0.32, color="#1F2533", seed=4, t=t)
    _grad_rect(ctx, 0, 1190, W, H - 1190, [(0, "#2F5A38"), (1, "#1E3D25")])
    line(ctx, [(0, 1190), (W, 1190)], K.INK, 6)
    # long queues of people waiting to be scanned
    for row, y in enumerate((1290, 1380)):
        K.crowd(ctx, -40 + row * 30, W + 40, y, rows=1, scale=0.42, color="#141821", seed=9 + row, t=t)


def bg_cemetery(ctx, t, **_):
    _grad_rect(ctx, 0, 0, W, G, [(0, "#3B2C3E"), (0.6, "#7A5A5E"), (1, "#B08668")])
    ctx.rectangle(0, 980, W, 140)           # wall
    paint(ctx, "#8E8579", 6)
    for x in range(0, W, 90):
        line(ctx, [(x, 980), (x, 1120)], "#7A7166", 3)
    _ground(ctx, "#5C5A44", "#3C3B2C")
    rnd = random.Random(6)
    for k in range(9):                      # headstones + crosses
        x = 70 + k * 120 + rnd.uniform(-20, 20)
        y = 1240 + rnd.uniform(-30, 30)
        if k % 3 == 1:
            rrect(ctx, x - 10, y - 120, 20, 130, 3)
            paint(ctx, "#B9B2A6", 5)
            rrect(ctx, x - 40, y - 95, 80, 18, 3)
            paint(ctx, "#B9B2A6", 5)
        else:
            ctx.new_sub_path()
            ctx.arc(x, y - 70, 38, math.pi, 2 * math.pi)
            ctx.line_to(x + 38, y + 10)
            ctx.line_to(x - 38, y + 10)
            ctx.close_path()
            paint(ctx, "#A8A196", 5)


def bg_street(ctx, t, demolished=(), **_):
    _grad_rect(ctx, 0, 0, W, G, [(0, "#7E8C99"), (1, "#C7C2B2")])
    _ground(ctx, "#7D7466", "#5D564B")
    cols = ["#D9B38C", "#A9C2B0", "#E3D6B5", "#C99A8A"]
    for k, x in enumerate((20, 290, 560, 830)):
        if k in demolished:                 # rubble
            rnd = random.Random(k)
            for _ in range(14):
                rx, ry = x + rnd.uniform(0, 230), 1260 + rnd.uniform(-40, 30)
                poly(ctx, [(rx, ry), (rx + rnd.uniform(30, 60), ry - rnd.uniform(10, 40)),
                           (rx + rnd.uniform(50, 90), ry + 10)])
                paint(ctx, rnd.choice(cols + ["#8A8378"]), 5)
            continue
        rrect(ctx, x, 980, 230, 300, 4)
        paint(ctx, cols[k], 6)
        poly(ctx, [(x - 15, 990), (x + 115, 890), (x + 245, 990)])
        paint(ctx, "#9A4F3A", 6)
        rrect(ctx, x + 85, 1140, 60, 140, 4)
        paint(ctx, "#5B4A3A", 5)
        rrect(ctx, x + 25, 1030, 60, 60, 3)
        paint(ctx, "#8FB2C6", 4)
        rrect(ctx, x + 145, 1030, 60, 60, 3)
        paint(ctx, "#8FB2C6", 4)


def bg_hills(ctx, t, sign=True, **_):
    _grad_rect(ctx, 0, 0, W, G, [(0, "#6F7E86"), (1, "#B9BFB4")])
    for cx in (330, 760):                   # two green hills, side by side
        ctx.new_sub_path()
        ctx.move_to(cx - 330, 1250)
        ctx.curve_to(cx - 200, 760, cx + 200, 760, cx + 330, 1250)
        ctx.close_path()
        paint(ctx, "#5F8A4E", 6)
        for k in range(8):
            line(ctx, [(cx - 240 + k * 60, 1150 + (k % 3) * 18), (cx - 228 + k * 60, 1120 + (k % 3) * 18)],
                 "#4E7740", 4)
    _ground(ctx, "#6E8A55", "#4D6A3B")
    line(ctx, [(0, 1250), (W, 1250)], K.INK, 6)
    for x in range(20, W, 70):              # fence
        line(ctx, [(x, 1250), (x, 1150)], "#3B3F44", 5)
    for y in (1170, 1205):
        line(ctx, [(0, y), (W, y)], "#555B61", 3)
    if sign:
        rrect(ctx, 760, 1210, 230, 160, 8)
        paint(ctx, "#F2C230", 6)
        p_trefoil(ctx, t, x=875, y=1290, r=58, spin=False, bg=None)


# ------------------------------------------------------------------ props
def p_source(ctx, t, x=540, y=1250, scale=1.0, glowing=True, **_):
    """The scrapped radiotherapy head: a heavy steel drum with a small capsule window."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)
    rrect(ctx, -160, -150, 320, 210, 30)
    paint(ctx, "#8D949A", 7)
    rrect(ctx, -160, -150, 320, 50, 20)
    paint(ctx, "#A9B0B5", 6)
    for bx in (-120, 120):
        ellipse(ctx, bx, 20, 10, 10)
        paint(ctx, "#5B6268", 4)
    ellipse(ctx, 0, -40, 48, 48)
    paint(ctx, "#1C2228", 6)
    if glowing:
        glow(ctx, 0, -40, 260, GLOW, 0.85, t)
        ellipse(ctx, 0, -40, 22, 22)
        paint(ctx, "#E6FDFF", 0)
    ctx.restore()


def p_glow(ctx, t, x=540, y=1100, r=300, a=0.7, color=GLOW, **_):
    glow(ctx, x, y, r, color, a, t)


def p_powder(ctx, t, x=540, y=1000, scale=1.0, **_):
    """Close-up of two cupped hands holding glowing blue grains."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)
    skin = "#C68A5E"
    for side in (-1, 1):
        blob(ctx, [(side * 20, 140), (side * 260, 60), (side * 300, -40), (side * 220, -60), (side * 60, 20),
                   (side * 10, 40)])
        paint(ctx, skin, 7)
        for k in range(3):                  # fingers
            fx = side * (190 + k * 34)
            ellipse(ctx, fx, -50 + k * 18, 30, 46)
            paint(ctx, skin, 6)
    glow(ctx, 0, 20, 420, GLOW, 0.9, t)
    rnd = random.Random(2)
    for _ in range(40):
        gx, gy = rnd.gauss(0, 80), 30 + rnd.gauss(0, 26) - abs(math.sin(t * 2 + _)) * 4
        ellipse(ctx, gx, gy, rnd.uniform(4, 9), rnd.uniform(3, 7))
        paint(ctx, "#E8FEFF", 0, alpha=0.95)
    for k in range(10):                     # sparkles drifting up
        ph = (t * 0.4 + k * 0.1) % 1
        sx = math.sin(k * 7.1) * 160
        ellipse(ctx, sx, 20 - ph * 340, 4, 4)
        paint(ctx, "#BFF8FF", 0, alpha=1 - ph)
    ctx.restore()


def p_egg(ctx, t, x=540, y=1200, scale=1.0, bitten=False, **_):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)
    ellipse(ctx, 0, 0, 34, 44)
    paint(ctx, "#F4EEE0", 5)
    if bitten:
        ellipse(ctx, 18, -28, 18, 18)
        paint(ctx, "#2A3138", 0)
        ellipse(ctx, 2, 2, 14, 16)
        paint(ctx, "#F2C230", 3)
    ctx.restore()


def p_geiger(ctx, t, x=540, y=900, scale=1.0, peg_at=0.5, **_):
    """A radiation meter whose needle slams past the end of the dial."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)
    rrect(ctx, -260, -200, 520, 400, 30)
    paint(ctx, "#E0B53A", 8)
    rrect(ctx, -210, -160, 420, 230, 16)
    paint(ctx, "#F6F1DA", 6)
    for k in range(11):
        a = math.pi * (1.1 + 0.8 * k / 10)
        r0, r1 = 150, 175 if k % 5 else 190
        line(ctx, [(math.cos(a) * r0, 40 + math.sin(a) * r0), (math.cos(a) * r1, 40 + math.sin(a) * r1)],
             "#B3261E" if k >= 8 else K.INK, 5)
    u = min(1.0, max(0.0, t / peg_at))
    a = math.pi * (1.1 + 0.86 * K.ease(u)) + (0.03 * math.sin(t * 60) if u >= 1 else 0)
    line(ctx, [(0, 40), (math.cos(a) * 170, 40 + math.sin(a) * 170)], "#B3261E", 7)
    ellipse(ctx, 0, 40, 14, 14)
    paint(ctx, K.INK, 0)
    if u >= 1 and int(t * 6) % 2 == 0:
        text(ctx, "OFF SCALE", 0, 150, 56, "#B3261E", "Lilita One", bold=False)
    rrect(ctx, 200, -260, 26, 90, 8)        # probe cable
    paint(ctx, "#2A2A2E", 4)
    ctx.restore()


def p_trefoil(ctx, t, x=540, y=900, r=200, spin=True, bg="#F2C230", **_):
    ctx.save()
    ctx.translate(x, y)
    if spin:
        ctx.rotate(t * 0.4)
    if bg:
        ellipse(ctx, 0, 0, r * 1.25, r * 1.25)
        paint(ctx, bg, 8)
    for k in range(3):
        a0 = math.radians(-90 + k * 120 - 30)
        a1 = math.radians(-90 + k * 120 + 30)
        ctx.new_sub_path()
        ctx.arc(0, 0, r, a0, a1)
        ctx.arc_negative(0, 0, r * 0.3, a1, a0)
        ctx.close_path()
        paint(ctx, "#16161C", 0)
    ellipse(ctx, 0, 0, r * 0.18, r * 0.18)
    paint(ctx, "#16161C", 0)
    ctx.restore()


def p_coffin(ctx, t, x=540, y=1200, scale=1.0, **_):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)
    pts = [(-70, -330), (70, -330), (130, -170), (95, 330), (-95, 330), (-130, -170)]
    poly(ctx, pts)
    paint(ctx, "#7D8288", 8)
    poly(ctx, [(a * 0.8, b * 0.85) for a, b in pts])
    paint(ctx, "#959AA0", 5)
    text(ctx, "Pb", 0, 30, 90, "#5A5F65", "Lilita One", bold=False)
    ctx.restore()


def p_stones(ctx, t, n=9, **_):
    rnd = random.Random(12)
    for k in range(n):
        x0 = rnd.uniform(-100, 300)
        ph = (t * 0.7 + k / n) % 1
        x = x0 + ph * 900
        y = 1300 - math.sin(ph * math.pi) * rnd.uniform(500, 800)
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(ph * 8)
        blob(ctx, [(-22, -8), (-6, -24), (20, -14), (24, 10), (0, 22), (-18, 14)])
        paint(ctx, rnd.choice(["#8A8378", "#9C5B45", "#6F6A63"]), 5)
        ctx.restore()


def p_barrels(ctx, t, x=540, y=900, cols=6, rows=5, size=1.0, label="", **_):
    w, h = 120 * size, 150 * size
    x0 = x - cols * w / 2
    y0 = y - rows * h / 2
    shown = int(min(1.0, t / 1.2) * cols * rows + 0.5)
    k = 0
    for r in range(rows):
        for c in range(cols):
            if k >= shown:
                break
            bx, by = x0 + c * w + w * 0.1, y0 + r * h
            rrect(ctx, bx, by, w * 0.8, h * 0.85, 12)
            paint(ctx, "#E0B53A", 5)
            line(ctx, [(bx, by + h * 0.25), (bx + w * 0.8, by + h * 0.25)], K.INK, 4)
            line(ctx, [(bx, by + h * 0.6), (bx + w * 0.8, by + h * 0.6)], K.INK, 4)
            p_trefoil(ctx, t, x=bx + w * 0.4, y=by + h * 0.43, r=w * 0.18, spin=False, bg=None)
            k += 1
    if label:
        text(ctx, label, x, y0 + rows * h + 110, 120, "#FFFFFF", "Lilita One", bold=False, outline=16)


def p_bigtext(ctx, t, big="", small="", x=540, y=880, color=GLOW, **_):
    """A big glowing number with a small line under it."""
    u = K.ease_out_back(min(1.0, t / 0.35))
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(u, u)
    glow(ctx, 0, -20, 420, color, 0.35, t, pulse=False)
    text(ctx, big, 0, 0, 230, color, "Lilita One", bold=False, outline=20)
    if small:
        text(ctx, small, 0, 140, 70, "#FFFFFF", "Lilita One", bold=False, outline=14)
    ctx.restore()


def p_searchbar(ctx, t, query="", x=540, y=880, **_):
    """A search bar that types the query, for the 'look it up' ending."""
    n = int(min(len(query), max(0, (t - 0.2) * 18)))
    ctx.save()
    ctx.translate(x, y)
    rrect(ctx, -470, -90, 940, 180, 90)
    paint(ctx, "#F6F3EC", 8)
    ellipse(ctx, -380, -10, 34, 34)          # magnifier
    paint(ctx, "#F6F3EC", 8)
    line(ctx, [(-356, 14), (-326, 44)], K.INK, 9)
    shown = query[:n] + ("|" if int(t * 3) % 2 == 0 else " ")
    text(ctx, shown, -300, 26, 74, K.INK, "Inter", bold=True, align="left")
    ctx.restore()


def p_child_glow(ctx, t, x=540, y=1150, **_):
    """A soft blue aura, drawn in front of a character to make them glow."""
    glow(ctx, x, y, 330, GLOW, 0.55, t)


S.BACKGROUNDS.update({"junkyard": bg_junkyard, "room": bg_room, "floor": bg_floor, "hospital": bg_hospital,
                      "stadium": bg_stadium, "cemetery": bg_cemetery, "street": bg_street, "hills": bg_hills})
S.PROPS.update({"source": p_source, "glow": p_glow, "powder": p_powder, "egg": p_egg, "geiger": p_geiger,
                "trefoil": p_trefoil, "coffin": p_coffin, "stones": p_stones, "barrels": p_barrels,
                "bigtext": p_bigtext, "searchbar": p_searchbar, "aura": p_child_glow})
