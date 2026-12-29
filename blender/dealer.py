"""Aesthetic car showroom + procedural cars (all original geometry), for the dealership-salesman channel.

Coordinates: metres, Z up. Showroom floor at z=0. Glass wall at the back (+Y) looks out on a sunset with palms.
Cars are lofted from smooth cross-sections, so every model is our own design (no real brands).
"""
import math
import random

import bmesh
import bpy
import mathutils

V = mathutils.Vector
_MATS = {}


# ------------------------------------------------------------------ scene + render
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MATS.clear()


def render_setup(res=(720, 1280), samples=64, look="AgX - Punchy"):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 8
    sc.cycles.glossy_bounces = 4
    sc.cycles.transmission_bounces = 6
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = look
    except TypeError:
        pass
    sc.render.film_transparent = False


def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def look_at(o, target):
    o.rotation_euler = (V(target) - o.location).to_track_quat("-Z", "Y").to_euler()


def camera(loc, target, lens=35, dof=None, fstop=2.8):
    cam = bpy.data.cameras.new("cam")
    cam.lens = lens
    cam.clip_end = 2000
    o = link(bpy.data.objects.new("cam", cam))
    o.location = loc
    look_at(o, target)
    if dof:
        cam.dof.use_dof = True
        cam.dof.focus_distance = (V(dof) - V(loc)).length
        cam.dof.aperture_fstop = fstop
    bpy.context.scene.camera = o
    return o


def area(loc, target, power, size, color=(1, 1, 1), size_y=None, visible=False):
    l = bpy.data.lights.new("area", "AREA")
    l.energy, l.color = power, color
    if size_y:
        l.shape, l.size, l.size_y = "RECTANGLE", size, size_y
    else:
        l.size = size
    o = link(bpy.data.objects.new("area", l))
    o.location = loc
    look_at(o, target)
    o.visible_camera = visible
    o.visible_glossy = visible
    return o


# ------------------------------------------------------------------ materials
def hexc(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb)


