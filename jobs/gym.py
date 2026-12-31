"""Your meathead friend, 1: he takes you to the gym. Invented people. He has the earbud in, you are under the bar. His legs stay out of the picture until the last shot."""
from kit import *
import kit
from crane import crane_bird  # noqa: F401  (kept for later episodes)

kit.DROP = "song"
KIDG = {**KID, "hat": None, "vest": None, "tassel": None}
FLOOR, WALL = "#525B70", "#F2913D"


class Bro:
    """the friend: huge on top, tiny below. Hands and head work like Guy's."""

    def __init__(self, loc=(0, 0, 0), rot=0, shirt=True, bud=False, pants=True, skin="#DB9466", tank="#C6F135", hair="#F1CF63"):
        self.root = empty(loc, rot=(0, 0, R(rot))); self.body = b = empty((0, 0, 0.80), self.root); dk = L._shade(skin, 0.93)
        for q in (-1, 1):                                                       # leg day is tomorrow
            aim(rod(0.040, skin, self.root), (0.17 * q, 0, 0.08), (0.17 * q, -0.03, 0.44)); aim(rod(0.044, skin, self.root), (0.17 * q, -0.03, 0.44), (0.15 * q, 0, 0.80)); ball((0.17 * q, -0.03, 0.44), 0.058, skin, self.root); rbox((0.18 * q, -0.08, 0.08), (0.22, 0.42, 0.17), "#F4F4F6", self.root, bevel=0.07); ball((0.16 * q, 0, 0.76), 0.15, "#2F5FD0", self.root, scale=(1, 1, 1.2))
        self.pants = P = empty((0, 0, 0.80), self.root); c = "#3A4152"            # baggy, so nobody sees it coming
        ball((0, 0, 0.06), 0.345, c, P, scale=(1.08, 0.86, 0.66)); torus((0, 0, 0.16), 0.315, 0.035, "#F2F2F2", P, major=32, minor=8).scale = (1.06, 0.84, 1)
        for q in (-1, 1):
            aim(rod(0.215, c, P, r2=0.200), (0.17 * q, 0, 0.05), (0.22 * q, -0.02, -0.60)); torus((0.22 * q, -0.02, -0.60), 0.165, 0.045, c, P, major=28, minor=8); aim(rod(0.018, "#FFFFFF", P), (0.385 * q, -0.02, 0.0), (0.425 * q, -0.04, -0.58))
        show(P, pants)
        ball((0, 0, 0.08), 0.33, "#2F5FD0", b, scale=(1.05, 0.82, 0.62))
        ball((0, 0, 0.32), 0.34, skin, b, scale=(1.05, 0.80, 1.15)); ball((0, 0, 0.80), 0.56, skin, b, scale=(1.26, 0.72, 0.84))
        self.abs = empty((0, 0, 0), b)
        for q in (-1, 1):
            ball((0.26 * q, -0.29, 0.88), 0.27, skin, b, scale=(1.08, 0.60, 0.84)); ball((0.26 * q, 0.04, 1.17), 0.24, skin, b, scale=(1.2, 0.8, 0.9)); ball((0.30 * q, -0.448, 0.80), 0.030, dk, b, scale=(1, 0.5, 1))
            for k in range(3):
                ball((0.085 * q, -0.255 - 0.012 * k, 0.24 + 0.135 * k), 0.080, dk, self.abs, scale=(1.05, 0.5, 0.85))
        self.tank = T_ = empty((0, 0, 0), b)
        ball((0, 0, 0.32), 0.355, tank, T_, scale=(1.05, 0.82, 1.15)); ball((0, 0, 0.77), 0.57, tank, T_, scale=(1.20, 0.745, 0.80))
        for q in (-1, 1):
            ball((0.25 * q, -0.29, 0.85), 0.28, tank, T_, scale=(1.06, 0.62, 0.84)); torus((0.27 * q, -0.02, 0.98), 0.33, 0.055, tank, T_, rot=(0, R(90), 0), major=28, minor=8).scale = (1.05, 1.05, 1)
        text("GAINS", (0, -0.475, 0.80), 0.24, "#1B1F27", T_, extrude=0.012); show(T_, shirt); show(self.abs, not shirt)
        self.g = g = Guy(skin=skin, hat=None, hair=hair, vest=None, mustache=False, mouth="grin", brow=(0.06, 0.05), lid=0.30, bud=bud)
        self.neck = n = g.neck; n.parent = b; n.location = (0, -0.06, 1.22); n.scale = (1.0,) * 3; show(g.root, False); aim(rod(0.19, skin, b), (0, 0, 1.05), (0, -0.05, 1.32))
        ball((0, 0.06, 0.44), 0.335, hair, n, scale=(1.0, 0.96, 0.98)); t = torus((0, 0.01, 0.560), 0.315, 0.040, "#F0353B", n, rot=(R(5), 0, 0), major=36, minor=10); t.scale = (1.0, 0.98, 1.35); self.bud = g.bud
        for k in range(9):                                                      # a short brush of hair above the headband
            a = R(200 + 140 * k / 8); ball((0.20 * math.cos(a), 0.02 + 0.19 * math.sin(a), 0.70 + 0.03 * (k % 2)), 0.085, hair, n, scale=(0.9, 0.9, 1.25))
        ball((0, 0.06, 0.70), 0.21, hair, n, scale=(1, 1, 0.75))
        self.arms = {}
        for q in (-1, 1):
            sh = Vector((0.70 * q, 0, 1.02)); ball(sh, 0.255, skin, b); up = rod(0.165, skin, b); bi = ball((0, 0, 0), 0.215, skin, b, scale=(1, 1, 1)); lo = rod(0.170, skin, b, r2=0.105); el = ball((0, 0, 0), 0.165, skin, b)
            hd = empty((0, 0, 0), b); hd.scale = (1.4,) * 3; ball((0, 0, 0), 0.098, skin, hd, scale=(0.92, 0.80, 1.05)); fg, fist, th = empty((0, 0, 0), hd), empty((0, 0, 0), hd), empty((0, 0, 0), hd)
            for k in range(4):
                aim(rod(0.027, skin, fg), (-0.06 + 0.04 * k, 0, 0.06), (-0.082 + 0.055 * k, 0, 0.19)); ball((-0.082 + 0.055 * k, 0, 0.19), 0.027, skin, fg); ball((-0.055 + 0.037 * k, -0.075, 0.0), 0.030, dk, fist, scale=(0.8, 1, 1.9))
            aim(rod(0.032, skin, th), (0, 0, 0.05), (0, 0, 0.20)); ball((0, 0, 0.20), 0.033, skin, th)
            self.arms[q] = dict(up=up, lo=lo, el=el, bi=bi, sh=sh, hd=hd, fg=fg, fist=fist, th=th); self.hand(q, (0.98 * q, -0.16, 0.22))
        self.face, self.head, self.mouth, self.talk = g.face, g.head, g.mouth, g.talk

    def hand(self, q, to, kind="fist", rot=(0, 0, 0), out=0.9):
        a = self.arms[q]; s, t = a["sh"], Vector(to); A, B = 0.50, 0.48; d = t - s; n = min(d.length, A + B - 0.004); d.normalize(); t = s + d * n; x = (A * A - B * B + n * n) / (2 * n); h = math.sqrt(max(0.0, A * A - x * x)); pole = Vector((q * out, 0.10, -1.0)); pole = pole - d * pole.dot(d); pole.normalize(); e = s + d * x + pole * h
        aim(a["up"], s, e); aim(a["lo"], e, t); a["el"].location = e; bend = 1 - n / (A + B); a["bi"].location = s.lerp(e, 0.52) - pole * (0.03 + 0.10 * bend); a["bi"].scale = (0.95 + 0.35 * bend,) * 3; a["hd"].location = t; a["hd"].rotation_euler = [R(v) for v in rot]
        show(a["fg"], kind == "open"); show(a["fist"], kind != "open"); show(a["th"], kind in ("thumb", "open")); a["th"].rotation_euler = (0, R(-70 * q), 0) if kind == "open" else (0, 0, 0); return t

    def flex(self, t, k=1.0):
        """double biceps, pumping"""
        w = 0.05 * math.sin(t * 9) * k
        for q in (-1, 1):
            self.hand(q, (0.95 * q, -0.10, 1.50 + w * q), "fist", out=6.0)


