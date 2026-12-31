"""You lied on your resume, 2: the surgeon. The patient is the boss from the crane. SHOTS as in crane.py. Nobody is hurt: toys come out of him, and he ends up where he wanted to be."""
from bits import *
import kit, crane
from crane import flies, in_potty, panel, label, desk

kit.DROP = "race"
D = dict(derp=0.4, lid=0.34, brow=(0.075, 0.055), shut="grin")


def two(kid_bud=False, swap=False):
    ward(); s = -1 if swap else 1; n = nurse((-0.60 * s, 0, 0), 16 * s); g = doc((0.60 * s, 0, 0), -14 * s, kid_bud); return n, g


BED = [None]                                                                  # solo() builds the background, then the person: in bed both come together


def bed():
    b = bedtop(); BED[0] = lambda: b


# ------------------------------------------------------------------ 0: again
def lie():
    ward(); g = doc(); p = paper([(0.27, 0.125, "RESUME", "#1B1F27"), (0.08, 0.098, "Degree: yes", "#2566B4"), (-0.06, 0.098, "Surgeon: yes", "#2566B4"), (-0.20, 0.098, "Lies: no", "#E2452F")], (0.80, 0.84), g.body)
    def anim(t, d):
        u = snap(t / 0.35); g.hand(-1, (-0.47, -0.36, 0.10 + 0.17 * u), "fist"); p.location = (-0.50, -0.56, 0.22 + 0.27 * u); p.rotation_euler = (R(-4), R(-7 + 3 * math.sin(t * 5)), R(12)); v = snap((t - 0.55) / 0.3); g.hand(1, (0.50, -0.38, 0.10 + 0.32 * v), "thumb"); g.head(nod=2 * math.sin(t * 5), tilt=5 * math.sin(t * 2.4)); g.face((0.075, 0.055), 0.36, (0, 0), 0.55, blink(t, 2.0, 0.6)); z = 1.0 - 0.07 * ease(t / d); cam((-0.17, -3.6 * z, 1.66), (-0.17, 0, 1.36), 38)
    return anim


def doors():
    """in through the swing doors, hands up like on TV"""
    ward(); box((-2.2, 1.0, 1.7), (2.4, 0.2, 5.2), "#7FC7BA"); box((2.2, 1.0, 1.7), (2.4, 0.2, 5.2), "#7FC7BA"); box((0, 1.0, 3.45), (2.2, 0.2, 1.7), "#7FC7BA"); ds = [empty((1.0 * q, 1.0, 0)) for q in (-1, 1)]; g = doc((0, 2.2, 0))
    for q, e in zip((-1, 1), ds):
        rbox((-0.5 * q, 0, 1.3), (0.98, 0.08, 2.55), "#F4F6F8", e, bevel=0.02); cyl((-0.5 * q, -0.05, 1.75), 0.19, 0.03, "#8FD0F0", e, verts=28).rotation_euler = (R(90), 0, 0)
    rbox((0, 0.86, 3.05), (1.5, 0.1, 0.42), "#E2452F", bevel=0.04); text("SURGERY", (0, 0.79, 3.04), 0.27, "#FFFFFF", extrude=0.006, emit=0.5)
    def anim(t, d):
        u = ease(t / 0.55); g.root.location = (0, 2.0 - 2.1 * u, 0.04 * abs(math.sin(t * 11)) * (u < 1)); w = 78 * ease((t - 0.05) / 0.22) * (0.55 + 0.45 * math.exp(-t * 1.5) * math.cos(t * 9)); ds[0].rotation_euler = (0, 0, R(-w)); ds[1].rotation_euler = (0, 0, R(w))
        for q in (-1, 1):
            g.hand(q, (0.30 * q, -0.36, 0.82 + 0.02 * math.sin(t * 8)), "open", rot=(0, 0, 0), out=1.6)
        g.mouth("grin"); g.face((0.085, 0.065), 0.30, (0, 0), 0.5, blink(t, 1.6)); g.head(tilt=5 * math.sin(t * 4)); cam((0, -3.9, 1.85), (0, 0, 1.66), 38)
    return anim


def school():
    n, g = two()
    def anim(t, d):
        n.talk(t, 0.0, d - 0.2); n.face((0.0, 0.05), 0.24, (0.5, 0), 0, blink(t, 2.1)); n.head(turn=16, nod=3 * math.sin(t * 7), tilt=-4); n.hand(1, (0.34, -0.40, 0.42), "open", rot=(0, 40, 0)); n.hand(-1, (-0.36, -0.15, 0.0)); [g.hand(q, (0.30 * q, -0.38, 0.80), "open", out=1.6) for q in (-1, 1)]; g.mouth("grin"); g.face((0.075, 0.055), 0.36, (-0.5, 0), 0.5, blink(t, 1.7)); g.head(turn=-10, tilt=5 * math.sin(t * 2)); cam((0, -4.2, 1.75), (0, 0, 1.50), 39)
    return anim


tube = solo("tube", ward, doc, up((0.48, -0.36, 0.44), 0.05, kind="thumb"), **D)


def nstare():
    ward(); n = nurse()
    def anim(t, d):
        n.mouth("flat"); n.face((0.02, 0.02), 0.42, (0, 0), 0, 1.0 if d * 0.5 < t < d * 0.5 + 0.12 else 0.0); cam((0, -2.7 + 0.25 * t / d, 1.86), (0, 0, 1.72), 40)
    return anim


