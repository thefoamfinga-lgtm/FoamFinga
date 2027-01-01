"""Your best friend is an influencer, 2: he copies the guy who gives away millions. He has nine dollars. Nobody real, no logo of anybody.
The song is the radio of the grand prize: it starts when the radio goes on, and it goes wherever grandma drives."""
from influencer import *
import kit
from dumbass import trolley

kit.DROP = "drift"
GOLD = "#F2B824"


def host(loc=(0, 0, 0), rot=0, **k):
    """the friend as a showman: gold jacket, one arm still in plaster"""
    g = star(loc, rot, shirt=GOLD, word=None, **k); b = g.body; flat([(-0.10, 0.63), (0.10, 0.63), (0.055, 0.16), (-0.055, 0.16)], "#FFFFFF", b, thick=0.03).location = (0, -0.285, 0); [flat([(0.02 * q, 0.16), (0.10 * q, 0.64), (0.19 * q, 0.60), (0.15 * q, 0.44)], "#D99A12", b, thick=0.04).__setattr__("location", (0, -0.300, 0)) for q in (-1, 1)]
    for q in (-1, 1):
        flat([(0, 0), (0.10 * q, 0.055), (0.10 * q, -0.055)], PINK, b, thick=0.05).location = (0, -0.315, 0.625)
    cyl((0, 0, -0.15), 0.108, 0.24, "#FBFAF6", g.arms[-1]["hd"], verts=24); return g


def bill(parent=None, col="#8FCB7A", word="10% OFF"):
    e = empty((0, 0, 0), parent); rbox((0, 0, 0), (0.44, 0.010, 0.22), col, e, bevel=0.002); text(word, (0, -0.010, 0), 0.085, "#1F5A2A", e, extrude=0.001); return e


def burst(c1="#2F8FF0", c2="#56AEFF", y=3.0, n=18):
    """a loud thumbnail background"""
    world("#DCEBFF", 0.62); fill((1.2, -4.4, 3.0), (0, 0, 1.4), 120, 2.0); box((0, y + 0.2, 1.5), (30, 0.1, 30), c1)
    for k in range(n):
        a = 2 * math.pi * k / n; flat([(0, 1.6), (18 * math.cos(a - 0.085), 1.6 + 18 * math.sin(a - 0.085)), (18 * math.cos(a + 0.085), 1.6 + 18 * math.sin(a + 0.085))], c2, None, thick=0.01).location = (0, y, 0)


# ------------------------------------------------------------------ 0: money
def pose_():
    burst(); g = host(); a = empty((0.50, -0.35, 2.28), rot=(0, R(35), 0)); flat([(-0.07, 0.42), (0.07, 0.42), (0.07, 0.10), (0.18, 0.10), (0, -0.14), (-0.18, 0.10), (-0.07, 0.10)], "#FF2A2A", a, thick=0.05)
    def anim(t, d):
        k = int(t * 2.6) % 3; P = (((0.36, -0.38, 0.86), (-0.36, -0.38, 0.86)), ((0.56, -0.2, 1.02), (-0.56, -0.2, 1.02)), ((0.50, -0.34, 0.72), (-0.34, -0.10, 0.04)))[k]; g.hand(1, P[0], "open", rot=(0, 20, 0), out=1.5); g.hand(-1, P[1], "open" if k < 2 else "fist", rot=(0, -20, 0), out=1.5); g.mouth("scream"); g.face((0.15, 0.10), 0.0, (0, 0), 0, 0); g.head(tilt=(-8, 0, 9)[k], nod=-3); a.location = (0.50, -0.35, 2.36 + 0.06 * math.sin(t * 14)); q = (t * 2.6) % 1; cam((0, -3.5 + 0.12 * math.exp(-q * 8), 1.75), (0, 0, 1.60), 37)
    return anim


def rain_():
    burst("#35B45A", "#4DCB72"); g = host(); bs = [(bill(None, ("#8FCB7A", "#B7E08F")[k % 2]), random.Random(k)) for k in range(34)]; dat = [(r.uniform(-1.5, 1.5), r.uniform(-1.3, 1.6), r.random(), r.uniform(0.6, 1.1)) for _, r in bs]
    def anim(t, d):
        for (e, _), (x, y, p, v) in zip(bs, dat):
            e.location = (x + 0.14 * math.sin(t * 4 + p * 9), y if abs(x) > 0.45 or y > 0 else y - 0.2, 3.5 - ((p * 3.6 + t * v * 1.5) % 3.6)); e.rotation_euler = (1.1 * math.sin(t * 3 + p * 7), 0.9 * math.sin(t * 4 + p * 5), 0.4 * math.sin(t * 2 + p))
        w = math.sin(t * 10); g.hand(1, (0.50, -0.25, 0.92 + 0.14 * w), "open", out=1.4); g.hand(-1, (-0.50, -0.25, 0.92 - 0.14 * w), "open", out=1.4); g.mouth("grin"); g.face((0.07, 0.09), 0.25, (0, 0.2), 0, blink(t, 1.6)); g.head(nod=-6, tilt=6 * w); cam((0, -3.9 + 0.3 * t / d, 1.80), (0, 0, 1.60), 37)
    return anim


def check():
    yard(); g = host((0, 0.15, 0)); c = empty((0, -0.52, 1.02)); rbox((0, 0, 0), (1.66, 0.04, 0.80), "#DDF2DF", c, bevel=0.01); rbox((0, -0.015, 0), (1.56, 0.03, 0.70), "#F6FFF5", c, bevel=0.01); text("PAY TO: SOMEBODY", (-0.04, -0.04, 0.22), 0.115, "#2B5A35", c, extrude=0.001); text("$1,000,000", (0, -0.04, -0.03), 0.30, "#E2352F", c, extrude=0.003); text("not a real check", (0, -0.04, -0.27), 0.070, "#7A8794", c, extrude=0.001)
    def anim(t, d):
        u = snap(t / 0.25); c.location = (0, -0.50, 0.78 + 0.28 * u); c.rotation_euler = (0, R(3 * math.sin(t * 9)), 0); [g.hand(q, (0.50 * q, -0.40, 0.08 + 0.26 * u), "fist", out=1.5) for q in (-1, 1)]; g.talk(t, 0.03, d - 0.2, "grin", "scream"); g.face((0.10, 0.09), 0.04, (0, 0), 0, 0); g.head(nod=-4, tilt=5 * math.sin(t * 9)); cam((0, -3.9 + 0.3 * t / d, 1.70), (0, 0, 1.40), 37)
    return anim


def nine2():
    yard(); y = KID_(); w = empty((0, -0.10, 0.10), y.arms[1]["hd"]); rbox((0, 0, 0), (0.34, 0.05, 0.24), "#7A4A26", w, bevel=0.03); [rbox((0.02 - 0.05 * k, 0.01 * k, 0.17 + 0.03 * k), (0.26, 0.008, 0.15), "#8FCB7A", w, rot=(0, R(8 - 9 * k), 0), bevel=0.002) for k in range(2)]; text("$9", (0, -0.03, 0), 0.15, "#FFE14D", w, extrude=0.002)
    def anim(t, d):
        y.hand(1, (0.36, -0.44, 0.40), "fist", out=1.2); y.hand(-1, (-0.38, -0.12, 0)); y.talk(t, 0.05, d - 0.35); y.face((0.02, 0.02), 0.42, (0.4, 0), 0, blink(t, 1.9)); y.head(tilt=-3); cam((0.06, -3.1 + 0.2 * t / d, 1.78), (0.06, 0, 1.55), 39)
    return anim


