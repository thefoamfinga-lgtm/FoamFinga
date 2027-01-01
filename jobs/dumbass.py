"""Your best friend is an influencer, 1: he copies the guys who get hurt for a living. His own show is called DUMBASS. Nobody real, no logo of anybody.
The song comes out of the loudspeaker on his shopping cart: it starts when he hits it, and it leaves with him."""
from influencer import *
import kit

kit.DROP = "ride"
me = lambda **k: star(bowl=True, **k)


# ------------------------------------------------------------------ 0: one video
def one():
    bedroom(); g = star((0.10, 0.2, 0), 0, legs=False); f = legs(g); ringlight((-0.60, -1.25, 0), 152)
    def anim(t, d):
        w = math.sin(t * 9); g.root.location = (0.10 + 0.05 * w, 0.2, 0.03 * abs(w)); g.body.rotation_euler = (0, R(7 * w), R(12 * w)); f(14 * w, -14 * w, 10, 10); g.hand(1, (0.46, -0.30, 0.62 + 0.28 * w), "open", out=1.4); g.hand(-1, (-0.46, -0.30, 0.62 - 0.28 * w), "open", out=1.4); g.mouth("grin"); g.face((0.10, 0.08), 0.15, (-0.5, -0.1), 0, blink(t, 1.6)); g.head(tilt=-9 * w, turn=-10); cam((-0.02, -3.9 + 0.3 * t / d, 1.75), (-0.02, 0, 1.30), 35)
    return anim


def views():
    world("#FFCF3F", 0.9); fill((1.2, -4.5, 3.0), (0, 0, 1.4), 120, 2.0); box((0, 3, 1), (20, 0.1, 20), "#FFC21A"); r = bigphone((0, 0, 1.45), (0, 0, 0)); box((0, -0.045, 0.30), (1.34, 0.01, 1.84), "#8C79D8", r); head_icon(r, (0, -0.08, 0.42), 1.45); text("my first video", (0, -0.07, -0.72), 0.135, "#FFFFFF", r, extrude=0.003); n = empty((0, -0.10, -0.98), r); text("11 views", (0, 0, 0), 0.30, "#FFE14D", n, extrude=0.008, emit=0.5)
    def anim(t, d):
        u = snap((t - 0.12) / 0.2); n.scale = (max(0.01, u * (1 + 0.06 * math.sin(t * 12))),) * 3; r.rotation_euler = (0, R(-4 + 2 * math.sin(t * 5)), R(6 * math.sin(t * 3))); cam((0, -5.1 + 0.6 * ease(t / d), 1.45), (0, 0, 1.40), 40)
    return anim


def famous():
    """a red carpet (a bath towel) and nobody there"""
    yard(); box((-0.2, 0.3, 0.02), (1.25, 7.5, 0.03), "#D0253A"); g = star((-0.2, 1.5, 0), 0, legs=False, shades=False); f = legs(g); [ball((0.125 * q, -0.30, 0.425), 0.125, "#2B1B3A", g.neck, scale=(1.05, 0.5, 0.85), rough=0.06) for q in (-1, 1)]; [torus((0.125 * q, -0.325, 0.425), 0.112, 0.020, PINK, g.neck, rot=(R(90), 0, 0), major=28, minor=8).__setattr__("scale", (1.05, 0.85, 1)) for q in (-1, 1)]
    for x in (-1.05, 0.65):
        for y in (-0.6, 1.2, 3.0):
            cyl((x, y, 0.45), 0.035, 0.9, "#E8C13A", verts=16); ball((x, y, 0.93), 0.065, "#E8C13A")
        [L.cord([(x, a, 0.85), (x, a + 0.9, 0.58), (x, a + 1.8, 0.85)], "#8E1A2A", 0.03) for a in (-0.6, 1.2)]
    c = empty((1.02, -0.2, 0)); ball((0, 0, 0.16), 0.16, "#F0A030", c, scale=(0.8, 1, 1)); ball((0, -0.09, 0.38), 0.13, "#F0A030", c); [L.cone((0.07 * q, -0.07, 0.50), 0.05, 0.0, 0.11, "#F0A030", c, verts=8) for q in (-1, 1)]; [ball((0.05 * q, -0.20, 0.40), 0.026, "#15151A", c) for q in (-1, 1)]; L.cord([(0.05, 0.12, 0.08), (0.30, 0.22, 0.10), (0.36, 0.10, 0.34)], "#F0A030", 0.035)
    def anim(t, d):
        w = math.sin(t * 7.5); g.root.location = (-0.2 + 0.05 * w, 1.6 - 1.5 * t / d, 0.02 * abs(w)); g.body.rotation_euler = (R(-5), R(4 * w), R(8 * w)); f(22 * w, -22 * w, 8, 8); g.hand(1, (0.50, -0.28, 0.88), "open", rot=(0, 22 * math.sin(t * 13), 0), out=1.4); g.hand(-1, (-0.42, -0.1, 0.06), "fist", out=1.5); g.mouth("grin"); g.head(nod=-8, turn=12 * math.sin(t * 4)); cam((0.10, -3.6, 1.55), (0.05, 0, 1.28), 35)
    return anim


quit_ = solo("quit_", lambda: yard(), star, lambda g, t, d: (g.hand(1, (0.10, -0.46, 0.34), "open", rot=(0, -60, 0), out=1.5) if t > d * 0.5 else g.hand(1, (0.48, -0.36, 0.50), "open", rot=(0, 30, 0)), g.hand(-1, (-0.38, -0.15, 0.0))), look=(-0.3, 0), brow=(0.02, 0.10), lid=0.42, nod=-5, dist=3.1)
nine = solo("nine", lambda: yard(), KID_, look=(0.4, 0), brow=(0.02, 0.02), lid=0.42, tilt=0, tail=0.35)


def fan():
    """he signs your forehead"""
    yard(); y = Guy((-0.42, 0, 0), 6, **KIDG); g = star((0.58, 0.02, 0), -28); p = empty((0, -0.06, 0.05), g.arms[-1]["hd"]); aim(rod(0.030, "#22262E", p), (0.04, 0, -0.06), (-0.16, -0.02, 0.10)); aim(rod(0.018, PINK, p), (-0.16, -0.02, 0.10), (-0.20, -0.02, 0.13)); ink = [aim(rod(0.012, PINK, y.neck), (-0.13 + 0.045 * k, -0.300 + 0.06 * abs(k - 2.5) / 2.5, 0.545 + 0.035 * (k % 2)), (-0.085 + 0.045 * k, -0.300 + 0.06 * abs(k - 1.5) / 2.5, 0.545 + 0.035 * ((k + 1) % 2))) for k in range(6)]
    def anim(t, d):
        u = min(1, max(0, (t - 0.15) / (d * 0.55))); [show(o, u * 6 > k) for k, o in enumerate(ink)]; g.hand(-1, (-0.52 + 0.10 * u, -0.47, 1.09 + 0.03 * math.sin(t * 28) * (u < 1)), "fist", out=1.4); g.hand(1, (0.40, -0.1, 0.0)); g.talk(t, 0.05, d - 0.2, "grin", "scream"); g.face((0.06, 0.08), 0.40, (-0.6, 0), 0, blink(t, 1.7)); g.head(turn=-12, tilt=-5); y.mouth("flat"); y.face((0.03, 0.02), 0.42, (0.5, 0.5 if t < d * 0.6 else -0.1), 0, blink(t, 2.1)); [y.hand(q, (0.38 * q, -0.12, 0)) for q in (-1, 1)]; cam((0.04, -3.7, 1.85), (0.04, 0, 1.60), 40)
    return anim


