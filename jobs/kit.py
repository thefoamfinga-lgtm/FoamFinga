"""3D cartoon kit for "You lied on your resume" (Blender's bpy, Cycles on CPU, no GPU needed). Original characters and designs.

A shot is a function that builds a scene and returns anim(t, d): it is called for every frame and moves things. People face -Y."""
import math, random, sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "blender"))
import lowpoly as L
from lowpoly import R, box, cyl, empty, gem, mat, text, torus, world, sun, lamp, fill

SKY = "#8FD3F4"


def ease(u):
    u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)


def snap(u):
    """fast, with a little overshoot"""
    u = max(0.0, min(1.0, u)); return 1 - math.cos(u * math.pi * 1.5) * (1 - u) ** 1.6 if u < 1 else 1.0


def smooth(o, bevel=0.0, seg=3):
    for p in o.data.polygons:
        p.use_smooth = True
    if bevel:
        m = o.modifiers.new("b", "BEVEL"); m.width = bevel; m.segments = seg; m.limit_method = "ANGLE"; m.harden_normals = True
    return o


def rbox(loc, size, color, parent=None, rot=(0, 0, 0), bevel=0.04, **k):
    """a box with round edges (real size, so the edges stay even)"""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); o = bpy.context.object
    o.data.transform(Matrix.Diagonal((*size, 1))); o.location = loc; o.rotation_euler = rot
    L._finish(o, color, parent, k.get("rough", 0.6), k.get("emit", 0.0))
    return smooth(o, min(bevel, min(size) * 0.45))


def ball(loc, r, color, parent=None, scale=(1, 1, 1), rough=0.5, emit=0.0, rot=(0, 0, 0), seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc, rotation=rot); o = bpy.context.object
    o.scale = scale; L._finish(o, color, parent, rough, emit, smooth=True); return o


def rod(r, color, parent=None, rough=0.6, r2=None, verts=20):
    """a unit rod along Z that aim() stretches between two points"""
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r if r2 is None else r2, depth=1); o = bpy.context.object
    L._finish(o, color, parent, rough, smooth=False)
    for p in o.data.polygons:
        p.use_smooth = len(p.vertices) == 4
    return o


def aim(o, a, b):
    a, b = Vector(a), Vector(b); d = b - a
    o.matrix_basis = Matrix.Translation((a + b) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, max(d.length, 1e-4), 1))
    return o


def flat(points, color, parent=None, y=0.0, thick=0.02, emit=0.0):
    """a flat cut-out in the X/Z plane"""
    n = len(points); vs = [(x, y - thick / 2, z) for x, z in points] + [(x, y + thick / 2, z) for x, z in points]
    fs = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    me = bpy.data.meshes.new("cut"); me.from_pydata(vs, [], fs); me.update()
    o = bpy.data.objects.new("cut", me); bpy.context.scene.collection.objects.link(o); L._finish(o, color, parent, 0.6, emit); return o


def show(o, on):
    for q in [o, *o.children_recursive]:
        q.hide_render = not on


def cam(loc=(0, -5, 1.5), at=(0, 0, 1.4), lens=35):
    c = bpy.context.scene.camera
    if c is None:
        bpy.ops.object.camera_add(); c = bpy.context.object; bpy.context.scene.camera = c
        c.data.clip_end = 900
    c.data.lens = lens; c.location = loc
    c.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return c


def day(strength=0.85, rot=(42, 0, 28), energy=3.4):
    world(SKY, strength); sun(rot, energy, "#FFF1D6", 4)