def mat(key, color="#888", rough=0.5, metal=0.0, coat=0.0, coat_rough=0.03, emit=0.0, emit_color=None,
        transmission=0.0, ior=1.45, alpha=1.0, flakes=False):
    k = (key, color, rough, metal, coat, emit, transmission, alpha)
    if k in _MATS:
        return _MATS[k]
    m = bpy.data.materials.new(key)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    c = hexc(color) if isinstance(color, str) else color
    b.inputs["Base Color"].default_value = (*c, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = coat_rough
    b.inputs["Transmission Weight"].default_value = transmission
    b.inputs["IOR"].default_value = ior
    b.inputs["Alpha"].default_value = alpha
    if emit:
        ec = emit_color or color
        ec = hexc(ec) if isinstance(ec, str) else ec
        b.inputs["Emission Color"].default_value = (*ec, 1)
        b.inputs["Emission Strength"].default_value = emit
    if flakes:   # metallic flake sparkle in car paint
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = 900
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.05
        nt.links.new(tex.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    _MATS[k] = m
    return m


def paint(color, metal=0.55):
    return mat("paint", color, rough=0.32, metal=metal, coat=1.0, coat_rough=0.02, flakes=True)


CHROME = lambda: mat("chrome", "#ECEDF0", rough=0.06, metal=1.0)
RUBBER = lambda: mat("rubber", "#161616", rough=0.75)
GLASS_DARK = lambda: mat("glass_dark", "#0B0F16", rough=0.02, metal=0.0, coat=1.0)
BLACK_TRIM = lambda: mat("trim", "#0C0C0E", rough=0.35, metal=0.3)


def obj_from_bmesh(name, bm, material=None, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = link(bpy.data.objects.new(name, me))
    if material:
        o.data.materials.append(material)
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    return o


def box(loc, size, material, rot=(0, 0, 0), bevel=0.0, name="box"):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = V((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    o = obj_from_bmesh(name, bm, material, smooth=False)
    o.location, o.rotation_euler = loc, rot
    if bevel:
        m = o.modifiers.new("bev", "BEVEL")
        m.width, m.segments = bevel, 3
        m.limit_method = "ANGLE"
        for p in o.data.polygons:
            p.use_smooth = True
    return o


def cyl(loc, r, depth, material, rot=(0, 0, 0), verts=48, name="cyl", bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=depth)
    o = obj_from_bmesh(name, bm, material, smooth=True)
    o.location, o.rotation_euler = loc, rot
    if bevel:
        m = o.modifiers.new("bev", "BEVEL")
        m.width, m.segments = bevel, 3
        m.limit_method = "ANGLE"
    return o


def auto_smooth(o, angle=35):
    try:
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.shade_auto_smooth(angle=math.radians(angle))
        o.select_set(False)
    except Exception:
        pass


# ------------------------------------------------------------------ showroom
def showroom(sun_elev=3.0, sun_rot=200.0, floor="#26242A", wall="#CFC6BC", neon_text="PALM MOTORS",
             neon_color="#FF4FA3", strips=True, palms=True, glass_wall=True, accent="#FFB37A"):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("sky")
    sc.world = w
    nt = w.node_tree
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(sun_elev)
    sky.sun_rotation = math.radians(sun_rot)
    sky.sun_intensity = 0.6
    nt.links.new(sky.outputs[0], nt.nodes["Background"].inputs[0])
    nt.nodes["Background"].inputs[1].default_value = 0.6
    # sun disc light for crisp warm shafts through the glass
    sl = bpy.data.lights.new("sun", "SUN")
    sl.energy, sl.color, sl.angle = 3.0, (1.0, 0.62, 0.38), math.radians(1.5)
    so = link(bpy.data.objects.new("sun", sl))
    so.rotation_euler = (math.radians(90 - sun_elev), 0, math.radians(sun_rot - 90))

    D, W, H = 30.0, 40.0, 7.0           # depth (y), width (x), height
    fl = mat("floor", floor, rough=0.09, coat=0.6, coat_rough=0.02)
    box((0, 0, -0.05), (W, D * 2, 0.1), fl, name="floor")
    wl = mat("wall", wall, rough=0.6)
    box((0, -D, H / 2), (W, 0.2, H), wl, name="wall_front")
    box((-W / 2, 0, H / 2), (0.2, D * 2, H), wl, name="wall_l")
    box((W / 2, 0, H / 2), (0.2, D * 2, H), wl, name="wall_r")
    box((0, 0, H + 0.1), (W, D * 2, 0.2), mat("ceiling", "#FBF8F4", rough=0.7), name="ceiling")
    yb = 9.0                            # back wall line (glass)
    if glass_wall:
        frame = mat("mullion", "#1B1B1E", rough=0.3, metal=0.6)
        box((0, yb, 0.15), (W, 0.4, 0.3), frame)
        box((0, yb, H - 0.15), (W, 0.4, 0.3), frame)
        for x in range(-20, 21, 4):
            box((x, yb, H / 2), (0.12, 0.25, H), frame)
        g = mat("window", "#FFFFFF", rough=0.0, transmission=1.0, ior=1.05)
        box((0, yb, H / 2), (W, 0.02, H), g, name="glass")
        # outside: lot, street, palms, hills
        box((0, yb + 60, -0.06), (300, 120, 0.1), mat("asphalt", "#3B3A3F", rough=0.8))
        if palms:
            rnd = random.Random(4)
            for i, x in enumerate(range(-30, 31, 7)):
                palm((x + rnd.uniform(-1.5, 1.5), yb + 8 + rnd.uniform(0, 6), 0),
                     h=rnd.uniform(5.0, 6.8), lean=rnd.uniform(-8, 8), seed=i)
        for k in range(5):
            x = -120 + k * 60
            hill = bpy.data.meshes.new("hill")
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=1)
            for v in bm.verts:
                v.co = V((v.co.x * 55, v.co.y * 20, max(v.co.z, 0) * 18))
            obj_from_bmesh("hill", bm, mat("hill", "#6F5A7A", rough=0.9)).location = (x, 260, -2)
    else:
        box((0, yb, H / 2), (W, 0.2, H), wl, name="wall_back")
    if strips:  # linear LED strips (reflect beautifully in paint and floor)
        led = mat("led", "#FFFFFF", emit=14.0, emit_color="#FFF6EC")
        for y in range(-12, 9, 3):
            o = box((0, y, H - 0.05), (16, 0.08, 0.04), led, name="led")
            o.visible_shadow = False
    # neon sign on the left wall
    if neon_text:
        t = text(neon_text, (-W / 2 + 0.15, 0, 4.6), size=1.2, material=mat("neon", neon_color, emit=25.0),
                 rot=(math.radians(90), 0, math.radians(-90)), extrude=0.04)
        t.visible_shadow = False
        nl = bpy.data.lights.new("neon_glow", "AREA")
        nl.energy, nl.color, nl.shape, nl.size, nl.size_y = 400, hexc(neon_color), "RECTANGLE", 9, 1.5
        no = link(bpy.data.objects.new("neon_glow", nl))
        no.location = (-W / 2 + 0.6, 0, 4.6)
        look_at(no, (0, 0, 3))
    # warm accent bounce near the glass
    area((0, yb - 1, 3.5), (0, 0, 1), 900, 12, hexc(accent), size_y=3)
    # soft key from the ceiling over the turntable
    area((0, 0, H - 0.3), (0, 0, 0), 1400, 7, (1, 0.97, 0.93))
    return yb


def turntable(loc=(0, 0, 0), r=3.2):
    t = cyl((loc[0], loc[1], 0.06), r, 0.12, mat("turntable", "#D9D4CF", rough=0.15, coat=0.8), bevel=0.03,
            verts=96)
    ring = mat("ring_led", "#FFFFFF", emit=6.0, emit_color="#FFE3C9")
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=False, segments=128, radius=r + 0.01)
    o = obj_from_bmesh("ring", bm, ring, smooth=False)
    o.location = (loc[0], loc[1], 0.004)
    o.modifiers.new("sk", "SKIN")
    o.data.skin_vertices[0].data.foreach_set("radius", [0.015, 0.015] * len(o.data.vertices))
    return t


def text(s, loc, size=1.0, material=None, rot=(0, 0, 0), extrude=0.02, align="CENTER", font=None):
    cu = bpy.data.curves.new("txt", "FONT")
    cu.body = s
    cu.size = size
    cu.extrude = extrude
    cu.align_x = align
    cu.align_y = "CENTER"
    if font:
        cu.font = bpy.data.fonts.load(font, check_existing=True)
    o = link(bpy.data.objects.new("txt", cu))
    o.location, o.rotation_euler = loc, rot
    if material:
        o.data.materials.append(material)
    return o


def palm(loc, h=11.0, lean=0.0, seed=0):
    rnd = random.Random(seed)
    trunk_m = mat("palm_trunk", "#3A2A22", rough=0.9)
    leaf_m = mat("palm_leaf", "#1E2A1C", rough=0.8)
    pts = []
    for i in range(12):
        t = i / 11
        pts.append(V((loc[0] + math.sin(math.radians(lean)) * h * t ** 1.6, loc[1], loc[2] + h * t)))
    cu = bpy.data.curves.new("trunk", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.22
    cu.bevel_resolution = 2
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts):
        p.co = (*c, 1)
    sp.points[-1].radius = 0.6
    o = link(bpy.data.objects.new("trunk", cu))
    o.data.materials.append(trunk_m)
    top = pts[-1]
    for k in range(9):
        a = k / 9 * 2 * math.pi + rnd.uniform(-0.2, 0.2)
        L = rnd.uniform(2.2, 3.2)
        frond = []
        for j in range(8):
            t = j / 7
            frond.append(V((top.x + math.cos(a) * L * t, top.y + math.sin(a) * L * t,
                            top.z + 0.5 * t - 1.6 * t * t)))
        cu = bpy.data.curves.new("frond", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.3
        cu.bevel_resolution = 0
        cu.extrude = 0.0
        sp = cu.splines.new("POLY")
        sp.points.add(len(frond) - 1)
        for i, (p, c) in enumerate(zip(sp.points, frond)):
            p.co = (*c, 1)
            p.radius = 0.15 + 0.85 * math.sin(math.pi * min(0.95, i / 7 + 0.05))
        fo = link(bpy.data.objects.new("frond", cu))
        fo.data.materials.append(leaf_m)
        fo.scale = (1, 1, 1)


# ------------------------------------------------------------------ cars
def _sect(n, pw=4.0):
    """Superellipse unit cross-section points (y, z) around, starting at bottom."""
    out = []
    for i in range(n):
        a = -math.pi / 2 + 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        out.append((math.copysign(abs(c) ** (2 / pw), c), math.copysign(abs(s) ** (2 / pw), s)))
    return out


def loft(name, L, x0, stations, fn, material, n=40, pw=4.0, close_ends=True, tumble=0.0):
    """Loft a smooth tube along X. fn(u) -> (z_bottom, z_top, half_width, y_offset)."""
    bm = bmesh.new()
    rings = []
    sect = _sect(n, pw)
    for i in range(stations):
        u = i / (stations - 1)
        zb, zt, hw, yo = fn(u)
        zc, hz = (zb + zt) / 2, max(1e-4, (zt - zb) / 2)
        ring = [bm.verts.new((x0 + u * L, yo + y * max(hw, 1e-4) * (1 - tumble * max(0.0, z) ** 1.5),
                              zc + z * hz)) for y, z in sect]
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for j in range(n):
            bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
    if close_ends:
        for ring, rev in ((rings[0], True), (rings[-1], False)):
            bm.faces.new(ring[::-1] if rev else ring)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = obj_from_bmesh(name, bm, material)
    return o


def _smooth_step(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def _curve(pts, u):
    """Smooth interpolation through (u, v) control points (monotone u)."""
    if u <= pts[0][0]:
        return pts[0][1]
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        if u <= u1:
            t = (u - u0) / (u1 - u0)
            t = t * t * (3 - 2 * t)
            return v0 + (v1 - v0) * t
    return pts[-1][1]


# side profiles, u = 0 at the tail, 1 at the nose. heights in metres for a 4.6 m car (scaled by length for limo)
STYLES = {
    "super": dict(top=[(0, 0.6), (0.04, 0.84), (0.16, 0.95), (0.3, 0.96), (0.62, 0.86), (0.8, 0.8), (0.93, 0.68),
                       (1.0, 0.46)],
                  bot=[(0, 0.32), (0.05, 0.15), (0.95, 0.14), (1.0, 0.27)],
                  cab=(0.3, 0.7), roof=1.2, cab_shape=[(0, 0), (0.18, 0.9), (0.5, 1.0), (0.75, 0.9), (1, 0)],
                  wheel_u=(0.18, 0.79), tumble=0.22),
    "muscle": dict(top=[(0, 0.82), (0.03, 0.98), (0.2, 1.02), (0.35, 1.0), (0.62, 0.98), (0.9, 0.95), (1.0, 0.7)],
                   bot=[(0, 0.36), (0.05, 0.18), (0.95, 0.17), (1.0, 0.33)],
                   cab=(0.24, 0.6), roof=1.36, cab_shape=[(0, 0), (0.3, 1.0), (0.7, 1.0), (0.9, 0.7), (1, 0)],
                   wheel_u=(0.17, 0.8), tumble=0.18),
    "suv": dict(top=[(0, 1.05), (0.03, 1.2), (0.3, 1.22), (0.75, 1.15), (0.9, 1.08), (1.0, 0.85)],
                bot=[(0, 0.5), (0.05, 0.32), (0.95, 0.32), (1.0, 0.5)],
                cab=(0.06, 0.74), roof=1.9, cab_shape=[(0, 0), (0.06, 0.95), (0.75, 1.0), (0.9, 0.75), (1, 0)],
                wheel_u=(0.17, 0.81), tumble=0.12),
}
STYLES["limo"] = dict(STYLES["muscle"], cab=(0.12, 0.72), cab_shape=[(0, 0), (0.08, 1.0), (0.9, 1.0), (0.97, 0.6),
                                                                      (1, 0)])


class Car:
    """Procedural car. Front points to +X. Origin at ground centre.

    style: super / muscle / suv / limo. wheels: 4, 6, 8 ... extras: keys of EXTRAS.
    """

    def __init__(self, loc=(0, 0, 0), rot_z=0.0, color="#FF5C8A", length=4.6, width=2.0, style="super",
                 wheels=4, wheel_r=0.35, rim="chrome", extras=(), scale=1.0, glow=None, height=1.0):
        st = STYLES[style]
        self.objs = []
        L, W = length, width
        p = paint(color)
        x0 = -L / 2
        k = wheels // 2
        wu = st["wheel_u"]
        wheel_us = [wu[0] + (wu[1] - wu[0]) * i / (k - 1) for i in range(k)] if k > 2 else list(wu)
        # in long cars keep the axle positions in metres sensible
        wheel_us = [u if L <= 5.2 else (u * 4.6 + (L - 4.6) * (i / max(1, k - 1))) / L
                    for i, u in enumerate(wheel_us)] if k == 2 else wheel_us
        self.wheel_x = [x0 + u * L for u in wheel_us]

        def flare(u):
            return max(0.0, *[math.exp(-((u - w) * L / 0.55) ** 2) for w in wheel_us])

        def body(u):
            zt = _curve(st["top"], u) * height
            zb = _curve(st["bot"], u)
            end = min(_smooth_step(0, 0.07, u), _smooth_step(0, 0.05, 1 - u))
            hw = W / 2 * (0.86 + 0.1 * end + 0.05 * flare(u))
            return zb, zt, hw, 0.0

        b = loft("car_body", L, x0, 120, body, p, n=56, pw=5.0, tumble=st["tumble"])
        self.objs.append(b)
        for x in self.wheel_x:
            for side in (-1, 1):
                c = cyl((x, side * W / 2, wheel_r + 0.02), wheel_r + 0.07, 1.0, None, rot=(math.radians(90), 0, 0),
                        verts=64, name="arch_cut")
                mod = b.modifiers.new("arch", "BOOLEAN")
                mod.object, mod.operation, mod.solver = c, "DIFFERENCE", "EXACT"
                c.hide_render = c.hide_viewport = True
        # inner arch liners so you don't see into the body
        for x in self.wheel_x:
            for side in (-1, 1):
                liner = cyl((x, side * (W / 2 - 0.2), wheel_r + 0.02), wheel_r + 0.065, 0.36, BLACK_TRIM(),
                            rot=(math.radians(90), 0, 0), verts=64, name="liner")
                self.objs.append(liner)
        c0, c1 = st["cab"]

        def cabin(u):
            uu = c0 + u * (c1 - c0)
            zb0 = body(uu)[1] - 0.05
            h = _curve(st["cab_shape"], u)
            zt = zb0 + (st["roof"] * height - zb0) * h
            hw = body(uu)[2] * (0.86 - 0.06 * (1 - h))
            return zb0, max(zt, zb0 + 0.005), hw, 0.0

        cb = loft("car_cabin", L * (c1 - c0), x0 + L * c0, 60, cabin, GLASS_DARK(), n=48, pw=4.0, tumble=0.34)
        self.objs.append(cb)
        if style != "super":
            def roofp(u):
                zb0, zt, hw, yo = cabin(0.12 + u * 0.76)
                return zt - 0.03, zt + 0.025, hw * 0.94, 0.0
            self.objs.append(loft("car_roof", L * (c1 - c0) * 0.76, x0 + L * (c0 + (c1 - c0) * 0.12), 40, roofp, p,
                                  n=40, pw=6, tumble=0.3))
        for x in self.wheel_x:
            for side in (-1, 1):
                self.objs += wheel((x, side * (W / 2 - 0.15), wheel_r), wheel_r, side, rim)
        hl = mat("headlight", "#FFFFFF", emit=30.0, emit_color="#E8F1FF")
        tl = mat("taillight", "#FF1A2E", emit=18.0)
        zf = body(0.965)
        for side in (-1, 1):
            self.objs.append(box((x0 + L * 0.955, side * W * 0.3, zf[1] - 0.07), (0.22, W * 0.22, 0.03), hl,
                                 rot=(0, math.radians(-14), 0), name="headlight"))
        zr = body(0.02)
        self.objs.append(box((x0 + L * 0.012, 0, zr[1] - 0.12), (0.04, W * 0.82, 0.04), tl, name="taillight"))
        self.objs.append(box((x0 + L * 0.98, 0, 0.2), (0.12, W * 0.7, 0.05), BLACK_TRIM(), bevel=0.02,
                             name="splitter"))
        for e in extras:
            self.objs += EXTRAS[e](self, L, W, _curve(st["top"], 0.1) * height, st["roof"] * height, x0, p)
        if glow:
            g = mat("underglow", glow, emit=12.0)
            o = box((0, 0, 0.03), (L * 0.8, W * 0.85, 0.01), g, name="underglow")
            o.visible_shadow = False
            self.objs.append(o)
            ul = bpy.data.lights.new("ug", "AREA")
            ul.energy, ul.color, ul.shape, ul.size, ul.size_y = 300, hexc(glow), "RECTANGLE", L, W
            uo = link(bpy.data.objects.new("ug", ul))
            uo.location = (0, 0, 0.08)
            uo.rotation_euler = (math.pi, 0, 0)
            self.objs.append(uo)
        self.root = link(bpy.data.objects.new("car", None))
        for o in self.objs:
            if o.parent is None:
                o.parent = self.root
        for o in bpy.data.objects:
            if o.name.startswith("arch_cut") and o.parent is None:
                o.parent = self.root
        self.root.location = loc
        self.root.rotation_euler[2] = rot_z
        self.root.scale = (scale,) * 3


def wheel(loc, r, side, rim="chrome"):
    out = []
    rot = (math.radians(90), 0, 0)
    out.append(cyl(loc, r, 0.26, RUBBER(), rot=rot, verts=64, bevel=0.06, name="tire"))
    rm = CHROME() if rim == "chrome" else (mat("rim_black", "#111114", rough=0.25, metal=0.9) if rim == "black"
                                          else mat("rim_gold", "#E2B84A", rough=0.12, metal=1.0))
    face_y = loc[1] + side * 0.135
    out.append(cyl((loc[0], face_y, loc[2]), r * 0.74, 0.03, rm, rot=rot, verts=64, name="rim"))
    for k in range(10):     # spokes
        a = k / 10 * 2 * math.pi
        s = box((loc[0] + math.cos(a) * r * 0.36, face_y + side * 0.02, loc[2] + math.sin(a) * r * 0.36),
                (r * 0.7, 0.03, 0.05), rm, rot=(0, -a, 0), name="spoke")
        out.append(s)
    out.append(cyl((loc[0], face_y + side * 0.03, loc[2]), r * 0.14, 0.04, rm, rot=rot, name="hub"))
    out.append(box((loc[0] - r * 0.35, face_y - side * 0.05, loc[2] + r * 0.25), (0.16, 0.05, 0.12),
                   mat("caliper", "#E8B21C", rough=0.3), name="caliper"))
    return out


# extras: absurd add-ons ---------------------------------------------------
def _jet(car, L, W, Hb, roof, x0, p):
    out = []
    for side in (-1, 1):
        y = side * W * 0.28
        z = roof + 0.15
        out.append(cyl((x0 + L * 0.25, y, z), 0.28, 1.6, CHROME(), rot=(0, math.radians(90), 0), verts=48,
                       name="jet"))
        out.append(cyl((x0 + L * 0.25 - 0.82, y, z), 0.22, 0.08, mat("jet_fire", "#FF7A1A", emit=60.0),
                       rot=(0, math.radians(90), 0), verts=48, name="jet_fire"))
    return out


def _spoiler(car, L, W, Hb, roof, x0, p):
    out = [box((x0 + 0.35, 0, Hb + 0.75), (0.55, W * 1.05, 0.05), p, bevel=0.01, name="wing")]
    for side in (-1, 1):
        out.append(box((x0 + 0.38, side * W * 0.3, Hb + 0.4), (0.12, 0.04, 0.7), BLACK_TRIM(), name="strut"))
    return out


def _tower_spoiler(car, L, W, Hb, roof, x0, p):
    out = []
    for i in range(5):
        out.append(box((x0 + 0.35, 0, Hb + 0.6 + i * 0.45), (0.5, W * (1.05 + i * 0.12), 0.05), p, bevel=0.01))
    for side in (-1, 1):
        out.append(box((x0 + 0.38, side * W * 0.3, Hb + 1.2), (0.1, 0.04, 1.9), CHROME(), name="strut"))
    return out


def _hot_tub(car, L, W, Hb, roof, x0, p):
    water = mat("tub_water", "#3FD4E8", rough=0.02, transmission=0.9, ior=1.33)
    return [box((x0 + L * 0.2, 0, Hb + 0.08), (L * 0.28, W * 0.7, 0.12), water, bevel=0.05, name="tub")]


def _chandelier(car, L, W, Hb, roof, x0, p):
    out = [cyl((x0 + L * 0.55, 0, roof + 0.6), 0.02, 1.2, CHROME(), name="chain")]
    gold = mat("gold", "#E8C25A", rough=0.1, metal=1.0)
    crystal = mat("crystal", "#FFFFFF", rough=0.0, transmission=1.0, ior=1.6)
    out.append(cyl((x0 + L * 0.55, 0, roof + 0.05), 0.45, 0.08, gold, name="ring"))
    for k in range(10):
        a = k / 10 * 2 * math.pi
        out.append(cyl((x0 + L * 0.55 + math.cos(a) * 0.42, math.sin(a) * 0.42, roof - 0.15), 0.035, 0.32, crystal,
                       name="drop"))
    return out


EXTRAS = {"jet": _jet, "spoiler": _spoiler, "tower_spoiler": _tower_spoiler, "hot_tub": _hot_tub,
          "chandelier": _chandelier}