# ------------------------------------------------------------------ 1: the show
def getup():
    """helmet, goggles, pillows: ready for anything"""
    yard(); g = me(loc=(0, 0, 0), legs=False, word=None); f = legs(g); f(4, -4); b = g.body; rbox((0, -0.26, 0.36), (0.62, 0.20, 0.52), "#F4F1EA", b, bevel=0.09); [torus((0, 0, z), 0.355, 0.022, "#AEB4BC", b, major=36, minor=8) for z in (0.24, 0.48)]; cp = empty((0, 0.20, 0.55), b); cl = rbox((0, 0.10, -0.55), (0.9, 0.03, 1.15), "#E2352F", cp, bevel=0.012)
    for q in (-1, 1):
        a = g.arms[q]; cyl((0, 0, -0.13), 0.115, 0.17, "#FFFFFF", a["hd"], verts=24)
        torus((0.118 * q, -0.335, 0.425), 0.125, 0.026, "#FF8A1F", g.neck, rot=(R(90), 0, 0), major=28, minor=8)
    aim(rod(0.016, "#FF8A1F", g.neck), (-0.02, -0.35, 0.43), (0.02, -0.35, 0.43))
    def anim(t, d):
        cp.rotation_euler = (R(26 + 9 * math.sin(t * 8)), R(4 * math.sin(t * 6)), 0); [g.hand(q, (0.34 * q, -0.10, 0.02), "fist", out=3.4) for q in (-1, 1)]; g.mouth("grin"); g.face((-0.03, 0.09), 0.34, (0, 0.2), 0, blink(t, 1.6)); g.head(nod=-7, turn=10 * math.sin(t * 2)); cam((0, -3.3 - 0.7 * t / d, 0.85 + 0.45 * t / d), (0, 0, 1.15 + 0.1 * t / d), 34)
    return anim


def banner():
    b = empty((0, 1.5, 2.95)); rbox((0, 0, 0), (3.3, 0.05, 1.0), "#FFFFFF", b, bevel=0.01); text("DUMBASS", (0, -0.035, -0.02), 0.66, "#E2352F", b, extrude=0.004); rn = random.Random(5); [box((-1.35 + 0.47 * k, -0.035, -0.46 - 0.06 * rn.random()), (0.045, 0.01, 0.10 + 0.16 * rn.random()), "#E2352F", b) for k in range(7)]; [aim(rod(0.035, "#C9A26B"), (1.7 * q, 1.54, 0), (1.7 * q, 1.54, 3.5)) for q in (-1, 1)]; return b


def welcome():
    yard(house=True); b = banner(); g = me(loc=(0, 0, 0))
    def anim(t, d):
        u = snap((t - d * 0.45) / 0.2); [g.hand(q, Vector((0.38 * q, -0.30, 0.20)).lerp(Vector((0.60 * q, -0.10, 0.98)), u), "open" if u > 0.5 else "fist", out=1.4) for q in (-1, 1)]; g.talk(t, 0.03, d - 0.2, "grin", "scream"); g.face((0.10, 0.09), 0.05, (0, 0), 0, 0); g.head(nod=-4, tilt=6 * math.sin(t * 8)); g.root.location.z = 0.06 * abs(math.sin(t * 10)) * u; b.rotation_euler = (0, R(-3 + 1.5 * math.sin(t * 3)), 0); cam((0, -4.6 + 0.3 * t / d, 1.45), (0, 0, 1.78), 33)
    return anim


def bowl_(knock):
    def build():
        yard(); g = me(loc=(0.56, 0, 0), rot=-14); y = Guy((-0.58, -0.05, 0), 18, **KIDG); lf = ball((0, 0, 0), 0.09, "#6CC24A", None, scale=(1.2, 0.35, 0.8))
        def anim(t, d):
            if knock:
                k = abs(math.sin(t * 11)) if d * 0.30 < t < d * 0.80 else 1.0; g.hand(1, (0.42, -0.20, 0.98 + 0.10 * k), "fist", out=1.5); g.talk(t, 0.05, d - 0.2); g.face((0.05, 0.10), 0.42, (-0.4, 0.0), 0, blink(t, 1.8)); g.head(turn=-10, tilt=5); v = ease((t - d * 0.45) / 0.5); lf.location = (0.44, -0.44 - 0.05 * v, 1.98 - 1.1 * v); lf.rotation_euler = (0, 4 * v, 2 * v); y.mouth("flat"); y.face((0.02, 0.01), 0.42, (0.6, 0.3 - 0.9 * v), 0, 0); y.head(turn=14, nod=8 * v); y.hand(1, (0.36, -0.1, 0))
            else:
                show(lf, False); g.hand(1, (0.38, -0.1, 0.02), out=1.4); g.mouth("grin"); g.face((0.03, 0.09), 0.36, (0, 0), 0, blink(t, 1.9)); g.head(nod=-4); y.talk(t, 0.05, d - 0.25); y.face((0.10, 0.02), 0.14, (0.6, 0.35), 0, blink(t, 2.2)); y.head(turn=16, nod=-3); y.hand(1, Vector((0.38, -0.15, 0)).lerp(Vector((0.46, -0.38, 0.92)), snap(t / 0.25)), "open", rot=(0, 40, 0), out=1.2)
            g.hand(-1, (-0.36, -0.1, 0.0)); y.hand(-1, (-0.36, -0.1, 0)); cam((0, -4.0, 1.90), (0, 0, 1.60), 39)
        return anim
    build.__name__ = "helmet" if knock else "bowl"; return build


# ------------------------------------------------------------------ 2: the professional
def soccerball(parent=None, loc=(0, 0, 0), r=0.17):
    e = empty(loc, parent); ball((0, 0, 0), r, "#FFFFFF", e, rough=0.3)
    for v in ((0, -1, 0), (0.85, -0.3, 0.45), (-0.85, -0.3, 0.45), (0.3, -0.5, -0.8), (-0.35, 0.4, 0.85), (0, 1, -0.2), (0.6, 0.6, 0.5), (-0.6, -0.55, -0.55)):
        u = Vector(v).normalized(); ball(u * r * 0.93, r * 0.33, "#22262E", e, seg=10)
    return e


def striker(loc, rot):
    """grandma in her kit: cleats, knee socks, headband"""
    o = gran(loc, rot); [show(q, False) for q in [c for c in o.root.children if c.type == "MESH"]]; f = legs(o, "#7E6A9C", "#E2352F"); t = torus((0, 0.02, 0.600), 0.338, 0.036, "#E2352F", o.neck, major=36, minor=10); t.scale = (1.0, 1.0, 1.3); text("10", (0, -0.285, 0.36), 0.24, "#FFFFFF", o.body, extrude=0.008); return o, f


def standoff():
    yard(); g = me(loc=(0.62, 0.2, 0), rot=-60, legs=False); f = legs(g); f(0, 0); o, k = striker((-0.72, 0.0, 0), 42)
    def anim(t, d):
        w = math.sin(t * 8); k(30 * max(0, w), 30 * max(0, -w), 40 * max(0, w), 40 * max(0, -w)); o.root.location.z = 0.05 * abs(w); [o.hand(q, (0.36 * q, -0.30, 0.44 + 0.08 * w * q), "fist", out=1.2) for q in (-1, 1)]; o.mouth("grin"); o.face((-0.03, 0.06), 0.30, (0.5, 0), 0, blink(t, 1.8)); o.head(turn=10, tilt=4 * w); [g.hand(q, (0.30 * q, -0.06, 0.96), "fist", out=3.2) for q in (-1, 1)]; g.mouth("grin"); g.face((0.05, 0.09), 0.34, (-0.5, 0), 0, blink(t, 1.5)); g.head(turn=-8); cam((0, -4.5 + 0.3 * t / d, 1.70), (0, 0, 1.28), 38)
    return anim


