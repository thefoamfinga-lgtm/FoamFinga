"""Your best friend is an influencer: the stunts (second version, 1/1/2027). The narrator screams at YOU; nobody else says much. Nobody real, no logo of anybody.
The running joke: he quit as a lifeguard while people were still in the pool. He lands in it at the end, they are still there.
The song is the loudspeaker on the cart: it starts when he hits it, rolls away with him and drowns in the pool."""
from look import *
import kit
from influencer import trolley, speaker, thump, gator

kit.DROP = "ride"
NEON = "#FF3FA4"


def wob(t, k=1.0):
    return math.sin(t * 9 * k)


def phone2(parent, loc=(0, -0.09, 0.10), s=1.0, screen="#4FB4DC", rot=(0, 0, 0), on=0.45):
    r = empty(loc, parent, rot=[R(v) for v in rot]); r.scale = (s,) * 3; rbox((0, 0, 0), (0.24, 0.04, 0.44), "#1A1A22", r, bevel=0.025); box((0, -0.022, 0), (0.205, 0.006, 0.39), screen, r, emit=on); return r


def bowl2(g):
    """the salad bowl, with the salad"""
    [show(o, False) for o in g.fringe]; h0 = empty((0, 0.03, 0.075), g.H, rot=(R(-13), 0, 0)); h = empty((0, 0, 0), h0); o = half(0.620, "#D9DEE8", h, rough=0.22); o.location = (0, 0.01, 0.640); o.scale = (1.06, 1.05, 0.98); torus((0, 0.01, 0.650), 0.655, 0.038, "#F4F6FA", h, major=48, minor=10); rn = random.Random(3)
    for a, q in ((-70, 0), (-112, 1), (-48, 2), (-140, 0), (-92, 1), (-20, 0)):
        x, y = 0.625 * math.cos(R(a)), 0.625 * math.sin(R(a)); ball((x, y, 0.60 - 0.02 * q), 0.135, ("#6CC24A", "#4FA63A", "#8BD65C")[q], h, scale=(1.1, 0.40, 0.9), rot=(R(rn.uniform(-20, 20)), R(rn.uniform(-30, 30)), R(a + 90)), seg=16)
    ball((0.30, -0.58, 0.64), 0.075, "#E8402F", h, rough=0.2); ball((-0.30, -0.56, 0.70), 0.070, "#E8402F", h, rough=0.2); g.bowl = h; return h


def stuntman(loc=(0, 0, 0), rot=0, **k):
    g = pal(loc, rot, sun_=False, **k); bowl2(g); return g


# ------------------------------------------------------------------ 0: one video
def post():
    sky("#3A1E5A", "#1A1236", 0.5, "#2A1848"); light((-2.4, -3.4, 2.8), (0, 0, 1.2), 200, 1.4, "#FFC7E6"); light((2.8, -1.6, 2.0), (0, 0, 1.2), 140, 1.2, "#62D6FF"); planks(col="#6A4A8A"); box((0, 2.6, 2), (12, 0.2, 6), "#4A2F7A")
    for z, c in ((3.1, NEON), (0.12, "#3FD0FF")):
        rbox((0, 2.45, z), (9, 0.05, 0.08), c, emit=7.0, bevel=0.01)
    for x, z, c, w in ((-1.5, 2.3, "#F0B429", 8), (1.5, 2.2, "#3FA7A0", -7)):
        o = rbox((x, 2.46, z), (0.95, 0.04, 1.25), c, rot=(0, R(w), 0), bevel=0.01)
    g = pal((0.15, 0.1, 0), 0); tr = empty((-0.78, -1.15, 0), rot=(0, 0, R(150))); [aim(rod(0.02, "#22222C", tr), (0, 0, 0.6), (0.30 * math.cos(a), 0.30 * math.sin(a), 0)) for a in (0.5, 2.6, 4.7)]; aim(rod(0.025, "#22222C", tr), (0, 0, 0.6), (0, 0, 1.2)); o = torus((0, 0, 1.45), 0.34, 0.035, "#FFF4E0", tr, rot=(R(90), 0, 0), major=40, minor=10); o.data.materials.clear(); o.data.materials.append(L.mat("#FFF4E0", 0.5, 9.0)); phone2(tr, (0, 0, 1.45), 0.9)
    def anim(t, d):
        w = math.sin(t * 11); g.root.location = (0.15 + 0.07 * w, 0.1, 0.05 * abs(w)); g.body.rotation_euler = (0, R(9 * w), R(14 * w)); g.step(16 * w, -16 * w); g.hand(1, (0.48, -0.25, 0.42 + 0.26 * w), "open"); g.hand(-1, (-0.48, -0.25, 0.42 - 0.26 * w), "open"); g.mouth("grin"); g.face((0.05, 0.05), 0.22, (-0.4, 0.1), blink(t, 1.7)); g.head(tilt=-12 * w, turn=-8); z = ease(t / d); cam2((0.02, -4.2 + 0.9 * z, 1.55), (0.02, 0, 1.10 + 0.05 * z), 36, 1.4)
    return anim


def eleven():
    """the view counter"""
    sky("#F08A5D", "#3A1B56", 0.9); light((-2, -4, 3), (0, 0, 1.3), 260, 2.0); box((0, 4, 1), (30, 0.1, 30), "#E8603C"); r = empty((0, 0, 1.25)); rbox((0, 0.04, 0), (1.50, 0.14, 2.70), "#15151C", r, bevel=0.07, rough=0.2); box((0, -0.035, 0.35), (1.36, 0.01, 1.78), "#7A5AC8", r, emit=0.25); box((0, -0.035, -0.92), (1.36, 0.01, 0.66), "#20202C", r); n = empty((0, -0.10, -0.93), r); text("11 views", (0, 0, 0), 0.33, "#FFE14D", n, extrude=0.01, emit=0.9)
    b = pal((0, 0.02, 0.0), 0, legs=False); b.root.parent = r; b.root.location = (0, -0.10, -0.60); b.root.scale = (0.62, 0.20, 0.62)
    def anim(t, d):
        u = snap((t - 0.10) / 0.2); n.scale = (max(0.01, u * (1 + 0.07 * math.sin(t * 14))),) * 3; r.rotation_euler = (0, R(-5 + 2 * math.sin(t * 6)), R(8 * math.sin(t * 3))); w = math.sin(t * 9); b.hand(1, (0.46, -0.25, 0.60 + 0.1 * w), "open"); b.hand(-1, (-0.46, -0.25, 0.60 - 0.1 * w), "open"); b.mouth("grin"); b.face((0.05, 0.06), 0.1, (0, 0)); b.head(tilt=8 * w); cam2((0, -5.0 + 0.6 * ease(t / d), 1.25), (0, 0, 1.12), 38)
    return anim


def moms():
    """nine of them"""
    sky("#4A2A5A", "#1A1236", 0.5); light((-2.2, -3.2, 3.0), (0, 0, 1.0), 210, 1.5, "#FFD2A0"); light((0, -1.6, 0.6), (0, 0, 1.2), 50, 1.0, "#9ADCFF"); planks(col="#9A5A4A"); box((0, 2.4, 2), (12, 0.2, 6), "#7A3F5A"); rbox((0, 0.75, 0.42), (2.7, 1.0, 0.55), "#2F7A78", bevel=0.16); rbox((0, 1.15, 0.95), (2.7, 0.42, 1.0), "#2F7A78", bevel=0.18); [rbox((1.38 * q, 0.65, 0.65), (0.36, 1.1, 0.72), "#2A6C6A", bevel=0.14) for q in (-1, 1)]; cyl((1.75, 1.6, 1.0), 0.03, 2.0, "#D9B25A", verts=12); L.cone((1.75, 1.6, 2.1), 0.42, 0.26, 0.5, "#FFD98A", None, verts=24); ball((1.75, 1.6, 2.0), 0.14, "#FFE8B0", emit=14.0)
    g = mama((0, 0.25, 0.12), 0, legs=False); [show(aim(rod(0.12, MOM2["pants"], g.body), (0.14 * q, 0, 0.02), (0.17 * q, -0.42, 0.06)), True) for q in (-1, 1)]; ph = [phone2(None, (0, 0, 0), 0.95, "#58BCE4") for _ in range(7)]; P = ((-1.05, -0.10, 0.84), (1.05, -0.12, 0.86), (-0.66, -0.55, 0.30), (0.02, -0.62, 0.30), (0.68, -0.55, 0.32), (-1.38, 0.2, 1.22), (1.38, 0.2, 1.24)); [setattr(o, "location", p) for o, p in zip(ph, P)]; [setattr(o, "rotation_euler", (R(-22), 0, R(-22 * p[0]))) for o, p in zip(ph, P)]; [phone2(g.arms[q]["hd"], (0, -0.08, 0.12), 0.9, "#58BCE4") for q in (-1, 1)]
    def anim(t, d):
        k = int(t * 9) % 7; [setattr(o, "scale", ((0.95 + 0.14 * (i == k)),) * 3) for i, o in enumerate(ph)]; [g.hand(q, (0.36 * q, -0.34, 0.42 + 0.05 * math.sin(t * 20 + 2 * q)), "fist") for q in (-1, 1)]; g.mouth("grin"); g.face((0.08, 0.02), 0.06, (0.8 * math.sin(t * 9), -0.5), 0); g.head(nod=8, turn=10 * math.sin(t * 9)); cam2((0, -4.1 + 0.4 * t / d, 1.55), (0, 0, 0.98), 36, 1.6)
    return anim


