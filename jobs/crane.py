"""You lied on your resume, 1: the crane. SHOTS = (id, line, share of the line, build). build() -> anim(t, d). Invented people, nobody gets hurt."""
from kit import *
import kit

TOP = 34.0
JIBCOL = "#FFC21A"


def tower(cabin=True):
    mast(TOP); s = empty((0, 0, TOP + 0.4)); rbox((0, 0, 0), (2.3, 2.3, 0.7), "#E0A512", s); jib_ = empty((0, 0, 1.2), s); jib(jib_)
    c = empty((2.2, -1.5, -1.9), s)
    if cabin:
        cab(c)
    return s, jib_, c


def panel(loc, rot=0, tilt=34, w=2.0, d=0.95, seed=2, rows=4, cols=9, skip=()):
    """the control desk; returns desk and levers {(row, col): pivot}. The slope faces the driver (-Y side when rot = 0)."""
    r = empty(loc, rot=(0, 0, R(rot))); f = empty((0, 0, 0), r, rot=(R(tilt), 0, 0)); rnd = random.Random(seed); lv = {}
    rbox((0, 0, -0.10), (w, d, 0.20), "#59616E", f, bevel=0.05); rbox((0, 0.10, -0.55), (w * 0.9, 0.5, 0.9), "#444B56", r)
    cs = ("#E2452F", "#3FA7F0", "#58C26A", "#F2F2F2", "#8A5BD6", "#FF9A2E", "#2E3440", "#F4D03F")
    for i in range(rows):
        for j in range(cols):
            if (i, j) in skip:
                continue
            x, y = (j - (cols - 1) / 2) * (w - 0.24) / (cols - 1), (i - (rows - 1) / 2) * (d - 0.24) / max(1, rows - 1)
            p = lever((x, y, 0.01), rnd.choice(cs), f, r=0.052, h=0.17); p.rotation_euler = (R(rnd.uniform(-20, 20)), R(rnd.uniform(-10, 10)), 0); lv[i, j] = p
    return r, f, lv


def big_hand(sleeve=KID["shirt"], skin=KID["skin"]):
    """one hand and forearm for close-ups, palm down; origin = palm. grip(1) closes it."""
    r = empty(); ball((0, 0, 0), 0.115, skin, r, scale=(1.0, 1.1, 0.62)); aim(rod(0.082, skin, r, r2=0.076), (0, -0.62, 0.05), (0, -0.05, 0.0)); aim(rod(0.115, sleeve, r), (0, -1.5, 0.12), (0, -0.55, 0.045))
    fs = []
    for k in range(4):
        f = empty((-0.078 + 0.052 * k, 0.085, 0.0), r); aim(rod(0.031, skin, f), (0, 0, 0), (0, 0.10, 0)); g2 = empty((0, 0.10, 0), f); ball((0, 0, 0), 0.031, skin, g2); aim(rod(0.029, skin, g2), (0, 0, 0), (0, 0.075, 0)); ball((0, 0.075, 0), 0.029, skin, g2); fs.append((f, g2))
    th = empty((0.10, 0.0, -0.01), r, rot=(0, 0, R(-38))); aim(rod(0.034, skin, th), (0, 0, 0), (0, 0.13, 0)); ball((0, 0.13, 0), 0.034, skin, th)
    def grip(u):
        for f, g2 in fs:
            f.rotation_euler = (R(-12 - 58 * u), 0, 0); g2.rotation_euler = (R(-10 - 75 * u), 0, 0)
        th.rotation_euler = (R(-50 * u), 0, R(-38 + 50 * u))
    return r, grip


# ------------------------------------------------------------------ 0: the lie
def lie():
    day(); city(r0=34, keep=lambda x, y: y > 10); site(); mast(30, x=5.5, y=16, w=0.6)
    g = Guy(**KID); p = paper([(0.27, 0.125, "RESUME", "#1B1F27"), (0.08, 0.098, "Degree: yes", "#2566B4"), (-0.06, 0.098, "Crane: yes", "#2566B4"), (-0.20, 0.098, "Lies: no", "#E2452F")], (0.74, 0.84), g.body)
    def anim(t, d):
        u = snap(t / 0.35); g.hand(-1, (-0.47, -0.36, 0.10 + 0.17 * u), "fist", rot=(0, 0, 0)); p.location = (-0.50, -0.56, 0.22 + 0.27 * u); p.rotation_euler = (R(-4), R(-7 + 3 * math.sin(t * 5)), R(12))
        v = snap((t - 0.55) / 0.3); g.hand(1, (0.50, -0.38, 0.10 + 0.32 * v), "thumb", rot=(0, 0, 0))
        g.head(nod=2 * math.sin(t * 5), tilt=5 * math.sin(t * 2.4)); g.face((0.075, 0.055), 0.36, (0, 0), 0.55, blink(t, 2.0, 0.6))
        z = 1.0 - 0.07 * ease(t / d); cam((-0.17, -3.6 * z, 1.66), (-0.17, 0, 1.36), 38)
    return anim


# ------------------------------------------------------------------ 1: four hundred times no
def rejected():
    world("#34406B", 0.75); fill((0.25, -2.2, 1.7), (0, 0, 1.45), 75, 1.2, "#BFDCFF"); lamp((-2.2, 1.0, 2.6), 110, "#FF9D5C", 0.5); box((0, 2.2, 2), (9, 0.2, 6), "#4A4F7A"); box((0, 0, -0.05), (9, 9, 0.1), "#5A4636")
    rbox((-1.15, 2.05, 2.15), (0.78, 0.05, 1.05), "#E2662F", rot=(0, R(4), 0)); rbox((1.25, 1.5, 0.35), (1.6, 1.2, 0.7), "#39406B", bevel=0.1); ball((1.3, 1.3, 0.78), 0.33, "#C9CEDB", scale=(1.2, 1, 0.55))
    g = Guy((0, 0.25, 0), 0, **{**KID, "hat": None, "vest": None, "tassel": None, "mouth": "flat", "derp": 0.0}); lap = empty((0, -0.42, 0.98)); rbox((0, 0, 0), (0.78, 0.50, 0.035), "#C6CCD6", lap, bevel=0.015); s_ = empty((0, -0.25, 0.01), lap, rot=(R(24), 0, 0)); rbox((0, 0, 0.25), (0.78, 0.03, 0.50), "#C6CCD6", s_, bevel=0.015); ball((0, -0.02, 0.27), 0.05, "#FFFFFF", s_, scale=(1, 0.2, 1), emit=0.6)
    g.hand(-1, (-0.22, -0.52, 0.17)); g.hand(1, (0.22, -0.52, 0.17)); B = []
    for k, (x, z, t_) in enumerate(((-0.60, 2.16, "NO"), (0.68, 1.78, "NO"), (-0.28, 2.58, "NO THANKS"), (0.46, 2.37, "LOL NO"), (0.55, 2.74, "NO"), (-0.62, 1.74, "NO"))):
        q = empty((x, -0.35, z)); wd = 0.17 + 0.105 * len(t_); rbox((0, 0, 0), (wd, 0.05, 0.27), "#E2452F" if k % 2 else "#FFFFFF", q, bevel=0.02, emit=0.35); text(t_, (0, -0.035, -0.005), 0.155, "#FFFFFF" if k % 2 else "#C1121F", q, extrude=0.001, emit=0.3); B.append(q)
    def anim(t, d):
        for k, q in enumerate(B):
            u = snap((t - 0.10 - 0.20 * k) / 0.16); q.scale = (max(0.001, u),) * 3; q.rotation_euler = (0, R((-1) ** k * 5), 0); q.location.z += 0
        g.face((0.05, 0.0), 0.50, (0.15 * math.sin(t * 6), -0.55), 0, blink(t, 1.7, 0.9)); g.head(nod=9); cam((0, -3.7 + 0.35 * ease(t / d), 1.95), (0, 0, 1.70), 38)
    return anim