# ------------------------------------------------------------------ 1: the patient
def patient():
    b, g, lid = theatre(False); show(g.root, False); n = paper_news(None)
    def anim(t, d):
        q = b.neck.matrix_world.translation; n.location = (q.x + 0.12, -0.62, 1.42 - 0.75 * ease((t - d * 0.50) / 0.25)); n.rotation_euler = (R(-12), R(-20), 0); u = t > d * 0.55; b.mouth("scream" if u else "flat"); b.face((0.09, 0.03) if u else (-0.045, 0.045), 0.0 if u else 0.42, (0.7 * u, 0.3), 0, 0); cam((-0.25, -4.3 + 0.7 * ease(t / d), 1.85), (-0.25, 0, 1.25), 38)
    return anim


nothim = solo("nothim", bed, lambda: BED[0](), lambda g, t, d: [g.hand(q, (0.52 * q, -0.44, 0.92 + 0.05 * math.sin(t * 17 + q)), "open", rot=(0, 16 * math.sin(t * 15), 0), out=1.4) for q in (-1, 1)], look=lambda t, d: (0.8, 0.5), brow=(0.09, 0.02), lid=0.0, shut="frown", tilt=0, nod=-3, dist=3.0, h=1.85, at=1.70)
hello = solo("hello", ward, doc, lambda g, t, d: (g.hand(1, (0.50, -0.34, 0.86), "open", rot=(0, 24 * math.sin(t * 13), 0), out=1.4), g.hand(-1, (-0.38, -0.15, 0.0))), look=(-0.3, -0.35), **{**D, "brow": (0.11, 0.05)})
bud = bud_in("bud", ward, doc, "race")


# ------------------------------------------------------------------ 2: he can't hear them
def awake():
    b, g, lid = theatre(True); n = nurse((-1.28, 0.95, 0), 22)
    def anim(t, d):
        q = bounce(t); n.talk(t, 0.0, d - 0.12, "frown", "scream"); n.face((0.09, 0.02), 0.0, (0.7, 0), 0, 0); n.head(turn=26, nod=5 * math.sin(t * 14)); n.hand(1, (0.44, -0.44, 0.40 + 0.04 * math.sin(t * 15)), "open", rot=(20, 60, 0)); n.hand(-1, (-0.40, -0.1, 0.95), "open", out=1.5)
        b.mouth("scream"); b.face((0.09, 0.03), 0.0, (0.2, 0.3), 0, 0); b.head(turn=12 * math.sin(t * 13)); g.mouth("grin"); g.face((0.10, 0.08), 0.98, (0, 0), 0, 0); g.head(nod=10 * q, tilt=9 * math.sin(math.pi * beat(t))); g.hand(-1, (-0.34, -0.3, 0.5 - 0.1 * q)); g.hand(1, (0.34, -0.3, 0.4 + 0.1 * q)); cam((-0.10, -5.2, 2.0), (-0.10, 0.2, 1.42), 38)
    return anim


BUD = lambda: doc(bud=True)
steak = solo("steak", ward, BUD, up((0.44, -0.34, 0.62), 0.55, rot=(0, 0, 0)), look=(-0.4, 0.1), music=True, **D)
feel = solo("feel", bed, lambda: BED[0](), lambda g, t, d: [g.hand(q, (0.44 * q, -0.40, 0.98 + 0.05 * math.sin(t * 19 + q)), "fist", out=1.6) for q in (-1, 1)], look=(0, 0.1), brow=(0.10, 0.02), lid=0.0, shut="frown", tilt=0, dist=2.8, h=1.85, at=1.72)


def tears(g):
    ts = [ball((0, 0, 0), 0.035, "#8FDCFF", g.neck, scale=(0.8, 0.8, 1.3), rough=0.1, emit=0.2) for _ in range(4)]
    def f(t, d):
        for k, o in enumerate(ts):
            u = (t * 1.1 + k * 0.5) % 1; q = -1 if k % 2 else 1; o.location = (0.15 * q, -0.335, 0.33 - 0.30 * u); o.scale = (0.8 * min(1, u * 5), 0.8 * min(1, u * 5), 1.3 * min(1, u * 5))
    return f


gets = solo("gets", ward, BUD, lambda g, t, d: (g.hand(1, (0.10, -0.42, 0.42), "open", rot=(0, -60, 0), out=1.6), g.hand(-1, (-0.38, -0.15, 0.0))), look=(0, 0.5), brow=(0.13, 0.02), lid=0.42, derp=0.3, shut="grin", music=True, extra=tears)


