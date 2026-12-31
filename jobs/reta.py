"""Your meathead friend, 2: the best friend who has been going for one week. The joke is that nothing about him changed. No drug is shown, nobody praises it. The muscles for the show are balloons."""
from bits import *
import kit, gym
from gym import gymroom, Bro, barbell, KIDG, lot
from crane2 import hairdo

kit.DROP = "pose"
TANK = "#FF3FA4"
PAL = dict(skin="#D98A52", shirt="#D98A52", scrubs=TANK, vest=None, pants="#22262E", boots="#F4F4F6", hat=None, hair="#2A1B12", mustache=False, wide=0.80, mouth="grin", brow=(0.03, 0.08), lid=0.46)


def pal(loc=(0, 0, 0), rot=0, bud=False, air=0, shades=False, **k):
    """air = how many balloons are under his shirt (0 or 9)"""
    g = Guy(loc, rot, **{**PAL, "bud": bud, **k}); n = g.neck; hairdo(g, PAL["hair"]); t = torus((0, 0.01, 0.560), 0.335, 0.034, "#FFFFFF", n, rot=(R(5), 0, 0), major=36, minor=10); t.scale = (1.0, 0.98, 1.3)
    for q in (-1, 1):                                                           # a moustache he is proud of, tank straps, a belt that is far too big
        [ball((q * (0.03 + 0.03 * i), -0.318 + 0.008 * i, 0.232 - 0.004 * i), 0.014, "#2A1B12", n, scale=(1.4, 0.6, 0.6)) for i in range(3)]; aim(rod(0.036, TANK, g.body), (0.115 * q, -0.20, 0.44), (0.125 * q, -0.02, 0.665))
    b = torus((0, 0, 0.10), 0.272, 0.046, "#7A4A26", g.body, major=36, minor=10); b.scale = (0.98, 0.86, 1.5); rbox((0, -0.255, 0.10), (0.17, 0.06, 0.17), "#E8C13A", g.body, bevel=0.02); text("GOAT", (0, -0.262, 0.335), 0.155, "#FFFFFF", g.body, extrude=0.008)
    if shades:
        for q in (-1, 1):
            rbox((0.125 * q, -0.335, 0.425), (0.22, 0.05, 0.16), "#15151A", n, bevel=0.04, rough=0.1)
        aim(rod(0.012, "#15151A", n), (-0.05, -0.34, 0.45), (0.05, -0.34, 0.45))
    g.air = []
    for k_, (x, y, z, r) in enumerate(((-0.20, -0.17, 0.46, 0.200), (0.20, -0.17, 0.46, 0.200), (-0.38, 0.0, 0.57, 0.175), (0.38, 0.0, 0.57, 0.175), (-0.19, 0.04, 0.64, 0.13), (0.19, 0.04, 0.64, 0.13), (-0.12, -0.22, 0.24, 0.125), (0.12, -0.22, 0.24, 0.125), (0.0, -0.24, 0.08, 0.11))[:air]):
        e = empty((x, y, z), g.body); c = ("#2F8FF0", "#FFC71F", "#3CC65A", "#F0483E", "#FF8A1F", "#9B5BE0", "#F0483E", "#3CC65A", "#2F8FF0")[k_]; ball((0, 0, 0), r, c, e, scale=(1.08, 0.80, 0.94) if k_ < 2 else (1, 0.95, 1.06), rough=0.12); L.cone((0, -r * 0.2, -r * 1.08), 0.03, 0.008, 0.05, c, e, verts=10); g.air.append(e)
    if air:                                                                     # one that slipped out
        e = empty((0.40, -0.12, 0.30), g.body); ball((0, 0, 0), 0.10, "#FF3FA4", e, scale=(1, 1, 1.12), rough=0.08); L.cone((0, 0, -0.12), 0.026, 0.006, 0.04, "#F01E1E", e, verts=10); g.air.append(e)
    return g


def lats(g, t, k=0.0):
    """arms held away from the body as if there was something in between"""
    w = 0.02 * math.sin(t * 5); [g.hand(q, (0.60 * q, -0.10 - 0.06 * k, 0.12 + w), "fist", out=3.2) for q in (-1, 1)]


def flex(g, t, side=1):
    w = 0.03 * math.sin(t * 14); g.hand(side, (0.42 * side, -0.12, 0.86 + w), "fist", out=5.0); g.hand(-side, (-0.28 * side, -0.34, 0.12), "fist", out=1.6)


def bump(g, side=1, r=0.045):
    """the pump"""
    return ball((0.415 * side, -0.055, 0.645), r, "#E98A5A", g.body, rough=0.35)


room = lambda: gymroom()
plain = lambda: gymroom(sign=False)
KID_ = lambda: Guy(**KIDG)


# ------------------------------------------------------------------ 0: one week
def walkin():
    room(); g = pal(); j = empty((0, -0.10, -0.24), g.arms[-1]["hd"]); cyl((0, 0, 0), 0.15, 0.36, "#8FD8F5", j, verts=28, rough=0.1); cyl((0, 0, 0.23), 0.07, 0.10, "#FFFFFF", j, verts=20); torus((0, 0, 0.27), 0.075, 0.018, "#2F6FE0", j, rot=(R(90), 0, 0), major=20, minor=6)
    def anim(t, d):
        w = math.sin(t * 6.5); g.root.location = (0.07 * w, 2.1 - 2.5 * t / d, 0.03 * abs(math.cos(t * 6.5))); g.body.rotation_euler = (R(-5), R(5 * w), R(13 * w)); g.hand(-1, (-0.58, -0.12, 0.12), "fist", out=3.2); g.hand(1, (0.60, -0.10, 0.12), "fist", out=3.2); g.mouth("flat"); g.face((-0.01, 0.10), 0.44, (0, 0), 0, blink(t, 1.9)); g.head(nod=-8, tilt=4 * w, turn=-10 * w); y = g.root.location.y; cam((0, y - 3.9, 1.85), (0, y, 1.55), 38)
    return anim


