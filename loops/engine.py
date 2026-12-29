"""Physics-loop engine: many kinds of satisfying simulations, each randomized (container, colors, speeds, sound),
rendered to 1080x1920 with motion trails and no text on screen.

A mode is a function (rnd, params) -> Sim. Add new modes to MODES; run_loops.py picks among them."""
import colorsys, math, os, random, subprocess
from pathlib import Path

skia = None                     # imported on first render, so the physics can be tested without it

W, H, FPS = 1080, 1920, 30
CX, CY = W / 2, H / 2 + 20


# ------------------------------------------------------------------ colors
def _rgb(h, s, v, a=255):
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, max(0, min(1, s)), max(0, min(1, v)))
    return (int(r * 255), int(g * 255), int(b * 255), int(a))


class Palette:
    """color(i, t): i = which object, t = time. A few looks, picked at random per video."""
    KINDS = ["rainbow", "rainbow", "neon", "neon", "fire", "ocean", "candy", "pastel", "mono", "sunset", "toxic"]

    def __init__(self, rnd, kind=None):
        self.kind = kind or rnd.choice(self.KINDS)
        self.base = rnd.random()
        self.speed = rnd.choice([0.02, 0.05, 0.1])
        self.bg = {"mono": (6, 6, 8), "fire": (12, 4, 4), "ocean": (2, 8, 16), "candy": (14, 6, 18),
                   "toxic": (4, 10, 4), "sunset": (14, 6, 12)}.get(self.kind, rnd.choice([(0, 0, 0), (6, 4, 16), (2, 6, 14), (8, 8, 10)]))
        self.sets = {"neon": [(0.5, 1, 1), (0.83, 1, 1), (0.16, 1, 1), (0.33, 1, 1), (0.07, 1, 1)],
                     "candy": [(0.92, 0.55, 1), (0.78, 0.5, 1), (0.5, 0.5, 1), (0.42, 0.45, 1)],
                     "toxic": [(0.3, 1, 1), (0.22, 1, 1), (0.14, 1, 1), (0.36, 0.8, 0.9)]}

    def color(self, i, t=0.0, a=255):
        k = self.kind
        if k == "rainbow":
            return _rgb(self.base + i * 0.07 + t * self.speed, 0.85, 1, a)
        if k == "pastel":
            return _rgb(self.base + i * 0.09 + t * self.speed, 0.4, 1, a)
        if k == "fire":
            return _rgb(0.0 + 0.14 * ((i * 0.13 + t * 0.1) % 1), 0.95, 1, a)
        if k == "ocean":
            return _rgb(0.48 + 0.16 * ((i * 0.11 + t * 0.08) % 1), 0.8, 1, a)
        if k == "sunset":
            return _rgb(0.88 + 0.2 * ((i * 0.1 + t * 0.06) % 1), 0.75, 1, a)
        if k == "mono":
            v = 0.75 + 0.25 * math.sin(i * 1.7 + t)
            return _rgb(0, 0, v, a)
        h, s, v = self.sets[k][i % len(self.sets[k])]
        return _rgb(h, s, v, a)


# ------------------------------------------------------------------ simulation record
class Sim:
    def __init__(self, name, pal, fade=0.12):
        self.name, self.pal, self.fade = name, pal, fade
        self.frames, self.events, self.end = [], [], None

    def hit(self, t, s=1.0):
        self.events.append((t, "hit", s))

    def frame(self, trail, top):
        """trail: things that leave motion trails; top: things drawn crisp on top (containers, lines, bobs)."""
        self.frames.append((trail, top))

    @property
    def duration(self):
        return len(self.frames) / FPS


class Ball:
    __slots__ = ("x", "y", "vx", "vy", "r", "i", "last")

    def __init__(self, x, y, vx, vy, r, i=0):
        self.x, self.y, self.vx, self.vy, self.r, self.i, self.last = x, y, vx, vy, r, i, -9.0


def wall_circle(b, cx, cy, R, t, min_speed=0.0, e=1.0):
    """Keep b inside a circle. Returns the bounce strength (0 if no bounce)."""
    dx, dy = b.x - cx, b.y - cy
    d = math.hypot(dx, dy) or 1e-9
    if d + b.r < R:
        return 0.0
    nx, ny = dx / d, dy / d
    vn = b.vx * nx + b.vy * ny
    over = d + b.r - R
    b.x -= nx * over
    b.y -= ny * over
    if vn <= 0:
        return 0.0
    b.vx -= (1 + e) * vn * nx
    b.vy -= (1 + e) * vn * ny
    sp = math.hypot(b.vx, b.vy)
    if min_speed and sp < min_speed:
        b.vx, b.vy = b.vx / sp * min_speed, b.vy / sp * min_speed
    if t - b.last < 0.08:                       # sliding along the wall: not a new bounce
        return 0.0
    b.last = t
    return min(1.0, vn / 900)


def poly_points(cx, cy, R, n, ang):
    return [(cx + R * math.cos(ang + 2 * math.pi * k / n), cy + R * math.sin(ang + 2 * math.pi * k / n)) for k in range(n)]


def wall_poly(b, pts, t, omega=0.0, cx=CX, cy=CY, open_edge=None, min_speed=0.0):
    """Keep b inside a convex polygon (points counter-clockwise on screen). The open edge lets it through.
    Returns (strength, escaped_through_open_edge)."""
    n = len(pts)
    hit, escaped = 0.0, False
    for k in range(n):
        (ax, ay), (bx, by) = pts[k], pts[(k + 1) % n]
        ex, ey = bx - ax, by - ay
        L = math.hypot(ex, ey) or 1e-9
        ux, uy = ex / L, ey / L
        nx, ny = -uy, ux                                     # inward normal (toward the center)
        if (cx - ax) * nx + (cy - ay) * ny < 0:
            nx, ny = -nx, -ny
        d = (b.x - ax) * nx + (b.y - ay) * ny               # distance inside the edge
        s = (b.x - ax) * ux + (b.y - ay) * uy
        if d >= b.r or s < -b.r or s > L + b.r:
            continue
        if k == open_edge:
            if d < 0:
                escaped = True
            continue
        if d < -2 * b.r:                                     # already well outside (came through the gap)
            continue
        wx, wy = -omega * (b.y - cy), omega * (b.x - cx)     # the wall is spinning: hit it, get pushed along
        rvx, rvy = b.vx - wx, b.vy - wy
        vn = rvx * nx + rvy * ny
        b.x += nx * (b.r - d)
        b.y += ny * (b.r - d)
        if vn < 0:
            b.vx -= 2 * vn * nx
            b.vy -= 2 * vn * ny
            sp = math.hypot(b.vx, b.vy)
            if min_speed and sp < min_speed:
                b.vx, b.vy = b.vx / sp * min_speed, b.vy / sp * min_speed
            if t - b.last >= 0.08:
                b.last = t
                hit = max(hit, min(1.0, -vn / 900))
    return hit, escaped