# ------------------------------------------------------------------ the pool
def pool2(dry=False, chair=True, cam_side=0):
    evening((-2.8, -3.6, 3.8), 250); planks(-7, 0.35); box((0, 24, -0.9), (70, 34, 0.1), "#2F4A3C")
    for x in (-5.4, 5.4):
        box((x, 4.0, -0.05), (2.2, 7.4, 0.1), CORAL)
    box((0, 8.6, -0.05), (13, 1.9, 0.1), CORAL); rbox((0, 0.38, 0.02), (8.8, 0.24, 0.14), "#F4EBDD", bevel=0.05); rbox((0, 7.66, 0.02), (8.8, 0.24, 0.14), "#F4EBDD", bevel=0.05); [rbox((4.35 * q, 4.0, 0.02), (0.24, 7.4, 0.14), "#F4EBDD", bevel=0.05) for q in (-1, 1)]
    if dry:
        box((0, 4.0, -1.25), (8.6, 7.3, 0.1), "#8FD6D8"); box((0, 7.6, -0.6), (8.6, 0.1, 1.3), "#6FC0C6"); [box((4.3 * q, 4.0, -0.6), (0.1, 7.3, 1.3), "#6FC0C6") for q in (-1, 1)]; [box((-4 + 0.8 * k, 4.0, -1.19), (0.03, 7.3, 0.01), "#5FB0B8") for k in range(11)]; [ball((x, y, -1.20), 0.4, "#3FB8CE", scale=(1.3, 0.8, 0.05), rough=0.05) for x, y in ((-1.5, 2.0), (1.2, 3.2), (2.4, 1.6))]
    else:
        box((0, 4.0, -0.20), (8.6, 7.3, 0.1), "#1E9DB8", rough=0.06, emit=0.55); rn = random.Random(4); [ball((rn.uniform(-4, 4), rn.uniform(0.9, 7.2), -0.145), rn.uniform(0.12, 0.34), "#7FE6EE", scale=(1.6, 0.35, 0.02), emit=0.8, seg=12) for _ in range(34)]
    fence2(9.3); bulbs((-4.5, 7.5, 3.1), (4.5, 7.6, 3.3), 12, 0.4); bulbs((-4.0, 5.0, 3.5), (4.6, 5.4, 3.0), 11, 0.35)
    for x, h in ((-3.6, 3.6), (3.9, 4.1)):
        aim(rod(0.13, "#7A4A3A", r2=0.09), (x, 9.0, 0), (x + 0.3, 9.0, h)); [ball((x + 0.3 + 0.55 * math.cos(a), 9.0, h + 0.10 + 0.20 * math.sin(a)), 0.55, "#2F7A5E", scale=(1.2, 0.35, 0.22), rot=(0, R(-math.degrees(a) * 0.35), 0), seg=14) for a in (0.1, 0.9, 1.6, 2.3, 3.05)]


def swimmer(x, y, k, z=-0.62):
    g = extra((x, y, z), 0, k, legs=False, lid=0.1); f = torus((0, 0, 0.44), 0.42, 0.135, ("#FF5FA8", "#FFD23F", "#FF8A3A", "#8ED14F", "#F4F4F8")[k % 5], g.root, major=36, minor=12); f.scale = (1.0, 1.0, 0.9); return g


def waves(S_, t, mad=False, k=1.0):
    for i, g in enumerate(S_):
        b = math.sin(t * 2.6 + 1.9 * i); g.root.location.z = -0.62 + 0.05 * b; g.root.rotation_euler = (R(4 * b), R(6 * math.sin(t * 2.1 + i)), g.root.rotation_euler[2])
        if mad:
            g.hand(1, (0.40, -0.25, 0.30), "fist"); g.hand(-1, (-0.40, -0.25, 0.30), "fist"); g.mouth("frown"); g.face((-0.06, 0.05), 0.46, (0, 0), blink(t + i, 1.9))
        else:
            [g.hand(q, (0.30 * q, -0.12, 0.80 + 0.07 * math.sin(t * 17 + i + q)), "open", rot=(0, 22 * math.sin(t * 17 + i), 0)) for q in (-1, 1)]; g.mouth("scream"); g.face((0.10, 0.0), 0.0, (0, 0), 0)


def chair2(x, y, rot=0):
    """the lifeguard's chair"""
    r = empty((x, y, 0), rot=(0, 0, R(rot))); W = "#F4EBDD"; [aim(rod(0.05, W, r), (0.55 * a, 0.5 * b, 0), (0.36 * a, 0.3 * b, 1.55)) for a in (-1, 1) for b in (-1, 1)]; [aim(rod(0.035, W, r), (-0.5 + 0.04 * k, -0.45 + 0.04 * k, 0.35 * k + 0.3), (0.5 - 0.04 * k, -0.45 + 0.04 * k, 0.35 * k + 0.3)) for k in range(4)]; rbox((0, 0, 1.58), (0.85, 0.7, 0.08), "#E2352F", r); rbox((0, 0.32, 2.0), (0.85, 0.07, 0.8), "#E2352F", r); text("LIFEGUARD", (0, 0.27, 2.05), 0.135, "#FFFFFF", r, extrude=0.004); return r


def quits():
    """he drops the whistle and goes"""
    pool2(); chair2(1.55, 1.2, -18); S_ = [swimmer(x, y, k) for k, (x, y) in enumerate(((-2.0, 3.4), (-0.3, 4.6)))]; g = pal((0, -0.2, 0), 0, shirt="#E2352F", sun_=True); text("GUARD", (0, -0.300, 0.20), 0.135, "#FFFFFF", g.body, extrude=0.006); wh = empty((0, 0, 0)); ball((0, 0, 0), 0.085, "#F5C518", wh, rough=0.15); rbox((0.09, 0, 0.04), (0.13, 0.06, 0.06), "#F5C518", wh, bevel=0.015)
    def anim(t, d):
        waves(S_, t); u = ease((t - d * 0.30) / 0.18); g.hand(1, Vector((0.28, -0.36, 0.52)).lerp(Vector((0.52, -0.20, 0.40)), u), "fist" if u < 0.5 else "open"); g.hand(-1, (-0.42, -0.08, 0.05)); v = max(0, t - d * 0.34); wh.location = (0.34 + 2.3 * v, -0.60 - 0.6 * v, 1.02 + 2.3 * v - 5.5 * v * v) if v else (0.30, -0.62, 1.05); wh.rotation_euler = (9 * v, 5 * v, 0); g.mouth("smirk" if u < 0.5 else "grin"); g.face((-0.02, 0.06), 0.42, (0.3, 0), blink(t, 1.6)); g.head(nod=-7, tilt=5); cam2((0.05, -4.0 + 0.3 * t / d, 1.55), (0.05, 0, 1.08), 36, 1.3)
    return anim


def creator():
    yard2(); g = pal((0, 0, 0), 0); shades(g, False)
    def anim(t, d):
        g.hand(1, (0.16, -0.40, 0.34) if t > d * 0.45 else (0.46, -0.30, 0.46), "open", rot=(0, -50 if t > d * 0.45 else 20, 0)); g.hand(-1, (-0.42, -0.06, 0.04)); g.talk(t, 0.05, d - 0.35, "smirk"); g.face((0.0, 0.07), 0.45, (0, 0), 0); g.head(nod=-9, tilt=6 + 2 * math.sin(t * 5)); cam2((0, -3.0 + 0.2 * t / d, 1.45), (0, 0, 1.22), 38, 1.2)
    return anim


def still_in():
    """the people in the pool"""
    pool2(); S_ = [swimmer(x, y, k) for k, (x, y) in enumerate(((-1.35, 1.75), (1.25, 1.9), (-0.1, 3.0), (-2.5, 4.2), (2.4, 4.3), (0.6, 5.0)))]; g = pal((-0.2, -0.6, 0), 128, shirt="#E2352F")
    def anim(t, d):
        waves(S_, t); w = math.sin(t * 10); g.root.location = (-0.5 - 1.9 * t / d, -0.9 - 0.5 * t / d, 0.04 * abs(w)); g.root.rotation_euler = (0, 0, R(-62)); g.step(28 * w, -28 * w); [g.hand(q, (0.40 * q, -0.22 * w * q, 0.05)) for q in (-1, 1)]; g.mouth("smirk"); g.face((0, 0.06), 0.45, (0, 0)); z = ease(t / d); cam2((0.1, -4.6 + 0.9 * z, 2.3 + 0.2 * z), (0.05, 1.5, 0.62), 33, 2.5, 5.6)
    return anim


# ------------------------------------------------------------------ stunt 1
def helmet():
    yard2(); g = pal((0, 0, 0), 0, sun_=False, lid=0.34); h = bowl2(g)
    def anim(t, d):
        k = d * 0.46; u = ease((t - k + 0.28) / 0.28); b = snap((t - k) / 0.2) if t > k else 0; h.location = (0, -0.10 * (1 - u), 0.95 * (1 - u)); h.scale = (1, 1, 1 - 0.10 * math.sin(math.pi * min(1, max(0, t - k) / 0.18))); [g.hand(q, Vector((0.45 * q, -0.15, 0.98)).lerp(Vector((0.34 * q, -0.10, 0.06)), ease((t - k - 0.10) / 0.2)), "open" if t < k + 0.15 else "fist", out=1.5) for q in (-1, 1)]; g.mouth("grin"); g.face((-0.03, 0.06), 0.32, (0, 0.5 if t < k else 0), blink(t, 1.5)); g.head(nod=-3 + 5 * b * math.exp(-max(0, t - k) * 9), tilt=5 * (t > k)); cam2((0, -3.7 + 0.4 * t / d, 1.55), (0, 0, 1.24), 35, 1.2)
    return anim