def mirror():
    """what he sees"""
    gymroom(sign=False); g = pal((-0.62, -0.75, 0), 158); F = "#E8C13A"; rbox((0.42, 0.62, 1.62), (1.62, 0.10, 2.75), F, bevel=0.04); rbox((0.42, 0.57, 1.62), (1.44, 0.08, 2.57), "#BFE6F2", bevel=0.02, rough=0.1); b = Bro((0.42, 0.10, -0.03), -4, hair="#2A1B12", tank=TANK, skin=PAL["skin"]); b.root.scale = (0.88, 0.45, 0.88); st = stars(5)
    def anim(t, d):
        b.flex(t); b.mouth("grin"); b.face((0.03, 0.09), 0.34, (-0.2, 0), 0, blink(t, 1.6)); b.head(tilt=5 * math.sin(t * 4)); flex(g, t, 1); g.hand(-1, (-0.42, -0.12, 0.86), "fist", out=5.0); g.head(tilt=5 * math.sin(t * 4), turn=-8); g.face((0.03, 0.09), 0.34)
        for k, o in enumerate(st):
            a = t * 1.5 + k * 1.257; o.location = (0.42 + 0.72 * math.cos(a), -0.30, 1.85 + 0.95 * math.sin(a)); o.scale = (1.0 + 0.8 * math.sin(t * 7 + 2 * k),) * 3
        cam((0.02, -5.0 + 0.3 * t / d, 1.95), (0.02, 0, 1.58), 38)
    return anim


def pair(bg=room, **k):
    bg(); return pal((0.56, 0, 0), -14, **k), Guy((-0.60, 0, 0), 16, **KIDG)


def dont():
    g, y = pair()
    def anim(t, d):
        u = snap((t - 0.10) / 0.2); y.hand(1, Vector((0.38, -0.2, 0.1)).lerp(Vector((0.58, -0.30, 0.55)), ease(t / 0.2) * (1 - 0.5 * u)), "open", rot=(0, 60, 0)); y.hand(-1, (-0.38, -0.12, 0)); y.mouth("flat"); y.face((0.09, 0.02), 0.2, (0.6, 0), 0, blink(t, 1.7)); y.head(turn=16)
        g.hand(-1, Vector((-0.55, -0.1, 0.12)).lerp(Vector((-0.40, -0.46, 0.60)), u), "open", out=1.8); g.hand(1, (0.60, -0.10, 0.12), "fist", out=3.2); g.talk(t, 0.12, d - 0.2); g.face((0.0, 0.09), 0.42, (-0.5, 0), 0, blink(t, 2.2)); g.head(turn=-12, nod=-5, tilt=-5); g.body.rotation_euler = (0, R(5 * u), 0); cam((0, -4.2, 1.80), (0, 0, 1.52), 39)
    return anim


same = solo("same", plain, KID_, look=(0.4, 0), brow=(0.02, 0.02), lid=0.42, tilt=0, tail=0.35)
jealous = solo("jealous", room, pal, lambda g, t, d: (g.hand(1, (0.40, -0.44, 0.42 + 0.03 * math.sin(t * 9)), "open", rot=(0, 30, 0)), g.hand(-1, (-0.60, -0.10, 0.12), "fist", out=3.2)), look=(-0.4, 0), brow=(-0.02, 0.10), lid=0.5, nod=-6, dist=3.1)


# ------------------------------------------------------------------ 1: Gary
def cooler(parent):
    r = empty((0, 0, 0), parent); rbox((0, 0, 0), (0.52, 0.36, 0.34), "#2F6FE0", r, bevel=0.05); rbox((0, 0, 0.21), (0.56, 0.40, 0.09), "#FFFFFF", r, bevel=0.03); text("GARY'S", (0, -0.185, 0.0), 0.13, "#FFFFFF", r, extrude=0.004); return r


def proud():
    room(); g = pal(); c = cooler(g.body)
    def anim(t, d):
        u = snap(t / 0.25); c.location = (0, -0.46, 0.10 + 0.24 * u); [g.hand(q, (0.29 * q, -0.46, 0.08 + 0.24 * u), "fist", out=1.6) for q in (-1, 1)]; g.mouth("grin"); g.face((0.06, 0.08), 0.36, (0, -0.6 if t < d * 0.45 else 0), 0, blink(t, 1.7)); g.head(nod=8 if t < d * 0.45 else 0, tilt=5); cam((0, -3.4, 1.80), (0, 0, 1.48), 39)
    return anim


def gary():
    """a man with a folding table"""
    day(0.7, (50, 0, 40), 2.2); fill((0.4, -3.6, 2.0), (0, 0, 1.6), 130, 1.6, "#FFEBD0"); box((0, 2.2, 2.4), (14, 0.3, 6), "#8C5A44"); [box((-6 + 1.0 * k + 0.5 * (j % 2), 2.04, 0.3 + 0.5 * j), (0.94, 0.02, 0.44), ("#9A6650", "#7F4F3C", "#935F4A")[(k * 3 + j) % 3]) for k in range(13) for j in range(9)]; box((0, 0, -0.05), (16, 16, 0.1), "#5C6470"); rbox((1.75, 1.0, 0.75), (1.5, 1.2, 1.5), "#3E7A56", bevel=0.06); rbox((1.75, 0.95, 1.55), (1.6, 1.3, 0.14), "#2F5F43", rot=(R(-8), 0, 0), bevel=0.04)
    g = Guy((0, 0.25, 0), 0, skin="#E3B08C", shirt="#C9B48A", vest=None, pants="#5B6470", hat="#4A4038", hair="#5A4636", mustache=True, mouth="grin", brow=(0.02, 0.09), lid=0.45); g.wide = 1; rbox((0, -0.55, 0.92), (1.55, 0.55, 0.07), "#E9ECEF", bevel=0.02); [aim(rod(0.025, "#8A919C"), (0.65 * q, -0.55, 0.9), (0.70 * q, -0.55, 0.0)) for q in (-1, 1)]; c = cooler(None); c.location = (-0.40, -0.55, 1.14); p = empty((0.36, -0.83, 0.70)); rbox((0, 0, 0), (0.92, 0.03, 0.42), "#FFE14D", p, bevel=0.01); text("PROBABLY", (0, -0.025, 0.08), 0.135, "#1B1F27", p, extrude=0.002); text("FINE", (0, -0.025, -0.10), 0.165, "#E2352F", p, extrude=0.002)
    def anim(t, d):
        g.mouth("grin"); g.face((0.02, 0.09), 0.42, (0.9 * math.sin(t * 6), 0), 0, blink(t, 1.3)); g.head(turn=14 * math.sin(t * 6), tilt=4); g.hand(1, (0.46, -0.34, 0.62), "open", rot=(0, 20 * math.sin(t * 14), 0), out=1.3); g.hand(-1, (-0.36, -0.55, 0.34), "fist"); cam((0, -3.9 + 0.3 * t / d, 1.75), (0, 0, 1.42), 38)
    return anim