def _shatter(parts, rnd, pts_or_circle, t, color):
    for _ in range(80):
        if isinstance(pts_or_circle, tuple):
            cx, cy, R = pts_or_circle
            th = rnd.uniform(0, 2 * math.pi)
            x, y = cx + R * math.cos(th), cy + R * math.sin(th)
            vx, vy = math.cos(th) * rnd.uniform(150, 650), math.sin(th) * rnd.uniform(150, 650)
        else:
            (ax, ay), (bx, by) = rnd.choice(list(zip(pts_or_circle, pts_or_circle[1:] + pts_or_circle[:1])))
            u = rnd.random()
            x, y = ax + (bx - ax) * u, ay + (by - ay) * u
            th = math.atan2(y - CY, x - CX)
            vx, vy = math.cos(th) * rnd.uniform(150, 650), math.sin(th) * rnd.uniform(150, 650)
        parts.append([x, y, vx, vy, t, color])


def _step_parts(parts, t, g=900):
    keep = []
    for p in parts:
        if t - p[4] < 1.4:
            p[0] += p[2] / FPS
            p[1] += p[3] / FPS
            p[3] += g / FPS
            keep.append(p)
    return keep, [("dot", p[0], p[1], 5, p[5][:3] + (int(255 * min(1, max(0, 1 - (t - p[4]) / 1.4))),)) for p in keep]


# ------------------------------------------------------------------ modes
def mode_grow(rnd):
    """One ball grows a little every bounce until it fills the container."""
    pal = Palette(rnd)
    s = Sim("grow", pal, fade=rnd.uniform(0.08, 0.2))
    poly = rnd.random() < 0.45
    n = rnd.choice([3, 4, 5, 6, 8]) if poly else 0
    R = rnd.uniform(380, 450)
    w = rnd.choice([-1, 1]) * rnd.uniform(0.3, 0.9) if poly else 0
    g = rnd.uniform(1200, 1800)
    grow = rnd.uniform(1.8, 3.2)
    b = Ball(CX + rnd.uniform(-40, 40), CY - 120, rnd.uniform(-450, 450), 0, 20, 0)
    ang, sub = rnd.random(), 8
    limit = R * (0.86 * math.cos(math.pi / n) if poly else 0.9)       # biggest ball that still fits
    for f in range(int(48 * FPS)):
        t = f / FPS
        for k in range(sub):
            dt = 1 / FPS / sub
            tt = t + k * dt
            ang += w * dt
            b.vy += g * dt
            b.x += b.vx * dt
            b.y += b.vy * dt
            if poly:
                h, _ = wall_poly(b, poly_points(CX, CY, R, n, ang), tt, w, min_speed=760)
            else:
                h = wall_circle(b, CX, CY, R, tt, min_speed=760)
            if h and s.end is None:
                s.hit(tt, h)
                b.r += grow
                b.i += 1
        cont = ("poly", poly_points(CX, CY, R, n, ang), pal.color(0, t), 8, None) if poly else ("ring", CX, CY, R, pal.color(0, t), 8)
        s.frame([("ball", b.x, b.y, b.r, pal.color(b.i, t, 170))], [cont, ("ball", b.x, b.y, b.r, pal.color(b.i, t))])
        if s.end is None and b.r >= limit:
            s.end = t
            s.events.append((t, "end", 1))
        if s.end is not None and t - s.end > 2.2:
            break
    return s


def mode_multiply(rnd):
    """Every bounce of the leader adds another ball."""
    pal = Palette(rnd)
    s = Sim("multiply", pal, fade=rnd.uniform(0.15, 0.3))
    R = rnd.uniform(400, 460)
    poly = rnd.random() < 0.35
    n = rnd.choice([4, 5, 6]) if poly else 0
    w = rnd.uniform(0.3, 0.7) * rnd.choice([-1, 1]) if poly else 0
    cap = rnd.choice([60, 80, 100])
    lead = Ball(CX, CY - 150, rnd.uniform(-400, 400), 0, 24, 0)
    balls = [lead]
    ang, g = 0.0, rnd.uniform(1200, 1600)
    for f in range(int(48 * FPS)):
        t = f / FPS
        for k in range(6):
            dt = 1 / FPS / 6
            tt = t + k * dt
            ang += w * dt
            pts = poly_points(CX, CY, R, n, ang) if poly else None
            for b in list(balls):
                b.vy += g * dt
                b.x += b.vx * dt
                b.y += b.vy * dt
                h = wall_poly(b, pts, tt, w, min_speed=700)[0] if poly else wall_circle(b, CX, CY, R, tt, min_speed=700)
                if h:
                    s.hit(tt, h * (1 if b is lead else 0.5))
                    if b is lead and len(balls) < cap:
                        balls.append(Ball(CX + rnd.uniform(-30, 30), CY - 120, rnd.uniform(-500, 500), rnd.uniform(-300, 100), 14, len(balls)))
        cont = ("poly", poly_points(CX, CY, R, n, ang), pal.color(0, t), 8, None) if poly else ("ring", CX, CY, R, pal.color(0, t), 8)
        s.frame([("ball", b.x, b.y, b.r, pal.color(b.i, t, 150)) for b in balls],
                [cont] + [("ball", b.x, b.y, b.r + (6 if b is lead else 0), (255, 255, 255, 255) if b is lead else pal.color(b.i, t))
                          for b in balls])
        if s.end is None and len(balls) >= cap:
            s.end = t + 2.5
            s.events.append((s.end, "end", 1))
        if s.end is not None and t - s.end > 2.0:
            break
    return s