# ------------------------------------------------------------------ the interview
def ground(kx=0.62, bx=-0.62):
    day(); city(r0=34, keep=lambda x, y: y > 10); site(); mast(30, x=3.2, y=17, w=0.7)
    b = Guy((bx, 0.05, 0), 24, **BOSS); g = Guy((kx, 0, 0), -24, **KID)
    p = paper([(0.20, 0.10, "RESUME", "#1B1F27"), (0.05, 0.08, "Degree: yes", "#2566B4"), (-0.07, 0.08, "Crane: yes", "#2566B4"), (-0.19, 0.08, "Lies: no", "#E2452F")], (0.60, 0.68), b.body)
    return b, g, p


def interview():
    b, g, p = ground()
    def anim(t, d):
        p.location = (-0.34, -0.52, 0.36); p.rotation_euler = (R(-12), R(-5), R(-14)); b.hand(-1, (-0.42, -0.42, 0.14)); b.hand(1, (0.10, -0.44, 0.18)); b.face((-0.02, 0.05), 0.35, (-0.3, -0.7 + 1.2 * ease((t - d * 0.6) / 0.2)), 0, blink(t)); b.head(nod=10 - 10 * ease((t - d * 0.6) / 0.2), turn=-8 + 22 * ease((t - d * 0.6) / 0.2))
        g.hand(1, (0.46, -0.36, 0.40 + 0.03 * math.sin(t * 9)), "thumb"); g.hand(-1, (-0.36, -0.12, 0.0)); g.face((0.075, 0.055), 0.36, (-0.2, 0), 0.55, blink(t, 2.0, 0.6)); g.head(nod=4 * math.sin(t * 9), tilt=4); cam((0, -4.7 + 0.2 * t / d, 1.62), (0, 0, 1.38), 38)
    return anim


def ask():
    b, g, p = ground()
    def anim(t, d):
        p.location = (-0.36, -0.50, 0.20); p.rotation_euler = (R(-12), R(-12), R(-20)); b.hand(-1, (-0.46, -0.30, 0.06)); b.hand(1, (0.34, -0.40, 0.44 + 0.04 * math.sin(t * 14)), "open", rot=(20, 40, 0)); b.talk(t, 0.05, d - 0.2, "frown", "scream"); b.face((-0.045, 0.05), 0.32, (0.7, 0), 0, blink(t, 3)); b.head(nod=5 * math.sin(t * 9), turn=16)
        g.hand(1, (0.38, -0.12, 0.0)); g.hand(-1, (-0.36, -0.12, 0.0)); g.face((0.075, 0.055), 0.36, (-0.5, 0.1), 0.4, blink(t, 1.4)); g.head(tilt=6 * math.sin(t * 2)); cam((-0.42, -3.5, 1.70), (-0.24, 0, 1.52), 40)
    return anim


def crane_bird(parent):
    """what he thinks a crane is"""
    ball((0, 0, 0), 0.13, "#FFFFFF", parent, scale=(1.35, 0.7, 0.85), emit=0.2); ball((-0.17, 0, 0.0), 0.08, "#3A3F48", parent, scale=(1.3, 0.7, 0.7))
    aim(rod(0.024, "#FFFFFF", parent), (0.12, 0, 0.04), (0.17, 0, 0.26)); ball((0.185, 0, 0.28), 0.048, "#FFFFFF", parent, emit=0.2); ball((0.18, 0, 0.318), 0.030, "#E2452F", parent); aim(rod(0.016, "#F0A030", parent, r2=0.003), (0.22, 0, 0.275), (0.35, 0, 0.25)); ball((0.20, -0.045, 0.29), 0.010, "#111111", parent)
    for x in (-0.03, 0.05):
        aim(rod(0.011, "#3A3F48", parent), (x, 0, -0.10), (x, 0, -0.33))


def birds():
    day(); city(r0=34, keep=lambda x, y: y > 10); site(); g = Guy((0, 0, 0), 0, **KID); T = empty((-0.34, 0.10, 2.62)); c = empty((-0.02, 0.02, 0.02), T)
    for x, z, q in ((-0.36, 0.12, 0.33), (0, 0.22, 0.44), (0.36, 0.12, 0.33), (0.16, 0.02, 0.36), (-0.18, 0.02, 0.36)):
        ball((x, 0.25, z), q, "#FFFFFF", T, scale=(1, 0.25, 1), emit=0.35)
    dots = [ball((0.30 + 0.07 * k, 0.1, -0.42 - 0.12 * k), 0.075 - 0.02 * k, "#FFFFFF", T, scale=(1, 0.4, 1), emit=0.35) for k in range(2)]; crane_bird(c); c.scale = (1.0,) * 3
    def anim(t, d):
        u = snap((t - 0.35) / 0.25); T.scale = (max(0.001, u),) * 3; c.rotation_euler = (0, R(6 * math.sin(t * 7)), 0); c.location.z = 0.02 + 0.03 * abs(math.sin(t * 7))
        g.hand(1, (0.44, -0.36, 0.36), "open", rot=(0, 30, 0)); g.hand(-1, (-0.38, -0.14, 0.0)); g.talk(t, 0.05, d - 0.25, "grin", "scream"); g.face((0.085, 0.06), 0.34, (-0.25, 0.35 * u), 0.5, blink(t, 1.8)); g.head(nod=3 * math.sin(t * 8), tilt=-5); cam((-0.12, -3.6, 1.95), (-0.12, 0, 1.86), 40)
    return anim


