"""You lied on your resume, 1: the crane, the long version (about 80 s). The scenes of crane.py plus the safety talk, the radio, the boss flying past, mom's call, the police and the lady from HR."""
from crane import *
import crane, kit

MOM = dict(skin="#EDB694", shirt="#E88BA8", vest=None, pants="#5B6B8C", boots="#C9A27A", hat=None, hair="#8A6A55", mustache=False, pony=True, mouth="grin", brow=(0.07, 0.04), lid=0.30)
COP = dict(skin="#D9A07C", shirt="#27407A", vest=None, pants="#1E2B4D", boots="#1A1A1E", hat="#1E2F5E", hair="#2A1D16", mustache=True, mouth="frown", brow=(-0.05, 0.05), lid=0.30, tie="#16203F")
HR = dict(skin="#B97F5C", shirt="#2FA08D", vest=None, pants="#39424F", boots="#22262E", hat=None, hair="#1E1512", mustache=False, pony=True, mouth="flat", brow=(0.05, 0.0), lid=0.42, wide=0.88)


def hairdo(g, col, bun=False):
    """a full head of hair with a side parting; bun = tied up on top"""
    ball((0, 0.07, 0.435), 0.348, col, g.neck, scale=(1.02, 1.0, 1.0)); ball((0.12, -0.13, 0.62), 0.17, col, g.neck, scale=(1.25, 0.85, 0.52), rot=(0, R(24), 0)); ball((-0.15, -0.12, 0.61), 0.14, col, g.neck, scale=(1.15, 0.85, 0.52), rot=(0, R(-34), 0))
    if bun:
        ball((0, 0.10, 0.83), 0.15, col, g.neck, scale=(1.1, 1, 0.85))
    for q in (-1, 1):
        ball((0.335 * q, -0.02, 0.225), 0.030, "#FFD21A", g.neck, rough=0.2)


def walkie(parent):
    r = empty((0, -0.09, 0.06), parent); rbox((0, 0, 0), (0.12, 0.08, 0.24), "#22262E", r, bevel=0.02); aim(rod(0.013, "#22262E", r), (0.035, 0, 0.10), (0.035, 0, 0.32)); rbox((0, -0.042, 0.05), (0.08, 0.01, 0.06), "#8FE36B", r, bevel=0.004, emit=0.5); return r


def phone(parent):
    r = empty((0, -0.08, 0.10), parent); rbox((0, 0, 0), (0.13, 0.03, 0.27), "#22262E", r, bevel=0.015); return r


def stop_button(loc, parent=None):
    """the big red emergency stop on its post"""
    r = empty(loc, parent); rbox((0, 0, 0.55), (0.10, 0.10, 1.1), "#59616E", r); rbox((0, 0, 1.20), (0.44, 0.20, 0.46), "#FFD21A", r, bevel=0.04); q = empty((0, -0.10, 1.16), r, rot=(R(90), 0, 0)); cyl((0, 0, 0.03), 0.09, 0.08, "#8E1A14", q, verts=28); ball((0, 0, 0.08), 0.145, "#F01E1E", q, scale=(1, 1, 0.55), rough=0.2, emit=0.25); text("STOP", (0, -0.108, 1.355), 0.10, "#C1121F", r, extrude=0.001); return r


# ------------------------------------------------------------------ the safety talk
def two_in_cab(bud):
    day(1.0, (45, 0, 20), 3.0); city(r0=26, n=60, z=-32, keep=lambda x, y: y > 0); cab(empty()); fill((0.5, -3.2, 1.9), (0, 0, 1.5), 125, 2.2); stop_button((0.04, 0.10, 0))
    w = Guy((-0.60, 0.15, 0), 16, **{**WORKER, "mouth": "flat", "lid": 0.12, "brow": (0.0, 0.06)}); g = Guy((0.64, 0.1, 0), -10, **{**KID, "bud": bud}); return w, g