def salad():
    """he eats some of it"""
    yard2(); g = stuntman(); lf = ball((0, 0, 0), 0.13, "#6CC24A", None, scale=(1.1, 0.4, 0.85), seg=16); dr = ball((0, 0, 0), 0.055, "#F7F2DC", None, scale=(0.8, 0.8, 1.3), rough=0.1, seg=14)
    def anim(t, d):
        k = d * 0.5; u = ease((t - 0.1) / (k - 0.1)); p = Vector((0.36, -0.68, 1.48)).lerp(Vector((0.06, -0.68, 1.10)), u); lf.location = p; lf.rotation_euler = (0, 3 * u, 0); show(lf, t < k + 0.06); g.hand(1, (p.x + 0.13, p.y + 0.10, p.z - 0.50), "fist", out=1.6); g.hand(-1, (-0.42, -0.05, 0.04)); ch = t > k; g.mouth("scream" if k - 0.18 < t <= k + 0.04 else ("talk" if ch and math.sin(t * 24) > 0 else "flat")); g.face((0.03, 0.05), 0.42, (0.5 * (1 - u), 0.3 * (1 - u)), blink(t, 1.4)); g.head(tilt=4, nod=-3); v = (t * 1.1) % 1; dr.location = (-0.33, -0.62, 1.42 - 0.9 * v * v); cam2((0.05, -2.75 + 0.15 * t / d, 1.50), (0.05, 0, 1.28), 37, 1.0)
    return anim


def versus():
    """grandma against the friend"""
    yard2(); g = stuntman((0.72, 0.05, 0), -52); o = granny((-0.74, 0.05, 0), 46, True); m = [flat([(-0.02, 0), (0.05, 0.02), (0.10, 0.5), (0.02, 0.5)], "#FFE14D", None, emit=2.0) for _ in range(2)]; [show(x, False) for x in m]
    def anim(t, d):
        w = math.sin(t * 13); o.root.location.z = 0.05 * abs(w); o.step(12 * w, -12 * w); [o.hand(q, (0.34 * q, -0.34, 0.38 + 0.07 * w * q), "fist") for q in (-1, 1)]; o.mouth("smirk"); o.face((-0.09, 0.05), 0.36, (0.5, 0), blink(t, 1.8)); o.head(turn=8, nod=5); [g.hand(q, (0.24 * q, -0.04, 0.88), "fist", out=3.0) for q in (-1, 1)]; g.mouth("grin"); g.face((0.03, 0.05), 0.40, (-0.5, 0), blink(t, 1.4)); g.head(turn=-10, nod=-5); g.step(-3, 3); cam2((0, -4.9 + 0.5 * t / d, 1.45), (0, 0, 0.95), 37, 1.6)
    return anim


def noask():
    """she is already running"""
    yard2(); o = granny((0, 0, 0), 0, True)
    def anim(t, d):
        w = math.sin(t * 21); u = t / d; o.root.location = (0.04 * w, 2.4 - 2.9 * u, 0.09 * abs(w)); o.step(52 * w, -52 * w); o.body.rotation_euler = (R(14), 0, R(7 * w)); [o.hand(q, (0.36 * q, -0.30 * w * q - 0.10, 0.34 + 0.12 * w * q), "fist") for q in (-1, 1)]; o.mouth("scream"); o.face((-0.13, 0.06), 0.22, (0, 0), 0); o.head(nod=-10, tilt=4 * w); cam2((0, -3.9, 1.15), (0, 0, 1.06), 36, 1.6, 3.9 + o.root.location.y - 0.4)
    return anim


HIT = 0.55


def kick():
    yard2(); g = stuntman((0.42, 0.1, 0), -88); o = granny((-2.4, 0.1, 0), 88, True); st = flat([(0.46 * (1 if i % 2 else 0.45) * math.sin(i * math.pi / 8), 0.46 * (1 if i % 2 else 0.45) * math.cos(i * math.pi / 8)) for i in range(16)], "#FFF6C0", None, thick=0.02, emit=6.0)
    def anim(t, d):
        u = min(1, t / HIT); w = math.sin(t * 20); q = t - HIT; o.root.location = (-2.5 + 2.35 * u, 0.02, 0.06 * abs(w) * (u < 1)); o.mouth("scream"); o.face((-0.12, 0.05), 0.25, (0, 0)); [o.hand(z, (0.44 * z, -0.1, 0.42), "fist") for z in (-1, 1)]
        if q < -0.12:
            o.step(45 * w, -45 * w)
        else:
            v = ease((q + 0.12) / 0.14) * (1 - ease((q - 0.28) / 0.18)); w2 = ease((q - 0.30) / 0.2); o.step(0, (-50 * (q < 0.28) + 165) * v); o.body.rotation_euler = (R(-20 * v), 0, R(-50 * w2)); o.head(nod=-24 * w2); o.mouth("scream" if w2 < 0.5 else "grin"); [o.hand(z, (0.40 * z, -0.16, 0.42 + (0.34 + 0.06 * math.sin(q * 26)) * w2), "fist") for z in (-1, 1)]
        z = 0.0 if q < 0 else 10.0 * q; g.root.location = (0.42 + 0.3 * max(0, q), 0.1, z); g.root.rotation_euler = (0, R(-30 * min(1, max(0, q) / 0.3)), R(-88)); g.step(0, 0) if q < 0 else g.step(75, 75); [g.hand(s, (0.24 * s, -0.04, 0.88) if q < 0 else (0.12 * s, -0.36, 0.02), "fist", out=3.0 if q < 0 else 1.0) for s in (-1, 1)]; g.mouth("grin" if q < 0 else "scream"); g.face((0.10, 0.02) if q > 0 else (0.03, 0.05), 0.0 if q > 0 else 0.4, (0, 0), 0); g.head(turn=42 if q < 0 else 55); show(st, 0 <= q < 0.13); st.location = (0.26, -0.45, 0.52); st.scale = (1 + 4 * max(0, q),) * 3; s = 0.06 * math.sin(t * 80) * math.exp(-max(0, q) * 9) * (q > 0); cam2((s, -5.2, 1.5 + s), (0, 0, 1.12), 35, 2.2)
    return anim


def lookup():
    """they watch him go up. And up"""
    yard2(); y = kid((0.55, 0.1, 0), -8); o = granny((-0.55, 0, 0), 8, True)
    def anim(t, d):
        u = ease(t / (d * 0.6)); [(g.head(nod=-26 * u, turn=s * 4), g.face((0.10, 0.03), 0.02 if g is y else 0.16, (0, 0.9 * u), 0)) for g, s in ((y, -1), (o, 1))]; y.mouth("scream"); o.mouth("grin"); [y.hand(q, (0.42 * q, -0.06, 0.04)) for q in (-1, 1)]; o.hand(1, Vector((0.40, -0.1, 0.1)).lerp(Vector((0.30, -0.22, 0.80)), u), "open", rot=(0, 60, 0)); o.hand(-1, (-0.40, -0.1, 0.10)); cam2((0, -4.3 + 0.3 * u, 1.05), (0, 0, 1.12 + 0.16 * u), 37, 1.3)
    return anim


def pocket():
    """your phone was in your pocket the whole time"""
    yard2(); y = kid((0, 0, 0), 0); p = phone2(y.body, (0.22, -0.285, 0.14), 0.62, "#101016", rot=(0, 12, 22), on=0.0); rbox((0.235, -0.262, 0.045), (0.24, 0.05, 0.17), "#7A7A88", y.body, rot=(R(-8), 0, R(24)), bevel=0.02); o = granny((-1.15, 1.5, 0), 20, True)
    def anim(t, d):
        a, b = d * 0.38, d * 0.66; lk = (0, 0) if t < a else ((0.7, -0.9) if t < b else (0.0, 0)); y.face((0.10, -0.02) if t > b else (0.02, 0.02), 0.34 if t < b else 0.14, lk, 0); y.head(nod=12 if a < t < b else 0, turn=12 if a < t < b else 0, tilt=0); y.mouth("flat" if t < b else "frown"); y.hand(1, (0.46, -0.10, 0.04), "open"); y.hand(-1, (-0.42, -0.06, 0.04)); w = math.sin(t * 7); [o.hand(q, (0.30 * q, -0.34, 0.60 + 0.06 * w), "fist") for q in (-1, 1)]; o.mouth("grin"); o.face((-0.02, 0.06), 0.3, (0.5, 0)); z = ease((t - a) / 0.25) * (1 - ease((t - b) / 0.2)); cam2((0.05, -3.4 + 0.25 * t / d, 1.50), (0.05 + 0.05 * z, 0, 1.12 - 0.22 * z), 37, 1.2)
    return anim