def stare():
    b, g, p = ground(kx=2.6, bx=0); p.location = (-0.28, -0.50, 0.16); b.hand(-1, (-0.46, -0.30, 0.06)); b.root.rotation_euler = (0, 0, 0)
    def anim(t, d):
        b.mouth("flat"); b.face((0.0, 0.03), 0.42, (0, 0), 0, 1.0 if d * 0.55 < t < d * 0.55 + 0.12 else 0.0); cam((0, -2.7 + 0.25 * t / d, 1.86), (0, 0, 1.72), 40)
    return anim


# ------------------------------------------------------------------ the earbud
def ins():
    """when the earbud goes in: on a strong beat of the song, seen from its drop"""
    a, b = kit.SH["earbud"]; bar = 2 * 60 / BPM; h = kit.SH["helicopter"][0]; return h - round((h - (a + 0.60 * (b - a))) / bar) * bar


def earbud():
    day(1.0, (45, 0, -40), 3.0); city(r0=26, n=70, z=-32); cab(empty()); g = Guy((0, 0.1, 0), 0, **KID); fill((-2.4, -2.4, 1.9), (0, 0, 1.6), 110, 1.8); rs = [torus((-0.36, 0.06, 1.86), 0.2, 0.014, "#FFFFFF", None, rot=(0, R(90), 0), major=40, minor=8) for _ in range(3)]; [L._finish(q, "#FFFFFF", None, 0.5, 2.5) for q in rs]
    b2 = empty((0, 0, 0), g.arms[-1]["hd"]); ball((0, -0.10, 0.08), 0.052, "#FFFFFF", b2, scale=(0.75, 1, 1), rough=0.2); aim(rod(0.024, "#FFFFFF", b2, rough=0.2), (0, -0.11, 0.08), (0, -0.13, -0.07))
    def anim(t, d):
        k = ins() - kit.T0 if kit.SH else d * 0.6; u = ease((t - k + 0.75) / 0.70); o = ease((t - k - 0.10) / 0.25); on = t >= k
        g.hand(-1, Vector((-0.50, -0.42, 0.42)).lerp(Vector((-0.42, -0.12, 0.93)), u * (1 - o)) if o < 1 else (-0.50, -0.42, 0.42 + 0.05 * bounce(t)), "fist", out=1.4); show(b2, not on); show(g.bud, on); g.hand(1, (0.40, -0.2, 0.0))
        g.face((0.10, 0.08) if on else (0.075, 0.055), 0.62 if on else 0.36, (-0.4 * (not on), 0), 0.4, 1.0 if 0 <= t - k < 0.12 else 0); g.head(nod=9 * bounce(t) if on else 0, turn=16, tilt=-6 if on else 5); g.root.location.z = -0.03 * bounce(t) * on
        for i, q in enumerate(rs):
            v = ((t - k) / 0.55 - i * 0.33) % 1.0 if on else 0.0; q.scale = (max(0.001, v * 2.6),) * 3; show(q, on and v < 0.93)
        z = 1 - 0.10 * ease((t - k) / 0.12); cam((-1.02 * z, -1.95 * z, 1.92), (-0.14, 0, 1.70), 34)
    return anim


# ------------------------------------------------------------------ 1: very high up
def high():
    day(); city(r0=30, n=95); site(); s, j, c = tower(); g = Guy((0, -0.15, 0), 0, **KID); g.root.parent = c; j.rotation_euler = (0, 0, R(38))
    for x, y, z, r in ((-16, 22, 30, 3.0), (19, 34, 37, 4.0), (-30, 50, 42, 5.0), (12, -5, 24, 1.6)):
        for q in range(4):
            ball((x + (q - 1.5) * r * 0.75, y, z + (q % 2) * r * 0.25), r * (0.62 + 0.12 * (q % 2)), "#FFFFFF", emit=0.15)
    def anim(t, d):
        u = ease((t - 0.20) / (d * 0.80)); a = Vector((2.2, -5.4, TOP + 0.05)); b = Vector((13, -58, TOP - 1)); q = a.lerp(b, u ** 1.7)
        cam(q, Vector((2.2, -1.5, TOP - 0.15)).lerp(Vector((1.0, 0, TOP - 11)), u), 34 - 4 * u)
        g.hand(1, (0.42, -0.30, 0.55), "open", rot=(0, 25 * math.sin(t * 11), 0)); g.hand(-1, (-0.40, -0.2, 0.0)); g.face((0.075, 0.055), 0.36, (0, 0), 0.55, blink(t)); g.head(tilt=5 * math.sin(t * 4))
    return anim


# ------------------------------------------------------------------ desks
def desk(skip=((2, 4), (2, 3), (2, 5), (1, 4), (3, 4))):
    day(0.95, (35, 0, 35), 2.8); bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -3)); L._finish(bpy.context.object, "#5C6572")
    return panel((0, 0, 0), tilt=26, w=2.5, d=1.7, rows=5, cols=9, skip=skip)


def pretty():
    r, f, lv = desk(); p = empty((0, 0, 0.01), f); torus((0, 0, 0), 0.085, 0.03, "#FFD2E8", p, major=20, minor=8); aim(rod(0.03, "#FFFFFF", p), (0, 0, 0), (0, 0, 0.30)); hp = empty((0, 0, 0.36), p, rot=(R(-98), 0, 0)); heart(hp, 0.0, 0.21)
    st = [flat([(0.05 * (1 if k % 2 else 0.32) * math.sin(k * math.pi / 4), 0.05 * (1 if k % 2 else 0.32) * math.cos(k * math.pi / 4)) for k in range(8)], "#FFF6A8", None, thick=0.01, emit=3.0) for _ in range(5)]
    h, grip = big_hand(); h.scale = (1.25,) * 3
    def anim(t, d):
        a = ease((t - d * 0.52) / (d * 0.20)); b = ease((t - d * 0.80) / (d * 0.10)); wig = 0.03 * math.sin(t * 23) * (d * 0.40 < t < d * 0.56)
        p.rotation_euler = (R(26 - 58 * b), 0, 0); top = f.matrix_world @ (Matrix.Rotation(R(26 - 58 * b), 4, "X") @ Vector((0, 0, 0.40)))
        rest = Vector((2.6, -0.9, 1.0)); h.location = rest.lerp(top + Vector((0.10, -0.03, 0.06)), a) + Vector((wig, 0, 0)); h.rotation_euler = (R(-6), 0, R(68)); grip(ease((t - d * 0.70) / (d * 0.08)))
        for k, q in enumerate(st):
            w = t * 1.7 + k * 1.256; q.location = f.matrix_world @ Vector((0.27 * math.cos(w), -0.12, 0.34 + 0.24 * math.sin(w))); q.scale = (0.6 + 0.6 * abs(math.sin(t * 5 + k)),) * 3
        z = 1 - 0.22 * ease(t / (d * 0.55)); cam((0, -2.35 * z, 2.35 * z), (0, -0.02, 0.12), 40)
    return anim


