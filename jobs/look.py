"""The second look of the cartoons (Brett, 1/1/2027): big round heads, sleepy shiny eyes, tiny noses, stubby arms, warm evening light, blurred background. Our own people.
Bean has the same handles as kit.Guy (hand, mouth, talk, face, head), only other proportions: feet 0, hips 0.42, neck 0.88, top of the head about 1.95. People face -Y."""
import math, random
import bmesh
from kit import *
from kit import L

CORAL, TEAL, NAVY, CREAM = "#D9694F", "#1F4F56", "#141433", "#FFE2B0"


def sky(low="#F08A5D", high="#1B1B46", k=0.55, mid="#8A4A7A"):
    """evening: a gradient all around"""
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; n.clear(); o, b, r, s, g = [n.new(x) for x in ("ShaderNodeOutputWorld", "ShaderNodeBackground", "ShaderNodeValToRGB", "ShaderNodeSeparateXYZ", "ShaderNodeTexCoord")]
    l.new(g.outputs["Generated"], s.inputs[0]); l.new(s.outputs["Z"], r.inputs[0]); l.new(r.outputs[0], b.inputs[0]); l.new(b.outputs[0], o.inputs[0]); b.inputs[1].default_value = k; e = r.color_ramp.elements
    e[0].position, e[0].color = 0.0, (*L.hexc(low), 1); e[1].position, e[1].color = 0.62, (*L.hexc(high), 1); m = e.new(0.24); m.color = (*L.hexc(mid), 1)


def light(loc, at, power, size=1.5, col="#FFE0B8"):
    bpy.ops.object.light_add(type="AREA", location=loc); o = bpy.context.object; o.data.energy = power; o.data.size = size; o.data.color = L.hexc(col); o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o


def cam2(loc, at, lens=35, f=None, focus=None):
    """camera with a soft background; f = how soft (small = softer)"""
    c = cam(loc, at, lens); c.data.dof.use_dof = f is not None
    if f is not None:
        c.data.dof.focus_distance = focus if focus is not None else (Vector(loc) - Vector((at[0], min(0.0, at[1]), at[2]))).length - 0.3; c.data.dof.aperture_fstop = f
    return c


def half(r, color, parent, up=True, rough=0.5, seg=28):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=18, radius=r); o = bpy.context.object; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[v for v in b.verts if (v.co.z < -0.002 if up else v.co.z > 0.002)], context="VERTS"); b.to_mesh(o.data); b.free(); L._finish(o, color, parent, rough, smooth=True); return o


def tint(c, t, k):
    a, b = [[int(x.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)] for x in (c, t)]; return "#" + "".join("%02X" % round(p + (q - p) * k) for p, q in zip(a, b))