def soccer():
    yard(); o, k = striker((0, 0, 0), 0); b = soccerball(o.arms[1]["hd"], (0, -0.02, 0.38)); aim(rod(0.027, GRAN["skin"], o.arms[1]["hd"]), (0, 0, 0.05), (0, -0.02, 0.21))
    def anim(t, d):
        o.hand(1, (0.44, -0.34, 0.60), "fist", out=1.4); o.hand(-1, (-0.38, -0.12, 0.0), out=1.5); b.rotation_euler = (0.3, 0.2, t * 14); o.talk(t, 0.05, d - 0.25, "grin", "scream"); o.face((0.05, 0.05), 0.38, (0, 0), 0, blink(t, 1.9)); o.head(tilt=6, turn=-5); cam((0.06, -3.3 + 0.2 * t / d, 1.55), (0.06, 0, 1.40), 40)
    return anim


worst = solo("worst", lambda: yard(), me, lambda g, t, d: [g.hand(q, (0.30 * q, -0.06, 0.96), "fist", out=3.2) for q in (-1, 1)], look=(-0.5, 0), brow=(-0.02, 0.10), lid=0.46, nod=-6, dist=3.1)
HIT = 0.62                                                                     # seconds into the kick


def kick():
    yard(); g = me(loc=(0.45, 0.2, 0), rot=-88, legs=False); f = legs(g); o, k = striker((-2.6, 0.2, 0), 88); bo = g.bowl; st = [flat([(0.42 * (1 if i % 2 else 0.45) * math.sin(i * math.pi / 8), 0.42 * (1 if i % 2 else 0.45) * math.cos(i * math.pi / 8)) for i in range(16)], "#FFF6A8", None, thick=0.02, emit=4.0)]
    def anim(t, d):
        u = min(1, t / HIT); w = math.sin(t * 16); o.root.location = (-2.5 + 2.28 * u, 0.1, 0.05 * abs(w) * (u < 1)); q = t - HIT
        if q < -0.13:
            k(38 * w, -38 * w, 30, 30)
        else:
            v = ease((q + 0.13) / 0.16); k(0, -45 + 150 * v, 0, 50 * (1 - v)); o.body.rotation_euler = (R(-14 * v), 0, 0)
        [o.hand(z, (0.50 * z, -0.1, 0.55), "fist", out=1.6) for z in (-1, 1)]; o.mouth("grin"); o.face((-0.05, 0.06), 0.25, (0, 0), 0, 0)
        z = 0.0 if q < 0 else 9.0 * q - 1.2 * q * q; g.root.location = (0.45 + 0.35 * max(0, q), 0.2, z); g.root.rotation_euler = (0, R(-24 * min(1, max(0, q) / 0.4)), R(-88)); f(12, 12) if q < 0 else f(60, 60, 70, 70); [g.hand(s, (0.30 * s, -0.06, 0.96) if q < 0 else (0.16 * s, -0.42, 0.06), "fist", out=3.0) for s in (-1, 1)]; g.mouth("grin" if q < 0 else "scream"); g.face((0.12, 0.06), 0.0 if q > 0 else 0.3, (0, 0), 0 if q < 0 else -1.2, 0); g.head(turn=40 if q < 0 else 50)
        show(st[0], 0 <= q < 0.12); st[0].location = (0.30, -0.35, 0.98); st[0].scale = (1 + 4 * max(0, q),) * 3; s = 0.05 * math.sin(t * 80) * math.exp(-max(0, q) * 9) * (q > 0); cam((0.0 + s, -5.6, 1.65 + s), (0.0, 0, 1.45), 35)
    return anim


def squeak():
    """he has landed again"""
    yard(); g = me(loc=(0, 0, 0), legs=False, skin="#EE8E68"); f = legs(g); f(16, 16, 34, 34); g.bowl.rotation_euler = (0, R(8), 0); te = [ball((0, 0, 0), 0.030, SWEAT, g.neck, scale=(0.8, 0.8, 1.4), emit=0.2) for _ in range(4)]
    def anim(t, d):
        s = 0.012 * math.sin(t * 45); g.root.location = (s, 0, -0.05); [g.hand(q, (0.07 * q, -0.40, -0.02), "fist", out=1.8) for q in (-1, 1)]; g.talk(t, 0.05, d - 0.2, "frown", "flat"); g.face((0.13, 0.0), 0.0, (0, 0), -0.9, 0); g.head(tilt=3 * math.sin(t * 31)); g.body.rotation_euler = (R(13), 0, 0)
        for k, o in enumerate(te):
            u = (t * 1.5 + k * 0.25) % 1; q = -1 if k % 2 else 1; o.location = (q * (0.22 + 0.16 * u), -0.28, 0.38 - 0.5 * u * u)
        cam((0, -3.2 + 0.5 * ease(t / d), 1.62), (0, 0, 1.42), 40)
    return anim


def texting(g, t, d):
    u = ease((t - d * 0.10) / 0.2); g.hand(1, Vector((0.20, -0.46, 0.50)).lerp(Vector((0.34, -0.42, 0.30)), u), "fist", out=1.2); g.hand(-1, (-0.36, -0.15, 0.0))


again = solo("again", lambda: yard(), KID_, texting, look=lambda t, d: (0.25, -0.8) if t < d * 0.12 else (0.4, 0), brow=(0.06, 0.02), lid=0.34, tilt=4, tail=0.3, extra=lambda g: (handphone(g.arms[1]["hd"]), None)[1])


def love():
    yard(); o, k = striker((0, 0, 0), 0)
    def anim(t, d):
        w = math.sin(t * 9); [o.hand(q, (0.07 * q, -0.44, 0.44 + 0.02 * w), "fist", out=2.4) for q in (-1, 1)]; o.talk(t, 0.05, d - 0.3, "grin", "scream"); o.face((-0.02, 0.07), 0.30, (0, 0), 0, 0); o.head(tilt=14 * math.sin(t * 5), nod=4); cam((0, -2.9 + 0.5 * ease(t / d), 1.50), (0, 0, 1.46), 40)
    return anim


def over():
    """once more, seen from across the street"""
    yard(); g = me(loc=(-1.1, 9.4, 0), legs=False); f = legs(g); f(50, 20, 70, 40); g.root.scale = (1.25,) * 3
    def anim(t, d):
        u = t / d; g.root.location = (-1.1 + 1.1 * u, 9.0, 1.6 + 7.2 * u - 2.2 * u * u); g.root.rotation_euler = (0, R(330 * u), 0); [g.hand(q, (0.5 * q, -0.1, 0.9), "open", out=1.2) for q in (-1, 1)]; g.mouth("scream"); g.face((0.12, 0.03), 0, (0, 0), -0.6, 0); cam((0, -6.5, 1.5), (0, 8, 3.9), 36)
    return anim


# ------------------------------------------------------------------ 3: the alligator
def pool(loc):
    p = empty(loc); torus((0, 0, 0.14), 1.28, 0.15, "#3FA7F0", p, major=48, minor=14).scale = (0.78, 1.28, 1); torus((0, 0, 0.36), 1.28, 0.13, "#FFFFFF", p, major=48, minor=14).scale = (0.78, 1.28, 1); cyl((0, 0, 0.17), 1.22, 0.10, "#6FD0F5", p, verts=48, rough=0.08).scale = (0.78, 1.28, 1); return p