# ------------------------------------------------------------------ 3: it comes up
def comes_up():
    day(); city(r0=36, keep=lambda x, y: y > 6); site(); mast(30, x=-7.5, y=15, w=0.7); P, door = potty((0.4, 0, 0)); k = empty((0, 0, 2.62), P); chain(75, k)
    a = Guy((-1.75, -0.9, 0), 20, **CREW[1], mouth="flat", brow=(0.02, 0.02), lid=0.42); b = Guy((2.35, 0.5, 0), -28, **CREW[0], mouth="flat", lid=0.4, brow=(0.02, 0.02))
    cu = cyl((0, 0, 0), 0.055, 0.15, "#FFFFFF", a.arms[1]["hd"], verts=16); cu.location = (0, -0.12, 0.05)
    dust = [ball((0, 0, 0), 0.22 + 0.08 * (k % 3), "#EFD9B4", seg=14, emit=0.12, rough=1.0) for k in range(16)]
    def anim(t, d):
        w = d * 0.36; q = max(0.0, t - w); z = 1.15 * q * q + 0.35 * min(q, 0.3); sh = 0.05 * math.sin(t * 60) * (w * 0.45 < t < w)
        P.location = (0.4 + sh, 0, z); P.rotation_euler = (R(5 * math.sin(q * 4) * min(1, q)), R(7 * math.sin(q * 3.1) * min(1, q)), 0)
        up = min(1, z / 5)
        for g, s in ((a, 1), (b, -1)):
            g.head(nod=-42 * up, turn=s * (30 - 6 * up)); g.face((0.02 + 0.06 * min(1, q * 3), 0.02 + 0.05 * min(1, q * 3)), 0.42 - 0.42 * min(1, q * 3), (0.7 * s, 0.6 * up)); g.mouth("flat" if q < 0.15 else "scream")
        a.hand(1, (0.30, -0.42, 0.34), "fist"); b.hand(-1, (-0.40, -0.16, 0.0))
        for i, o in enumerate(dust):
            r = 0.75 + 1.9 * min(q, 1.2); an = i * 0.393 + 0.2 * (i % 2); r *= 1 + 0.22 * (i % 3); o.location = (0.4 + r * math.cos(an), r * math.sin(an) * 0.8, 0.10 + 0.25 * min(q, 1)); s = 0.001 if q <= 0 or q > 1.3 else (0.7 + q) * (1.3 - q) * 1.2; o.scale = (s, s, s * 0.8)
        cam((1.5, -8.2, 1.15), (0.35, 0, 1.55 + 0.62 * z), 30)
    return anim


def in_potty(P, **k):
    """the boss, sitting, with his newspaper"""
    b = Guy((0, 0.12, 0.62 - 0.86 + 0.02), 0, **{**BOSS, **k}, legs=False); b.root.parent = P
    for q in (-1, 1):
        aim(rod(0.125, "#2E3440", P), (0.14 * q, 0.10, 0.72), (0.18 * q, -0.40, 0.70)); aim(rod(0.105, "#2E3440", P), (0.18 * q, -0.40, 0.70), (0.19 * q, -0.40, 0.22)); ball((0.18 * q, -0.40, 0.70), 0.125, "#2E3440", P); rbox((0.19 * q, -0.47, 0.20), (0.19, 0.36, 0.14), "#1A1A1E", P, bevel=0.06)
    n = empty((0, -0.52, 0.95), P)
    for q in (-1, 1):
        o = box((0.225 * q, 0, 0), (0.47, 0.012, 0.58), "#F1EDE2", n, rot=(0, 0, R(14 * q)))
        for z in (0.06, -0.02, -0.10, -0.18):
            box((0.235 * q, -0.012, z), (0.36, 0.004, 0.025), "#8E8A80", n, rot=(0, 0, R(14 * q)))
    text("NEWS", (0, -0.075, 0.19), 0.15, "#1B1F27", n, extrude=0.001)
    b.hand(-1, (-0.44, -0.55, 0.16)); b.hand(1, (0.44, -0.55, 0.16)); b.paper = n
    return b


# ------------------------------------------------------------------ 4: the boss
def boss_in_it():
    day(1.0, (38, 0, -18), 3.0); city(r0=30, n=80, z=-32, keep=lambda x, y: y > 0); S = empty((0, 0, 6)); P, door = potty((0, 0, -6), S); chain(40, empty((0, 0, 2.62), P)); b = in_potty(P); lamp((0, -1.9, 1.9), 60, "#FFFFFF", 0.6)
    def anim(t, d):
        S.rotation_euler = (R(2 * math.sin(t * 2.2)), R(3.4 * math.sin(t * 1.9)), 0); o = snap((t - 0.18) / 0.32); door.rotation_euler = (0, 0, R(-118 * o))
        b.head(nod=4 * ease((t - 0.5) / 0.3)); b.face((-0.045, 0.045), 0.40, (0, -0.5 + 0.5 * ease((t - 0.55) / 0.15)), 0, blink(t, 5, 3.9)); z = 1 - 0.20 * ease((t - 0.4) / (d - 0.4)); cam((0.0, -4.7 * z, 1.55), (0, 0, 1.32), 33)
    return anim


def putdown():
    day(1.0, (38, 0, -18), 3.0); city(r0=30, n=80, z=-32, keep=lambda x, y: y > 0); S = empty((0, 0, 6)); P, door = potty((0, 0, -6), S); chain(40, empty((0, 0, 2.62), P)); b = in_potty(P); show(b.paper, False); lamp((0, -1.9, 1.9), 60, "#FFFFFF", 0.6); door.rotation_euler = (0, 0, R(-118))
    def anim(t, d):
        S.rotation_euler = (R(2 * math.sin(t * 5)), R(2.4 * math.sin(t * 4.2)), 0); b.talk(t, 0.0, d, "scream", "scream"); b.face((-0.06, 0.06), 0.10, (0, 0), 0, 0); b.head(nod=-6 + 6 * math.sin(t * 17), turn=6 * math.sin(t * 13), tilt=5 * math.sin(t * 11))
        b.hand(1, (0.50, -0.42, 0.62 + 0.14 * math.sin(t * 16)), "fist", out=1.0); b.hand(-1, (-0.52, -0.42, 0.50 + 0.12 * math.sin(t * 16 + 2)), "fist", out=1.0); s = 0.012 * math.sin(t * 60); cam((0.0 + s, -3.5 + 0.3 * t / d, 1.65 + s), (0, 0, 1.45), 34)
    return anim


