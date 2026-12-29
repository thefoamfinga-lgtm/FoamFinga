"""Low-poly kit for the "minor inconvenience" channel: faceted people, sets and props, built with Blender (bpy).

Every shot is built from scratch (reset -> set -> people -> props -> camera) and rendered as one still with Cycles
on CPU; motion is added later in 2D. Characters face -Y; cameras usually sit at -Y looking toward +Y.
All characters and designs here are original."""
import math, random
import bpy
from mathutils import Vector, Euler

R = math.radians


# ------------------------------------------------------------------ basics
def reset(res=(720, 1280), samples=10):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 3
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 1
    sc.cycles.transmission_bounces = 0
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.render.film_transparent = False
    _MATS.clear()
    return sc


_MATS = {}


def hexc(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb)


def mat(color, rough=0.75, emit=0.0, name=None):
    key = (color, rough, emit)
    if key in _MATS:
        return _MATS[key]
    c = hexc(color) if isinstance(color, str) else color
    m = bpy.data.materials.new(name or f"m{len(_MATS)}")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*c, 1)
        b.inputs["Emission Strength"].default_value = emit
    _MATS[key] = m
    return m


def _finish(o, color, parent=None, rough=0.75, emit=0.0, smooth=False):
    if color is not None:
        o.data.materials.append(mat(color, rough, emit))
    if hasattr(o.data, "polygons"):
        for p in o.data.polygons:
            p.use_smooth = smooth
    if parent is not None:
        o.parent = parent
    return o