def safety():
    w, g = two_in_cab(True)                                       # he has the earbud in: only her mouth moves
    def anim(t, d):
        w.talk(t, 0.0, d - 0.15); w.face((-0.02, 0.06), 0.15, (0.45, 0), 0, blink(t, 2.1)); w.head(nod=5 * math.sin(t * 7), turn=14); w.hand(1, (0.34, -0.36, 0.14 + 0.05 * math.sin(t * 8)), "open", rot=(10, 50, 0)); w.hand(-1, (-0.36, -0.30, 0.44 + 0.05 * math.sin(t * 8 + 1)), "open", rot=(0, -20, 0))
        q = bounce(t); s_ = math.sin(math.pi * beat(t)); g.hand(-1, (-0.36, -0.26, 0.50 + 0.10 * s_), "fist", out=1.2); g.hand(1, (0.38, -0.26, 0.50 - 0.10 * s_), "fist", out=1.2); g.mouth("grin"); g.face((0.10, 0.08), 0.98 if t < d * 0.62 else 0.50, (-0.4, 0), 0.4, 0); g.head(nod=12 * q, tilt=8 * s_); g.root.location.z = -0.03 * q; cam((0.02, -4.35 + 0.35 * ease(t / d), 1.80), (0.02, 0, 1.46), 38)
    return anim


def high2():
    a = crane.high(); w = Guy((0, 0, 0), 0, **{**WORKER, "mouth": "flat"}); c = next(o.parent for o in bpy.context.scene.objects if o.type == "EMPTY" and abs(o.location.y + 0.15) < 1e-4 and o.parent and abs(o.parent.location.x - 2.2) < 1e-4)
    w.root.parent = c; w.root.location = (-0.75, 0.2, 0); w.face((0, 0.05), 0.15, (0.6, 0)); w.head(turn=20)
    return a


def cool():
    w, g = two_in_cab(True)
    def anim(t, d):
        q = bounce(t); w.talk(t, 0.0, d); w.face((0.03, 0.05), 0.05, (0.45, 0), 0, 0); w.head(nod=8 * math.sin(t * 9), turn=14); w.hand(1, (0.34, -0.36, 0.14 + 0.08 * math.sin(t * 13)), "open", rot=(10, 50, 0)); w.hand(-1, (-0.40, -0.26, 0.62 + 0.08 * math.sin(t * 13 + 1)), "open", rot=(0, -20, 0))
        g.hand(1, (0.44, -0.40, 0.40 - 0.05 * q), "thumb"); g.hand(-1, (-0.36, -0.28, 0.18 - 0.04 * q)); g.talk(t, 0.05, d - 0.3, "grin", "scream"); g.face((0.085, 0.065), 0.55, (-0.3, 0), 0.5, blink(t, 2.4)); g.head(nod=11 * q, tilt=8 * math.sin(math.pi * beat(t) / 2)); g.root.location.z = -0.03 * q; cam((0.04, -3.95, 1.80), (0.04, 0, 1.48), 38)
    return anim


# ------------------------------------------------------------------ the radio
def listen():
    """her voice comes out of the boss's radio"""
    a = radio()
    def anim(t, d):
        a(t, d); b = a.boss; b.mouth("flat"); b.hand(1, (0.40, -0.24, 0.98), "fist", out=1.5); b.face((-0.03, 0.06), 0.42, (0.5, 0.2), 0, blink(t, 1.6)); b.head(nod=5 * math.sin(t * 5), tilt=8, turn=4); cam((0.04, -3.4 + 0.3 * t / d, 1.78), (0.08, 0, 1.56), 38)
    return anim