def in_cab(x=0.0):
    day(1.0, (45, 0, 20), 3.0); city(r0=26, n=60, z=-32, keep=lambda x, y: y > 0); cab(empty()); fill((0.5, -3.2, 1.9), (0, 0, 1.5), 125, 2.2); return Guy((x, 0.1, 0), 0, **{**KID, "bud": True})


def thanks():
    g = in_cab()
    def anim(t, d):
        q = bounce(t); u = snap(t / 0.25); g.hand(1, (0.46, -0.42, 0.20 + 0.32 * u - 0.05 * q), "thumb"); g.hand(-1, (-0.42, -0.30, 0.20 - 0.05 * q)); g.talk(t, 0.05, d * 0.80, "grin", "scream"); g.face((0.085, 0.065), 0.40, (0.1, 0), 0.5, blink(t, 2.4)); g.head(nod=8 * q, tilt=7 * math.sin(math.pi * beat(t) / 2)); g.root.location.z = -0.03 * q; cam((-0.1, -3.0, 1.80), (0, 0, 1.52), 40)
    return anim


# ------------------------------------------------------------------ 5: hello
def wave():
    day(1.0, (45, 0, -30), 3.2); city(r0=26, n=80, z=-32, keep=lambda x, y: y > 0); c = empty(); cab(c); g = Guy((-0.32, 0.1, 0), 180, **{**KID, "bud": True}); r, f, lv = panel((0.0, 0.92, 0.72), 180, w=2.2, d=0.55, rows=2, cols=10)
    S = empty((0.85, 4.6, 8)); P, door = potty((0, 0, -8.15), S); chain(60, empty((0, 0, 2.62), P)); b = in_potty(P); show(b.paper, False); door.rotation_euler = (0, 0, R(-118))
    def anim(t, d):
        b.talk(t, 0, d, "scream", "scream"); b.hand(1, (0.50, -0.42, 0.62 + 0.16 * math.sin(t * 16)), "fist", out=1.0); b.hand(-1, (-0.52, -0.42, 0.50 + 0.16 * math.sin(t * 16 + 2)), "fist", out=1.0); b.head(nod=-6 + 8 * math.sin(t * 17), turn=8 * math.sin(t * 13))
        S.rotation_euler = (R(1.5 * math.sin(t * 2)), R(2.6 * math.sin(t * 1.7)), 0)
        on = t < d * 0.80; g.hand(-1, (-0.64 + 0.10 * math.sin(t * 12) * on, -0.12, 0.96), "open", rot=(0, 22 * math.sin(t * 12) * on, 0), out=1.0); g.hand(1, (0.38, -0.25, 0.10)); g.head(tilt=6 * math.sin(t * 3) * on)
        b.face((-0.06, 0.06), 0.10, (-0.25, 0), 0, 0); g.head(nod=8 * bounce(t)); cam((0.42, -3.35, 1.92), (0.22, 3, 1.40), 33)
    return anim


# ------------------------------------------------------------------ 6: no down
def searching():
    day(1.0, (45, 0, 20), 3.0); city(r0=26, n=60, z=-32, keep=lambda x, y: y > 0); c = empty(); cab(c); g = Guy((0, 0.25, 0), 0, **{**KID, "bud": True}); r, f, lv = panel((0, -0.55, 0.80), 180, w=2.1, d=0.6, rows=2, cols=10, tilt=20)
    fill((0.5, -3.2, 1.9), (0, 0, 1.5), 125, 2.2)
    def anim(t, d):
        seq = ((-0.9, -0.7), (0.8, -0.8), (-0.3, -0.9), (0.95, -0.4), (-0.95, -0.5), (0, -0.9)); k = min(len(seq) - 1, int(t / d * len(seq))); g.face((0.085, 0.045), 0.30, seq[k], 0.25, 0); g.head(turn=24 * seq[k][0], nod=10 + 8 * bounce(t), tilt=6 * seq[k][0])
        g.hand(-1, (-0.38 + 0.12 * seq[k][0], -0.50, 0.14 + 0.04 * (k % 2)), "fist"); g.hand(1, (0.38 + 0.12 * seq[k][0], -0.50, 0.14 + 0.04 * (1 - k % 2)), "fist"); cam((0, -3.5, 1.80), (0, 0, 1.38), 46)
    return anim


def label(f, x, y, s, col="#FFFFFF", ink="#1B1F27", w=0.62):
    rbox((x, y, 0.03), (w, 0.20, 0.05), col, f, bevel=0.02); text(s, (x, y - 0.005, 0.058), 0.125, ink, f, rot=(0, 0, 0), extrude=0.002)


def faster():
    r, f, lv = desk([(i, j) for i in (1, 2, 3) for j in range(1, 8)]); ps = []
    for x, s, c, b in ((-0.42, "FAST", "#F4D03F", "#FFFFFF"), (0.42, "FASTER", "#E2452F", "#FFFFFF")):
        ps.append(lever((x, 0.12, 0.01), c, f, r=0.115, h=0.36)); label(f, x, -0.24, s, b)
    h, grip = big_hand(); h.scale = (1.25,) * 3; ps[0].rotation_euler = (R(-32), 0, 0)
    def anim(t, d):
        a = ease(t / (d * 0.34)); b = ease((t - d * 0.52) / (d * 0.14)); an = R(26 - 60 * b); ps[1].rotation_euler = (an, 0, 0); top = f.matrix_world @ (Vector((0.42, 0.12, 0.01)) + Matrix.Rotation(an, 3, "X") @ Vector((0, 0, 0.38)))
        h.location = Vector((2.7, -0.4, 1.0)).lerp(top + Vector((0.10, -0.02, 0.07)), a); h.rotation_euler = (R(-6), 0, R(82)); grip(ease((t - d * 0.32) / (d * 0.12))); s = 0.02 * math.sin(t * 70) * (t > d * 0.66); cam((0.03 + s, -2.05, 2.05 + s), (0.03 + s, -0.02, 0.10), 38)
    return anim