def mode_rings(rnd):
    """Trapped inside spinning rings with gaps; each ring shatters as the ball gets through."""
    pal = Palette(rnd)
    s = Sim("rings", pal, fade=rnd.uniform(0.1, 0.25))
    n = rnd.randint(8, 13)
    rings = [dict(r=100 + k * (440 - 100) / (n - 1), a=rnd.uniform(0, 6.3), w=(1 if k % 2 else -1) * rnd.uniform(0.8, 1.9),
                  gap=rnd.uniform(0.5, 0.75), alive=True, k=k) for k in range(n)]
    b = Ball(CX, CY, rnd.uniform(-300, 300), -200, 14, 0)
    parts, g = [], rnd.uniform(1100, 1600)
    for f in range(int(50 * FPS)):
        t = f / FPS
        for k in range(8):
            dt = 1 / FPS / 8
            tt = t + k * dt
            for r in rings:
                r["a"] += r["w"] * dt
            b.vy += g * dt
            b.x += b.vx * dt
            b.y += b.vy * dt
            ring = next((r for r in rings if r["alive"]), None)
            if ring is None:
                continue
            dx, dy = b.x - CX, b.y - CY
            if math.hypot(dx, dy) + b.r >= ring["r"]:
                if (math.atan2(dy, dx) - ring["a"]) % (2 * math.pi) < ring["gap"]:
                    ring["alive"] = False
                    s.events.append((tt, "break", 1))
                    _shatter(parts, rnd, (CX, CY, ring["r"]), tt, pal.color(ring["k"], tt))
                    continue
                h = wall_circle(b, CX, CY, ring["r"], tt, min_speed=820)
                if h:
                    s.hit(tt, h)
                    b.i += 1
        parts, pdraw = _step_parts(parts, t)
        top = [("arc", CX, CY, r["r"], math.degrees(r["a"] + r["gap"]), 360 - math.degrees(r["gap"]), pal.color(r["k"], t), 9)
               for r in rings if r["alive"]]
        s.frame([("ball", b.x, b.y, b.r, pal.color(b.i, t, 170))], top + pdraw + [("ball", b.x, b.y, b.r, pal.color(b.i, t))])
        if s.end is None and not any(r["alive"] for r in rings):
            s.end = t
            s.events.append((t, "end", 1))
        if s.end is not None and t - s.end > 2.2:
            break
    return s


def mode_polygons(rnd):
    """Nested spinning polygons, each missing one side. Get through the gap and that polygon shatters."""
    pal = Palette(rnd)
    s = Sim("polygons", pal, fade=rnd.uniform(0.1, 0.22))
    sides = rnd.choice([4, 5, 6, 6, 8, 8])
    gap = rnd.uniform(26, 40)
    radii, R = [], rnd.uniform(95, 125)
    while R < 475:                                   # each one fits wholly inside the next
        radii.append(R)
        R = max(R + gap, (R + 24) / math.cos(math.pi / sides))
    shapes = [dict(R=r, n=sides, a=rnd.uniform(0, 6.3), w=(1 if k % 2 else -1) * rnd.uniform(0.5, 1.2), alive=True, k=k)
              for k, r in enumerate(radii)]
    b = Ball(CX, CY, rnd.uniform(-250, 250), -150, 13, 0)
    parts, g = [], rnd.uniform(1000, 1500)
    for f in range(int(50 * FPS)):
        t = f / FPS
        for k in range(8):
            dt = 1 / FPS / 8
            tt = t + k * dt
            for p in shapes:
                p["a"] += p["w"] * dt
            b.vy += g * dt
            b.x += b.vx * dt
            b.y += b.vy * dt
            p = next((p for p in shapes if p["alive"]), None)
            if p is None:
                continue
            pts = poly_points(CX, CY, p["R"], p["n"], p["a"])
            h, esc = wall_poly(b, pts, tt, p["w"], open_edge=0, min_speed=800)
            if h:
                s.hit(tt, h)
                b.i += 1
            if esc or math.hypot(b.x - CX, b.y - CY) > p["R"] + b.r:
                p["alive"] = False
                s.events.append((tt, "break", 1))
                _shatter(parts, rnd, pts, tt, pal.color(p["k"], tt))
        parts, pdraw = _step_parts(parts, t)
        top = [("poly", poly_points(CX, CY, p["R"], p["n"], p["a"]), pal.color(p["k"], t), 9, 0) for p in shapes if p["alive"]]
        s.frame([("ball", b.x, b.y, b.r, pal.color(b.i, t, 170))], top + pdraw + [("ball", b.x, b.y, b.r, pal.color(b.i, t))])
        if s.end is None and not any(p["alive"] for p in shapes):
            s.end = t
            s.events.append((t, "end", 1))
        if s.end is not None and t - s.end > 2.2:
            break
    return s


def mode_lines(rnd):
    """Every bounce pins a string to the wall that follows the ball around: string art that builds itself."""
    pal = Palette(rnd)
    s = Sim("lines", pal, fade=0.35)
    R = rnd.uniform(400, 450)
    cap = rnd.choice([36, 44, 52, 60])
    b = Ball(CX + rnd.uniform(-50, 50), CY - 100, rnd.uniform(-500, 500), 0, 18, 0)
    pins, g = [], rnd.uniform(1100, 1500)
    for f in range(int(46 * FPS)):
        t = f / FPS
        for k in range(8):
            dt = 1 / FPS / 8
            tt = t + k * dt
            b.vy += g * dt
            b.x += b.vx * dt
            b.y += b.vy * dt
            h = wall_circle(b, CX, CY, R, tt, min_speed=820)
            if h and len(pins) < cap:
                s.hit(tt, h)
                d = math.hypot(b.x - CX, b.y - CY) or 1
                pins.append((CX + (b.x - CX) / d * R, CY + (b.y - CY) / d * R, len(pins)))
        top = [("ring", CX, CY, R, pal.color(0, t), 6)]
        top += [("line", px, py, b.x, b.y, pal.color(i, t, 200), 2.5) for px, py, i in pins]
        top.append(("ball", b.x, b.y, b.r, (255, 255, 255, 255)))
        s.frame([], top)
        if s.end is None and len(pins) >= cap:
            s.end = t + 1.0
            s.events.append((s.end, "end", 1))
        if s.end is not None and t - s.end > 2.0:
            break
    if s.end is None:
        s.end = s.duration
    return s