# ------------------------------------------------------------------ 3: so much stuff
def opened():
    b, g, lid = theatre(True); G = empty((0.55, 0.0, 0.92)); ball((0, 0, 0), 0.42, "#FFE680", G, scale=(1.7, 0.72, 0.18), emit=2.2); gl = lamp((0.55, 0.1, 1.35), 2, "#FFE08A", 0.3); K = empty((0.55, 0, 0.98)); du = duck(K); du.location = (-0.40, -0.05, 0.06); co = cone(0.02, 0.0, 0.0, 0.62, K); st = empty((0.42, 0, 0.0), K); aim(rod(0.03, "#C8CDD6", st), (0, 0, 0), (0, 0, 0.35)); ball((0, 0, 0.38), 0.085, "#F01E1E", st, rough=0.2); sp = [torus((0.22, 0.05, 0.05 + 0.05 * k), 0.07, 0.012, "#8A919C", K, major=18, minor=6) for k in range(6)]
    def anim(t, d):
        u = snap((t - d * 0.22) / 0.25); lid.rotation_euler = (R(-88 * u), 0, 0); K.scale = (1, 1, max(0.01, 0.2 + 0.8 * snap((t - d * 0.30) / 0.25))); show(K, u > 0.1); show(G, u > 0.1); gl.data.energy = 60 * u; K.rotation_euler = (0, R(3 * math.sin(t * 12)) * u, 0); [setattr(o, "location", (0.22 + 0.01 * k * math.sin(t * 9), 0.05, (0.05 + 0.05 * k) * (1 + 0.25 * math.sin(t * 13)))) for k, o in enumerate(sp)]
        g.hand(1, Vector((0.34, -0.5, 0.05)).lerp(Vector((0.46, -0.34, 0.80)), u), "open", out=1.4); g.hand(-1, Vector((-0.34, -0.5, 0.05)).lerp(Vector((-0.46, -0.34, 0.80)), u), "open", out=1.4); g.mouth("grin"); g.face((0.12, 0.09), 0.0 if u > 0.5 else 0.3, (0, -0.7), 0.3, 0); g.head(nod=12, tilt=4 * math.sin(t * 5)); b.mouth("scream"); b.face((0.10, 0.03), 0.0, (0.6, 0.6), 0, 0); b.head(nod=10); cam((0.12, -4.4 + 0.5 * ease(t / d), 2.15), (0.15, 0, 1.30), 38)
    return anim


def hold(kind):
    def ex(g):
        h = empty((0, -0.08, 0.28), g.arms[1]["hd"]); o = cone(0, 0, -0.30, 0.72, h) if kind == "cone" else face_heart(h)
        def f(t, d):
            s = 1 + (0.10 * bounce(t) if kind == "heart" else 0.0); h.scale = (s,) * 3; h.rotation_euler = (0, R(8 * math.sin(t * 9)), 0)
        return f
    return ex


HOLD = lambda g, t, d: (g.hand(1, (0.30, -0.46, 0.30 + 0.34 * snap(t / 0.2)), "fist", out=1.6), g.hand(-1, (-0.38, -0.15, 0.0)))
need1 = solo("need1", ward, BUD, HOLD, look=(0.5, -0.2), music=True, extra=hold("cone"), **D)
need2 = solo("need2", ward, BUD, HOLD, look=(0.5, -0.2), music=True, extra=hold("heart"), **{**D, "brow": (0.12, 0.05)})
yes1 = solo("yes1", bed, lambda: BED[0](), look=(0.3, 0.4), brow=(0.10, 0.02), lid=0.0, shut="scream", tilt=0, dist=2.35, h=1.85, at=1.76)
yes2 = solo("yes2", bed, lambda: BED[0](), lambda g, t, d: [g.hand(q, (0.34 * q, -0.60, 0.80), "open", rot=(-20, 14 * q, 0), out=1.4) for q in (-1, 1)], look=(0.3, 0.4), brow=(0.11, 0.02), lid=0.0, shut="frown", tilt=0, dist=2.7, h=1.85, at=1.72)


def losing():
    ward(); n = nurse((-0.42, 0, 0), 14); m = empty((0.62, 0.15, 0)); rbox((0, 0, 0.90), (0.92, 0.55, 1.80), "#EDF2F7", m, bevel=0.06); rbox((0, -0.28, 1.36), (0.78, 0.04, 0.62), "#0F2A24", m); seg = [rod(0.013, "#FF5147", m, verts=8) for _ in range(12)]; red = ball((0, -0.05, 1.90), 0.12, "#FF2A2A", m, emit=5.0)
    def anim(t, d):
        z = [0.22 * math.sin(k * 2.3 + int(t * 10) * 1.7) * (k % 3 > 0) for k in range(13)]; [aim(s, (-0.34 + 0.057 * k, -0.315, 1.36 + z[k]), (-0.34 + 0.057 * (k + 1), -0.315, 1.36 + z[k + 1])) for k, s in enumerate(seg)]; show(red, int(t * 7) % 2 == 0)
        n.talk(t, 0.0, d - 0.12, "frown", "scream"); n.face((0.10, 0.01), 0.0, (0.2, 0), 0, 0); n.head(turn=6, nod=5 * math.sin(t * 13)); n.hand(1, (0.44, -0.30, 0.66), "open", rot=(0, 60, 0)); n.hand(-1, (-0.40, -0.2, 0.92), "open", out=1.5); cam((0.05, -3.6, 1.85), (0.05, 0, 1.58), 38)
    return anim


def here():
    b, g, lid = theatre(True); g.root.location = (-0.55, 0.85, 0.02)
    def anim(t, d):
        q = bounce(t); g.hand(1, (0.10, -0.62, 0.42 + 0.05 * abs(math.sin(t * 8))), "open", rot=(80, 0, 0), out=1.4); g.hand(-1, (-0.46, -0.3, 0.55), "open", rot=(0, -40, 0)); g.talk(t, 0.05, d - 0.2, "grin", "scream"); g.face((0.10, 0.07), 0.34, (0.1, -0.2), 0.4, blink(t, 1.8)); g.head(nod=6 * q + 4, tilt=6); b.mouth("flat"); b.face((-0.045, 0.045), 0.42, (0.5, 0.8), 0, blink(t, 1.3)); cam((-0.45, -3.7, 1.95), (-0.45, 0, 1.45), 38)
    return anim