def radio():
    day(); city(r0=34, keep=lambda x, y: y > 10); site(); mast(30, x=5.2, y=16, w=0.6); P, door = potty((1.05, 1.9, 0)); door.rotation_euler = (0, 0, R(-100)); b = Guy((-0.35, 0, 0), 10, **BOSS); walkie(b.arms[1]["hd"]); n = empty((-0.40, -0.10, 0.22), b.body, rot=(0, R(70), 0)); aim(rod(0.055, "#F1EDE2", n), (0, -0.28, 0), (0, 0.28, 0))
    def anim(t, d):
        b.hand(1, (0.24, -0.46, 0.74), "fist", out=1.2); b.hand(-1, (-0.36, -0.26, 0.16)); b.talk(t, 0.05, d - 0.2, "frown", "scream"); b.face((-0.04, 0.05), 0.35, (0.1, 0.5), 0, blink(t, 3)); b.head(nod=-8 + 4 * math.sin(t * 9), turn=4); cam((-0.02, -3.9 + 0.3 * t / d, 1.70), (0.05, 0, 1.46), 38)
    anim.boss = b; return anim


def radio_kid():
    g = in_cab(); walkie(g.arms[1]["hd"])
    def anim(t, d):
        q = bounce(t); g.hand(1, (0.27, -0.42, 0.74), "fist", out=1.2); g.hand(-1, (-0.44, -0.26, 0.30), "open", rot=(0, -50, 0)); v = ease((t - d + 0.35) / 0.12); g.talk(t, 0.05, d - 0.35, "grin", "scream"); g.face((0.02 + 0.06 * v, 0.07), 0.36, (0.1, 0), 0.3, blink(t, 1.9)); g.head(nod=5 * q, tilt=5, turn=4); cam((0, -2.9, 1.80), (0, 0, 1.58), 40)
    return anim


# ------------------------------------------------------------------ YOU! ARE! FIRED!
PASS = (0.3, 1.2, 2.09)                                     # seconds into the shot: the middle of each word (set from the recording)


def flying_boss(y=4.2, z=-0.35):
    S = empty((20, y, z)); P, door = potty((0, 0, 0), S); chain(50, empty((0, 0, 2.62), P)); b = in_potty(P); show(b.paper, False); door.rotation_euler = (0, 0, R(-118)); return S, P, b


def flyby():
    g = in_cab(-0.42); g.root.location.z = -0.32; W = spin_world(); S, P, b = flying_boss()
    def anim(t, d):
        W.rotation_euler = (0, 0, R(-300 * t)); k = min(range(3), key=lambda i: abs(t - PASS[i])); u = (t - PASS[k]) / 0.40; S.location.x = 0.62 + 1.0 * u + 4.6 * u ** 5 if abs(u) < 1.6 else 20; S.rotation_euler = (0, R(-14 + 6 * math.sin(t * 9)), 0)
        b.mouth("scream" if abs(u) < 0.75 else "frown"); b.face((-0.07, 0.06), 0.05, (-0.35, 0), 0, 0); b.head(nod=-6 + 8 * math.sin(t * 17), turn=-8 * u); b.hand(-1, (-0.38, -0.55, 0.52), "fist", out=1.0); b.hand(1, (0.50, -0.42, 0.66 + 0.1 * math.sin(t * 16)), "fist", out=1.0)
        q = bounce(t); s_ = math.sin(math.pi * beat(t)); g.hand(-1, (-0.44, -0.24, 0.62 + 0.16 * s_), "fist", out=1.2); g.hand(1, (0.42, -0.24, 0.62 - 0.16 * s_), "fist", out=1.2); g.mouth("grin"); g.face((0.10, 0.08), 0.98, (0, 0), 0, 0); g.head(nod=9 * q, tilt=9 * s_); cam((0.05, -3.5, 1.95), (0.10, 0, 1.55), 44)
    return anim


def puzzle():
    g = in_cab(-0.42); g.root.location.z = -0.32; W = spin_world()
    def anim(t, d):
        W.rotation_euler = (0, 0, R(-300 * t)); u = snap(t / 0.14); g.hand(1, (0.44, -0.2, 0.1)); g.hand(-1, (-0.44, -0.2, 0.1)); g.mouth("flat"); g.face((0.10, 0.02), 0.22, (0.95 * u, 0.2), 0, 0); g.head(turn=34 * u, tilt=8); cam((0.05, -3.5, 1.95), (0.10, 0, 1.55), 44)
    return anim