def mode_chaos(rnd):
    """Hundreds of balls dropped from almost exactly the same spot: one ball at first, then chaos."""
    pal = Palette(rnd, rnd.choice(["rainbow", "rainbow", "pastel", "sunset", "ocean", "fire"]))
    s = Sim("chaos", pal, fade=rnd.uniform(0.18, 0.35))
    n = rnd.choice([120, 160, 200, 250])
    R = rnd.uniform(400, 460)
    x0, vx0 = CX + rnd.uniform(-60, 60), rnd.uniform(-350, 350)
    balls = [Ball(x0 + i * 0.002, CY - 200, vx0, 0, 10, i) for i in range(n)]
    g, dur = rnd.uniform(1100, 1500), rnd.uniform(30, 40)
    for f in range(int(dur * FPS)):
        t = f / FPS
        for k in range(6):
            dt = 1 / FPS / 6
            tt = t + k * dt
            for b in balls:
                b.vy += g * dt
                b.x += b.vx * dt
                b.y += b.vy * dt
                h = wall_circle(b, CX, CY, R, tt, min_speed=600)
                if h:
                    s.hit(tt, h * 0.6)
        draw = [("ball", b.x, b.y, b.r, pal.color(b.i / n * 12, t, 200)) for b in balls]
        s.frame(draw, [("ring", CX, CY, R, (255, 255, 255, 200), 5)])
    s.end = s.duration - 1.5
    s.events.append((s.end, "end", 1))
    return s


def mode_split(rnd):
    """Every bounce splits a ball in two, smaller each time."""
    pal = Palette(rnd)
    s = Sim("split", pal, fade=rnd.uniform(0.15, 0.3))
    R, cap = rnd.uniform(410, 460), rnd.choice([128, 200, 256])
    split_p = rnd.uniform(0.12, 0.22)
    balls = [Ball(CX, CY - 150, rnd.uniform(-300, 300), 0, 46, 0)]
    g = rnd.uniform(1100, 1500)
    for f in range(int(46 * FPS)):
        t = f / FPS
        for k in range(6):
            dt = 1 / FPS / 6
            tt = t + k * dt
            born = []
            for b in balls:
                b.vy += g * dt
                b.x += b.vx * dt
                b.y += b.vy * dt
                h = wall_circle(b, CX, CY, R, tt, min_speed=650)
                if h:
                    s.hit(tt, h * min(1, b.r / 30))
                    if b.r > 7 and len(balls) + len(born) < cap and rnd.random() < split_p:
                        b.r *= 0.82
                        th = rnd.uniform(0.25, 0.5)
                        c, sn = math.cos(th), math.sin(th)
                        nb = Ball(b.x, b.y, b.vx * c - b.vy * sn, b.vx * sn + b.vy * c, b.r, b.i + 1)
                        b.vx, b.vy = b.vx * c + b.vy * sn, -b.vx * sn + b.vy * c
                        born.append(nb)
            balls += born
        s.frame([("ball", b.x, b.y, b.r, pal.color(b.i, t, 160)) for b in balls],
                [("ring", CX, CY, R, pal.color(0, t), 7)] + [("ball", b.x, b.y, b.r, pal.color(b.i, t)) for b in balls])
        if s.end is None and len(balls) >= cap:
            s.end = t + 3.0
            s.events.append((s.end, "end", 1))
        if s.end is not None and t - s.end > 2.0:
            break
    return s


def mode_shrink(rnd):
    """The walls close in a little every bounce. Faster and faster, until there's no room left."""
    pal = Palette(rnd)
    s = Sim("shrink", pal, fade=rnd.uniform(0.1, 0.2))
    R = 470.0
    poly = rnd.random() < 0.4
    n = rnd.choice([3, 4, 6]) if poly else 0
    w = rnd.uniform(0.4, 1.0) * rnd.choice([-1, 1]) if poly else 0
    rate = rnd.uniform(0.955, 0.975)
    k_in = math.cos(math.pi / n) if poly else 1.0                     # how far the walls are from the center
    b = Ball(CX, CY - 100, rnd.uniform(-400, 400), 0, 22, 0)
    ang, g = 0.0, rnd.uniform(900, 1300)
    for f in range(int(48 * FPS)):
        t = f / FPS
        for k in range(10):
            dt = 1 / FPS / 10
            tt = t + k * dt
            ang += w * dt
            b.vy += g * dt * (R / 470)
            b.x += b.vx * dt
            b.y += b.vy * dt
            h = wall_poly(b, poly_points(CX, CY, R, n, ang), tt, w, min_speed=700)[0] if poly else wall_circle(b, CX, CY, R, tt, min_speed=700)
            if h and s.end is None:
                s.hit(tt, h)
                R = max(b.r * 1.12 / k_in, R * rate)
                b.i += 1
        cont = ("poly", poly_points(CX, CY, R, n, ang), pal.color(b.i, t), 8, None) if poly else ("ring", CX, CY, R, pal.color(b.i, t), 8)
        s.frame([("ball", b.x, b.y, b.r, pal.color(b.i, t, 170))], [cont, ("ball", b.x, b.y, b.r, (255, 255, 255, 255))])
        if s.end is None and R * k_in <= b.r * 1.15:
            s.end = t
            s.events.append((t, "end", 1))
        if s.end is not None and t - s.end > 2.0:
            break
    return s


def mode_pendulums(rnd):
    """A pendulum wave: each one swings a little faster than the one next to it, so patterns form and dissolve.
    Every swing through the middle plays that pendulum's note."""
    pal = Palette(rnd, rnd.choice(["rainbow", "rainbow", "pastel", "neon", "ocean", "sunset"]))
    s = Sim("pendulums", pal, fade=rnd.uniform(0.2, 0.4))
    n = rnd.choice([12, 15, 18, 21, 24])
    T = rnd.choice([30, 36, 40])                      # all line up again after T seconds
    K = rnd.choice([12, 15, 18])
    amp = rnd.uniform(0.42, 0.52)
    top_y, Lmin, Lmax = 400, 200, 1020
    freqs = [(K + i) / T for i in range(n)]
    lens = [Lmax - (Lmax - Lmin) * i / (n - 1) for i in range(n)]    # longest = slowest, all on one pivot
    rad = max(12, min(24, (Lmax - Lmin) / (n - 1) * 0.42))
    strings = rnd.random() < 0.5
    prev = [0.0] * n
    for f in range(int((T + 2) * FPS)):
        t = f / FPS
        trail, top = [], [("glow", CX, top_y, 14, (230, 230, 240, 255))]
        for i in range(n):
            ph = 2 * math.pi * freqs[i] * t
            th = amp * math.cos(ph)
            L = lens[i]
            bx, by = CX + L * math.sin(th), top_y + L * math.cos(th)
            if prev[i] > 0 >= math.sin(ph):                          # swinging through the middle, one way
                s.events.append((t, "note", round((n - 1 - i) * 13 / (n - 1))))
            prev[i] = math.sin(ph)
            col = pal.color(i, t)
            if strings:
                top.append(("line", CX, top_y, bx, by, (255, 255, 255, 40), 1.5))
            trail.append(("ball", bx, by, rad, col[:3] + (150,)))
            top.append(("ball", bx, by, rad, col))
        s.frame(trail, top)
    s.end = T
    s.events.append((T - 0.1, "end", 1))
    return s