# ------------------------------------------------------------------ people
class Guy:
    """About 1.95 tall. Pivots: root (feet), body, neck. Hands go where hand() sends them."""

    def __init__(self, loc=(0, 0, 0), rot=0, skin="#F2B48C", shirt="#3E6FB0", vest="#FF7A1A", pants="#3C4A66", boots="#8A5A32", hat="#FFC928", hat_back=False, hair="#7A3E1D",
                 mustache=True, mouth="grin", brow=(0.05, 0.05), lid=0.45, look=(0, 0), tie=None, scrubs=False, bandage=False, derp=0.0, legs=True, s=1.0, wide=1.0, hoodie=False, pack=None, tassel=None, curls=False, bags=False, bud=False, pony=False):
        self.skin, self.shirt = skin, shirt
        self.root = empty(loc, rot=(0, 0, R(rot))); self.root.scale = (s,) * 3
        self.body = b = empty((0, 0, 0.86), self.root)
        if legs:
            for q in (-1, 1):
                aim(rod(0.115, pants, self.root), (0.13 * q, 0, 0.10), (0.14 * q, 0, 0.90)); rbox((0.14 * q, -0.06, 0.08), (0.21, 0.40, 0.17), boots, self.root, bevel=0.07)
        T_ = empty((0, 0, 0), b); T_.scale = (wide, wide, 1)
        ball((0, 0, 0.06), 0.27, pants, T_, scale=(1.05, 0.86, 0.72))
        ball((0, 0, 0.34), 0.33, shirt, T_, scale=(1.0, 0.84, 1.12))
        if scrubs:
            ball((0, 0, 0.330), 0.347, scrubs, T_, scale=(1.0, 0.86, 1.03))
        if vest:
            ball((0, 0, 0.345), 0.345, vest, T_, scale=(1.0, 0.86, 1.06))
            for x in () if pack else (-0.15, 0.15):
                torus((x * 0.92, 0, 0.36), 0.31, 0.030, "#F4FF5A", T_, rot=(0, R(90), 0), major=28, minor=8).scale = (1.12, 0.93, 1)
            torus((0, 0, 0.24), 0.332, 0.030, "#F4FF5A", T_, major=32, minor=8).scale = (1.0, 0.87, 1)
        if tie:
            flat([(-0.035, 0.0), (0.035, 0.0), (0.075, -0.34), (0, -0.42), (-0.075, -0.34)], tie, b, thick=0.03).location = (0, -0.305, 0.62)
        self.neck = n = empty((0, 0, 0.66), b)
        aim(rod(0.095, skin, n), (0, 0, -0.06), (0, 0, 0.12))
        ball((0, 0, 0.36), 0.315, skin, n, scale=(1.0, 0.94, 1.08)); ball((0, -0.03, 0.20), 0.235, skin, n, scale=(1.10, 0.98, 0.80))
        for q in (-1, 1):
            ball((0.315 * q, 0.02, 0.33), 0.075, skin, n, scale=(0.55, 0.9, 1.15))
        ball((0, -0.335, 0.315), 0.078, L._shade(skin, 0.90), n, scale=(1.05, 0.95, 0.92))
        if hair and not bandage:
            ball((0, 0.055, 0.385), 0.318, hair, n, scale=(1.03, 0.95, 1.0))
        self.eyes, self.pupils, self.lids, self.brows = [], [], [], []
        for q in (-1, 1):
            e = empty((0.118 * q, -0.245, 0.425), n); self.eyes.append(e)
            ball((0, 0, 0), 0.102, "#FFFFFF", e, scale=(0.96, 0.72, 1.06), rough=0.25)
            p = empty((0, 0, 0), e); ball((0, -0.066, 0), 0.040, "#15151A", p, scale=(1, 0.45, 1), rough=0.2); ball((0.013, -0.083, 0.014), 0.011, "#FFFFFF", p, emit=1.0); self.pupils.append(p)
            l = empty((0, 0, 0), e); l.scale = (0.98, 0.76, 1.06); l = empty((0, 0, 0), l); bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.110); o = bpy.context.object
            import bmesh
            bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.002], context="VERTS"); bm.to_mesh(o.data); bm.free()
            L._finish(o, L._shade(skin, 0.93), l, 0.6, smooth=True); self.lids.append(l)
            w = empty((0.118 * q, -0.318, 0.555), n); aim(rod(0.022, hair or "#3A2A1E", w), (-0.075, 0, 0), (0.075, 0, 0)); self.brows.append(w)
        self.mouths = {}
        M = empty((0, 0, 0), n)
        def arc(x0, x1, z, dip, k=12):
            return [(x0 + (x1 - x0) * i / k, z - dip * math.sin(math.pi * i / k)) for i in range(k + 1)]
        g = empty((0, 0, 0), M); self.mouths["grin"] = g                       # a wide open smile
        flat(arc(-0.150, 0.150, 0.205, 0.145), "#5A1720", g, y=-0.262, thick=0.05); flat(arc(-0.137, 0.137, 0.203, 0.052), "#FFFFFF", g, y=-0.290, thick=0.02); flat(arc(-0.06, 0.06, 0.092, -0.035), "#E8677A", g, y=-0.288, thick=0.02)
        g = empty((0, 0, 0), M); self.mouths["flat"] = g; aim(rod(0.014, "#5A1720", g), (-0.075, -0.268, 0.155), (0.075, -0.268, 0.155))
        g = empty((0, 0, 0), M); self.mouths["frown"] = g
        pts = arc(-0.095, 0.095, 0.130, -0.045, 6)
        for a, c in zip(pts, pts[1:]):
            aim(rod(0.015, "#5A1720", g), (a[0], -0.268, a[1]), (c[0], -0.268, c[1]))
        g = empty((0, 0, 0), M); self.mouths["scream"] = g; ball((0, -0.225, 0.125), 0.10, "#5A1720", g, scale=(0.95, 0.5, 1.35)); ball((0, -0.265, 0.070), 0.055, "#E8677A", g, scale=(1, 0.4, 0.6)); rbox((0, -0.272, 0.215), (0.12, 0.02, 0.032), "#FFFFFF", g, bevel=0.01)
        if mustache:
            for q in (-1, 1):
                ball((0.062 * q, -0.300, 0.232), 0.070, hair or "#8A8A8A", n, scale=(1.25, 0.55, 0.60), rot=(0, R(16 * q), 0))
        if bandage:
            ball((0, 0.02, 0.44), 0.325, "#F4F1EA", n, scale=(1.02, 0.96, 0.94))
            for z, a in ((0.52, 8), (0.60, -7)):
                torus((0, 0.01, z), 0.295, 0.022, "#DAD5C8", n, rot=(R(a), R(a), 0), major=28, minor=6)
            for q in (-1, 1):                                                     # eyes in front of the bandage
                self.eyes[(q + 1) // 2].location = (0.118 * q, -0.285, 0.405)
        self.hat = h = empty((0, 0.02, 0.580), n)
        if hat:
            bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=16, radius=0.352); o = bpy.context.object
            bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.002], context="VERTS"); bm.to_mesh(o.data); bm.free()
            o.scale = (1.02, 1.04, 0.86); L._finish(o, hat, h, 0.35, smooth=True)
            torus((0, 0, 0.004), 0.352, 0.022, hat, h, major=32, minor=8).scale = (1.03, 1.05, 1)
            q = 1 if hat_back else -1
            ball((0, 0.36 * q, -0.004), 0.20, hat, h, scale=(1.28, 0.78, 0.13), rough=0.35)
            for x in (-0.10, 0, 0.10):
                o = torus((x, 0, 0.0), 0.312 - abs(x) * 0.25, 0.017, L._shade(hat, 0.93), h, rot=(0, R(90), 0), major=36, minor=6); o.scale = (0.95, 1.05, 1)
                bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x > -0.03], context="VERTS"); bm.to_mesh(o.data); bm.free()
            h.rotation_euler = (R(-7 if not hat_back else -10), R(4), 0)
        if hoodie:                                                               # the hood behind the neck, two strings
            torus((0, 0.05, 0.63), 0.175, 0.068, shirt, b, rot=(R(-14), 0, 0), major=28, minor=10).scale = (1.0, 0.95, 0.9); ball((0, 0.21, 0.55), 0.17, shirt, b, scale=(1.1, 0.62, 0.95))
            for q in (-1, 1):
                aim(rod(0.013, "#F4F4F4", b), (0.055 * q, -0.185, 0.61), (0.065 * q, -0.315 * wide, 0.40)); ball((0.065 * q, -0.318 * wide, 0.40), 0.019, "#F4F4F4", b)
        if pack:
            rbox((0, 0.36 * wide + 0.03, 0.34), (0.46, 0.24, 0.58), pack, b, bevel=0.10); rbox((0, 0.36 * wide + 0.17, 0.24), (0.34, 0.10, 0.28), L._shade(pack, 0.85), b, bevel=0.05)
            for q in (-1, 1):
                torus((0.215 * wide * q, 0.02, 0.37), 0.300, 0.034, L._shade(pack, 0.85), b, rot=(0, R(90), 0), major=28, minor=8).scale = (1.0, 0.98 * wide + 0.06, 1)
        if curls:
            rn = random.Random(4)
            for k in range(26):                                                  # a messy ring that sticks out under any hat
                an = R(-58 + 296 * k / 25); ball((0.300 * math.cos(an), 0.02 + 0.285 * math.sin(an), 0.47 + rn.uniform(-0.05, 0.03) - (0.05 if math.sin(an) > 0.2 and hat else 0)), rn.uniform(0.070, 0.095), hair, n, seg=14)
            if not hat:
                for k in range(34):                                              # the top of his head
                    a_, h_ = 2.4 * k, (k + 0.5) / 34; q_ = math.sqrt(1 - h_ * h_); ball((0.27 * q_ * math.cos(a_), 0.03 + 0.26 * q_ * math.sin(a_), 0.47 + 0.24 * h_), rn.uniform(0.075, 0.10), hair, n, seg=14)
            for x, z in ((-0.20, 0.60), (-0.12, 0.625), (-0.04, 0.63), (0.05, 0.625), (0.13, 0.61), (0.205, 0.59), (-0.245, 0.56), (0.245, 0.55)):
                ball((x, -0.235 + 0.55 * x * x, z), 0.064, hair, n, seg=14)
        if bags:
            for q in (-1, 1):
                ball((0.120 * q, -0.243, 0.348), 0.084, L._shade(skin, 0.91), n, scale=(1.0, 0.60, 0.56))
        self.bud = bu = empty((-0.352, -0.035, 0.335), n)                          # a white earbud (no brand)
        ball((0, 0, 0), 0.052, "#FFFFFF", bu, scale=(0.75, 1, 1), rough=0.2); aim(rod(0.024, "#FFFFFF", bu, rough=0.2), (-0.012, -0.03, 0.0), (-0.012, -0.055, -0.155)); show(bu, bud)
        if pony:
            ball((0, 0.33, 0.40), 0.13, hair, n, scale=(0.9, 0.9, 1.0)); ball((0, 0.42, 0.24), 0.11, hair, n, scale=(0.8, 0.8, 1.7)); [ball((0.325 * q, 0.03, 0.27), 0.10, hair, n, scale=(0.75, 1.25, 2.5)) for q in (-1, 1)]
        self.tassel = None
        if tassel:                                                               # from his graduation cap; he moves it to every hat
            f = 1 if hat_back else -1; ts = empty((0.205, -0.275, 0.115), h); self.tassel = ts; ball((0, 0, 0), 0.030, tassel, ts); aim(rod(0.012, tassel, ts), (0, 0, 0), (0.075, -0.06, -0.17)); aim(rod(0.044, tassel, ts, r2=0.024), (0.075, -0.06, -0.33), (0.075, -0.06, -0.17)); ball((0.075, -0.06, -0.17), 0.030, L._shade(tassel, 0.8), ts)
        self.arms = {}
        for q in (-1, 1):
            up, lo = rod(0.082, shirt, b), rod(0.070, shirt if hoodie else skin, b, r2=0.062); el = ball((0, 0, 0), 0.080, shirt, b)
            sx = 0.30 * (0.35 + 0.65 * wide); sh = ball((sx * q, 0, 0.53), 0.105 * (0.4 + 0.6 * wide), shirt, b); hd = empty((0, 0, 0), b); ball((0, 0, 0), 0.098, skin, hd, scale=(0.92, 0.80, 1.05))
            fg = empty((0, 0, 0), hd); fist = empty((0, 0, 0), hd); th = empty((0, 0, 0), hd)
            for k in range(4):
                aim(rod(0.027, skin, fg), ((-0.06 + 0.04 * k), 0, 0.06), ((-0.082 + 0.055 * k), 0, 0.19)); ball((-0.082 + 0.055 * k, 0, 0.19), 0.027, skin, fg)
                ball((-0.055 + 0.037 * k, -0.075, 0.0), 0.030, L._shade(skin, 0.95), fist, scale=(0.8, 1, 1.9))
            aim(rod(0.032, skin, th), (0.0, 0, 0.05), (0, 0, 0.20)); ball((0, 0, 0.20), 0.033, skin, th)
            self.arms[q] = dict(up=up, lo=lo, el=el, sh=Vector((sx * q, 0, 0.53)), hd=hd, fg=fg, fist=fist, th=th)
            self.hand(q, (0.44 * q, -0.06, -0.02), "fist")
        self.mouth(mouth); self.face(brow, lid, look, derp)

    def hand(self, q, to, kind="fist", rot=(0, 0, 0), out=0.35):
        """q = -1 / 1 (left / right in the picture). to = in body space. kind = fist, open, thumb."""
        a = self.arms[q]; s, t = a["sh"], Vector(to); A, B = 0.31, 0.30
        d = t - s; n = min(d.length, A + B - 0.004); d.normalize(); t = s + d * n
        x = (A * A - B * B + n * n) / (2 * n); h = math.sqrt(max(0.0, A * A - x * x))
        pole = Vector((q * out, 0.25, -1.0)); pole = pole - d * pole.dot(d); pole.normalize()
        e = s + d * x + pole * h
        aim(a["up"], s, e); aim(a["lo"], e, t); a["el"].location = e; a["hd"].location = t; a["hd"].rotation_euler = [R(v) for v in rot]
        show(a["fg"], kind == "open"); show(a["fist"], kind != "open"); show(a["th"], kind in ("thumb", "open"))
        a["th"].rotation_euler = (0, R(-70 * q), 0) if kind == "open" else (0, 0, 0)
        return t

    def mouth(self, k):
        for n, o in self.mouths.items():
            show(o, n == k)

    def talk(self, t, a, b, shut="flat", open_="grin"):
        """flap the mouth between a and b seconds"""
        self.mouth(open_ if a < t < b and math.sin((t - a) * 2 * math.pi * 4.3) > -0.25 else shut)

    def face(self, brow=(0.05, 0.05), lid=0.45, look=(0, 0), derp=0.0, blink=0.0):
        """brow = (inner, outer) up. lid 0 = wide open .. 1 = shut. look = (right, up) in -1..1. derp = eyes drift apart."""
        for k, q in enumerate((-1, 1)):
            self.pupils[k].rotation_euler = (R(-24 * look[1]), 0, R(30 * look[0] + 14 * derp * q))
            l = max(lid, blink); self.pupils[k].scale = (0.001 if l > 0.85 else 1.0,) * 3; self.lids[k].rotation_euler = (R(-62 + 118 * l), 0, 0)
            w = self.brows[k]; w.location.z = 0.490 + (brow[0] + brow[1]) / 2; w.rotation_euler = (0, R(math.degrees(math.atan2((brow[0] - brow[1]) * q, 0.15))), 0)

    def head(self, nod=0, turn=0, tilt=0):
        self.neck.rotation_euler = (R(nod), R(tilt), R(turn))