def hired():
    g = in_cab(); W = spin_world()
    def anim(t, d):
        W.rotation_euler = (0, 0, R(-420 * t)); v = snap((t - d * 0.50) / 0.18); g.talk(t, 0.05, d - 0.25, "grin", "scream"); j = abs(math.sin(t * 10)) * v
        g.hand(-1, Vector((-0.24, -0.42, 0.42)).lerp(Vector((-0.46, -0.14, 1.05)), v), "open" if v < 0.4 else "fist", out=1.3); g.hand(1, Vector((0.24, -0.42, 0.42)).lerp(Vector((0.46, -0.14, 1.05)), v), "open" if v < 0.4 else "fist", out=1.3); g.face((0.12, 0.09), 0.05, (0, 0.1), 0.3, 0); g.head(nod=-6 * v, tilt=6 * math.sin(t * 9)); g.root.location.z = 0.07 * j; cam((0, -3.1 + 0.3 * ease(t / d), 1.80), (0, 0, 1.62), 40)
    return anim


# ------------------------------------------------------------------ mom
def kitchen(worry):
    def build():
        world("#FFE9CF", 0.62); fill((1.4, -3.2, 2.8), (0, 0, 1.4), 105, 1.6, "#FFF0DC"); lamp((-1.6, 0.6, 2.7), 60, "#FFD9A0", 0.6); box((0, 2.0, 2), (10, 0.2, 6), "#F4C9A8"); box((0, 0, -0.05), (10, 10, 0.1), "#B98B66")
        rbox((0, 1.62, 0.52), (6, 0.7, 1.04), "#7FB5B0", bevel=0.03); rbox((0, 1.58, 1.07), (6.1, 0.82, 0.08), "#F6F1E6", bevel=0.02); rbox((1.35, 1.55, 1.15), (0.9, 0.75, 2.3), "#EFF3F5", bevel=0.10); rbox((1.05, 1.14, 1.5), (0.05, 0.05, 0.6), "#AEB8C2", bevel=0.02)
        rbox((-0.95, 1.88, 2.15), (1.15, 0.06, 1.05), "#FFFFFF", bevel=0.03); box((-0.95, 1.84, 2.15), (1.0, 0.04, 0.9), "#9AD6F2", emit=0.7); box((-0.95, 1.81, 2.15), (0.05, 0.04, 0.9), "#FFFFFF"); [rbox((-1.50 + 1.1 * k, 1.76, 2.12), (0.26, 0.07, 1.25), "#E2637A", bevel=0.03) for k in (0, 1)]; aim(rod(0.025, "#FFFFFF"), (-1.75, 1.76, 2.78), (-0.15, 1.76, 2.78))
        heart(empty((1.35, 1.13, 1.95)), 0.0, 0.16, "#E2452F"); pc = empty((1.55, 1.15, 1.55)); rbox((0, 0, 0), (0.32, 0.02, 0.38), "#FFFFFF", pc, bevel=0.005); ball((0, -0.015, 0.02), 0.09, KID["skin"], pc, scale=(1, 0.2, 1)); ball((0, -0.012, 0.09), 0.10, KID["hair"], pc, scale=(1, 0.2, 0.6)); ball((0, -0.012, -0.12), 0.09, KID["shirt"], pc, scale=(1.2, 0.2, 0.6))
        m = Guy((0, 0, 0), 6, **MOM); hairdo(m, MOM["hair"], True); phone(m.arms[1]["hd"]); cu = empty((0, -0.12, 0.02), m.arms[-1]["hd"]); cyl((0, 0, 0), 0.075, 0.17, "#FFFFFF", cu, verts=24); torus((-0.095, 0, 0), 0.05, 0.016, "#FFFFFF", cu, rot=(R(90), 0, 0), major=16, minor=6)
        def anim(t, d):
            m.hand(1, (0.42, -0.12, 0.92), "fist", out=1.5); m.hand(-1, (-0.36, -0.40, 0.36), "fist"); cu.rotation_euler = (0, 0, 0)
            if worry:
                m.talk(t, 0.05, d - 0.2, "flat", "scream"); m.face((0.11, 0.0), 0.05, (0.5, 0.1), 0, blink(t, 2.4)); m.head(turn=8, tilt=10); cam((0, -2.9 + 0.35 * ease(t / d), 1.72), (0, 0, 1.55), 40)
            else:
                m.talk(t, 0.05, d - 0.2, "grin", "scream"); m.face((0.07, 0.04), 0.32, (-0.1, 0.1), 0, blink(t, 2.0)); m.head(nod=3 * math.sin(t * 5), tilt=8 + 3 * math.sin(t * 3)); cam((0, -3.5 + 0.2 * t / d, 1.72), (0, 0, 1.50), 40)
        return anim
    build.__name__ = "mom2" if worry else "mom"
    return build