legal = solo("legal", plain, KID_, up((0.40, -0.36, 0.42), 0.05, rot=(0, 30, 0)), look=(0.4, 0), brow=(0.10, 0.0), lid=0.18, tilt=7)
worry = solo("worry", room, pal, lambda g, t, d: [g.hand(q, (0.52 * q, -0.32, 0.34 + 0.10 * math.sin(min(1, t / 0.5) * math.pi)), "open", rot=(0, 45 * q, 0), out=1.4) for q in (-1, 1)], look=(-0.3, 0.2), brow=(0.04, 0.10), lid=0.44, dist=3.1)


# ------------------------------------------------------------------ 2: the door
def door(close):
    def build():
        gymroom(sign=False); box((-2.05, 0.55, 2.0), (2.5, 0.3, 4.2), "#C96A22"); box((2.05, 0.55, 2.0), (2.5, 0.3, 4.2), "#C96A22"); box((0, 0.57, 3.35), (2.4, 0.3, 1.6), "#C96A22"); [rbox((0.83 * q, 0.42, 1.28), (0.10, 0.16, 2.56), "#FFFFFF", bevel=0.02) for q in (-1, 1)]; rbox((0, 0.42, 2.56), (1.76, 0.16, 0.10), "#FFFFFF", bevel=0.02); g = pal((0, 0.42, 0)); y = Guy((0.46, 1.6, 0), 0, **KIDG) if not close else None
        def anim(t, d):
            w = math.sin(t * 9); g.root.location = (0.03 * w, 0.42 - 0.10 * abs(w), 0); g.root.rotation_euler = (0, 0, R(7 * w)); [g.hand(q, (0.80 * q, -0.02, 0.26 + 0.05 * w * q), "fist", out=3.0) for q in (-1, 1)]
            if close:
                g.talk(t, 0.05, d - 0.2); g.face((0.06, 0.05), 0.36, (-0.4, 0), 0, blink(t, 1.8)); g.head(tilt=6, turn=-8); cam((0, -3.0, 1.85), (0, 0, 1.62), 39)
            else:
                g.mouth("frown" if t < d * 0.6 else "flat"); g.face((-0.05, 0.05), 0.2, (0.8 * w, -0.2), 0, 0); g.head(nod=5, turn=10 * w); y.mouth("flat"); y.face((0.02, 0.02), 0.42, (-0.6, 0), 0, blink(t, 1.6)); y.head(turn=-14); cam((0, -4.5, 1.95), (0, 0, 1.52), 38)
        return anim
    build.__name__ = "lats_" if close else "door"; return build


def whatlats():
    plain(); g = pal((0.62, 0, 0), 0); y = Guy((-0.42, -0.25, 0), 34, **KIDG)
    def anim(t, d):
        g.hand(-1, (-0.42, -0.05, 0.95), "fist", out=4.0); g.hand(1, (0.60, -0.10, 0.12), "fist", out=3.2); g.mouth("grin"); g.face((0.02, 0.10), 0.42, (-0.7, -0.5), 0, blink(t, 1.8)); g.head(turn=-18, nod=8); y.root.rotation_euler = (0, R(10), R(34)); y.talk(t, 0.05, d - 0.2); y.face((0.10, 0.01), 0.05, (0.6, -0.25 + 0.35 * math.sin(t * 11)), 0, 0); y.head(turn=14, nod=6); y.hand(1, (0.44, -0.40, 0.42), "open", rot=(0, 50, 0)); y.hand(-1, (-0.36, -0.1, 0)); cam((0.08, -3.8, 1.75), (0.08, 0, 1.50), 39)
    return anim


def pump():
    plain(); g = pal((-0.22, 0, 0), 0); m = bump(g, 1, 0.060)
    def anim(t, d):
        flex(g, t, 1); m.scale = (1 + 0.35 * abs(math.sin(t * 9)),) * 3; g.hand(-1, (-0.30, -0.30, 0.12), "fist", out=2.0); g.talk(t, 0.0, d - 0.15, "grin", "scream"); g.face((0.12, 0.08), 0.0, (0.8, 0.1), 0, 0); g.head(turn=28, tilt=5); z = ease(t / 0.35); cam(Vector((0, -3.4, 1.85)).lerp(Vector((0.10, -1.95, 1.68)), z), Vector((0, 0, 1.55)).lerp(Vector((0.08, 0, 1.55)), z), 39)
    return anim


