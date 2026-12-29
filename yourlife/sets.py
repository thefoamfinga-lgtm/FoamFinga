"""Backgrounds and props for "Your Life As...". Each is a function (ctx, t, **params) drawing in frame
coordinates (1080x1920). t = seconds into the scene, for small loops (flicker, smoke, water)."""
import math
import random

import cairocffi as cairo

from .kit import INK, W, H, rgb, paint, line, rrect, ellipse, poly, blob, text, text_width, ease, ease_out_back

GROUND = 1480


def _grad(ctx, x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for off, col, *a in stops:
        g.add_color_stop_rgba(off, *rgb(col), a[0] if a else 1.0)
    return g


def _fill_rect(ctx, x, y, w, h, src):
    ctx.rectangle(x, y, w, h)
    if isinstance(src, cairo.Pattern):
        ctx.set_source(src)
    else:
        ctx.set_source_rgb(*rgb(src))
    ctx.fill()


def _glow(ctx, x, y, r, col, a=0.6):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *rgb(col), a)
    g.add_color_stop_rgba(1, *rgb(col), 0)
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.fill()


def _stars(ctx, n, y1, seed=3, t=0.0):
    rnd = random.Random(seed)
    for _ in range(n):
        x, y, r = rnd.uniform(0, W), rnd.uniform(0, y1), rnd.uniform(1.5, 4)
        a = 0.5 + 0.5 * math.sin(t * rnd.uniform(1, 3) + rnd.uniform(0, 6))
        ctx.arc(x, y, r, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 0.92, 0.35 + 0.55 * a)
        ctx.fill()


def _puff(ctx, x, y, r, col, a):
    for dx, dy, k in ((0, 0, 1), (-0.7, 0.2, 0.7), (0.7, 0.25, 0.75), (0.2, -0.5, 0.65)):
        ctx.arc(x + dx * r, y + dy * r, r * k, 0, 2 * math.pi)
        ctx.set_source_rgba(*rgb(col), a)
        ctx.fill()


# ------------------------------------------------------------------ backgrounds
def bg_dock(ctx, t, ship=True, sky="#BFD1DA", **_):
    _fill_rect(ctx, 0, 0, W, H, _grad(ctx, 0, 0, 0, 1100, [(0, rgb(sky, 1.15)), (1, sky)]))
    _fill_rect(ctx, 0, 1050, W, 300, _grad(ctx, 0, 1050, 0, 1350, [(0, "#5E8597"), (1, "#3F6577")]))
    if ship:
        liner(ctx, 600, 1190, 1.2, t=t)
    # dock planks
    _fill_rect(ctx, 0, 1290, W, H - 1290, "#8C6A4A")
    for k in range(9):
        y = 1290 + k * 80
        line(ctx, [(0, y), (W, y)], "#6E5038", 5)
    for (bx) in (120, 960):
        rrect(ctx, bx - 34, 1240, 68, 80, 20)
        paint(ctx, "#2E2F36", 6)


def bg_office(ctx, t, wall="#D9C6A3", **_):
    _fill_rect(ctx, 0, 0, W, H, wall)
    _fill_rect(ctx, 0, 1050, W, 430, rgb(wall, 0.8))
    line(ctx, [(0, 1050), (W, 1050)], rgb(wall, 0.6), 8)
    rrect(ctx, 600, 420, 360, 440, 8)
    paint(ctx, "#C9E2EE", 8)
    line(ctx, [(780, 420), (780, 860)], INK, 8)
    line(ctx, [(600, 640), (960, 640)], INK, 8)
    _glow(ctx, 780, 640, 420, "#FFF6D8", 0.35)
    _fill_rect(ctx, 0, GROUND - 20, W, H, "#7A5A3E")


