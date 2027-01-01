"""Your best friend is an influencer now: what every episode shares. The same friend as in reta.py (skinny, proud little moustache) in his creator shirt, the street he lives in, his props.
He copies a kind of channel, never a real person, name or logo."""
from bits import *
import kit
from gym import cloud, KIDG
from reta import PAL

PINK = "#FF3FA4"
KID_ = lambda: Guy(**KIDG)
SWEAT = "#9ADCF7"


def star(loc=(0, 0, 0), rot=0, shirt="#F7F7FA", word="FAMOUS", bowl=False, shades=True, ink=PINK, **k):
    """the friend. bowl = the salad bowl he calls a helmet, shades = pink sunglasses pushed up into his hair"""
    g = Guy(loc, rot, **{**PAL, "shirt": shirt, "scrubs": shirt, "pants": "#3A4FA0", "wide": 0.84, **k}); n = g.neck
    if not k.get("bandage"):
        hairdo(g, PAL["hair"])
    for q in (-1, 1):
        [ball((q * (0.03 + 0.03 * i), -0.318 + 0.008 * i, 0.232 - 0.004 * i), 0.014, "#2A1B12", n, scale=(1.4, 0.6, 0.6)) for i in range(3)]
    if word:
        text(word, (0, -0.300, 0.40), 0.125 if len(word) < 7 else 0.098, ink, g.body, extrude=0.008)
    if shades and not bowl and not k.get("bandage"):
        for q in (-1, 1):
            ball((0.125 * q, -0.235, 0.655), 0.105, PINK, n, scale=(1.05, 0.45, 0.85), rough=0.1); ball((0.125 * q, -0.262, 0.655), 0.082, "#2B1B3A", n, scale=(1.05, 0.45, 0.85), rough=0.08)
        aim(rod(0.014, PINK, n), (-0.03, -0.275, 0.665), (0.03, -0.275, 0.665))
    g.bowl = None
    if bowl:
        h = empty((0, 0, 0), n); g.bowl = h; ball((0, 0.03, 0.57), 0.392, "#D5DCE4", h, scale=(1.05, 1.03, 0.80), rough=0.16); torus((0, 0.03, 0.565), 0.405, 0.026, "#F2F5F8", h, major=40, minor=10).scale = (1.02, 1.0, 1)
        for x, y, z, r, c in ((0.16, -0.34, 0.63, 0.10, "#6CC24A"), (0.27, -0.24, 0.66, 0.09, "#4FA63A"), (-0.24, -0.27, 0.64, 0.085, "#6CC24A"), (0.05, -0.37, 0.66, 0.055, "#E8402F")):
            ball((x, y, z), r, c, h, scale=(1.2, 0.4, 0.75), rot=(0, R(300 * x), 0))
    return g


def legs(g, pants="#3A4FA0", boots="#F4F4F6"):
    """legs that can move, for a person built with legs=False; returns f(left, right, knee_left, knee_right) in degrees, forward = plus"""
    L_ = []
    for q in (-1, 1):
        a = empty((0.135 * q, 0, 0.88), g.root); aim(rod(0.115, pants, a), (0, 0, 0.02), (0, 0, -0.40)); ball((0, 0, -0.40), 0.112, pants, a); b = empty((0, 0, -0.40), a); aim(rod(0.112, pants, b, r2=0.10), (0, 0, 0), (0, 0, -0.40)); rbox((0, -0.07, -0.43), (0.21, 0.40, 0.16), boots, b, bevel=0.07); L_.append((a, b))
    def f(l, r, kl=0.0, kr=0.0):
        for (a, b), v, k in zip(L_, (l, r), (kl, kr)):
            a.rotation_euler = (R(-v), 0, 0); b.rotation_euler = (R(k), 0, 0)
    return f


def bigphone(loc=(0, 0, 0), rot=(0, 0, 0), s=1.0):
    """a phone as tall as a person, its screen empty; things can be parented to it (front is -Y)"""
    r = empty(loc, rot=[R(v) for v in rot]); r.scale = (s,) * 3; rbox((0, 0.03, 0), (1.46, 0.12, 2.62), "#16161B", r, bevel=0.05, rough=0.25); box((0, -0.035, 0), (1.34, 0.01, 2.46), "#20263A", r); rbox((0, -0.05, 1.16), (0.30, 0.02, 0.06), "#16161B", r, bevel=0.008); return r