def mode_orbit(rnd):
    """Balls orbit a glowing center inside a ring; every hit on the ring rings a note."""
    pal = Palette(rnd)
    s = Sim("orbit", pal, fade=rnd.uniform(0.04, 0.1))
    R = rnd.uniform(420, 470)
    n = rnd.randint(4, 10)
    GM = rnd.uniform(2.0e7, 4.0e7)
    balls = []
    for i in range(n):
        r0 = rnd.uniform(140, 380)
        th = rnd.uniform(0, 2 * math.pi)
        v = math.sqrt(GM / r0) * rnd.uniform(1.05, 1.5)
        balls.append(Ball(CX + r0 * math.cos(th), CY + r0 * math.sin(th), -v * math.sin(th), v * math.cos(th), rnd.uniform(9, 16), i))
    dur = rnd.uniform(30, 40)
    for f in range(int(dur * FPS)):
        t = f / FPS
        for k in range(10):
            dt = 1 / FPS / 10
            tt = t + k * dt
            for b in balls:
                dx, dy = CX - b.x, CY - b.y
                d2 = max(dx * dx + dy * dy, 60 ** 2)
                a = GM / d2
                d = math.sqrt(d2)
                b.vx += a * dx / d * dt
                b.vy += a * dy / d * dt
                vr = (b.x - CX) * b.vx + (b.y - CY) * b.vy
                b.x += b.vx * dt
                b.y += b.vy * dt
                if vr < 0 <= (b.x - CX) * b.vx + (b.y - CY) * b.vy and d < 230 and tt - b.last > 0.25:
                    b.last = tt                                           # whipping round the center
                    s.hit(tt, 0.5)
                h = wall_circle(b, CX, CY, R, tt)
                if h:
                    s.hit(tt, h)
        top = [("ring", CX, CY, R, pal.color(0, t), 6), ("glow", CX, CY, 46, (255, 240, 200, 255))]
        top += [("ball", b.x, b.y, b.r, pal.color(b.i, t)) for b in balls]
        s.frame([("ball", b.x, b.y, b.r * 0.8, pal.color(b.i, t, 200)) for b in balls], top)
    s.end = s.duration - 1.5
    s.events.append((s.end, "end", 1))
    return s


class _Bead(Ball):
    __slots__ = ("st", "sx", "sy", "col", "peg")  # st: 0 falling through the pegs, 1 dropping into its bin, 2 landed


def _seg_bounce(b, ax, ay, bx, by, e, half_w=3.0):
    """Keep b off a straight wall from (ax, ay) to (bx, by) with round ends. Returns the speed into the wall."""
    ex, ey = bx - ax, by - ay
    u = max(0.0, min(1.0, ((b.x - ax) * ex + (b.y - ay) * ey) / ((ex * ex + ey * ey) or 1e-9)))
    dx, dy = b.x - (ax + ex * u), b.y - (ay + ey * u)
    d, rr = math.hypot(dx, dy), b.r + half_w
    if d >= rr or d < 1e-9:
        return 0.0
    nx, ny = dx / d, dy / d
    b.x += nx * (rr - d)
    b.y += ny * (rr - d)
    vn = b.vx * nx + b.vy * ny
    if vn >= 0:
        return 0.0
    b.vx -= (1 + e) * vn * nx
    b.vy -= (1 + e) * vn * ny
    return -vn