def bite():
    """seen through a magnifying glass"""
    plain(); y = Guy((-0.18, 0, 0), 10, **KIDG); h = empty((0, -0.10, 0.30), y.arms[1]["hd"]); torus((0, 0, 0.12), 0.215, 0.028, "#22262E", h, rot=(R(90), 0, 0), major=36, minor=8); aim(rod(0.03, "#7A4A26", h), (0, 0, -0.11), (0, 0.06, -0.36)); g = ball((0, 0, 0.12), 0.205, "#DFF4FB", h, scale=(1, 0.12, 1), rough=0.05); show(g, False); big = ball((0, 0.02, 0.12), 0.175, "#FFFFFF", h, scale=(1, 0.25, 1), rough=0.2); pu = ball((0, -0.035, 0.12), 0.075, "#15151A", h, scale=(1, 0.3, 1), rough=0.2); ball((0.03, -0.062, 0.15), 0.02, "#FFFFFF", h, emit=1.0)
    def anim(t, d):
        y.hand(1, (0.17, -0.46, 0.62), "fist", out=1.8); y.hand(-1, (-0.38, -0.12, 0)); y.talk(t, 0.05, d - 0.35); y.face((0.10, 0.0), 0.12, (0.4, 0), 0, 0); y.head(turn=6, nod=4, tilt=5); pu.location.x = 0.03 * math.sin(t * 6); cam((0, -2.8 + 0.15 * t / d, 1.82), (0, 0, 1.64), 40)
    return anim


# ------------------------------------------------------------------ 3: the show
def stage(dark=False):
    world("#3A2A6B" if dark else "#6B4FC0", 0.42); fill((0.8, -5.0, 3.4), (0, 0, 1.4), 120, 1.8, "#FFF4DC"); lamp((-1.8, -1.0, 3.8), 60, "#FFD9A0", 0.6); rbox((0, 1.6, 0.0), (9, 6.4, 0.5), "#8A5A32", bevel=0.05); box((0, -1.62, 0.02), (9, 0.05, 0.44), "#E8C13A")
    for k in range(18):
        cyl((-4.6 + 0.54 * k, 3.6 + 0.10 * (k % 2), 3.0), 0.30, 6.2, "#C1213A" if k % 2 else "#A81A32", verts=20)
    rbox((0, 3.05, 4.15), (3.4, 0.10, 0.95), "#1B1F27", bevel=0.06); text("MR. MUSCLE", (0, 2.98, 4.24), 0.44, "#FFE14D", extrude=0.012, emit=1.6); text("AMATEUR NIGHT", (0, 2.98, 3.88), 0.20, "#FFFFFF", extrude=0.008, emit=1.0); [ball((-1.62 + 0.27 * k, 2.98, 4.70 if j else 3.62), 0.045, "#FFF3C0", emit=5.0) for k in range(13) for j in (0, 1)]


FL = 0.25                                                                      # the stage floor


def signup():
    plain(); g = pal((-0.52, 0, 0), 24); p = empty((0.60, 0.35, 1.72)); p.scale = (0.88,) * 3; rbox((0, 0, 0), (1.12, 0.05, 1.72), "#1B1F27", p, bevel=0.02); text("MR. MUSCLE", (0, -0.035, 0.56), 0.18, "#FFE14D", p, extrude=0.004, emit=0.5); text("SHOW", (0, -0.035, 0.34), 0.22, "#FF5FA8", p, extrude=0.004, emit=0.5); [box((0, -0.03, 0.10 - 0.16 * k), (0.86, 0.006, 0.012), "#FFFFFF", p) for k in range(5)]; sig = [box((-0.36 + 0.09 * k, -0.036, -0.02 + 0.03 * (k % 2)), (0.10, 0.01, 0.045), "#FF3FA4", p, rot=(0, R(35 if k % 2 else -35), 0), emit=0.6) for k in range(9)]
    def anim(t, d):
        u = min(1, t / (d * 0.75)); g.hand(1, (0.40 + 0.25 * u, -0.30, 0.80 + 0.03 * math.sin(t * 30)), "fist", out=1.4); g.hand(-1, (-0.58, -0.1, 0.12), "fist", out=3.2); [show(o, u * 9 > k) for k, o in enumerate(sig)]; g.mouth("grin"); g.face((0.03, 0.08), 0.36, (0.7, 0.1), 0, blink(t, 1.5)); g.head(turn=20, tilt=4); cam((0.05, -4.1, 1.85), (0.05, 0, 1.56), 39)
    return anim


def lineup():
    stage(); bs = [Bro((x, y, FL), r, hair=h, tank=c, skin=s) for x, y, r, h, c, s in ((-1.12, 1.0, 6, "#F1CF63", "#C6F135", "#DB9466"), (1.12, 1.0, -6, "#1C1410", "#3FA7F0", "#8E5B3C"))]; g = pal((0, 0.1, FL), 0, air=9)
    def anim(t, d):
        bs[0].flex(t); bs[1].flex(t + 0.4); [b.face((0.05, 0.05), 0.32, (0.8 * q, -0.5), 0, blink(t + 0.3 * q, 1.7)) for b, q in zip(bs, (1, -1))]; [b.head(turn=16 * q, nod=9) for b, q in zip(bs, (1, -1))]; [b.mouth("flat") for b in bs]; [g.hand(q, (0.44 * q, -0.14, 0.88 + 0.02 * math.sin(t * 12)), "fist", out=5.0) for q in (-1, 1)]; g.mouth("grin"); g.face((0.03, 0.09), 0.38, (0, 0), 0, blink(t, 1.4)); g.head(tilt=5 * math.sin(t * 5)); cam((0, -4.9 + 0.3 * t / d, 2.15), (0, 0, 1.90), 38)
    return anim


def back():
    """behind the stage"""
    world("#54607A", 0.55); fill((1.2, -4.0, 3.0), (0, 0, 1.4), 120, 1.8, "#FFF0D8"); box((0, 2.0, 2.5), (12, 0.2, 6), "#7A4FA8"); box((0, 0, -0.05), (12, 12, 0.1), "#59506B"); rbox((0.0, 1.85, 2.72), (1.5, 0.08, 0.5), "#1B1F27", bevel=0.04); text("ON STAGE", (0.0, 1.80, 2.70), 0.24, "#FF5147", extrude=0.006, emit=2.0); rbox((-1.35, 1.6, 0.6), (1.2, 0.6, 1.2), "#8A5A32", bevel=0.04)