SH, T0 = {}, 0.0                    # set by render.py: every shot's (start, end), and when the current one starts
BPM = 130.0


DROP = "helicopter"                 # the shot the drop of the song lands on


def beat(t, drop=None):
    """how many beats of the song have gone by, counted from its drop"""
    return (T0 + t - (SH[drop or DROP][0] if SH else 0.0)) * BPM / 60


def bounce(t):
    """0..1, down on every beat"""
    return abs(math.cos(math.pi * beat(t))) ** 1.5


def blink(t, every=2.3, off=0.9):
    u = (t + off) % every
    return 1.0 if u < 0.11 else 0.0


# the star of every episode: just out of college, broke, no idea. Same hoodie, backpack and graduation tassel in every job
KID = dict(skin="#F0BC98", shirt="#6B46C1", pants="#A7AEBB", boots="#F4F4F6", hair="#4A2A18", mustache=False, wide=0.80, hoodie=True, pack="#1FA39A", tassel="#E5304F", curls=True, bags=True, hat_back=True, derp=0.55, lid=0.36, brow=(0.075, 0.055), mouth="grin")
BOSS = dict(skin="#E79C7C", shirt="#F2F2F2", vest=None, pants="#2E3440", hat="#FFFFFF", hair="#4A4A4F", mouth="frown", brow=(-0.045, 0.045), lid=0.40, tie="#C62F3A")
WORKER = dict(skin="#C98F68", shirt="#D8447A", hair="#2A1810", mustache=False, pony=True, mouth="scream", brow=(0.09, 0.02), lid=0.0, wide=0.9)
CREW = [dict(skin="#8E5B3C", shirt="#D9D9D9", hair="#1C1410", mustache=False), dict(skin="#F0C8A8", shirt="#2F6FA8", hair="#C9A23A"), dict(skin="#C48A62", shirt="#2E9E6B", hair="#23170F", mustache=False), dict(skin="#5E3B27", shirt="#E2B33C", hair="#111", hat="#E2452F"),
        dict(skin="#E3AE88", shirt="#C8463C", hair="#6B4A2A", mustache=False, hat="#E2452F")]