def bg_boiler_room(ctx, t, glow=1.0, boilers=3, **_):
    _fill_rect(ctx, 0, 0, W, H, _grad(ctx, 0, 0, 0, H, [(0, "#1E1414"), (0.55, "#3A2420"), (1, "#2A1A16")]))
    # riveted wall plates
    for row in range(6):
        for col in range(5):
            x, y = col * 230 - 40 + (row % 2) * 60, 140 + row * 170
            rrect(ctx, x, y, 220, 160, 6)
            paint(ctx, "#3B2722", 4, ink=(0.08, 0.05, 0.05))
            for (rx, ry) in ((14, 14), (206, 14), (14, 146), (206, 146)):
                ctx.arc(x + rx, y + ry, 4, 0, 2 * math.pi)
                ctx.set_source_rgb(*rgb("#5A3C32"))
                ctx.fill()
    # pipes
    for (y, wdt) in ((120, 46), (190, 30)):
        line(ctx, [(0, y), (W, y)], INK, wdt + 10)
        line(ctx, [(0, y), (W, y)], "#7B6A5A", wdt)
    # boilers: big round fronts with three furnace doors each
    n = boilers
    span = W / n
    for i in range(n):
        cx = span * (i + 0.5)
        cy = 860
        R = span * 0.46
        ctx.arc(cx, cy, R, 0, 2 * math.pi)
        paint(ctx, "#5A4B44", 8)
        ctx.arc(cx, cy, R * 0.86, 0, 2 * math.pi)
        paint(ctx, "#4C3F39", 0)
        for k in range(12):
            a = k / 12 * 2 * math.pi
            ctx.arc(cx + math.cos(a) * R * 0.93, cy + math.sin(a) * R * 0.93, 5, 0, 2 * math.pi)
            ctx.set_source_rgb(*rgb("#7A665C"))
            ctx.fill()
        for j in (-1, 0, 1):
            fx, fy = cx + j * R * 0.5, cy + R * 0.25
            fl = 0.75 + 0.25 * math.sin(t * 9 + i * 2 + j * 1.3) * math.sin(t * 5.3 + j)
            ctx.new_sub_path()
            ctx.arc(fx, fy, R * 0.18, math.pi, 2 * math.pi)
            ctx.line_to(fx + R * 0.18, fy + R * 0.22)
            ctx.line_to(fx - R * 0.18, fy + R * 0.22)
            ctx.close_path()
            g = _grad(ctx, fx, fy - R * 0.18, fx, fy + R * 0.22, [(0, "#FFD36E"), (1, "#F2601C")])
            ctx.set_source(g)
            ctx.fill_preserve()
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(6)
            ctx.stroke()
            _glow(ctx, fx, fy + 20, R * 0.7 * fl, "#FF7A2A", 0.35 * glow * fl)
    # floor plates
    _fill_rect(ctx, 0, 1300, W, H - 1300, "#2B2422")
    for k in range(7):
        line(ctx, [(0, 1300 + k * 95), (W, 1300 + k * 95)], "#3D3431", 5)
    for k in range(6):
        line(ctx, [(k * 200 + 60, 1300), (k * 200 - 40, H)], "#3D3431", 5)
    _glow(ctx, W / 2, 1150, 900, "#FF6A1A", 0.16 * glow)


def bg_stairs(ctx, t, **_):
    """An escape ladder up a narrow shaft, lamps on the walls, steam drifting up."""
    _fill_rect(ctx, 0, 0, W, H, _grad(ctx, 0, 0, 0, H, [(0, "#2B3340"), (1, "#141820")]))
    for x in (0, 830):                                       # shaft walls with rivets
        _fill_rect(ctx, x, 0, 250, H, "#1E242E")
        for y in range(40, H, 120):
            ctx.arc(x + 40 + (x > 0) * 170, y, 6, 0, 2 * math.pi)
            ctx.set_source_rgb(*rgb("#39424F"))
            ctx.fill()
    for y in (260, 900, 1540):
        _glow(ctx, 210, y, 200, "#FFE6A8", 0.3)
        ellipse(ctx, 215, y, 20, 26)
        paint(ctx, "#FFE6A8", 5)
    for x in (370, 710):
        line(ctx, [(x, -20), (x, H + 20)], INK, 30)
        line(ctx, [(x, -20), (x, H + 20)], "#9AA3AE", 20)
    for y in range(-40, H + 100, 120):
        yy = y + (t * 30) % 120
        line(ctx, [(370, yy), (710, yy)], INK, 24)
        line(ctx, [(370, yy), (710, yy)], "#7F8894", 14)
    for k in range(6):
        u = (t * 0.25 + k / 6) % 1
        _puff(ctx, 200 + k * 140, 1700 - u * 1500, 60 + u * 80, "#D7DDE4", 0.16 * (1 - u))