def calling(second):
    def build():
        g = in_cab(-0.20); W = spin_world(); S, P, b = flying_boss(4.4, 0.2); ph = phone(g.arms[-1]["hd"]); lamp((-0.7, -0.9, 1.4), 6, "#BFE3FF", 0.2)
        def anim(t, d):
            W.rotation_euler = (0, 0, R(-420 * t)); u = (t - d * (0.42 if not second else 0.30)) / (d * 0.45); S.location.x = 0.7 + 1.1 * u + 4.8 * u ** 3; S.rotation_euler = (R(170 * u) if second else 0, R(-22 + 200 * u * second), 0); b.talk(t, 0, d, "scream", "scream"); b.hand(1, (0.52, -0.35, 0.95), "open", out=1.0); b.hand(-1, (-0.52, -0.35, 0.95), "open", out=1.0); b.face((0.09, 0.02), 0.0, (0, 0), 0, 0)
            g.hand(-1, (-0.29, -0.44, 0.52), "fist", out=1.2); g.talk(t, 0.05, d - 0.25, "grin", "scream")
            if second:
                g.hand(1, (0.42, -0.36, 0.42), "open", rot=(0, 40 + 8 * math.sin(t * 9), 0)); g.face((0.09, 0.07), 0.38, (-0.35, 0), 0.4, blink(t, 1.7)); g.head(nod=4 * math.sin(t * 7), tilt=7)
            else:
                g.hand(1, (0.40, -0.40, 0.30 + 0.45 * ease((t - d * 0.40) / 0.4)), "open", rot=(0, 10, 0)); g.face((0.09, 0.07), 0.36, (-0.45, -0.1), 0.4, blink(t, 1.9)); g.head(nod=5 * math.sin(t * 7), tilt=-6)
            cam((0.05, -3.5, 1.85), (0.06, 0, 1.56), 42)
        return anim
    build.__name__ = "call2" if second else "call"
    return build