# ------------------------------------------------------------------ places and things
def plate(x, r, col, parent, w=0.10):
    o = cyl((x, 0, 0), r, w, col, parent, verts=40); o.rotation_euler = (0, R(90), 0); smooth(o, 0.02); o = cyl((x, 0, 0), r * 0.62, w + 0.03, L._shade(col, 0.80), parent, verts=32); o.rotation_euler = (0, R(90), 0); return o


def barbell(parent=None, n=3, half=1.28):
    """a bar along X; returns the bar and its plates, inside to outside, left and right in turn"""
    b = empty((0, 0, 0), parent); aim(rod(0.030, "#C9CED6", b, rough=0.25), (-half, 0, 0), (half, 0, 0)); ps = []
    for k in range(n):
        for q in (-1, 1):
            p = empty((0, 0, 0), b); plate(q * (0.74 + 0.135 * k), 0.43 - 0.03 * k, ("#E2352F", "#2F6FE0", "#F5C518")[k % 3], p); ps.append(p)
    for q in (-1, 1):
        o = cyl((q * 0.66, 0, 0), 0.055, 0.05, "#8A919C", b, verts=20); o.rotation_euler = (0, R(90), 0)
    return b, ps


def dumbbell(loc, s=1.0, col="#22262E", parent=None):
    r = empty(loc, parent); r.scale = (s,) * 3; aim(rod(0.03, "#AEB4BC", r), (-0.14, 0, 0), (0.14, 0, 0))
    for q in (-1, 1):
        o = cyl((0.15 * q, 0, 0), 0.105, 0.13, col, r, verts=6); o.rotation_euler = (0, R(90), 0)
    return r


def gymroom(sign=True, party=False):
    world("#FFE7CC" if not party else "#4A3A8C", 0.55 if not party else 0.42); fill((1.6, -4.2, 3.4), (0, 0, 1.4), 150 if not party else 70, 2.0, "#FFF4E2"); lamp((-1.8, 1.6, 3.9), 110 if not party else 30, "#FFE0B0", 0.8)
    box((0, 0, -0.05), (24, 24, 0.1), FLOOR); box((0, 4.2, 3), (24, 0.2, 7), WALL if not party else "#8A4FC0"); box((0, 4.08, 1.3), (24, 0.06, 0.22), "#FFFFFF")
    if sign:
        rbox((0, 4.02, 4.0), (3.5, 0.08, 1.15), "#1B1F27", bevel=0.06); text("NO PAIN", (0, 3.96, 4.22), 0.46, "#FFE14D", extrude=0.01, emit=1.6); text("NO BRAIN", (0, 3.96, 3.74), 0.46, "#FF5FA8", extrude=0.01, emit=1.6)
    for x in (-3.1, 3.1):                                                       # dumbbell racks
        for z in (0.45, 0.95, 1.45):
            rbox((x, 3.5, z), (2.5, 0.5, 0.07), "#59616E", bevel=0.02)
            for k in range(5):
                dumbbell((x - 0.95 + 0.47 * k, 3.45, z + 0.14), 1.05, ("#22262E", "#E2352F", "#2F6FE0", "#F5C518")[(k + int(z * 2)) % 4]).rotation_euler = (0, 0, R(90))
        for q in (-1.25, 1.25):
            rbox((x + q, 3.5, 0.85), (0.08, 0.5, 1.7), "#444B56", bevel=0.02)


def lying(bar=True, n=3, y=0.0, party=False, bro=True, bud=False, shirt=True):
    """you under the bar, feet to the camera, him standing behind your head"""
    gymroom(party=party); K = empty((0, y, 0)); rbox((0, 0.55, 0.52), (0.46, 1.55, 0.13), "#22262E", K, rot=(R(22), 0, 0), bevel=0.05); rbox((0, 0.4, 0.22), (0.12, 1.1, 0.12), "#8A919C", K); rbox((0, -0.2, 0.10), (0.7, 0.10, 0.10), "#8A919C", K); rbox((0, 1.15, 0.38), (1.5, 0.12, 0.78), "#59616E", K, bevel=0.03)
    for q in (-1, 1):
        rbox((0.56 * q, 1.15, 0.80), (0.10, 0.12, 1.6), "#59616E", K, bevel=0.02)
    g = Guy((0, 0, 0), 0, **{**KIDG, "pack": None, "mouth": "scream"}, legs=False); g.root.parent = K; g.root.rotation_mode = "QUATERNION"; base = Matrix.Translation((0, 0.02, 0.66)) @ Matrix.Rotation(R(-52), 4, "X") @ Matrix.Translation((0, 0, -0.86)); g.root.matrix_local = base; g.base = base; legs = []
    for q in (-1, 1):
        o = empty((0.14 * q, -0.02, 0.66), K); p, a = KID["pants"], empty((0, -0.42, 0.02)); a.parent = o; aim(rod(0.115, p, o, r2=0.10), (0, 0, 0), (0.05 * q, -0.42, 0.02)); ball((0.05 * q, -0.42, 0.02), 0.105, p, o); a.location = (0.05 * q, -0.42, 0.02); aim(rod(0.10, p, a, r2=0.085), (0, 0, 0), (0, 0, -0.50)); rbox((0, -0.07, -0.57), (0.20, 0.36, 0.16), KID["boots"], a, bevel=0.07); legs.append((o, a))
    B, ps = (barbell(K, n) if bar else (None, []))
    if B:
        B.location = (0, -0.02, 1.33)
    b = Bro((0, y + 1.95, 0), 0, shirt=shirt, bud=bud) if bro else None
    def kick(t, k=1.0, press=0.0):
        """legs and arms fight the bar"""
        for i, (o, a) in enumerate(legs):
            w = math.sin(t * 15 + i * math.pi); o.rotation_euler = (R((-14 - 16 * w) * k), 0, 0); a.rotation_euler = (R((-20 + 26 * w) * k), 0, 0)
        z = 0.018 * math.sin(t * 31) * k + press
        if B:
            B.location = (0, -0.02, 1.33 + z); B.rotation_euler = (0, R(2.2 * math.sin(t * 6)) * k, 0)
        for q in (-1, 1):
            v = Matrix.Rotation(R(52), 3, "X") @ (Vector((0.40 * q, -0.02, 1.33 + z)) - Vector((0, 0.02, 0.66))); g.hand(q, v + Vector((0, -0.02, 0)), "fist", out=1.8)
    return K, g, B, ps, b, kick


def cloud(x, y, z):
    T_ = empty((x, y, z))
    for a, b, q in ((-0.40, 0.10, 0.36), (0, 0.22, 0.48), (0.40, 0.10, 0.36), (0.18, -0.04, 0.38), (-0.20, -0.04, 0.38)):
        ball((a, 0.3, b), q, "#FFFFFF", T_, scale=(1, 0.25, 1), emit=0.35)
    return T_


# ------------------------------------------------------------------ 0: how it starts
def carry():
    gymroom(); b = Bro((0, 0, 0), 0); g = Guy((0, 0, 0), 0, **{**KIDG, "mouth": "scream"}); g.root.parent = b.body
    def anim(t, d):
        w = math.sin(t * 9); b.root.location = (0.05 * w, 1.6 - 2.0 * t / d, 0.05 * abs(math.cos(t * 9))); b.body.rotation_euler = (0, R(2.5 * w), R(5 * w)); g.root.matrix_local = Matrix.Translation((0.66, -0.30, 0.52)) @ Matrix.Rotation(R(78), 4, "X") @ Matrix.Rotation(R(4 * w), 4, "Y") @ Matrix.Translation((0, 0, -1.16)) @ Matrix.Scale(0.92, 4)
        b.hand(1, (0.62, -0.62, 0.70), "fist", out=2.6); b.hand(-1, (-0.92, -0.45, 1.18 + 0.05 * w), "thumb"); b.mouth("grin"); b.face((0.07, 0.05), 0.30, (0, -0.05), 0.2, blink(t, 1.9)); b.head(tilt=4 * w)
        g.head(nod=-66, turn=8 * w); g.face((0.11, 0.02), 0.0, (0, 0.2), 0, 0); g.hand(1, (0.34, -0.40, 0.95 + 0.1 * math.sin(t * 17)), "open", out=1.0); g.hand(-1, (-0.36, -0.44, 0.90 + 0.1 * math.sin(t * 17 + 2)), "open", out=1.0)
        y = b.root.location.y; cam((0.08, y - 4.6 + 0.3 * t / d, 2.10), (0.08, y, 1.93), 40)
    return anim