class Bean:
    def __init__(self, loc=(0, 0, 0), rot=0, skin="#F0BC98", shirt="#6B46C1", pants="#33406B", shoes="#F7F4EE", hair="#4A2A18", legs=True, sleeve=None, s=1.0, lid=0.46, brow=(0.02, 0.0), iris="#3A1E16", redeye=0.5, mouth="flat", fat=1.0, head=1.0):
        self.skin = skin; self.hair = hair; self.root = r = empty(loc, rot=(0, 0, R(rot))); r.scale = (s,) * 3; self.body = b = empty((0, 0, 0.42), r); self.legs_ = {}
        for q in (-1, 1):
            a = empty((0.145 * q, 0, 0.04), b); self.legs_[q] = a; aim(rod(0.115, pants, a), (0, 0, 0.02), (0, 0, -0.34)); ball((0, -0.055, -0.375), 0.135, shoes, a, scale=(0.92, 1.35, 0.66)); show(a, legs)
        ball((0, 0, 0.06), 0.265 * fat, pants, b, scale=(1.05, 0.90, 0.66)); ball((0, 0, 0.24), 0.315 * fat, shirt, b, scale=(1.0, 0.86, 1.02)); ball((0, 0, 0.405), 0.20, shirt, b, scale=(1.05, 0.9, 0.7))
        self.neck = n = empty((0, 0, 0.47), b); H = self.H = empty((0, 0, 0), n); H.scale = (head,) * 3; ball((0, 0, 0.50), 0.56, skin, H, scale=(1.03, 0.96, 0.98), seg=40, rough=0.42)
        for q in (-1, 1):
            ball((0.565 * q, 0.03, 0.42), 0.095, skin, H, scale=(0.5, 0.9, 1.1))
        ball((0, -0.555, 0.385), 0.055, tint(skin, "#E0705A", 0.35), H, scale=(1.15, 0.9, 0.95), rough=0.35)
        self.eyes, self.pup, self.up, self.dn, self.brows = [], [], [], [], []
        lidc = tint(skin, "#C86A78", 0.38 * redeye + 0.08)
        for q in (-1, 1):
            e = empty((0.222 * q, -0.440, 0.555), H, rot=(R(-3), 0, R(25 * q))); self.eyes.append(e); ball((0, 0, 0), 0.172, tint("#FFFFFF", "#F2A6A6", 0.30 * redeye), e, scale=(1.0, 0.52, 1.02), rough=0.12, seg=32)
            p = empty((0, 0, 0), e); self.pup.append(p); ball((0, -0.072, 0), 0.094, iris, p, scale=(1, 0.26, 1), rough=0.08, seg=28); ball((0, -0.086, 0), 0.062, "#0B0709", p, scale=(1, 0.24, 1), rough=0.06, seg=24)
            for x, z, k in ((0.034, 0.040, 0.019), (0.006, 0.052, 0.0095), (0.050, 0.012, 0.0085), (-0.036, -0.040, 0.011)):
                ball((x, -0.100, z), k, "#FFFFFF", p, scale=(1, 0.3, 1), emit=1.6, seg=12)
            for up, st in ((True, self.up), (False, self.dn)):
                z = empty((0, 0, 0), e); z.scale = (1.045, 0.60, 1.07); l = empty((0, 0, 0), z); half(0.178, lidc, l, up); st.append(l)
            w = empty((0.222 * q, -0.500, 0.800), H, rot=(0, 0, R(22 * q))); P = [(-0.135, 0.02, -0.014), (-0.05, -0.004, 0.012), (0.05, -0.004, 0.012), (0.135, 0.02, -0.014)]; [aim(rod(0.034, hair, w), a, c) for a, c in zip(P, P[1:])]; [ball(a, 0.034, hair, w, seg=14) for a in P]; self.brows.append(w)
        self.mouths = {}
        def Y(x, z):
            return -math.sqrt(max(0.02, 0.300 - (x / 1.03) ** 2 - ((z - 0.46) / 1.0) ** 2))
        def line_(pts, k, r_=0.013, c="#6A1E26"):
            [aim(rod(r_, c, k), (x, Y(x, z) - 0.004, z), (x1, Y(x1, z1) - 0.004, z1)) for (x, z), (x1, z1) in zip(pts, pts[1:])]
        g = empty((0, 0, 0), H); self.mouths["flat"] = g; line_([(-0.085, 0.215), (-0.03, 0.208), (0.03, 0.210), (0.095, 0.226)], g)
        g = empty((0, 0, 0), H); self.mouths["smirk"] = g; line_([(-0.10, 0.205), (-0.04, 0.190), (0.03, 0.190), (0.09, 0.212), (0.135, 0.250)], g)
        g = empty((0, 0, 0), H); self.mouths["frown"] = g; line_([(-0.105, 0.180), (-0.05, 0.212), (0.0, 0.222), (0.05, 0.212), (0.105, 0.180)], g)
        for n_, w_, h_ in (("talk", 0.100, 0.065), ("scream", 0.175, 0.175), ("grin", 0.215, 0.110)):
            g = empty((0, 0, 0), H); self.mouths[n_] = g; z = 0.200 if n_ != "scream" else 0.170; m = empty((0, Y(0, z) + 0.022, z), g, rot=(R(26), 0, 0)); ball((0, 0, 0), 1.0, "#4A0F1A", m, scale=(w_, 0.050, h_), seg=28, rough=0.5)
            if n_ != "talk":
                ball((0, -0.016, h_ * 0.62), 1.0, "#FFFFFF", m, scale=(w_ * 0.74, 0.040, h_ * 0.26), seg=20, rough=0.25); ball((0, -0.014, -h_ * 0.52), 1.0, "#E0596B", m, scale=(w_ * 0.58, 0.042, h_ * 0.36), seg=20, rough=0.35)
        self.arms = {}; sl = sleeve or shirt
        for q in (-1, 1):
            up, lo = rod(0.083, sl, b), rod(0.070, skin if sleeve is None else sl, b, r2=0.066); el = ball((0, 0, 0), 0.080, sl, b); ball((0.235 * q * fat, 0, 0.375), 0.100, shirt, b); hd = empty((0, 0, 0), b); ball((0, 0, 0), 0.098, skin, hd, scale=(0.95, 0.85, 1.0)); fg, fist, th = [empty((0, 0, 0), hd) for _ in range(3)]
            for k in range(3):
                a = (-0.055 + 0.055 * k, 0, 0.05), (-0.082 + 0.082 * k, 0, 0.150); aim(rod(0.036, skin, fg), *a); ball(a[1], 0.036, skin, fg, seg=14); ball((-0.05 + 0.05 * k, -0.078, 0.0), 0.036, tint(skin, "#8A4030", 0.10), fist, scale=(0.9, 1, 1.6), seg=14)
            aim(rod(0.037, skin, th), (0, 0, 0.03), (0, 0, 0.145)); ball((0, 0, 0.145), 0.037, skin, th, seg=14); self.arms[q] = dict(up=up, lo=lo, el=el, sh=Vector((0.245 * q * fat, 0, 0.375)), hd=hd, fg=fg, fist=fist, th=th); self.hand(q, (0.42 * q, -0.05, 0.03))
        self.mouth(mouth); self.face(brow, lid)

    def hand(self, q, to, kind="fist", rot=(0, 0, 0), out=0.5):
        a = self.arms[q]; s, t = a["sh"], Vector(to); A, B = 0.235, 0.225; d = t - s; n = min(d.length, A + B - 0.004); d.normalize(); t = s + d * n; x = (A * A - B * B + n * n) / (2 * n); h = math.sqrt(max(0.0, A * A - x * x)); pole = Vector((q * out, 0.25, -1.0)); pole = pole - d * pole.dot(d); pole.normalize(); e = s + d * x + pole * h
        aim(a["up"], s, e); aim(a["lo"], e, t); a["el"].location = e; a["hd"].location = t; a["hd"].rotation_euler = [R(v) for v in rot]; show(a["fg"], kind == "open"); show(a["fist"], kind != "open"); show(a["th"], kind in ("thumb", "open")); a["th"].rotation_euler = (0, R(-75 * q), 0) if kind == "open" else (0, 0, 0); return t

    def mouth(self, k):
        k = {"sly": "smirk"}.get(k, k); [show(o, n == k) for n, o in self.mouths.items()]

    def talk(self, t, a, b, shut="flat", open_="talk"):
        self.mouth(open_ if a < t < b and math.sin((t - a) * 2 * math.pi * 4.3) > -0.25 else shut)

    def face(self, brow=(0.0, 0.0), lid=0.46, look=(0, 0), blink=0.0, low=0.10):
        """brow = (inner, outer) up; lid 0 = wide open .. 1 = shut; look = (right, up) in -1..1; low = the lower lid"""
        l = max(lid, blink)
        for k, q in enumerate((-1, 1)):
            self.pup[k].location = (0.062 * look[0], 0.022 * abs(look[0]), 0.060 * look[1] - 0.010); self.pup[k].scale = (0.001 if l > 0.93 else 1.0,) * 3; self.up[k].rotation_euler = (R(-72 + 142 * l), R(-5 * q * (1 - blink)), 0); self.dn[k].rotation_euler = (R(66 - 100 * max(low, 0.5 * blink)), 0, 0)
            w = self.brows[k]; w.location.z = 0.795 + (brow[0] + brow[1]) / 2 - 0.05 * min(l, 0.7); w.rotation_euler = (0, R(math.degrees(math.atan2((brow[0] - brow[1]) * q, 0.27))), R(22 * q))

    def head(self, nod=0, turn=0, tilt=0):
        self.neck.rotation_euler = (R(nod), R(tilt), R(turn))

    def step(self, l, r):
        """legs forward / back in degrees"""
        self.legs_[-1].rotation_euler = (R(-l), 0, 0); self.legs_[1].rotation_euler = (R(-r), 0, 0)