def sit(g, hat=True):
    """on the back of the animal; legs hang to both sides"""
    for q in (-1, 1):
        a = empty((0, 0, 0), g.body); aim(rod(0.115, "#3A4FA0", a), (0.13 * q, 0.02, 0.02), (0.42 * q, -0.22, -0.10)); ball((0.42 * q, -0.22, -0.10), 0.112, "#3A4FA0", a); aim(rod(0.11, "#3A4FA0", a), (0.42 * q, -0.22, -0.10), (0.50 * q, -0.20, -0.48)); rbox((0.50 * q, -0.27, -0.50), (0.20, 0.38, 0.16), "#F4F4F6", a, bevel=0.07)
    if hat:
        n = g.neck; ball((0, 0.02, 0.62), 0.56, "#A8683A", n, scale=(1.05, 0.85, 0.10)); ball((0, 0.03, 0.70), 0.30, "#A8683A", n, scale=(1, 0.95, 0.85)); torus((0, 0.03, 0.66), 0.295, 0.03, "#5A3A22", n, major=32, minor=8)


def rodeo(real=True, lid=True):
    yard(); pool((0, 0.55, 0)); r, j, ls = gator((0, 0.75, 0.12), 0, real); g = star((0, 0.95, -0.28), 0, legs=False, shades=False); sit(g); [show(o, lid) for o in ls]; return g, r, j, ls


def ride_it():
    g, r, j, ls = rodeo(); lo = empty((0, 0, 0)); torus((0, 0, 0), 0.48, 0.055, "#FF8A1F", lo, major=44, minor=12); rp = rod(0.045, "#FF8A1F")
    def anim(t, d):
        w = math.sin(t * 7); g.root.rotation_euler = (0, R(7 * w), 0); g.hand(-1, (-0.10, -0.42, 0.14), "fist"); p = Vector((0.40, -0.06, 1.10 + 0.05 * w)); p = g.hand(1, p, "fist", out=1.4); bpy.context.view_layer.update(); c = g.body.matrix_world @ Vector(p); a = t * 11; lo.location = (c.x - 0.30 + 0.10 * math.cos(a), c.y + 0.10 * math.sin(a), c.z + 0.42); lo.rotation_euler = (R(13 * math.sin(a)), R(13 * math.cos(a)), 0); aim(rp, c, lo.location + Vector((0.46 * math.cos(-0.3), 0.46 * math.sin(-0.3), 0))); g.talk(t, 0.2, d - 0.2, "grin", "scream"); g.face((0.05, 0.09), 0.25, (0, 0), 0, blink(t, 1.6)); g.head(tilt=-6 * w); cam((0.25, -4.6 + 0.4 * t / d, 1.75), (0.02, 0, 1.06), 36)
    return anim


def overthere():
    yard(); y = Guy((-0.35, 0, 0), 10, **KIDG); f, _, ls = gator((1.55, 3.0, 0.02), -32, False); [show(o, False) for o in ls]; f.scale = (1.25,) * 3
    def anim(t, d):
        y.hand(1, (0.60, -0.10, 0.62 + 0.04 * math.sin(t * 16)), "open", rot=(0, 75, 0), out=1.0); y.hand(-1, (-0.42, -0.34, 0.56), "open", out=1.2); y.talk(t, 0.0, d - 0.15, "frown", "scream"); y.face((0.13, 0.02), 0.0, (-0.3, 0), 0, 0); y.head(nod=4 * math.sin(t * 13), turn=-8); z = ease((t - d * 0.45) / 0.35); cam((0.12 + 0.25 * z, -3.6, 1.80), (0.12 + 0.30 * z, 0, 1.55 - 0.10 * z), 38)
    return anim


def sitting():
    """behind his back, or rather under it, somebody wakes up"""
    g, r, j, ls = rodeo()
    def anim(t, d):
        u = snap((t - d * 0.52) / 0.15); [setattr(l, "rotation_euler", (R(50 - 105 * u), 0, 0)) for l in ls]; j.rotation_euler = (R(-3 * u - 3 * max(0, math.sin(t * 9)) * u), 0, 0); [g.hand(q, (0.30 * q, -0.36, 0.10), "fist") for q in (-1, 1)]; g.talk(t, 0.05, d * 0.62, "flat", "scream"); z = t > d * 0.66; g.face((0.12 if z else 0.04, 0.03), 0.0 if z else 0.34, (0, -0.9 if z else 0), 0, 0); g.head(nod=14 if z else 0, tilt=3); k = ease((t - d * 0.40) / 0.4); cam(Vector((0, -3.3, 1.75)).lerp(Vector((0.36, -3.0, 0.92)), k), Vector((0, 0, 1.25)).lerp(Vector((0.02, 0, 0.78)), k), 36)
    return anim


def chase():
    """both of them cross the yard"""
    yard(house=False, fence=False, drive=False); W_ = empty(); [picket(-12 + 0.66 * k, 3.2, W_) for k in range(38)]; box((0, 3.26, 0.75), (40, 0.05, 0.10), "#E9EDF1"); box((0, 3.26, 0.32), (40, 0.05, 0.10), "#E9EDF1"); [L.house((-9 + 6.0 * k, 9.5, 0), 4.2, 3, 2.8, ("#F6DDA6", "#BFD8E8", "#F3B9A8")[k % 3], ("#C4553F", "#4A6FA5", "#7A5AA0")[k % 3]).__setattr__("parent", W_) for k in range(5)]
    g = star((0.42, 0, 0), 84, legs=False, shades=False); f = legs(g); n = g.neck; ball((0, 0.10, 0.66), 0.56, "#A8683A", n, scale=(1.05, 0.85, 0.10), rot=(R(-16), 0, 0)); ball((0, 0.12, 0.74), 0.30, "#A8683A", n, scale=(1, 0.95, 0.85)); r, j, ls = gator((0, 0, 0), 0, True); [show(l, False) for l in ls]; r.scale = (0.80,) * 3
    def anim(t, d):
        w = math.sin(t * 21); W_.location.x = -((t * 7.5) % 1.98); g.root.location = (0.40 + 0.05 * math.sin(t * 5), 0, 0.10 * abs(w)); g.root.rotation_euler = (0, R(10), R(84)); f(58 * w, -58 * w, 30 + 30 * w, 30 - 30 * w); [g.hand(q, (0.42 * q, -0.30, 0.92 + 0.10 * math.sin(t * 23 + q)), "open", out=1.2) for q in (-1, 1)]; g.mouth("scream"); g.face((0.13, 0.05), 0, (0, 0), 0, 0); g.head(turn=-52, tilt=6 * w)
        r.location = (-1.04 + 0.02 * w, 0.02, 0.66 + 0.08 * math.sin(t * 17)); r.rotation_euler = (R(-90 + 90 + 8 * math.sin(t * 15)), R(0), R(90)); j.rotation_euler = (R(-20), 0, 0); cam((-0.28, -5.9, 1.45), (-0.28, 0, 1.02), 34)
    return anim


# ------------------------------------------------------------------ 4: the big finish
def slope(k=13.0, sea=True):
    """a road that drops away behind the crest"""
    day(0.85, (46, 0, 34), 3.0); fill((1.4, -4.6, 2.8), (0, 0, 1.3), 110, 2.0, "#FFF3DF"); box((0, -6, -0.06), (60, 20, 0.1), "#7FC255"); box((0, -6, -0.03), (3.6, 20, 0.08), "#6A707C")


def cartshot():
    slope(); box((0, 3, 1), (40, 0.1, 30), "#FFC21A"); r = trolley(); sp, cs = speaker(r, (0, -0.86, 0.78), 0.95); [rbox((0.53 * q, 0, 0.78), (0.04, 0.9, 0.22), "#E2352F", r, rot=(0, R(8 * q), 0), bevel=0.01) for q in (-1, 1)]; text("DUMBASS", (0, 0, 0), 0.17, "#FFFFFF", empty((-0.56, 0, 0.78), r, rot=(0, 0, R(-90))), extrude=0.004)
    def anim(t, d):
        r.rotation_euler = (0, 0, R(-20 - 30 * t / d)); r.location.z = 0.35 * math.exp(-t * 9); cam((0, -3.3, 1.45), (0, 0, 0.66), 36)
    return anim