# ------------------------------------------------------------------ the police
def cop():
    day(); city(r0=34, keep=lambda x, y: y > 10); site(); c = Guy((0.12, 0, 0), -6, **COP); ball((0.17, -0.30, 0.46), 0.05, "#FFD21A", c.body, scale=(1, 0.4, 1.1), rough=0.2); ball((0, -0.345, 0.10), 0.055, "#FFD21A", c.hat, scale=(1, 0.4, 1), rough=0.2)
    m = empty((0, 0, 0), c.body); L.cone((0, 0, 0), 0.05, 0.20, 0.40, "#FFFFFF", m, verts=28); torus((0, 0, 0.20), 0.20, 0.022, "#E2452F", m, major=28, minor=8); m.rotation_mode = "QUATERNION"; m.location = (-0.10, -0.58, 0.97); m.rotation_quaternion = Vector((-0.45, -1.0, 0.42)).to_track_quat("Z", "Y")
    v = empty((-0.55, 3.1, 0)); rbox((0, 0, 0.62), (3.9, 1.5, 0.75), "#F4F6F8", v, bevel=0.16); rbox((0, -0.02, 0.60), (3.92, 1.53, 0.24), "#2A4FA0", v, bevel=0.04); rbox((0.1, 0, 1.22), (2.1, 1.35, 0.62), "#F4F6F8", v, bevel=0.18); rbox((0.1, -0.03, 1.24), (1.8, 1.36, 0.36), "#38506E", v, bevel=0.06); text("POLICE", (0, -0.80, 0.60), 0.24, "#FFFFFF", v, extrude=0.001)
    for x in (-1.2, 1.2):
        o = cyl((x, -0.70, 0.34), 0.34, 0.22, "#1A1A1E", v, verts=28); o.rotation_euler = (R(90), 0, 0)
    red = [rbox((-0.25, 0, 1.63), (0.42, 0.3, 0.17), "#FF2A2A", v, bevel=0.05, emit=e) for e in (0.1, 7.0)]; blu = [rbox((0.42, 0, 1.63), (0.42, 0.3, 0.17), "#2A5BFF", v, bevel=0.05, emit=e) for e in (0.1, 7.0)]
    def anim(t, d):
        on = int(t * 6) % 2; show(red[0], not on); show(red[1], on); show(blu[0], on); show(blu[1], not on)
        c.hand(-1, (-0.12, -0.42, 0.80), "fist", out=1.6); c.hand(1, (0.46, -0.36, 0.72 + 0.05 * math.sin(t * 13)), "open", rot=(-14, 10, 0), out=1.2); c.talk(t, 0.0, d - 0.15, "frown", "scream"); c.face((-0.05, 0.05), 0.25, (-0.2, 0.7), 0, blink(t, 3)); c.head(nod=-13 + 3 * math.sin(t * 11), turn=-8); cam((0, -3.9 + 0.35 * t / d, 1.35), (0, 0, 1.50), 40)
    return anim


def where():
    """he looks for a bird. It sits right behind him"""
    g = in_cab(-0.22); W = spin_world(); c = empty((0.78, 1.18, 1.20)); crane_bird(c); c.scale = (1.75,) * 3
    def anim(t, d):
        W.rotation_euler = (0, 0, R(-420 * t)); g.talk(t, 0.05, d - 0.45, "grin", "scream"); seq = ((-0.9, 0.3), (-0.6, 0.7), (-0.95, 0.0), (0.0, 0.8), (-0.9, 0.5)); k = min(4, int(t / d * 5)); g.face((0.13, 0.09), 0.0, seq[k], 0, 0); g.head(turn=-36 * abs(seq[k][0]), nod=-8 * seq[k][1], tilt=5)
        g.hand(-1, (-0.40, -0.40, 0.98), "open", rot=(0, 60, 0), out=1.5); g.hand(1, (0.42, -0.2, 0.05)); c.rotation_euler = (0, R(5 * math.sin(t * 6)), R(180 if t < d * 0.55 else 0)); c.location.z = 1.20 + 0.03 * abs(math.sin(t * 6)); cam((0.07, -3.45, 1.85), (0.07, 0, 1.56), 42)
    return anim


# ------------------------------------------------------------------ HR
def on_site():
    day(); city(r0=36, keep=lambda x, y: y > 12); site(); mast(30, x=-5.6, y=15, w=0.7); h = Guy((-0.60, 0, 0), 20, **HR); hairdo(h, HR["hair"]); g = Guy((0.62, 0.05, 0), -14, **KID); b = empty((0, 0, 0), h.body); rbox((0, 0, 0), (0.40, 0.03, 0.52), "#8A5A32", b, bevel=0.015); rbox((0, -0.02, -0.02), (0.34, 0.01, 0.44), "#FFFFFF", b, bevel=0.004); rbox((0, -0.03, 0.23), (0.14, 0.03, 0.06), "#AEB8C2", b, bevel=0.01); b.location = (-0.12, -0.46, 0.34); b.rotation_euler = (R(-28), 0, R(-10))
    rbox((0.15, -0.285, 0.46), (0.15, 0.02, 0.10), "#FFFFFF", h.body, bevel=0.008); text("HR", (0.15, -0.30, 0.46), 0.075, "#1B1F27", h.body, extrude=0.001); h.hand(-1, (-0.32, -0.42, 0.24)); return h, g