# ------------------------------------------------------------------ our people
def curls(g, seed=4, n=70, size=(0.095, 0.135)):
    """big loose curls"""
    rn = random.Random(seed)
    for k in range(n):
        z = 1 - (k + 0.5) / n * 1.02; a = 2.39996 * k; q = math.sqrt(max(0, 1 - z * z)); x, y = q * math.cos(a), q * math.sin(a)
        if y < -0.25 and z < 0.62:
            continue
        ball((0.545 * x, 0.02 + 0.53 * y, 0.53 + 0.53 * z), rn.uniform(*size), tint(g.hair, "#9A5A30", rn.uniform(0, 0.25)), g.H, seg=16, rough=0.5)


def mullet(g):
    """the friend: a smooth black cap, a fringe of points, long at the back"""
    o = half(0.600, g.hair, g.H); o.location = (0, 0.035, 0.560); o.scale = (1.02, 0.97, 0.92); o.rotation_euler = (R(-17), 0, 0)
    g.fringe = []
    for x, z, a in ((-0.36, 0.93, 34), (-0.22, 0.985, 20), (-0.07, 1.005, 6), (0.08, 1.0, -8), (0.23, 0.975, -22), (0.37, 0.92, -36)):
        g.fringe.append(ball((x, -0.395 + 0.75 * x * x, z), 0.095, g.hair, g.H, scale=(1.0, 0.6, 1.15), rot=(0, R(a), 0), seg=16))
    for k in range(7):
        x = -0.36 + 0.12 * k; ball((x, 0.44 - 0.5 * x * x, 0.10), 0.13, g.hair, g.H, scale=(0.8, 0.7, 1.9), seg=16)
    for q in (-1, 1):
        [ball((q * (0.030 + 0.034 * i), -0.545 + 0.010 * i, 0.292 - 0.006 * i), 0.024, g.hair, g.H, scale=(1.4, 0.6, 0.62), seg=12) for i in range(3)]


