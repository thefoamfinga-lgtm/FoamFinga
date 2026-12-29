"""Blocky, toy-like 3D world for "In this town..." meme videos, built and rendered with Blender (bpy, Cycles on CPU).

Look (from the Huss Huss Huss / In This Town trend): game-engine feel, square-headed characters with dot eyes and a
small mouth, smooth plastic shading, night-time towns with glowing windows, string lights and a single floodlight
over an empty court. All shapes and characters here are original (no game assets, logos or avatars)."""
import math, random
import bpy
from mathutils import Vector

W, H = 432, 768                      # rendered small and upscaled later: the soft, low-res look is part of the style
_MATS = {}


# ------------------------------------------------------------------ scene setup
def reset(samples=8):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MATS.clear()
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 3
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 1
    sc.cycles.transmission_bounces = 0
    sc.cycles.volume_bounces = 0
    sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = "Standard"   # saturated "game" colors rather than filmic
    sc.view_settings.look = "None"
    return sc


def world(color=(0.035, 0.05, 0.12), strength=1.0):
    w = bpy.data.worlds.new("sky")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*color, 1)
    bg.inputs[1].default_value = strength
    bpy.context.scene.world = w


def mat(color, rough=0.45, emit=0.0, name=None):
    key = (tuple(round(c, 3) for c in color), rough, emit)
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(name or f"m{len(_MATS)}")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = emit
    _MATS[key] = m
    return m


def hexc(h):
    h = h.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb)   # to linear


def _finish(o, color, parent, loc, bevel, rough, emit):
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        m = o.modifiers.new("bevel", "BEVEL")
        m.width, m.segments, m.limit_method = bevel, 2, "NONE"
    if color is not None:
        o.data.materials.append(mat(color, rough, emit))
    if parent:
        o.parent = parent
    o.location = loc
    return o


def box(loc, size, color, parent=None, bevel=0.06, rough=0.45, emit=0.0, name="box"):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    o = bpy.context.object
    o.name, o.scale = name, size
    return _finish(o, color, parent, loc, bevel, rough, emit)