def again():
    """he is back on the ground, she is warming up"""
    yard2(); g = stuntman((0.18, -0.1, -0.02), 0, skin="#D9785A"); g.bowl.rotation_euler = (0, R(7), 0); o = granny((-0.95, 1.35, 0), 18, True); te = [ball((0, 0, 0), 0.045, "#9AE0FF", g.H, scale=(0.8, 0.8, 1.4), emit=0.3, seg=12) for _ in range(4)]
    def anim(t, d):
        s = 0.014 * math.sin(t * 47); g.root.location.x = 0.18 + s; [g.hand(q, (0.06 * q, -0.34, 0.00), "fist") for q in (-1, 1)]; g.step(-9, 9); g.mouth("frown"); g.face((0.14, -0.03), 0.02, (-0.7 if t > d * 0.45 else 0, 0), 0); g.head(tilt=3 * math.sin(t * 33), turn=-14 * ease((t - d * 0.45) / 0.15)); w = math.sin(t * 11); o.root.location.z = 0.07 * abs(w); o.step(20 * w, -20 * w); [o.hand(q, (0.34 * q, -0.30, 0.40 + 0.10 * w * q), "fist") for q in (-1, 1)]; o.mouth("grin"); o.face((-0.10, 0.05), 0.25, (0.3, 0))
        for k, e in enumerate(te):
            u = (t * 1.6 + k * 0.25) % 1; q = -1 if k % 2 else 1; e.location = (q * (0.42 + 0.25 * u), -0.44, 0.60 - 0.7 * u * u)
        cam2((0.0, -3.6 + 0.3 * ease(t / d), 1.50), (0.0, 0, 1.12), 36, 1.5)
    return anim


def cleats():
    """from the ground: her shoes"""
    yard2(); o = granny((0, 0, 0), 0, True, pants="#F4F0E6"); [[L.cone((0.07 * x, -0.055 + 0.10 * y, -0.475), 0.030, 0.014, 0.07, "#FFD23F", a, verts=10) for x in (-1, 1) for y in (-1, 0, 1)] for a in o.legs_.values()]; [torus((0, 0, -0.20 - 0.07 * k), 0.118, 0.016, "#D64545", a, major=24, minor=6) for a in o.legs_.values() for k in range(2)]
    def anim(t, d):
        w = math.sin(t * 15); o.step(0, 30 * max(0, w)); o.root.location = (0, 0, 0.06); [o.hand(q, (0.34 * q, -0.10, 0.06), "fist", out=2.5) for q in (-1, 1)]; z = ease((t - d * 0.42) / 0.3); o.mouth("grin"); o.face((-0.10, 0.06), 0.30, (0, -0.3), blink(t, 1.7)); o.head(nod=6); cam2(Vector((0.55, -1.7, 0.16)).lerp(Vector((0.1, -3.3, 1.0)), z), Vector((0.05, 0, 0.18)).lerp(Vector((0, 0, 1.10)), z), 36, 1.8, 1.6 + 1.4 * z)
    return anim


def moon(loc=(0, 30, 11), r=5.0):
    ball(loc, r, "#FFE9BE", emit=1.3, seg=40); [ball((loc[0] + x * r, loc[1] - r * 0.94, loc[2] + z * r), k * r, "#F0CF98", scale=(1, 0.2, 1), emit=1.0, seg=20) for x, z, k in ((-0.3, 0.3, 0.16), (0.25, -0.1, 0.11), (0.05, 0.5, 0.08))]


def orbit():
    """the second time he goes higher"""
    evening(); planks(); box((0, 30, -0.08), (90, 60, 0.1), "#35523C"); house2(7.5); moon((0.6, 34, 13.0), 6.0); light((0, 2, 3), (0, 11, 6), 900, 3.0, "#FFD9A8"); g = stuntman((0, 9, 0)); g.root.scale = (2.5,) * 3
    def anim(t, d):
        u = t / d; g.root.location = (-1.6 + 2.4 * u, 12, 5.4 + 6.0 * u - 1.0 * u * u); g.root.rotation_euler = (R(20), R(520 * u), 0); [g.hand(q, (0.45 * q, -0.1, 0.75), "open") for q in (-1, 1)]; g.step(40, -20); g.mouth("scream"); g.face((0.12, 0), 0.0, (0, 0)); cam2((0, -6.5, 1.2), (0, 8, 4.6), 34)
    return anim


# ------------------------------------------------------------------ stunt 2
def puddle(loc):
    p = empty(loc); [setattr(torus((0, 0, z), 1.28, r_, c, p, major=48, minor=14), "scale", (0.80, 1.25, 1)) for z, r_, c in ((0.13, 0.15, "#3F8FE0"), (0.35, 0.13, "#F4EBDD"))]; cyl((0, 0, 0.18), 1.2, 0.10, "#2FB8CE", p, verts=48, rough=0.06, emit=0.4).scale = (0.80, 1.25, 1); return p


def rider(loc, legs=True, cow=True, **k):
    """the friend sitting on something"""
    g = pal(loc, 0, sun_=False, legs=False, **k)
    for q in (-1, 1):
        aim(rod(0.115, PAL_["pants"], g.body), (0.13 * q, 0.02, 0.04), (0.40 * q, -0.20, -0.06)); ball((0.40 * q, -0.20, -0.06), 0.112, PAL_["pants"], g.body); aim(rod(0.11, PAL_["pants"], g.body), (0.40 * q, -0.20, -0.06), (0.47 * q, -0.20, -0.30)); ball((0.47 * q, -0.26, -0.33), 0.135, "#F7F4EE", g.body, scale=(0.92, 1.35, 0.66))
    if cow:
        cowboy(g)
    return g


def cowboy(g):
    n = g.H; r = empty((0, 0, 0), n, rot=(R(-6), 0, 0)); ball((0, 0.02, 0.93), 0.86, "#A8683A", r, scale=(1.0, 0.82, 0.075), rough=0.6); ball((0, 0.03, 1.10), 0.46, "#A8683A", r, scale=(1, 0.95, 0.80), rough=0.6); torus((0, 0.03, 0.99), 0.455, 0.040, "#5A3A22", r, major=36, minor=8); return r


def wild():
    yard2(); puddle((0, 0.55, 0)); r, j, ls = gator((0, 0.75, 0.12), 0, True); g = rider((0, 0.95, 0.20)); return g, r, j, ls


def rodeo():
    g, r, j, ls = wild(); lo = empty((0, 0, 0)); torus((0, 0, 0), 0.55, 0.060, "#FF8A1F", lo, major=44, minor=12); rp = rod(0.05, "#FF8A1F")
    def anim(t, d):
        w = math.sin(t * 8); g.root.rotation_euler = (0, R(8 * w), 0); g.hand(-1, (-0.10, -0.38, 0.06), "fist"); p = g.hand(1, (0.48, -0.16, 0.72 + 0.05 * w), "fist"); bpy.context.view_layer.update(); c = g.body.matrix_world @ Vector(p); a = t * 13; lo.location = (c.x - 0.32 + 0.10 * math.cos(a), c.y + 0.10 * math.sin(a), 2.48); lo.rotation_euler = (R(13 * math.sin(a)), R(13 * math.cos(a)), 0); aim(rp, c, lo.location + Vector((0.53, -0.1, 0))); g.mouth("grin"); g.face((0.03, 0.06), 0.34, (0, 0), blink(t, 1.6)); g.head(tilt=-7 * w); cam2((0.2, -4.7 + 0.4 * t / d, 1.75), (0.02, 0.2, 1.12), 34, 1.8, 4.6)
    return anim


def there():
    """the blow up one is over there"""
    yard2(); y = kid((-0.42, 0, 0), 14); f, _, ls = gator((1.05, 1.55, 0.02), -28, False); [show(o, False) for o in ls]; f.scale = (1.05,) * 3
    def anim(t, d):
        y.hand(1, (0.58, -0.10, 0.42 + 0.04 * math.sin(t * 17)), "open", rot=(0, 78, 0)); y.hand(-1, (-0.30, -0.24, 0.72), "open"); y.mouth("scream"); y.face((0.14, -0.02), 0.0, (-0.4, 0), 0); y.head(nod=4 * math.sin(t * 14), turn=-14); z = ease((t - d * 0.40) / 0.3); cam2((0.10 + 0.20 * z, -3.9, 1.60), (0.10 + 0.25 * z, 0, 1.12 - 0.10 * z), 36, 2.4, 3.6 + 1.3 * z)
    return anim


def sitting():
    g, r, j, ls = wild()
    def anim(t, d):
        u = snap((t - d * 0.50) / 0.15); [setattr(l, "rotation_euler", (R(50 - 105 * u), 0, 0)) for l in ls]; j.rotation_euler = (R(-4 * u - 5 * max(0, math.sin(t * 11)) * u), 0, 0); [g.hand(q, (0.28 * q, -0.32, 0.08), "fist") for q in (-1, 1)]; z = t > d * 0.62; g.mouth("frown" if z else "smirk"); g.face((0.13, -0.02) if z else (0.0, 0.05), 0.0 if z else 0.44, (0, -1.0 if z else 0), 0); g.head(nod=12 if z else -3, tilt=3); k = ease((t - d * 0.36) / 0.35); cam2(Vector((0, -3.9, 1.70)).lerp(Vector((0.30, -2.9, 0.95)), k), Vector((0, 0.2, 1.24)).lerp(Vector((0.0, 0.1, 0.92)), k), 35, 2.0, 3.6 - 0.9 * k)
    return anim