def shades(g, up=True, col="#FF3FA4"):
    z, y = (1.125, -0.27) if up else (0.555, -0.575); r = empty((0, y, z), g.H, rot=(R(-52 if up else 0), 0, 0))
    for q in (-1, 1):
        e = empty((0.215 * q, 0.0, 0), r, rot=(0, 0, R(16 * q))); ball((0, 0, 0), 0.172, col, e, scale=(1.08, 0.30, 0.82), rough=0.12); ball((0, -0.030, 0), 0.142, "#1A1026", e, scale=(1.08, 0.28, 0.82), rough=0.04)
    aim(rod(0.022, col, r), (-0.06, -0.03, 0.02), (0.06, -0.03, 0.02)); return r


PAL_ = dict(skin="#C98358", shirt="#B8E04A", pants="#2E3A78", hair="#1E1620", lid=0.40, redeye=0.25)
KID2 = dict(skin="#F3BF9C", shirt="#6B46C1", sleeve="#6B46C1", pants="#9AA1B5", hair="#5A3018", lid=0.52, redeye=0.75)
GRAN2 = dict(skin="#F6CDB4", shirt="#A98BD8", sleeve="#A98BD8", pants="#4E3F7A", hair="#CFCBE2", lid=0.34, redeye=0.05, shoes="#D64545")
MOM2 = dict(skin="#D79A74", shirt="#F07A7A", pants="#3A4A78", hair="#6A3A24", lid=0.25, redeye=0.05)
COP2 = dict(skin="#8E5B3C", shirt="#2C4A8A", sleeve="#2C4A8A", pants="#1C2A52", hair="#17110F", lid=0.42, redeye=0.1, shoes="#15151A", fat=1.12)


def pal(loc=(0, 0, 0), rot=0, sun_=True, **k):
    g = Bean(loc, rot, **{**PAL_, **k}); mullet(g); g.sh = shades(g) if sun_ else None; g.bowl = None; return g


def kid(loc=(0, 0, 0), rot=0, **k):
    g = Bean(loc, rot, **{**KID2, **k}); curls(g); torus((0, 0.03, 0.425), 0.205, 0.070, g_ := KID2["shirt"], g.body, rot=(R(-8), 0, 0), major=28, minor=10).scale = (1.1, 1.0, 0.8); [aim(rod(0.014, "#F4F4F4", g.body), (0.07 * q, -0.235, 0.38), (0.085 * q, -0.290, 0.20)) for q in (-1, 1)]; return g