def shape():
    gymroom(sign=False); g = Guy((0, 0, 0), 0, **KIDG); T_ = cloud(-0.05, 0.10, 2.62); a = empty((-0.10, 0.0, 0.02), T_); sk = "#DB9466"
    aim(rod(0.10, sk, a), (-0.22, 0, -0.10), (0.16, 0, -0.10)); ball((-0.02, 0, -0.03), 0.135, sk, a); aim(rod(0.095, sk, a, r2=0.07), (0.16, 0, -0.10), (0.12, 0, 0.24)); ball((0.11, 0, 0.29), 0.095, sk, a); ball((0.16, 0, -0.10), 0.10, sk, a)
    for k in range(2):
        ball((0.22 + 0.06 * k, 0.1, -0.44 - 0.11 * k), 0.07 - 0.02 * k, "#FFFFFF", T_, scale=(1, 0.4, 1), emit=0.35)
    def anim(t, d):
        T_.scale = (max(0.001, snap((t - 0.15) / 0.22)),) * 3; a.rotation_euler = (0, R(6 * math.sin(t * 9)), 0); g.hand(1, (0.46, -0.16, 0.74), "fist", out=1.6); g.hand(-1, (-0.38, -0.12, 0.0)); g.mouth("grin"); g.face((0.075, 0.055), 0.34, (-0.2, 0.6), 0.3, blink(t, 1.8)); g.head(tilt=5 * math.sin(t * 3)); cam((-0.02, -3.7, 1.95), (-0.02, 0, 1.88), 39)
    return anim


def die():
    gymroom(sign=False); b = Bro((0, 0.2, 0), 0); T_ = cloud(-0.02, 0.2, 3.42); s = empty((0, 0, -0.04), T_); rbox((0, 0, 0), (0.44, 0.10, 0.50), "#9AA3AE", s, bevel=0.03); o = cyl((0, 0, 0.24), 0.22, 0.09, "#9AA3AE", s, verts=32); o.rotation_euler = (R(90), 0, 0); text("R.I.P.", (0, -0.085, 0.20), 0.15, "#2B313B", s, extrude=0.002); text("YOU", (0, -0.075, -0.01), 0.19, "#2B313B", s, extrude=0.002); [ball((x, -0.04, -0.27), 0.10, "#6FBF5F", s, scale=(1.4, 0.8, 0.6)) for x in (-0.2, 0.02, 0.22)]
    def anim(t, d):
        T_.scale = (max(0.001, snap((t - d * 0.38) / 0.18)),) * 3; b.hand(1, (0.95, -0.45, 1.14 + 0.04 * math.sin(t * 9)), "thumb"); b.hand(-1, (-0.95, -0.45, 1.14 + 0.04 * math.sin(t * 9 + 1)), "thumb"); b.mouth("grin"); b.face((0.10, 0.08), 0.10, (0, 0), 0.25, blink(t, 1.6)); b.head(nod=5 * math.sin(t * 8)); cam((0, -4.7, 2.55), (0, 0, 2.48), 38)
    return anim


# ------------------------------------------------------------------ 1: breakfast
def pair(**k):
    gymroom(); b = Bro((0.52, 0.5, 0), -14, **k); g = Guy((-0.72, -0.1, 0), 16, **KIDG); return b, g


def eat():
    b, g = pair()
    def anim(t, d):
        b.talk(t, 0.05, d - 0.2); b.body.rotation_euler = (R(8), 0, 0); b.face((0.02, 0.07), 0.25, (-0.6, -0.6), 0, blink(t, 1.7)); b.head(nod=16, turn=-16, tilt=5 * math.sin(t * 5)); b.hand(-1, (-0.36, -0.86, 0.66), "open", rot=(10, -30, 0)); b.hand(1, (0.95, -0.2, 0.25)); g.mouth("flat"); g.face((0.09, 0.03), 0.15, (0.6, 0.7), 0, blink(t, 1.9)); g.head(nod=-12, turn=22); cam((0.08, -4.9, 2.05), (0.05, 0, 1.96), 39)
    return anim


def cereal():
    gymroom(sign=False); g = Guy((0, 0, 0), 0, **KIDG)
    def anim(t, d):
        g.talk(t, 0.05, d - 0.25); g.face((0.09, 0.04), 0.28, (0.25, 0.55), 0.2, blink(t, 1.7)); g.head(nod=-8, tilt=6); u = snap(t / 0.25); g.hand(1, (0.34, -0.42, 0.20 + 0.24 * u), "open", rot=(0, 35, 0)); g.hand(-1, (-0.36, -0.2, 0.05)); cam((0, -2.9 + 0.2 * t / d, 1.80), (0, 0, 1.60), 40)
    return anim


def onebite():
    gymroom(); b = Bro((-0.10, 0, 0), 6)
    def anim(t, d):
        u = snap((t - d * 0.45) / 0.2); q = math.sin(t * 12) * 0.03 * u; b.hand(1, Vector((0.80, -0.62, 1.05)).lerp(Vector((0.92, -0.12, 1.55 + q)), u), "open" if u < 0.3 else "fist", out=0.9 + 5 * u); b.hand(-1, (-0.62, -0.62, 1.10 - 0.3 * u) if u < 0.5 else (-0.30, -0.66, 0.62), "open" if u < 0.5 else "fist", rot=(0, 20, 0)); b.talk(t, 0.0, d - 0.15, "grin", "scream"); b.face((0.12, 0.02) if u < 0.5 else (0.05, 0.08), 0.05 + 0.2 * u, (0.8 * u, 0.1), 0, blink(t, 2.2)); b.head(turn=22 * u, tilt=6 * u, nod=3 * math.sin(t * 9)); cam((0, -4.2 + 0.25 * t / d, 2.18), (0.05, 0, 2.08), 38)
    return anim


# ------------------------------------------------------------------ 2: pre workout
def tub(parent=None):
    r = empty((0, 0, 0), parent); cyl((0, 0, 0.0), 0.25, 0.50, "#1B1F27", r, verts=36); cyl((0, 0, 0.27), 0.262, 0.08, "#F0353B", r, verts=36); o = cyl((0, 0, -0.01), 0.254, 0.30, "#F5C518", r, verts=36); text("PRE", (0, -0.262, 0.03), 0.17, "#1B1F27", r, extrude=0.004); text("WORKOUT", (0, -0.262, -0.10), 0.075, "#1B1F27", r, extrude=0.004); return r


def pre():
    b, g = pair(); t_ = tub(b.arms[-1]["hd"]); t_.scale = (0.8,) * 3; sc = empty((0, -0.10, 0.10), b.arms[1]["hd"]); cyl((0, 0, 0), 0.14, 0.16, "#F0353B", sc, verts=28); ball((0, 0, 0.09), 0.135, "#FFFFFF", sc, scale=(1, 1, 0.9), emit=0.15)
    def anim(t, d):
        u = snap((t - d * 0.35) / 0.25); b.body.rotation_euler = (R(6), 0, 0); b.hand(-1, (-0.26, -0.86, 0.50 + 0.03 * math.sin(t * 9)), "fist", out=1.6); t_.location = (0, -0.20, 0.05); b.hand(1, Vector((0.85, -0.55, 0.95)).lerp(Vector((-0.30, -1.02, 1.02)), u), "fist", out=1.4); b.mouth("grin"); b.face((0.10, 0.08), 0.08, (-0.6, -0.4), 0.2, 0); b.head(nod=12, turn=-14); g.mouth("flat" if u < 0.4 else "scream"); g.face((0.10, 0.02), 0.0, (0.55, 0.3), 0, 0); g.head(nod=-8 * u, turn=18); g.hand(1, (0.38, -0.30, 0.55 * u), "open"); g.hand(-1, (-0.38, -0.25, 0.5 * u), "open"); cam((0.02, -4.9, 2.0), (0.0, 0, 1.90), 39)
    return anim