def box(loc, size, color, parent=None, rot=(0, 0, 0), rough=0.75, emit=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = size
    return _finish(o, color, parent, rough, emit)


def gem(loc, r, color, parent=None, sub=1, scale=(1, 1, 1), rough=0.75, emit=0.0, rot=(0, 0, 0)):
    """Faceted ball (icosphere)."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = scale
    return _finish(o, color, parent, rough, emit)


def cyl(loc, r, depth, color, parent=None, verts=8, rot=(0, 0, 0), rough=0.75, emit=0.0, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = scale
    return _finish(o, color, parent, rough, emit)


def cone(loc, r1, r2, depth, color, parent=None, verts=6, rot=(0, 0, 0), rough=0.75):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot)
    return _finish(bpy.context.object, color, parent, rough)


def torus(loc, R_, r, color, parent=None, rot=(0, 0, 0), major=12, minor=6):
    bpy.ops.mesh.primitive_torus_add(major_radius=R_, minor_radius=r, major_segments=major, minor_segments=minor,
                                     location=loc, rotation=rot)
    return _finish(bpy.context.object, color, parent)


def empty(loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    o = bpy.data.objects.new("pivot", None)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    if parent is not None:
        o.parent = parent
    return o


def text(s, loc, size, color, parent=None, rot=(R(90), 0, 0), extrude=0.02, emit=0.0, align="CENTER"):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    o = bpy.context.object
    o.data.body = s
    o.data.size = size
    o.data.extrude = extrude
    o.data.align_x = align
    o.data.align_y = "CENTER"
    o.data.materials.append(mat(color, 0.5, emit))
    if parent is not None:
        o.parent = parent
    return o


def cord(points, color="#FF7A1A", r=0.035, emit=0.0):
    """A cable along points (smooth Bezier)."""
    cu = bpy.data.curves.new("cord", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 1
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(points) - 1)
    for bp, p in zip(sp.bezier_points, points):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    o = bpy.data.objects.new("cord", cu)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat(color, 0.6, emit))
    return o


def world(color, strength=1.0):
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*hexc(color), 1)
    bg.inputs["Strength"].default_value = strength


def sun(rot=(50, 0, 30), energy=3.5, color="#FFF4E0", angle=6):
    bpy.ops.object.light_add(type="SUN")
    s = bpy.context.object
    s.rotation_euler = (R(rot[0]), R(rot[1]), R(rot[2]))
    s.data.energy = energy
    s.data.color = hexc(color)
    s.data.angle = R(angle)
    return s


def lamp(loc, energy=200, color="#FFD9A0", size=0.3):
    bpy.ops.object.light_add(type="POINT", location=loc)
    p = bpy.context.object
    p.data.energy = energy
    p.data.color = hexc(color)
    p.data.shadow_soft_size = size
    return p


def fill(loc, target, energy=250, size=3.0, color="#FFF6EC"):
    """Big soft light from near the camera, so faces read even in night scenes."""
    bpy.ops.object.light_add(type="AREA", location=loc)
    a = bpy.context.object
    a.data.energy = energy
    a.data.size = size
    a.data.color = hexc(color)
    d = Vector(target) - Vector(loc)
    a.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return a


def camera(loc, target, lens=28, fill_energy=250):
    if fill_energy:
        up = Vector(loc) + Vector((0.6, 0.3, 0.9))
        fill(tuple(up), target, fill_energy)
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.object
    cam.data.lens = lens
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam
    return cam


def render(path):
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


# ------------------------------------------------------------------ people
SKIN = {"light": "#F0C8A8", "fair": "#E3AE88", "tan": "#C48A62", "brown": "#8E5B3C", "dark": "#5E3B27"}

# joint rotations in degrees. Arms: (forward, out, twist) -> mapped per side. Legs: (forward, out, 0).
POSES = {
    "stand": dict(sh=((5, 10, 0), (5, 10, 0)), el=(15, 15), hip=((0, 2, 0), (0, 2, 0)), knee=(0, 0)),
    "reach": dict(sh=((-85, 8, 0), (5, 12, 0)), el=(0, 15), hip=((0, 2, 0), (0, 2, 0)), knee=(0, 0), lean=12),
    "push": dict(sh=((-80, 12, 0), (-80, 12, 0)), el=(35, 35), hip=((-30, 2, 0), (25, 2, 0)), knee=(35, 5), lean=28),
    "scream": dict(sh=((-20, 150, 0), (-20, 150, 0)), el=(70, 70), hip=((0, 10, 0), (0, 10, 0)), knee=(0, 0), tilt=-12),
    "hips": dict(sh=((15, 42, 0), (15, 42, 0)), el=((20, 115), (20, 115)), hip=((0, 6, 0), (0, 6, 0)), knee=(0, 0)),
    "shrug": dict(sh=((-10, 45, 0), (-10, 45, 0)), el=(95, 95), hip=((0, 3, 0), (0, 3, 0)), knee=(0, 0), tilt=6),
    "hold": dict(sh=((-50, 14, 0), (-50, 14, 0)), el=(70, 70), hip=((0, 3, 0), (0, 3, 0)), knee=(0, 0)),
    "carry_up": dict(sh=((-160, 20, 0), (-160, 20, 0)), el=(30, 30), hip=((0, 4, 0), (0, 4, 0)), knee=(0, 0)),
    "run": dict(sh=((-55, 10, 0), (45, 10, 0)), el=(80, 80), hip=((-45, 2, 0), (30, 2, 0)), knee=(20, 85), lean=14),
    "point": dict(sh=((-85, 30, 0), (5, 10, 0)), el=(0, 15), hip=((0, 2, 0), (0, 2, 0)), knee=(0, 0)),
    "sit": dict(sh=((-35, 10, 0), (-35, 10, 0)), el=(60, 60), hip=((-90, 6, 0), (-90, 6, 0)), knee=(90, 90)),
    "lie": dict(sh=((0, 12, 0), (0, 12, 0)), el=(10, 10), hip=((0, 4, 0), (0, 4, 0)), knee=(0, 0)),
    "lie_reach": dict(sh=((0, 80, 0), (0, 12, 0)), el=(0, 10), hip=((0, 4, 0), (0, 4, 0)), knee=(0, 0)),
    "dangle": dict(sh=((0, 6, 0), (-30, 25, 0)), el=(0, 40), hip=((0, 2, 0), (0, 2, 0)), knee=(0, 0), tilt=-14),
    "facepalm": dict(sh=((-60, 20, 0), (5, 10, 0)), el=(140, 15), hip=((0, 2, 0), (0, 2, 0)), knee=(0, 0), tilt=10),
}

# brows: (inner raise, outer raise) in units; eyes: scale; mouth kind
FACES = {
    "neutral": dict(brow=(0, 0), eye=1.0, mouth="line"),
    "angry": dict(brow=(-0.05, 0.03), eye=1.0, mouth="frown"),
    "furious": dict(brow=(-0.07, 0.04), eye=1.0, mouth="yell"),
    "shocked": dict(brow=(0.06, 0.06), eye=1.5, mouth="o"),
    "scream": dict(brow=(0.05, -0.02), eye=1.3, mouth="scream"),
    "smug": dict(brow=(0.0, 0.04), eye=0.7, mouth="smirk"),
    "happy": dict(brow=(0.03, 0.03), eye=1.0, mouth="smile"),
    "tired": dict(brow=(-0.01, -0.03), eye=0.45, mouth="line"),
    "pain": dict(brow=(0.05, -0.04), eye=0.4, mouth="grit"),
    "determined": dict(brow=(-0.04, 0.02), eye=0.9, mouth="line"),
}


class Person:
    """A faceted toy person (~1.9 units tall). Pivots: root (feet), torso, neck, shoulders, elbows, hips, knees."""

    def __init__(self, loc=(0, 0, 0), rot_z=0, skin="fair", top="#E2552B", pants="#55565E", shoes="#F2F2F2",
                 hair="#2A1D16", hair_style="messy", face="neutral", pose="stand", hood=True, beard=None,
                 glasses=False, cardigan=False, scale=1.0, sweat=False, soot=False):
        sk = SKIN.get(skin, skin)
        p = POSES[pose]
        self.root = empty(loc, rot=(0, 0, R(rot_z)))
        self.root.scale = (scale,) * 3
        if pose in ("lie", "lie_reach"):
            self.root.rotation_euler = (R(-90), 0, R(rot_z))
        body = empty((0, 0, 0.92), self.root, rot=(R(-p.get("lean", 0)), 0, 0))
        # legs
        for side, hip_rot, knee in ((1, p["hip"][0], p["knee"][0]), (-1, p["hip"][1], p["knee"][1])):
            hip = empty((0.14 * side, 0, 0), body, rot=(R(hip_rot[0]), R(-hip_rot[1] * side), 0))
            box((0, 0, -0.22), (0.22, 0.24, 0.46), pants, hip)
            kn = empty((0, 0, -0.44), hip, rot=(R(knee), 0, 0))
            box((0, 0, -0.2), (0.2, 0.22, 0.42), pants, kn)
            box((0, -0.06, -0.44), (0.22, 0.34, 0.1), shoes, kn)
        # torso
        tor = box((0, 0, 0.36), (0.64, 0.38, 0.76), top, body)
        if hood:
            box((0, 0.17, 0.74), (0.5, 0.14, 0.16), top, body, rot=(R(-15), 0, 0))
            box((0, -0.2, 0.22), (0.36, 0.03, 0.16), _shade(top), body)            # pocket
            for sx in (-0.07, 0.07):
                box((sx, -0.2, 0.6), (0.018, 0.02, 0.18), "#F2F2F2", body)       # strings
        if cardigan:
            box((0, -0.2, 0.36), (0.12, 0.02, 0.74), "#F3EFE6", body)
            for z in (0.15, 0.35, 0.55):
                gem((0, -0.215, z), 0.022, "#3A2A1E", body)
        # head
        neck = empty((0, 0, 0.78), body, rot=(R(p.get("tilt", 0)), 0, 0))
        box((0, 0, 0.05), (0.16, 0.16, 0.12), sk, neck)
        hc = (0, 0, 0.36)
        gem(hc, 0.33, sk, neck, sub=1, scale=(1.02, 0.94, 1.06))
        for sx in (-1, 1):
            gem((0.33 * sx, 0.0, 0.34), 0.075, sk, neck, sub=1, scale=(0.6, 1, 1))     # ears
        gem((0, -0.31, 0.32), 0.06, _shade(sk, 0.9), neck, sub=1, scale=(0.9, 0.8, 1.1))  # nose
        self._hair(neck, hc, hair, hair_style)
        self._face(neck, hc, FACES[face], sk, beard, hair)
        if glasses:
            for sx in (-0.11, 0.11):
                torus((sx, -0.3, hc[2] + 0.04), 0.07, 0.012, "#1A1A1E", neck, rot=(R(90), 0, 0), major=10, minor=4)
            box((0, -0.31, hc[2] + 0.05), (0.08, 0.012, 0.012), "#1A1A1E", neck)
        if sweat:
            for sx, z in ((0.27, 0.5), (-0.25, 0.44)):
                gem((sx, -0.18, z), 0.035, "#9ED6F5", neck, scale=(0.8, 0.8, 1.3), rough=0.2)
        # arms
        for side, sh, el in ((1, p["sh"][0], p["el"][0]), (-1, p["sh"][1], p["el"][1])):
            s = empty((0.4 * side, 0, 0.66), body, rot=(R(sh[0]), R(-sh[1] * side), R(sh[2] * side)))
            box((0, 0, -0.17), (0.17, 0.19, 0.36), top, s)
            bend, inward = (el, 0) if not isinstance(el, tuple) else el
            e = empty((0, 0, -0.34), s, rot=(R(-bend), R(inward * side), 0))
            box((0, 0, -0.15), (0.155, 0.17, 0.32), top, e)
            gem((0, 0, -0.36), 0.095, sk, e, sub=1)
        self.body = body
        self.hand_r = None

    def _hair(self, neck, hc, hair, style):
        x, y, z = hc
        if style == "bald":
            return
        if style == "messy":
            gem((x, y + 0.03, z + 0.2), 0.3, hair, neck, sub=1, scale=(1.08, 1.0, 0.55))
            rnd = random.Random(3)
            for k in range(7):
                a = k / 7 * 2 * math.pi
                gem((x + math.cos(a) * 0.18, y + math.sin(a) * 0.14 + 0.02, z + 0.3 + rnd.uniform(0, 0.05)), 0.1, hair,
                    neck, sub=1, scale=(1, 1, 0.9))
            gem((x, y - 0.22, z + 0.25), 0.12, hair, neck, sub=1, scale=(1.6, 0.6, 0.6))       # fringe
        elif style == "short":
            gem((x, y + 0.04, z + 0.17), 0.31, hair, neck, sub=1, scale=(1.06, 1.0, 0.55))
        elif style == "ring":                                                            # bald top, sides
            for sx in (-1, 1):
                gem((x + 0.27 * sx, y + 0.05, z + 0.02), 0.13, hair, neck, sub=1, scale=(0.6, 1.2, 0.9))
            gem((x, y + 0.27, z + 0.02), 0.15, hair, neck, sub=1, scale=(1.5, 0.6, 0.9))
        elif style == "bun":
            gem((x, y + 0.04, z + 0.17), 0.32, hair, neck, sub=1, scale=(1.06, 1.0, 0.6))
            gem((x, y + 0.08, z + 0.42), 0.13, hair, neck, sub=1)

    def _face(self, neck, hc, f, sk, beard, hair):
        x, y, z = hc
        fy = y - 0.305
        ez = z + 0.07
        for sx in (-0.115, 0.115):
            if f["eye"] > 1.2:
                cyl((sx, fy, ez), 0.06 * f["eye"], 0.02, "#FFFFFF", neck, verts=8, rot=(R(90), 0, 0))
                cyl((sx, fy - 0.012, ez), 0.032, 0.02, "#141418", neck, verts=8, rot=(R(90), 0, 0))
            else:
                cyl((sx, fy, ez), 0.045, 0.02, "#141418", neck, verts=8, rot=(R(90), 0, 0), scale=(1, 1, max(0.3, f["eye"])))
                cyl((sx + 0.015, fy - 0.012, ez + 0.015), 0.012, 0.01, "#FFFFFF", neck, verts=6, rot=(R(90), 0, 0))
            # brow: inner end toward the middle
            inner, outer = f["brow"]
            side = 1 if sx > 0 else -1
            zi, zo = ez + 0.11 + inner, ez + 0.11 + outer
            ang = math.atan2(zo - zi, 0.11) * side
            box((sx, fy - 0.005, (zi + zo) / 2), (0.13, 0.03, 0.03), "#24180F", neck, rot=(0, ang, 0))
        mz = z - 0.12
        m = f["mouth"]
        dark, tongue, teeth = "#3A1414", "#D9546A", "#FFFFFF"
        if m == "line":
            box((0, fy, mz), (0.13, 0.02, 0.022), dark, neck)
        elif m == "frown":
            for sx, a in ((-0.045, -25), (0.045, 25)):
                box((sx, fy, mz), (0.08, 0.02, 0.022), dark, neck, rot=(0, R(a), 0))
        elif m == "smile" or m == "smirk":
            pts = (-0.06, 0.0, 0.06) if m == "smile" else (0.0, 0.05, 0.1)
            for sx, a in zip(pts, (25, 0, -25) if m == "smile" else (0, -20, -35)):
                box((sx, fy, mz + (0.02 if abs(sx) > 0.03 else 0)), (0.06, 0.02, 0.022), dark, neck, rot=(0, R(a), 0))
        elif m == "o":
            cyl((0, fy, mz - 0.01), 0.045, 0.02, dark, neck, verts=8, rot=(R(90), 0, 0), scale=(1, 1, 1.3))
        elif m == "yell":
            cyl((0, fy, mz - 0.01), 0.07, 0.02, dark, neck, verts=8, rot=(R(90), 0, 0), scale=(1.3, 1, 0.8))
            box((0, fy - 0.006, mz + 0.03), (0.13, 0.01, 0.025), teeth, neck)
        elif m == "scream":
            cyl((0, fy, mz - 0.04), 0.085, 0.02, dark, neck, verts=8, rot=(R(90), 0, 0), scale=(1, 1, 1.5))
            cyl((0, fy - 0.006, mz - 0.1), 0.05, 0.01, tongue, neck, verts=8, rot=(R(90), 0, 0), scale=(1, 1, 0.6))
            box((0, fy - 0.007, mz + 0.06), (0.11, 0.01, 0.025), teeth, neck)
        elif m == "grit":
            box((0, fy, mz), (0.16, 0.02, 0.06), teeth, neck)
            box((0, fy - 0.004, mz), (0.16, 0.012, 0.008), "#9A9A9A", neck)
        if beard == "mustache":
            box((0, fy - 0.01, mz + 0.06), (0.17, 0.03, 0.04), hair, neck)
        elif beard == "stubble":
            gem((0, y - 0.18, z - 0.14), 0.24, _shade(sk, 0.82), neck, sub=1, scale=(1.1, 0.6, 0.55))


def _shade(c, k=0.82):
    h = c.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02X%02X%02X" % (int(r * k), int(g * k), int(b * k))


# ------------------------------------------------------------------ props
def phone(loc, rot=(0, 0, 0), pct=1, scale=1.0, lie=False, glow=6.0):
    """Phone with a battery readout. pct < 20 shows red, 100 shows green."""
    root = empty(loc, rot=(R(rot[0]), R(rot[1]), R(rot[2])))
    root.scale = (scale,) * 3
    if lie:
        root.rotation_euler = (R(rot[0] - 90), R(rot[1]), R(rot[2]))
    box((0, 0, 0), (0.42, 0.05, 0.82), "#16161B", root, rough=0.3)
    col = "#FF3B2F" if pct < 20 else "#3BE36B"
    box((0, -0.027, 0), (0.37, 0.005, 0.74), "#0B0F1A", root, emit=0.0)
    box((0, -0.032, 0.06), (0.2, 0.004, 0.1), col, root, emit=glow * 0.6)               # battery body outline
    box((0, -0.035, 0.06), (0.17, 0.004, 0.07), "#0B0F1A", root)
    w = 0.17 * max(0.04, pct / 100)
    box((-0.085 + w / 2, -0.038, 0.06), (w, 0.004, 0.07), col, root, emit=glow)
    box((0.11, -0.032, 0.06), (0.02, 0.004, 0.04), col, root, emit=glow * 0.6)
    text(f"{pct}%", (0, -0.04, -0.12), 0.12, col, root, emit=glow, extrude=0.003)
    return root


def outlet(loc, parent=None, rot_z=0):
    r = empty(loc, parent, rot=(0, 0, R(rot_z)))
    box((0, 0, 0), (0.16, 0.03, 0.24), "#F4F1EA", r)
    for z in (0.05, -0.05):
        for sx in (-0.025, 0.025):
            box((sx, -0.02, z), (0.01, 0.01, 0.03), "#222", r)
    return r


def plug(loc, rot=(0, 0, 0), color="#F4F1EA", scale=1.0):
    r = empty(loc, rot=(R(rot[0]), R(rot[1]), R(rot[2])))
    r.scale = (scale,) * 3
    box((0, 0, 0), (0.1, 0.12, 0.08), color, r)
    for sx in (-0.025, 0.025):
        box((sx, -0.09, 0), (0.012, 0.07, 0.03), "#C9C9CF", r, rough=0.3)
    return r


def coil(loc, R_=0.35, color="#FF7A1A", turns=4, rot=(0, 0, 0)):
    for k in range(turns):
        torus((loc[0], loc[1], loc[2] + k * 0.06), R_ - k * 0.01, 0.035, color, rot=rot)


def bed(loc, rot_z=0, blanket="#4C6FB8", length=2.1, width=1.4):
    r = empty(loc, rot=(0, 0, R(rot_z)))
    box((0, 0, 0.2), (width, length, 0.3), "#7A5236", r)
    box((0, 0, 0.45), (width - 0.1, length - 0.1, 0.22), "#F2EFE8", r)
    box((0, -0.15, 0.58), (width - 0.06, length - 0.5, 0.08), blanket, r)
    box((0, length / 2 - 0.25, 0.62), (width - 0.4, 0.32, 0.14), "#FFFFFF", r)
    box((0, length / 2, 0.55), (width, 0.1, 0.9), "#6A4630", r)
    return r


def tree(loc, s=1.0, leaf="#3E9A4A"):
    cyl((loc[0], loc[1], loc[2] + 0.4 * s), 0.08 * s, 0.8 * s, "#6B4A2E", verts=6)
    gem((loc[0], loc[1], loc[2] + 1.1 * s), 0.5 * s, leaf, sub=1, scale=(1, 1, 1.2))


def house(loc, w=3.0, d=3.0, h=2.4, wall="#E9D7B8", roof="#B5523B", rot_z=0, door="#7A4A2E", lit=False, open_door=False):
    r = empty(loc, rot=(0, 0, R(rot_z)))
    box((0, 0, h / 2), (w, d, h), wall, r)
    pitch = R(32)
    half = w / 2 + 0.25
    run = half / math.cos(pitch)
    for sx in (-1, 1):                                    # gable roof: two tilted slabs meeting at the ridge
        box((sx * half / 2, 0, h + math.tan(pitch) * half / 2), (run, d + 0.3, 0.14), roof, r, rot=(0, sx * pitch, 0))
    box((0, -d / 2 - 0.01, 0.6), (0.6, 0.04, 1.2), "#141414" if open_door else door, r)
    for sx in (-w / 3, w / 3):
        box((sx, -d / 2 - 0.01, h * 0.6), (0.55, 0.04, 0.55), "#FFE6A0" if lit else "#8FC6E8", r, emit=3.0 if lit else 0)
    return r


# ------------------------------------------------------------------ sets
def set_bedroom(night=True, outlet_x=1.35, bed_at=(-1.4, 0.0), bed_rot=0):
    """Bedroom corner: back wall at y=1.2, floor at z=0. Bed on the left, outlet low on the back wall."""
    world("#2A3566" if night else "#C9DDF0", 1.0)
    box((0, -2, -0.05), (14, 20, 0.1), "#9A7050")                                      # floor
    for k in range(-8, 9):
        box((k * 0.45, -2, 0.002), (0.02, 20, 0.004), "#6E4F37")
    box((0, 1.25, 2.5), (12, 0.1, 5.2), "#6274B0" if night else "#A9C1D9")              # back wall
    box((-2.6, 3, 2.5), (0.1, 10, 5.2), "#5868A3" if night else "#9DB6CF")             # left wall
    box((0, 1.19, 0.06), (12, 0.04, 0.12), "#E8E3D8")                                    # skirting
    box((0.3, 1.19, 2.0), (1.1, 0.04, 0.9), "#1A2550" if night else "#CFE8FA", emit=0.3 if night else 0)
    gem((0.55, 1.15, 2.25), 0.13, "#F6F2D0", emit=4.0 if night else 0)                 # moon in the window
    box((0.3, 1.17, 2.0), (1.15, 0.03, 0.04), "#E8E3D8")
    box((0.3, 1.17, 2.0), (0.04, 0.03, 0.95), "#E8E3D8")
    bed((bed_at[0], bed_at[1], 0), rot_z=bed_rot)
    box((-0.2, 0.95, 0.3), (0.45, 0.45, 0.6), "#8A5A3A")                                 # nightstand
    cyl((-0.2, 0.95, 0.75), 0.09, 0.3, "#E7D6B0", verts=6)
    cone((-0.2, 0.95, 0.98), 0.2, 0.12, 0.2, "#F5E2B5", verts=6)
    outlet((outlet_x, 1.19, 0.35))
    box((0.5, -0.5, 0.01), (1.6, 1.1, 0.02), "#B5523B")                                    # rug
    if night:
        lamp((-0.2, 0.7, 1.1), 120, "#FFCC88", 0.2)
        sun((60, 0, -30), 1.2, "#AFC2FF", 10)
    else:
        sun((55, 0, 25), 3.0)


def set_living(name_color="#C9A27E"):
    world("#F3D9B5", 0.8)
    box((0, 3, -0.05), (12, 10, 0.1), "#9C7A56")
    box((0, 1.6, 1.6), (12, 0.1, 3.4), "#D9B98F")
    box((0, 1.54, 0.4), (12, 0.04, 0.8), "#B99467")
    box((1.6, 1.5, 1.9), (0.9, 0.04, 0.7), "#7FA7C9")                                     # picture
    box((-1.6, 1.3, 0.35), (1.3, 0.4, 0.7), "#6B4A30")                                    # tv stand
    box((-1.6, 1.3, 1.05), (1.2, 0.08, 0.72), "#121216")
    box((-1.6, 1.25, 1.05), (1.1, 0.02, 0.62), "#6FB6FF", emit=2.0)
    # armchair
    box((0.6, 0.3, 0.3), (1.1, 1.0, 0.55), "#3F7D6B")
    box((0.6, 0.75, 0.95), (1.1, 0.25, 1.0), "#3F7D6B")
    for sx in (0.12, 1.08):
        box((sx, 0.3, 0.7), (0.22, 1.0, 0.35), "#376D5E")
    cyl((2.2, 0.8, 0.7), 0.05, 1.4, "#3A3A3A", verts=6)
    cone((2.2, 0.8, 1.55), 0.3, 0.18, 0.35, "#F7E3B6", verts=6)
    lamp((2.2, 0.6, 1.5), 80, "#FFD08A")
    sun((55, 0, 20), 2.6)


def set_outside(day=True):
    world("#9FD0F5" if day else "#101833", 1.0 if day else 0.5)
    box((0, 10, -0.05), (60, 60, 0.1), "#6DBB5A")
    sun((55, 0, 35), 3.2 if day else 0.6)


def set_street():
    set_outside()
    box((0, 10, 0.0), (4.0, 60, 0.04), "#4A4A52")
    for y in range(-6, 40, 3):
        box((0, y, 0.03), (0.12, 1.2, 0.01), "#F5D547")
    for sx in (-1, 1):
        box((2.6 * sx, 10, 0.06), (1.2, 60, 0.12), "#C9C4BA")
    cols = ["#E9D7B8", "#BFD8E8", "#F2C6C2", "#D8E8C2", "#F0E0A8"]
    roofs = ["#B5523B", "#3E5A8A", "#6B4A30", "#8A3B5A", "#4A7A4A"]
    for i, y in enumerate(range(2, 40, 6)):
        for sx in (-1, 1):
            house((6.0 * sx, y, 0), 3.4, 3.4, 2.4, cols[(i + (sx > 0)) % 5], roofs[(i * 2 + (sx > 0)) % 5], rot_z=90 * sx)
            tree((3.6 * sx, y + 3, 0), 0.9)


def set_country():
    world("#9FD0F5", 1.0)
    rnd = random.Random(5)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=40, size=220, location=(0, 60, 0))
    g = bpy.context.object
    for v in g.data.vertices:
        x, y = v.co.x, v.co.y
        v.co.z = 4 * math.sin(x * 0.05) * math.cos(y * 0.04) + rnd.uniform(-0.6, 0.6)
    _finish(g, "#6DBB5A")
    for _ in range(14):
        x, y = rnd.uniform(-90, 90), rnd.uniform(60, 160)
        cone((x, y, 6), 18, 0, 26, rnd.choice(["#8C8E96", "#7A7C86", "#9A9CA4"]), verts=5)
        cone((x, y, 17.5), 4.2, 0, 5, "#F4F4F8", verts=5)
    for _ in range(120):
        tree((rnd.uniform(-90, 90), rnd.uniform(-20, 140), 1.0), rnd.uniform(2.5, 4), rnd.choice(["#3E9A4A", "#4FAE5A", "#2F7F3E"]))
    sun((50, 0, 30), 3.2)


def set_space(stars=300):
    world("#04050C", 0.4)
    rnd = random.Random(9)
    for _ in range(stars):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(0.3, 1), rnd.uniform(-1, 1))).normalized() * rnd.uniform(60, 90)
        gem(tuple(d), rnd.uniform(0.08, 0.2), "#FFFFFF", sub=1, emit=6.0)


def earth(loc, r=3.0, lights=None, dark=False):
    """Faceted earth: water/land per face; lights='on' adds glowing city dots on land; dark dims everything."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=r, location=loc)
    o = bpy.context.object
    water, land = ("#123566", "#2E5A2E") if dark else ("#2B6FD6", "#4FB85A")
    o.data.materials.append(mat(water))
    o.data.materials.append(mat(land))
    rnd = random.Random(2)
    land_faces = []
    for p in o.data.polygons:
        c = p.center
        n = math.sin(c.x * 1.3 + 1) + math.sin(c.y * 1.1 + 2) + math.sin(c.z * 1.7) + rnd.uniform(-0.4, 0.4)
        if n > 0.55:
            p.material_index = 1
            land_faces.append(c)
        p.use_smooth = False
    if lights == "on":
        for c in land_faces[::3]:
            gem(tuple(Vector(loc) + c * 1.01), 0.05 * r / 3, "#FFE08A", sub=1, emit=12.0)
    return o


def sun_star(loc, r=6.0):
    gem(loc, r, "#FFB52E", sub=2, emit=6.0)
    gem(loc, r * 1.15, "#FF7A1A", sub=1, emit=2.0, scale=(1, 1, 1))
    bpy.ops.object.light_add(type="POINT", location=(loc[0], loc[1] - r * 1.6, loc[2]))
    p = bpy.context.object
    p.data.energy = 60000
    p.data.color = hexc("#FFC060")