def granny(loc=(0, 0, 0), rot=0, band=False, **k):
    g = Bean(loc, rot, **{**GRAN2, **k}); o = half(0.600, g.hair, g.H); o.location = (0, 0.045, 0.580); o.scale = (1.0, 0.96, 0.84); o.rotation_euler = (R(-24), 0, 0); ball((0, 0.10, 1.16), 0.215, g.hair, g.H); rn = random.Random(2)
    for k_ in range(9):
        a = R(200 + 140 * k_ / 8); ball((0.52 * math.cos(a), 0.06 + 0.52 * math.sin(a), 0.90 - 0.05 * abs(k_ - 4) * 0.6), 0.115, g.hair, g.H, seg=16)
    for q in (-1, 1):
        torus((0.222 * q, -0.560, 0.545), 0.190, 0.020, "#5B3FA8", g.H, rot=(R(90), 0, R(16 * q)), major=36, minor=8)
    aim(rod(0.020, "#5B3FA8", g.H), (-0.045, -0.60, 0.57), (0.045, -0.60, 0.57)); [ball((0.205 * math.cos(a), -0.02 + 0.215 * math.sin(a), 0.445), 0.030, "#FFF6E8", g.body, seg=12, rough=0.2) for a in [math.pi + math.pi * i / 10 for i in range(11)]]
    if band:
        torus((0, 0.02, 0.90), 0.505, 0.050, "#E2352F", g.H, rot=(R(10), 0, 0), major=40, minor=10).scale = (1, 1, 1.5)
    return g


def mama(loc=(0, 0, 0), rot=0, **k):
    g = Bean(loc, rot, **{**MOM2, **k}); o = half(0.605, g.hair, g.H); o.location = (0, 0.05, 0.555); o.scale = (1.03, 0.97, 0.90); o.rotation_euler = (R(-22), 0, 0); [ball((0.53 * q, 0.06, 0.34), 0.16, g.hair, g.H, scale=(0.75, 1.1, 2.0)) for q in (-1, 1)]; ball((0, 0.30, 0.30), 0.42, g.hair, g.H, scale=(1.1, 0.7, 1.1)); return g


def officer(loc=(0, 0, 0), rot=0, **k):
    g = Bean(loc, rot, **{**COP2, **k}); o = half(0.600, "#17254D", g.H); o.location = (0, 0.03, 0.70); o.scale = (1.0, 0.98, 0.72); torus((0, 0.02, 0.72), 0.575, 0.045, "#0E1733", g.H, major=40, minor=8); ball((0, -0.50, 0.700), 0.36, "#0E1733", g.H, scale=(1.05, 0.75, 0.13), rough=0.2); ball((0, -0.545, 0.86), 0.075, "#F5C518", g.H, scale=(1, 0.4, 1.2), rough=0.2); ball((0.13, -0.285, 0.30), 0.05, "#F5C518", g.body, scale=(1, 0.4, 1.2), rough=0.2); [ball((0.060 * q, -0.545, 0.285), 0.072, g.hair, g.H, scale=(1.3, 0.5, 0.62), rot=(0, R(14 * q), 0)) for q in (-1, 1)]; return g


def extra(loc, rot=0, k=0, **kw):
    """somebody in the crowd"""
    P = (dict(skin="#F3C7A4", shirt="#D94F8C", hair="#8A3A5A"), dict(skin="#8E5B3C", shirt="#F0B429", hair="#1C1410"), dict(skin="#E3AE88", shirt="#3FA7A0", hair="#C9742A"), dict(skin="#C98F68", shirt="#4A6FD8", hair="#2A1810"), dict(skin="#F0C8A8", shirt="#E8603C", hair="#D9B25A"), dict(skin="#6B4430", shirt="#8ED14F", hair="#111111"))[k % 6]
    g = Bean(loc, rot, **{**P, "pants": ("#2E3A78", "#4A4A5A", "#5A3A78")[k % 3], "lid": 0.3, "redeye": 0.1, **kw}); k % 2 and curls(g, k, 46, (0.10, 0.14))
    if k % 2 == 0:
        o = half(0.598, g.hair, g.H); o.location = (0, 0.04, 0.58); o.scale = (1.02, 0.97, 0.88); o.rotation_euler = (R(-20), 0, 0)
    return g