def chase():
    evening(); box((0, -3, -0.06), (90, 11, 0.1), CORAL); box((0, 22, -0.08), (90, 40, 0.1), "#35523C"); W_ = empty()
    for k in range(70):
        o = flat([(-0.21, 0), (0.21, 0), (0.21, 1.15), (0, 1.35), (-0.21, 1.15)], tint("#8A5A6A", "#4A2A4A", 0.25 * (k % 2)), W_, thick=0.06); o.location = (-14 + 0.5 * k, 2.6, 0)
    for k in range(9):
        cyl((-14 + 4 * k, 2.2, 1.3), 0.05, 2.6, "#22222C", W_, verts=10); ball((-14 + 4 * k, 2.2, 2.7), 0.17, "#FFE0A0", W_, emit=9.0, seg=14)
    g = pal((0.55, 0, 0), 84, sun_=False); cowboy(g); r, j, ls = gator((0, 0, 0), 0, True); [show(l, False) for l in ls]; r.scale = (0.85,) * 3
    def anim(t, d):
        w = math.sin(t * 23); W_.location.x = -((t * 8.5) % 4.0); g.root.location = (0.60, 0, 0.10 * abs(w)); g.root.rotation_euler = (0, R(10), R(78)); g.step(58 * w, -58 * w); [g.hand(q, (0.38 * q, -0.20, 0.78 + 0.08 * math.sin(t * 25 + q)), "open") for q in (-1, 1)]; g.mouth("scream"); g.face((0.14, 0.02), 0, (0, 0), 0); g.head(turn=-48, tilt=7 * w); r.location = (-0.98 + 0.02 * w, 0.02, 0.24 + 0.07 * math.sin(t * 19)); r.rotation_euler = (R(7 * math.sin(t * 17)), 0, R(90)); j.rotation_euler = (R(-20), 0, 0); cam2((-0.15, -5.4, 1.45), (-0.15, 0, 0.98), 34, 2.6)
    return anim


def pants():
    """they suit him better"""
    yard2(); r, j, ls = gator((0.42, 0.0, 0), 0, True); [show(l, False) for l in ls]; J_ = PAL_["pants"]; r.scale = (0.80,) * 3; r.rotation_euler = (0, 0, R(-62)); ball((0, 0.62, 0.27), 0.40, J_, r, scale=(1.08, 1.05, 0.82)); torus((0, 0.28, 0.27), 0.385, 0.045, "#5A3A22", r, rot=(R(90), 0, 0), major=32, minor=8).scale = (1.05, 0.84, 1); rbox((-0.40, 0.26, 0.30), (0.06, 0.12, 0.17), "#F5C518", r, bevel=0.015, rough=0.2)
    for q in (-1, 1):
        aim(rod(0.17, J_, r), (0.24 * q, 0.66, 0.26), (0.52 * q, 0.70, 0.13)); ball((0.62 * q, 0.64, 0.09), 0.14, "#F7F4EE", r, scale=(1.3, 1.0, 0.7)); rbox((0.22 * q, 1.00, 0.36), (0.20, 0.05, 0.20), "#28335A", r, rot=(R(18), 0, 0), bevel=0.02)
    g = pal((-0.30, 1.25, 0), 8, sun_=False, pants="#F7F4EE"); cowboy(g); [heart(empty((x, -0.262 + 0.55 * x * x, z), g.body), 0.0, 0.055, "#FF2F5F") for x, z in ((-0.17, 0.05), (0.0, 0.10), (0.17, 0.05), (0.06, -0.02), (-0.08, -0.01))]
    def anim(t, d):
        w = math.sin(t * 9); r.location = (0.50 - 0.10 * t / d, 0.0, 0.03 * abs(w)); r.rotation_euler = (0, R(5 * w), R(-62 + 4 * w)); j.rotation_euler = (R(-6 - 12 * max(0, math.sin(t * 8))), 0, 0); [g.hand(q, (0.12 * q, -0.36, 0.02), "open", rot=(0, 90 * q, 0)) for q in (-1, 1)]; g.mouth("frown"); g.face((0.10, -0.04), 0.20, (0.3, -0.9) if t < d * 0.55 else (0, 0), 0); g.head(nod=10 if t < d * 0.55 else 0, tilt=-4); cam2((0, -4.5 + 0.3 * t / d, 1.85), (0, 0.3, 0.92), 34, 2.4, 4.8)
    return anim


# ------------------------------------------------------------------ stunt 3
def cart():
    evening(); planks(col="#4A3A6A"); box((0, 6, 1), (40, 0.1, 30), "#E8603C"); r = trolley(); sp, cs = speaker(r, (0, -0.86, 0.78), 0.95); light((0, -3, 3.4), (0, 0, 0.7), 200, 1.0, "#FFF0D8")
    def anim(t, d):
        r.rotation_euler = (0, 0, R(-18 - 34 * t / d)); r.location.z = 0.35 * math.exp(-t * 9); cam2((0, -3.5, 1.45), (0, 0, 0.58), 35)
    return anim


def homes(T_, y0=8, n=20, step=3.0, seed=4, x0=(4.4, 7.5)):
    """houses with lit windows along the road"""
    rn = random.Random(seed)
    for k in range(n):
        q = -1 if k % 2 else 1; x, y = q * rn.uniform(*x0), y0 + step * k; h = empty((x, y, 0), T_, rot=(0, 0, R(-90 * q))); c = rn.choice(("#3C6A70", "#7A4A6A", "#4A4A86", "#8A5A4A")); rbox((0, 0, 1.2), (3.0, 2.6, 2.4), c, h, bevel=0.04); L.cone((0, 0, 3.05), 2.35, 0.05, 1.3, rn.choice(("#7A3B46", "#3A2A56")), h, verts=4, rot=(0, 0, R(45))); [box((a, -1.32, 1.35), (0.62, 0.04, 0.75), "#FFC873", h, emit=2.2) for a in (-0.75, 0.75)]