def bg_deck_night(ctx, t, **_):
    _fill_rect(ctx, 0, 0, W, H, _grad(ctx, 0, 0, 0, 1200, [(0, "#05070F"), (1, "#1A2440")]))
    _stars(ctx, 140, 1000, seed=5, t=t)
    _fill_rect(ctx, 0, 1000, W, 160, "#0B0F1C")
    # lifeboat on davits
    for x in (180, 640):
        line(ctx, [(x, 1240), (x, 880), (x + 60, 840)], "#C9CED6", 14)
    rrect(ctx, 170, 900, 520, 110, 50)
    paint(ctx, "#F2EFE8", 7)
    line(ctx, [(190, 940), (670, 940)], "#C9583B", 10)
    # deck + rail
    _fill_rect(ctx, 0, 1160, W, H - 1160, "#9A7B57")
    for k in range(10):
        line(ctx, [(0, 1160 + k * 80), (W, 1160 + k * 80)], "#7D6244", 4)
    line(ctx, [(0, 1150), (W, 1150)], "#F2EFE8", 12)
    line(ctx, [(0, 1080), (W, 1080)], "#F2EFE8", 10)
    for x in range(0, W + 1, 90):
        line(ctx, [(x, 1080), (x, 1150)], "#F2EFE8", 7)
    _glow(ctx, 900, 700, 300, "#FFE9B0", 0.12)


def bg_sea_night(ctx, t, **_):
    _fill_rect(ctx, 0, 0, W, H, _grad(ctx, 0, 0, 0, 1000, [(0, "#03050B"), (1, "#141C33")]))
    _stars(ctx, 200, 980, seed=9, t=t)
    _fill_rect(ctx, 0, 980, W, H - 980, _grad(ctx, 0, 980, 0, H, [(0, "#0D1426"), (1, "#03060D")]))
    rnd = random.Random(2)
    for _ in range(40):
        x, y = rnd.uniform(0, W), rnd.uniform(1000, H)
        w = rnd.uniform(30, 120)
        dx = math.sin(t * 0.8 + y) * 10
        line(ctx, [(x + dx, y), (x + dx + w, y)], "#2A3A5C", 4, alpha=0.6)


def bg_seabed(ctx, t, **_):
    _fill_rect(ctx, 0, 0, W, H, _grad(ctx, 0, 0, 0, H, [(0, "#0A2A3D"), (0.6, "#061826"), (1, "#020A10")]))
    g = cairo.LinearGradient(540, 0, 540, 1400)
    g.add_color_stop_rgba(0, 0.7, 0.9, 1, 0.16)
    g.add_color_stop_rgba(1, 0.7, 0.9, 1, 0)
    ctx.move_to(420, 0)
    ctx.line_to(660, 0)
    ctx.line_to(1000, 1400)
    ctx.line_to(80, 1400)
    ctx.close_path()
    ctx.set_source(g)
    ctx.fill()
    blob(ctx, [(-50, 1420), (300, 1360), (700, 1390), (1130, 1350), (1130, 2000), (-50, 2000)])
    paint(ctx, "#2E3B3F", 0)
    rnd = random.Random(4)
    for _ in range(70):
        x, y0 = rnd.uniform(0, W), rnd.uniform(0, H)
        y = (y0 - t * rnd.uniform(8, 25)) % H
        ctx.arc(x + math.sin(t + y0) * 6, y, rnd.uniform(1.5, 4), 0, 2 * math.pi)
        ctx.set_source_rgba(0.8, 0.9, 0.85, 0.35)
        ctx.fill()


def bg_plain(ctx, t, color="#1F2A44", **_):
    _fill_rect(ctx, 0, 0, W, H, color)
    ctx.save()
    for k in range(-10, 30):
        x = k * 90 + (t * 20) % 90
        poly(ctx, [(x, 0), (x + 40, 0), (x + 40 - 700, H), (x - 700, H)])
        ctx.set_source_rgba(*rgb(color, 1.08), 0.35)
        ctx.fill()
    ctx.restore()


def bg_stage(ctx, t, color="#141B2B", **_):
    """Dark stage with slow light rays, for the wheel."""
    _fill_rect(ctx, 0, 0, W, H, _grad(ctx, 0, 0, 0, H, [(0, rgb(color, 0.7)), (0.5, color), (1, rgb(color, 0.6))]))
    ctx.save()
    ctx.translate(540, 1000)
    ctx.rotate(t * 0.15)
    for k in range(12):
        ctx.save()
        ctx.rotate(k / 12 * 2 * math.pi)
        poly(ctx, [(0, 0), (-120, -1600), (120, -1600)])
        ctx.set_source_rgba(1, 0.95, 0.8, 0.05)
        ctx.fill()
        ctx.restore()
    ctx.restore()
    _glow(ctx, 540, 1000, 700, "#FFD9A0", 0.18)


BACKGROUNDS = {"stage": bg_stage, "dock": bg_dock, "office": bg_office, "boiler_room": bg_boiler_room, "stairs": bg_stairs,
               "deck_night": bg_deck_night, "sea_night": bg_sea_night, "seabed": bg_seabed, "plain": bg_plain}