def hr():
    h, g = on_site()
    def anim(t, d):
        h.talk(t, 0.0, d - 0.2); h.face((0.075, 0.0), 0.32, (0.5, 0), 0, blink(t, 1.8)); h.head(turn=16, tilt=8, nod=3 * math.sin(t * 5)); h.hand(1, (0.34, -0.42, 0.42), "open", rot=(0, 40, 0)); g.hand(1, (0.38, -0.1, 0)); g.hand(-1, (-0.36, -0.1, 0)); g.mouth("grin"); g.face((0.075, 0.055), 0.36, (-0.5, 0), 0.5, blink(t, 2.2)); g.head(tilt=6 * math.sin(t * 2), turn=-10); cam((-0.05 + 0.05 * t / d, -4.3, 1.72), (0.0, 0, 1.46), 39)
    return anim


def LAND(d):
    return d - 1.25                                              # the porta potty comes back this many seconds into the shot


def letgo2():
    h, g = on_site(); P, door = potty((0.02, 5.0, 0)); b2 = in_potty(P); dust = [ball((0, 0, 0), 0.42 + 0.14 * (k % 3), "#EFD9B4", seg=14, emit=0.12, rough=1.0) for k in range(18)]
    def anim(t, d):
        k = LAND(d); q = t - k; u = snap(t / 0.2) * (1 - ease((q - 0.10) / 0.2)); P.location.z = max(0.0, -34 * q) if q < 0 else 0.0; show(P, q > -0.5); P.rotation_euler = (0, R(9 * ease(q / 0.05)) + R(5 * math.sin(q * 40) * math.exp(-q * 8)) if q > 0 else R(-14), 0); door.rotation_euler = (0, 0, R(-105 * ease(q / 0.12)) if q > 0 else 0)
        b2.face((0.08, 0.02), 0.25, (0, 0.3), 1.6, 0); b2.mouth("flat"); b2.head(tilt=9 * math.sin(t * 5), nod=-4);
        hop = 0.12 * math.sin(math.pi * min(1, max(0, q) / 0.20)); h.root.location.z = g.root.location.z = hop
        for i, o in enumerate(dust):
            v = max(0.0, q); r = 0.9 + 3.6 * (1 - math.exp(-4 * v)); a = i * 0.349; s = 0.001 if q <= 0 else (0.7 + 1.2 * v) * max(0.0, 1 - v / 1.3); o.location = (0.1 + r * math.cos(a) * (1 + 0.2 * (i % 3)), 4.9 + r * math.sin(a) * 0.6, 0.25 + 0.7 * v); o.scale = (max(0.001, s),) * 3
        g.hand(1, Vector((0.38, -0.1, 0.0)).lerp(Vector((0.44, -0.10, 1.10)), u), "open" if u > 0.5 else "fist", out=1.4); g.hand(-1, (-0.36, -0.2, 0.05)); g.talk(t, 0.05, k - 0.30, "grin", "scream"); s = q > 0.12; g.face((0.09, 0.07), 0.30 if not s else 0.36, (-0.4, 0.1), 0.45, blink(t, 2.0)); g.head(turn=-12, tilt=5, nod=3 * math.sin(t * 6))
        h.hand(1, (0.32, -0.36, 0.30)); w = 1 if q > 0.05 else 0; h.mouth("scream" if w else "flat"); h.face((0.10, 0.03) if w else (0.04, 0.0), 0.0 if w else 0.30, (0.9 * w, 0.1) if w else (0.5, 0.3 * u), 0, 0); h.head(turn=16 + 26 * w); z = 0.05 * math.sin(t * 60) * math.exp(-max(0, q) * 7) * (q > 0); cam((-0.02 + z, -4.3, 1.72 + z), (0.0 + z, 0, 1.50 + z), 39)
    return anim