def chalk():
    gymroom(sign=False); g = Guy((0, 0, 0), 0, **KIDG); n = g.neck; W = "#FBFBFD"; ball((0, -0.06, 0.135), 0.225, W, n, scale=(1.08, 1.0, 0.72), rough=1.0); [ball((x, y, z), r, W, n, rough=1.0) for x, y, z, r in ((-0.20, -0.20, 0.30, 0.06), (0.21, -0.19, 0.28, 0.065), (0.0, -0.40, 0.33, 0.045))]
    ball((0, -0.03, 0.60), 0.25, W, g.body, scale=(1.05, 1.05, 0.38), rough=1.0); g.mouths["scream"].location.y = g.mouths["flat"].location.y = -0.055; puff = [ball((0, 0, 0), 0.10 + 0.03 * (k % 3), W, seg=14, emit=0.25, rough=1.0) for k in range(9)]
    def anim(t, d):
        g.talk(t, d * 0.12, d - 0.35, "flat", "scream"); g.face((0.0, 0.03), 0.42, (0, 0), 0, 1.0 if d * 0.80 < t < d * 0.80 + 0.12 else 0); g.hand(1, (0.36, -0.1, 0)); g.hand(-1, (-0.36, -0.1, 0))
        for k, o in enumerate(puff):
            u = (t - 0.10 - 0.02 * k) / 0.9; s = 0.001 if u <= 0 or u >= 1 else math.sin(math.pi * u ** 0.6) * 1.3; a = k * 0.7; o.location = ((0.5 * math.cos(a)) * u ** 0.5, -0.45 - 0.35 * u, 1.68 + (0.30 * math.sin(a)) * u ** 0.5 + 0.2 * u); o.scale = (s,) * 3
        cam((0, -2.7 + 0.15 * t / d, 1.82), (0, 0, 1.70), 40)
    return anim


def prepre():
    gymroom(); b = Bro((0, 0, 0), 0); t_ = tub(b.arms[-1]["hd"]); t_.location = (0, -0.20, 0.05); t_.scale = (0.8,) * 3
    def anim(t, d):
        j = abs(math.sin(t * 8)); b.root.location.z = 0.05 * j; b.hand(-1, (-0.42, -0.80, 0.80), "fist", out=1.8); b.hand(1, (0.80, -0.55, 1.32 + 0.05 * j), "thumb"); b.talk(t, 0.0, d - 0.2, "grin", "scream"); b.face((0.12, 0.10), 0.0, (0, 0), 0.35, 0); b.head(nod=4 * math.sin(t * 12), tilt=5 * math.sin(t * 6)); cam((0, -4.1, 2.2), (0, 0, 2.05), 38)
    return anim


# ------------------------------------------------------------------ 3: the truck
def truck():
    """a pickup seen from the side, front to the right"""
    v = empty((0, 0, 0)); c, dk = "#E2352F", "#B3231F"
    rbox((0, 0, 0.82), (4.7, 1.8, 0.42), c, v, bevel=0.12); rbox((1.75, 0, 1.15), (1.2, 1.7, 0.40), c, v, bevel=0.14); rbox((0.45, 0, 1.55), (1.55, 1.62, 1.15), c, v, bevel=0.20); rbox((0.45, -0.02, 1.72), (1.18, 1.64, 0.55), "#7FC4E8", v, bevel=0.06)
    for y in (-0.84, 0.84):
        rbox((-1.35, y, 1.22), (2.0, 0.10, 0.45), c, v, bevel=0.03)
    rbox((-2.32, 0, 1.22), (0.10, 1.75, 0.45), dk, v, bevel=0.03); rbox((-2.40, 0, 0.72), (0.16, 1.8, 0.20), "#C9CED6", v); rbox((2.40, 0, 0.72), (0.16, 1.8, 0.20), "#C9CED6", v); ball((2.33, -0.62, 1.05), 0.14, "#FFF6C8", v, emit=0.8); rbox((-2.36, -0.76, 1.20), (0.06, 0.18, 0.28), "#FF6A5A", v, emit=0.6); W_ = []
    for x in (-1.45, 1.55):
        w = empty((x, -0.82, 0.46), v); W_.append(w); o = cyl((0, 0, 0), 0.46, 0.30, "#1A1A1E", w, verts=32); o.rotation_euler = (R(90), 0, 0); o = cyl((0, -0.05, 0), 0.25, 0.28, "#C9CED6", w, verts=24); o.rotation_euler = (R(90), 0, 0); [aim(rod(0.03, "#59616E", w), (0, -0.20, 0), (0.22 * math.cos(a), -0.20, 0.22 * math.sin(a))) for a in (0, 1.257, 2.513, 3.770, 5.027)]
    return v, W_


def lot():
    day(); city(r0=34, keep=lambda x, y: y > 8); cyl((0, 0, 0.02), 26, 0.06, "#6A707C", verts=40); [box((x, 3.4, 0.06), (0.14, 4.0, 0.02), "#FFFFFF") for x in (-7.5, -4.5, -1.5, 1.5, 4.5, 7.5)]; rbox((4, 9.5, 2.4), (13, 3, 4.8), WALL, bevel=0.05); rbox((1.5, 7.95, 3.5), (4.2, 0.12, 1.2), "#1B1F27", bevel=0.05); text("GYM", (1.5, 7.86, 3.48), 0.95, "#FFE14D", extrude=0.02, emit=0.8)


def in_bed(v):
    b = Bro((0, 0, 0), 0); b.root.parent = v; b.root.location = (-1.25, 0.10, 0.52); cu = empty((0, -0.10, 0.02), b.arms[1]["hd"]); cyl((0, 0, 0.03), 0.09, 0.26, "#FFFFFF", cu, verts=24); cyl((0, 0, 0.18), 0.095, 0.06, "#F0353B", cu, verts=24); return b


def pusher(x, z=0.0):
    """you, leaning into the back of the truck"""
    g = Guy((x, -0.45, z), 78, **KIDG); g.root.rotation_mode = "XYZ"; return g


def push():
    lot(); v, W_ = truck(); v.location = (0.95, 0, 0); b = in_bed(v); g = pusher(-2.40)
    def anim(t, d):
        s = 0.012 * math.sin(t * 47); v.location.z = s; w = math.sin(t * 10); g.root.rotation_euler = (0, R(24 + 2 * w), R(78)); g.hand(1, (0.26, -0.66, 0.52), "open", out=1.0); g.hand(-1, (-0.26, -0.66, 0.52), "open", out=1.0); g.mouth("scream"); g.face((-0.05, 0.06), 0.0, (-0.3, 0), 0, 1.0 if w > 0.2 else 0.0); g.head(turn=-46, nod=-6 + 5 * w)
        b.hand(1, (0.70, -0.62, 0.95), "fist"); b.hand(-1, (-0.95, -0.35, 1.32 + 0.06 * w), "fist"); b.talk(t, 0, d, "grin", "scream"); b.face((0.09, 0.07), 0.2, (-0.7, -0.4), 0.1, blink(t, 1.7)); b.head(turn=-30, nod=10); cam((-1.28, -7.5 + 0.4 * t / d, 2.05), (-1.28, 0, 1.75), 34)
    return anim


def notmoving():
    lot(); v, W_ = truck(); v.location = (0.95, 0, 0); g = pusher(-2.40); red = {**KIDG, "skin": "#EE8E78"}; show(g.root, False); g = Guy((-2.40, -0.45, 0), 78, **red); sw = [ball((0, 0, 0), 0.028, "#9ADCF7", g.neck, scale=(0.8, 0.8, 1.3), emit=0.2) for _ in range(5)]
    def anim(t, d):
        w = math.sin(t * 13); g.root.rotation_euler = (0, R(24 + 1.5 * w), R(78)); g.hand(1, (0.26, -0.66, 0.52), "open", out=1.0); g.hand(-1, (-0.26, -0.66, 0.52), "open", out=1.0); g.talk(t, 0.0, d - 0.15, "frown", "scream"); g.face((-0.05, 0.07), 0.10, (-0.35, 0.1), 0, blink(t, 1.3)); g.head(turn=-58, nod=-4 + 3 * w, tilt=4)
        for k, o in enumerate(sw):
            u = (t * 1.6 + k * 0.2) % 1; o.location = (-0.36 + 0.18 * k, -0.18 - 0.28 * u, 0.62 + 0.18 * math.sin(math.pi * u)); o.scale = (0.8, 0.8, 1.3)
        cam((-2.15, -4.1, 1.75), (-1.98, 0, 1.55), 40)
    return anim