def thumbn():
    """what the viewers will see"""
    yard(); g = host((-0.34, 0.1, 0), 8); p = empty((0.48, -0.42, 1.30)); p.scale = (0.84,) * 3; rbox((0, 0, 0), (1.02, 0.05, 0.66), "#16161B", p, bevel=0.03); box((0, -0.03, 0), (0.96, 0.01, 0.60), "#FFD21A", p); head_icon(p, (-0.22, -0.055, 0.00), 0.78); text("$1M", (0.25, -0.05, 0.12), 0.24, "#E2352F", p, extrude=0.004); text("(real)", (0.25, -0.05, -0.15), 0.12, "#1B1F27", p, extrude=0.002)
    def anim(t, d):
        u = snap((t - 0.05) / 0.22); p.location = Vector((0.9, -0.3, 0.7)).lerp(Vector((0.46, -0.45, 1.27)), u); p.rotation_euler = (0, R(-5 + 3 * math.sin(t * 5)), R(-6)); g.hand(1, (0.40, -0.44, 0.22 * u + 0.05), "fist", out=1.0); g.hand(-1, (-0.40, -0.1, 0.02), out=1.5); g.talk(t, 0.05, d - 0.25, "flat", "scream"); g.face((0.03, 0.10), 0.42, (0.3, 0), 0, blink(t, 1.8)); g.head(turn=8, tilt=-5); cam((0.14, -3.9 + 0.2 * t / d, 1.78), (0.14, 0, 1.52), 37)
    return anim


# ------------------------------------------------------------------ 1: the circle
def circle(r=1.15, loc=(0.35, 0.9, 0.03)):
    o = torus(loc, r, 0.055, "#FFFFFF", None, major=64, minor=8); o.scale = (1, 1, 0.25); return o


def crowd_():
    b = Guy((-0.30, 0.85, 0), 10, **{**BOSS, "hat": None}); ball((0, 0.06, 0.42), 0.335, "#4A4A4F", b.neck, scale=(1.02, 0.98, 0.9)); c = Guy((1.05, 0.95, 0), -14, **COP); w = Guy((0.75, 1.65, 0), -6, **{**WORKER, "mouth": "flat", "lid": 0.25, "brow": (0.03, 0.05)}); o = gran((0.38, 0.55, 0), 0); return [b, c, w, o]


def circ():
    yard(); circle(); P = crowd_(); g = host((-0.95, -0.35, 0), 30); m = empty((0, -0.10, 0.10), g.arms[1]["hd"], rot=(R(-70), 0, R(30))); L.cone((0, 0, 0.12), 0.05, 0.17, 0.34, "#E2352F", m, verts=24); cyl((0, 0, 0.30), 0.175, 0.03, "#FFFFFF", m, verts=24)
    def anim(t, d):
        g.hand(1, (0.20, -0.46, 0.84), "fist", out=1.5); g.hand(-1, (-0.46, -0.2, 0.90 + 0.08 * math.sin(t * 12)), "fist", out=1.5); g.talk(t, 0, d, "scream", "scream"); g.face((0.10, 0.09), 0.05, (0.3, 0), 0, 0); g.head(turn=8, tilt=4 * math.sin(t * 9))
        for k, p in enumerate(P):
            p.mouth("flat" if k < 3 else "grin"); p.face((0.0, 0.03) if k < 3 else (0.06, 0.04), 0.40, (-0.5, 0), 0, blink(t + 0.4 * k, 1.9)); p.head(turn=-12); [p.hand(q, (0.40 * q, -0.08, 0.0)) for q in (-1, 1)]
        cam((0.1, -5.4 + 0.4 * t / d, 2.45), (0.1, 0.4, 1.15), 35)
    return anim


what = solo("what", lambda: yard(), lambda: Guy(**{**BOSS, "hat": None}), lambda g, t, d: [g.hand(q, (-0.20 * q, -0.40, 0.34 + 0.05 * q), "fist", out=2.6) for q in (-1, 1)], look=(-0.3, 0), brow=(-0.05, 0.05), lid=0.42, shut="frown", tail=0.35, extra=lambda b: (ball((0, 0.06, 0.42), 0.335, "#4A4A4F", b.neck, scale=(1.02, 0.98, 0.9)), None)[1])
expo = solo("expo", lambda: yard(), host, lambda g, t, d: [g.hand(q, (0.50 * q, -0.34, 0.70 + 0.03 * math.sin(t * 20 + q)), "open", rot=(0, 20 * q + 10 * math.sin(t * 22), 0), out=1.4) for q in (-1, 1)], look=(0.2, 0), brow=(0.10, 0.09), lid=0.14, shut="grin", tail=0.3)