# ------------------------------------------------------------------ 4: the drop
louder = solo("louder", ward, BUD, lambda g, t, d: (g.hand(-1, (-0.42, -0.12, 0.93), "fist", out=1.4), g.hand(1, (0.38, -0.5, 0.10 + 0.05 * math.sin(t * 11)), "fist")), look=lambda t, d: (0.9 if t > d * 0.5 else -0.7, -0.7), mouth="grin", music=True, **D)


def gear():
    r, f, lv = desk([(i, j) for i in (1, 2, 3) for j in range(1, 8)]); ps = []
    for x, s, c, b in ((-0.42, "PARK", "#58C26A", "#FFFFFF"), (0.42, "RACE", "#E2452F", "#FFE14D")):
        ps.append(lever((x, 0.12, 0.01), c, f, r=0.115, h=0.36)); label(f, x, -0.24, s, b)
    h, grip = crane.big_hand(sleeve=SCRUB); h.scale = (1.25,) * 3; ps[0].rotation_euler = (R(-32), 0, 0)
    def anim(t, d):
        a = ease(t / (d * 0.34)); b = ease((t - d * 0.52) / (d * 0.14)); an = R(26 - 60 * b); ps[1].rotation_euler = (an, 0, 0); top = f.matrix_world @ (Vector((0.42, 0.12, 0.01)) + Matrix.Rotation(an, 3, "X") @ Vector((0, 0, 0.38))); h.location = Vector((2.7, -0.4, 1.0)).lerp(top + Vector((0.10, -0.02, 0.07)), a); h.rotation_euler = (R(-6), 0, R(82)); grip(ease((t - d * 0.32) / (d * 0.12))); s = 0.02 * math.sin(t * 70) * (t > d * 0.66); cam((0.03 + s, -2.05, 2.05 + s), (0.03 + s, -0.02, 0.10), 38)
    return anim


def cart(parent=None, legs=True):
    """the bed on wheels; the boss sits in it, you ride on the back. Faces -Y"""
    r = empty((0, 0, 0), parent); rbox((0, 0.35, 0.72), (1.15, 2.1, 0.16), "#C9D2DC", r); rbox((0, 0.30, 0.86), (1.08, 2.0, 0.20), "#FFFFFF", r, bevel=0.08); rbox((0, 0.05, 1.0), (1.12, 1.35, 0.30), "#8FD0F0", r, bevel=0.13); rbox((0, 1.35, 1.10), (1.15, 0.08, 0.85), "#9AA6B2", r); rbox((0, -0.74, 0.92), (1.15, 0.08, 0.42), "#9AA6B2", r); W_ = []
    for x in (-0.48, 0.48):
        for y in (-0.55, 1.25):
            aim(rod(0.03, "#9AA6B2", r), (x, y, 0.65), (x, y, 0.22)); o = cyl((x, y, 0.15), 0.15, 0.09, "#1A1A1E", r, verts=20); o.rotation_euler = (0, R(90), 0); W_.append(o)
    rbox((0, -0.79, 0.92), (0.44, 0.02, 0.32), "#FFFFFF", r, bevel=0.01); text("1", (0, -0.805, 0.92), 0.30, "#E2452F", r, extrude=0.002)
    b = Guy((0, 0.10, 0.12), 0, **HURT); b.root.parent = r; g = doc((0, 1.62, 0.42), 0, True); g.root.parent = r; return r, b, g


def ride(b, g, t, d, w=1.0):
    q = bounce(t); b.talk(t, 0, d, "scream", "scream"); b.face((0.10, 0.02), 0.0, (0, 0.1), 0, 0); b.head(nod=-6 + 6 * math.sin(t * 17), turn=8 * math.sin(t * 11)); [b.hand(k, (0.52 * k, -0.30, 0.96 + 0.08 * math.sin(t * 19 + k)), "open", out=1.2) for k in (-1, 1)]
    g.mouth("grin"); g.face((0.11, 0.09), 0.40, (0, 0), 0.5, blink(t, 1.7)); g.head(nod=8 * q, tilt=8 * math.sin(math.pi * beat(t))); g.hand(-1, (-0.40, -0.42, 0.18)); g.hand(1, (0.48, -0.20, 1.02 + 0.06 * q), "fist", out=1.3)


def hall(people=True):
    """a corridor that rushes past; returns the piece that moves (it repeats every 6 metres)"""
    world("#CFEDE8", 0.6); lamp((0, -2.0, 3.2), 70, "#FFFFFF", 0.8); fill((0.8, -5.5, 2.4), (0, 0, 1.4), 90, 1.5); H_ = empty((0, 0, 0)); box((0, 20, -0.05), (4.6, 70, 0.1), MINT); box((0, 20, 3.6), (4.6, 70, 0.1), "#EAF6F3")
    for q in (-1, 1):
        box((2.3 * q, 20, 1.8), (0.1, 70, 3.7), WALL); box((2.24 * q, 20, 1.1), (0.04, 70, 0.12), "#5FB3A5")
    for k in range(-2, 8):
        for q in (-1, 1):
            rbox((2.22 * q, 6 * k, 1.15), (0.06, 1.2, 2.3), "#F4F6F8", H_, bevel=0.02); rbox((2.18 * q, 6 * k, 2.6), (0.05, 0.5, 0.26), "#3FA7F0" if (k + q) % 2 else "#E2452F", H_, bevel=0.02); box((0, 6 * k + 3 * (q > 0), 3.53), (1.6, 0.6, 0.05), "#FFFFFF", H_, emit=3.0)
    if people:
        for k in range(0, 6):
            q = -1 if k % 2 else 1; o = Guy((1.72 * q, 6 * k + 1.5, 0), 0, skin=("#8E5B3C", "#F0C8A8", "#C48A62")[k % 3], shirt=("#FFFFFF", "#9AD6F2")[k % 2], pants="#7A8794", vest=None, hat=None, mustache=False, hair=("#1C1410", "#C9A23A", "#6B4A2A")[k % 3], mouth="scream", lid=0.0, brow=(0.10, 0.03), s=0.95); ball((0, 0.07, 0.445), 0.348, ("#1C1410", "#C9A23A", "#6B4A2A")[k % 3], o.neck, scale=(1.02, 1, 1)); o.root.parent = H_; [o.hand(z, (0.44 * z, -0.1, 1.0), "open", out=1.0) for z in (-1, 1)]
    return H_