def squeak():
    back(); g = pal((0.50, 0, 0), -10, air=9); y = Guy((-0.66, -0.1, 0), 20, **KIDG)
    def anim(t, d):
        p = max(0.0, math.sin(t * 9)); y.hand(1, (0.52 + 0.10 * p, -0.36, 0.46), "fist", out=1.2); y.hand(-1, (-0.36, -0.1, 0)); y.talk(t, 0.05, d - 0.15); y.face((0.10, 0.0), 0.12, (0.6, -0.2), 0, blink(t, 1.9)); y.head(turn=16); e = g.air[0]; e.scale = (1 + 0.10 * p, 1 - 0.28 * p, 1 + 0.10 * p); lats(g, t); g.mouth("flat"); g.face((0.08, 0.06), 0.25, (-0.7, -0.3), 0, 0); g.head(turn=-12); cam((-0.02, -4.1, 1.78), (-0.02, 0, 1.52), 39)
    return anim


pure = solo("pure", back, lambda: pal(air=9), lambda g, t, d: (flex(g, t, 1), [setattr(e, "scale", (1 + 0.04 * math.sin(t * 16 + k),) * 3) for k, e in enumerate(g.air)]), look=(-0.4, 0), brow=(-0.01, 0.10), lid=0.46, dist=3.2, at=1.62)


def onstage():
    stage(); g = pal((-2.2, 0.2, FL), 0, air=9)
    def anim(t, d):
        u = min(1, t / d); w = math.sin(t * 9); g.root.location = (-1.7 + 1.7 * u, 0.2, FL + 0.04 * abs(w)); g.root.rotation_euler = (0, R(4 * w), R(34 * (1 - u))); lats(g, t); g.mouth("grin"); g.face((0.03, 0.09), 0.36, (0, 0), 0, blink(t, 1.4)); g.head(tilt=5 * w); cam((0, -4.8, 2.0), (0, 0, 1.75), 38)
    return anim


stagebg = lambda: stage()


def onfloor(g):
    g.root.location = (0, 0, 0); return g


bud = bud_in("bud", lambda: (stage(), None), lambda: pal(air=9), "pose")


def leaking():
    back(); y = Guy((0, 0, 0), 0, **KIDG)
    def anim(t, d):
        [y.hand(q, (0.25 * q, -0.42, 0.78), "open", rot=(-14, 14 * q, 0), out=1.4) for q in (-1, 1)]; y.talk(t, 0.0, d - 0.12, "frown", "scream"); y.face((0.10, 0.02), 0.0, (0.4, 0), 0, 0); y.head(nod=4 * math.sin(t * 13), turn=6); cam((0, -3.0 + 0.2 * t / d, 1.75), (0, 0, 1.60), 39)
    return anim


def freaky():
    stage(); g = pal((0, 0, FL), 0, bud=True, air=9); hs = [ball((0, 0, 0), 0.03, "#FFFFFF", emit=0.4) for _ in range(6)]
    def anim(t, d):
        q = bounce(t); s = 1 - 0.62 * ease(t / d); g.air[1].scale = (s, s, s); g.hand(1, (0.42, -0.42, 0.46 - 0.04 * q), "thumb", out=1.4); g.hand(-1, (-0.46, -0.2, 0.42 - 0.04 * q), "fist", out=2.0); g.talk(t, 0.05, d - 0.2, "grin", "scream"); g.face((0.05, 0.10), 0.36, (-0.5, 0), 0, blink(t, 1.7)); g.head(nod=8 * q, tilt=6)
        for k, o in enumerate(hs):
            u = (t * 2.6 + k / 6) % 1; o.location = (0.20 + 0.75 * u, -0.45 - 0.2 * u, FL + 1.25 + 0.10 * math.sin(k * 2.0) * u * 3); o.scale = ((1 - u) * 1.4,) * 3
        cam((0, -3.2, 2.05), (0, 0, 1.84), 39)
    return anim


def pose():
    """the drop"""
    stage(True); g = pal((0, 0, FL), 0, bud=True, air=9); ls = [lamp((x, -1.2, 3.8), 10, c, 0.4) for x, c in ((-1.8, "#FF3FA4"), (-0.6, "#3FD0FF"), (0.6, "#FFE14D"), (1.8, "#7CFF5A"))]; st = stars(6)
    def anim(t, d):
        gym.disco(t, ls); q = bounce(t); k = min(2, int(beat(t) / 2)) if beat(t) > 0 else 0; s_ = math.sin(t * 38) * 0.012 * ease(t / d)
        if k == 0:
            [g.hand(z, (0.44 * z, -0.12, 0.90 + 0.03 * q), "fist", out=5.0) for z in (-1, 1)]
        elif k == 1:
            [g.hand(z, (0.13 * z, -0.50, 0.30), "fist", out=3.4) for z in (-1, 1)]
        else:
            g.hand(1, (0.56, -0.20, 1.06), "open", out=1.0); g.hand(-1, (-0.10, -0.46, 0.55), "fist", out=3.0)
        g.root.location = (s_, 0, FL - 0.04 * q); g.body.rotation_euler = (0, R((0, 0, 10)[k]), R((0, 14, -16)[k])); m = 1 + 0.16 * ease(t / d); [setattr(e, "scale", (m + 0.05 * math.sin(t * 23 + i),) * 3) for i, e in enumerate(g.air) if i != 1]; g.air[1].scale = (0.45,) * 3; g.mouth("grin"); g.face((0.02, 0.10), 0.96 if k < 2 else 0.2, (0, 0.2), 0, 0); g.head(nod=8 * q, tilt=8 * math.sin(math.pi * beat(t)))
        for i, o in enumerate(st):
            a = t * 1.6 + i * 1.047; o.location = (1.0 * math.cos(a), -0.4, FL + 1.55 + 0.95 * math.sin(a)); o.scale = (1.0 + 0.8 * math.sin(t * 7 + i * 2),) * 3
        cam((0, -4.1 + 0.4 * ease(t / d), 2.0), (0, 0, 1.78), 38)
    return anim