def leave():
    """nobody has ever left a circle so fast"""
    yard(); circle(); P = crowd_(); pf = [ball((0, 0, 0), 0.20, "#EDE6D2", seg=14, emit=0.12, rough=1.0) for _ in range(15)]; g = host((-0.95, -0.35, 0), 30)
    def anim(t, d):
        V = ((-7.5, -1.2, 78), (8.0, -1.0, -78), (7.0, 4.0, -120)); q = max(0.0, t - 0.22); u = min(1.0, q / 0.30)
        for k, p in enumerate(P[:3]):
            s = [(-0.30, 0.85), (1.05, 0.95), (0.75, 1.65)][k]; p.root.location = (s[0] + V[k][0] * u * u, s[1] + V[k][1] * u * u, 0.10 * abs(math.sin(t * 30)) * (u > 0)); p.root.rotation_euler = (R(-12 * (u > 0)), 0, R((10, -14, -6)[k] + V[k][2] * min(1, u * 4))); show(p.root, u < 1); p.mouth("flat"); p.face((0.02, 0.03), 0.35, (0, 0))
        for i, o in enumerate(pf):
            s = [(-0.30, 0.85), (1.05, 0.95), (0.75, 1.65)][i % 3]; v = (q - 0.05) / 0.8; on = 0 < v < 1; show(o, on); o.location = (s[0] + (0.10 + 0.35 * v) * math.cos(i * 1.3), s[1] - 0.2, 0.2 + 0.13 * (i // 3) + 0.35 * v); o.scale = (max(0.01, math.sin(math.pi * min(1, max(0, v)) ** 0.6)),) * 3
        o = P[3]; o.mouth("grin"); o.face((0.07, 0.04), 0.34, (0.8 * math.sin(t * 6) * (t > 0.5), 0), 0, blink(t, 1.3)); o.head(turn=10 * math.sin(t * 6) * (t > 0.5)); g.mouth("grin" if t < 0.35 else "flat"); g.face((0.12, 0.03) if t > 0.35 else (0.08, 0.08), 0.1, (0.7, 0), 0, 0); g.head(turn=10); [g.hand(z, (0.50 * z, -0.30, 0.62), "open", out=1.4) for z in (-1, 1)]; cam((0.1, -5.3, 2.35), (0.1, 0.4, 1.15), 35)
    return anim


def chair(parent, loc=(0, 0, 0)):
    r = empty(loc, parent); [aim(rod(0.022, "#C9CED6", r), a, b) for a, b in (((-0.34, -0.28, 0), (-0.34, 0.24, 0.55)), ((0.34, -0.28, 0), (0.34, 0.24, 0.55)), ((-0.34, 0.30, 0), (-0.34, -0.26, 0.55)), ((0.34, 0.30, 0), (0.34, -0.26, 0.55)), ((-0.34, 0.16, 0.45), (-0.34, 0.42, 1.25)), ((0.34, 0.16, 0.45), (0.34, 0.42, 1.25)))]; [box((-0.28 + 0.14 * k, 0.0, 0.50), (0.12, 0.55, 0.02), ("#FFFFFF", "#3FA7F0")[k % 2], r) for k in range(5)]; [box((-0.28 + 0.14 * k, 0.32, 0.88), (0.12, 0.02, 0.66), ("#FFFFFF", "#3FA7F0")[k % 2], r, rot=(R(-18), 0, 0)) for k in range(5)]; return r


def knitter(loc=(0.35, 0.9, 0), cool=False):
    """grandma in her garden chair, in the circle, knitting"""
    r = empty(loc); chair(r); o = gran((0, 0.02, -0.16), 0); [show(c, False) for c in o.root.children if c.type == "MESH"]; o.root.parent = r
    for q in (-1, 1):
        aim(rod(0.115, GRAN["pants"], o.root), (0.13 * q, 0, 0.88), (0.17 * q, -0.45, 0.82)); ball((0.17 * q, -0.45, 0.82), 0.115, GRAN["pants"], o.root); aim(rod(0.10, GRAN["pants"], o.root), (0.17 * q, -0.45, 0.82), (0.18 * q, -0.50, 0.28)); rbox((0.18 * q, -0.56, 0.25), (0.20, 0.36, 0.15), GRAN["boots"], o.root, bevel=0.06)
    k = empty((0, -0.50, 0.28), o.body); [rbox((0.0, -0.01, -0.06 - 0.075 * i), (0.34, 0.045, 0.07), ("#FF5FA8", "#FFE14D")[i % 2], k, bevel=0.02) for i in range(5)]; nd = [rod(0.011, "#C9A26B", k) for _ in range(2)]
    if cool:
        [ball((0.118 * q, -0.345, 0.420), 0.125, "#15151A", o.neck, scale=(1.05, 0.35, 0.85), rough=0.06) for q in (-1, 1)]; aim(rod(0.02, "#15151A", o.neck), (-0.05, -0.37, 0.45), (0.05, -0.37, 0.45))
    def knit(t):
        w = math.sin(t * 15); [o.hand(q, (0.19 * q, -0.44, 0.28 + 0.03 * w * q), "fist", out=1.9) for q in (-1, 1)]; [aim(nd[i], (0.17 * q, 0.02, 0.0 + 0.03 * w * q), (-0.14 * q, -0.06, 0.20 - 0.03 * w * q)) for i, q in enumerate((-1, 1))]
    return o, knit


def grandma():
    yard(); circle(); o, knit = knitter()
    def anim(t, d):
        z = ease((t - 0.1) / (d * 0.7)); knit(t); o.mouth("grin"); o.face((0.06, 0.04), 0.38, (0, -0.5 if t < d * 0.6 else 0), 0, blink(t, 1.8)); o.head(nod=6, tilt=3 * math.sin(t * 3)); cam(Vector((0.30, -4.9, 2.3)).lerp(Vector((0.35, -3.0, 1.75)), z), Vector((0.30, 0.5, 1.0)).lerp(Vector((0.35, 0.5, 1.18)), z), 36)
    return anim


def driveway():
    yard(); circle(); o, knit = knitter()
    def anim(t, d):
        knit(t * 0.6); o.talk(t, 0.05, d - 0.3, "grin", "scream"); o.face((0.08, 0.03), 0.34, (-0.5, 0.1), 0, blink(t, 1.9)); o.head(turn=-10, tilt=7); cam((0.30, -2.5 + 0.15 * t / d, 1.65), (0.33, 0.5, 1.28), 38)
    return anim


def notgiving():
    yard(); circle(1.0, (0.75, 2.4, 0.03)); o, knit = knitter((0.75, 2.4, 0)); g = host((-0.35, -0.1, 0), 4); m = empty((0, -0.10, 0.10), g.arms[1]["hd"]); aim(rod(0.035, "#22262E", m), (0, 0, -0.08), (0, 0, 0.12)); ball((0, 0, 0.17), 0.065, "#8A919C", m)
    def anim(t, d):
        knit(t); o.mouth("grin"); o.face((0.06, 0.04), 0.38, (-0.3, 0), 0, blink(t, 1.7)); g.hand(1, (0.17, -0.47, 0.64), "fist", out=1.7); g.hand(-1, (-0.46, -0.30, 0.66 + 0.04 * math.sin(t * 11)), "open", out=1.4); g.talk(t, 0.05, d - 0.2, "flat", "scream"); g.face((0.14, 0.06), 0.0, (0.0, 0) if t > d * 0.35 else (0.8, 0), 0, 0); g.head(turn=20 if t < d * 0.35 else 0, nod=3); cam((0.02, -3.5 + 0.2 * t / d, 1.82), (0.02, 0, 1.56), 38)
    return anim


# ------------------------------------------------------------------ 2: the store
COLS = ("#E2352F", "#2F6FE0", "#F5C518", "#3CC65A", "#FF7FBC", "#FF8A1F", "#8E5BD0")


def shop():
    world("#EAF2F8", 0.62); fill((1.3, -4.0, 3.2), (0, 0, 1.3), 110, 1.8); lamp((-1.5, 0, 3.6), 60, "#FFFFFF", 0.9); box((0, 3.0, 2), (16, 0.2, 6), "#DCE8F0"); box((0, 0, -0.05), (16, 16, 0.1), "#C9D3DC"); rn = random.Random(7)
    for z in (0.55, 1.15, 1.75, 2.35):
        rbox((0, 2.65, z), (9, 0.55, 0.07), "#FFFFFF", bevel=0.01)
        for k in range(26):
            x = -4.3 + 0.34 * k; h = rn.uniform(0.26, 0.44); c = rn.choice(COLS)
            if rn.random() < 0.3:
                cyl((x, 2.55, z + 0.04 + h / 2), 0.11, h, c, verts=18)
            else:
                rbox((x, 2.55, z + 0.04 + h / 2), (0.25, 0.22, h), c, bevel=0.02)
    rbox((0, 2.55, 3.15), (4.2, 0.10, 0.62), "#E2352F", bevel=0.05); text("DOLLAR STORE", (0, 2.48, 3.14), 0.44, "#FFFFFF", extrude=0.01, emit=0.4)


def buys():
    shop(); r = trolley(); rn = random.Random(3); g = host((0.0, 1.05, 0), 0); r.location = (0, -0.05, 0)
    for k in range(40):
        a = rn.uniform(-0.34, 0.34), rn.uniform(-0.55, 0.45); z = 0.62 + 0.14 * (k // 9) + rn.uniform(0, 0.05); c = rn.choice(COLS); rbox((a[0] * (1 - 0.10 * (k // 9)), a[1] * (1 - 0.12 * (k // 9)), z), (0.22, 0.20, 0.24), c, r, rot=(rn.uniform(-0.5, 0.5), rn.uniform(-0.5, 0.5), rn.uniform(0, 3)), bevel=0.03)
    bears = ball((0.1, -0.2, 1.36), 0.17, "#C98A55", r); ball((0.1, -0.24, 1.60), 0.13, "#C98A55", r); [ball((0.1 + 0.09 * q, -0.22, 1.71), 0.045, "#C98A55", r) for q in (-1, 1)]; [ball((0.1 + 0.045 * q, -0.36, 1.63), 0.018, "#15151A", r) for q in (-1, 1)]
    def anim(t, d):
        w = math.sin(t * 9); y = 2.0 - 2.3 * ease(t / d); r.location = (0.05 * w, y - 1.1, 0.01 * abs(w)); g.root.location = (0.05 * w, y, 0.03 * abs(w)); r.rotation_euler = (0, 0, R(3 * w)); [g.hand(q, (0.34 * q, -0.40, 0.30), "fist", out=1.4) for q in (-1, 1)]; g.mouth("grin"); g.face((0.04, 0.09), 0.3, (0, 0), 0, blink(t, 1.5)); g.head(nod=-5, tilt=5 * w); cam((0.15, -4.9, 2.05), (0.05, 0, 1.25), 35)
    return anim


def counter(front=True):
    rbox((0, -0.55, 0.50), (2.6, 0.75, 1.0), "#2F6FE0", bevel=0.05); rbox((0, -0.55, 1.03), (2.7, 0.85, 0.08), "#F4F7FA", bevel=0.02); t = empty((0.55, -0.60, 1.07)); rbox((0, 0.02, 0.10), (0.24, 0.30, 0.16), "#22262E", t, rot=(R(28), 0, 0), bevel=0.03); return t


def allofit():
    shop(); counter(); g = host((0, 0.15, 0)); rn = random.Random(5); [rbox((-0.95 + 0.27 * k, -0.55, 1.07 + 0.11), (0.21, 0.20, 0.22), rn.choice(COLS), bevel=0.03) for k in range(3)]
    def anim(t, d):
        u = snap((t - d * 0.35) / 0.14); g.hand(1, Vector((0.48, -0.30, 1.02)).lerp(Vector((0.36, -0.52, 0.30)), u), "open", out=1.4); g.hand(-1, Vector((-0.48, -0.30, 1.02)).lerp(Vector((-0.30, -0.50, 0.30)), u), "fist", out=1.4); g.talk(t, 0.05, d - 0.25, "grin", "scream"); g.face((0.0, 0.10), 0.25, (0, 0), 0, 0); g.head(nod=-4 + 8 * u, tilt=4); cam((0, -3.9 + 0.3 * t / d, 1.85), (0, 0, 1.52), 38)
    return anim


CLERK = {**HR, "shirt": "#E2352F"}


def clerk(shock):
    def build():
        shop(); counter(); h = Guy((0, 0.15, 0), 0, **CLERK); hairdo(h, HR["hair"]); p = empty((0, -0.10, 0.10), h.arms[1]["hd"]); rbox((0, 0, 0), (0.20, 0.07, 0.34), "#22262E", p, bevel=0.03); box((0, -0.04, 0.08), (0.15, 0.01, 0.12), "#FF3B2F", p, emit=3.0); text("NO", (0, -0.05, 0.08), 0.09, "#FFFFFF", p, extrude=0.001, emit=1.0); rbox((-0.14, -0.285, 0.46), (0.17, 0.02, 0.09), "#FFFFFF", h.body, bevel=0.008)
        def anim(t, d):
            if shock:
                g = h; z = t > 0.12; g.hand(-1, (-0.37, -0.28, 0.84), "open", rot=(0, 24, 0), out=1.6); g.hand(1, (0.48, -0.38, 0.66 + 0.03 * math.sin(t * 20)), "fist", out=1.3); g.talk(t, 0.0, d - 0.2, "scream", "scream"); g.face((0.15, 0.04), 0.0, (0, 0.1), 0, 0); g.head(tilt=-10 + 4 * math.sin(t * 8), nod=-8); g.root.rotation_euler = (R(-6), 0, 0); cam((0, -3.3 + 0.5 * ease(t / 0.4), 1.85), (0, 0, 1.62), 40)
            else:
                h.hand(1, (0.42, -0.42, 0.42), "fist", out=1.2); h.hand(-1, (-0.36, -0.42, 0.24)); h.talk(t, 0.10, d - 0.35); h.face((0.0, 0.02), 0.46, (0, 0), 0, blink(t, 1.7)); h.head(tilt=3); cam((0, -3.3, 1.85), (0, 0, 1.56), 40)
        return anim
    build.__name__ = "declined2" if shock else "declined"; return build


def act():
    """the director"""
    shop(); g = host(); [ball((0, 0, 0), 0.001, "#FFFFFF")]
    def anim(t, d):
        u = ease((t - d * 0.40) / 0.2); [g.hand(q, Vector((0.48 * q, -0.30, 0.55)).lerp(Vector((0.38 * q, -0.42, 0.84)), u), "open", rot=(0, (30 - 60 * u) * q, 0), out=1.7) for q in (-1, 1)]; g.talk(t, 0.05, d - 0.2, "flat", "scream"); g.face((0.05, 0.10), 0.36, (0, 0), 0, blink(t, 1.6)); g.head(nod=4 * math.sin(t * 8), tilt=-5); cam((0, -3.1, 1.80), (0, 0, 1.60), 40)
    return anim


# ------------------------------------------------------------------ 3: the wild
def tent(loc, s=1.0):
    r = empty(loc); r.scale = (s,) * 3; c, k = "#FF8A1F", "#D96B0B"
    for q in (-1, 1):
        box((0.62 * q, 0, 0.80), (0.05, 2.2, 2.02), c, r, rot=(0, R(-38 * q), 0))
    flat([(-1.22, 0.02), (0, 1.60), (1.22, 0.02)], k, r, thick=0.03).location = (0, 1.05, 0); flat([(-0.42, 0.02), (0, 1.25), (0.42, 0.02)], "#3A2410", r, thick=0.02).location = (0, 1.02, 0); return r


def jungle():
    world("#BFE3C2", 0.5); sun((52, 0, 26), 2.4, "#FFF1D0", 5); fill((1.2, -3.8, 2.4), (0, 0, 1.2), 100, 1.8); box((0, 0, -0.05), (30, 30, 0.1), "#4E8A3E"); rn = random.Random(9)
    for k in range(46):
        x, y = rn.uniform(-3.4, 3.4), rn.uniform(1.6, 3.4); ball((x, y, rn.uniform(0.2, 3.4)), rn.uniform(0.4, 0.75), rn.choice(("#2F7A3A", "#3E9A4A", "#276B33", "#58B04E")), seg=12)
    for q in (-1, 1):
        for k in range(6):
            a = R(25 + 22 * k); flat([(0, 0), (0.10, 0.34), (0, 0.95), (-0.10, 0.34)], rn.choice(("#3E9A4A", "#58B04E")), None, thick=0.02).matrix_basis = Matrix.Translation((1.18 * q, -0.9, 0.1)) @ Matrix.Rotation(R(-60 + 24 * k), 4, "Y")


def castaway(loc=(0, 0, 0), rot=0, **k):
    """a beard made with a marker, a tie round the head"""
    g = host(loc, rot, shades=False, **k); n = g.neck; t = torus((0, 0.01, 0.560), 0.335, 0.036, "#E2352F", n, rot=(R(5), 0, 0), major=36, minor=10); t.scale = (1.0, 0.98, 1.3); rn = random.Random(2)
    for i in range(30):
        a = R(-56 + 112 * (i % 10) / 9); z = 0.03 + 0.055 * (i // 10) - 0.02 * math.cos(a); r_ = 0.252 if i // 10 else 0.222; x, y = r_ * math.sin(a), -0.03 - (r_ - 0.02) * math.cos(a); aim(rod(0.0075, "#15151A", n, verts=8), (x, y, z), (x * 1.05 + rn.uniform(-0.01, 0.01), y * 1.05, z - 0.045))
    return g


def wild():
    jungle(); g = castaway((0, 0.2, 0)); sp = empty((0, 0, 0.0), g.arms[1]["hd"]); aim(rod(0.022, "#8A5A32", sp), (0, -0.06, -0.75), (0, -0.06, 0.65)); aim(rod(0.012, "#DDE3EA", sp), (0, -0.06, 0.62), (0, -0.06, 0.82)); [aim(rod(0.008, "#DDE3EA", sp), (0.05 * q, -0.06, 0.66), (0.05 * q, -0.06, 0.82)) for q in (-1, 1)]; ball((0, -0.06, 0.84), 0.07, "#B5651D", sp, scale=(0.8, 0.8, 1.6), rough=0.3)
    def anim(t, d):
        g.hand(1, (0.50, -0.28, 0.42), "fist", out=1.3); g.hand(-1, (-0.30, -0.30, 0.94), "open", rot=(0, 70, 0), out=1.6); g.mouth("frown"); g.face((0.10, -0.01), 0.18, (0.9 * math.sin(t * 2.6), 0.1), 0, blink(t, 1.8)); g.head(turn=26 * math.sin(t * 2.6)); cam((0.1, -4.2 + 0.5 * t / d, 1.65), (0.05, 0, 1.38), 37)
    return anim


day99 = solo("day99", jungle, castaway, lambda g, t, d: (g.hand(1, (0.40, -0.46, 0.50), "fist", out=1.2), g.hand(-1, (-0.10, -0.42, 0.34), "open", rot=(0, 60, 0), out=1.5)), look=lambda t, d: (0, 0) if t > d * 0.3 else (0.5, 0.4), brow=(0.11, -0.01), lid=0.24, shut="frown", tail=0.35, dist=2.7, extra=lambda g: (handphone(g.arms[1]["hd"]), None)[1])


def eleven():
    """a little further back"""
    yard(); tent((-0.85, 2.3, 0), 0.95); g = castaway((-0.42, 0.2, 0), 12); y = Guy((0.66, 0.0, 0), -20, **KIDG); cu = empty((0, -0.12, 0.04), y.arms[1]["hd"]); cyl((0, 0, 0), 0.085, 0.24, "#FFE14D", cu, verts=20, rough=0.1); aim(rod(0.010, "#E2352F", cu), (0.02, 0, 0), (0.05, 0, 0.26))
    def anim(t, d):
        y.hand(1, (0.30, -0.44, 0.38), "fist", out=1.2); y.hand(-1, (-0.38, -0.1, 0)); y.talk(t, 0.10, d - 0.35); y.face((0.02, 0.01), 0.42, (-0.6, 0), 0, blink(t, 2.0)); y.head(turn=-16); g.hand(1, (0.34, -0.44, 0.40), "fist"); g.hand(-1, (-0.38, -0.1, 0)); g.mouth("frown"); g.face((0.06, 0.0), 0.30, (0.7, 0), 0, blink(t, 1.7)); g.head(turn=18); cam((0.12, -4.4, 1.85), (0.12, 0, 1.45), 37)
    return anim


def pizza():
    yard(); H_ = Guy((-0.05, 0.3, 0), 0, **MOM); hairdo(H_, MOM["hair"], True); b = empty((0, -0.52, 0.14), H_.body); rbox((0, 0, 0), (0.86, 0.80, 0.10), "#F4F1EA", b, bevel=0.02); rbox((0, 0.38, 0.20), (0.86, 0.06, 0.36), "#F4F1EA", b, rot=(R(-12), 0, 0), bevel=0.02); cyl((0, 0, 0.07), 0.36, 0.05, "#F2B64A", b, verts=32); cyl((0, 0, 0.09), 0.31, 0.04, "#FFD86B", b, verts=32); [cyl((0.20 * math.cos(a), 0.20 * math.sin(a), 0.115), 0.055, 0.02, "#D0352B", b, verts=14) for a in (0.3, 1.5, 2.8, 4.0, 5.2)]
    def anim(t, d):
        [H_.hand(q, (0.42 * q, -0.42, 0.08), "fist", out=1.5) for q in (-1, 1)]; H_.talk(t, 0.05, d - 0.25, "grin", "scream"); H_.face((0.09, 0.05), 0.22, (0, 0), 0, blink(t, 1.9)); H_.head(tilt=8, nod=-4); b.rotation_euler = (R(16), 0, 0); cam((0, -3.6 + 0.2 * t / d, 2.05), (0, 0, 1.45), 38)
    return anim


# ------------------------------------------------------------------ 4: the prize
def toycar(loc=(0, 0, 0), rot=0):
    """a pink car for children, 1.9 long, front towards -Y. Returns root, wheels, steering wheel, the radio's knob"""
    r = empty(loc, rot=(0, 0, R(rot))); P_, D_ = "#FF4FA8", "#D42E85"; rbox((0, 0, 0.42), (1.10, 1.90, 0.34), P_, r, bevel=0.14); rbox((0, -0.66, 0.55), (0.98, 0.62, 0.24), P_, r, bevel=0.10); rbox((0, 0.80, 0.62), (1.02, 0.30, 0.34), P_, r, bevel=0.10); rbox((0, 0.10, 0.50), (0.84, 0.86, 0.24), "#3A2A3A", r, bevel=0.05); rbox((0, 0.50, 0.78), (0.72, 0.14, 0.52), "#FFFFFF", r, rot=(R(-10), 0, 0), bevel=0.06); rbox((0, -0.36, 0.80), (0.92, 0.05, 0.28), "#CFEFFB", r, rot=(R(22), 0, 0), bevel=0.02); W_ = []
    [ball((0.34 * q, -0.97, 0.54), 0.105, "#FFF9D8", r, emit=1.2) for q in (-1, 1)]; aim(rod(0.02, D_, r), (-0.20, -0.985, 0.36), (0.20, -0.985, 0.36)); text("VROOM", (0, -0.99, 0.43), 0.13, "#FFFFFF", r, extrude=0.004); [flat([(-0.02, 0.0), (0.07, 0.0), (0.0, 0.14), (0.06, 0.14), (-0.06, 0.32), (-0.02, 0.18), (-0.07, 0.18)], "#FFE14D", empty((0.56 * q, 0.1, 0.32), r, rot=(0, 0, R(90 * q))), thick=0.02) for q in (-1, 1)]
    for x in (-0.55, 0.55):
        for y in (-0.60, 0.62):
            w = empty((x, y, 0.24), r); o = cyl((0, 0, 0), 0.24, 0.17, "#22262E", w, verts=28); o.rotation_euler = (0, R(90), 0); o = cyl((0.05 * (1 if x > 0 else -1), 0, 0), 0.12, 0.12, "#FFE14D", w, verts=20); o.rotation_euler = (0, R(90), 0); W_.append(w)
    s = empty((0, -0.16, 0.86), r, rot=(R(-58), 0, 0)); torus((0, 0, 0), 0.17, 0.028, "#22262E", s, major=32, minor=8); rbox((0, 0, 0), (0.30, 0.05, 0.03), "#22262E", s, bevel=0.01); rd = empty((0.30, -0.27, 0.72), r); rbox((0, 0, 0), (0.28, 0.09, 0.16), "#22262E", rd, bevel=0.02); ball((0.07, 0.05, 0), 0.035, "#FFE14D", rd); return r, W_, s, rd


def driver(car, cool=True):
    """grandma at the wheel"""
    o = gran((0, 0.20, -0.14), 0); [show(c, False) for c in o.root.children if c.type == "MESH"]; o.root.parent = car
    if cool:
        [ball((0.118 * q, -0.345, 0.420), 0.125, "#15151A", o.neck, scale=(1.05, 0.35, 0.85), rough=0.06) for q in (-1, 1)]; aim(rod(0.02, "#15151A", o.neck), (-0.05, -0.37, 0.45), (0.05, -0.37, 0.45))
    return o


def sheet():
    """under a cloth, as at a motor show"""
    yard(); c = empty((0.25, 0.9, 0)); S_ = "#E9EDF4"; rbox((0, 0, 0.42), (1.42, 2.25, 0.84), S_, c, bevel=0.20); rbox((0, 0.35, 0.92), (1.16, 1.15, 0.66), S_, c, bevel=0.22); [rbox((0.72 * q, 0, 0.10), (0.16, 2.3, 0.20), S_, c, bevel=0.06) for q in (-1, 1)]; rbox((0, -1.12, 0.10), (1.5, 0.16, 0.20), S_, c, bevel=0.06); c.rotation_euler = (0, 0, R(20)); rn = empty((0, 0.30, 1.27), c); [ball((0.17 * q, 0, 0.06), 0.15, "#E2352F", rn, scale=(1.25, 0.6, 0.8), rot=(0, R(-24 * q), 0)) for q in (-1, 1)]; ball((0, -0.03, 0.02), 0.075, "#E2352F", rn); g = host((-0.95, 0.1, 0), 26)
    def anim(t, d):
        u = snap((t - 0.1) / 0.25); g.hand(1, Vector((0.38, -0.2, 0.1)).lerp(Vector((0.58, -0.20, 0.58)), u), "open", rot=(0, 75, 0), out=1.0); g.hand(-1, Vector((-0.38, -0.2, 0.1)).lerp(Vector((-0.44, -0.25, 1.00)), u), "open", out=1.4); g.mouth("grin"); g.face((0.10, 0.09), 0.1, (0.2, 0), 0, 0); g.head(tilt=6 * math.sin(t * 7), nod=-4); c.rotation_euler = (0, 0, R(22 + 2 * math.sin(t * 9))); cam((-0.10, -5.3 + 0.4 * t / d, 1.95), (-0.10, 0.3, 1.20), 36)
    return anim


def toy():
    yard(); r, W_, s, rd = toycar((0.25, 0.7, 0), 24); g = host((-0.90, 0.35, 0), 22); st = stars(6); cl = ball((0, 0, 0), 0.5, "#E9EDF4", None, scale=(1.5, 0.5, 0.35))
    def anim(t, d):
        u = ease(t / 0.25); cl.location = (0.4 + 2.6 * u, 0.5, 1.2 + 1.3 * u); cl.scale = (1.5, 0.5, 0.35 + 0.3 * u); show(cl, u < 1); g.hand(1, (0.55, -0.15, 0.95), "open", out=1.2); g.hand(-1, (-0.46, -0.2, 0.95), "open", out=1.2); g.mouth("grin"); g.face((0.10, 0.09), 0.1, (0.4, -0.3), 0, 0); g.head(turn=10, tilt=5 * math.sin(t * 9)); r.rotation_euler = (0, 0, R(24 + 6 * math.sin(t * 3)))
        for k, o in enumerate(st):
            a = t * 1.5 + k * 1.047; o.location = (0.28 + 0.95 * math.cos(a), -0.3, 0.70 + 0.62 * math.sin(a)); o.scale = (1.0 + 0.8 * math.sin(t * 7 + 2 * k),) * 3
        cam((-0.02, -4.5 + 0.3 * t / d, 1.90), (-0.02, 0.3, 1.08), 36)
    return anim


toddlers = solo("toddlers", lambda: yard(), KID_, look=(0.4, -0.5), brow=(0.0, 0.02), lid=0.42, tilt=0, tail=0.35)
PRESS = 0.70


def radio():
    """he shows what it can do"""
    yard(); r, W_, s, rd = toycar((0.35, 0.45, 0), 34); g = host((-0.55, 0.25, 0), 30); nt = []
    for k in range(4):
        e = empty((0, 0, 0)); ball((0, 0, 0), 0.055, PINK, e, scale=(1.25, 0.5, 0.9)); aim(rod(0.012, PINK, e), (0.055, 0, 0), (0.055, 0, 0.24)); aim(rod(0.02, PINK, e), (0.055, 0, 0.24), (0.15, 0, 0.19)); nt.append(e)
    def anim(t, d):
        k = d * PRESS; u = ease((t - k + 0.30) / 0.25); on = t >= k; g.hand(1, Vector((0.50, -0.30, 0.50)).lerp(Vector((0.56, -0.40, 0.06)), u), "open" if u < 0.5 else "fist", rot=(0, 50 * (1 - u), 0), out=1.0); g.hand(-1, (-0.40, -0.1, 0.02), out=1.5); g.body.rotation_euler = (R(8 * u), R(7 * u), 0); g.talk(t, 0.05, k - 0.1, "grin", "scream"); g.face((0.02, 0.10), 0.38, (0.5, -0.3 * u), 0, blink(t, 1.8)); g.head(turn=8, nod=8 * u + 8 * bounce(t) * on); r.location.z = 0.03 * (1 - bounce(t)) * on
        for i, e in enumerate(nt):
            v = ((t - k) * 1.1 + i * 0.25) % 1; show(e, on); e.location = (0.35 + 0.35 * math.sin(i * 2.0 + v * 3), -0.1, 0.95 + 1.1 * v); e.scale = (1.5 * math.sin(math.pi * v) + 0.01,) * 3
        cam((-0.05, -4.2 + 0.3 * t / d, 1.90), (-0.05, 0.2, 1.22), 37)
    return anim


def never():
    """she has been there all the time"""
    yard(); circle(); o, knit = knitter(cool=True); ln = empty((0, 0, 0)); tr = empty((0.95, 1.1, 0)); cyl((0, 0, 0.5), 0.22, 0.03, "#FFFFFF", tr, verts=24); aim(rod(0.025, "#FFFFFF", tr), (0, 0, 0), (0, 0, 0.5)); cyl((0, 0, 0.60), 0.06, 0.18, "#FFE14D", tr, verts=16, rough=0.1); uc = empty((-0.55, 1.5, 0)); aim(rod(0.03, "#FFFFFF", uc), (0, 0, 0), (0, 0, 2.35)); L.cone((0, 0, 2.38), 1.05, 0.02, 0.42, "#3FA7F0", uc, verts=12)
    def anim(t, d):
        z = ease(t / (d * 0.5)); k = ease((t - d * 0.62) / 0.2)
        if k <= 0:
            knit(t)
        else:
            knit(t); [o.hand(q, Vector((0.19 * q, -0.44, 0.28)).lerp(Vector((0.07 * q, -0.46, 0.50)), k), "fist", out=2.2) for q in (-1, 1)]
        o.mouth("grin"); o.face((-0.02 if k else 0.05, 0.07), 0.34, (0, 0), 0, 0); o.head(nod=4 + 7 * bounce(t), tilt=5 * math.sin(math.pi * beat(t))); cam(Vector((0.30, -4.3, 2.0)).lerp(Vector((0.35, -2.7, 1.55)), z), Vector((0.30, 0.5, 1.15)).lerp(Vector((0.35, 0.5, 1.22)), z), 36)
    return anim


def smoke(n=16):
    return [ball((0, 0, 0), 0.24, "#F4F6F8", seg=14, emit=0.15, rough=1.0) for _ in range(n)]


def drift():
    """the drop: the whole street goes sideways behind her"""
    world("#8FD3F4", 0.85); sun((48, 0, 28), 3.0, "#FFF1D6", 4); fill((1.0, -4.6, 2.6), (0, 0, 1.2), 130, 2.0); box((0, 0, -0.06), (90, 90, 0.1), "#7FC255"); cyl((0, 0, -0.005), 9.0, 0.05, "#6A707C", verts=64); S_ = empty((0, 0, 0))
    for k in range(18):
        a = 2 * math.pi * k / 18; h = L.house((15 * math.cos(a), 15 * math.sin(a), 0), 4.0, 3.4, 2.8, ("#F6DDA6", "#BFD8E8", "#F3B9A8")[k % 3], ("#C4553F", "#4A6FA5", "#7A5AA0")[k % 3], math.degrees(a) - 90); h.parent = S_; a += 0.17; ball((12.2 * math.cos(a), 12.2 * math.sin(a), 1.2), 0.9, "#4FA84A", S_, scale=(1, 1, 1.3), seg=14); ball((10.6 * math.cos(a), 10.6 * math.sin(a), 0.4), 0.3, "#E2352F", S_, seg=10)
    r, W_, s, rd = toycar(); o = driver(r); pf = smoke()
    def anim(t, d):
        S_.rotation_euler = (0, 0, R(150 * t)); q = bounce(t); s_ = math.sin(math.pi * beat(t)); r.location = (0.10 * s_, 0, 0.02 * abs(math.sin(t * 31))); r.rotation_euler = (0, R(4), R(-34 + 9 * math.sin(t * 2.2))); [setattr(w, "rotation_euler", (-t * 24, 0, R(24) if i % 2 == 0 else 0)) for i, w in enumerate(W_)]; s.rotation_euler = (R(-58), 0, R(60 + 20 * s_)); o.hand(-1, (-0.17, -0.44, 0.24), "fist", out=1.8); o.hand(1, (0.48, -0.14, 0.80 + 0.14 * q), "fist", out=1.4); o.mouth("grin"); o.face((0.02, 0.08), 0.34, (0, 0), 0, 0); o.head(nod=12 * q, tilt=9 * s_, turn=22)
        for i, p in enumerate(pf):
            v = (t * 1.5 + i / len(pf)) % 1; p.location = (0.55 + 1.9 * v + 0.15 * math.sin(i * 2.4), 0.75 + 0.5 * math.sin(i * 1.7) * v, 0.16 + 0.75 * v * (0.4 + 0.6 * abs(math.sin(i)))); p.scale = (0.5 + 1.9 * v * (1 - v) + 0.5 * v,) * 3
        cam((0.25, -4.1 + 0.3 * math.sin(t * 1.4), 1.50 + 0.10 * math.sin(t * 2)), (0.12, 0, 0.98), 33)
    return anim


def round_():
    """around the two of them"""
    yard(house=True, fence=False, drive=False); cyl((0, 1.2, 0.0), 4.0, 0.05, "#6A707C", verts=56); g = host((-0.34, 1.2, 0), 0); y = Guy((0.38, 1.3, 0), 0, **KIDG); r, W_, s, rd = toycar(); o = driver(r); pf = smoke(18); rt = []
    def anim(t, d):
        a = -1.9 + t * 4.6; r.location = (1.62 * math.cos(a), 1.2 + 1.62 * math.sin(a), 0.03); hd = a + math.pi; r.rotation_euler = (0, R(5), hd + R(-26)); [setattr(w, "rotation_euler", (-t * 24, 0, 0)) for w in W_]; q = bounce(t); o.hand(-1, (-0.17, -0.44, 0.24), "fist", out=1.8); o.hand(1, (0.48, -0.14, 0.86 + 0.10 * q), "fist", out=1.4); o.mouth("grin"); o.face((0.02, 0.08), 0.34); o.head(nod=10 * q)
        for p, k in ((g, 0), (y, 1)):
            l = math.degrees(math.atan2(r.location.x - p.root.location.x, -(r.location.y - p.root.location.y))); p.root.rotation_euler = (0, 0, R(l)); p.face((0.13, 0.04), 0.03, (0, -0.3), 0, 0); p.mouth("scream" if k == 0 else "flat"); [p.hand(z, (0.46 * z, -0.22, 0.95) if k == 0 else (0.38 * z, -0.1, 0.0), "open" if k == 0 else "fist", out=1.3) for z in (-1, 1)]
        for i, p in enumerate(pf):
            b = a - 0.35 - 0.11 * i; v = i / len(pf); p.location = (1.62 * math.cos(b) * (1 + 0.15 * v), 1.2 + 1.62 * math.sin(b) * (1 + 0.15 * v), 0.15 + 0.35 * v); p.scale = (0.5 + 1.0 * v,) * 3; show(p, t > 0.02 * i)
        cam((0, -5.5, 3.3), (0, 1.2, 0.72), 33)
    return anim


def wheels():
    """on two wheels, past the police"""
    yard(); box((0, 0.1, 0.0), (60, 3.0, 0.03), "#6A707C"); c = Guy((0.75, 2.3, 0), -10, **COP); rd_ = empty((0, -0.12, 0.10), c.arms[1]["hd"]); rbox((0, 0, 0), (0.14, 0.30, 0.16), "#22262E", rd_, bevel=0.03); r, W_, s, rd = toycar(); o = driver(r); pf = smoke(10)
    def anim(t, d):
        x = -3.2 + 6.4 * t / d; r.location = (x, 0.3, 0.32); r.rotation_euler = (0, 0, R(90)); r.rotation_euler = (Matrix.Rotation(R(90), 4, "Z") @ Matrix.Rotation(R(33), 4, "Y")).to_euler(); [setattr(w, "rotation_euler", (-t * 24, 0, 0)) for w in W_]; o.hand(-1, (-0.17, -0.44, 0.24), "fist", out=1.8); o.hand(1, (0.50, -0.20, 0.90), "open", rot=(0, 25 * math.sin(t * 15), 0), out=1.4); o.mouth("grin"); o.face((0.05, 0.08), 0.34); o.head(turn=-42, tilt=5)
        c.hand(1, (0.36, -0.46, 0.50) if x < 0.3 else (0.38, -0.2, 0.1), "fist", out=1.2); c.hand(-1, (-0.38, -0.1, 0)); c.mouth("frown" if x < 0 else "scream"); c.face((0.14, 0.04) if x > -0.6 else (-0.04, 0.05), 0.0 if x > -0.6 else 0.3, (max(-1, min(1, x)), -0.3), 0, 0); c.head(turn=max(-45, min(45, 24 * x)))
        for i, p in enumerate(pf):
            v = i / len(pf); p.location = (x - 0.9 - 1.9 * v, 0.1, 0.16 + 0.4 * v); p.scale = (0.5 + 0.9 * v,) * 3
        cam((0.1, -4.7, 1.75), (0.1, 0.8, 1.25), 33)
    return anim


def brother():
    yard(); g = host((0, 0, 0), 0, legs=False); f = legs(g)
    def anim(t, d):
        w = math.sin(t * 17); g.root.location = (0.06 * w, 1.4 - 1.6 * t / d, 0.07 * abs(w)); f(44 * w, -44 * w, 24 + 24 * w, 24 - 24 * w); g.body.rotation_euler = (R(9), 0, R(6 * w)); g.hand(1, (0.44, -0.42, 0.80), "open", out=1.3); g.hand(-1, (-0.44, -0.36, 0.66 + 0.1 * w), "open", out=1.3); g.talk(t, 0.0, d - 0.15, "frown", "scream"); g.face((0.14, 0.0), 0.0, (0, 0), 0, 0); g.head(nod=4 * w); cam((0, -3.9, 1.65), (0, 0, 1.48), 38)
    return anim


def notany():
    """she does not even slow down"""
    world("#8FD3F4", 0.9); sun((50, 0, 30), 3.0, "#FFF1D6", 4); fill((1.0, -5.0, 3.0), (0, 0, 1.2), 120, 2.0); box((0, 40, -0.06), (160, 120, 0.1), "#7FC255"); box((0, 40, -0.01), (4.4, 120, 0.06), "#6A707C"); [box((0, -4 + 3.2 * k, 0.03), (0.16, 1.5, 0.02), "#FFE14D") for k in range(30)]
    for k in range(18):
        q = -1 if k % 2 else 1; L.house((q * 5.8, 4 + 3.4 * k, 0), 3.6, 3, 2.6, ("#F6DDA6", "#BFD8E8", "#F3B9A8")[k % 3], ("#C4553F", "#4A6FA5")[k % 2], 90 * q)
    r, W_, s, rd = toycar((0, 0, 0), 180); o = driver(r); text("BYE", (0, 0, 0), 0.20, "#FFFFFF", empty((0, 0.97, 0.60), r, rot=(0, 0, R(180))), extrude=0.004); pf = smoke(12)
    def anim(t, d):
        k = d - 0.55; y = 0.6 + 0.9 * t + (26 * (t - k) ** 2 if t > k else 0); r.location = (0.10 * math.sin(t * 4), y, 0.02 * abs(math.sin(t * 30))); [setattr(w, "rotation_euler", (-t * 22, 0, 0)) for w in W_]; o.hand(-1, (-0.17, -0.44, 0.24), "fist", out=1.8); o.hand(1, (0.50, 0.05, 0.92), "open", rot=(0, 24 * math.sin(t * 13), 180), out=1.4); o.talk(t, 0.05, k, "grin", "scream"); o.face((0.05, 0.08), 0.34, (0, 0)); o.head(turn=(150 if t < k else 20) if True else 0, tilt=0)
        for i, p in enumerate(pf):
            v = ((t - k) * 1.7 - i * 0.05); on = t > k and 0 < v < 1; show(p, on); p.location = ((-1) ** i * (0.4 + 0.5 * v), 1.0 + 1.5 * (i / 12) + 2 * v, 0.2 + 0.7 * v); p.scale = (0.6 + 1.6 * max(0, v),) * 3
        cam((0.1, -3.6, 1.85), (0.05, 1.0, 1.08), 35)
    return anim


# ------------------------------------------------------------------ 5: after
def curb():
    yard(); rbox((0, -0.05, 0.14), (7, 0.5, 0.30), "#DDE1E6", bevel=0.04); g = host((0, 0.05, -0.50), 0, legs=False); b = g.body
    for q in (-1, 1):
        aim(rod(0.115, "#3A4FA0", b), (0.13 * q, 0, 0.02), (0.19 * q, -0.44, 0.10)); ball((0.19 * q, -0.44, 0.10), 0.115, "#3A4FA0", b); aim(rod(0.105, "#3A4FA0", b), (0.19 * q, -0.44, 0.10), (0.20 * q, -0.50, -0.28)); rbox((0.20 * q, -0.57, -0.28), (0.20, 0.38, 0.16), "#F4F4F6", b, bevel=0.07); flat([(-0.07, 0), (0.07, 0), (0.09, -0.20), (-0.09, -0.20)], "#FFFFFF", b, thick=0.03).location = (0.33 * q, -0.10, 0.10)
    return g


def lost():
    g = curb()
    def anim(t, d):
        [g.hand(q, (0.46 * q, -0.30, 0.20), "open", rot=(0, 60 * q, 0), out=1.3) for q in (-1, 1)]; g.mouth("frown"); g.face((0.12, -0.02), 0.28, (0, -0.4), 0, blink(t, 1.6)); g.head(nod=9, tilt=5); cam((0, -3.9 + 0.5 * t / d, 1.45), (0, 0, 0.95), 37)
    return anim


def twelve():
    world("#DCEBFF", 0.7); fill((1.2, -4.5, 3.0), (0, 0, 1.4), 120, 2.0); box((0, 3, 1), (20, 0.1, 20), "#3FA7F0"); r = bigphone((0, 0, 1.45)); box((0, -0.045, 0.30), (1.34, 0.01, 1.84), "#FFD21A", r); head_icon(r, (-0.18, -0.08, 0.50), 1.25); text("$1M", (0.22, -0.07, -0.16), 0.38, "#E2352F", r, extrude=0.006); text("I GAVE AWAY A MILLION", (0, -0.07, -0.72), 0.088, "#FFFFFF", r, extrude=0.003); n = empty((0, -0.10, -0.98), r); text("12 views", (0, 0, 0), 0.30, "#FFE14D", n, extrude=0.008, emit=0.5)
    def anim(t, d):
        u = snap((t - 0.10) / 0.2); n.scale = (max(0.01, u * (1 + 0.06 * math.sin(t * 12))),) * 3; r.rotation_euler = (0, R(4 - 2 * math.sin(t * 5)), R(6 * math.sin(t * 3))); cam((0, -5.1 + 0.6 * ease(t / d), 1.45), (0, 0, 1.40), 40)
    return anim


def onemore():
    g = curb(); handphone(g.arms[1]["hd"])
    def anim(t, d):
        u = snap((t - d * 0.30) / 0.2); g.hand(1, (0.34, -0.44, 0.44), "fist", out=1.2); g.hand(-1, Vector((-0.44, -0.30, 0.10)).lerp(Vector((-0.46, -0.16, 1.00)), u), "fist", out=1.4); g.talk(t, 0.05, d - 0.25, "grin", "scream"); g.face((0.12, 0.09), 0.06, (0, 0), 0, 0); g.head(nod=-5 * u, tilt=6 * math.sin(t * 9)); g.root.location.z = -0.50 + 0.05 * abs(math.sin(t * 11)) * u; cam((0, -3.3 + 0.4 * ease(t / d), 1.45), (0, 0, 1.08), 38)
    return anim


def comment():
    """both point down"""
    yard(); g = host((-0.50, 0, 0), 12); y = Guy((0.60, 0.05, 0), -14, **KIDG); ps = empty((0, -0.75, 0.62)); flat([(-0.10, 0.36), (0.10, 0.36), (0.10, 0.08), (0.24, 0.08), (0, -0.20), (-0.24, 0.08), (-0.10, 0.08)], "#FF2A2A", ps, thick=0.06)
    def anim(t, d):
        w = abs(math.sin(t * 8)); ps.location.z = 0.60 + 0.10 * w; [g.hand(q, (0.20 * q + 0.10, -0.48, 0.16 + 0.10 * w), "fist", out=1.6) for q in (-1, 1)]; g.mouth("grin"); g.face((0.08, 0.09), 0.2, (0, 0), 0, blink(t, 1.6)); g.head(nod=6 * w, tilt=5); y.hand(-1, (0.02, -0.38, 1.02), "open", rot=(0, 80, 0), out=1.7); y.hand(1, (0.38, -0.1, 0)); y.mouth("flat"); y.face((0.0, 0.02), 0.6, (0, -0.3), 0, 0); y.head(nod=12); cam((0, -4.1, 1.75), (0, 0, 1.38), 38)
    return anim


TAGS = [("CHALLENGE 1", "circ", "circ"), ("CHALLENGE 2", "buys", "buys"), ("CHALLENGE 3", "wild", "wild"), ("GRAND PRIZE", "sheet", "toy")]


CAPY, TAGY = {"twelve": 265}, {"buys": 215}                                    # where the words go when they would cover the joke


def touch(f, t, sh, end):
    import cv2, numpy as np
    s = 3.0 if sh["drift"][0] <= t < sh["wheels"][1] else 0.0
    if s:
        f = cv2.warpAffine(f, np.float32([[1.03, 0, -16 + s * math.sin(t * 71)], [0, 1.03, -28 + s * math.cos(t * 59)]]), (1080, 1920), borderMode=cv2.BORDER_REFLECT)
    return f


BLUR = {"drift", "wheels"}
REST = {3: (0.0, 0.40), 4: (0.0, 0.25), 6: (0.0, 0.10), 7: (0.0, 0.35), 10: (0.0, 0.35), 11: (0.0, 0.20), 14: (0.30, 0.30), 15: (0.0, 0.15), 16: (0.0, 0.30), 18: (0.0, 0.30), 19: (0.10, 0.40), 20: (0.0, 0.30), 22: (0.0, 0.35), 23: (0.0, 0.75), 24: (0.0, 0.25), 27: (0.0, 0.65), 29: (0.0, 0.30), 30: (0.0, 0.50)}
SHOTS = [("pose_", 0, 1, pose_), ("rain_", 1, 1, rain_), ("check", 2, 1, check), ("nine2", 3, 1, nine2), ("thumbn", 4, 1, thumbn), ("circ", 5, 1, circ), ("what", 6, 1, what), ("expo", 7, 1, expo), ("leave", 8, 1, leave), ("grandma", 9, 1, grandma), ("driveway", 10, 1, driveway), ("notgiving", 11, 1, notgiving),
         ("buys", 12, 1, buys), ("allofit", 13, 1, allofit), ("declined", 14, 1, clerk(False)), ("act", 15, 1, act), ("declined2", 16, 1, clerk(True)), ("wild", 17, 1, wild), ("day99", 18, 1, day99), ("eleven", 19, 1, eleven), ("pizza", 20, 1, pizza),
         ("sheet", 21, 0.58, sheet), ("toy", 21, 0.42, toy), ("toddlers", 22, 1, toddlers), ("radio", 23, 1, radio), ("never", 24, 1, never), ("drift", 25, 0.44, drift), ("round_", 25, 0.34, round_), ("wheels", 25, 0.22, wheels), ("brother", 26, 1, brother), ("notany", 27, 1, notany), ("lost", 28, 0.58, lost), ("twelve", 28, 0.42, twelve), ("onemore", 29, 1, onemore), ("comment", 30, 1, comment)]