TAGS = [("CRANE OPERATOR: DAY 1", "high", "safety"), ("SURGEON: DAY 1", "monday", "monday2")]


def touch(f, t, sh, end):
    """camera shake while the crane spins, stronger when things hit; the lights go out at the end"""
    import cv2, numpy as np
    s = 0.0; k = next((n for n, (a, b) in sh.items() if a <= t < b), "")
    if k in ("helicopter", "riding", "screaming", "dontlet"):
        s = 9.0
    elif k in ("vibing", "heard", "flyby", "puzzle", "hired", "call", "call2", "where"):
        s = 4.0
    q = t - sh["boss_in_it"][0] - 0.42
    if 0 <= q < 0.33:
        s = 14.0 * (1 - q / 0.33)
    q = t - sh["letgo2"][0] - LAND(sh["letgo2"][1] - sh["letgo2"][0])
    if 0 <= q < 0.45:
        s = 24.0 * (1 - q / 0.45)
    if s:
        f = cv2.warpAffine(f, np.float32([[1.03, 0, -16 + s * math.sin(t * 71)], [0, 1.03, -28 + s * math.cos(t * 59)]]), (1080, 1920), borderMode=cv2.BORDER_REFLECT)
    m = sh["monday2"][0] + (UNPLUG + 0.02) * (sh["monday2"][1] - sh["monday2"][0])
    return (f * (0.10 if t > m + 0.08 else 0.45)).astype(np.uint8) if t >= m else f


BLUR = {"riding", "helicopter", "flies", "vibing", "heard"}
REST = {3: (0.0, 0.70), 4: (0.0, 0.95), 6: (0.0, 0.10), 7: (0.12, 0.10), 9: (0.0, 0.30), 12: (0.05, 0.40), 13: (0.0, 0.10), 14: (0.0, 0.30), 16: (0.0, 0.75), 17: (0.0, 0.05), 24: (0.0, 0.35), 26: (0.0, 0.75), 30: (0.95, 0.45), 32: (0.0, 1.40), 34: (0.0, 1.0)}
SHOTS = [("lie", 0, 1, lie), ("rejected", 1, 0.52, rejected), ("interview", 1, 0.48, interview), ("ask", 2, 1, ask), ("birds", 3, 0.70, birds), ("stare", 3, 0.30, stare), ("high", 4, 0.36, high2), ("earbud", 4, 0.64, earbud), ("safety", 5, 1, safety), ("cool", 6, 1, cool), ("listen", 7, 1, listen), ("radio", 8, 1, radio), ("radio_kid", 9, 1, radio_kid),
         ("pretty", 10, 1, pretty), ("comes_up", 11, 1, comes_up), ("boss_in_it", 12, 1, boss_in_it), ("putdown", 13, 1, putdown), ("thanks", 14, 0.60, thanks), ("wave", 14, 0.40, wave), ("searching", 15, 0.46, searching), ("faster", 15, 0.54, faster), ("helicopter", 16, 0.42, helicopter), ("riding", 16, 0.58, riding),
         ("flyby", 17, 1, flyby), ("puzzle", 18, 1, puzzle), ("hired", 19, 1, hired), ("screaming", 20, 0.48, screaming), ("vibing", 20, 0.52, vibing), ("mom", 21, 1, kitchen(False)), ("call", 22, 1, calling(False)), ("mom2", 23, 1, kitchen(True)), ("call2", 24, 1, calling(True)), ("cop", 25, 1, cop), ("where", 26, 1, where),
         ("dontlet", 27, 1, dontlet), ("heard", 28, 1, heard), ("let_go", 29, 0.42, let_go), ("flies", 29, 0.58, flies), ("airout", 30, 1, airout), ("hr", 31, 1, hr), ("letgo2", 32, 1, letgo2), ("monday", 33, 1, hospital()), ("monday2", 34, 1, hospital(True))]