def mode_galton(rnd):
    """A Galton board: balls pour out of a hopper, bounce down through rows of pegs and stack up in bins, and a
    bell curve builds itself. The first few balls plink off every peg; after that every ball that lands plays a note."""
    pal = Palette(rnd)
    s = Sim("galton", pal, fade=rnd.uniform(0.22, 0.4))
    rows = rnd.choice([8, 10, 10, 12, 12, 14])
    nb = rows + 1                                    # bins (odd, so the middle one sits right under the spout)
    tri = rnd.random() < 0.6                         # classic triangle of pegs, or a full rectangle of them
    dx = rnd.uniform(860, 940) / nb
    xb = nb / 2 * dx                                 # half width of the board
    dy = min(0.87 * dx, rnd.uniform(470, 590) / rows)
    pr = max(5.5, min(10.0, dx * 0.1)) * rnd.uniform(0.85, 1.15)
    g, e = rnd.uniform(1500, 2200), rnd.uniform(0.2, 0.35)
    aim = rnd.uniform(0.05, 0.12)                    # how far off-center a ball meets the next peg (as a share of dx)

    # when balls drop: one alone first, then faster and faster, then slowing down for the last few
    r_lo, r_hi = rnd.uniform(2.2, 3.2), rnd.uniform(7, 11)
    t_up, t_span, t_down = rnd.uniform(5, 9), rnd.uniform(21, 28), rnd.uniform(3, 5)
    rel, tr = [0.3], 0.3 + rnd.uniform(0.9, 1.3)
    while tr < t_span:
        rel.append(tr)
        tr += 1 / (r_lo + (r_hi - r_lo) * max(0.0, min(1.0, (tr - rel[1]) / t_up, (t_span - tr) / t_down)))

    # ball size: as big as fits, with room in the middle bin for an unlucky pile; bins no taller than needed
    hb_max = rnd.uniform(450, 520) - 0.25 * dy
    p_mid = math.comb(rows, rows // 2) / 2 ** rows

    def stacking(r, hb):
        ce = max(1, int((dx - 6) / (2.04 * r)))     # balls in the wide rows of a bin; narrow rows hold one less
        co = max(1, ce - 1)
        h = 2.04 * r * (0.866 if ce > 1 else 1.0)
        n = int((hb - 2 * r) / h) + 1
        return ce, co, h, (n // 2) * (ce + co) + (n % 2) * ce
    r = min(13.0, dx * 0.16, (dx - 2 * pr) / 2.5)
    while r > 6 and stacking(r, hb_max)[3] < 1.3 * len(rel) * p_mid:
        r -= 0.25
    rel = rel[:max(60, int(stacking(r, hb_max)[3] / (1.3 * p_mid)))]
    N = len(rel)
    hb = hb_max
    while hb > 280 and stacking(r, hb - 10)[3] >= 1.3 * N * p_mid:
        hb -= 10
    ce, co, rh, cap = stacking(r, hb)
    pr = max(pr, 0.3 * dx - r)                       # no straight channel down between the pegs
    floor = rnd.uniform(1590, 1630) - 0.5 * (hb_max - hb)     # a shorter board moves down to stay centered
    bin_top = floor - hb - 0.25 * dy
    y_last = bin_top - 0.85 * dy
    y0 = y_last - (rows - 1) * dy
    sw, y_sp = 0.35 * dx, y0 - 1.3 * dy             # spout half width and height

    # colors: stripes by drop order (the piles come out layered), or each bin its own color
    cont = pal.kind in ("rainbow", "pastel", "fire", "ocean", "sunset")
    by_bin = rnd.random() < 0.3
    cycle = {"rainbow": 14.3, "pastel": 11.1, "fire": 7.7, "ocean": 9.1, "sunset": 10.0}.get(pal.kind, 10.0)
    kcol, bands = rnd.uniform(0.45, 0.95) * cycle / N, rnd.choice([4, 5, 6, 8])   # under one trip round the colors
    def ball_col(i):
        return pal.color(i * kcol if cont else int(i * bands / N), 0)
    def bin_col(k):
        return pal.color(k * 1.2 if cont else k, 0)
    white = (235, 235, 245, 255)

    # the hopper: a funnel of balls that drains from the bottom (fake granular flow: colors slide down the slots)
    y_top = rnd.uniform(195, 235) + 0.5 * (hb_max - hb)
    crater = rnd.uniform(0.15, 0.6)
    def hopper(HW):
        out, d = [], 2.04 * r
        y, q = y_sp - r - 4, 0
        while y > y_top + r:
            hw = sw + (HW - sw) * (y_sp - y) / (y_sp - y_top) - 1.25 * r - 5
            off = 0.5 * (q % 2)
            for c in range(-40, 41):
                x = CX + (c + off) * d
                if abs(x - CX) <= hw:
                    out.append((x, y))
            y -= 0.866 * d
            q += 1
        return sorted(out, key=lambda p: -(p[1] + crater * abs(p[0] - CX)))
    HW = 200
    slots = hopper(HW)
    while len(slots) < N and HW < 480:
        HW += 15
        slots = hopper(HW)

    # pegs, walls, bins
    def off(j):
        return -j / 2 if tri else 0.5 * (j % 2)
    prow = {}
    for j in range(rows):
        ks = range(j + 1) if tri else range(-nb, nb + 1)
        row = {k: [CX + (k + off(j)) * dx, y0 + j * dy, -9.0, white] for k in ks}
        prow[j] = {k: p for k, p in row.items() if abs(p[0] - CX) <= xb - 0.45 * dx}
    pegs = [p for row in prow.values() for p in row.values()]
    if tri:
        frame = [(CX - sw, y_sp), (CX - xb, y_last), (CX - xb, floor), (CX + xb, floor), (CX + xb, y_last), (CX + sw, y_sp)]
    else:
        frame = [(CX - sw, y_sp), (CX - xb, y_sp), (CX - xb, floor), (CX + xb, floor), (CX + xb, y_sp), (CX + sw, y_sp)]
    walls = [frame[k] + frame[k + 1] for k in range(len(frame) - 1)]
    divs = [CX - xb + m * dx for m in range(1, nb)]
    fills = [0] * nb
    orders = [[rnd.sample(range(ce), ce), rnd.sample(range(co), co)] for _ in range(nb)]

    def slot(k, n):
        q, n2 = 0, n
        while n2 >= (ce if q % 2 == 0 else co):
            n2 -= ce if q % 2 == 0 else co
            q += 1
        m = ce if q % 2 == 0 else co
        c = orders[k][q % 2][n2]
        return CX - xb + (k + 0.5) * dx + (c - (m - 1) / 2) * 2.04 * r, floor - r - 2 - q * rh

    def stack_h(count):
        return count / ((ce + co) / 2) * rh + r

    beads, flying, pops, landed, curve = [], [], [], 0, None
    sub = 8
    dt = 1 / FPS / sub
    for f in range(int(60 * FPS)):
        t = f / FPS
        for q in range(sub):
            tt = t + q * dt
            while len(beads) < N and rel[len(beads)] <= tt:
                i = len(beads)
                b = _Bead(CX + rnd.uniform(-0.25, 0.25) * sw, y_sp + r + 3, rnd.gauss(0, 25), rnd.uniform(40, 120), r, i)
                b.st, b.col, b.peg = 0, white if by_bin else ball_col(i), None
                beads.append(b)
                flying.append(b)
            for b in flying:
                if b.st == 1:                                        # in its bin: drop onto the pile
                    b.vy += g * dt
                    b.y += b.vy * dt
                    b.x += (b.sx - b.x) * min(1.0, 18 * dt)
                    if b.y >= b.sy:
                        b.x, b.y, b.st = b.sx, b.sy, 2
                        k = int((b.sx - (CX - xb)) / dx)
                        if by_bin:
                            b.col = bin_col(k)
                        s.hit(tt, min(1.0, 0.35 + b.vy / 1800))
                        pops.append((tt, b.x, b.y, b.col))
                        landed += 1
                    continue
                b.vy += g * dt
                b.x += b.vx * dt
                b.y += b.vy * dt
                jr = round((b.y - y0) / dy)
                for j in (jr - 1, jr, jr + 1):
                    row = prow.get(j)
                    if not row:
                        continue
                    k0 = math.floor((b.x - CX) / dx - off(j))
                    for k in (k0, k0 + 1):
                        p = row.get(k)
                        if p is None:
                            continue
                        ddx, ddy = b.x - p[0], b.y - p[1]
                        rr = r + pr
                        if ddx * ddx + ddy * ddy >= rr * rr:
                            continue
                        d = math.hypot(ddx, ddy) or 1e-6
                        nx, ny = ddx / d, ddy / d
                        b.x, b.y = p[0] + nx * rr, p[1] + ny * rr
                        vn = b.vx * nx + b.vy * ny
                        if vn < 0:
                            tx, ty = b.vx - vn * nx, b.vy - vn * ny
                            b.vy = 0.85 * ty - e * vn * ny
                            if b.peg is not None and p[1] <= b.peg[1] + 1:   # same row again: just roll off it
                                b.vx = 0.85 * tx - e * vn * nx
                                if abs(nx) < 0.3:                    # balanced on top: tip it off
                                    b.vx += 12 if nx >= 0 else -12
                            else:                                    # a Galton step (once per row): half a peg left or
                                b.peg = p                            # right, whichever side it struck, onto the peg below
                                fall = max(8.0, p[1] + dy - 0.75 * rr - b.y)
                                tf = (-b.vy + math.sqrt(b.vy * b.vy + 2 * g * fall)) / g
                                sgn = 1 if nx > 0 else -1 if nx < 0 else rnd.choice([-1, 1])
                                if p[1] > y_last - 1:                # last row: never overfill a bin
                                    k = max(0, min(nb - 1, int((p[0] + sgn * dx / 2 - (CX - xb)) / dx)))
                                    if fills[k] >= cap - 3:
                                        sgn = -sgn
                                b.vx = (p[0] + sgn * dx / 2 + rnd.gauss(0, aim * dx) - b.x) / tf
                            if -vn > 70:
                                p[2], p[3] = tt, b.col
                            if b.i < 3 and -vn > 120 and tt - b.last > 0.07:   # the first few plink off every peg
                                b.last = tt
                                s.hit(tt, min(1.0, -vn / 700))
                for w in walls:
                    if _seg_bounce(b, *w, e):
                        b.vx += rnd.gauss(0, 20)
                if b.y > bin_top - r - 4:
                    m = round((b.x - (CX - xb)) / dx)
                    if 1 <= m <= nb - 1:
                        if _seg_bounce(b, divs[m - 1], bin_top, divs[m - 1], floor, e, 2.0):
                            b.vx += rnd.gauss(0, 30)
                b.x = max(CX - xb + r, min(CX + xb - r, b.x))
                if b.y > bin_top + r:                                # below the divider tops: claim a spot
                    k = max(0, min(nb - 1, int((b.x - (CX - xb)) / dx)))
                    b.sx, b.sy = slot(k, fills[k])
                    fills[k] += 1
                    b.st, b.vx = 1, 0.0
            flying = [b for b in flying if b.st < 2]
            fl = sorted((b for b in flying if b.st == 0), key=lambda b: b.x)   # balls in flight knock each other
            for a_i, a in enumerate(fl):
                for c in fl[a_i + 1:]:
                    ddx = c.x - a.x
                    if ddx >= 2 * r:
                        break
                    ddy = c.y - a.y
                    dd = ddx * ddx + ddy * ddy
                    if 1e-9 < dd < 4 * r * r:
                        d = math.sqrt(dd)
                        nx, ny = ddx / d, ddy / d
                        ov = (2 * r - d) / 2
                        a.x, a.y, c.x, c.y = a.x - nx * ov, a.y - ny * ov, c.x + nx * ov, c.y + ny * ov
                        vn = (c.vx - a.vx) * nx + (c.vy - a.vy) * ny
                        if vn < 0:
                            jm = -(1 + e) * vn / 2
                            a.vx, a.vy, c.vx, c.vy = a.vx - jm * nx, a.vy - jm * ny, c.vx + jm * nx, c.vy + jm * ny
            if s.end is None and landed == N:
                s.end = tt
                s.events.append((tt, "end", 1))
                cnt = [sum(1 for b in beads if int((b.sx - (CX - xb)) / dx) == k) for k in range(nb)]
                mu = sum(k * c for k, c in enumerate(cnt)) / N
                sd = max(0.6, math.sqrt(sum((k - mu) ** 2 * c for k, c in enumerate(cnt)) / N))
                curve = []
                for u in range(91):
                    x = CX - xb + dx * 0.3 + (2 * xb - dx * 0.6) * u / 90
                    kk = (x - (CX - xb)) / dx - 0.5
                    n_exp = N / (sd * math.sqrt(2 * math.pi)) * math.exp(-(kk - mu) ** 2 / (2 * sd * sd))
                    curve.append((x, max(bin_top - 30, floor - 2 - stack_h(n_exp) - r * 0.6)))

        # ---- draw
        trail = [("ball", b.x, b.y, r, b.col[:3] + (150,)) for b in beads]
        top = [("poly", frame, pal.color(0, t), 6, len(frame) - 1),
               ("poly", [(CX - HW, y_top), (CX - sw, y_sp)], pal.color(0, t), 6, 1),
               ("poly", [(CX + HW, y_top), (CX + sw, y_sp)], pal.color(0, t), 6, 1)]
        top += [("line", x, bin_top, x, floor, pal.color(0, t, 170), 4) for x in divs]
        rem = N - len(beads)
        top += [("ball", x, y, r, white if by_bin else ball_col(len(beads) + j)) for j, (x, y) in enumerate(slots[:rem])]
        for p in pegs:
            u = min(1.0, max(0.0, 1 - (t - p[2]) / 0.3))     # flashes from this frame's substeps count as fresh
            col = tuple(int(white[c] + (p[3][c] - white[c]) * u) for c in range(3)) + (int(190 + 65 * u),)
            top.append(("ball", p[0], p[1], pr + 2.5 * u, col))
        top += [("ball", b.x, b.y, r, b.col) for b in beads]
        pops = [p for p in pops if t - p[0] < 0.3]
        for t0, x, y, c in pops:
            u = min(1.0, max(0.0, (t - t0) / 0.3))
            top.append(("ring", x, y, r + 22 * u, c[:3] + (int(220 * (1 - u)),), 3))
        if curve:
            m = max(2, int(len(curve) * min(1.0, (t - s.end) / 0.9)))
            top.append(("poly", curve[:m], (255, 255, 255, 235), 5, m - 1))
            if m < len(curve):
                top.append(("glow", curve[m - 1][0], curve[m - 1][1], 14, (255, 255, 255, 255)))
        s.frame(trail, top)
        if s.end is not None and t - s.end > 2.2:
            break
    return s


MODES = {"grow": mode_grow, "multiply": mode_multiply, "rings": mode_rings, "polygons": mode_polygons,
         "lines": mode_lines, "chaos": mode_chaos, "split": mode_split, "shrink": mode_shrink,
         "pendulums": mode_pendulums, "orbit": mode_orbit, "galton": mode_galton}


def build(mode, seed, lo=22, hi=46, tries=20):
    """Simulate until a run ends on its own inside the time window."""
    best = None
    for k in range(tries):
        rnd = random.Random(seed * 101 + k)
        sim = MODES[mode](rnd)
        ok = sim.end is not None and lo <= sim.duration <= hi
        score = (ok, -abs(sim.duration - 34))
        if best is None or score > best[0]:
            best = (score, sim, rnd)
        if ok:
            break
    return best[1], best[2]


# ------------------------------------------------------------------ drawing (no text, ever)
def _paint(rgba, stroke=None):
    p = skia.Paint(AntiAlias=True, Color=skia.Color(*rgba))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    return p


def _draw(c, cmd, glow=True):
    kind = cmd[0]
    if kind == "ball":
        _, x, y, r, col = cmd
        c.drawCircle(x, y, r, _paint(col))
    elif kind == "dot":
        _, x, y, r, col = cmd
        c.drawCircle(x, y, r, _paint(col))
    elif kind == "glow":
        _, x, y, r, col = cmd
        p = _paint(col)
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, r * 0.6))
        c.drawCircle(x, y, r, p)
        c.drawCircle(x, y, r * 0.5, _paint((255, 255, 255, 255)))
    elif kind in ("ring", "arc", "poly", "line"):
        col, width = cmd[-2], cmd[-1]
        if kind == "poly":
            col, width = cmd[2], cmd[3]
        layers = [(col[:3] + (110,), width * 2.6, True), (col, width, False)] if glow and kind != "line" else [(col, width, False)]
        for c2, w2, blur in layers:
            p = _paint(c2, w2)
            if blur:
                p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 10))
            if kind == "ring":
                c.drawCircle(cmd[1], cmd[2], cmd[3], p)
            elif kind == "arc":
                _, x, y, r, start, sweep = cmd[:6]
                c.drawArc(skia.Rect(x - r, y - r, x + r, y + r), start, sweep, False, p)
            elif kind == "line":
                c.drawLine(cmd[1], cmd[2], cmd[3], cmd[4], p)
            else:
                pts, open_edge = cmd[1], cmd[4]
                for k in range(len(pts)):
                    if k == open_edge:
                        continue
                    a, b = pts[k], pts[(k + 1) % len(pts)]
                    c.drawLine(a[0], a[1], b[0], b[1], p)