def hill():
    sky("#F08A5D", "#241B4E", 0.8); light((-3, -4, 5), (0, 2, 0), 420, 2.0); T_ = empty((0, 0, 0), rot=(R(-31), 0, 0)); box((0, 40, -0.05), (160, 100, 0.1), "#35523C", T_); box((0, 40, 0.0), (3.6, 100, 0.06), "#4A3F66", T_); [box((0, 1.5 + 3.2 * k, 0.04), (0.16, 1.5, 0.02), "#FFD27A", T_, emit=0.5) for k in range(28)]; homes(T_, 7, 24, 2.8)
    for k in range(14):
        q = -1 if k % 2 else 1; cyl((2.4 * q, 4 + 4 * k, 1.4), 0.05, 2.8, "#22222C", T_, verts=10); ball((2.4 * q, 4 + 4 * k, 2.9), 0.19, "#FFE0A0", T_, emit=9.0, seg=12)
    rn = random.Random(9); box((0, 170, -62), (600, 190, 0.1), "#2A3A48"); [box((-66 + 11 * (k % 13), 86 + 13 * (k // 13), -58), (6, 6, 6 + 5 * ((k * 7) % 5)), ("#4A4A86", "#3C5A78", "#6A4A7A")[k % 3], emit=0.25) for k in range(52)]; [ball((rn.uniform(-60, 60), rn.uniform(80, 130), rn.uniform(-58, -40)), 0.45, "#FFD27A", emit=8.0, seg=8) for _ in range(90)]; rbox((0, -0.5, -0.1), (14, 2.6, 0.2), CORAL); r = trolley(); r.location = (0, -0.1, 0); r.rotation_euler = (0, 0, R(180))
    def anim(t, d):
        z = ease(t / d); cam2((0.0, -3.3 + 0.7 * z, 1.9 + 1.5 * z), (0, 8, -1.5 - 1.7 * z), 30)
    return anim


def in_cart(parent=None, **k):
    r = trolley(parent); g = stuntman((0, 0.08, 0.22), 0, legs=False, **k); g.root.parent = r
    for q in (-1, 1):
        aim(rod(0.115, PAL_["pants"], g.body), (0.13 * q, 0, 0.04), (0.20 * q, -0.40, 0.22)); ball((0.20 * q, -0.40, 0.22), 0.112, PAL_["pants"], g.body); aim(rod(0.11, PAL_["pants"], g.body), (0.20 * q, -0.40, 0.22), (0.20 * q, -0.52, -0.06))
    sp, cs = speaker(r, (0, -0.90, 0.80), 0.95); return r, g, cs


def crest():
    evening(); planks(-7, 1.6, "#5A4A7A"); moon((-3.2, 60, 15), 6.5); rn = random.Random(5); [ball((rn.uniform(-16, 16), rn.uniform(24, 40), rn.uniform(-6, -0.3)), 0.11, ("#FFD27A", "#FF9A6A", "#8FE0C8")[k % 3], emit=7.0, seg=8) for k in range(110)]


def nobrakes():
    crest(); r, g, cs = in_cart(); r.location = (0.48, 0.1, 0); r.rotation_euler = (0, 0, R(-16)); y = kid((-0.78, 0.0, 0), 26)
    def anim(t, d):
        y.mouth("frown"); k = int(t / d * 2.99); y.face((0.10, -0.03), 0.16, ((0.6, -0.9), (0.9, 0.0), (0.7, -0.5))[k], blink(t, 2.0)); y.head(turn=14, nod=(12, 0, 8)[k], tilt=-5); y.hand(1, (0.46, -0.30, (0.08, 0.44, 0.20)[k]), "open", rot=(0, 75, 0)); y.hand(-1, (-0.30, -0.26, 0.74), "open"); [g.hand(q, (0.42 * q, -0.14, 0.22), "fist") for q in (-1, 1)]; g.mouth("grin"); g.face((-0.02, 0.06), 0.38, (0, 0.1), blink(t, 1.7)); g.head(tilt=5 * math.sin(t * 5)); cam2((-0.05, -4.9 + 0.3 * t / d, 1.70), (-0.05, 0, 1.08), 36, 1.8)
    return anim


PRESS = 0.55


def theme():
    """he hits the loudspeaker"""
    crest(); r, g, cs = in_cart()
    def anim(t, d):
        k = d * PRESS; u = ease((t - k + 0.20) / 0.18); b = ease((t - k - 0.08) / 0.2); on = t >= k; g.hand(1, Vector((0.42, -0.30, 0.66)).lerp(Vector((0.10, -0.60, 0.42)), u).lerp(Vector((0.46, -0.16, 0.76)), b), "open" if u < 0.5 else "fist"); g.hand(-1, Vector((-0.42, -0.16, 0.24)).lerp(Vector((-0.46, -0.16, 0.76)), b), "fist"); g.mouth("smirk" if not on else "grin"); g.face((0.0, 0.07), 0.42 if not on else 0.18, (0, -0.5 if not on else 0), 0); g.head(nod=(12 * u if not on else 10 * bounce(t)), tilt=5)
        if on:
            thump(cs, t, 0.6)
        cam2((0, -4.2 + 0.4 * t / d, 1.75), (0, 0, 1.16), 36, 1.6)
    return anim


def push():
    sky("#F08A5D", "#241B4E", 0.8); light((-2.6, -4, 3.6), (0, 0, 1.0), 240, 1.6); light((2.5, 2.5, 3), (0, 0, 1.2), 120, 1.2, "#6FE0E8"); T_ = empty((0, 0, 0), rot=(R(-17), 0, 0)); box((0, 40, -0.05), (160, 90, 0.1), "#35523C", T_); box((0, 40, 0.0), (3.6, 90, 0.06), "#4A3F66", T_); [box((0, 1.5 + 3.2 * k, 0.04), (0.16, 1.5, 0.02), "#FFD27A", T_, emit=0.5) for k in range(24)]; planks(-8, 0.6, "#5A4A7A"); homes(T_, 9, 18, 3.2)
    for k in range(14):
        q = -1 if k % 2 else 1; cyl((2.3 * q, 5 + 4 * k, 1.4), 0.05, 2.8, "#22222C", T_, verts=10); ball((2.3 * q, 5 + 4 * k, 2.9), 0.19, "#FFE0A0", T_, emit=9.0, seg=12)
    r, g, cs = in_cart(T_); y = kid((-0.72, -0.2, 0), 162)
    def anim(t, d):
        s = 0.9 * t + 3.2 * t * t; r.location = (0.25 * math.sin(t * 5), 0.4 + s, 0.03 * abs(math.sin(t * 30))); r.rotation_euler = (0, 0, R(180 + 5 * math.sin(t * 7))); [g.hand(q, (0.45 * q, -0.1, 0.76 + 0.05 * math.sin(t * 20 + q)), "open") for q in (-1, 1)]; [y.hand(q, Vector((0.38 * q, -0.3, 0.2)).lerp(Vector((0.36 * q, -0.10, 0.80)), ease(t / 0.25)), "open") for q in (-1, 1)]; cam2((0.35, -4.6, 2.15), (0.05, 3.0, 0.55), 33, 2.5, 4.6 + 0.6 * s)
    return anim


def rush():
    """the street runs away behind him; repeats every 12 metres"""
    sky("#F08A5D", "#241B4E", 0.75); light((-2.4, -4.2, 3.2), (0, 0, 1.2), 250, 1.5, "#FFD9A8"); light((3, -2.4, 1.6), (0, 0, 1.2), 70, 1.6, "#FF7FB0"); light((1.6, 3.0, 3.4), (0, 0, 1.4), 170, 1.0, "#6FE0E8"); T_ = empty((0, 0, 0), rot=(R(15), 0, 0)); box((0, 40, -0.06), (160, 110, 0.1), "#35523C", T_); box((0, 40, -0.01), (4.8, 110, 0.06), "#4A3F66", T_); H_ = empty((0, 0, 0), T_)
    for k in range(-2, 7):
        for m in range(4):
            box((0, 12 * k + 3 * m, 0.03), (0.16, 1.5, 0.02), "#FFD27A", H_, emit=0.5)
        for q in (-1, 1):
            h = empty((5.4 * q, 12 * k + 4 + 3 * q, 0), H_, rot=(0, 0, R(-90 * q))); rbox((0, 0, 1.3), (3.4, 2.8, 2.6), ("#3C6A70", "#7A4A6A")[q > 0], h, bevel=0.04); L.cone((0, 0, 3.3), 2.6, 0.05, 1.4, "#3A2A56", h, verts=4, rot=(0, 0, R(45))); [box((a, -1.42, 1.45), (0.7, 0.04, 0.8), "#FFC873", h, emit=2.4) for a in (-0.85, 0.85)]; cyl((2.75 * q, 12 * k - 2, 1.5), 0.05, 3.0, "#22222C", H_, verts=10); ball((2.75 * q, 12 * k - 2, 3.05), 0.22, "#FFE0A0", H_, emit=10.0, seg=14); ball((3.3 * q, 12 * k + 7.5, 0.6), 0.75, "#2F6A58", H_, seg=16)
    return T_, H_


def ride(close=False):
    def build():
        T_, H_ = rush(); r, g, cs = in_cart(T_); lf = [ball((0, 0, 0), 0.10, "#6CC24A", r, scale=(1.2, 0.35, 0.8), seg=14) for _ in range(6)]
        def anim(t, d):
            H_.location.y = (t * 20.0) % 12 - 12; q = bounce(t); s_ = math.sin(math.pi * beat(t)); r.location = (0.28 * math.sin(t * 3.3), 0, 0.03 * abs(math.sin(t * 31))); r.rotation_euler = (0, R(5 * math.sin(t * 3.3 + 1)), R(9 * math.cos(t * 3.3))); thump(cs, t, 0.9)
            if not close and t < d * 0.45:
                [g.hand(k, (0.42 * k, -0.22, 0.16), "fist") for k in (-1, 1)]; g.mouth("scream"); g.face((0.14, 0.0), 0.0, (0, 0), 0); g.head(nod=-7, turn=8 * math.sin(t * 21))
            else:
                [g.hand(k, (0.46 * k, -0.14, 0.72 + 0.13 * (s_ if k > 0 else -s_)), "fist") for k in (-1, 1)]; g.mouth("grin"); g.face((-0.02, 0.07), 0.44, (0, 0), 0); g.head(nod=12 * q, tilt=11 * s_)
            for i, o in enumerate(lf):
                u = (t * 2.1 + i / 6) % 1; o.location = (0.2 * math.sin(i * 2.1) + 0.5 * u * math.sin(i), 0.1 + 3.0 * u, 1.85 + 0.6 * u); o.rotation_euler = (9 * u, 5 * u, 0)
            if close:
                cam2((0.75, -2.7, 0.95), (0.08, 0, 1.22), 28, 2.2, 2.6)
            else:
                cam2((0.20, -4.2 + 0.3 * math.sin(t * 2), 1.45), (0.0, 0, 1.12), 30, 2.4, 4.0)
        return anim
    build.__name__ = "ride2" if close else "ride"; return build


def ninety():
    """the police measures him"""
    evening(); box((0, 0.3, -0.03), (60, 3.4, 0.08), "#4A3F66"); box((0, -5, -0.06), (60, 8, 0.1), CORAL); box((0, 22, -0.08), (60, 40, 0.1), "#35523C"); [box((-12 + 2.4 * k, 0.1, 0.02), (1.2, 0.10, 0.02), "#FFD27A", emit=0.5) for k in range(11)]; fence2(4.6); c = officer((0.62, 2.1, 0), -16); rg = empty((0, -0.10, 0.08), c.arms[-1]["hd"]); rbox((0, -0.10, 0.04), (0.17, 0.34, 0.20), "#22222C", rg, bevel=0.04); cyl((0, -0.30, 0.04), 0.10, 0.10, "#8A919C", rg, verts=20, rot=(R(90), 0, 0))
    s = empty((-0.95, 2.5, 0)); cyl((0, 0, 1.1), 0.045, 2.2, "#C9CED6", s, verts=12); rbox((0, -0.06, 2.15), (1.15, 0.06, 0.95), "#F5C518", s, bevel=0.06); text("SCHOOL", (0, -0.10, 2.34), 0.25, "#15151C", s, extrude=0.004); text("ZONE 15", (0, -0.10, 2.03), 0.25, "#15151C", s, extrude=0.004); r, g, cs = in_cart(); dp = empty((0.62, 1.55, 2.35)); rbox((0, 0.03, 0), (0.78, 0.05, 0.44), "#15151C", dp, bevel=0.05); text("90", (0, -0.02, 0), 0.38, "#FF3A2A", dp, extrude=0.006, emit=4.0); ln = [rbox((0, 0, 0), (1.9, 0.02, 0.03), "#FFF6DC", None, bevel=0.002, emit=1.5) for _ in range(6)]
    def anim(t, d):
        k = d * 0.30; q = t - k; x = -5.5 + 16.0 * max(0, q) / 0.62; r.location = (x, 0.3, 0.03 * abs(math.sin(t * 30))); r.rotation_euler = (0, 0, R(90)); [setattr(l, "location", (x - 1.9 - 0.3 * (i % 3), 0.1 + 0.1 * i, 0.5 + 0.25 * i)) for i, l in enumerate(ln)]; [show(l, 0 < q < 0.7) for l in ln]; [g.hand(v, (0.45 * v, -0.10, 0.76), "open") for v in (-1, 1)]; g.mouth("scream"); g.face((0.12, 0), 0.05, (0, 0)); g.head(turn=-30); c.hand(-1, (-0.22, -0.40, 0.44), "fist"); c.hand(1, (0.40, -0.06, 0.05) if q < 0.4 else (0.30, -0.14, 0.78), "fist" if q < 0.4 else "open"); hitt = q > 0.34; c.mouth("scream" if hitt else "flat"); c.face((0.14, 0.0) if hitt else (-0.06, 0.03), 0.0 if hitt else 0.45, (max(-1, min(1, x / 2)), -0.1), 0); c.head(turn=max(-38, min(38, 18 * x))); u = snap((q - 0.36) / 0.18); dp.scale = (max(0.001, u * (1 + 0.06 * math.sin(t * 16))),) * 3; cam2((0, -4.9, 1.70), (0, 1.0, 1.22), 33, 2.6, 6.2)
    return anim


def fly():
    """over the moon"""
    sky("#C8567A", "#1B1B46", 0.6); light((-2.4, -4.2, 2.6), (0, 0, 1.4), 220, 1.5, "#FFD9A8"); light((2.6, 2.4, 2.6), (0, 0, 1.4), 180, 1.2, "#6FE0E8"); ball((0.5, 16, 2.4), 4.1, "#FFE9BE", emit=1.1, seg=40); [ball((0.5 + x * 4.1, 12.1, 2.4 + z * 4.1), k * 4.1, "#F0CF98", scale=(1, 0.2, 1), emit=0.9, seg=20) for x, z, k in ((-0.45, 0.35, 0.14), (0.4, -0.35, 0.11), (0.3, 0.5, 0.07))]; cs_ = []
    for x, y, z, k in ((-2.6, 7, 0.2, 1.3), (2.8, 8, 3.9, 1.1), (3.6, 7, 0.0, 1.5), (-3.4, 9, 3.6, 1.0)):
        c = empty((x, y, z)); c.scale = (k,) * 3; [ball((a, 0, b), q, "#8A5A8A", c, seg=18) for a, b, q in ((-0.6, 0, 0.45), (0, 0.15, 0.62), (0.65, 0, 0.48), (0.2, -0.12, 0.5))]; cs_.append((c, x))
    r, g, sp = in_cart(); o = granny((-1.02, 0.2, 0), 30); o.root.scale = (0.001,) * 3; b = empty((-1.0, -0.3, 1.5)); ball((0, 0, 0), 0.19, "#F4F0E6", b, scale=(1.3, 0.85, 0.9)); ball((0.17, -0.04, 0.16), 0.150, "#F4F0E6", b); aim(rod(0.045, "#FFA51F", b, r2=0.006), (0.28, -0.08, 0.14), (0.46, -0.10, 0.10)); [ball((0.19 + 0.10 * q, -0.17 + 0.03 * q, 0.19), 0.055, "#FFFFFF", b, rough=0.1, seg=16) for q in (-1, 1)]; pu = [ball((0.19 + 0.10 * q, -0.215 + 0.03 * q, 0.19), 0.026, "#15151A", b, seg=12) for q in (-1, 1)]; w_ = [empty((0, 0.12 * q, 0.06), b) for q in (-1, 1)]; [ball((-0.03, 0.18 * q, 0.02), 0.20, "#C9C2D8", w, scale=(0.75, 1.1, 0.18), seg=16) for q, w in zip((-1, 1), w_)]
    def anim(t, d):
        u = t / d; [setattr(c.location, "x", x - 2.2 * u) for c, x in cs_]; r.location = (0.30, 0, 0.25 + 0.55 * math.sin(math.pi * (0.15 + 0.75 * u))); r.rotation_euler = (0, R(-20 + 52 * u), R(56)); thump(sp, t, 0.6); dn = u > 0.66; [g.hand(k, (0.47 * k, -0.06, 0.74 + 0.05 * math.sin(t * 5 + k)), "open") for k in (-1, 1)]; g.mouth("grin" if not dn else "flat"); g.face((0.0, 0.07) if not dn else (0.15, -0.02), 0.44 if not dn else 0.0, (0, 0.2) if not dn else (0, -1.0), 0); g.head(turn=-34, nod=-8 if not dn else 12); b.location.z = 1.5 + 0.12 * math.sin(t * 4); [setattr(w, "rotation_euler", (R(45 * q * math.sin(t * 17)), 0, 0)) for q, w in zip((-1, 1), w_)]; cam2((0, -4.7 + 0.3 * u, 1.55), (0, 0, 1.25), 35)
    return anim


DROP_IN = 0.34


def splash():
    """back where it all began"""
    pool2(); chair2(3.0, 1.0, -25); S_ = [swimmer(x, y, k) for k, (x, y) in enumerate(((-1.45, 1.7), (1.45, 1.8), (-2.5, 3.9), (2.5, 4.2)))]; r, g, cs = in_cart(); dr = [ball((0, 0, 0), 0.20, ("#8FEAF2", "#3FC4DA", "#E6FBFF")[k % 3], rough=0.06, emit=0.35, seg=14) for k in range(64)]; rn = random.Random(3); V = [(rn.uniform(0, 6.283), rn.uniform(0.3, 2.6), rn.uniform(4.0, 8.5), rn.uniform(0.5, 1.5)) for _ in dr]
    def anim(t, d):
        k = d * DROP_IN; u = min(1, t / k); waves(S_, t); r.location = (-3.4 + 3.4 * u, 2.9, 6.2 - 6.6 * u * u) if u < 1 else (0, 2.9, -4); r.rotation_euler = (R(-50 * u), R(30 * u), R(180 - 30 * u)); [g.hand(v, (0.45 * v, -0.10, 0.76), "open") for v in (-1, 1)]; g.mouth("scream"); g.face((0.13, 0), 0.0, (0, 0)); q = t - k
        for o, (a, v, h, s) in zip(dr, V):
            on = q > 0 and h * q - 9.0 * q * q > -0.6; show(o, on); o.location = (v * 1.1 * q * 1.6 * math.cos(a) + 0.5 * math.cos(a), 2.7 + v * 1.1 * q * 1.3 * math.sin(a) + 0.3 * math.sin(a) - 1.2 * q, -0.1 + h * max(0, q) - 9.0 * max(0, q) ** 2 * 0.75); o.scale = (s, s, s * 1.5)
        if q > 0:
            [setattr(z.root.location, "z", -0.62 + 1.2 * max(0, math.sin(min(1, q / 0.7) * math.pi)) * (1 - 0.3 * (i > 1))) for i, z in enumerate(S_)]
        s = 0.09 * math.sin(t * 70) * math.exp(-max(0, q) * 6) * (q > 0); cam2((s, -4.5, 2.5 + s), (0, 1.9, 0.85), 32, 2.8, 6.2)
    return anim


def stillin():
    """they have had enough"""
    pool2(); S_ = [swimmer(x, y, k) for k, (x, y) in enumerate(((-0.72, 1.35), (0.72, 1.45), (0.0, 2.7), (-2.0, 3.2), (2.0, 3.4)))]; [setattr(o.root, "rotation_euler", (0, 0, R(a))) for o, a in zip(S_, (10, -10, 0, 14, -14))]
    def anim(t, d):
        waves(S_, t, True); S_[0].face((-0.11, 0.06), 0.40, (0.2, 0), 0); S_[0].mouth("scream" if math.sin(t * 15) > -0.2 else "frown"); S_[0].hand(1, (0.34, -0.22, 0.66 + 0.08 * math.sin(t * 15)), "fist"); cam2((0, -2.9 + 0.5 * ease(t / d), 1.75), (0, 1.3, 0.70), 34, 1.8, 4.1)
    return anim


def dry():
    """not a drop left"""
    pool2(True); S_ = [extra((x, y, -1.2), a, k, lid=0.1) for k, (x, y, a) in enumerate(((-1.35, 1.9, 12), (1.45, 2.1, -12), (-2.5, 4.0, 18), (2.5, 4.3, -16), (0.9, 4.9, -4)))]; [torus((0, 0, 0.44), 0.42, 0.135, ("#FF5FA8", "#FFD23F", "#FF8A3A", "#8ED14F", "#F4F4F8")[k % 5], g.root, major=36, minor=12) for k, g in enumerate(S_)]; r, g, cs = in_cart(); r.location = (0.0, 2.4, -0.62); r.rotation_euler = (R(-14), R(64), R(150)); fi = ball((0, 0, 0), 0.11, "#FF8A3A", None, scale=(1.5, 0.6, 1), seg=16); ft = flat([(0, 0), (0.15, 0.10), (0.15, -0.10)], "#FF8A3A", fi)
    def anim(t, d):
        for i, o in enumerate(S_):
            w = math.sin(t * 11 + i); up = t > d * 0.42; o.root.location.z = -1.2 + 0.16 * abs(w) * up; [o.hand(q, (0.36 * q, -0.12, 0.76 + 0.06 * w) if up else (0.42 * q, -0.1, 0.10), "fist" if up else "open") for q in (-1, 1)]; o.mouth("grin" if up else "flat"); o.face((0.08, 0.03), 0.05 if up else 0.12, (0, -0.8 if not up else 0), 0); o.head(nod=10 if not up else -5)
        g.mouth("flat"); g.face((0.08, 0), 0.2, (0, 0), blink(t, 1.3)); fi.location = (-0.6, 1.2, -1.02 + 0.30 * abs(math.sin(t * 13))); fi.rotation_euler = (0, R(40 * math.sin(t * 19)), 0); cam2((0, -3.7 + 0.3 * t / d, 2.85), (0, 2.4, -0.45), 33, 3.0, 6.2)
    return anim


def medal():
    """a hero"""
    pool2(); S_ = [extra((x, 1.0 + 0.3 * (k % 2), 0), a, k, lid=0.15) for k, (x, a) in enumerate(((-1.25, 14), (1.25, -14), (-2.1, 20), (2.1, -20)))]; rbox((0, 0.15, 0.17), (1.1, 0.9, 0.34), "#F4EBDD", bevel=0.05); text("HERO", (0, -0.31, 0.17), 0.24, "#E2352F", extrude=0.006); g = stuntman((0, 0.15, 0.34), 0); m = empty((0, -0.33, 0.12), g.body); cyl((0, 0, 0), 0.155, 0.045, "#F5C518", m, verts=32, rot=(R(90), 0, 0), rough=0.15); text("#1", (0, -0.03, 0), 0.14, "#8A5A12", m, extrude=0.003); [aim(rod(0.028, "#E2352F", g.body), (0, -0.325, 0.24), (0.14 * q, -0.20, 0.44)) for q in (-1, 1)]; rn = random.Random(6); cf = [(rbox((0, 0, 0), (0.09, 0.01, 0.05), ("#FF5FA8", "#FFD23F", "#8FE0C8", "#F4F4F8")[k % 4], bevel=0.002, emit=0.3), rn.uniform(-1.8, 1.8), rn.uniform(-0.9, 1.4), rn.random(), rn.uniform(0.7, 1.2)) for k in range(54)]
    def anim(t, d):
        for o, x, y, p, v in cf:
            o.location = (x + 0.15 * math.sin(t * 4 + p * 9), y, 3.0 - ((p * 3 + t * v * 1.4) % 3.0)); o.rotation_euler = (t * 5 + p * 7, t * 4 + p * 5, p * 6)
        for i, o in enumerate(S_):
            w = math.sin(t * 15 + i); [o.hand(q, (0.17 * q + 0.05 * w * q, -0.34, 0.44), "open", rot=(0, -20 * q, 0)) for q in (-1, 1)]; o.mouth("grin"); o.face((0.05, 0.03), 0.16, (-0.6 * (1 if o.root.location.x > 0 else -1), 0.2), blink(t + i, 1.9))
        [g.hand(q, (0.34 * q, -0.08, 0.08), "fist", out=2.6) for q in (-1, 1)]; g.mouth("grin"); g.face((-0.03, 0.07), 0.42, (0, 0.1), blink(t, 1.6)); g.head(nod=-10, tilt=4 * math.sin(t * 3)); m.rotation_euler = (0, R(7 * math.sin(t * 6)), 0); cam2((0, -4.4 + 0.5 * t / d, 1.55), (0, 0, 1.28), 35, 1.6)
    return anim


def nah():
    pool2(); g = stuntman((0, -0.1, 0), 0); cyl((0, -0.33, 0.12), 0.155, 0.045, "#F5C518", g.body, verts=32, rot=(R(90), 0, 0), rough=0.15); [aim(rod(0.028, "#E2352F", g.body), (0, -0.325, 0.24), (0.14 * q, -0.20, 0.44)) for q in (-1, 1)]; S_ = [swimmer(x, y, k) for k, (x, y) in enumerate(((-1.35, 2.6), (1.3, 3.0)))]
    def anim(t, d):
        waves(S_, t); g.hand(1, (0.42, -0.32, 0.52 + 0.03 * math.sin(t * 9)), "open", rot=(0, 18 * math.sin(t * 9), 0)); g.hand(-1, (-0.42, -0.06, 0.05)); g.talk(t, 0.05, d - 0.35, "smirk"); g.face((0.0, 0.07), 0.48, (0.2, 0), blink(t, 1.7)); g.head(nod=-7, tilt=-6, turn=6 * math.sin(t * 7)); cam2((0.05, -3.2 + 0.2 * t / d, 1.52), (0.05, 0, 1.20), 37, 1.1)
    return anim


def record():
    """and you"""
    yard2(); y = kid((0, 0, 0), 0); p = phone2(y.arms[1]["hd"], (0, -0.09, 0.16), 1.25, "#20202C", on=0.1); n = empty((0, -0.035, 0.0), p); text("0:00", (0, 0, 0.0), 0.085, "#FFFFFF", n, extrude=0.002, emit=1.5); dt = ball((0, -0.01, -0.12), 0.030, "#FF2A2A", n, emit=5.0, seg=14)
    def anim(t, d):
        a = d * 0.40; u = snap((t - 0.05) / 0.22); y.hand(1, Vector((0.42, -0.10, 0.10)).lerp(Vector((0.34, -0.36, 0.44)), u), "fist"); y.hand(-1, (-0.42, -0.06, 0.04)); y.mouth("flat" if t < d * 0.72 else "frown"); y.face((0.02, 0.02) if t < a else (0.10, -0.03), 0.52 if t < a else 0.22, (0.8, -0.4) if t < d * 0.62 else (0, 0), blink(t, 1.9)); y.head(turn=14 if t < d * 0.62 else 0, nod=5 if t < d * 0.62 else 0, tilt=-3); z = ease(t / d); cam2((0.10, -3.5 + 1.0 * z, 1.50), (0.08, 0, 1.12 + 0.10 * z), 37, 1.2)
    return anim


TAGS = []
CAPS = dict(font="Poppins ExtraBold", size=92, y=1265, upper=False, edge=26, maxw=860, n=3, chars=15)


def touch(f, t, sh, end):
    import cv2, numpy as np
    s = 2.5 if sh["ride"][0] <= t < sh["ride2"][1] else 0.0; L_ = sh["splash"]
    for q, amp in ((t - sh["kick"][0] - HIT, 24.0), (t - sh["orbit"][0], 18.0), (t - L_[0] - DROP_IN * (L_[1] - L_[0]), 24.0), (t - sh["helmet"][0] - 0.46 * (sh["helmet"][1] - sh["helmet"][0]), 10.0)):
        if 0 <= q < 0.30:
            s = max(s, amp * (1 - q / 0.30))
    return cv2.warpAffine(f, np.float32([[1.03, 0, -16 + s * math.sin(t * 71)], [0, 1.03, -28 + s * math.cos(t * 59)]]), (1080, 1920), borderMode=cv2.BORDER_REFLECT) if s else f


BLUR = {"chase", "ninety"}
CAPY = {k: 1535 for k in ("eleven", "rodeo", "there", "sitting", "pants", "hill", "nobrakes", "theme", "cart")}      # lower where the joke is in the middle
GAP = 0.08                                                      # he hardly breathes
REST = {3: (0.05, 0.30), 6: (0.0, 0.20), 8: (0.0, 0.10), 10: (0.0, 0.20), 13: (0.0, 0.15), 16: (0.0, 0.10), 17: (0.0, 0.35), 19: (0.0, 0.25), 21: (0.0, 0.30), 25: (0.0, 0.15), 28: (0.05, 0.35), 29: (0.0, 0.40)}
SHOTS = [("post", 0, 1, post), ("eleven", 1, 0.42, eleven), ("moms", 1, 0.58, moms), ("quits", 2, 1, quits), ("creator", 3, 1, creator), ("still_in", 4, 1, still_in), ("helmet", 5, 1, helmet), ("salad", 6, 1, salad),
         ("versus", 7, 1, versus), ("noask", 8, 1, noask), ("kick", 9, 1, kick), ("lookup", 10, 1, lookup), ("pocket", 11, 1, pocket), ("again", 12, 1, again), ("cleats", 13, 1, cleats), ("orbit", 14, 1, orbit),
         ("rodeo", 15, 1, rodeo), ("there", 16, 1, there), ("sitting", 17, 1, sitting), ("chase", 18, 1, chase), ("pants", 19, 1, pants), ("cart", 20, 0.44, cart), ("hill", 20, 0.56, hill), ("nobrakes", 21, 0.62, nobrakes), ("theme", 21, 0.38, theme),
         ("push", 22, 0.28, push), ("ride", 22, 0.44, ride(False)), ("ride2", 22, 0.28, ride(True)), ("ninety", 23, 1, ninety), ("fly", 24, 1, fly), ("splash", 25, 0.58, splash), ("stillin", 25, 0.42, stillin), ("dry", 26, 1, dry), ("medal", 27, 1, medal), ("nah", 28, 1, nah), ("record", 29, 1, record)]