# ------------------------------------------------------------------ 7: helicopter
def helicopter():
    day(); city(r0=30, n=95); site(); s, j, c = tower(); g = Guy((0, -0.15, 0), 0, **{**KID, "bud": True}); g.root.parent = c; T = empty((4.0, 0, 0), j); aim(rod(0.05, "#3A3F48", T, verts=8), (0, 0, 0), (0, 0, -6.2)); P, door = potty((0, 0, -12.0), T); b = in_potty(P)
    P.scale = (1.9,) * 3; P.location = (0, 0, -6.0 - 2.62 * 1.9)
    def anim(t, d):
        a = -150 + 300 * t + 90 * t * t; s.rotation_euler = (0, 0, 0); j.rotation_euler = (0, 0, R(a)); T.rotation_euler = (R(14), R(-62), 0); door.rotation_euler = (0, 0, R(-100 - 18 * math.sin(t * 30)))
        cam((2.0, -38, TOP + 0.5 + 0.1 * math.sin(t * 40)), (0, 0, TOP - 2.6), 31)
    return anim


def riding():
    """on board with the boss: he and the camera are thrown outward together, the city goes round"""
    day(1.0, (38, 0, -18), 3.0); S = empty((0, 0, 0)); P, door = potty((0, 0, -1.4), S); chain(40, empty((0, 0, 2.62), P)); b = in_potty(P); lamp((0, -1.9, 0.6), 60, "#FFFFFF", 0.6)
    have = set(bpy.context.scene.collection.all_objects); city(r0=30, n=110, r1=100, z=-26); W = empty()
    for o in set(bpy.context.scene.collection.all_objects) - have - {W}:
        o.parent = W
    def anim(t, d):
        W.rotation_euler = (0, 0, R(-430 * t)); S.rotation_euler = (R(5 * math.sin(t * 9)), R(-24 + 6 * math.sin(t * 7)), 0); door.rotation_euler = (0, 0, R(-112 - 22 * math.sin(t * 31)))
        u = ease((t - d * 0.45) / 0.16); b.head(nod=3 * math.sin(t * 26), tilt=7 * math.sin(t * 7), turn=0); b.face((-0.045, 0.045), 0.40, (0, -0.75 + 0.75 * u), 0, 1.0 if 0 < t - d * 0.45 < 0.10 else 0.0); cam((0.1 + 0.03 * math.sin(t * 60), -4.7, 0.25), (0.1, 0, -0.32), 33)
    return anim


# ------------------------------------------------------------------ 8: the fans
def screaming():
    day(); city(r0=36, keep=lambda x, y: y > 6); site(); gs = [Guy((x, y, 0), r, **CREW[k], mouth="scream", lid=0.0, brow=(0.09, 0.02), s=1.0) for k, (x, y, r) in enumerate(((-1.05, 0, 6), (0.15, 0.5, 0), (1.25, -0.1, -8), (-0.45, 1.5, 0), (0.85, 1.6, 0)))]
    def anim(t, d):
        for k, g in enumerate(gs):
            w = t * 9.5; g.head(nod=-22 + 8 * math.sin(w), turn=34 * math.cos(w)); g.face((0.09, 0.02), 0.0, (-0.7 * math.cos(w), 0.8)); z = 0.05 * abs(math.sin(t * 8 + k)); g.root.location.z = z
            for q in (-1, 1):
                g.hand(q, (q * (0.40 + 0.06 * math.sin(t * 17 + k)), -0.10, 1.06), "open", rot=(0, 14 * math.sin(t * 19 + k), 0), out=1.0)
        cam((0.1, -4.7, 1.30), (0.1, 0, 1.40), 34)
    return anim


def spin_world():
    """the city goes round outside his cab"""
    W = empty(); [setattr(o, "parent", W) for o in bpy.context.scene.collection.all_objects if o.type == "MESH" and o.parent is None and abs(o.location.z) > 3]; return W


def vibing():
    g = in_cab(); W = spin_world()
    def anim(t, d):
        W.rotation_euler = (0, 0, R(-420 * t)); q = bounce(t); s_ = math.sin(math.pi * beat(t))
        g.hand(-1, (-0.46, -0.20, 0.78 + 0.22 * s_), "fist", out=1.2); g.hand(1, (0.46, -0.20, 0.78 - 0.22 * s_), "fist", out=1.2); g.mouth("grin"); g.face((0.10, 0.08), 0.98, (0, 0), 0, 0); g.head(nod=10 * q, tilt=12 * s_); g.root.location = (0.06 * s_, 0.1, -0.05 * q); cam((0, -3.3, 1.75), (0, 0, 1.46), 40)
    return anim


# ------------------------------------------------------------------ somebody tries to help
def dontlet():
    day(); city(r0=36, keep=lambda x, y: y > 6); site(); w = Guy((0, 0, 0), 0, **WORKER); a = Guy((-1.3, 1.3, 0), 10, **CREW[4], mouth="scream", lid=0.0, brow=(0.09, 0.02)); c = Guy((1.3, 1.5, 0), -10, **CREW[0], mouth="scream", lid=0.0, brow=(0.09, 0.02))
    def anim(t, d):
        for q in (-1, 1):
            w.hand(q, (0.27 * q, -0.40, 0.74), "open", rot=(-14, 14 * q, 0), out=1.4)
        w.talk(t, 0.0, d - 0.12, "frown", "scream"); w.face((0.09, 0.02), 0.0, (0, 0.7), 0, 0); w.head(nod=-14 + 4 * math.sin(t * 15))
        for k, g in enumerate((a, c)):
            g.head(nod=-20, turn=20 * math.cos(t * 9.5)); [g.hand(q, (0.42 * q, -0.1, 1.0), "open", rot=(0, 14 * math.sin(t * 19 + k), 0), out=1.0) for q in (-1, 1)]
        cam((0, -3.0 + 0.25 * t / d, 1.50), (0, 0, 1.62), 36)
    return anim


def heard():
    g = in_cab(); W = spin_world()
    def anim(t, d):
        W.rotation_euler = (0, 0, R(-420 * t)); u = snap(t / 0.22); v = snap((t - d * 0.58) / 0.22); g.hand(1, Vector((0.44, -0.30, 0.2)).lerp(Vector((0.50, -0.14, 0.94)), u * (1 - v)) + Vector((0.02, -0.12, 0.22)) * v, "open" if v < 0.4 else "thumb", rot=(0, -20, 0) if v < 0.4 else (0, 0, 0), out=1.4); g.hand(-1, (-0.42, -0.25, 0.05))
        g.talk(t, 0.05, d - 0.25, "grin", "scream"); g.face((0.10, 0.03), 0.30, (0.7 * (1 - v), 0.1), 0.35, blink(t, 1.9)); g.head(turn=-14 * (1 - v), tilt=10 * (1 - v), nod=6 * bounce(t)); cam((0, -2.9, 1.80), (0.03, 0, 1.60), 40)
    return anim