def render(sim, out_dir, only=None):
    global skia
    if skia is None:
        import skia as _skia
        skia = _skia
    out_dir.mkdir(parents=True, exist_ok=True)
    bg = sim.pal.bg
    trail = skia.Surface(W, H)
    tc = trail.getCanvas()
    tc.clear(skia.Color(*bg, 255))
    fade = skia.Paint(Color=skia.Color(*bg, int(255 * sim.fade)))
    prev = []
    for k, (tr, top) in enumerate(sim.frames):
        tc.drawRect(skia.Rect(0, 0, W, H), fade)
        for j, cmd in enumerate(tr):
            if cmd[0] == "ball" and j < len(prev):        # fill the gap since last frame so trails are smooth
                _, x, y, r, col = cmd
                px, py = prev[j][1], prev[j][2]
                steps = min(14, int(math.hypot(x - px, y - py) / max(2.0, r * 0.45)))
                if steps < 40:
                    for u in range(1, steps):
                        f = u / steps
                        tc.drawCircle(px + (x - px) * f, py + (y - py) * f, r, _paint(col))
            _draw(tc, cmd, glow=False)
        prev = tr
        if only is not None and k not in only:
            continue
        surf = skia.Surface(W, H)
        c = surf.getCanvas()
        c.drawImage(trail.makeImageSnapshot(), 0, 0)
        for cmd in top:
            _draw(c, cmd)
        surf.makeImageSnapshot().save(str(out_dir / f"f{k:05d}.png"), skia.kPNG)
    return len(sim.frames)