def handphone(parent, screen="#BFE6F2"):
    r = empty((0, -0.10, 0.12), parent); rbox((0, 0, 0), (0.17, 0.03, 0.33), "#22262E", r, bevel=0.015); box((0, 0.018, 0), (0.145, 0.006, 0.29), screen, r, emit=0.8); return r


def head_icon(parent, loc, s=1.0, skin="#D98A52", hair="#2A1B12", kid=False, shock=True):
    """a small flat-ish head for screens and posters"""
    r = empty(loc, parent); r.scale = (s,) * 3; ball((0, 0, 0), 0.30, skin, r, scale=(1, 0.25, 1.08)); ball((0, 0.02, 0.14), 0.32, hair, r, scale=(1.02, 0.22, 0.72)); [ball((0.11 * q, -0.07, 0.05), 0.085, "#FFFFFF", r, scale=(1, 0.3, 1.1)) for q in (-1, 1)]; [ball((0.11 * q, -0.095, 0.05), 0.030, "#15151A", r, scale=(1, 0.3, 1)) for q in (-1, 1)]; ball((0, -0.085, -0.03), 0.045, L._shade(skin, 0.85), r, scale=(1, 0.5, 0.9))
    if shock:
        ball((0, -0.07, -0.16), 0.075, "#5A1720", r, scale=(1, 0.3, 1.25))
    else:
        aim(rod(0.012, "#5A1720", r), (-0.07, -0.085, -0.15), (0.07, -0.085, -0.15))
    if kid:
        rn = random.Random(3); [ball((0.29 * math.cos(a), -0.02, 0.12 + 0.26 * math.sin(a)), rn.uniform(0.07, 0.10), hair, r, scale=(1, 0.4, 1), seg=14) for a in [0.05 + 3.0 * k / 11 for k in range(12)]]
    else:
        [ball((0.035 * q * i, -0.095, -0.075), 0.016, "#2A1B12", r, scale=(1.3, 0.5, 0.6)) for q in (-1, 1) for i in (1, 2)]
    return r


# ------------------------------------------------------------------ places
def picket(x, y, parent=None):
    o = flat([(-0.17, 0), (0.17, 0), (0.17, 1.06), (0, 1.27), (-0.17, 1.06)], "#FFFFFF", parent, thick=0.06); o.location = (x, y, 0); return o


def yard(house=True, fence=True, drive=True, energy=3.0):
    """his mom's front yard"""
    day(0.80, (48, 0, 30), energy); fill((1.4, -4.6, 2.6), (0, 0, 1.3), 120, 2.0, "#FFF3DF"); box((0, 20, -0.06), (90, 70, 0.1), "#7FC255")
    for k in range(5):
        box((-9 + 4.5 * k, 20, -0.008), (2.2, 70, 0.012), "#8ACB60")
    if drive:
        box((1.5, 0, 0.0), (3.4, 16, 0.02), "#C9CCD2"); [box((1.5, -5 + 2.6 * k, 0.012), (3.4, 0.04, 0.01), "#ABAFB7") for k in range(6)]
    if house:
        H_ = empty((0, 8.2, 0)); rbox((0, 0, 1.7), (9.0, 3.2, 3.4), "#F6DDA6", H_, bevel=0.03); [rbox((0, -1.62, 0.5 + 0.48 * k), (9.0, 0.03, 0.03), "#E5C98B", H_, bevel=0.005) for k in range(6)]
        for q in (-1, 1):
            rbox((0, -0.95 * q, 4.05), (9.7, 2.35, 0.16), "#C4553F", H_, rot=(R(33 * q), 0, 0), bevel=0.03)
        rbox((-2.5, -1.64, 1.15), (1.05, 0.08, 2.3), "#3F8FD0", H_, bevel=0.03); ball((-2.12, -1.72, 1.1), 0.06, "#FFD21A", H_); rbox((1.55, -1.64, 1.15), (3.1, 0.08, 2.2), "#FFFFFF", H_, bevel=0.03); [rbox((1.55, -1.70, 0.35 + 0.5 * k), (3.0, 0.04, 0.05), "#D7DCE2", H_, bevel=0.01) for k in range(4)]
        for x in (-3.8, -1.05, 3.9):
            rbox((x, -1.63, 1.9), (0.95, 0.07, 1.05), "#FFFFFF", H_, bevel=0.02); box((x, -1.67, 1.9), (0.80, 0.03, 0.90), "#9AD6F2", H_, emit=0.25); box((x, -1.69, 1.9), (0.05, 0.02, 0.90), "#FFFFFF", H_)
    if fence:
        for k in range(28):
            x = -9.0 + 0.66 * k
            if -0.4 < x < 3.4:
                continue
            picket(x, 4.6)
        for a, b in ((-9.2, -0.5), (3.5, 9.2)):
            box(((a + b) / 2, 4.66, 0.75), (b - a, 0.05, 0.10), "#E9EDF1"); box(((a + b) / 2, 4.66, 0.32), (b - a, 0.05, 0.10), "#E9EDF1")
    for x, y, s in ((-5.2, 6.0, 2.6), (6.3, 6.6, 3.0), (-9.5, 12, 3.6), (10.5, 13, 3.4)):
        L.tree((x, y, 0), s, "#4FA84A")
    for x, y, z in ((-3.6, 24, 9.5), (4.4, 26, 11.5)):
        c = cloud(x, y, z); c.scale = (4.2,) * 3