def rampshot():
    yard(house=False); p = empty((0, 1.2, 0)); rbox((0, 0, 0.48), (1.9, 2.3, 0.07), "#D9A765", p, rot=(R(24), 0, 0), bevel=0.01); [rbox((0.55 * q, 0.95, 0.14 + 0.19 * k), (0.42, 0.24, 0.18), "#B5523B", p, bevel=0.015) for q in (-1, 1) for k in range(4)]; s = empty((0, 0, 0.53), p, rot=(R(24), 0, 0)); text("SAFE", (0, -0.25, 0.01), 0.62, "#E2352F", s, rot=(R(0), 0, 0), extrude=0.004); [aim(rod(0.01, "#8A919C"), (x, 0.1, 0.05), (x + 0.05, 0.1, 0.25)) for x in (-0.9, 0.9)]
    def anim(t, d):
        s_ = 0.02 * math.sin(t * 50) * math.exp(-t * 6); cam((0.3 * t / d, -3.0 + 0.3 * t / d, 2.35), (0, 1.0, 0.55), 36)
    return anim


def hillshot():
    """looking down. All the way down"""
    world("#8FD3F4", 0.9); sun((50, 0, 30), 3.2, "#FFF1D6", 4); T_ = empty((0, 0, 0), rot=(R(-32), 0, 0)); box((0, 30, -0.05), (120, 80, 0.1), "#7FC255", T_); box((0, 30, 0.0), (3.4, 80, 0.06), "#6A707C", T_); [box((0, 1.5 + 3.2 * k, 0.04), (0.16, 1.5, 0.02), "#FFE14D", T_) for k in range(22)]; rn = random.Random(4)
    for k in range(22):
        q = -1 if k % 2 else 1; h = L.house((q * rn.uniform(4.0, 7.5), 9 + 2.8 * k, 0), 3.2, 3, 2.4, rn.choice(("#F6DDA6", "#BFD8E8", "#F3B9A8", "#D7E3C4")), rn.choice(("#C4553F", "#4A6FA5", "#7A5AA0")), 90 * q); h.parent = T_
        h = ball((q * rn.uniform(2.8, 3.6), 7 + 2.8 * k, 1.0), 0.9, "#4FA84A", T_, scale=(1, 1, 1.3), seg=12)
    box((0, 160, -46), (600, 190, 0.1), "#9CCB7C"); [box((-60 + 11 * (k % 12), 78 + 14 * (k // 12), -44 + 0), (6, 6, 5 + 5 * ((k * 7) % 4)), ("#F3D9B1", "#E9B7A0", "#BFD8E8", "#E6E1EF")[k % 4]) for k in range(36)]; rbox((0, -0.5, -0.1), (14, 2.4, 0.2), "#6A707C"); r = trolley(); r.location = (0, -0.1, 0.0); r.rotation_euler = (0, 0, R(180))
    def anim(t, d):
        z = ease(t / d); cam((0.0, -3.3 + 0.5 * z, 2.1 + 1.1 * z), (0, 8, -1.6 - 1.4 * z), 30)
    return anim


def in_cart(parent=None, **k):
    """the friend in the cart, loudspeaker in front"""
    r = trolley(parent); g = star((0, 0.05, -0.18), 0, legs=False, bowl=True, **k); g.root.parent = r
    for q in (-1, 1):
        a = empty((0, 0, 0), g.body); aim(rod(0.115, "#3A4FA0", a), (0.13 * q, 0, 0.02), (0.20 * q, -0.40, 0.26)); ball((0.20 * q, -0.40, 0.26), 0.112, "#3A4FA0", a); aim(rod(0.11, "#3A4FA0", a), (0.20 * q, -0.40, 0.26), (0.20 * q, -0.56, -0.06))
    sp, cs = speaker(r, (0, -0.90, 0.80), 0.95); return r, g, cs


def crest():
    slope(); box((0, 60, -14), (400, 60, 0.1), "#9CCB7C"); c = cloud(-2.6, 20, 4.6); c.scale = (2.4,) * 3; c = cloud(3.4, 22, 6.4); c.scale = (2.0,) * 3


def brakes():
    crest(); r, g, cs = in_cart(); r.location = (0.42, 0.1, 0); r.rotation_euler = (0, 0, R(-16)); y = Guy((-0.72, 0.0, 0), 24, **KIDG)
    def anim(t, d):
        y.talk(t, 0.05, d - 0.25, "frown", "scream"); y.face((0.11, 0.01), 0.08, (0.6, -0.7), 0, blink(t, 2.0)); y.head(turn=16, nod=12); y.hand(1, (0.46, -0.38, 0.06), "open", rot=(0, 70, 0)); y.hand(-1, (-0.36, -0.36, 0.44), "open"); g.hand(1, (0.44, -0.20, 0.30), "fist"); g.hand(-1, (-0.44, -0.20, 0.30), "fist"); g.mouth("grin"); g.face((0.05, 0.09), 0.32, (0, 0.1), 0, blink(t, 1.7)); g.head(tilt=4 * math.sin(t * 4)); cam((-0.05, -4.3, 1.85), (-0.05, 0, 1.30), 37)
    return anim


PRESS = 0.74                                                                   # share of `theme`: he hits the button


def theme():
    crest(); r, g, cs = in_cart()
    def anim(t, d):
        k = d * PRESS; u = ease((t - k + 0.22) / 0.20); b = ease((t - k - 0.08) / 0.25); on = t >= k; g.hand(1, Vector((0.44, -0.36, 0.62)).lerp(Vector((0.14, -0.62, 0.62)), u).lerp(Vector((0.50, -0.20, 0.98)), b), "open" if u < 0.5 else "fist", out=1.3); g.hand(-1, Vector((-0.44, -0.24, 0.34)).lerp(Vector((-0.50, -0.20, 0.98)), b), "fist", out=1.3); g.talk(t, 0.05, k - 0.15, "grin", "scream"); g.face((0.03, 0.09), 0.36 if not on else 0.1, (0, -0.3 if on else 0), 0, 0); g.head(nod=(12 * u if not on else 9 * bounce(t)), tilt=5)
        if on:
            thump(cs, t, 0.6)
        cam((0, -3.9 + 0.3 * t / d, 1.90), (0, 0, 1.28), 37)
    return anim


def push():
    """off he goes, and the song goes with him"""
    world("#8FD3F4", 0.9); sun((50, 0, 30), 3.2, "#FFF1D6", 4); fill((1.0, -6.0, 3.0), (0, 0, 1.4), 120, 2.0); T_ = empty((0, 0, 0), rot=(R(-17), 0, 0)); box((0, 40, -0.05), (160, 90, 0.1), "#7FC255", T_); box((0, 40, 0.0), (3.4, 90, 0.06), "#6A707C", T_); [box((0, 1.5 + 3.2 * k, 0.04), (0.16, 1.5, 0.02), "#FFE14D", T_) for k in range(22)]; rn = random.Random(4); box((0, -4, -0.05), (60, 8, 0.1), "#7FC255"); box((0, -4, -0.02), (3.4, 8, 0.06), "#6A707C")
    for k in range(18):
        q = -1 if k % 2 else 1; h = L.house((q * rn.uniform(4.0, 6.5), 9 + 3.2 * k, 0), 3.2, 3, 2.4, rn.choice(("#F6DDA6", "#BFD8E8", "#F3B9A8")), rn.choice(("#C4553F", "#4A6FA5")), 90 * q); h.parent = T_
    r, g, cs = in_cart(T_); y = Guy((-0.66, -0.2, 0), 160, **KIDG)
    def anim(t, d):
        s = 1.2 * t + 7.0 * t * t; r.location = (0.25 * math.sin(t * 5), 0.4 + s, 0.03 * abs(math.sin(t * 30))); r.rotation_euler = (0, 0, R(180 + 5 * math.sin(t * 7))); [g.hand(q, (0.52 * q, -0.1, 0.98 + 0.05 * math.sin(t * 20 + q)), "open", out=1.2) for q in (-1, 1)]; y.hand(-1, Vector((-0.38, -0.3, 0.2)).lerp(Vector((-0.50, -0.25, 1.0)), ease(t / 0.3)), "open", out=1.2); y.hand(1, (0.42, -0.35, 0.6), "open", out=1.2); cam((0.35, -4.4, 2.35), (0.05, 3.0, 0.75), 34)
    return anim


def rush():
    """the street comes towards us from behind him; repeats every 12 metres"""
    world("#8FD3F4", 0.85); sun((48, 0, 28), 3.2, "#FFF1D6", 4); fill((1.0, -5.0, 2.6), (0, 0, 1.3), 130, 2.0); T_ = empty((0, 0, 0), rot=(R(15), 0, 0)); box((0, 40, -0.06), (160, 110, 0.1), "#7FC255", T_); box((0, 40, -0.01), (4.6, 110, 0.06), "#6A707C", T_); H_ = empty((0, 0, 0), T_)
    for k in range(-2, 7):
        for m in range(4):
            box((0, 12 * k + 3 * m, 0.03), (0.16, 1.5, 0.02), "#FFE14D", H_)
        for q in (-1, 1):
            h = L.house((5.4 * q, 12 * k + 4 + 3 * q, 0), 4.0, 3.4, 2.8, ("#F6DDA6", "#BFD8E8")[q > 0], ("#C4553F", "#4A6FA5")[q > 0], -90 * q); h.parent = H_; ball((3.1 * q, 12 * k - 2, 1.2), 0.9, "#4FA84A", H_, scale=(1, 1, 1.3), seg=14); cyl((3.1 * q, 12 * k - 2, 0.3), 0.12, 0.8, "#6B4A2E", H_); rbox((2.75 * q, 12 * k + 7, 0.62), (0.34, 0.5, 0.30), "#E2352F", H_, bevel=0.06); cyl((2.75 * q, 12 * k + 7, 0.25), 0.05, 0.5, "#8A919C", H_)
    return T_, H_


def ride():
    T_, H_ = rush(); r, g, cs = in_cart(T_); lf = [ball((0, 0, 0), 0.07, "#6CC24A", r, scale=(1.2, 0.35, 0.8)) for _ in range(5)]
    def anim(t, d):
        H_.location.y = (t * 19.0) % 12 - 12 + 0.0; q = bounce(t); s_ = math.sin(math.pi * beat(t)); r.location = (0.26 * math.sin(t * 3.3), 0, 0.025 * abs(math.sin(t * 31))); r.rotation_euler = (0, R(4 * math.sin(t * 3.3 + 1)), R(8 * math.cos(t * 3.3))); thump(cs, t, 0.8); early = t < d * 0.42
        if early:
            [g.hand(k, (0.46 * k, -0.30, 0.24), "fist", out=1.5) for k in (-1, 1)]; g.mouth("scream"); g.face((0.13, 0.04), 0.0, (0, 0), 0, 0); g.head(nod=-7, turn=7 * math.sin(t * 21))
        else:
            [g.hand(k, (0.52 * k, -0.16, 0.92 + 0.16 * (s_ if k > 0 else -s_)), "fist", out=1.5) for k in (-1, 1)]; g.mouth("grin"); g.face((0.08, 0.09), 0.5, (0, 0), 0, 0); g.head(nod=11 * q, tilt=10 * s_)
        for i, o in enumerate(lf):
            u = (t * 2.1 + i * 0.2) % 1; o.location = (0.15 * math.sin(i * 2.1) + 0.4 * u * math.sin(i), 0.1 + 3.0 * u, 1.95 + 0.6 * u); o.rotation_euler = (9 * u, 5 * u, 0)
        cam((0.20, -3.9 + 0.3 * math.sin(t * 2), 1.45), (0.0, 0, 1.22), 30)
    return anim


def passing():
    """from the pavement: one second of him"""
    yard(house=True, fence=True, drive=False); box((0, 0.2, 0.0), (60, 3.0, 0.03), "#6A707C"); o = gran((1.0, 2.5, 0), -16); g2 = empty((0, -0.08, 0.02), o.arms[1]["hd"]); rbox((0, 0, 0), (0.22, 0.16, 0.20), "#3FA7F0", g2, bevel=0.03); aim(rod(0.03, "#3FA7F0", g2), (0.08, 0, 0), (0.30, -0.05, 0.12)); r, g, cs = in_cart(); ln = [rbox((0, 0, 0), (1.6, 0.02, 0.025), "#FFFFFF", r, bevel=0.002, emit=0.6) for _ in range(6)]
    def anim(t, d):
        x = -4.6 + 9.6 * t / d; r.location = (x, 0.1, 0.03 * abs(math.sin(t * 30))); r.rotation_euler = (0, 0, R(90)); [setattr(l, "location", (0.55 * (-1) ** i, 1.9 + 0.2 * (i % 3), 0.5 + 0.22 * i)) for i, l in enumerate(ln)]; [setattr(l, "rotation_euler", (0, 0, R(90))) for l in ln]; [g.hand(k, (0.52 * k, -0.10, 1.00), "open", out=1.2) for k in (-1, 1)]; g.mouth("scream"); g.face((0.10, 0.06), 0.1, (0, 0)); g.head(turn=-30); o.hand(1, (0.42, -0.34, 0.42), "fist"); o.hand(-1, (-0.38, -0.1, 0.0)); o.mouth("grin"); o.face((0.06, 0.04), 0.36, (max(-1, min(1, x / 2.4)), 0), 0, 0); o.head(turn=max(-50, min(50, 22 * x)), nod=4); cam((0.1, -4.6, 1.75), (0.1, 1.0, 1.32), 32)
    return anim


def flight():
    """over the ramp"""
    world("#7CC8F2", 0.95); sun((50, 0, 25), 3.0, "#FFF1D6", 4); fill((0.8, -5.0, 2.0), (0, 0, 1.4), 120, 2.0); cs_ = [cloud(x, y, z) for x, y, z in ((-2.4, 7, 2.6), (2.8, 8, 0.4), (0.4, 9, 4.6), (5.5, 8, 3.2), (-5.0, 9, 0.2))]; [setattr(c, "scale", (1.5,) * 3) for c in cs_]; r, g, sp = in_cart(); b = empty((-0.95, -0.25, 1.62)); ball((0, 0, 0), 0.15, "#FFFFFF", b, scale=(1.45, 0.8, 0.85)); ball((0.20, -0.02, 0.09), 0.10, "#FFFFFF", b); aim(rod(0.035, "#FFA51F", b, r2=0.006), (0.28, -0.02, 0.08), (0.44, -0.02, 0.05)); e = ball((0.23, -0.10, 0.12), 0.030, "#15151A", b); w_ = [empty((0, 0.10 * q, 0.06), b) for q in (-1, 1)]; [ball((-0.03, 0.16 * q, 0.02), 0.17, "#C9D2DC", w, scale=(0.75, 1.1, 0.18)) for q, w in zip((-1, 1), w_)]
    def anim(t, d):
        u = t / d; [setattr(c.location, "x", x - 2.6 * u) for c, x in zip(cs_, (-2.4, 2.8, 0.4, 5.5, -5.0))]; r.location = (0.28, 0, 0.35 + 0.55 * math.sin(math.pi * (0.15 + 0.75 * u))); r.rotation_euler = (0, R(-20 + 50 * u), R(62)); thump(sp, t, 0.6); [g.hand(k, (0.60 * k, 0.02, 1.10 + 0.05 * math.sin(t * 5 + k)), "open", out=1.0) for k in (-1, 1)]; g.mouth("grin" if u < 0.66 else "flat"); g.face((0.09, 0.09) if u < 0.66 else (0.14, 0.05), 0.3 if u < 0.66 else 0.0, (0, 0.2) if u < 0.66 else (0, -0.9), 0, 0); g.head(turn=-34, nod=-8 if u < 0.66 else 12); b.location.z = 1.62 + 0.10 * math.sin(t * 4); [setattr(w, "rotation_euler", (R(45 * q * math.sin(t * 17)), 0, 0)) for q, w in zip((-1, 1), w_)]; cam((0.0, -5.0 + 0.3 * u, 1.75), (0.0, 0, 1.55), 36)
    return anim


SLAM = 0.60                                                                    # share of `lands`: he is in


def lands():
    """from above, straight through the back doors"""
    yard(house=True, fence=True); a, ds, ls = ambulance((0.35, 1.3, 0)); r, g, cs = in_cart(); m = Guy((-1.05, 0.9, 0), 30, skin="#8E5B3C", shirt="#2F6FA8", pants="#22356B", hat=None, vest=None, hair="#1C1410", mustache=False, mouth="grin"); ball((0, 0.07, 0.445), 0.348, "#1C1410", m.neck, scale=(1.02, 1, 1)); cu = cyl((0, -0.10, 0.03), 0.07, 0.17, "#FFFFFF", m.arms[1]["hd"], verts=20); pf = [ball((0, 0, 0), 0.24, "#E6EAEE", seg=14, emit=0.15, rough=1.0) for _ in range(9)]
    def anim(t, d):
        k = d * SLAM; u = min(1, t / k); p = Vector((-3.2, -2.2, 5.2)).lerp(Vector((0.35, 2.0, 1.05)), u); p.z += 1.5 * math.sin(math.pi * u) * 0.5; r.location = p; s = 0.95 if u < 1 else 0.001; r.scale = (s,) * 3; r.rotation_euler = (R(-70 * u), R(40 * math.sin(7 * u)), R(200 - 20 * u)); q = t - k; z = ease((q - 0.10) / 0.16); [setattr(o, "rotation_euler", (0, 0, R(-118 * s_ * (1 - z)))) for s_, o in ds]; w = max(0.0, q - 0.50); a.location = (0.35, 1.3 + 9.0 * w * w, 0.07 * math.sin(q * 34) * math.exp(-max(0, q) * 6) * (q > 0)); [show(l, int(t * 7 + i) % 2 == 0) for i, l in enumerate(ls)]
        [g.hand(v, (0.52 * v, -0.1, 0.98), "open", out=1.2) for v in (-1, 1)]; g.mouth("scream"); g.face((0.13, 0.03), 0, (0, 0)); m.hand(1, (0.34, -0.40, 0.42), "fist"); m.hand(-1, (-0.36, -0.1, 0)); m.mouth("flat" if q > 0 else "grin"); m.face((0.12 if q > 0 else 0.04, 0.05), 0.02 if q > 0 else 0.4, (0.7, 0.4 * (q < 0)), 0, 0); m.head(turn=26 if q > -0.25 else 0)
        for i, o in enumerate(pf):
            v = (q - 0.02) / 0.6; on = 0 < v < 1; show(o, on); o.location = (0.35 + (0.5 + 1.1 * max(0, v)) * math.cos(i * 0.7), 1.0 - 0.3 * v, 0.7 + 0.9 * math.sin(i * 0.7) * 0.8 + 0.5 * v); o.scale = (max(0.01, 1 - v),) * 3
        cam((0.05, -5.2, 1.9), (0.05, 0.6, 1.62), 32)
    return anim


# ------------------------------------------------------------------ 5: after
def bedset():
    world("#CFEDE8", 0.62); fill((1.4, -3.8, 3.0), (0, 0, 1.3), 90, 1.8); lamp((-1.6, -1.2, 3.2), 50, "#FFFFFF", 0.8); box((0, 2.4, 2), (14, 0.2, 7), "#F4DFB4"); box((0, 0, -0.05), (14, 14, 0.1), MINT); box((0, 2.28, 1.5), (14, 0.04, 0.10), "#E08F5A"); rbox((0, 0.75, 0.62), (1.5, 2.3, 0.30), "#FFFFFF", bevel=0.09); rbox((0, 1.92, 1.05), (1.6, 0.10, 1.4), "#9AA6B2", bevel=0.04); rbox((0, 1.35, 1.0), (1.2, 0.5, 0.75), "#F4F7FA", rot=(R(-28), 0, 0), bevel=0.14); rbox((0, -0.05, 0.84), (1.42, 1.1, 0.22), "#8FD0F0", bevel=0.10)


def mummy():
    """the friend in plaster, one leg up"""
    g = star((0, 0.95, 0.12), 0, legs=False, shades=False, word=None, shirt="#F4F1EA", bandage=True); P_ = "#FBFAF6"; L_ = empty((0.24, 0.35, 1.02)); aim(rod(0.16, P_, L_, r2=0.15), (0, 0.25, 0), (0.10, -0.75, 0.52)); ball((0.10, -0.75, 0.52), 0.165, P_, L_); aim(rod(0.15, P_, L_), (0.10, -0.75, 0.52), (0.10, -0.80, 0.78)); [ball((0.03 + 0.04 * k, -0.90, 0.84), 0.030, PAL["skin"], L_) for k in range(4)]; aim(rod(0.012, "#59616E"), (0.34, -0.38, 1.60), (0.34, -0.38, 3.4)); torus((0.30, -0.12, 1.42), 0.18, 0.03, "#2F6FE0", rot=(R(64), 0, 0), major=24, minor=8); text("LOL", (0.305, -0.155, 1.47), 0.13, "#2F6FE0", None, rot=(R(62), 0, 0), extrude=0.002)
    for q in (-1, 1):
        aim(rod(0.105, P_, g.arms[q]["hd"]), (0, 0, -0.20), (0, 0, -0.03))
    return g


def cast():
    bedset(); g = mummy()
    def anim(t, d):
        [g.hand(q, (0.62 * q, -0.20, 0.44 + 0.02 * math.sin(t * 3)), "open", out=1.2) for q in (-1, 1)]; g.talk(t, 0.10, d - 0.25); g.face((0.10, 0.02), 0.20, (-0.5, 0), 0.5, blink(t, 1.5)); g.head(tilt=7, turn=-7); cam((0.05, -3.4 + 0.3 * t / d, 2.25), (0.05, 0.5, 1.50), 37)
    return anim


def selfie():
    ward(); y = KID_(); p = empty((0, -0.10, 0.20), y.arms[1]["hd"]); rbox((0, 0, 0), (0.44, 0.04, 0.80), "#16161B", p, bevel=0.03); box((0, -0.024, 0), (0.39, 0.006, 0.73), "#BFE6F2", p, emit=0.5); head_icon(p, (0, -0.045, 0.0), 0.62, KID["skin"], KID["hair"], True, False); ball((-0.13, -0.05, 0.31), 0.022, "#FF2A2A", p, emit=4.0)
    def anim(t, d):
        u = snap((t - 0.05) / 0.25); y.hand(1, Vector((0.42, -0.2, 0.1)).lerp(Vector((0.40, -0.44, 0.52)), u), "fist", out=1.3); p.rotation_euler = (0, R(4 * math.sin(t * 5)), R(160 * (1 - u))); y.hand(-1, (-0.38, -0.12, 0)); y.talk(t, 0.15, d - 0.35); y.face((0.08, 0.01), 0.26, (0.3, 0), 0, blink(t, 1.9)); y.head(tilt=-5); cam((0.12, -3.2 + 0.2 * t / d, 1.80), (0.12, 0, 1.55), 39)
    return anim


def viral():
    """you, four minutes long, from below"""
    world("#FFE3EC", 0.55); fill((0.8, -4.0, 1.4), (0, 0, 1.6), 110, 1.8); box((0, 4, 1), (20, 0.1, 20), "#FF7FBC"); r = bigphone((0, 0.9, 1.45)); show(r, True); box((0, 0.80, 1.45), (1.34, 0.02, 2.46), "#9AD6F2"); y = Guy((0, 0.30, -0.42), 0, **{**KIDG, "pack": None}); y.root.scale = (1.75,) * 3; y.root.location = (0, 0.45, -1.78); [y.hand(q, (0.16 * q, 0.1, 0.1)) for q in (-1, 1)]; n = empty((0, -0.75, 0.52)); rbox((0, 0.02, 0), (1.18, 0.03, 0.34), "#1B1F27", n, bevel=0.02); text("4.0M views", (0, -0.02, 0), 0.22, "#FFE14D", n, extrude=0.006, emit=0.8); hs = []
    for k in range(12):
        e = empty((0, 0, 0)); heart(e, 0.0, 0.14, ("#FF2F5F", "#FFFFFF", "#FFE14D")[k % 3]); hs.append(e)
    def anim(t, d):
        y.mouth("flat"); y.face((0.02, 0.02), 0.38, (0.5 * math.sin(t * 2.2), -0.5), 0.2, blink(t, 1.1)); y.head(nod=-13, tilt=5 * math.sin(t * 2)); u = snap((t - d * 0.45) / 0.2); n.scale = (max(0.01, u * (1 + 0.05 * math.sin(t * 13))),) * 3
        for k, e in enumerate(hs):
            v = (t * 0.9 + k / 12) % 1; e.location = ((0.62 + 0.18 * math.sin(k * 2.4)) * (-1) ** k + 0.06 * math.sin(t * 6 + k), -0.62, 0.3 + 2.6 * v); e.scale = (0.6 + 0.9 * math.sin(math.pi * v),) * 3
        cam((0, -4.0 + 0.3 * t / d, 1.25), (0, 0, 1.40), 38)
    return anim


def million():
    bedset(); g = mummy()
    def anim(t, d):
        u = snap((t - d * 0.38) / 0.2); g.hand(1, Vector((0.62, -0.20, 0.44)).lerp(Vector((0.50, -0.22, 1.02)), u), "fist", out=1.2); g.hand(-1, (-0.62, -0.20, 0.44), "open", out=1.2); g.talk(t, 0.05, d - 0.25, "grin", "scream"); g.face((0.04, 0.09), 0.14, (-0.2, 0.1), 0, 0); g.head(tilt=-5 + 3 * math.sin(t * 9)); z = ease(t / d); cam((0.05, -3.3 + 0.7 * z, 2.20), (0.0, 0.5, 1.52 + 0.08 * z), 37)
    return anim


def dollars():
    ward(); y = KID_(); w = empty((0, -0.10, 0.10), y.arms[1]["hd"]); rbox((0, 0, 0), (0.34, 0.05, 0.24), "#7A4A26", w, bevel=0.03); b = [rbox((0.02 - 0.05 * k, 0.01 * k, 0.17 + 0.03 * k), (0.26, 0.008, 0.15), "#8FCB7A", w, rot=(0, R(8 - 9 * k), 0), bevel=0.002) for k in range(2)]; m = empty((0, 0, 0)); ball((0, 0, 0), 0.022, "#8A7A60", m, scale=(0.7, 0.7, 2)); wg = [ball((0.045 * q, 0, 0.01), 0.055, "#C9B48A", m, scale=(1, 0.2, 0.8)) for q in (-1, 1)]
    def anim(t, d):
        y.hand(1, (0.34, -0.44, 0.34), "fist", out=1.2); y.hand(-1, (-0.38, -0.12, 0)); k = d - 0.85; y.talk(t, 0.05, k); y.face((0.03, 0.02), 0.40, (0.4, 0) if t < k else (0.5, 0.2), 0, blink(t, 1.9)); y.head(tilt=-3); u = max(0.0, t - 0.3); m.location = (0.36 + 0.14 * math.sin(u * 4), -0.50, 1.45 + 0.34 * u + 0.04 * math.sin(u * 15)); [setattr(o, "rotation_euler", (0, R(50 * q * math.sin(t * 40)), 0)) for q, o in zip((-1, 1), wg)]; show(m, u > 0); cam((0.10, -3.2 + 0.25 * t / d, 1.78), (0.10, 0, 1.55), 39)
    return anim


TAGS = [("STUNT 1", "standoff", "standoff"), ("STUNT 2", "ride_it", "ride_it"), ("STUNT 3", "cartshot", "hillshot")]


CAPY = {"views": 265, "viral": 1180}                                           # where the words go when they would cover the joke


def touch(f, t, sh, end):
    import cv2, numpy as np
    s = 2.5 if sh["ride"][0] <= t < sh["ride"][1] else 0.0; L_ = sh["lands"]
    for q, amp in ((t - sh["kick"][0] - HIT, 22.0), (t - L_[0] - SLAM * (L_[1] - L_[0]), 20.0)):
        if 0 <= q < 0.28:
            s = max(s, amp * (1 - q / 0.28))
    if s:
        f = cv2.warpAffine(f, np.float32([[1.03, 0, -16 + s * math.sin(t * 71)], [0, 1.03, -28 + s * math.cos(t * 59)]]), (1080, 1920), borderMode=cv2.BORDER_REFLECT)
    return f


BLUR = {"passing", "chase"}
REST = {3: (0.0, 0.35), 4: (0.0, 0.25), 6: (0.0, 0.25), 7: (0.0, 0.15), 8: (0.0, 0.40), 10: (0.0, 0.15), 11: (0.0, 0.30), 13: (0.55, 0.20), 14: (0.0, 0.25), 15: (0.0, 0.35), 19: (0.0, 0.55), 23: (0.0, 0.55), 25: (0.0, 0.75), 26: (0.45, 0.25), 27: (0.0, 0.45), 28: (0.0, 0.25), 29: (0.0, 0.25), 30: (0.0, 0.85)}
SHOTS = [("one", 0, 1, one), ("views", 1, 0.45, views), ("famous", 1, 0.55, famous), ("quit_", 2, 1, quit_), ("nine", 3, 1, nine), ("fan", 4, 1, fan), ("getup", 5, 1, getup), ("welcome", 6, 1, welcome), ("bowl", 7, 1, bowl_(False)), ("helmet", 8, 1, bowl_(True)),
         ("standoff", 9, 1, standoff), ("soccer", 10, 1, soccer), ("worst", 11, 1, worst), ("kick", 12, 1, kick), ("squeak", 13, 1, squeak), ("again", 14, 1, again), ("love", 15, 1, love), ("over", 16, 1, over), ("ride_it", 17, 1, ride_it), ("overthere", 18, 1, overthere), ("sitting", 19, 1, sitting), ("chase", 20, 1, chase),
         ("cartshot", 21, 0.42, cartshot), ("rampshot", 21, 0.20, rampshot), ("hillshot", 21, 0.38, hillshot), ("brakes", 22, 1, brakes), ("theme", 23, 1, theme), ("push", 24, 0.24, push), ("ride", 24, 0.38, ride), ("passing", 24, 0.10, passing), ("flight", 24, 0.28, flight), ("lands", 25, 1, lands), ("cast", 26, 1, cast), ("selfie", 27, 1, selfie), ("viral", 28, 1, viral), ("million", 29, 1, million), ("dollars", 30, 1, dollars)]
