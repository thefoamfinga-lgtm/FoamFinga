"""Cartoon kit for "Your Life As...": people built from parts, drawn with cairo.

House style: flat colors, one navy ink outline, small bean eyes with a glint, mitten hands, soft paper grain.
Everything is code, so every character stays on-model in every scene.

A character is a dict (the cast entry) plus per-scene settings (expression, pose, position).
Coordinates: feet at (x, y), drawn at `scale`; facing 1 = looking right, -1 = left."""
import math
import cairocffi as cairo

INK = (0.10, 0.11, 0.16)
W, H = 1080, 1920


def rgb(c, k=1.0):
    """'#rrggbb' or tuple -> tuple, optionally darkened (k<1) or lightened (k>1)."""
    if isinstance(c, str):
        c = c.lstrip("#")
        c = tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))
    if k == 1.0:
        return tuple(c)
    if k < 1:
        return tuple(v * k for v in c)
    return tuple(v + (1 - v) * (k - 1) for v in c)


def paint(ctx, fill, lw=6.0, ink=INK, alpha=1.0):
    """Fill the current path, then outline it in ink."""
    ctx.set_source_rgba(*rgb(fill), alpha)
    if lw:
        ctx.fill_preserve()
        ctx.set_source_rgba(*ink, alpha)
        ctx.set_line_width(lw)
        ctx.stroke()
    else:
        ctx.fill()