def race():
    H_ = hall(); r, b, g = cart()
    def anim(t, d):
        H_.location.y = 6 - (t * 13.0) % 6 - 6; r.location = (0.16 * math.sin(t * 5), 0, 0.02 * abs(math.sin(t * 21))); r.rotation_euler = (0, R(2.5 * math.sin(t * 5 + 1)), R(6 * math.cos(t * 5))); ride(b, g, t, d); cam((0.25, -4.7 + 0.5 * ease(t / d), 1.65), (0, 0.4, 1.62), 34)
    return anim


def race2():
    """from the side"""
    ward(); W = empty()
    for k in range(-3, 6):
        rbox((4 * k, 2.82, 1.2), (1.4, 0.08, 2.4), "#F4F6F8", W, bevel=0.02); rbox((4 * k + 2, 2.82, 2.0), (0.9, 0.06, 0.7), ("#FFD27A", "#FF9FB5", "#9AD6F2")[k % 3], W, bevel=0.03)
    r, b, g = cart(); r.rotation_euler = (0, 0, R(90)); r.location = (0.5, 0.4, 0)
    def anim(t, d):
        W.location.x = -((t * 14.0) % 4); r.location = (0.62 + 0.05 * math.sin(t * 6), 0.4, 0.02 * abs(math.sin(t * 23))); ride(b, g, t, d); b.head(turn=-58, nod=4 * math.sin(t * 15)); g.head(turn=-58, tilt=5 * math.sin(math.pi * beat(t)), nod=6 * bounce(t)); cam((0.0, -5.4, 1.75), (0.0, 0, 1.50), 36)
    return anim


def stopbed():
    H_ = hall(False); r, b, g = cart(); show(g.root, False)
    def anim(t, d):
        H_.location.y = -(t * 13.0) % 6; r.location = (0.05 * math.sin(t * 7), 0, 0.015 * abs(math.sin(t * 21))); b.talk(t, 0.0, d - 0.1, "frown", "scream"); b.face((0.10, 0.02), 0, (0.2, 0.3), 0, 0); b.head(nod=5 * math.sin(t * 15), turn=6 * math.sin(t * 9)); [b.hand(k, (0.40 * k, -0.56, 0.78 + 0.05 * math.sin(t * 18)), "open", rot=(-16, 12 * k, 0), out=1.4) for k in (-1, 1)]; cam((0, -3.0, 1.95), (0, 0, 1.78), 38)
    return anim


def goahead():
    H_ = hall(False); r, b, g = cart(); show(b.root, False)
    def anim(t, d):
        H_.location.y = -(t * 13.0) % 6; r.location = (0.05 * math.sin(t * 7), 0, 0.015 * abs(math.sin(t * 21))); q = bounce(t); v = snap((t - d * 0.50) / 0.2); g.hand(1, Vector((0.44, -0.16, 0.94)).lerp(Vector((0.50, -0.36, 0.60)), v), "open" if v < 0.4 else "thumb", rot=(0, -20, 0) if v < 0.4 else (0, 0, 0), out=1.4); g.hand(-1, (-0.40, -0.42, 0.15)); g.talk(t, 0.05, d - 0.2, "grin", "scream"); g.face((0.10, 0.04), 0.30, (0.6 * (1 - v), 0), 0.35, blink(t, 1.6)); g.head(nod=6 * q, turn=-12 * (1 - v), tilt=8); cam((0, -1.7, 2.35), (0, 1.6, 2.05), 38)
    return anim