# ------------------------------------------------------------------ things
def chain(n, parent=None, z0=0.0, col="#4C4F57"):
    for k in range(n):
        torus((0, 0, z0 + 0.11 * k), 0.055, 0.017, col, parent, rot=(R(90), 0, R(90 * (k % 2))), major=12, minor=6).scale = (1, 1.35, 1)


def potty(loc=(0, 0, 0), parent=None, inside=True):
    """A portable toilet. root = middle of the floor. Returns root, door (turn it round Z)."""
    r = empty(loc, parent); B, D, W = "#2F7FD8", "#2566B4", "#EDF2F7"
    rbox((0, 0, 0.06), (1.36, 1.36, 0.12), "#3A3F48", r)
    rbox((0, 0.62, 1.22), (1.28, 0.07, 2.2), B, r); rbox((-0.62, 0, 1.22), (0.07, 1.28, 2.2), B, r); rbox((0.62, 0, 1.22), (0.07, 1.28, 2.2), B, r)
    for q in (-1, 1):
        rbox((0.585 * q, -0.62, 1.22), (0.11, 0.08, 2.2), D, r)
        for z in (0.55, 0.85, 1.15):
            rbox((0.66 * q, 0, z), (0.03, 0.9, 0.09), D, r, bevel=0.012)
    rbox((0, 0, 2.38), (1.42, 1.42, 0.16), W, r, bevel=0.07); ball((0, 0, 2.42), 0.66, W, r, scale=(1, 1, 0.34)); cyl((0.45, 0.45, 2.62), 0.06, 0.5, "#C9D2DC", r, verts=16)
    if inside:
        rbox((0, 0.30, 0.36), (1.1, 0.56, 0.62), "#C9D2DC", r)
    d = empty((-0.53, -0.64, 0.16), r)
    rbox((0.53, 0, 1.06), (1.06, 0.06, 2.08), "#3E92EE", d); rbox((0.53, -0.035, 1.42), (0.62, 0.02, 0.42), W, d, bevel=0.01); text("MEN", (0.53, -0.05, 1.42), 0.27, "#2566B4", d); rbox((0.94, -0.05, 1.0), (0.06, 0.05, 0.22), "#1E2530", d, bevel=0.02)
    return r, d