def bedroom():
    """his studio: a bedroom with a ring light"""
    world("#8C79D8", 0.42); fill((1.0, -4.0, 2.8), (0, 0, 1.3), 110, 1.6, "#FFF0E0"); box((0, 2.2, 2), (12, 0.2, 6), "#5B46A8"); box((0, 0, -0.05), (12, 12, 0.1), "#B98B66"); [box((-4 + 1.0 * k, 2.08, 2), (0.03, 0.02, 6), "#4E3B95") for k in range(9)]
    for z, c in ((3.25, PINK), (0.15, "#3FD0FF")):
        rbox((0, 2.06, z), (9, 0.05, 0.07), c, emit=5.0, bevel=0.01)
    L.bed((-1.75, 0.95, 0), 0, "#2F8FF0", 2.1, 1.3); p = empty((1.45, 2.05, 2.2)); rbox((0, 0, 0), (1.0, 0.04, 1.3), "#FFE14D", p, bevel=0.01); head_icon(p, (0, -0.05, 0.10), 1.0); text("ME", (0, -0.04, -0.47), 0.26, "#1B1F27", p, extrude=0.004)


def ringlight(loc, rot=0):
    """a ring light on a stand with a phone in it; shines at whoever stands in front (its -Y side)"""
    r = empty(loc, rot=(0, 0, R(rot))); torus((0, 0, 1.55), 0.36, 0.045, "#FFFFFF", r, rot=(R(90), 0, 0), major=40, minor=10); o = torus((0, -0.02, 1.55), 0.36, 0.034, "#FFF9EA", r, rot=(R(90), 0, 0), major=40, minor=10); o.data.materials.clear(); o.data.materials.append(L.mat("#FFF9EA", 0.5, 7.0)); aim(rod(0.025, "#22262E", r), (0, 0.02, 1.2), (0, 0.02, 0.5)); [aim(rod(0.02, "#22262E", r), (0, 0.02, 0.55), (0.34 * math.cos(a), 0.02 + 0.34 * math.sin(a), 0.0)) for a in (0.5, 2.6, 4.7)]; rbox((0, 0, 1.55), (0.20, 0.03, 0.40), "#22262E", r, bevel=0.015); return r


def speaker(parent, loc=(0, 0, 0), s=1.0):
    """a loudspeaker; returns it and its two cones (front = -Y)"""
    r = empty(loc, parent); r.scale = (s,) * 3; rbox((0, 0, 0), (0.62, 0.34, 0.44), "#22262E", r, bevel=0.06); aim(rod(0.022, "#C9CED6", r), (-0.20, 0, 0.29), (0.20, 0, 0.29)); [aim(rod(0.022, "#C9CED6", r), (0.20 * q, 0, 0.29), (0.20 * q, 0, 0.2)) for q in (-1, 1)]; cs = []
    for q in (-1, 1):
        torus((0.155 * q, -0.17, -0.02), 0.128, 0.020, PINK, r, rot=(R(90), 0, 0), major=28, minor=8); c = empty((0.155 * q, -0.165, -0.02), r); ball((0, 0, 0), 0.115, "#4A505C", c, scale=(1, 0.28, 1)); ball((0, -0.03, 0), 0.045, "#DDE3EA", c, scale=(1, 0.5, 1)); cs.append(c)
    return r, cs