def line(ctx, pts, color=INK, lw=6.0, alpha=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.set_source_rgba(*rgb(color), alpha)
    ctx.set_line_width(lw)
    ctx.stroke()


def rrect(ctx, x, y, w, h, r):
    r = max(0.0, min(r, w / 2, h / 2))
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def ellipse(ctx, cx, cy, rx, ry):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.new_sub_path()
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()


def poly(ctx, pts, close=True):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    if close:
        ctx.close_path()


def blob(ctx, pts):
    """Smooth closed shape through pts (Catmull-Rom -> Bezier)."""
    n = len(pts)
    ctx.move_to(*pts[0])
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        ctx.curve_to(*c1, *c2, *p2)
    ctx.close_path()


def text(ctx, s, x, y, size, color=INK, font="Inter", bold=True, align="center", alpha=1.0, outline=0, ink=INK):
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    xb, yb, w, h, xa, ya = ctx.text_extents(s)
    if align == "center":
        x -= xa / 2
    elif align == "right":
        x -= xa
    ctx.move_to(x, y)
    ctx.text_path(s)
    if outline:
        ctx.set_source_rgba(*rgb(ink), alpha)
        ctx.set_line_width(outline)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke_preserve()
    ctx.set_source_rgba(*rgb(color), alpha)
    ctx.fill()
    return xa


def text_width(ctx, s, size, font="Inter", bold=True):
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    return ctx.text_extents(s)[4]


def ease_out_back(u):
    u = max(0.0, min(1.0, u))
    c = 1.70158
    return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2


def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


# ------------------------------------------------------------------ people
SKIN = {"light": "#F2C9A5", "fair": "#E9B48E", "tan": "#C98E62", "brown": "#9A643F", "dark": "#6B4429"}
EXPRESSIONS = ["neutral", "happy", "grin", "worried", "shocked", "scared", "angry", "sad", "tired", "determined", "smug"]
POSES = ["down", "wave", "arms_up", "point", "hips", "shovel", "hold", "salute", "shrug", "face", "climb", "run"]

# hand targets relative to the shoulder, x toward the way the character faces
_POSE = {
    "down": ((14, 205), (-14, 205)),
    "wave": ((95, -165), (-14, 205)),
    "arms_up": ((80, -175), (-80, -175)),
    "point": ((205, -20), (-14, 205)),
    "hips": ((40, 125), (-40, 125)),
    "shovel": ((105, 105), (150, 40)),
    "hold": ((85, 85), (155, 75)),
    "salute": ((-25, -120), (-14, 205)),
    "shrug": ((115, -5), (-115, -5)),
    "face": ((-55, -80), (-14, 205)),
    "climb": ((40, -190), (110, -140)),
    "run": ((120, 90), (-110, 60)),
}


def _ik(sx, sy, tx, ty, l1=108, l2=108, out=1):
    """Two-bone arm: shoulder -> elbow -> hand, elbow bent away from the body (`out`) and down."""
    dx, dy = tx - sx, ty - sy
    d = max(1e-6, min(math.hypot(dx, dy), l1 + l2 - 1))
    a = math.atan2(dy, dx)
    b = math.acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    best = None
    for sgn in (1, -1):
        ex, ey = sx + l1 * math.cos(a + sgn * b), sy + l1 * math.sin(a + sgn * b)
        score = (ex - sx) * out * 1.0 + (ey - sy) * 0.6
        if best is None or score > best[0]:
            best = (score, ex, ey)
    hx, hy = sx + d * math.cos(a), sy + d * math.sin(a)
    return (best[1], best[2]), (hx, hy)


def _arm(ctx, s, e, h, sleeve, skin, bare, lw):
    """One arm as a thick rounded stroke: ink edge, then fill, then the hand."""
    pts = [s, e, h]
    for width, col in ((44 + lw * 2, INK), (44, skin if bare else sleeve)):
        ctx.move_to(*pts[0])
        ctx.line_to(*pts[1])
        ctx.line_to(*pts[2])
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_line_width(width)
        ctx.set_source_rgb(*rgb(col))
        ctx.stroke()
    if not bare:                                                  # cuff
        ux, uy = h[0] - e[0], h[1] - e[1]
        L = math.hypot(ux, uy) or 1
        cx, cy = h[0] - ux / L * 22, h[1] - uy / L * 22
        ctx.move_to(cx - uy / L * 22, cy + ux / L * 22)
        ctx.line_to(cx + uy / L * 22, cy - ux / L * 22)
        ctx.set_line_width(5)
        ctx.set_source_rgb(*rgb(sleeve, 0.7))
        ctx.stroke()
    ellipse(ctx, h[0], h[1], 25, 25)
    paint(ctx, skin, lw)


def _shovel(ctx, top, blade, lw, coal=True):
    ux, uy = blade[0] - top[0], blade[1] - top[1]
    L = math.hypot(ux, uy) or 1
    ux, uy = ux / L, uy / L
    a = (top[0] - ux * 40, top[1] - uy * 40)
    line(ctx, [a, blade], INK, 20)
    line(ctx, [a, blade], "#8A5A33", 11)
    ctx.save()
    ctx.translate(*blade)
    ctx.rotate(math.atan2(uy, ux))
    poly(ctx, [(-10, -36), (80, -42), (96, 0), (80, 42), (-10, 36)])
    paint(ctx, "#8C949E", lw)
    ctx.restore()
    if coal:
        ctx.save()
        ctx.translate(blade[0] + ux * 44, blade[1] + uy * 44)
        for (px, py, r) in ((-12, -14, 16), (14, -12, 14), (0, -26, 13), (22, -24, 10)):
            ellipse(ctx, px, py, r, r * 0.85)
            paint(ctx, "#26272C", 3)
        ctx.restore()


def _hair_back(ctx, c, hy):
    style, col = c.get("hair_style", "short"), c.get("hair", "#3B2A20")
    if style == "long":
        blob(ctx, [(-92, hy - 40), (-70, hy - 105), (0, hy - 120), (70, hy - 105), (92, hy - 40), (98, hy + 110), (60, hy + 150),
                   (-60, hy + 150), (-98, hy + 110)])
        paint(ctx, col, 6)
    elif style == "bun":
        ellipse(ctx, 0, hy - 108, 40, 34)
        paint(ctx, col, 6)


def _hair_front(ctx, c, hy):
    style, col = c.get("hair_style", "short"), c.get("hair", "#3B2A20")
    if style in ("bald",) or c.get("hat") in ("tophat", "officer", "bowler", "flatcap", "helmet", "crown", "bonnet", "turban"):
        if style == "long" and c.get("hat") not in ("bonnet", "turban"):
            pass
        else:
            if style != "bald" and c.get("hat") not in ("bonnet", "turban"):     # a fringe of hair under the hat
                blob(ctx, [(-80, hy - 30), (-74, hy - 62), (74, hy - 62), (80, hy - 30), (60, hy - 44), (-60, hy - 44)])
                paint(ctx, col, 5)
            return
    if style == "short":
        blob(ctx, [(-80, hy - 15), (-82, hy - 60), (-45, hy - 98), (20, hy - 104), (70, hy - 80), (84, hy - 30), (60, hy - 52),
                   (10, hy - 62), (-40, hy - 50)])
        paint(ctx, col, 5)
    elif style == "side":
        blob(ctx, [(-82, hy - 10), (-84, hy - 66), (-30, hy - 104), (50, hy - 100), (84, hy - 50), (80, hy - 20), (30, hy - 70),
                   (-30, hy - 58)])
        paint(ctx, col, 5)
    elif style == "curly":
        for k in range(9):
            a = math.pi * (1.05 + k / 8 * 0.9)
            ellipse(ctx, math.cos(a) * 78, hy - 10 + math.sin(a) * 92, 26, 24)
            paint(ctx, col, 4)
    elif style in ("long", "bun"):
        blob(ctx, [(-84, hy), (-84, hy - 66), (-30, hy - 102), (40, hy - 100), (84, hy - 60), (84, hy), (50, hy - 50), (-50, hy - 50)])
        paint(ctx, col, 5)


def _hat(ctx, c, hy):
    hat = c.get("hat")
    col = c.get("hat_color", {"tophat": "#1E1F26", "officer": "#1F2A44", "bowler": "#2A2523", "flatcap": "#5B5048",
                               "helmet": "#7A6A3A", "crown": "#E8B830", "bonnet": "#D9C7A7", "turban": "#C8553D"}.get(hat, "#333"))
    if hat == "flatcap":
        blob(ctx, [(-86, hy - 52), (-80, hy - 104), (-20, hy - 128), (60, hy - 118), (92, hy - 82), (96, hy - 56)])
        paint(ctx, col, 6)
        blob(ctx, [(30, hy - 64), (120, hy - 68), (128, hy - 52), (40, hy - 48)])
        paint(ctx, rgb(col, 0.8), 6)
    elif hat == "tophat":
        rrect(ctx, -62, hy - 230, 124, 160, 10)
        paint(ctx, col, 6)
        ctx.rectangle(-62, hy - 110, 124, 26)
        paint(ctx, c.get("hat_band", "#8B1E2B"), 0)
        rrect(ctx, -104, hy - 82, 208, 26, 13)
        paint(ctx, col, 6)
    elif hat == "bowler":
        ctx.new_sub_path()
        ctx.arc(0, hy - 62, 74, math.pi, 2 * math.pi)
        ctx.close_path()
        paint(ctx, col, 6)
        rrect(ctx, -100, hy - 70, 200, 22, 11)
        paint(ctx, col, 6)
    elif hat == "officer":
        blob(ctx, [(-98, hy - 84), (-72, hy - 142), (72, hy - 142), (98, hy - 84)])
        paint(ctx, "#F4F1EA" if c.get("white_cap") else col, 6)
        rrect(ctx, -84, hy - 98, 168, 32, 8)
        paint(ctx, "#15151A", 6)
        blob(ctx, [(20, hy - 70), (114, hy - 74), (116, hy - 58), (24, hy - 56)])
        paint(ctx, "#111114", 5)
        ellipse(ctx, 0, hy - 112, 16, 14)
        paint(ctx, "#E3B23C", 4)
    elif hat == "helmet":
        ctx.new_sub_path()
        ctx.arc(0, hy - 50, 92, math.pi, 2 * math.pi)
        ctx.close_path()
        paint(ctx, col, 6)
        rrect(ctx, -112, hy - 58, 224, 20, 10)
        paint(ctx, rgb(col, 0.8), 6)
    elif hat == "crown":
        poly(ctx, [(-70, hy - 70), (-80, hy - 150), (-40, hy - 110), (0, hy - 160), (40, hy - 110), (80, hy - 150), (70, hy - 70)])
        paint(ctx, col, 6)
        for x in (-40, 0, 40):
            ellipse(ctx, x, hy - 88, 9, 9)
            paint(ctx, "#C8243B", 3)
    elif hat == "bonnet":
        blob(ctx, [(-96, hy + 20), (-100, hy - 70), (-40, hy - 118), (50, hy - 116), (104, hy - 60), (100, hy + 20), (80, hy - 30),
                   (-80, hy - 30)])
        paint(ctx, col, 6)
    elif hat == "turban":
        blob(ctx, [(-90, hy - 40), (-86, hy - 100), (-20, hy - 132), (60, hy - 120), (94, hy - 70), (90, hy - 36)])
        paint(ctx, col, 6)
        line(ctx, [(-80, hy - 60), (0, hy - 110), (80, hy - 70)], rgb(col, 0.7), 5)


def _face(ctx, c, hy, expr, blink, t):
    fx = 10                                         # features sit a little toward the way the character faces
    ey = hy - 4
    if c.get("bags"):                               # dark circles under the eyes (eerie episodes)
        for ex in (fx - 32, fx + 30):
            ctx.new_sub_path()
            ctx.arc(ex, ey + 12, 17, 0.1 * math.pi, 0.9 * math.pi)
            ctx.set_source_rgba(0.25, 0.16, 0.2, 0.55)
            ctx.set_line_width(7)
            ctx.stroke()
    wide = expr in ("shocked", "scared")
    if wide:
        for ex in (fx - 32, fx + 30):
            ellipse(ctx, ex, ey, 21, 23)
            paint(ctx, "#FFFFFF", 4.5)
            ellipse(ctx, ex + 3, ey + 3, 8, 9)
            paint(ctx, INK, 0)
    elif blink or expr == "tired":
        for ex in (fx - 32, fx + 30):
            line(ctx, [(ex - 13, ey + 2), (ex + 13, ey + 2)], INK, 6)
        if expr == "tired" and not blink:
            for ex in (fx - 32, fx + 30):
                ctx.new_sub_path()
                ctx.arc(ex, ey + 2, 12, 0, math.pi)
                paint(ctx, INK, 0)
    else:
        for ex in (fx - 32, fx + 30):
            ellipse(ctx, ex, ey, 10, 14)
            paint(ctx, INK, 0)
            ellipse(ctx, ex + 3, ey - 5, 3.5, 3.5)
            paint(ctx, "#FFFFFF", 0)
    # brows: (inner lift, outer lift) per side, positive = up
    by = ey - 32
    br = {"neutral": (0, 0), "happy": (6, 6), "grin": (8, 8), "worried": (14, -4), "shocked": (16, 16), "scared": (16, 0),
          "angry": (-14, 6), "sad": (12, -6), "tired": (-2, -2), "determined": (-8, 2), "smug": (0, 0)}.get(expr, (0, 0))
    for side, ex in ((-1, fx - 32), (1, fx + 30)):
        inner, outer = br
        if expr == "smug" and side == 1:
            inner, outer = 12, 12
        left, right = (outer, inner) if side == -1 else (inner, outer)
        line(ctx, [(ex - 15, by - left), (ex + 15, by - right)], INK, 7)
    # cheeks
    if expr in ("happy", "grin", "smug"):
        for ex in (fx - 50, fx + 50):
            ellipse(ctx, ex, ey + 30, 14, 9)
            paint(ctx, "#E8846B", 0, alpha=0.45)
    my = hy + 48
    mx = fx
    if expr in ("happy",):
        ctx.new_sub_path()
        ctx.arc(mx, my - 14, 24, 0.15 * math.pi, 0.85 * math.pi)
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(6)
        ctx.stroke()
    elif expr == "grin":
        ctx.new_sub_path()
        ctx.arc(mx, my - 18, 32, 0, math.pi)
        ctx.close_path()
        paint(ctx, "#5A1F22", 5)
        rrect(ctx, mx - 24, my - 18, 48, 12, 3)
        paint(ctx, "#FFFFFF", 0)
    elif expr in ("shocked",):
        ellipse(ctx, mx, my, 16, 21)
        paint(ctx, "#5A1F22", 5)
    elif expr == "scared":
        blob(ctx, [(mx - 26, my + 4), (mx - 12, my - 10), (mx + 12, my - 8), (mx + 26, my + 6), (mx, my + 16)])
        paint(ctx, "#5A1F22", 5)
    elif expr in ("worried",):
        line(ctx, [(mx - 22, my + 4), (mx - 8, my - 4), (mx + 8, my + 4), (mx + 22, my - 2)], INK, 6)
    elif expr in ("sad", "angry"):
        ctx.new_sub_path()
        ctx.arc(mx, my + 18, 22, 1.2 * math.pi, 1.8 * math.pi)
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(6)
        ctx.stroke()
    elif expr == "smug":
        line(ctx, [(mx - 18, my + 2), (mx + 8, my + 2), (mx + 24, my - 10)], INK, 6)
    else:
        line(ctx, [(mx - 16, my), (mx + 16, my)], INK, 6)
    if expr in ("scared", "worried", "tired") or c.get("sweat"):
        ph = (t * 0.7) % 1.0
        dy = ph * 30
        blob(ctx, [(fx + 86, hy - 40 + dy), (fx + 96, hy - 14 + dy), (fx + 86, hy - 4 + dy), (fx + 76, hy - 14 + dy)])
        paint(ctx, "#9ED3F0", 4, alpha=1 - ph * 0.6)


def _beard(ctx, c, hy):
    b = c.get("beard")
    col = c.get("hair", "#3B2A20")
    if b == "mustache":
        blob(ctx, [(-22, hy + 32), (0, hy + 26), (22, hy + 32), (36, hy + 42), (10, hy + 38), (-14, hy + 40), (-28, hy + 44)])
        ctx.translate(10, 0)
        paint(ctx, col, 4)
        ctx.translate(-10, 0)
    elif b == "full":
        blob(ctx, [(-74, hy + 10), (-50, hy + 80), (10, hy + 112), (74, hy + 80), (88, hy + 10), (60, hy + 40), (10, hy + 64), (-40, hy + 40)])
        paint(ctx, col, 5)
    elif b == "stubble":
        for k in range(28):
            a = math.pi * (0.1 + 0.8 * (k * 0.618 % 1))
            r = 60 + (k * 37 % 20)
            ellipse(ctx, 10 + math.cos(a) * r * 0.95, hy + 10 + math.sin(a) * r * 0.75, 2.2, 2.2)
            paint(ctx, col, 0, alpha=0.7)


def _soot(ctx, hy):
    for (x, y, rx, ry) in ((-40, hy + 28, 22, 12), (50, hy - 40, 18, 10), (-10, hy + 70, 16, 8)):
        ellipse(ctx, x, y, rx, ry)
        paint(ctx, "#2A2420", 0, alpha=0.35)


def person(ctx, c, x, y, scale=1.0, facing=1, expr="neutral", pose="down", t=0.0, seed=0, lw=6.0):
    """Draw one character. c = cast entry (outfit), the rest = this moment."""
    skin = SKIN.get(c.get("skin", "fair"), c.get("skin", "#E9B48E"))
    top = c.get("top", "shirt")
    tc = c.get("top_color", "#4A6FA5")
    pc = c.get("pants_color", "#3A3F4B")
    bare = top in ("singlet",)
    blink = ((t + seed * 0.37 + 1.7) % 3.4) < 0.13
    bob = math.sin((t + seed) * 2 * math.pi * 0.7) * 3.5
    if pose == "run":
        bob = abs(math.sin(t * 2 * math.pi * 2.2)) * -14
    if pose == "shovel":
        bob = math.sin(t * 2 * math.pi * 0.9) * 8
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale * facing, scale)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    # shadow
    ellipse(ctx, 0, 4, 120, 18)
    paint(ctx, "#000000", 0, alpha=0.18)
    ctx.translate(0, bob)
    hy = -500                                         # head center
    sh_f, sh_b = (92, -372), (-92, -372)
    ph = _POSE.get(pose, _POSE["down"])
    shovel_line = None
    if pose == "shovel":                              # scoop low, swing up toward the furnace
        k = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 0.9)
        top_ = (20 - 30 * k, -300 - 30 * k)
        blade = (250 + 30 * k, -50 - 230 * k)
        mid = (top_[0] + (blade[0] - top_[0]) * 0.5, top_[1] + (blade[1] - top_[1]) * 0.5)
        ph = ((mid[0] - sh_f[0], mid[1] - sh_f[1]), (top_[0] - sh_b[0], top_[1] - sh_b[1]))
        shovel_line = (top_, blade)
    if pose == "run":
        k = math.sin(t * 2 * math.pi * 2.2)
        ph = ((60 + 70 * k, 120), (-60 - 70 * k, 120))
    eb, hb = _ik(*sh_b, sh_b[0] + ph[1][0], sh_b[1] + ph[1][1], out=-1)
    ef, hf = _ik(*sh_f, sh_f[0] + ph[0][0], sh_f[1] + ph[0][1], out=1)
    sleeve = tc if top not in ("coat_open",) else tc
    _hair_back(ctx, c, hy)
    cross = hb[0] > -20                                 # back hand reaches in front of the body
    if not cross:
        _arm(ctx, sh_b, eb, hb, sleeve, skin, bare, lw)
    # legs
    if top != "dress":
        swing = math.sin(t * 2 * math.pi * 2.2) * 30 if pose == "run" else 0
        for lx, sw in ((-34, -swing), (34, swing)):
            rrect(ctx, lx - 25 + sw * 0.3, -185, 50, 175, 18)
            paint(ctx, pc, lw)
            ellipse(ctx, lx + 14 + sw * 0.4, -10, 40, 17)
            paint(ctx, c.get("shoes", "#26211E"), lw)
    else:
        for lx in (-30, 30):
            ellipse(ctx, lx + 12, -10, 36, 15)
            paint(ctx, c.get("shoes", "#26211E"), lw)
    # torso
    if top == "dress":
        poly(ctx, [(-86, -400), (86, -400), (140, -24), (-140, -24)])
        ctx.close_path()
        paint(ctx, tc, lw)
        if c.get("apron"):
            poly(ctx, [(-56, -280), (56, -280), (80, -60), (-80, -60)])
            paint(ctx, c["apron"], lw)
    elif top == "coat":
        rrect(ctx, -104, -405, 208, 330, 30)
        paint(ctx, tc, lw)
        poly(ctx, [(-30, -405), (0, -300), (30, -405)])
        paint(ctx, c.get("shirt", "#F2EEE6"), lw - 2)
        line(ctx, [(0, -300), (0, -90)], rgb(tc, 0.6), 4)
        for by in (-270, -210, -150):
            ellipse(ctx, 14, by, 6, 6)
            paint(ctx, rgb(tc, 0.6), 0)
        if c.get("tie"):
            poly(ctx, [(-12, -400), (12, -400), (0, -380)])
            paint(ctx, c["tie"], 3)
    else:
        poly(ctx, [(-100, -405), (100, -405), (86, -170), (-86, -170)])
        ctx.close_path()
        if top == "singlet":
            paint(ctx, skin, lw)
            blob(ctx, [(-62, -405), (-40, -330), (40, -330), (62, -405), (90, -400), (86, -170), (-86, -170), (-90, -400)])
            paint(ctx, tc, lw)
        else:
            paint(ctx, tc, lw)
            if top == "uniform":
                for bx in (-26, 26):
                    for by in (-360, -300, -240):
                        ellipse(ctx, bx, by, 7, 7)
                        paint(ctx, "#E3B23C", 3)
                if c.get("stripes"):
                    for sx in (-1, 1):
                        rrect(ctx, sx * 100 - 22, -412, 44, 14, 6)
                        paint(ctx, "#E3B23C", 3)
            elif top == "suit":
                poly(ctx, [(-34, -405), (0, -320), (34, -405)])
                paint(ctx, c.get("shirt", "#F6F3EC"), lw - 2)
                poly(ctx, [(-18, -398), (0, -388), (18, -398), (18, -378), (0, -388), (-18, -378)])
                paint(ctx, c.get("tie", "#16161C"), 3)
            else:
                poly(ctx, [(-28, -405), (0, -378), (28, -405)])
                paint(ctx, rgb(tc, 0.85), lw - 2)
                for by in (-330, -270, -215):
                    ellipse(ctx, 0, by, 5, 5)
                    paint(ctx, rgb(tc, 0.6), 0)
            if c.get("suspenders"):
                for sx in (-46, 46):
                    line(ctx, [(sx, -405), (sx * 0.8, -170)], c["suspenders"], 10)
        if c.get("belt", True):
            rrect(ctx, -88, -190, 176, 22, 6)
            paint(ctx, c.get("belt_color", "#2B2420"), lw - 2)
    if c.get("soot"):
        for (sx, sy) in ((-40, -300), (30, -230), (60, -350)):
            ellipse(ctx, sx, sy, 22, 14)
            paint(ctx, "#2A2420", 0, alpha=0.3)
    # neck + head
    rrect(ctx, -26, -440, 52, 50, 12)
    paint(ctx, skin, lw)
    for ex in (-80, 84):
        ellipse(ctx, ex, hy + 8, 16, 22)
        paint(ctx, skin, lw)
    ellipse(ctx, 2, hy, 86, 96)
    paint(ctx, skin, lw)
    if c.get("soot"):
        _soot(ctx, hy)
    _hair_front(ctx, c, hy)
    _beard(ctx, c, hy)
    _face(ctx, c, hy, expr, blink, t)
    _hat(ctx, c, hy)
    # front arm last
    if cross:
        _arm(ctx, sh_b, eb, hb, rgb(sleeve, 0.85), rgb(skin, 0.92), bare, lw)
    if shovel_line:
        _shovel(ctx, shovel_line[0], shovel_line[1], lw, coal=c.get("coal", True))
    _arm(ctx, sh_f, ef, hf, sleeve, skin, bare, lw)
    if pose == "shovel":
        pass
    if pose == "hold" and c.get("holding") == "paper":
        ctx.save()
        ctx.translate(hb[0] - 20, hb[1] - 120)
        ctx.rotate(-0.08)
        rrect(ctx, 0, 0, 120, 150, 6)
        paint(ctx, "#F7F1E1", lw)
        for k in range(5):
            line(ctx, [(16, 30 + k * 22), (104 - (k % 2) * 24, 30 + k * 22)], "#9A8F7A", 4)
        ctx.restore()
    ctx.restore()


def crowd(ctx, x0, x1, y, rows=2, scale=0.55, color="#2B2F3A", seed=1, t=0.0):
    """Simple silhouette crowd for the background (cheap, no faces)."""
    import random
    rnd = random.Random(seed)
    for r in range(rows):
        yy = y + r * 40 * scale
        x = x0
        while x < x1:
            s = scale * rnd.uniform(0.85, 1.1)
            hh = 520 * s
            bob = math.sin(t * 3 + x) * 2
            ctx.save()
            ctx.translate(x, yy + bob)
            col = rgb(color, 1 + r * 0.12)
            rrect(ctx, -60 * s, -hh + 120 * s, 120 * s, hh, 40 * s)
            paint(ctx, col, 0)
            ellipse(ctx, 0, -hh + 60 * s, 52 * s, 58 * s)
            paint(ctx, col, 0)
            if rnd.random() < 0.5:
                rrect(ctx, -44 * s, -hh - 40 * s, 88 * s, 70 * s, 6 * s)
                paint(ctx, rgb(col, 0.8), 0)
            ctx.restore()
            x += rnd.uniform(70, 110) * scale * 1.6