def brake():
    lot(); v, W_ = truck(); v.location = (0.95, 0, 0); b = in_bed(v)
    def anim(t, d):
        b.hand(1, (0.55, -0.70, 1.00), "fist"); u = snap((t - d * 0.25) / 0.2); b.hand(-1, Vector((-0.9, -0.3, 0.6)).lerp(Vector((-0.44, -0.40, 1.56)), u), "open", out=1.6); b.talk(t, 0.0, d - 0.15, "flat", "scream"); b.face((0.12, 0.03), 0.05, (0.7 * (t < d * 0.45), -0.2), 0, blink(t, 1.5)); b.head(turn=12 * (t < d * 0.45), tilt=7); cam((-0.30, -4.4, 2.85), (-0.30, 0, 2.62), 38)
    return anim


def roll():
    lot(); v, W_ = truck(); b = in_bed(v); g = pusher(-2.40); dust = [ball((0, 0, 0), 0.16, "#D8DCE2", seg=14, emit=0.15, rough=1.0) for _ in range(8)]
    def anim(t, d):
        q = max(0.0, t - 0.10); v.location = (0.95 + 9 * q * q + 1.5 * q, 0, 0); [setattr(w, "rotation_euler", (0, -(v.location.x) / 0.46 * -1, 0)) for w in W_]; b.hand(1, (0.95, -0.35, 1.45), "open", out=1.6); b.hand(-1, (-0.95, -0.35, 1.45), "open", out=1.6); b.mouth("scream"); b.face((0.12, 0.05), 0, (0, 0)); f = ease(q / 0.32) ** 1.5; bo = 0.10 * math.sin(math.pi * min(1, max(0, q - 0.32) / 0.18))
        g.root.rotation_euler = (0, R(24 + 64 * f), R(78)); g.root.location = (-2.40 + 0.15 * f, -0.45, 0.16 * f + bo); g.hand(1, (0.40, -0.42, 0.95), "open", out=1.0); g.hand(-1, (-0.40, -0.42, 0.95), "open", out=1.0); g.mouth("scream"); g.face((0.10, 0.02), 0, (0, 0)); g.head(nod=-30 * f, turn=-30)
        for k, o in enumerate(dust):
            u = max(0, q - 0.30) / 0.5; s = 0.001 if u <= 0 or u >= 1 else math.sin(math.pi * u); o.location = (-1.4 + 0.9 * math.cos(k * 0.8) * (0.5 + u), -0.7 + 0.3 * math.sin(k * 0.8), 0.15 + 0.3 * u); o.scale = (s * 1.4,) * 3
        cam((-1.28, -7.1, 2.05), (-1.28, 0, 1.45), 34)
    return anim


# ------------------------------------------------------------------ 4: the bench
def plates():
    K, g, B, ps, b, kick = lying(bro=True)
    def anim(t, d):
        kick(t, 0.25, 0.10)
        for k, p in enumerate(ps):
            q = -1 if k % 2 == 0 else 1; u = ease((t - d * (0.10 + 0.075 * k)) / 0.14); p.location = (q * 1.6 * (1 - u), 0, 0.25 * (1 - u)); show(p, u > 0.02)
        w = t * 13; b.hand(1, (0.98, -0.75, 0.80 + 0.12 * math.sin(w)), "open", out=1.4); b.hand(-1, (-0.98, -0.75, 0.80 - 0.12 * math.sin(w)), "open", out=1.4); b.mouth("grin"); b.face((0.10, 0.08), 0.12, (0.5 * math.sin(w / 2), -0.4), 0.1, 0); b.head(nod=10, turn=12 * math.sin(w / 2)); g.mouth("flat" if t < d * 0.45 else "scream"); g.face((0.10, 0.02), 0, (0.8 * math.sin(w / 2), 0.3), 0, 0); g.head(nod=16, turn=12 * math.sin(w / 2)); cam((0, -5.3 + 0.4 * ease(t / d), 2.35), (0, 0.6, 1.62), 38)
    return anim


def gotyou():
    K, g, B, ps, b, kick = lying()
    def anim(t, d):
        kick(t, 0.25, 0.08); b.hand(1, (0.92, -0.55, 1.12), "thumb"); u = snap(t / 0.2); b.hand(-1, (-0.42, -0.62, 0.70 + 0.2 * u), "fist"); b.talk(t, 0.05, d - 0.2); b.face((0.03, 0.08), 0.36, (0, -0.35), 0, blink(t, 1.6)); b.head(nod=9, tilt=6); g.mouth("grin"); g.face((0.10, 0.03), 0.2, (0, 0.9), 0, 0); g.head(nod=2); cam((0, -3.7, 2.55), (0, 0.9, 1.98), 38)
    return anim


def nospot():
    K, g, B, ps, b, kick = lying()
    def anim(t, d):
        kick(t, 1.0, 0.10 - 0.10 * ease(t / (d * 0.5))); b.root.rotation_euler = (0, 0, R(72 * ease(t / 0.3))); b.hand(1, (0.5, -0.6, 0.62)); b.hand(-1, (-0.5, -0.66, 0.62)); b.mouth("flat"); b.face((0.05, 0.05), 0.4, (0.3, -0.5), 0, 0); b.head(nod=14); g.mouth("scream"); g.face((0.11, 0.02), 0, (0, 0.6), 0, 0); g.head(nod=14, turn=8 * math.sin(t * 11)); cam((0, -4.9, 2.35), (0, 0.6, 1.62), 38)
    return anim


def ins():
    """when the earbud goes in: on a strong beat, seen from the drop"""
    a, b = kit.SH["bud"]; bar = 2 * 60 / BPM; h = kit.SH["song"][0]; return h - round((h - (a + 0.55 * (b - a))) / bar) * bar


def rings(parent, loc):
    rs = [torus(loc, 0.2, 0.014, "#FFFFFF", parent, rot=(0, R(90), 0), major=40, minor=8) for _ in range(3)]; [L._finish(q, "#FFFFFF", parent, 0.5, 2.5) for q in rs]; return rs


def bud():
    gymroom(sign=False); b = Bro((0, 0, 0), 0); b2 = empty((0, 0, 0), b.arms[-1]["hd"]); ball((0, -0.10, 0.09), 0.040, "#FFFFFF", b2, scale=(0.75, 1, 1), rough=0.2); aim(rod(0.018, "#FFFFFF", b2, rough=0.2), (0, -0.11, 0.09), (0, -0.125, -0.03)); rs = rings(None, (-0.36, -0.10, 2.36))
    def anim(t, d):
        k = ins() - kit.T0 if kit.SH else d * 0.55; u = ease((t - k + 0.55) / 0.50); o = ease((t - k - 0.10) / 0.25); on = t >= k; q = bounce(t)
        b.hand(-1, Vector((-0.80, -0.62, 1.00)).lerp(Vector((-0.50, -0.20, 1.50)), u) if not on else Vector((-0.50, -0.20, 1.50)).lerp(Vector((-0.92, -0.35, 1.20 + 0.06 * q)), o), "fist", out=1.8); show(b2, not on); show(b.bud, on); b.hand(1, (0.92, -0.35, 1.20 + 0.06 * q) if on else (0.95, -0.2, 0.3), "fist")
        b.mouth("grin"); b.face((0.10, 0.08) if on else (0.05, 0.05), 0.80 if on else 0.30, (-0.4 * (not on), 0), 0.1, 1.0 if 0 <= t - k < 0.12 else 0); b.head(nod=10 * q * on, turn=14, tilt=6 * on)
        for i, r in enumerate(rs):
            v = ((t - k) / 0.55 - i * 0.33) % 1.0 if on else 0.0; r.scale = (max(0.001, v * 2.8),) * 3; show(r, on and v < 0.93)
        z = 1 - 0.10 * ease((t - k) / 0.12); cam((-0.95 * z, -3.1 * z, 2.42), (-0.10, 0, 2.18), 37)
    return anim