POPS = (0.10, 0.24, 0.36, 0.47, 0.57, 0.66)                                    # seconds into `fly`: the bangs, then he goes


def fly():
    stage(); g = pal((0, 0, FL), 0, bud=True, air=9); piv = empty((0, 0, FL + 1.15)); g.root.parent = piv; g.root.location = (0, 0, -1.15); star8 = [flat([(0.36 * (1 if k % 2 else 0.45) * math.sin(k * math.pi / 8), 0.36 * (1 if k % 2 else 0.45) * math.cos(k * math.pi / 8)) for k in range(16)], "#FFF6A8", None, thick=0.02, emit=4.0) for _ in range(6)]; order = (0, 3, 6, 2, 8, 7); puffs = [ball((0, 0, 0), 0.13, "#FFFFFF", seg=14, emit=0.4) for _ in range(12)]; hist = []
    def where(v):                                                               # a balloon that lost its knot
        return Vector((0.80 * math.sin(7.3 * v) * min(1, v * 3), 0.5 * math.sin(5.1 * v + 1) - 0.4 * math.sin(1), FL + 1.15 + 1.35 * abs(math.sin(4.1 * v)) * min(1, v * 3)))
    def anim(t, d):
        t0 = 0.76; v = max(0.0, t - t0); end = 1.45; f = min(v, end); land = ease((v - end) / 0.22); p = where(f); fl = Vector((0.05, -0.2, FL + 0.42)); piv.location = p.lerp(fl, land); a = 760 * f; piv.rotation_euler = (R(35 * math.sin(6 * f)) * (1 - land), R(a + (1260 - a) * land + 5 * math.sin(t * 24) * land * math.exp(-(v - end) * 2.5)), 0)
        for i, o in enumerate(star8):
            q = t - POPS[i]; e = g.air[order[i]]; show(o, 0 <= q < 0.11); o.location = (e.location.x * 1.1, -0.62, FL + 0.86 + e.location.z); o.scale = (0.6 + 6 * max(0, q),) * 3; show(e, q < 0)
        for i, e in enumerate(g.air):
            if i not in order:
                show(e, i == 9 and v <= 0 or (i != 9 and v < end * i / 9)); e.scale = (max(0.05, 1 - v / end),) * 3
        for i, o in enumerate(puffs):
            w = f - 0.05 * i; on = v > 0.02 and w > 0 and land <= 0; show(o, on); o.location = where(max(0, w)) + Vector((0, 0.1, 0)); o.scale = (max(0.05, 1 - i / 12) * 0.9,) * 3
        [g.hand(z, (0.50 * z, -0.12, 0.95 + 0.06 * math.sin(t * 21 + z)), "open", out=1.0) for z in (-1, 1)]; g.mouth("scream" if land < 1 else "flat"); g.face((0.12, 0.04), 0.0 if land < 1 else 0.35, (0, 0.2), 0 if land < 1 else 1.4, 0); g.head(tilt=8 * math.sin(t * 13) * (1 - land)); sh = 0.03 * math.sin(t * 70) * (t < 0.8); cam((sh, -5.3, 2.15), (sh, 0, 1.85), 36)
    return anim


# ------------------------------------------------------------------ 4: the result
def judge():
    stage(); rbox((0, -0.35, 0.70 + FL), (2.4, 0.6, 0.9), "#22356B", bevel=0.04); text("JUDGES", (0, -0.66, 0.78 + FL), 0.26, "#FFE14D", extrude=0.006, emit=0.8); b = Guy((0, 0.35, FL + 0.12), 0, **HURT); c = empty((0, 0, 0), b.arms[1]["hd"]); c.location = (0, -0.08, 0.34); rbox((0, 0, 0), (0.46, 0.03, 0.52), "#FFFFFF", c, bevel=0.02); text("1/10", (0, -0.025, 0.0), 0.19, "#E2352F", c, extrude=0.004); n = paper_news(b.body); n.scale = (0.7,) * 3; n.location = (-0.34, -0.50, 0.42); n.rotation_euler = (R(-10), R(-8), 0)
    def anim(t, d):
        u = snap((t - d * 0.45) / 0.18); b.hand(1, (0.36, -0.42, 0.16 + 0.46 * u), "fist", out=1.4); b.hand(-1, (-0.36, -0.46, 0.22), "fist"); b.talk(t, 0.0, d - 0.15, "frown", "scream"); b.face((-0.05, 0.05), 0.42, (0, 0 if t > d * 0.3 else -0.6), 0, blink(t, 2.3)); b.head(nod=2, tilt=-3); cam((0, -3.7 + 0.2 * t / d, 2.0), (0, 0, 1.80), 39)
    return anim


numberone = solo("numberone", lambda: stage(), lambda: pal(bud=True), lambda g, t, d: [g.hand(q, (0.46 * q, -0.14, (0.98 + 0.05 * abs(math.sin(t * 11))) if t > d * 0.45 else 0.5), "open" if q > 0 and t < d * 0.45 else "fist", out=1.3) for q in (-1, 1)], look=(0, 0.2), brow=(0.12, 0.09), lid=0.02, shut="grin", music=True)