def out():
    """through the doors, over the curb, and into the only free seat in town"""
    day(); city(r0=36, keep=lambda x, y: y > 12); cyl((0, 0, 0.02), 26, 0.06, "#B9BEC6", verts=40); rbox((-6.4, 2.6, 3.4), (6.4, 5.0, 6.8), "#F4F6F8", bevel=0.05); rbox((-6.4, 0.06, 5.2), (3.6, 0.1, 1.0), "#E2452F", bevel=0.05); text("HOSPITAL", (-5.0, -0.02, 5.2), 0.55, "#FFFFFF", extrude=0.01); rbox((-3.18, 0.6, 1.5), (0.08, 1.9, 3.0), "#8FD0F0", bevel=0.02); rbox((0.55, 0.6, 0.10), (0.25, 5.5, 0.16), "#E8EAEE", bevel=0.04); [box((x, -2.4, 0.06), (1.2, 0.14, 0.02), "#FFFFFF") for x in (-4, -1.5, 1, 3.5)]
    P, door = potty((3.15, 0.5, 0)); door.rotation_euler = (0, 0, R(-110)); r, b, g = cart(); r.rotation_euler = (0, 0, R(90)); b.root.parent = None; n = paper_news(None); n.scale = (0.6,) * 3; show(n, False); dust = [ball((0, 0, 0), 0.16 + 0.05 * (k % 3), "#E6E1D6", seg=14, emit=0.15, rough=1.0) for k in range(9)]
    def anim(t, d):
        k, f = 0.55, 0.75; u = min(1, t / k); x = -6.2 + 6.0 * u; j = max(0.0, t - k); r.location = (x - 0.02 * math.sin(j * 40) * math.exp(-j * 6), 0.4, 0); r.rotation_euler = (0, R(0), R(90)); tip = 16 * math.sin(math.pi * min(1, j / 0.35)) * (j > 0); r.rotation_euler = (R(tip), 0, R(90))
        v = min(1.0, j / f); a = Vector((x - 0.1, 0.4, 0.12)); e = Vector((3.15, 0.35, 0.0)); p = a.lerp(e, v); p.z = a.z + (e.z - a.z) * v + 4.2 * v * (1 - v) * 1.4; b.root.location = p; b.root.rotation_euler = (0, R(360 * v) if 0 < v < 1 else 0, R(90 - 90 * v)); show(b.root, v < 1.0)
        b.mouth("scream"); b.face((0.11, 0.03), 0, (0, 0)); b.head(turn=-50 * (1 - v)); [b.hand(q, (0.50 * q, -0.2, 1.0), "open", out=1.1) for q in (-1, 1)]; z = max(0.0, j - f); door.rotation_euler = (0, 0, R(-110 * (1 - ease((z - 0.06) / 0.14)))); P.rotation_euler = (0, R(7 * math.sin(z * 26) * math.exp(-z * 5)), 0) if z > 0 else (0, 0, 0)
        g.mouth("grin"); g.face((0.10, 0.08), 0.2, (0.3, 0.3 * (v < 1))); g.head(turn=-46 + 40 * v, nod=6 * bounce(t)); g.hand(-1, (-0.4, -0.42, 0.18)); g.hand(1, (0.50, -0.2, 1.0), "open", rot=(0, 20 * math.sin(t * 13), 0), out=1.3)
        for i, o in enumerate(dust):
            w = z / 0.6; s = 0.001 if w <= 0 or w >= 1 else math.sin(math.pi * w) * 1.3; o.location = (3.15 + (0.8 + w) * math.cos(i * 0.7), 0.0 + 0.5 * math.sin(i * 0.7), 0.2 + 0.3 * w); o.scale = (s,) * 3
        c = ease((t - 0.35) / 0.8); cam((-1.6 + 2.9 * c, -9.0, 2.3), (-1.6 + 2.9 * c, 0, 1.95), 33)
    return anim


def finally_():
    day(); city(r0=36, keep=lambda x, y: y > 12); P, door = potty((0, 0, 0)); door.rotation_euler = (0, 0, R(-118)); b = in_potty(P, **{"bandage": True, "hat": None}); lamp((0, -1.9, 1.9), 60, "#FFFFFF", 0.6)
    def anim(t, d):
        b.talk(t, 0.12, d - 0.35, "flat", "grin"); b.face((0.03, 0.03), 0.55, (0, -0.6), 0, 1.0 if t < 0.35 else 0.0); b.head(nod=8, tilt=3 * math.sin(t * 3)); cam((0, -3.8 + 0.2 * t / d, 1.55), (0, 0, 1.38), 34)
    return anim


# ------------------------------------------------------------------ 5: after
OUT_AT = 0.35


def where():
    n, g = two(True); b2 = empty((0, 0, 0), g.arms[-1]["hd"]); ball((0, -0.10, 0.08), 0.052, "#FFFFFF", b2, scale=(0.75, 1, 1), rough=0.2); aim(rod(0.024, "#FFFFFF", b2, rough=0.2), (0, -0.11, 0.08), (0, -0.13, -0.07))
    def anim(t, d):
        on = t < OUT_AT; u = ease((t - OUT_AT) / 0.25); show(g.bud, on); show(b2, not on); g.hand(-1, Vector((-0.42, -0.12, 0.93)).lerp(Vector((-0.40, -0.44, 0.50)), u), "fist", out=1.4); g.hand(1, (0.38, -0.15, 0)); g.mouth("grin"); g.face((0.08, 0.055), 0.34, (-0.5 * (not on), 0), 0.4, blink(t, 1.5)); g.head(turn=-14, tilt=5); n.talk(t, OUT_AT, d - 0.15, "flat", "scream"); n.face((0.03, 0.06), 0.10, (0.5, 0), 0, blink(t, 2.2)); n.head(turn=18, nod=4 * math.sin(t * 9)); n.hand(1, (0.36, -0.40, 0.45), "open", rot=(0, 40, 0)); n.hand(-1, (-0.42, -0.2, 0.18)); cam((0, -4.2, 1.75), (0, 0, 1.50), 39)
    return anim


left = solo("left", ward, doc, up((0.48, -0.36, 0.44), 0.7, kind="thumb"), look=(-0.4, 0), **D)