# ------------------------------------------------------------------ places
def planks(y0=-6, y1=7, col=CORAL, w=1.15, n=11):
    for k in range(-(n // 2), n // 2 + 1):
        rbox((k * w, (y0 + y1) / 2, -0.05), (w - 0.035, y1 - y0, 0.1), tint(col, "#8A3A3A", 0.10 * ((k * 7) % 3)), bevel=0.02, rough=0.45)


def bulbs(a, b, n=9, sag=0.5, cols=("#FFD27A", "#FF9A6A", "#8FE0C8")):
    """a string of lights"""
    a, b = Vector(a), Vector(b); P = [a.lerp(b, k / n) - Vector((0, 0, sag * 4 * (k / n) * (1 - k / n))) for k in range(n + 1)]
    for p, q in zip(P, P[1:]):
        aim(rod(0.012, "#1A1A2A"), p, q)
    for k, p in enumerate(P[1:-1]):
        ball(p - Vector((0, 0, 0.07)), 0.065, cols[k % len(cols)], emit=5.0, seg=12)


def house2(y=6.2, x=0.0, w=9.5):
    """the back of mom's house, windows lit"""
    H_ = empty((x, y, 0)); rbox((0, 0, 1.7), (w, 1.6, 3.4), "#3C6A70", H_, bevel=0.03); [rbox((0, -0.82, 0.35 + 0.42 * k), (w, 0.03, 0.03), "#2C545A", H_, bevel=0.005) for k in range(8)]; rbox((0, -0.55, 3.62), (w + 0.8, 2.2, 0.20), "#7A3B46", H_, rot=(R(24), 0, 0), bevel=0.04)
    for q in (-3.3, -1.4, 3.2):
        rbox((q, -0.84, 1.95), (1.25, 0.08, 1.35), "#F3E3C4", H_, bevel=0.02); box((q, -0.89, 1.95), (1.05, 0.03, 1.15), "#FFC873", H_, emit=1.6); [box((q, -0.91, 1.95), s, "#F3E3C4", H_) for s in ((0.06, 0.02, 1.15), (1.05, 0.02, 0.06))]
    rbox((1.15, -0.84, 1.15), (1.15, 0.08, 2.3), "#E2A23C", H_, bevel=0.03); ball((1.52, -0.92, 1.1), 0.06, CREAM, H_); return H_


def fence2(y=4.2, x0=-9, x1=9, skip=None, col="#8A5A6A"):
    for k in range(int((x1 - x0) / 0.5)):
        x = x0 + 0.5 * k
        if skip and skip[0] < x < skip[1]:
            continue
        o = flat([(-0.21, 0), (0.21, 0), (0.21, 1.15), (0, 1.35), (-0.21, 1.15)], tint(col, "#4A2A4A", 0.25 * (k % 2)), None, thick=0.06); o.location = (x, y, 0)


def evening(key=(-2.6, -3.4, 3.6), p=270, rim=True):
    """the usual light: warm lamp from the front left, teal from behind, a little pink"""
    sky(); light(key, (0, 0, 1.1), p, 1.6, "#FFD9A8"); light((3.2, -2.6, 1.8), (0, 0, 1.1), 60, 2.2, "#FF9AA8")
    if rim:
        light((2.6, 2.6, 3.0), (0, 0, 1.3), 170, 1.2, "#6FE0E8"); light((-3.0, 2.4, 2.6), (0, 0, 1.2), 90, 1.2, "#B58CFF")


def yard2(house=True, lights=True, **k):
    evening(**k); planks(); box((0, 20, -0.08), (60, 40, 0.1), "#35523C")
    if house:
        house2()
    fence2(skip=(-9, 9) if house else None)
    for x, y, s in ((-4.6, 4.9, 1.5), (4.9, 5.2, 1.8)):
        cyl((x, y, 0.8), 0.14, 1.6, "#5A3A3A", verts=12); [ball((x + dx * s, y, 1.9 + dz * s), 0.55 * s, "#2F6A58", seg=18) for dx, dz in ((0, 0.3), (0.35, 0), (-0.35, 0.02))]
    if lights:
        bulbs((-3.6, 2.4, 3.0), (3.6, 2.6, 3.2), 11, 0.35); bulbs((-4.5, 3.6, 3.6), (4.2, 3.4, 2.9), 12, 0.3)