# ------------------------------------------------------------------ 9: let go
def let_go():
    r, f, lv = desk([(i, j) for i in (1, 2, 3) for j in range(2, 7)]); p = lever((0, 0.14, 0.01), "#58C26A", f, r=0.13, h=0.36); label(f, 0, -0.26, "LET GO", "#FFE14D", "#C1121F", 0.80); h, grip = big_hand(); h.scale = (1.35,) * 3
    def anim(t, d):
        a = ease(t / (d * 0.18)); b = ease((t - d * 0.27) / (d * 0.10)); o = ease((t - d * 0.56) / (d * 0.14)); an = R(26 - 74 * b); p.rotation_euler = (an, 0, 0); top = f.matrix_world @ (Vector((0, 0.14, 0.01)) + Matrix.Rotation(an, 3, "X") @ Vector((0, 0, 0.36)))
        on = top + Vector((0.0, -0.02, 0.08)); q = Vector((2.7, -0.7, 1.0)).lerp(on + Vector((0.10, 0, 0)), a); h.location = q.lerp(Vector((2.9, -0.5, 1.1)), o); h.rotation_euler = (R(-6), 0, R(76)); grip(ease((t - d * 0.17) / (d * 0.07)) * (1 - o)); z = 1 - 0.18 * o; cam((0, -2.05 * z, 2.05 * z), (0, -0.05, 0.08), 40)
    return anim


def flies():
    day(); city(r0=60, r1=170, n=90, keep=lambda x, y: y > 10); P, door = potty((0, 0, 0)); in_potty(P); P.scale = (1.6,) * 3
    st = flat([(4.6 * (1 if k % 2 == 0 else 0.20) * math.sin(k * math.pi / 4), 4.6 * (1 if k % 2 == 0 else 0.20) * math.cos(k * math.pi / 4)) for k in range(8)], "#FFFFFF", None, thick=0.1, emit=12.0); st.location = (9, 250, 58)
    def anim(t, d):
        u = t / (d * 0.70); a, b = Vector((-3.5, 5, 7.5)), Vector((9, 250, 58)); q = a.lerp(b, min(1, u) ** 3.0); q.z += 15 * math.sin(math.pi * min(1, u) * 0.9); P.location = q; P.rotation_euler = (R(620 * t), R(240 * t), R(90 * t)); show(P, u < 1.0)
        v = (t - d * 0.70) / 0.42; s = max(0.0001, math.sin(math.pi * max(0, min(1, v)))); st.scale = (s,) * 3; st.rotation_euler = (0, R(80 * v), 0); door.rotation_euler = (0, 0, R(-100 + 40 * math.sin(t * 25))); cam((0, -14, 12), (2.5, 100, 27), 30)
    return anim


# ------------------------------------------------------------------ 10: well
OUT_AT = 0.42                                                                 # seconds into the shot


def airout():
    g = in_cab(); b2 = empty((0, 0, 0), g.arms[-1]["hd"]); ball((0, -0.10, 0.08), 0.052, "#FFFFFF", b2, scale=(0.75, 1, 1), rough=0.2); aim(rod(0.024, "#FFFFFF", b2, rough=0.2), (0, -0.11, 0.08), (0, -0.13, -0.07)); g.hand(1, (0.40, -0.2, 0.0))
    def anim(t, d):
        k = OUT_AT; on = t < k; u = ease((t - k - 0.03) / 0.30); show(g.bud, on); show(b2, not on); g.hand(-1, Vector((-0.42, -0.12, 0.93)).lerp(Vector((-0.46, -0.44, 0.52)), u), "fist", out=1.4)
        look = 0.0 if t < k + 0.55 else (-0.9 if t < k + 0.95 else 0.9 if t < k + 1.4 else 0.0); g.face((0.085, 0.055), 0.32, (look, 0.05), 0.35 if look == 0 else 0.0, 1.0 if d * 0.90 < t < d * 0.90 + 0.12 else 0); g.head(turn=14 * look, nod=8 * bounce(t) * on, tilt=5 * (not on)); g.talk(t, 0.75, d - 0.75, "grin", "scream"); cam((0, -2.9 + 0.2 * t / d, 1.80), (0, 0, 1.64), 40)
    return anim


# ------------------------------------------------------------------ 11: Monday
UNPLUG = 0.80