def winner():
    stage(); [rbox((x, 0.6, FL + h / 2), (0.98, 0.9, h), "#FFFFFF", bevel=0.03) for x, h in ((0, 0.62), (-1.0, 0.36), (1.0, 0.22))]; text("#1", (0, 0.13, FL + 0.30), 0.40, "#E2352F", extrude=0.006); o = gran((0, 0.6, FL + 0.62), 0); bs = [Bro((x, 1.15, FL + z), r, hair=h, tank=c, skin=s) for x, z, r, h, c, s in ((-1.18, 0.10, 14, "#F1CF63", "#C6F135", "#DB9466"), (1.18, 0.0, -14, "#1C1410", "#3FA7F0", "#8E5B3C"))]; tr = empty((0, -0.08, 0.26), o.arms[1]["hd"]); cyl((0, 0, -0.14), 0.09, 0.08, "#7A4A26", tr, verts=20); aim(rod(0.03, "#F5C518", tr, rough=0.2), (0, 0, -0.12), (0, 0, 0.04)); L.cone((0, 0, 0.16), 0.06, 0.17, 0.26, "#F5C518", tr, verts=28); [torus((0.16 * q, 0, 0.17), 0.075, 0.018, "#F5C518", tr, rot=(R(90), 0, 0), major=20, minor=6) for q in (-1, 1)]; rn = random.Random(3); cf = [(rbox((0, 0, 0), (0.07, 0.012, 0.045), rn.choice(("#FF3FA4", "#FFE14D", "#3FD0FF", "#7CFF5A")), bevel=0.004, emit=0.4), rn.uniform(-1.6, 1.6), rn.uniform(-0.6, 0.9), rn.random(), rn.uniform(0.8, 1.5)) for _ in range(38)]
    def anim(t, d):
        o.hand(1, (0.44, -0.14, 0.92 + 0.05 * abs(math.sin(t * 8))), "fist", out=1.4); o.hand(-1, (-0.44, -0.12, 0.84 + 0.03 * math.sin(t * 9)), "fist", out=5.0); o.mouth("grin"); o.face((0.09, 0.05), 0.30, (0, 0), 0, blink(t, 1.5)); o.head(tilt=6 * math.sin(t * 5))
        for b, q in zip(bs, (1, -1)):
            c = 0.10 + 0.16 * abs(math.sin(t * 13)); [b.hand(z, (c * z, -0.72, 0.98), "open", rot=(0, -30 * z, 0), out=1.6) for z in (-1, 1)]; b.mouth("grin"); b.face((0.12, 0.05), 0.12, (0.7 * q, 0.1), 0, 0); b.head(turn=22 * q)
        for r, x, y, p, v in cf:
            r.location = (x + 0.1 * math.sin(t * 5 + p * 9), y - 0.4, FL + 3.4 - ((p * 3.4 + t * v * 1.5) % 3.4)); r.rotation_euler = (t * 7 + p * 9, t * 5, p * 6)
        cam((0, -4.9 + 0.3 * t / d, 2.25), (0, 0, 2.02), 38)
    return anim


OUT_AT = 0.28


def last():
    back(); g = pal((0.58, 0, 0), -14, bud=True); y = Guy((-0.60, 0, 0), 16, **KIDG); b2 = empty((0, 0, 0), g.arms[-1]["hd"]); ball((0, -0.10, 0.08), 0.052, "#FFFFFF", b2, scale=(0.75, 1, 1), rough=0.2); aim(rod(0.024, "#FFFFFF", b2, rough=0.2), (0, -0.11, 0.08), (0, -0.13, -0.07))
    def anim(t, d):
        on = t < OUT_AT; u = ease((t - OUT_AT) / 0.25); show(g.bud, on); show(b2, not on); g.hand(-1, Vector((-0.42, -0.12, 0.93)).lerp(Vector((-0.44, -0.40, 0.42)), u), "fist", out=1.4); g.hand(1, (0.60, -0.10, 0.12), "fist", out=3.2); g.mouth("grin"); g.face((0.05, 0.08), 0.36, (-0.5, 0), 0, blink(t, 1.6)); g.head(turn=-14, tilt=4); y.talk(t, OUT_AT, d - 0.2); y.face((0.04, 0.02), 0.36, (0.6, 0), 0, blink(t, 1.9)); y.head(turn=16); y.hand(1, (0.38, -0.36, 0.36), "open", rot=(0, 40, 0)); y.hand(-1, (-0.36, -0.1, 0)); cam((0, -4.2, 1.80), (0, 0, 1.52), 39)
    return anim


topten = solo("topten", back, pal, lambda g, t, d: (g.hand(1, (0.42, -0.40, 0.44), "open", rot=(0, 20, 0)), g.hand(-1, (-0.60, -0.10, 0.12), "fist", out=3.2)), look=(-0.4, 0), brow=(0.05, 0.10), lid=0.34, shut="grin", tail=0.45, dist=3.0)


# ------------------------------------------------------------------ 5: your coach
def coach():
    room(); g = pal((0.55, 0.25, 0), -14, shades=False); w = empty((0.10, -0.33, 0.38), g.body); ball((0, 0, 0), 0.05, "#C9CED6", w, scale=(1.3, 0.8, 1), rough=0.15); [aim(rod(0.010, "#E2352F", g.body), (0.10 * 1, -0.32, 0.40), (0.13 * q, -0.10, 0.64)) for q in (-1, 1)]; cl = empty((0, 0, 0), g.body); rbox((0, 0, 0), (0.34, 0.03, 0.46), "#8A5A32", cl, bevel=0.015); rbox((0, -0.02, -0.02), (0.29, 0.01, 0.38), "#FFFFFF", cl, bevel=0.004); text("COACH", (0, -0.03, 0.08), 0.085, "#E2352F", cl, extrude=0.001); y = Guy((-0.62, 0, 0), 14, **{**KIDG, "mouth": "flat"}); a = dumb = gym.dumbbell((0, -0.08, 0.02), 0.9, "#FF9FD0", y.arms[1]["hd"])
    def anim(t, d):
        cl.location = (-0.24, -0.46, 0.32); cl.rotation_euler = (R(-20), 0, R(10)); g.hand(-1, (-0.40, -0.44, 0.24), "fist"); g.hand(1, (0.42, -0.36, 0.66 + 0.05 * math.sin(t * 12)), "open", out=1.3); g.mouth("grin" if int(t * 5) % 2 else "scream"); g.face((-0.03, 0.09), 0.36, (-0.6, -0.1), 0, 0); g.head(turn=-16, nod=3 * math.sin(t * 9)); y.hand(1, (0.40, -0.40, 0.36 + 0.24 * abs(math.sin(t * 4))), "fist"); y.hand(-1, (-0.36, -0.1, 0)); y.face((0.03, 0.0), 0.44, (0, 0), 0, blink(t, 1.7)); y.head(turn=-4); cam((0, -4.4, 1.90), (0, 0, 1.58), 39)
    return anim