def crushed(kind):
    def build():
        K, g, B, ps, b, kick = lying(bud=True, shirt=kind == 0)
        def anim(t, d):
            kick(t, 1.0); q = bounce(t); b.root.rotation_euler = (0, 0, R(150 if kind == 0 else 165)); b.head(nod=8 * q); b.hand(1, (0.95, -0.2, 1.2 + 0.08 * q)); b.hand(-1, (-0.95, -0.2, 1.2 + 0.08 * q))
            g.talk(t, 0.0, d - 0.1, "frown", "scream"); g.face((0.11, 0.02), 0.0, (0.25, 0.75), 0, 0); g.head(nod=14 + 3 * math.sin(t * 15), turn=7 * math.sin(t * 9))
            if kind:
                g.hand(1, (0.42, -0.46, 0.98 + 0.05 * math.sin(t * 18)), "open", out=1.0)
            cam((0.0, -3.0 + 0.2 * t / d, 2.35), (0, 0.45, 1.42), 38)
        return anim
    build.__name__ = "help2" if kind else "help1"
    return build


def rip():
    gymroom(); b = Bro((0, 0, 0), 0, bud=True); c = "#C6F135"; bits = [rbox((0, 0, 0), (0.36 + 0.08 * (k % 3), 0.04, 0.44), c, None, bevel=0.015) for k in range(6)]
    def anim(t, d):
        k = d * 0.62; on = t < k; q = bounce(t); u = ease((t - k + 0.22) / 0.22); v = ease((t - k) / 0.12); show(b.tank, on); show(b.abs, not on); x = 0.10 + 0.05 * u
        for s in (-1, 1):
            b.hand(s, Vector((0.95 * s, -0.30, 1.15 + 0.05 * q)).lerp(Vector((x * s, -0.66, 0.92)), ease((t - 0.10) / 0.25)) if on else Vector((x * s, -0.66, 0.92)).lerp(Vector((1.10 * s, -0.42, 1.02)), v), "fist", out=1.8)
        for i, o in enumerate(bits):
            p = max(0.0, t - k); show(o, p > 0); a = i * 1.05 + 0.4; o.location = (0.3 * math.cos(a) + 3.4 * math.cos(a) * p, -0.55 - 1.2 * p, 1.70 + (2.0 * math.sin(a) + 1.2) * p - 3.5 * p * p); o.rotation_euler = (5 * p + i, 7 * p, 4 * p)
        b.talk(t, 0.0, d - 0.12, "grin", "scream"); b.face((0.02, 0.09) if on else (0.12, 0.10), 0.42 if on else 0.0, (0, 0), 0, 0); b.head(nod=7 * q, tilt=5); cam((0, -4.3 + 0.35 * v, 2.15), (0, 0, 1.98), 38)
    return anim


def stars(n, cols=("#FFF6A8",)):
    return [flat([(0.09 * (1 if k % 2 else 0.30) * math.sin(k * math.pi / 4), 0.09 * (1 if k % 2 else 0.30) * math.cos(k * math.pi / 4)) for k in range(8)], cols[i % len(cols)], None, thick=0.01, emit=3.0) for i in range(n)]


def greatbody():
    """he poses for the mirror; you can be seen in it"""
    gymroom(); b = Bro((0, 0, 0), 0, bud=True, shirt=False); st = stars(6); K, B = empty((-0.95, 2.4, 0)), None; B, ps = barbell(K); K.scale = (0.55,) * 3; K.location = (-0.92, 1.7, 0.9)
    show(K, False)
    def anim(t, d):
        q = bounce(t); b.flex(t); b.talk(t, 0.05, d - 0.2, "grin", "scream"); b.face((0.05, 0.09), 0.42, (0.7 if t > d * 0.5 else -0.7, 0.4), 0, blink(t, 2.0)); b.head(turn=26 if t > d * 0.5 else -26, nod=4 * q, tilt=5); b.root.location.z = -0.03 * q
        for k, o in enumerate(st):
            a = t * 1.5 + k * 1.047; o.location = (1.12 * math.cos(a), -0.5, 2.0 + 0.85 * math.sin(a)); o.scale = (1.2 + 0.9 * math.sin(t * 7 + k * 2),) * 3
        cam((0, -5.0, 2.35), (0, 0, 2.02), 38)
    return anim


# ------------------------------------------------------------------ 5: the drop
def disco(t, ls):
    for k, l in enumerate(ls):
        on = int(beat(t) * 2 + k) % len(ls) < 2; l.data.energy = 320 if on else 10


def song():
    K, g, B, ps, b, kick = lying(party=True, bud=True, shirt=False); ls = [lamp((x, -0.6, 3.6), 10, c, 0.5) for x, c in ((-2.0, "#FF3FA4"), (-0.7, "#3FD0FF"), (0.7, "#FFE14D"), (2.0, "#7CFF5A"))]
    db = empty((0, 2.6, 4.05)); ball((0, 0, 0), 0.40, "#DDE6F2", db, rough=0.12, seg=16)
    def anim(t, d):
        kick(t, 1.2); disco(t, ls); q = bounce(t); s_ = math.sin(math.pi * beat(t)); db.rotation_euler = (0, 0, t * 3); b.root.location.x = 0.14 * s_; b.root.location.z = 0.13 - 0.10 * q; b.body.rotation_euler = (0, R(9 * s_), R(10 * s_))
        b.hand(1, (0.92, -0.35, 1.30 + 0.38 * s_), "fist", out=3.0); b.hand(-1, (-0.92, -0.35, 1.30 - 0.38 * s_), "fist", out=3.0); b.mouth("grin"); b.face((0.10, 0.08), 0.98, (0, 0), 0, 0); b.head(nod=14 * q, tilt=12 * s_); g.mouth("scream"); g.face((0.11, 0.02), 0, (0, 0.7), 0, 0); g.head(nod=14, turn=14 * math.sin(t * 13)); cam((0, -5.4 + 0.4 * ease(t / d), 2.45), (0, 0.6, 1.78), 37)
    return anim


def film():
    gymroom(party=False); C = [dict(skin="#8E5B3C", shirt="#F2F2F2", hair="#1C1410"), dict(skin="#F0C8A8", shirt="#2F6FA8", hair="#C9A23A"), dict(skin="#C48A62", shirt="#E2B33C", hair="#23170F"), dict(skin="#5E3B27", shirt="#58C26A", hair="#111111"), dict(skin="#E3AE88", shirt="#F0353B", hair="#6B4A2A")]
    gs = [Guy((x, y, 0), r, **C[k], hat=None, vest=None, mustache=False, mouth="grin", brow=(0.08, 0.06), lid=0.2) for k, (x, y, r) in enumerate(((-0.86, 0, 8), (0.02, 0.35, 0), (0.88, 0, -8), (-0.48, 1.2, 0), (0.55, 1.2, 0)))]; fl = []
    for k, g in enumerate(gs):
        ball((0, 0.07, 0.445), 0.348, C[k]["hair"], g.neck, scale=(1.02, 1.0, 1.0)); ball((0.05 * (-1) ** k, -0.13, 0.63), 0.19, C[k]["hair"], g.neck, scale=(1.25, 0.8, 0.5)); h = g.arms[1]["hd"]; r = empty((0, -0.10, 0.10), h); rbox((0, 0, 0), (0.15, 0.03, 0.29), "#22262E", r, bevel=0.015); fl.append(ball((0.035, -0.022, 0.10), 0.030, "#FFFFFF", r, scale=(1, 0.4, 1), emit=14.0))
    def anim(t, d):
        for k, g in enumerate(gs):
            g.hand(1, (0.20, -0.46, 0.72 + 0.03 * math.sin(t * 7 + k)), "fist", out=1.2); g.hand(-1, (-0.40, -0.25, 0.75) if k % 2 else (-0.36, -0.1, 0.0), "open" if k % 2 else "fist", out=1.2); g.talk(t, 0, d if k in (1, 2) else 0, "grin", "scream"); g.face((0.10, 0.08), 0.1, (0.1, -0.2), 0, blink(t + k * 0.4, 1.7)); g.head(nod=5 + 3 * bounce(t + 0.05 * k)); show(fl[k], int(t * 9 + k * 1.7) % 4 == 0)
        cam((0, -4.8, 1.85), (0, 0, 1.52), 39)
    return anim