def hospital(close=False):
    def build():
        world("#CFEDE8", 0.62); lamp((0, -1.2, 3.6), 90, "#FFFFFF", 0.9); fill((1.5, -4, 3), (0, 0, 1.2), 90); W = "#A9DDD3"
        box((0, 3.0, 2), (14, 0.2, 6), W); box((0, 0, -0.05), (14, 14, 0.1), "#8FC4BD")
        for k in range(12):
            box((-5.5 + k, 2.89, 1.0), (0.03, 0.02, 2.0), "#8CCABF")
        box((0, 2.88, 2.0), (14, 0.04, 0.10), "#5FB3A5"); rbox((-1.6, 2.85, 2.72), (0.62, 0.06, 0.62), "#FFFFFF"); heart(empty((-1.6, 2.78, 2.72)), 0.0, 0.2, "#E2452F")
        L0 = empty((0.55, 0.4, 3.35)); cyl((0, 0, 0), 0.62, 0.14, "#F4F6F8", L0, verts=32); cyl((0, 0, -0.08), 0.52, 0.03, "#FFFFFF", L0, verts=32, emit=4.0)
        rbox((0.15, 0.0, 0.62), (2.7, 0.95, 0.14), "#C9D2DC"); rbox((0.15, 0, 0.32), (0.5, 0.6, 0.6), "#9AA6B2"); rbox((0.15, 0.0, 0.76), (2.6, 0.9, 0.16), "#FFFFFF", bevel=0.07)
        ball((0.55, 0.0, 0.92), 0.5, "#8FD0F0", scale=(1.75, 0.80, 0.58)); rbox((-0.95, 0.0, 0.90), (0.55, 0.72, 0.16), "#FFFFFF", bevel=0.08)
        b = Guy((0, 0, 0), 0, **{**BOSS, "hat": None, "mouth": "flat", "bandage": True}, legs=False); b.root.rotation_mode = "QUATERNION"; b.root.matrix_world = Matrix.Translation((0.42, -0.02, 0.98)) @ Matrix.Rotation(R(-62), 4, "Y") @ Matrix.Rotation(R(0), 4, "Z") @ Matrix.Translation((0, 0, -0.86))
        g = Guy((0.75, 0.95, 0.02), 0, **{**KID, "vest": None, "pants": "#3FB8A5", "scrubs": "#3FB8A5"}); rbox((0, -0.27, 0.03), (0.26, 0.10, 0.13), "#DDF3F0", g.neck, bevel=0.04)
        m = empty((1.42, 0.15, 0)); rbox((0, 0, 0.72), (0.62, 0.55, 1.44), "#EDF2F7", m, bevel=0.06); rbox((0, -0.28, 1.12), (0.46, 0.04, 0.34), "#0F2A24", m)
        for k, z in enumerate((0, 0.02, 0.10, -0.08, 0.02, 0, 0)):
            if k < 6:
                aim(rod(0.010, "#3BE36B", m, verts=8), (-0.19 + 0.063 * k, -0.31, 1.12 + z), (-0.19 + 0.063 * (k + 1), -0.31, 1.12 + (0, 0.02, 0.10, -0.08, 0.02, 0, 0)[k + 1]))
        p = empty((0, -0.02, 1.45), m); aim(rod(0.028, "#FFFFFF", p), (0, 0, 0), (0, 0, 0.26)); heart(p, 0.32, 0.15); torus((0, 0, 0), 0.07, 0.025, "#FFD2E8", p, major=16, minor=6)
        pl = empty((1.25, 0.35, 1.44)); rbox((0, 0, 0.06), (0.13, 0.10, 0.16), "#22262E", pl, bevel=0.03); cord = rod(0.022, "#FF7A1A"); cord2 = rod(0.022, "#FF7A1A"); rbox((1.25, 0.35, 1.445), (0.20, 0.17, 0.03), "#C9D2DC", bevel=0.01); case = rbox((0, -0.13, 0.07), (0.19, 0.09, 0.15), "#FFFFFF", g.arms[-1]["hd"], bevel=0.04); led = ball((0, -0.05, -0.02), 0.020, "#FF2A2A", case, emit=6.0); show(case, False)
        def anim(t, d):
            up = 0.26 * ease((t - d * UNPLUG) / 0.10) if close else 0.0; pl.location.z = 1.44 + up; top = Vector((1.25, 0.35, 1.58 + up)); aim(cord, top, (1.42, 0.45, 1.82 + up / 2)); aim(cord2, (1.42, 0.45, 1.82 + up / 2), (2.3, 0.7, 1.70))
            if not close:
                g.hand(-1, (-0.42, -0.34, 0.36), "thumb"); g.hand(1, (0.42, -0.2, 0.05)); g.face((0.075, 0.055), 0.36, (0, 0), 0.55, blink(t, 2.4)); g.head(tilt=4 * math.sin(t * 3))
                b.face((-0.045, 0.045), 0.42, (0.2, 0.2), 0); cam((0.20 + 0.1 * t / d, -5.2 + 0.4 * ease(t / d), 1.95), (0.22, 0.2, 1.22), 38)
            else:
                u = ease((t - d * 0.50) / (d * 0.22)); g.talk(t, 0.05, d * 0.70, "grin", "scream"); v = ease((t - d * 0.40) / 0.2); g.head(turn=-16 + 46 * v, nod=8 * u, tilt=4); g.face((0.10, 0.08), 0.22, (-0.6 + 1.5 * v, -0.35), 0.3); g.hand(1, (0.42 + 0.08 * u, -0.2 - 0.36 * u, 0.05 + 0.60 * u + up), "open" if u < 0.9 else "fist"); g.hand(-1, (-0.36, -0.42, 0.80 + 0.03 * math.sin(t * 9)), "fist"); show(case, True)
                w = ease((t - d * 0.55) / 0.2); b.face((-0.045 + 0.13 * w, 0.045), 0.42 - 0.42 * w, (0.9 * w, 0.4 * w), 0); b.mouth("scream" if w > 0.5 else "flat"); p.rotation_euler = (R(-20 * ease((t - d * UNPLUG) / 0.12)), 0, 0); cam((0.40, -4.8 + 0.5 * ease(t / d), 1.98), (0.42, 0.2, 1.34), 38)
        return anim
    build.__name__ = "monday2" if close else "monday"
    return build


TAGS = [("CRANE OPERATOR: DAY 1", "high", "earbud"), ("SURGEON: DAY 1", "monday", "monday2")]


def touch(f, t, sh, end):
    """2D touches on the finished picture: camera shake, and the lights go out at the end"""
    import cv2, numpy as np
    a, b = sh["helicopter"]; s = 0.0
    if a <= t < sh["heard"][1]:
        s = 9.0
    if sh["boss_in_it"][0] + 0.42 <= t < sh["boss_in_it"][0] + 0.75:
        s = 14.0 * (1 - (t - sh["boss_in_it"][0] - 0.42) / 0.33)
    if s:
        f = cv2.warpAffine(f, np.float32([[1.03, 0, -16 + s * math.sin(t * 71)], [0, 1.03, -28 + s * math.cos(t * 59)]]), (1080, 1920), borderMode=cv2.BORDER_REFLECT)
    m = sh["monday2"][0] + (UNPLUG + 0.02) * (sh["monday2"][1] - sh["monday2"][0])
    if t >= m:
        f = (f * (0.10 if t > m + 0.08 else 0.45)).astype(np.uint8)
    return f


BLUR = {"riding", "helicopter", "flies", "vibing", "heard"}
# extra quiet per line: (before, after) in seconds
REST = {3: (0.0, 0.75), 4: (0.0, 0.95), 7: (0.05, 0.45), 8: (0.0, 0.10), 9: (0.0, 0.35), 11: (0.0, 0.85), 16: (0.95, 1.0), 18: (0.0, 1.0)}
SHOTS = [("lie", 0, 1, lie), ("rejected", 1, 0.52, rejected), ("interview", 1, 0.48, interview), ("ask", 2, 1, ask), ("birds", 3, 0.70, birds), ("stare", 3, 0.30, stare), ("high", 4, 0.36, high), ("earbud", 4, 0.64, earbud), ("pretty", 5, 1, pretty), ("comes_up", 6, 1, comes_up), ("boss_in_it", 7, 1, boss_in_it),
         ("putdown", 8, 1, putdown), ("thanks", 9, 0.60, thanks), ("wave", 9, 0.40, wave), ("searching", 10, 0.46, searching), ("faster", 10, 0.54, faster), ("helicopter", 11, 0.42, helicopter), ("riding", 11, 0.58, riding), ("screaming", 12, 0.48, screaming), ("vibing", 12, 0.52, vibing), ("dontlet", 13, 1, dontlet), ("heard", 14, 1, heard),
         ("let_go", 15, 0.42, let_go), ("flies", 15, 0.58, flies), ("airout", 16, 1, airout), ("monday", 17, 1, hospital()), ("monday2", 18, 1, hospital(True))]