def bill():
    ward(); g = doc(); r = empty((0, 0, 0), g.body); box((0, 0, -0.55), (0.62, 0.012, 1.7), "#FFFFFF", r)
    for z, s, t_, c in ((0.18, 0.11, "YOU OWE", "#1B1F27"), (0.02, 0.15, "$60,000", "#E2452F")):
        text(t_, (0, -0.012, z), s, c, r, extrude=0.001)
    [box((0, -0.012, -0.14 - 0.10 * k), (0.46 - 0.10 * (k % 3), 0.004, 0.025), "#9AA3AE", r) for k in range(11)]
    def anim(t, d):
        u = snap(t / 0.25); g.hand(-1, (-0.34, -0.44, 0.50), "fist", out=1.4); g.hand(1, (0.34, -0.44, 0.50), "fist", out=1.4); r.location = (0, -0.50, 0.32); r.scale = (1, 1, 0.3 + 0.7 * u); g.mouth("flat"); g.face((0.10, 0.0), 0.12, (0, -0.8 if t < d * 0.6 else 0), 0, blink(t, 1.7)); g.head(nod=10 if t < d * 0.6 else 0); cam((0, -3.5, 1.80), (0, 0, 1.45), 38)
    return anim


PILOT = {**KID, "hat": "#22356B", "hat_back": False, "vest": None, "shirt": "#6B46C1"}


def cockpit(talk):
    def build():
        world("#8FD3F4", 0.8); fill((0.6, -3.4, 2.2), (0, 0, 1.5), 110, 1.8); lamp((-1.4, -1.2, 2.6), 40, "#FFE7C2", 0.6); box((0, 1.4, 1.5), (5, 0.12, 4), "#7A8696"); rbox((0, 1.32, 1.35), (1.05, 0.08, 2.4), "#97A3B2", bevel=0.05); C = []
        for q in (-1, 1):
            rbox((1.55 * q, 1.30, 1.95), (0.95, 0.10, 0.85), "#59616E", bevel=0.10); rbox((1.55 * q, 1.24, 1.95), (0.80, 0.06, 0.70), "#8FD3F4", bevel=0.08, emit=0.5)
            for k in range(2):
                c = ball((1.55 * q, 1.18, 1.9 + 0.2 * k), 0.13, "#FFFFFF", None, scale=(1.5, 0.2, 0.7), emit=0.6); C.append((c, q, k))
        rbox((0, 0.42, 1.35), (0.95, 0.25, 1.55), "#39424F", bevel=0.12); g = Guy((0, 0.05, 0), 0, **PILOT); ball((0, -0.34, 0.10), 0.06, "#FFD21A", g.hat, scale=(1.3, 0.4, 0.9), rough=0.2); r, f, lv = panel((0, -0.62, 0.78), 180, w=2.3, d=0.62, rows=2, cols=11, tilt=20); red = [ball((x, -0.40, 1.06), 0.05, "#FF2A2A", emit=6.0) for x in (-0.95, -0.6, 0.6, 0.95)]; mic = walkie(g.arms[1]["hd"]) if talk else None
        def anim(t, d):
            [setattr(c, "location", (1.55 * q + ((0.45 - (t * 0.9 + 0.5 * k) % 0.9)), 1.18, 1.85 + 0.2 * k)) for c, q, k in C]; [show(o, int(t * 6 + k) % 2 == 0) for k, o in enumerate(red)]; [setattr(p, "rotation_euler", (R(18 * math.sin(t * 9 + i)), 0, 0)) for i, p in enumerate(lv.values()) if i % 4 == 0]
            if talk:
                g.hand(1, (0.27, -0.42, 0.74), "fist", out=1.2); g.hand(-1, (-0.46, -0.32, 0.55), "open", rot=(0, -40, 0)); g.talk(t, 0.05, d - 0.45, "grin", "scream"); g.face((0.10, 0.04), 0.30, (0.7 * math.sin(t * 2.2), 0), 0.35, blink(t, 1.9)); g.head(tilt=5, turn=5 * math.sin(t * 2.2))
            else:
                v = snap((t - 0.1) / 0.2); g.hand(1, (0.44, -0.20, 0.5 + 0.45 * v), "open", rot=(0, -20, 0), out=1.4); g.hand(-1, (-0.40, -0.45, 0.12)); g.mouth("grin"); g.face((0.085, 0.065), 0.34, (0, 0), 0.5, blink(t, 1.5)); g.head(tilt=5 * math.sin(t * 4))
            s = 0.014 * math.sin(t * 31); cam((s, -3.4, 1.85 + s), (0, 0, 1.60), 38)
        return anim
    build.__name__ = "land" if talk else "pilot"; return build


