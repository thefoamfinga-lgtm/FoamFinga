"""Small helpers for the cartoons: a talking close-up, the earbud shot, a hospital, more people."""
from kit import *
import kit
from crane2 import hairdo, HR, MOM, COP, walkie, phone  # noqa: F401
from gym import stars, rings, GRAN, gran  # noqa: F401


def solo(name, bg, make, hands=None, look=(0, 0), brow=(0.07, 0.05), lid=0.30, derp=0.0, shut="flat", mouth="scream", turn=0, tilt=4, nod=0, dist=2.9, h=1.80, at=1.60, lens=40, music=False, tail=0.22, start=0.05, extra=None):
    """one person who says one line. hands(g, t, d) moves the hands, extra(g) builds more and may return anim(t, d)"""
    def build():
        bg(); g = make(); ex = extra(g) if extra else None
        def anim(t, d):
            q = bounce(t) if music else 0.0; g.talk(t, start, d - tail, shut, mouth); l = look(t, d) if callable(look) else look; g.face(brow, lid, l, derp, blink(t, 1.9)); g.head(nod=nod + 8 * q + 2.5 * math.sin(t * 7), turn=turn, tilt=tilt + (5 * math.sin(math.pi * beat(t) / 2) if music else 1.5 * math.sin(t * 4))); g.root.location.z = -0.03 * q
            if hands:
                hands(g, t, d)
            if ex:
                ex(t, d)
            cam((0, -dist + 0.2 * t / d, h), (0, 0, at), lens)
        return anim
    build.__name__ = name; return build


def up(to, start=0.0, side=1, kind="open", rot=(0, 0, 0), frm=(0.38, -0.15, 0.0), out=1.0, shake=0.0):
    """a hand that goes up quickly"""
    def f(g, t, d):
        u = snap((t - start) / 0.2); a, b = Vector((frm[0] * side, frm[1], frm[2])), Vector((to[0] * side, to[1], to[2] + shake * math.sin(t * 12))); g.hand(side, a.lerp(b, u), kind, rot=rot, out=out); g.hand(-side, (-0.38 * side, -0.15, 0.0))
    return f


def ins(shot, drop):
    """when the earbud goes in: on a strong beat, seen from the drop"""
    a, b = kit.SH[shot]; bar = 2 * 60 / BPM; h = kit.SH[drop][0]; return h - round((h - (a + 0.60 * (b - a))) / bar) * bar


def bud_in(name, bg, make, drop):
    def build():
        bg(); g = make(); show(g.bud, False); rs = rings(None, (-0.36, -0.04, 1.86)); b2 = empty((0, 0, 0), g.arms[-1]["hd"]); ball((0, -0.10, 0.08), 0.052, "#FFFFFF", b2, scale=(0.75, 1, 1), rough=0.2); aim(rod(0.024, "#FFFFFF", b2, rough=0.2), (0, -0.11, 0.08), (0, -0.13, -0.07))
        def anim(t, d):
            k = ins(name, drop) - kit.T0 if kit.SH else d * 0.6; u = ease((t - k + 0.60) / 0.55); o = ease((t - k - 0.10) / 0.25); on = t >= k; q = bounce(t) * on
            g.hand(-1, Vector((-0.50, -0.42, 0.42)).lerp(Vector((-0.42, -0.12, 0.93)), u) if not on else Vector((-0.42, -0.12, 0.93)).lerp(Vector((-0.50, -0.42, 0.42 + 0.05 * q)), o), "fist", out=1.4); show(b2, not on); show(g.bud, on); g.hand(1, (0.40, -0.2, 0.0)); g.mouth("grin")
            g.face((0.10, 0.08) if on else (0.075, 0.055), 0.62 if on else 0.36, (-0.4 * (not on), 0), 0.4, 1.0 if 0 <= t - k < 0.12 else 0); g.head(nod=9 * q, turn=16, tilt=-6 if on else 5); g.root.location.z = -0.03 * q
            for i, r in enumerate(rs):
                v = ((t - k) / 0.55 - i * 0.33) % 1.0 if on else 0.0; r.scale = (max(0.001, v * 2.6),) * 3; show(r, on and v < 0.93)
            z = 1 - 0.10 * ease((t - k) / 0.12); cam((-1.02 * z, -1.95 * z, 1.92), (-0.14, 0, 1.70), 34)
        return anim
    build.__name__ = name; return build