def thump(cs, t, k=0.35):
    q = 1 - bounce(t)
    for c in cs:
        c.scale = (1 + 0.12 * k * q, 1 + 2.2 * k * q, 1 + 0.12 * k * q)


def trolley(parent=None):
    """a shopping cart. Rolls towards -Y, handle at the back"""
    r = empty((0, 0, 0), parent); M_ = "#D5DAE1"; W_ = []
    def wire(a, b, q=0.016, c=M_):
        aim(rod(q, c, r, verts=10), a, b)
    lo, hi = 0.50, 1.02
    for z, g_, q in ((hi, 0.0, 0.026), (0.76, 0.05, 0.016), (lo, 0.10, 0.022)):
        P = [(-0.48 + g_, -0.72 + g_, z), (0.48 - g_, -0.72 + g_, z), (0.48 - g_, 0.62 - g_, z), (-0.48 + g_, 0.62 - g_, z)]; [wire(a, b, q) for a, b in zip(P, P[1:] + P[:1])]
    for k in range(8):
        u = k / 7; wire((-0.48 + 0.96 * u, -0.72, hi), (-0.38 + 0.76 * u, -0.62, lo)); wire((-0.48 + 0.96 * u, 0.62, hi), (-0.38 + 0.76 * u, 0.52, lo))
    for k in range(1, 9):
        u = k / 9; [wire((0.48 * q, -0.72 + 1.34 * u, hi), (0.38 * q, -0.62 + 1.14 * u, lo)) for q in (-1, 1)]
    for k in range(6):
        x = -0.32 + 0.128 * k; wire((x, -0.62, lo), (x, 0.52, lo))
    for q in (-1, 1):
        wire((0.40 * q, -0.60, 0.20), (0.40 * q, 0.58, 0.20), 0.026); wire((0.40 * q, 0.58, 0.20), (0.45 * q, 0.72, 1.14), 0.026)
        for y in (-0.56, 0.54):
            o = cyl((0.40 * q, y, 0.10), 0.10, 0.07, "#22262E", r, verts=20); o.rotation_euler = (0, R(90), 0); W_.append(o); wire((0.40 * q, y, 0.20), (0.40 * q, y, 0.10), 0.02)
    o = aim(rod(0.042, "#E2352F", r), (-0.50, 0.73, 1.15), (0.50, 0.73, 1.15)); return r