# ------------------------------------------------------------------ props
def liner(ctx, x, y, s=1.0, t=0.0, tilt=0.0, smoke=True, lights=False, **_):
    """A four-funnel ocean liner, side view. (x, y) = middle of the waterline."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(tilt)
    ctx.scale(s, s)
    for k in range(4):                                   # funnels
        fx = -250 + k * 150
        if smoke and k < 3:
            for j in range(4):
                u = (t * 0.3 + j / 4 + k * 0.13) % 1
                _puff(ctx, fx + 20 - u * 160, -470 - u * 160, 26 + u * 40, "#4A4A50", 0.5 * (1 - u))
        poly(ctx, [(fx - 30, -270), (fx + 30, -270), (fx + 38, -460), (fx - 22, -460)])
        paint(ctx, "#E3A93E", 5)
        poly(ctx, [(fx - 25, -420), (fx + 36, -420), (fx + 38, -460), (fx - 22, -460)])
        paint(ctx, "#18181C", 5)
    rrect(ctx, -380, -280, 760, 110, 8)                   # superstructure
    paint(ctx, "#F2EFE8", 5)
    for k in range(22):
        ctx.arc(-350 + k * 33, -225, 7, 0, 2 * math.pi)
        ctx.set_source_rgb(*(rgb("#FFE29A") if lights else rgb("#3A4250")))
        ctx.fill()
    poly(ctx, [(-480, -180), (500, -180), (440, 0), (-430, 0)])   # hull
    paint(ctx, "#16171C", 5)
    poly(ctx, [(-455, -60), (470, -60), (440, 0), (-430, 0)])
    paint(ctx, "#A8322D", 0)
    line(ctx, [(-470, -150), (492, -150)], "#E3A93E", 4)
    for k in range(26):
        ctx.arc(-420 + k * 33, -115, 5, 0, 2 * math.pi)
        ctx.set_source_rgb(*(rgb("#FFE29A") if lights else rgb("#5C6270")))
        ctx.fill()
    ctx.restore()


def p_liner(ctx, t, x=540, y=1100, scale=1.0, tilt=0.0, sink=0.0, lights=False, **_):
    """Ship that can tilt and slide under (sink 0..1 over the scene)."""
    u = ease(min(1.0, t / 4.0)) if sink else 0
    liner(ctx, x, y + sink * u * 400, scale, t, tilt * (0.4 + 0.6 * u) if sink else tilt, smoke=not sink, lights=lights)
    if sink:
        _fill_rect(ctx, 0, y + 10, W, H - y, _grad(ctx, 0, y, 0, H, [(0, "#0D1426"), (1, "#03060D")]))


def p_iceberg(ctx, t, x=540, y=1000, scale=1.0, **_):
    ctx.save()
    ctx.translate(x, y + math.sin(t) * 4)
    ctx.scale(scale, scale)
    blob(ctx, [(-260, 0), (-200, -180), (-90, -260), (-10, -420), (80, -300), (170, -330), (260, -120), (300, 0)])
    paint(ctx, "#DDEBF3", 7)
    blob(ctx, [(-10, -420), (80, -300), (170, -330), (260, -120), (300, 0), (120, 0), (60, -160)])
    paint(ctx, "#B6CBD8", 0)
    blob(ctx, [(-300, 0), (300, 0), (380, 160), (-340, 200)])
    paint(ctx, "#2C4A66", 0, alpha=0.5)
    ctx.restore()


def p_paper(ctx, t, x=540, y=760, w=560, h=640, title="", big="", sub="", lines=4, rot=-0.04, **_):
    u = ease_out_back(t / 0.45)
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(u, u)
    rrect(ctx, -w / 2 + 14, -h / 2 + 18, w, h, 10)
    paint(ctx, "#000000", 0, alpha=0.25)
    rrect(ctx, -w / 2, -h / 2, w, h, 10)
    paint(ctx, "#F7F1E1", 7)
    yy = -h / 2 + 90
    if title:
        text(ctx, title, 0, yy, 50, INK, "Courier Prime")
        line(ctx, [(-w / 2 + 50, yy + 30), (w / 2 - 50, yy + 30)], INK, 5)
        yy += 80
    for k in range(lines):
        line(ctx, [(-w / 2 + 50, yy + k * 44), (w / 2 - 50 - (k % 3) * 60, yy + k * 44)], "#B9AE96", 6)
    if big:
        text(ctx, big, 0, h / 2 - 150, 150, "#B3261E", "Lilita One", bold=False)
    if sub:
        text(ctx, sub, 0, h / 2 - 70, 46, INK, "Courier Prime")
    ctx.restore()


def p_thermometer(ctx, t, x=760, y=820, value=0.85, label="120°F", **_):
    u = ease(t / 1.6) * value
    ctx.save()
    ctx.translate(x, y)
    rrect(ctx, -46, -420, 92, 520, 46)
    paint(ctx, "#F2EFE8", 7)
    ctx.arc(0, 140, 80, 0, 2 * math.pi)
    paint(ctx, "#D7372B", 7)
    rrect(ctx, -22, 100 - 500 * u, 44, 500 * u + 20, 10)
    paint(ctx, "#D7372B", 0)
    for k in range(9):
        line(ctx, [(46, -380 + k * 50), (80, -380 + k * 50)], INK, 5)
    _glow(ctx, 0, 140, 220, "#FF5A2A", 0.3 * u)
    if label:
        rrect(ctx, -150, -560, 300, 110, 18)
        paint(ctx, INK, 0)
        text(ctx, label, 0, -478, 84, "#FFD23F", "Lilita One", bold=False)
    ctx.restore()


def p_clock(ctx, t, x=540, y=760, r=230, hour=11, minute=40, label="", spin=False, **_):
    u = ease_out_back(t / 0.4)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(u, u)
    ctx.arc(0, 0, r, 0, 2 * math.pi)
    paint(ctx, "#F7F1E1", 10)
    for k in range(12):
        a = k / 12 * 2 * math.pi
        line(ctx, [(math.cos(a) * r * 0.78, math.sin(a) * r * 0.78), (math.cos(a) * r * 0.9, math.sin(a) * r * 0.9)], INK, 8)
    mm = minute + (t * 60 * 4 if spin else t * 2)
    am = (mm / 60) * 2 * math.pi - math.pi / 2
    ah = ((hour % 12) + mm / 60) / 12 * 2 * math.pi - math.pi / 2
    line(ctx, [(0, 0), (math.cos(ah) * r * 0.5, math.sin(ah) * r * 0.5)], INK, 16)
    line(ctx, [(0, 0), (math.cos(am) * r * 0.75, math.sin(am) * r * 0.75)], INK, 10)
    ctx.arc(0, 0, 16, 0, 2 * math.pi)
    paint(ctx, "#B3261E", 4)
    if label:
        text(ctx, label, 0, r + 120, 110, "#FFD23F", "Lilita One", bold=False, outline=14)
    ctx.restore()


def p_warning_light(ctx, t, x=820, y=420, **_):
    on = (t * 2.2) % 1 < 0.6
    ctx.save()
    ctx.translate(x, y)
    rrect(ctx, -90, -90, 180, 180, 24)
    paint(ctx, "#2A2D33", 7)
    ctx.arc(0, 0, 62, 0, 2 * math.pi)
    paint(ctx, "#FF3B30" if on else "#6B1E1A", 7)
    if on:
        _glow(ctx, 0, 0, 420, "#FF2A1A", 0.45)
    ctx.restore()
    if on:
        ctx.rectangle(0, 0, W, H)
        ctx.set_source_rgba(1, 0.1, 0.05, 0.10)
        ctx.fill()


def p_water(ctx, t, x=0, y=900, side="left", level=0.0, **_):
    """Sea pouring in through the hull, plus water rising over the floor."""
    rnd = random.Random(7)
    d = 1 if side == "left" else -1
    x0 = x if side == "left" else W
    for k in range(70):
        ph = (t * 1.4 + k / 70) % 1
        sp = rnd.uniform(500, 900)
        ang = rnd.uniform(-0.5, 0.25)
        px = x0 + d * ph * sp * math.cos(ang)
        py = y + rnd.uniform(-40, 40) + ph * sp * math.sin(ang) + 500 * ph * ph
        r = rnd.uniform(10, 26) * (1 - ph * 0.5)
        ctx.arc(px, py, r, 0, 2 * math.pi)
        ctx.set_source_rgba(0.55, 0.8, 0.95, 0.75 * (1 - ph * 0.6))
        ctx.fill()
    jet = [(x0, y - 60), (x0 + d * 380, y - 10 + math.sin(t * 14) * 10), (x0 + d * 520, y + 140), (x0 + d * 380, y + 60), (x0, y + 60)]
    blob(ctx, jet)
    paint(ctx, "#7FC4E8", 0, alpha=0.9)
    lv = GROUND - 120 - (level * min(1.0, t / 3.0)) * 260
    ctx.move_to(0, lv)
    for k in range(13):
        xx = k * 90
        ctx.line_to(xx, lv + math.sin(t * 4 + k) * 10)
    ctx.line_to(W, H)
    ctx.line_to(0, H)
    ctx.close_path()
    ctx.set_source_rgba(0.25, 0.55, 0.75, 0.55)
    ctx.fill()


def p_stat(ctx, t, x=540, y=760, big="", small="", color="#B3261E", **_):
    u = ease_out_back(t / 0.45)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(u, u)
    rrect(ctx, -430, -250, 860, 500, 26)
    paint(ctx, "#F7F1E1", 9)
    text(ctx, big, 0, 70, 230, color, "Lilita One", bold=False)
    if small:
        text(ctx, small.upper(), 0, 175, 56, INK, "Courier Prime")
    ctx.restore()


def _icon(ctx, x, y, s, col, a=1.0):
    ctx.arc(x, y - 30 * s, 13 * s, 0, 2 * math.pi)
    ctx.set_source_rgba(*rgb(col), a)
    ctx.fill()
    rrect(ctx, x - 17 * s, y - 14 * s, 34 * s, 44 * s, 12 * s)
    ctx.set_source_rgba(*rgb(col), a)
    ctx.fill()


def p_icons(ctx, t, total=100, highlight=0, cols=14, x=540, y=760, label="", on="#FFD23F", off="#5A6175", size=1.0, **_):
    rows = math.ceil(total / cols)
    s = (1.0 if cols <= 14 else 14 / cols) * size
    gap = 62 * s
    x0 = x - (cols - 1) * gap / 2
    y0 = y - (rows - 1) * gap * 1.25 / 2
    shown = int(min(total, total * ease(t / 1.2) + 1))
    lit = int(highlight * ease((t - 1.0) / 1.2))
    for i in range(shown):
        r, c = divmod(i, cols)
        _icon(ctx, x0 + c * gap, y0 + r * gap * 1.25 + 30 * s, s * 0.95, on if i < lit else off)
    if label:
        text(ctx, label, x, y0 + rows * gap * 1.25 + 90, 64, "#F2EFE8", "Lilita One", bold=False, outline=12)


def p_coal(ctx, t, x=860, y=1420, scale=1.0, fire=False, **_):
    rnd = random.Random(11)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)
    for _ in range(46):
        px, py = rnd.uniform(-220, 220), rnd.uniform(-160, 0)
        if abs(px) > 220 * (1 + py / 200):
            continue
        r = rnd.uniform(18, 34)
        blob(ctx, [(px - r, py), (px - r * 0.3, py - r * 0.9), (px + r * 0.8, py - r * 0.6), (px + r, py + r * 0.4), (px, py + r * 0.6)])
        paint(ctx, rnd.choice(["#23242A", "#2C2D34", "#1B1C21"]), 4)
    if fire:
        for k in range(7):
            ph = (t * 1.6 + k / 7) % 1
            fx = -120 + k * 40 + math.sin(t * 6 + k) * 10
            fy = -120 - ph * 220
            r = 60 * (1 - ph)
            blob(ctx, [(fx - r * 0.6, fy), (fx, fy - r * 1.4), (fx + r * 0.6, fy), (fx, fy + r * 0.5)])
            paint(ctx, "#FF8A2A" if k % 2 else "#FFC94A", 0, alpha=0.85 * (1 - ph * 0.5))
        _glow(ctx, 0, -150, 380, "#FF6A1A", 0.35)
    ctx.restore()


def p_lifeboat(ctx, t, x=540, y=1150, scale=1.0, people=6, **_):
    ctx.save()
    ctx.translate(x, y + math.sin(t * 1.5) * 8)
    ctx.rotate(math.sin(t * 1.2) * 0.03)
    ctx.scale(scale, scale)
    rnd = random.Random(3)
    for k in range(people):
        px = -230 + k * (460 / max(1, people - 1))
        ctx.save()
        ctx.translate(px, -40)
        ellipse(ctx, 0, -90, 32, 36)
        paint(ctx, rnd.choice(["#E9B48E", "#F2C9A5", "#C98E62"]), 5)
        rrect(ctx, -34, -56, 68, 70, 16)
        paint(ctx, rnd.choice(["#D8D2C4", "#3A3F4B", "#7A4E8C", "#22232B"]), 5)
        ctx.restore()
    blob(ctx, [(-330, -60), (330, -60), (280, 40), (-280, 40)])
    paint(ctx, "#F2EFE8", 7)
    line(ctx, [(-320, -40), (320, -40)], "#C9583B", 10)
    ctx.restore()


def p_wreck_boiler(ctx, t, x=540, y=1330, scale=1.0, light=True, **_):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)
    ctx.arc(0, -200, 230, 0, 2 * math.pi)
    paint(ctx, "#6E3B22", 8)
    ctx.arc(0, -200, 200, 0, 2 * math.pi)
    paint(ctx, "#5A2F1B", 0)
    for j in (-1, 0, 1):
        ctx.new_sub_path()
        ctx.arc(j * 100, -150, 40, math.pi, 2 * math.pi)
        ctx.line_to(j * 100 + 40, -100)
        ctx.line_to(j * 100 - 40, -100)
        ctx.close_path()
        paint(ctx, "#1A0F0A", 5)
    rnd = random.Random(5)
    for _ in range(26):
        a, r = rnd.uniform(0, 6.28), rnd.uniform(40, 220)
        ellipse(ctx, math.cos(a) * r, -200 + math.sin(a) * r, rnd.uniform(10, 26), rnd.uniform(6, 14))
        paint(ctx, rnd.choice(["#9C4F24", "#B8662E", "#7C3B1A"]), 0, alpha=0.8)
    blob(ctx, [(-300, 0), (-120, -40), (140, -30), (300, 0), (300, 60), (-300, 60)])
    paint(ctx, "#2E3B3F", 0)
    ctx.restore()
    if light:
        g = cairo.RadialGradient(x, y - 200 * scale, 0, x, y - 200 * scale, 520 * scale)
        g.add_color_stop_rgba(0, 1, 0.95, 0.8, 0.22 + 0.05 * math.sin(t * 2))
        g.add_color_stop_rgba(1, 1, 0.95, 0.8, 0)
        ctx.set_source(g)
        ctx.arc(x, y - 200 * scale, 520 * scale, 0, 2 * math.pi)
        ctx.fill()


def p_calendar(ctx, t, x=540, y=760, month="APRIL", day="14", year="1912", **_):
    u = ease_out_back(t / 0.4)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(u, u)
    rrect(ctx, -230, -260, 460, 520, 24)
    paint(ctx, "#F7F1E1", 9)
    rrect(ctx, -230, -260, 460, 130, 24)
    paint(ctx, "#B3261E", 9)
    text(ctx, month, 0, -170, 70, "#F7F1E1", "Lilita One", bold=False)
    text(ctx, day, 0, 120, 260, INK, "Lilita One", bold=False)
    text(ctx, year, 0, 210, 56, INK, "Courier Prime")
    ctx.restore()


def p_steam(ctx, t, x=540, y=1300, n=5, **_):
    for k in range(n):
        u = (t * 0.35 + k / n) % 1
        _puff(ctx, x + math.sin(k * 2.1) * 220, y - u * 900, 70 + u * 120, "#DCE3EA", 0.22 * (1 - u))


def p_sled(ctx, t, x=540, y=900, scale=1.0, **_):
    ctx.save()
    ctx.translate(x + math.sin(t * 0.7) * 20, y + math.sin(t * 1.1) * 12)
    ctx.scale(scale, scale)
    line(ctx, [(0, -140), (0, -1200)], "#8A9099", 6)
    rrect(ctx, -170, -140, 340, 200, 16)
    paint(ctx, "#E3B23C", 7)
    for xx in (-110, 0, 110):
        line(ctx, [(xx, -140), (xx, 60)], "#2A2D33", 8)
    for xx in (-90, 90):
        ctx.arc(xx, 80, 30, 0, 2 * math.pi)
        paint(ctx, "#F2EFE8", 6)
    ctx.restore()
    g = cairo.LinearGradient(x, y + 80, x, y + 900)
    g.add_color_stop_rgba(0, 1, 0.97, 0.85, 0.35)
    g.add_color_stop_rgba(1, 1, 0.97, 0.85, 0)
    ctx.move_to(x - 120, y + 80)
    ctx.line_to(x + 120, y + 80)
    ctx.line_to(x + 420, y + 900)
    ctx.line_to(x - 420, y + 900)
    ctx.close_path()
    ctx.set_source(g)
    ctx.fill()


WHEEL_COLORS = ["#B3261E", "#F4ECD8", "#1F2A44", "#E3A93E", "#2F6B5A", "#F4ECD8", "#6A3D7A", "#E3A93E"]


def wheel_angle(t, n, target, spin=3.4, turns=4, landed=False, **_):
    """Wheel rotation at time t: eases out and stops with segment `target` under the pointer (top)."""
    seg = 2 * math.pi / n
    final = -math.pi / 2 - (target + 0.5) * seg
    if landed:
        return final
    u = max(0.0, min(1.0, t / spin))
    e = 1 - (1 - u) ** 3.2
    return final - (1 - e) * turns * 2 * math.pi


def wheel_ticks(n, target, spin=3.4, turns=4, **_):
    """Times when a segment edge passes the pointer (for the clicking sound)."""
    seg = 2 * math.pi / n
    out, last = [], None
    for i in range(int(spin * 1000) + 1):
        tt = i / 1000
        k = math.floor((wheel_angle(tt, n, target, spin, turns) + math.pi / 2) / seg)
        if last is not None and k != last:
            out.append(tt)
        last = k
    return out


def p_wheel(ctx, t, x=540, y=1000, r=430, labels=(), target=0, spin=3.4, turns=4, landed=False, title="", **_):
    n = len(labels)
    seg = 2 * math.pi / n
    th = wheel_angle(t, n, target, spin, turns, landed)
    done = landed or t >= spin
    if title:
        text(ctx, title, x, y - r - 170, 120, "#FFFFFF", "Lilita One", bold=False, outline=16)
    ctx.save()
    ctx.translate(x, y)
    ctx.arc(0, 0, r + 46, 0, 2 * math.pi)
    paint(ctx, "#2A1E18", 9)
    for k in range(24):                                     # marquee bulbs
        a = k / 24 * 2 * math.pi
        on = (k + int(t * 8)) % 2 == 0 if not done else (int(t * 4) % 2 == 0)
        ctx.arc(math.cos(a) * (r + 24), math.sin(a) * (r + 24), 9, 0, 2 * math.pi)
        ctx.set_source_rgb(*(rgb("#FFE9A8") if on else rgb("#6B5A3A")))
        ctx.fill()
    for i in range(n):
        a0 = th + i * seg
        ctx.move_to(0, 0)
        ctx.arc(0, 0, r, a0, a0 + seg)
        ctx.close_path()
        col = WHEEL_COLORS[i % len(WHEEL_COLORS)]
        if done and i == target:
            col = rgb(col, 1.25) if (int(t * 6) % 2 == 0 or landed) else col
        paint(ctx, col, 6)
    for i, lab in enumerate(labels):
        a = th + (i + 0.5) * seg
        col = WHEEL_COLORS[i % len(WHEEL_COLORS)]
        dark = sum(rgb(col)) < 1.4
        ctx.save()
        ctx.rotate(a)
        size = 44
        wdt = text_width(ctx, lab, size, "Lilita One", False)
        size = min(size, size * (r * 0.66) / max(wdt, 1))
        text(ctx, lab, r * 0.26, size * 0.36, size, "#FFFFFF" if dark else INK, "Lilita One", bold=False, align="left")
        ctx.restore()
    if done:                                                 # winner glow
        a0 = th + target * seg
        ctx.move_to(0, 0)
        ctx.arc(0, 0, r, a0, a0 + seg)
        ctx.close_path()
        ctx.set_source_rgba(1, 0.95, 0.7, 0.18 + 0.12 * math.sin(t * 9))
        ctx.fill()
    ctx.arc(0, 0, 70, 0, 2 * math.pi)
    paint(ctx, "#F4ECD8", 8)
    ctx.arc(0, 0, 30, 0, 2 * math.pi)
    paint(ctx, "#B3261E", 6)
    ctx.restore()
    # pointer: flicks back as each edge passes
    frac = ((th + math.pi / 2) / seg) % 1.0
    flick = 0 if done else max(0.0, 0.35 - frac * 1.2)
    ctx.save()
    ctx.translate(x, y - r - 30)
    ctx.rotate(-flick)
    poly(ctx, [(-44, -50), (44, -50), (0, 60)])
    paint(ctx, "#B3261E", 8)
    ctx.restore()


PROPS = {"wheel": p_wheel, "sled": p_sled, "liner": p_liner, "iceberg": p_iceberg, "paper": p_paper, "thermometer": p_thermometer, "clock": p_clock,
         "warning_light": p_warning_light, "water": p_water, "stat": p_stat, "icons": p_icons, "coal": p_coal,
         "lifeboat": p_lifeboat, "wreck_boiler": p_wreck_boiler, "calendar": p_calendar, "steam": p_steam}