# ------------------------------------------------------------------ hospital
WALL, MINT, SCRUB = "#F4DFB4", "#B9C6CF", "#2FB39E"
DOC = {**KID, "hat": SCRUB, "vest": None, "pants": SCRUB, "scrubs": SCRUB}
NURSE = dict(skin="#A96F4E", shirt="#F48FB1", vest=None, pants="#F48FB1", boots="#FFFFFF", hat=None, hair="#2B1712", mustache=False, pony=True, mouth="flat", brow=(0.06, 0.0), lid=0.18, wide=0.88)
HURT = dict(skin="#E79C7C", shirt="#F2F2F2", vest=None, pants="#2E3440", hat=None, hair="#4A4A4F", mouth="frown", brow=(-0.045, 0.045), lid=0.40, tie="#C62F3A", bandage=True)


def doc(loc=(0, 0, 0), rot=0, bud=False, **k):
    """the star as a surgeon: green cap with his tassel, mask under the chin"""
    g = Guy(loc, rot, **{**DOC, "bud": bud, **k}); n = g.neck; [show(o, False) for o in g.hat.children if o != g.tassel]; ball((0, 0.03, 0.565), 0.355, SCRUB, n, scale=(1.05, 1.02, 0.78)); torus((0, 0.01, 0.590), 0.352, 0.030, "#2F9384", n, rot=(R(-6), 0, 0), major=36, minor=8).scale = (1.02, 1.0, 1)
    if k.get("mask", True):
        rbox((0, -0.27, 0.02), (0.28, 0.10, 0.13), "#DDF3F0", n, bevel=0.04)
    return g


def nurse(loc=(0, 0, 0), rot=0, **k):
    g = Guy(loc, rot, **{**NURSE, **k}); hairdo(g, NURSE["hair"], True); rbox((0.14, -0.285, 0.48), (0.13, 0.02, 0.09), "#FFFFFF", g.body, bevel=0.008); return g


def ward():
    world("#E4EEF5", 0.60); lamp((0, -1.2, 3.6), 90, "#FFFFFF", 0.9); fill((1.5, -4, 3), (0, 0, 1.2), 90); box((0, 3.0, 2), (18, 0.2, 6), WALL); box((0, 0, -0.05), (18, 18, 0.1), MINT)
    for k in range(14):
        box((-6.5 + k, 2.89, 1.0), (0.03, 0.02, 2.0), "#E3C993")
    box((0, 2.88, 2.0), (18, 0.04, 0.10), "#E08F5A"); rbox((-1.6, 2.85, 2.72), (0.62, 0.06, 0.62), "#FFFFFF"); heart(empty((-1.6, 2.78, 2.72)), 0.0, 0.2, "#E2452F"); rbox((1.55, 2.80, 2.70), (1.2, 0.35, 0.8), "#FFFFFF", bevel=0.05); aim(rod(0.02, "#9AA6B2"), (1.55, 2.60, 2.36), (1.55, 2.60, 3.04))