rule = solo("rule", room, pal, lambda g, t, d: (g.hand(1, (0.38, -0.42, 0.62 + 0.04 * math.sin(t * 10)), "thumb", out=1.3), g.hand(-1, (-0.60, -0.10, 0.12), "fist", out=3.2)), look=(-0.2, 0), brow=(-0.02, 0.09), lid=0.42, dist=3.0)
once = solo("once", plain, KID_, look=(0.4, 0), brow=(0.0, 0.03), lid=0.42, tilt=0, tail=0.35)


def lookat():
    """...and the mosquito comes back"""
    room(); g = pal((-0.10, 0, 0), 0); m = bump(g); m2 = ball((0.415, -0.09, 0.67), 0.085, "#F0685A", g.body, rough=0.35); f = empty((0, 0, 0)); ball((0, 0, 0), 0.028, "#22262E", f, scale=(1.7, 1, 1)); ball((-0.055, -0.01, 0.0), 0.020, "#22262E", f); aim(rod(0.005, "#22262E", f), (-0.07, -0.01, -0.005), (-0.13, -0.02, -0.05)); wg = [ball((0.02, 0.02 * q, 0.05), 0.045, "#DFF4FB", f, scale=(0.5, 0.25, 1.2), emit=0.4) for q in (-1, 1)]; [aim(rod(0.004, "#22262E", f), (0.02 * k, -0.01, -0.02), (0.05 * k, -0.02, -0.075)) for k in (-1, 0, 1)]
    def anim(t, d):
        [g.hand(q, (0.42 * q, -0.12, 0.86 + 0.02 * math.sin(t * 13)), "fist", out=5.0) for q in (-1, 1)]; k = d - 1.05; g.talk(t, 0.05, k - 0.25, "grin", "scream"); u = ease((t - k + 0.75) / 0.70); tg = g.body.matrix_world @ Vector((0.42, -0.17, 0.78)); a = Vector((1.3, -0.7, 2.3)); f.location = a.lerp(tg, u) + Vector((0.10 * math.sin(t * 9), 0, 0.08 * math.cos(t * 11))) * (1 - u); [setattr(w, "rotation_euler", (R(40 * math.sin(t * 60 + i * 3)), 0, 0)) for i, w in enumerate(wg)]
        z = ease((t - k - 0.35) / 0.12); m2.scale = (max(0.01, z * (1.25 + 0.15 * math.sin(t * 20))),) * 3; g.face((0.03 + 0.08 * z, 0.09), 0.40 - 0.38 * z, (0.8 * (t > k - 0.1), 0.1), 0, 0); g.head(turn=26 * ease((t - k + 0.1) / 0.15), tilt=5); 
        if t > k:
            g.mouth("flat" if z < 0.5 else "grin")
        c = ease((t - k + 0.2) / 0.4); cam(Vector((0, -3.4, 1.85)).lerp(Vector((0.14, -2.5, 1.80)), c), Vector((0, 0, 1.60)).lerp(Vector((0.12, 0, 1.66)), c), 39)
    return anim


TAGS = [("WEEK 1", "walkin", "mirror")]


def touch(f, t, sh, end):
    import cv2, numpy as np
    s = 6.0 if sh["pose"][0] <= t < sh["pose"][1] else 0.0; a = sh["fly"][0]
    for q, amp in [(t - a - p, 16.0) for p in POPS] + [(t - a - 0.76 - 1.45 - 0.2, 20.0)]:
        if 0 <= q < 0.22:
            s = max(s, amp * (1 - q / 0.22))
    if s:
        f = cv2.warpAffine(f, np.float32([[1.03, 0, -16 + s * math.sin(t * 71)], [0, 1.03, -28 + s * math.cos(t * 59)]]), (1080, 1920), borderMode=cv2.BORDER_REFLECT)
    return f


BLUR = set()
REST = {11: (0.0, 0.25), 3: (0.0, 0.40), 7: (0.0, 0.25), 8: (0.0, 0.30), 12: (0.0, 0.30), 15: (0.0, 0.20), 16: (0.0, 0.60), 19: (0.0, 1.05), 21: (0.10, 0.10), 22: (0.0, 0.20), 23: (0.0, 0.40), 24: (0.28, 0.10), 25: (0.0, 0.40), 28: (0.0, 0.30), 29: (0.0, 1.35)}
SHOTS = [("walkin", 0, 1, walkin), ("mirror", 1, 1, mirror), ("dont", 2, 1, dont), ("same", 3, 1, same), ("jealous", 4, 1, jealous), ("proud", 5, 0.40, proud), ("gary", 5, 0.60, gary), ("legal", 6, 1, legal), ("worry", 7, 1, worry), ("door", 8, 1, door(False)), ("lats_", 9, 1, door(True)), ("whatlats", 10, 1, whatlats), ("pump", 11, 1, pump), ("bite", 12, 1, bite),
         ("signup", 13, 0.55, signup), ("lineup", 13, 0.45, lineup), ("squeak", 14, 1, squeak), ("pure", 15, 1, pure), ("onstage", 16, 0.42, onstage), ("bud", 16, 0.58, bud), ("leaking", 17, 1, leaking), ("freaky", 18, 1, freaky), ("pose", 19, 1, pose), ("fly", 20, 1, fly), ("judge", 21, 1, judge), ("numberone", 22, 1, numberone), ("winner", 23, 1, winner), ("last", 24, 1, last), ("topten", 25, 1, topten),
         ("coach", 26, 1, coach), ("rule", 27, 1, rule), ("once", 28, 1, once), ("lookat", 29, 1, lookat)]