# ------------------------------------------------------------------ one finished video
FFMPEG = os.environ.get("FFMPEG", "ffmpeg")


def make(mode, seed, out, instrument=None, strategy=None, melody=None, log=print):
    """Simulate, score and render one loop to out/video.mp4. Returns what it picked (for the history)."""
    import soundfile as sf
    from loops import sound
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    sim, rnd = build(mode, seed)
    srnd = random.Random(seed * 7 + 3)
    instrument = instrument or srnd.choice(list(sound.INSTRUMENTS))
    notes = sound.Notes(srnd, strategy, melody)
    gap = {"chaos": 0.09, "multiply": 0.075, "split": 0.075, "galton": 0.07}.get(mode, 0.065)
    audio = sound.mix(sim.events, sim.duration, notes, instrument, srnd, gap=gap)
    sf.write(out / "audio.wav", audio, sound.SR)
    chimes = any(e[1] == "note" for e in sim.events)              # pendulums play fixed notes, not the melody
    info = dict(mode=mode, seed=seed, seconds=round(sim.duration, 1), palette=sim.pal.kind, instrument=instrument,
                notes="chimes" if chimes else notes.label, strategy="chimes" if chimes else notes.strategy, hits=sum(1 for e in sim.events if e[1] in ("hit", "note")))
    log(f"{mode}: {info['seconds']}s, {info['palette']}, {instrument}, {notes.label}, {info['hits']} hits")
    render(sim, out / "frames")
    subprocess.run([FFMPEG, "-v", "error", "-y", "-framerate", str(FPS), "-i", str(out / "frames/f%05d.png"),
                    "-i", str(out / "audio.wav"), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                    str(out / "video.mp4")], check=True)
    for f in (out / "frames").glob("*.png"):
        f.unlink()
    return out / "video.mp4", info


if __name__ == "__main__":
    import sys
    m = sys.argv[1] if len(sys.argv) > 1 else random.choice(list(MODES))
    sd = int(sys.argv[2]) if len(sys.argv) > 2 else random.randint(1, 10 ** 6)
    print(make(m, sd, f"/tmp/loops/{m}-{sd}"))