def ball(loc, r, color, parent=None, rough=0.45, emit=0.0, seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=seg // 2, location=(0, 0, 0))
    o = bpy.context.object
    bpy.ops.object.shade_smooth()
    return _finish(o, color, parent, loc, 0, rough, emit)


def cyl(loc, r, depth, color, parent=None, rough=0.45, emit=0.0, rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, vertices=verts, location=(0, 0, 0), rotation=rot)
    o = bpy.context.object
    bpy.ops.object.shade_smooth()
    return _finish(o, color, parent, loc, 0, rough, emit)


def empty(loc, parent=None, name="pivot"):
    bpy.ops.object.empty_add(location=(0, 0, 0))
    o = bpy.context.object
    o.name = name
    if parent:
        o.parent = parent
    o.location = loc
    return o


def text(s, loc, size, color, parent=None, extrude=0.02, rot=(math.pi / 2, 0, 0), emit=0.0):
    bpy.ops.object.text_add(location=(0, 0, 0), rotation=rot)
    o = bpy.context.object
    o.data.body = s
    o.data.size = size
    o.data.extrude = extrude
    o.data.align_x, o.data.align_y = "CENTER", "CENTER"
    o.data.materials.append(mat(color, 0.4, emit))
    if parent:
        o.parent = parent
    o.location = loc
    return o


def light(kind, loc, energy, color=(1, 1, 1), rot=(0, 0, 0), size=0.5, spot=None):
    bpy.ops.object.light_add(type=kind, location=loc, rotation=rot)
    L = bpy.context.object
    L.data.energy = energy
    L.data.color = color
    if kind in ("POINT", "SPOT"):
        L.data.shadow_soft_size = size
    if kind == "SPOT" and spot:
        L.data.spot_size = spot
        L.data.spot_blend = 0.4
    if kind == "SUN":
        L.data.angle = 0.1
    return L


def camera(loc, look_at, lens=32, fill=350):
    """Camera plus a soft fill light just above it, like a game engine's flat ambient: faces always read."""
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.object
    cam.data.lens = lens
    aim(cam, look_at)
    bpy.context.scene.camera = cam
    if fill:
        f = light("AREA", (loc[0] + 1.0, loc[1], loc[2] + 1.5), fill, hexc("#FFF1E0"))
        f.data.size = 5
        aim(f, look_at)
    return cam


def aim(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


# ------------------------------------------------------------------ characters
SKIN = hexc("#F2C9A0")


class Guy:
    """Square-headed toy figure (about 5.4 units tall). Pivots: neck, shoulders, hips; mouth for talking."""

    def __init__(self, x=0, y=0, rot=0, shirt="#9DB7D6", pants="#1E1F24", hat="beanie", hat_color="#2B4FA8",
                 shoes="#F4F4F4", logo=None, logo_color="#F2C230", skin=SKIN, hair=None, scale=1.0, prop=None):
        self.root = empty((x, y, 0), name="guy")
        self.root.rotation_euler = (0, 0, rot)
        self.root.scale = (scale,) * 3
        r = self.root
        sh, pa, sk = hexc(shirt), hexc(pants), skin if isinstance(skin, tuple) else hexc(skin)
        self.torso = box((0, 0, 3.0), (2.0, 1.0, 2.0), sh, r)
        if logo:
            text(logo, (0, -0.52, 3.1), 1.0, hexc(logo_color), r, extrude=0.03)
        self.neck = empty((0, 0, 4.0), r, "neck")
        self.head = box((0, 0, 0.68), (1.3, 1.2, 1.25), sk, self.neck, bevel=0.14)
        black = (0.01, 0.01, 0.01)
        self.eyes = [box((dx, -0.61, 0.78), (0.14, 0.05, 0.22), black, self.neck, bevel=0.03) for dx in (-0.25, 0.25)]
        self.mouth = box((0, -0.61, 0.38), (0.34, 0.05, 0.07), black, self.neck, bevel=0.02)
        if hat == "beanie":
            box((0, 0, 1.38), (1.38, 1.28, 0.5), hexc(hat_color), self.neck, bevel=0.12)
        elif hat == "cap":
            box((0, 0, 1.38), (1.36, 1.26, 0.36), hexc(hat_color), self.neck, bevel=0.1)
            box((0, -0.85, 1.25), (1.2, 0.6, 0.08), hexc(hat_color), self.neck, bevel=0.03)
        elif hat == "tophat":
            box((0, 0, 1.32), (1.6, 1.5, 0.1), hexc(hat_color), self.neck, bevel=0.02)
            box((0, 0, 1.8), (1.0, 1.0, 0.95), hexc(hat_color), self.neck, bevel=0.04)
        elif hat == "bun":
            box((0, 0.05, 1.36), (1.36, 1.3, 0.3), hexc(hair or "#C9C9C9"), self.neck, bevel=0.1)
            ball((0, 0.2, 1.72), 0.36, hexc(hair or "#C9C9C9"), self.neck)
        elif hat == "hair":
            box((0, 0.05, 1.36), (1.36, 1.32, 0.32), hexc(hair or "#2A1B12"), self.neck, bevel=0.1)
        self.sh = []
        for s in (-1, 1):
            p = empty((s * 1.5, 0, 3.85), r, "shoulder")
            box((0, 0, -0.65), (0.95, 0.95, 1.4), sh, p)
            box((0, 0, -1.65), (0.9, 0.9, 0.65), sk, p)
            self.sh.append(p)
        self.hips = []
        for s in (-1, 1):
            p = empty((s * 0.5, 0, 2.0), r, "hip")
            box((0, 0, -0.45), (0.98, 0.98, 0.95), pa, p)
            box((0, 0, -1.25), (0.88, 0.88, 0.7), sk, p)
            box((0, -0.12, -1.78), (0.98, 1.2, 0.4), hexc(shoes), p, bevel=0.08)
            self.hips.append(p)
        self.prop = None
        if prop == "dumbbell":
            hand = self.sh[1]
            self.prop = empty((0, -0.1, -1.9), hand, "dumbbell")
            cyl((0, 0, 0), 0.12, 1.4, (0.05, 0.05, 0.05), self.prop, rot=(0, math.pi / 2, 0))
            for dx in (-0.6, 0.6):
                cyl((dx, 0, 0), 0.38, 0.22, (0.08, 0.08, 0.09), self.prop, rot=(0, math.pi / 2, 0))
        elif prop == "bag":
            box((1.15, 0.1, 2.45), (0.4, 1.0, 1.0), hexc("#7A4A22"), r)
        elif prop == "sash":
            box((0, -0.53, 3.0), (0.35, 0.05, 2.6), hexc("#C62828"), r, bevel=0.01).rotation_euler = (0, 0.6, 0)

    def pose(self, t, action="idle", talk=0.0, beat=0.55, phase=0.0, ball=None):
        """Set the figure for time t (seconds). talk: 0..1 mouth opening. beat: seconds per dribble/huss."""
        r, (ls, rs), (lh, rh) = self.root, self.sh, self.hips
        for p in (ls, rs, lh, rh, self.neck):
            p.rotation_euler = (0, 0, 0)
        bob = 0.0
        if action == "idle":
            ls.rotation_euler[0] = 0.05 * math.sin(t * 1.7 + phase)
            rs.rotation_euler[0] = -0.05 * math.sin(t * 1.7 + phase)
            self.neck.rotation_euler[0] = 0.04 * math.sin(t * 1.3 + phase)
        elif action == "dance":
            w = 2 * math.pi * 2.0 * t + phase
            ls.rotation_euler = (-2.6 + 0.6 * math.sin(w), 0, 0)
            rs.rotation_euler = (-2.6 + 0.6 * math.sin(w + math.pi), 0, 0)
            lh.rotation_euler[0] = 0.3 * max(0, math.sin(w))
            rh.rotation_euler[0] = 0.3 * max(0, math.sin(w + math.pi))
            bob = 0.25 * abs(math.sin(w))
            self.neck.rotation_euler[1] = 0.25 * math.sin(w)
            r.rotation_euler[2] = r.get("base_rot", r.rotation_euler[2]) + 0.35 * math.sin(w / 2)
        elif action == "dribble":
            u = ((t + phase) / beat) % 1.0                         # 0 = ball leaves the hand, 0.5 = floor, 1 = back
            rs.rotation_euler[0] = -0.55 - 0.35 * math.cos(2 * math.pi * u)
            ls.rotation_euler[0] = 0.15
            lh.rotation_euler[0], rh.rotation_euler[0] = -0.15, 0.25
            bob = -0.12 * (1 - math.cos(2 * math.pi * u)) / 2
            self.neck.rotation_euler[0] = 0.12
            if ball is not None:
                hand = Vector((1.5, -1.15, 2.05))
                floor = Vector((1.5, -1.25, 0.4))
                k = abs(math.cos(math.pi * u))                     # 1 at the hand, 0 at the floor
                p = floor.lerp(hand, k ** 0.8)
                ball.location = r.matrix_world @ p
        elif action == "curl":
            u = ((t + phase) / beat) % 1.0
            rs.rotation_euler[0] = -1.9 * (0.5 - 0.5 * math.cos(2 * math.pi * u))
            bob = -0.05 * (0.5 - 0.5 * math.cos(2 * math.pi * u))
        elif action == "run":
            w = 2 * math.pi * t / beat + phase
            ls.rotation_euler[0], rs.rotation_euler[0] = 0.9 * math.sin(w), -0.9 * math.sin(w)
            lh.rotation_euler[0], rh.rotation_euler[0] = -0.8 * math.sin(w), 0.8 * math.sin(w)
            bob = 0.15 * abs(math.sin(w))
        r.location[2] = bob
        self.mouth.scale[2] = 1 + 5 * max(0.0, min(1.0, talk))


class Dog:
    def __init__(self, x=0, y=0, rot=0, fur="#C68A4C"):
        self.root = empty((x, y, 0), name="dog")
        self.root.rotation_euler = (0, 0, rot)
        f, black = hexc(fur), (0.01, 0.01, 0.01)
        r = self.root
        self.body = box((0, 0, 1.3), (1.1, 2.2, 1.0), f, r, bevel=0.1)
        self.neck = empty((0, -1.0, 1.7), r)
        box((0, -0.35, 0.35), (1.0, 0.9, 0.9), f, self.neck, bevel=0.12)
        box((0, -0.95, 0.15), (0.6, 0.5, 0.45), f, self.neck, bevel=0.08)
        box((0, -1.22, 0.3), (0.22, 0.08, 0.16), black, self.neck, bevel=0.02)
        for dx in (-0.25, 0.25):
            box((dx, -0.81, 0.55), (0.12, 0.05, 0.16), black, self.neck, bevel=0.02)
            box((dx * 1.6, -0.2, 0.85), (0.25, 0.3, 0.45), hexc("#8B5A2B"), self.neck, bevel=0.05)
        self.legs = []
        for dx, dy in ((-0.35, -0.8), (0.35, -0.8), (-0.35, 0.8), (0.35, 0.8)):
            p = empty((dx, dy, 0.85), r)
            box((0, 0, -0.42), (0.32, 0.32, 0.85), f, p, bevel=0.05)
            self.legs.append(p)
        self.tail = empty((0, 1.1, 1.6), r)
        box((0, 0.25, 0.2), (0.18, 0.6, 0.18), f, self.tail, bevel=0.04)
        bpy.ops.mesh.primitive_cone_add(radius1=0.3, depth=0.8, location=(0, 0, 0))          # party hat
        hat = bpy.context.object
        hat.data.materials.append(mat(hexc("#FF2D95"), 0.4))
        hat.parent = self.neck
        hat.location = (0, -0.35, 1.15)

    def pose(self, t, action="dance", phase=0.0):
        w = 2 * math.pi * 2.0 * t + phase
        if action == "dance":                   # bouncing on all fours, head banging, tail going
            self.root.location[2] = 0.35 * abs(math.sin(w))
            for i, leg in enumerate(self.legs):
                leg.rotation_euler[0] = 0.35 * math.sin(w + (math.pi if i % 2 else 0))
            self.neck.rotation_euler[0] = 0.25 * math.sin(2 * w)
            self.neck.rotation_euler[1] = 0.2 * math.sin(w)
        self.tail.rotation_euler[2] = 0.7 * math.sin(3 * w)


# ------------------------------------------------------------------ places
def house(x, y, rot=0, wall="#C9A27E", roof="#5B3A29", lit=True, glow="#FFC46B", party=None, w=5.0, d=5.0, h=4.0):
    root = empty((x, y, 0), name="house")
    root.rotation_euler = (0, 0, rot)
    box((0, 0, h / 2), (w, d, h), hexc(wall), root, bevel=0.05)
    rf = box((0, 0, h + 0.9), (w * 0.78, d * 0.78, 1.8), hexc(roof), root, bevel=0.05)
    rf.modifiers.new("taper", "SIMPLE_DEFORM").deform_method = "TAPER"
    rf.modifiers["taper"].factor = -0.9
    rf.modifiers["taper"].deform_axis = "Z"
    box((0, -d / 2 - 0.02, 1.1), (1.1, 0.08, 2.2), hexc("#3B2A20"), root, bevel=0.02)
    glowc = hexc(glow)
    for dx in (-w * 0.3, w * 0.3):
        for z in ((1.4, 3.0) if h > 3.5 else (1.6,)):
            box((dx, -d / 2 - 0.02, z), (1.0, 0.08, 0.9), glowc if lit else (0.03, 0.04, 0.06), root,
                bevel=0.01, emit=4.0 if lit else 0, rough=0.2)
    if party:
        for i, c in enumerate(party):
            L = light("POINT", (0, 0, 0), 900, hexc(c), size=0.3)
            L.parent = root
            L.location = ((i - (len(party) - 1) / 2) * 1.6, -d / 2 - 1.2, 2.2)
    return root


def string_lights(a, b, n=14, sag=0.8, colors=("#FF5A5A", "#FFD15A", "#5AFF8A", "#5AB8FF", "#FF5AE6")):
    a, b = Vector(a), Vector(b)
    for i in range(n):
        u = (i + 0.5) / n
        p = a.lerp(b, u)
        p.z -= sag * 4 * u * (1 - u)
        ball(tuple(p), 0.12, hexc(colors[i % len(colors)]), emit=12, seg=10)


def street_lamp(x, y, h=7.5):
    cyl((x, y, h / 2), 0.12, h, (0.05, 0.05, 0.06))
    box((x, y - 0.6, h), (0.5, 1.4, 0.2), (0.05, 0.05, 0.06), bevel=0.02)
    box((x, y - 1.1, h - 0.12), (0.35, 0.35, 0.05), hexc("#FFD89A"), emit=25, bevel=0)
    light("POINT", (x, y - 1.1, h - 0.4), 900, hexc("#FFC47A"), size=0.4)


def moon(loc=(-30, 90, 45), r=6):
    ball(loc, r, hexc("#F4F1E0"), emit=6, seg=32)


def stars(n=140, seed=3):
    rnd = random.Random(seed)
    for _ in range(n):
        ball((rnd.uniform(-160, 160), 150, rnd.uniform(25, 140)), rnd.uniform(0.15, 0.35), (1, 1, 1), emit=30, seg=6)


def ground(color="#15161B", size=300):
    box((0, 0, -0.05), (size, size, 0.1), hexc(color), bevel=0, rough=0.8)


def night_street(seed=1, party_house=None, lamps=True):
    """A row of houses on both sides of a street at night, moon and stars. party_house: index of the house that's
    partying (gets colored lights and string lights)."""
    rnd = random.Random(seed)
    world()
    ground("#121318")
    box((0, 0, 0.0), (9, 300, 0.04), hexc("#202127"), bevel=0, rough=0.9)                 # road
    for sx in (-1, 1):
        box((sx * 6.2, 0, 0.08), (3.4, 300, 0.16), hexc("#6E6E72"), bevel=0, rough=0.85)  # sidewalks
        box((sx * 14, 0, 0.05), (12, 300, 0.1), hexc("#1E3B1E"), bevel=0, rough=0.9)      # lawns
    walls = ["#C9A27E", "#8FA7C2", "#D9C27A", "#B47F7F", "#9CB98A", "#D8D2C4"]
    roofs = ["#5B3A29", "#3C4656", "#6B3E3E", "#41513A"]
    k = 0
    for sx in (-1, 1):
        for i in range(7):
            yy = -10 + i * 9
            party = ["#FF2D95", "#2DE3FF", "#B44CFF"] if k == party_house else None
            house(sx * 15, yy, math.pi / 2 * (1 if sx < 0 else -1), rnd.choice(walls), rnd.choice(roofs), party=party,
                  glow=rnd.choice(["#FFC46B", "#FFB84D", "#FF7AE0", "#7AD7FF"]) if k != party_house else "#FF3DD6")
            k += 1
    if lamps:
        for yy in (-6, 12, 30):
            street_lamp(-4.9, yy)
    moon()
    stars()
    light("SUN", (0, 0, 10), 0.35, hexc("#9DB4FF"), rot=(0.9, 0.2, -0.6))


def court(seed=2):
    """An empty outdoor court under one floodlight."""
    world((0.006, 0.009, 0.025))
    ground("#0E0F12")
    box((0, 0, 0.02), (16, 22, 0.04), hexc("#2F5E8C"), bevel=0, rough=0.7)
    white = hexc("#E8E8E8")
    for x in (-7.9, 7.9):
        box((x, 0, 0.05), (0.12, 22, 0.02), white, bevel=0)
    for y in (-10.9, 10.9, 0):
        box((0, y, 0.05), (16, 0.12, 0.02), white, bevel=0)
    bpy.ops.mesh.primitive_torus_add(major_radius=3.2, minor_radius=0.06, location=(0, 0, 0.05))
    bpy.context.object.data.materials.append(mat(white))
    # hoop at the far end
    cyl((0, 12.5, 3.2), 0.18, 6.4, (0.05, 0.05, 0.06))
    box((0, 11.9, 6.6), (3.6, 0.15, 2.3), (0.92, 0.92, 0.92), bevel=0.03)
    box((0, 11.8, 6.25), (1.2, 0.05, 0.9), (0.9, 0.2, 0.1), bevel=0.0)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.55, minor_radius=0.05, location=(0, 11.2, 5.7))
    bpy.context.object.data.materials.append(mat(hexc("#E2531B"), 0.3))
    # fence
    for x in range(-10, 11, 2):
        cyl((x, 15, 2.5), 0.06, 5, (0.2, 0.2, 0.22))
    box((0, 15, 2.5), (22, 0.02, 5), (0.12, 0.13, 0.15), bevel=0, rough=0.9)
    # floodlight
    cyl((-9, 4, 6), 0.2, 12, (0.07, 0.07, 0.08))
    box((-8.4, 4, 12), (1.6, 0.8, 0.6), (0.07, 0.07, 0.08), bevel=0.02)
    box((-8.4, 3.6, 11.7), (1.3, 0.05, 0.4), hexc("#FFF2CF"), emit=40, bevel=0)
    light("SPOT", (-8.4, 3.5, 11.6), 9000, hexc("#FFF0D0"), rot=(0.55, -0.45, 0), size=0.6, spot=1.2)
    moon((40, 120, 60), 7)
    stars(seed=seed)
    light("SUN", (0, 0, 10), 0.15, hexc("#9DB4FF"), rot=(0.9, 0.2, 0.6))


def party_yard(seed=7, dancers=4, colors=("#FF2D95", "#2DE3FF", "#B44CFF")):
    """One house mid-party: string lights over the lawn, colored lights, neighbors dancing. Returns the dancers."""
    rnd = random.Random(seed)
    world()
    ground("#121318")
    box((0, -9, 0.0), (300, 9, 0.04), hexc("#202127"), bevel=0, rough=0.9)
    box((0, -3.8, 0.08), (300, 2.4, 0.16), hexc("#6E6E72"), bevel=0, rough=0.85)
    box((0, 6, 0.05), (300, 18, 0.1), hexc("#1E3B1E"), bevel=0, rough=0.9)
    house(0, 9, 0, "#D8D2C4", "#3C4656", glow="#FF3DD6", w=8, d=6, h=4.5)
    house(-11, 10, 0, "#8FA7C2", "#5B3A29", glow="#FFC46B")
    house(11, 10, 0, "#C9A27E", "#6B3E3E", glow="#7AD7FF")
    string_lights((-5, 5.8, 4.4), (5, 5.8, 4.4), n=16)
    string_lights((-5, 0.5, 3.6), (-5, 5.8, 4.4), n=8, sag=0.4)
    string_lights((5, 0.5, 3.6), (5, 5.8, 4.4), n=8, sag=0.4)
    for x in (-5, 5):
        cyl((x, 0.5, 1.8), 0.08, 3.6, (0.15, 0.1, 0.08))
    box((3.2, 5.2, 0.8), (1.0, 0.9, 1.6), (0.03, 0.03, 0.03), bevel=0.04)                  # speaker
    box((3.2, 4.73, 1.1), (0.6, 0.02, 0.6), (0.2, 0.2, 0.22), bevel=0.0)
    for i, c in enumerate(colors):
        light("POINT", ((i - 1) * 3.5, 3.5, 3.0), 300, hexc(c), size=0.4)
    shirts = ["#E24A4A", "#4AE2A0", "#E2C84A", "#B04AE2", "#4A8BE2", "#E28A4A"]
    hats = ["hair", "cap", "beanie", "hair", "none", "beanie"]
    out = []
    for i in range(dancers):
        x = (i - (dancers - 1) / 2) * 2.6 + rnd.uniform(-0.4, 0.4)
        g = Guy(x, 2.2 + rnd.uniform(-0.8, 0.8), rot=rnd.uniform(-0.4, 0.4), shirt=shirts[i % 6], hat=hats[i % 6],
                hat_color=rnd.choice(["#222222", "#C62828", "#1565C0", "#F9A825"]), pants=rnd.choice(["#1C2A4A", "#333333", "#4E342E"]),
                hair=rnd.choice(["#2A1B12", "#8D5524", "#E0C068"]))
        g.root["base_rot"] = g.root.rotation_euler[2]
        out.append(g)
    moon((-30, 90, 45))
    stars()
    return out