def panini():
    K, g, B, ps, b, kick = lying(bro=False); br = []
    for c, w, l, s in (((0, 0.70, 0.80), 1.75, 1.75, -1), ((0, -0.20, 1.02), 1.12, 0.80, 1)):      # one slice behind you, one on top
        p = empty(c, rot=(R(38), 0, 0)); rbox((0, 0, 0), (w, l, 0.18), "#C98A35", p, bevel=0.09); rbox((0, 0, 0.012), (w - 0.10, l - 0.10, 0.18), "#F2CE8B", p, bevel=0.08); [rbox((0, l * (-0.33 + 0.22 * k), 0.098), (w - 0.22, 0.06, 0.03), "#7A4516", p, bevel=0.012) for k in range(4)]; br.append((p, Vector(c), s))
    ch = rbox((0, -0.16, 0.93), (1.2, 0.84, 0.05), "#FFC93A", None, rot=(R(38), 0, 0), bevel=0.02); lt = [ball((-0.55 + 0.157 * k, -0.52 - 0.02 * (k % 2), 0.60), 0.10, "#5DBB4A", None, scale=(1.1, 0.5, 0.45)) for k in range(8)]
    def anim(t, d):
        kick(t, 0.9); u = ease((t - d * 0.42) / 0.16); n = Vector((0, -0.62, 0.79))
        for p, c, s in br:
            p.location = c + n * (3.0 * (1 - u) * (s > 0) + 0.02 * abs(math.sin(t * 9)) * u * s) + Vector((0, 0, -2.0 * (1 - u) * (s < 0)))
        show(ch, u > 0.9); [show(o, u > 0.9) for o in lt]; g.mouth("scream"); g.face((0.11, 0.02), 0, (0, 0.35), 0.3, 0); g.head(nod=17, turn=9 * math.sin(t * 13)); cam((0, -4.4, 2.45), (0, 0.25, 1.25), 38)
    return anim


# ------------------------------------------------------------------ 6: granny
GRAN = dict(skin="#F0CDB4", shirt="#B79AE0", vest=None, pants="#7E6A9C", boots="#8A5A70", hat=None, hair="#E9EBF0", mustache=False, mouth="grin", brow=(0.06, 0.03), lid=0.38, wide=0.85, s=0.86)


def gran(loc, rot):
    o = Guy(loc, rot, **GRAN); n = o.neck; c = GRAN["hair"]; ball((0, 0.07, 0.445), 0.345, c, n, scale=(1.02, 1.0, 1.0)); ball((0, 0.12, 0.83), 0.16, c, n, scale=(1.1, 1, 0.85))
    for k in range(7):
        ball((-0.24 + 0.08 * k, -0.17 - 0.05 * math.sin(math.pi * k / 6), 0.635), 0.075, c, n)
    for q in (-1, 1):
        torus((0.118 * q, -0.345, 0.420), 0.115, 0.013, "#7A4FC0", n, rot=(R(90), 0, 0), major=28, minor=8); ball((0.325 * q, -0.02, 0.22), 0.028, "#FFFFFF", n)
    aim(rod(0.011, "#7A4FC0", n), (-0.02, -0.36, 0.425), (0.02, -0.36, 0.425)); [ball((0.17 * math.sin(a), -0.02 - 0.24 * math.cos(a), 0.655 - 0.055 * math.cos(a)), 0.028, "#FFFFFF", o.body, rough=0.2) for a in (-1.0, -0.6, -0.2, 0.2, 0.6, 1.0)]; return o


def granny():
    K, g, B, ps, b, kick = lying(party=False, bud=True, shirt=False); o = gran((0.98, -0.30, 0), -24)
    def anim(t, d):
        kick(t, 0.5); q = bounce(t); s_ = math.sin(math.pi * beat(t)); b.root.rotation_euler = (0, 0, R(160)); b.hand(1, (0.92, -0.35, 1.30 + 0.3 * s_), out=3.0); b.hand(-1, (-0.92, -0.35, 1.30 - 0.3 * s_), out=3.0); b.head(nod=12 * q)
        o.root.location.x = 0.86 + 0.9 * (1 - ease(t / 0.35)); o.talk(t, 0.15, d - 0.15); o.face((0.08, 0.03), 0.34, (-0.6, -0.5), 0, blink(t, 1.7)); o.head(turn=-18, nod=10, tilt=6); o.hand(-1, (-0.36, -0.44, 0.40), "open", rot=(20, -20, 0)); o.hand(1, (0.34, -0.2, 0.1)); g.mouth("flat" if t > d * 0.5 else "scream"); g.face((0.12, 0.03), 0, (0.7 * ease(t / 0.4), 0.4), 0, 0); g.head(nod=14, turn=24 * ease(t / 0.4)); cam((0.22, -4.9, 2.25), (0.22, 0.5, 1.50), 38)
    return anim


def curl():
    K, g, B, ps, b, kick = lying(party=False, bud=True, shirt=False); o = gran((0.86, -0.75, 0), -10)
    def anim(t, d):
        u = ease((t - 0.10) / 0.28); reps = 0.5 - 0.5 * math.cos(max(0, t - 0.45) * 7.5); q = bounce(t); s_ = math.sin(math.pi * beat(t)); kick(t, 0.0)
        hz = 0.32 + 0.80 * u * (1 - 0.55 * reps) if t > 0.45 else 0.32 + 0.80 * u; o.hand(-1, (-0.46, -0.44, hz), "fist", out=1.6); w = o.body.matrix_world @ Vector((-0.46, -0.50, hz)); B.location = Vector((0, -0.02, 1.33)).lerp(K.matrix_world.inverted() @ w, u); B.rotation_euler = (0, R(3 * math.sin(t * 5)), 0)
        o.hand(1, (0.40, -0.12, 0.10)); o.mouth("grin"); o.face((0.08, 0.05), 0.40, (0, 0), 0, blink(t, 1.3)); o.head(tilt=6 * math.sin(t * 5)); b.root.rotation_euler = (0, 0, R(165)); b.hand(1, (0.92, -0.35, 1.30 + 0.3 * s_), out=3.0); b.hand(-1, (-0.92, -0.35, 1.30 - 0.3 * s_), out=3.0); b.head(nod=12 * q)
        [g.hand(k, (0.42 * k, -0.25, 0.80), "open", out=1.4) for k in (-1, 1)]; g.mouth("scream"); g.face((0.13, 0.08), 0, (0.8, 0.7), 0, blink(t, 0.9)); g.head(nod=4, turn=26); cam((0.24, -6.0, 2.10), (0.24, 0, 1.55), 38)
    return anim


# ------------------------------------------------------------------ 7: after
OUT_AT = 0.30


def dude():
    gymroom(); b = Bro((0, 0, 0), 0, bud=True, shirt=False); b2 = empty((0, 0, 0), b.arms[-1]["hd"]); ball((0, -0.10, 0.09), 0.040, "#FFFFFF", b2, scale=(0.75, 1, 1), rough=0.2); aim(rod(0.018, "#FFFFFF", b2, rough=0.2), (0, -0.11, 0.09), (0, -0.125, -0.03))
    def anim(t, d):
        on = t < OUT_AT; u = ease((t - OUT_AT) / 0.25); show(b.bud, on); show(b2, not on); b.hand(-1, Vector((-0.50, -0.20, 1.50)).lerp(Vector((-0.55, -0.74, 1.16)), u), "fist", out=1.8); b.hand(1, Vector((0.95, -0.2, 0.4)).lerp(Vector((0.55, -0.74, 1.10)), u), "open", rot=(0, 20, 0)); b.talk(t, OUT_AT, d - 0.15, "grin", "scream"); b.face((0.12, 0.09), 0.0, (0, -0.35), 0, 0); b.head(nod=9 + 4 * math.sin(t * 9), tilt=5); cam((0, -3.9 + 0.2 * t / d, 2.30), (0, 0, 2.10), 38)
    return anim


def light_():
    K, g, B, ps, b, kick = lying(bar=False, bro=False); st = stars(5)
    def anim(t, d):
        kick(t, 0.0); [g.hand(k, (0.44 * k, 0.05, 0.10), "open", out=1.6) for k in (-1, 1)]; g.talk(t, 0.05, d - 0.35, "flat", "scream"); g.face((0.10, 0.04), 0.30, (0, 0.8), 1.7, blink(t, 1.5)); g.head(nod=10, tilt=9 * math.sin(t * 2.5))
        for k, o in enumerate(st):
            a = t * 3 + k * 1.257; o.location = (0.44 * math.cos(a), 0.55 + 0.25 * math.sin(a), 1.98 + 0.10 * math.sin(a)); o.scale = (1.3,) * 3
        cam((0, -2.6 + 0.2 * t / d, 2.25), (0, 0.5, 1.45), 38)
    return anim