def gator(loc=(0, 0, 0), rot=0, real=True):
    """an alligator, 2.6 long, head towards -Y. Returns root, upper jaw, lids"""
    r = empty(loc, rot=(0, 0, R(rot))); c, d, b = ("#5F8A3C", "#48702C", "#D9D39A") if real else ("#7CF03F", "#3FC02F", "#FFF27A"); ro = 0.55 if real else 0.10
    ball((0, 0.25, 0.26), 0.36, c, r, scale=(1.05, 1.9, 0.66), rough=ro); ball((0, 0.20, 0.17), 0.34, b, r, scale=(1.0, 1.9, 0.5), rough=ro)
    for k in range(6):
        ball((0, 1.00 + 0.19 * k, 0.24 - 0.01 * k), 0.22 - 0.032 * k, c, r, scale=(1, 1.2, 0.85), rough=ro)
    for q in (-1, 1):
        for y in (-0.15, 0.68):
            ball((0.40 * q, y, 0.12), 0.13, d, r, scale=(1.3, 1, 0.8), rough=ro); [ball((0.52 * q, y - 0.09 + 0.07 * k, 0.05), 0.045, d, r, rough=ro) for k in range(3)]
        for k in range(8):
            L.cone((0.11 * q, -0.15 + 0.17 * k, 0.49 - 0.018 * abs(k - 2)), 0.06, 0.0, 0.12, d, r, verts=6) if real else ball((0.11 * q, -0.15 + 0.17 * k, 0.48 - 0.018 * abs(k - 2)), 0.05, d, r, rough=ro)
    rbox((0, -0.95, 0.17), (0.40, 0.95, 0.10), b, r, bevel=0.05, rough=ro); j = empty((0, -0.46, 0.25), r); rbox((0, -0.50, 0.04), (0.43, 1.0, 0.14), c, j, bevel=0.06, rough=ro); ball((0, 0.0, 0.05), 0.24, c, j, scale=(1.05, 1.05, 0.8), rough=ro); [ball((0.08 * q, -0.97, 0.12), 0.05, d, j, rough=ro) for q in (-1, 1)]; lids = []
    for q in (-1, 1):
        for k in range(7):
            L.cone((0.185 * q, -0.15 - 0.125 * k, -0.05), 0.030, 0.0, 0.08, "#FFFFFF", j, verts=8, rot=(R(180), 0, 0)); L.cone((0.165 * q, -0.55 - 0.125 * k, 0.25), 0.026, 0.0, 0.07, "#FFFFFF", r, verts=8)
        e = empty((0.14 * q, -0.10, 0.25), j); ball((0, 0, 0), 0.105, c, e, rough=ro); ball((0, -0.045, 0.02), 0.085, "#FFF2A0" if real else "#FFFFFF", e, scale=(1, 0.7, 1), rough=0.2); ball((0, -0.105, 0.02), 0.035, "#15151A", e, scale=(0.45 if real else 1, 0.4, 1.3 if real else 1)); l = empty((0, 0, 0), e); bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.118); o = bpy.context.object
        import bmesh
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.002], context="VERTS"); bm.to_mesh(o.data); bm.free(); L._finish(o, d, l, 0.6, smooth=True); lids.append(l); l.rotation_euler = (R(-50), 0, 0)
    if not real:
        cyl((0.30, 0.9, 0.42), 0.05, 0.07, "#FFFFFF", r, verts=16); [torus((0, 0.05 + 0.45 * k, 0.26), 0.33, 0.012, "#3FC02F", r, rot=(R(90), 0, 0), major=28, minor=6) for k in range(2)]
    return r, j, lids


def ambulance(loc=(0, 0, 0)):
    """seen from behind (its back doors face -Y); returns root and the two doors"""
    r = empty(loc); W = "#FFFFFF"; rbox((0, 1.9, 1.62), (2.3, 3.6, 2.35), W, r, bevel=0.10); rbox((0, 0.09, 1.62), (2.02, 0.05, 2.05), "#39424F", r, bevel=0.02); rbox((0, 0.06, 0.95), (1.7, 0.08, 0.5), "#8FD0F0", r, bevel=0.05); rbox((0, 0.02, 0.38), (2.35, 0.5, 0.2), "#9AA6B2", r, bevel=0.04); box((0, 1.9, 1.25), (2.33, 3.62, 0.26), "#E2352F", r); rbox((0, 0.10, 2.92), (1.9, 0.10, 0.34), W, r, bevel=0.03); text("AMBULANCE", (0, 0.03, 2.92), 0.28, "#E2352F", r, extrude=0.004); ls = [rbox((0.55 * q, 0.35, 3.20), (0.62, 0.30, 0.22), c, r, bevel=0.06, emit=2.5) for q, c in ((-1, "#FF2A2A"), (1, "#2F6FFF"))]
    for q in (-1, 1):
        o = cyl((0.95 * q, 0.9, 0.42), 0.42, 0.30, "#1A1A1E", r, verts=32); o.rotation_euler = (0, R(90), 0)
    ds = []
    for q in (-1, 1):
        d = empty((1.02 * q, 0.03, 0.60), r); rbox((-0.51 * q, 0, 1.03), (1.0, 0.07, 2.06), W, d, bevel=0.03); rbox((-0.51 * q, -0.03, 0.66), (1.0, 0.04, 0.26), "#E2352F", d, bevel=0.01); rbox((-0.51 * q, -0.04, 1.50), (0.62, 0.02, 0.55), "#6F93AE", d, bevel=0.01); rbox((-0.92 * q, -0.06, 0.95), (0.05, 0.06, 0.28), "#22262E", d, bevel=0.01); ds.append((q, d))
    return r, ds, ls


def medic_ward():
    ward()