def theatre(bud=True):
    """he stands behind the table, the boss lies on it with his head to the left; lid = the blue sheet"""
    ward(); L0 = empty((0.55, 0.4, 3.35)); cyl((0, 0, 0), 0.62, 0.14, "#F4F6F8", L0, verts=32); cyl((0, 0, -0.08), 0.52, 0.03, "#FFFFFF", L0, verts=32, emit=4.0)
    rbox((0.15, 0.0, 0.62), (2.7, 0.95, 0.14), "#C9D2DC"); rbox((0.15, 0, 0.32), (0.5, 0.6, 0.6), "#9AA6B2"); rbox((0.15, 0.0, 0.76), (2.6, 0.9, 0.16), "#FFFFFF", bevel=0.07); rbox((-0.95, 0.0, 0.90), (0.55, 0.72, 0.16), "#FFFFFF", bevel=0.08)
    lid = empty((0.55, 0.36, 0.92)); ball((0, -0.36, 0.0), 0.5, "#8FD0F0", lid, scale=(1.75, 0.80, 0.58))
    b = Guy((0, 0, 0), 0, **HURT, legs=False); b.root.rotation_mode = "QUATERNION"; b.root.matrix_world = Matrix.Translation((0.42, -0.02, 0.98)) @ Matrix.Rotation(R(-62), 4, "Y") @ Matrix.Translation((0, 0, -0.86)); g = doc((0.62, 0.95, 0.02), 0, bud)
    m = empty((1.50, 0.10, 0)); rbox((0, 0, 0.72), (0.56, 0.55, 1.44), "#EDF2F7", m, bevel=0.06); rbox((0, -0.28, 1.12), (0.44, 0.04, 0.34), "#0F2A24", m); zs = (0, 0.02, 0.10, -0.08, 0.02, 0, 0)
    for k in range(6):
        aim(rod(0.010, "#3BE36B", m, verts=8), (-0.19 + 0.063 * k, -0.31, 1.12 + zs[k]), (-0.19 + 0.063 * (k + 1), -0.31, 1.12 + zs[k + 1]))
    return b, g, lid


def bedtop():
    """the boss in bed, seen from above"""
    world("#CFEDE8", 0.65); fill((1.4, -3.4, 3.0), (0, 0, 1.5), 80, 1.8); lamp((-1.6, -1.6, 3.2), 40, "#FFFFFF", 0.8); box((0, 1.2, 1.5), (9, 0.1, 9), MINT); rbox((0, 0.62, 1.0), (2.05, 0.2, 3.2), "#C4D6E6", bevel=0.09); rbox((0, 0.42, 1.95), (1.35, 0.34, 0.86), "#E9F0F6", bevel=0.16); rbox((0, 0.60, 2.75), (2.15, 0.3, 0.16), "#9AA6B2", bevel=0.05)
    b = Guy((0, 0, 0), 0, **HURT, legs=False); rbox((0, 0.05, 0.62), (1.85, 0.72, 1.05), "#8FD0F0", bevel=0.2); return b


def face_heart(parent, s=0.30):
    """a cartoon heart that is still in a good mood"""
    r = empty((0, 0, 0), parent); heart(r, 0.0, s, "#FF4F81")
    for q in (-1, 1):
        ball((0.085 * q, -0.075, 0.05), 0.045, "#FFFFFF", r, scale=(1, 0.5, 1.1)); ball((0.085 * q, -0.10, 0.05), 0.020, "#15151A", r)
    aim(rod(0.010, "#5A1720", r), (-0.04, -0.085, -0.045), (0.0, -0.085, -0.06)); aim(rod(0.010, "#5A1720", r), (0.0, -0.085, -0.06), (0.04, -0.085, -0.045)); return r


def duck(parent, s=1.0):
    r = empty((0, 0, 0), parent); r.scale = (s,) * 3; ball((0, 0, 0), 0.16, "#FFD21A", r, scale=(1.25, 0.9, 0.85), rough=0.25); ball((-0.12, 0, 0.17), 0.105, "#FFD21A", r, rough=0.25); aim(rod(0.045, "#FF8A1A", r, r2=0.02), (-0.20, -0.02, 0.16), (-0.31, -0.03, 0.15)); ball((-0.15, -0.09, 0.20), 0.018, "#15151A", r); return r


def paper_news(parent):
    n = empty((0, 0, 0), parent)
    for q in (-1, 1):
        box((0.225 * q, 0, 0), (0.47, 0.012, 0.58), "#F1EDE2", n, rot=(0, 0, R(14 * q))); [box((0.235 * q, -0.012, z), (0.36, 0.004, 0.025), "#8E8A80", n, rot=(0, 0, R(14 * q))) for z in (0.06, -0.02, -0.10, -0.18)]
    text("NEWS", (0, -0.075, 0.19), 0.15, "#1B1F27", n, extrude=0.001); return n