def cabin():
    """row 12, seat B"""
    world("#DDE6F0", 0.55); fill((0.8, -3.4, 2.6), (0, 0, 1.4), 105, 1.8); lamp((0, 1.5, 2.9), 50, "#FFF2DC", 0.8); box((0, 6, 1.5), (6, 0.1, 5), "#C9D2DC"); box((0, 2, -0.05), (6, 12, 0.1), "#4A5A7A")
    for q in (-1, 1):
        rbox((1.75 * q, 2.0, 2.75), (0.95, 9, 0.55), "#F4F6F8", bevel=0.18); box((2.2 * q, 2, 1.5), (0.1, 12, 4), "#E6EBF1"); [rbox((2.13 * q, 0.3 + 1.6 * k, 1.75), (0.05, 0.42, 0.55), "#8FD3F4", bevel=0.10, emit=0.6) for k in range(4)]
    P = [(-1.0, 1.7), (0.02, 1.9), (1.05, 1.7), (-1.05, 0.12), (1.05, 0.12)]; gs = []; cols = ("#58C26A", "#E2B33C", "#2F6FA8", "#E88BA8", "#8A5BD6"); sk = ("#F0C8A8", "#8E5B3C", "#C48A62", "#5E3B27", "#E3AE88"); hr_ = ("#C9A23A", "#1C1410", "#23170F", "#111111", "#6B4A2A")
    for x, y in P + [(0, 0)]:
        rbox((x, y + 0.40, 1.10), (0.80, 0.22, 1.75), "#2F5FA8", bevel=0.12); rbox((x, y + 0.27, 1.72), (0.56, 0.06, 0.34), "#FFFFFF", bevel=0.03); rbox((x, y - 0.05, 0.50), (0.80, 0.75, 0.24), "#2F5FA8", bevel=0.08)
    for k, (x, y) in enumerate(P):
        o = Guy((x, y, 0), 0, skin=sk[k], shirt=cols[k], vest=None, hat=None, mustache=False, hair=hr_[k], mouth="scream", lid=0.0, brow=(0.10, 0.03), legs=False); ball((0, 0.07, 0.445), 0.348, hr_[k], o.neck, scale=(1.02, 1, 1)); gs.append(o)
    b = Guy((0, 0, 0), 0, **HURT, legs=False); n = paper_news(b.body); M = [empty((x, y - 0.55, 2.75)) for x, y in P + [(0.36, 0)]]
    for m in M:
        aim(rod(0.008, "#FFFFFF", m), (0, 0, 0), (0, 0, -0.55)); L.cone((0, 0, -0.60), 0.085, 0.05, 0.13, "#FFD21A", m, verts=20)
    def anim(t, d):
        w = 0.05 * math.sin(t * 23); u = ease((t - 0.10) / 0.30); n.location = (0, -0.56, 0.95 - 0.52 * u); n.rotation_euler = (R(-8), 0, 0); b.hand(-1, (-0.40, -0.58, 0.95 - 0.52 * u - 0.1), "fist", out=1.2); b.hand(1, (0.40, -0.58, 0.95 - 0.52 * u - 0.1), "fist", out=1.2); b.talk(t, 0.30, d - 0.85, "flat", "scream"); b.face((-0.06, 0.06), 0.36, (0, 0), 0, 1.0 if d - 0.55 < t < d - 0.38 else 0.0); b.head(tilt=2 * math.sin(t * 9))
        for k, o in enumerate(gs):
            [o.hand(q, (0.44 * q, -0.1, 0.98 + 0.05 * math.sin(t * 15 + k)), "open", out=1.0) for q in (-1, 1)]; o.head(nod=-8, turn=14 * math.sin(t * 9 + k))
        for k, m in enumerate(M):
            m.rotation_euler = (0, R(14 * math.sin(t * 7 + k)), 0)
        cam((w * 0.4, -3.5 + 0.5 * ease(t / d), 1.90), (0, 0, 1.64), 38)
    return anim


TAGS = [("SURGEON: DAY 1", "doors", "nstare"), ("PILOT: DAY 1", "pilot", "land")]


def touch(f, t, sh, end):
    import cv2, numpy as np
    s = 0.0; k = next((n for n, (a, b) in sh.items() if a <= t < b), "")
    if k in ("race", "race2", "stopbed", "goahead"):
        s = 8.0
    elif k in ("cabin", "land", "pilot"):
        s = 5.0
    for q, amp in ((t - sh["out"][0] - 0.55, 14.0), (t - sh["out"][0] - 1.30, 22.0), (t - sh["gear"][0] - 0.62 * (sh["gear"][1] - sh["gear"][0]), 12.0)):
        if 0 <= q < 0.3:
            s = max(s, amp * (1 - q / 0.3))
    if s:
        f = cv2.warpAffine(f, np.float32([[1.03, 0, -16 + s * math.sin(t * 71)], [0, 1.03, -28 + s * math.cos(t * 59)]]), (1080, 1920), borderMode=cv2.BORDER_REFLECT)
    return f


BLUR = {"race", "race2"}
REST = {2: (0.0, 0.85), 3: (0.0, 0.10), 6: (0.0, 0.70), 11: (0.0, 0.35), 17: (0.0, 0.20), 19: (0.0, 0.45), 23: (0.15, 0.35), 24: (0.30, 0.0), 26: (0.0, 0.10), 28: (0.20, 0.75)}
SHOTS = [("lie", 0, 0.60, lie), ("doors", 0, 0.40, doors), ("school", 1, 1, school), ("tube", 2, 0.50, tube), ("nstare", 2, 0.50, nstare), ("patient", 3, 0.56, patient), ("flies", 3, 0.44, flies), ("nothim", 4, 1, nothim), ("hello", 5, 1, hello), ("bud", 6, 1, bud), ("awake", 7, 1, awake), ("steak", 8, 1, steak), ("feel", 9, 1, feel), ("gets", 10, 1, gets),
         ("opened", 11, 1, opened), ("need1", 12, 1, need1), ("yes1", 13, 1, yes1), ("need2", 14, 1, need2), ("yes2", 15, 1, yes2), ("losing", 16, 1, losing), ("here", 17, 1, here), ("louder", 18, 0.50, louder), ("gear", 18, 0.50, gear), ("race", 19, 0.55, race), ("race2", 19, 0.45, race2), ("stopbed", 20, 1, stopbed), ("goahead", 21, 1, goahead), ("out", 22, 1, out),
         ("finally", 23, 1, finally_), ("where", 24, 1, where), ("left", 25, 1, left), ("bill", 26, 0.52, bill), ("pilot", 26, 0.48, cockpit(False)), ("land", 27, 1, cockpit(True)), ("cabin", 28, 1, cabin)]