def ceiling():
    K, g, B, ps, b, kick = lying(bar=False, shirt=False)
    def anim(t, d):
        kick(t, 0.0); [g.hand(k, (0.44 * k, 0.05, 0.10), "open", out=1.6) for k in (-1, 1)]; u = snap(t / 0.2); b.hand(1, Vector((0.9, -0.3, 0.8)).lerp(Vector((0.62, -0.45, 1.86)), u), "open", out=2.0); b.hand(-1, (-0.55, -0.60, 0.72), "fist"); b.talk(t, 0.05, d - 0.2); b.face((0.04, 0.09), 0.35, (0, -0.5 if t > d * 0.5 else 0.9), 0, blink(t, 1.8)); b.head(nod=8 if t > d * 0.5 else -12, tilt=5); g.mouth("flat"); g.face((0.08, 0.04), 0.35, (0, 0.8), 1.4, 0); g.head(nod=6); cam((0, -4.3, 2.55), (0, 0.8, 1.92), 38)
    return anim


def noodles():
    """your arms are done for today"""
    gymroom(); b = Bro((0.55, 0.55, 0), -14, shirt=False); g = Guy((-0.56, -0.1, 0), 12, **KIDG); D = []
    for q in (-1, 1):
        a = g.arms[q]; [show(a[k], False) for k in ("up", "lo", "el", "fist", "th")]; hd = a["hd"]; D.append((q, [rod(0.078, KID["shirt"], g.body) for _ in range(6)], [ball((0, 0, 0), 0.078, KID["shirt"], g.body) for _ in range(6)], hd, a["sh"]))
    def anim(t, d):
        for q, rs, bs, hd, s in D:
            p = Vector(s); w = 0.0
            for k in range(6):
                w = 0.50 * math.sin(t * 7 - k * 0.75 + q) * (k + 1) / 6; e = p + Vector((0.155 * math.sin(w) + 0.030 * q, -0.02 - 0.01 * k, -0.155 * math.cos(w))); aim(rs[k], p, e); bs[k].location = e; p = e
            hd.location = p + Vector((0, 0, -0.06)); hd.rotation_euler = (R(180), R(-math.degrees(w)), 0); show(hd, True); [show(g.arms[q][k], False) for k in ("fist", "th")]
        u = snap((t - d * 0.52) / 0.2); b.hand(-1, (-0.70, -0.70, 0.62 + 0.08 * abs(math.sin(t * 8))), "open", rot=(90, 0, 0), out=1.4); b.hand(1, Vector((0.95, -0.2, 0.3)).lerp(Vector((0.85, -0.55, 1.25)), u), "thumb"); b.mouth("grin"); b.face((0.08, 0.07), 0.25, (-0.6 * (1 - u), -0.4 * (1 - u)), 0, blink(t, 1.9)); b.head(nod=7, turn=-14 * (1 - u)); g.mouth("flat"); g.face((0.11, 0.01), 0.30 - 0.3 * u, (0.6 * u, 0.5 * u), 0, blink(t, 1.7)); g.head(turn=18 * u, tilt=5 * math.sin(t * 3)); g.root.rotation_euler = (0, 0, R(12 + 10 * math.sin(t * 7))); cam((0.04, -4.9, 2.0), (0.02, 0, 1.90), 39)
    return anim


def legday():
    gymroom(); b = Bro((0, 0, 0), 0, shirt=False)
    def anim(t, d):
        b.hand(-1, (-0.95, -0.2, 0.3)); u = snap(t / 0.2); b.hand(1, Vector((0.95, -0.2, 0.3)).lerp(Vector((0.50, -0.06, 1.82)), u), "open", out=3.0); b.talk(t, 0.05, d - 0.30, "flat", "scream"); b.face((0.02, 0.10), 0.12, (0.4, 0.5), 0, blink(t, 1.6)); b.head(tilt=11, turn=6); cam((0, -3.7, 2.35), (0, 0, 2.10), 38)
    return anim


def legs():
    """the camera goes down"""
    gymroom(); b = Bro((0, 0, 0), 0, shirt=False); g = Guy((-1.12, -0.15, 0), 34, **KIDG)
    def anim(t, d):
        f = ease((t - 0.62) / 0.20) ** 1.4; b.pants.location.z = 0.80 - 0.69 * f; b.pants.scale = (1 + 0.12 * f, 1 + 0.12 * f, 1 - 0.80 * f)
        u = ease((t - 0.10) / 0.55); w = math.sin(t * 6); b.hand(-1, (-0.95, -0.2, 0.3)); b.hand(1, (0.95, -0.2, 0.3)); b.mouth("grin"); b.face((0.07, 0.05), 0.30, (0, 0), 0.4, blink(t, 1.2)); b.head(tilt=5 * w); [setattr(b.root, "rotation_euler", (0, R(1.6 * w), 0))]
        v = t > 1.45; g.mouth("flat"); g.face((0.10, 0.03), 0.12, (0.5, -0.8) if not v else (-0.45, 0), 0, 0); g.head(nod=16 if not v else 0, turn=20 if not v else -30); cam(Vector((0, -3.7, 2.35)).lerp(Vector((-0.34, -5.1, 0.95)), u), Vector((0, 0, 2.10)).lerp(Vector((-0.34, 0, 1.16)), u), 38 - 2 * u)
    return anim


TAGS = [("DAY 1", "plates", "gotyou"), ("LEG DAY", "legs", "legs")]


def touch(f, t, sh, end):
    import cv2, numpy as np
    s = 0.0; k = next((n for n, (a, b) in sh.items() if a <= t < b), ""); a, b = sh.get(k, (0, 1)); d = b - a
    if k in ("help1", "help2", "panini"):
        s = 5.0
    elif k in ("song",):
        s = 8.0
    for name, u, amp in (("rip", 0.62 * (sh["rip"][1] - sh["rip"][0]), 20.0), ("roll", 0.42, 16.0), ("panini", 0.42 * (sh["panini"][1] - sh["panini"][0]) + 0.10, 18.0)):
        q = t - sh[name][0] - u
        if 0 <= q < 0.30:
            s = max(s, amp * (1 - q / 0.30))
    if s:
        f = cv2.warpAffine(f, np.float32([[1.03, 0, -16 + s * math.sin(t * 71)], [0, 1.03, -28 + s * math.cos(t * 59)]]), (1080, 1920), borderMode=cv2.BORDER_REFLECT)
    return f


BLUR = {"roll"}
REST = {4: (0.0, 0.15), 6: (0.25, 0.35), 10: (0.0, 0.70), 13: (0.0, 0.70), 17: (0.0, 0.25), 18: (0.0, 0.70), 20: (0.25, 0.0), 22: (0.30, 0.0), 23: (0.0, 0.20), 24: (0.0, 0.20), 26: (0.0, 0.15)}
SHOTS = [("carry", 0, 1, carry), ("shape", 1, 0.55, shape), ("die", 1, 0.45, die), ("eat", 2, 1, eat), ("cereal", 3, 1, cereal), ("onebite", 4, 1, onebite), ("pre", 5, 1, pre), ("chalk", 6, 1, chalk), ("prepre", 7, 1, prepre), ("push", 8, 1, push), ("notmoving", 9, 1, notmoving), ("brake", 10, 0.68, brake), ("roll", 10, 0.32, roll),
         ("plates", 11, 1, plates), ("gotyou", 12, 1, gotyou), ("nospot", 13, 0.40, nospot), ("bud", 13, 0.60, bud), ("help1", 14, 1, crushed(0)), ("rip", 15, 1, rip), ("help2", 16, 1, crushed(1)), ("greatbody", 17, 1, greatbody), ("song", 18, 1, song), ("film", 19, 0.45, film), ("panini", 19, 0.55, panini),
         ("granny", 20, 1, granny), ("curl", 21, 1, curl), ("dude", 22, 1, dude), ("light", 23, 1, light_), ("ceiling", 24, 1, ceiling), ("noodles", 25, 1, noodles), ("legday", 26, 1, legday), ("legs", 27, 1, legs)]