def paper(lines, size=(0.62, 0.80), parent=None):
    r = empty((0, 0, 0), parent); box((0, 0, 0), (size[0], 0.012, size[1]), "#FFFFFF", r)
    for z, s, t, c in lines:
        text(t, (0, -0.012, z), s, c, r, extrude=0.001)
    return r


def lever(loc, col, parent=None, r=0.075, h=0.34, stick="#C8CDD6"):
    """a lever that turns round its foot"""
    p = empty(loc, parent); torus((0, 0, 0.0), 0.062, 0.022, "#22262E", p, major=16, minor=6); aim(rod(0.022, stick, p), (0, 0, 0), (0, 0, h)); ball((0, 0, h), r, col, p, rough=0.22); return p


def heart(parent, z, s=0.16, col="#FF5FA8"):
    pts = []
    for k in range(28):
        a = 2 * math.pi * k / 28; pts.append((s * 0.0625 * 16 * math.sin(a) ** 3, z + s * 0.0625 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))))
    o = flat(pts, col, parent, thick=0.09); smooth(o, 0.03, 3); return o


def mast(h, parent=None, x=0.0, y=0.0, w=0.75, col="#FFC21A", step=1.6):
    for a in (-1, 1):
        for b in (-1, 1):
            box((x + a * w, y + b * w, h / 2), (0.17, 0.17, h), col, parent)
    n = int(h / step)
    for k in range(n):
        z, q = k * step, 1 if k % 2 else -1
        for s in (-1, 1):
            aim(rod(0.055, col, parent, verts=6), (x - w * q, y + s * w, z), (x + w * q, y + s * w, z + step)); aim(rod(0.055, col, parent, verts=6), (x + s * w, y - w * q, z), (x + s * w, y + w * q, z + step))


def jib(parent, L1=26.0, L0=9.0, col="#FFC21A"):
    """arm along +X, counterweight along -X"""
    for y in (-0.5, 0.5):
        box(((L1 - L0) / 2, y, 0), (L1 + L0, 0.15, 0.15), col, parent)
    box((L1 / 2, 0, 0.95), (L1, 0.15, 0.15), col, parent)
    k, x = 0, 0.0
    while x < L1 - 1:
        for y in (-0.5, 0.5):
            aim(rod(0.045, col, parent, verts=6), (x, y, 0), (x + 0.9, 0, 0.95)); aim(rod(0.045, col, parent, verts=6), (x + 0.9, 0, 0.95), (x + 1.8, y, 0))
        x += 1.8
    rbox((-L0 + 1.4, 0, -0.7), (2.4, 1.5, 1.7), "#9AA0A8", parent, bevel=0.08)
    aim(rod(0.12, col, parent, verts=6), (0, 0, 0), (0, 0, 4.0))
    for x in (L1 * 0.62, -L0 + 1.2):
        aim(rod(0.035, "#3A3F48", parent, verts=6), (0, 0, 4.0), (x, 0, 0.9 if x > 0 else 0.1))


def city(seed=3, r0=26, r1=120, n=70, z=0.0, keep=lambda x, y: True):
    """toy blocks to the horizon"""
    rnd = random.Random(seed); cols = ("#F3D9B1", "#E9B7A0", "#BFD8E8", "#D7E3C4", "#E6E1EF", "#F7EBD0", "#C9D6E2")
    bpy.ops.mesh.primitive_plane_add(size=1600, location=(0, 0, z)); L._finish(bpy.context.object, "#9CCB7C")
    for k in range(n):
        a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(r0, r1); x, y = r * math.cos(a), r * math.sin(a)
        if not keep(x, y):
            continue
        w, d, h = rnd.uniform(5, 9), rnd.uniform(5, 9), rnd.choice((6, 9, 13, 18, 24)) * rnd.uniform(0.8, 1.2)
        c = rnd.choice(cols); box((x, y, z + h / 2), (w, d, h), c); box((x, y, z + h + 0.2), (w + 0.4, d + 0.4, 0.4), L._shade(c, 0.86))
        for i in range(int(h // 3)):
            box((x, y, z + 1.9 + 3 * i), (w + 0.06, d + 0.06, 1.0), "#6E8CA8")


def site(z=0.0):
    """dirt, cones, a building that is not finished"""
    cyl((0, 0, z + 0.02), 24, 0.06, "#D9B382", verts=40)
    for f in range(4):
        rbox((-13, 14, z + 0.2 + 3.4 * f), (12, 9, 0.4), "#C4C8CE", bevel=0.03)
        for x in (-18.3, -13, -7.7):
            for y in (10.3, 17.7):
                if f < 3:
                    box((x, y, z + 1.9 + 3.4 * f), (0.55, 0.55, 3.1), "#AEB4BC")
    for x, y in ((3.6, 2.2), (-4.2, 1.0), (5.4, -1.4), (-3.2, 5.5)):
        cone(x, y, z)


def cone(x, y, z=0.0, s=1.0, parent=None):
    r = empty((x, y, z), parent); r.scale = (s,) * 3; rbox((0, 0, 0.04), (0.56, 0.56, 0.08), "#FF6A1F", r); L.cone((0, 0, 0.42), 0.20, 0.05, 0.72, "#FF6A1F", r, verts=20); L.cone((0, 0, 0.44), 0.150, 0.105, 0.17, "#FFFFFF", r, verts=20)


def cab(parent=None):
    """The operator's cabin from inside: floor, frame and glass-less windows, open toward -Y and +Y. 2.6 wide."""
    Y, G = "#FFC21A", "#D99E0B"
    rbox((0, 0, -0.06), (2.7, 2.5, 0.12), "#4A505A", parent)
    for x in (-1.3, 1.3):
        for y in (-1.2, 1.2):
            rbox((x, y, 1.3), (0.13, 0.13, 2.7), Y, parent)
        rbox((x, 0, 0.38), (0.08, 2.4, 0.9), G, parent)
    rbox((0, 1.2, 0.38), (2.6, 0.08, 0.9), G, parent); rbox((0, 0, 2.70), (2.9, 2.7, 0.16), Y, parent, bevel=0.06)
