"""Episode 1 (test): the charger is two inches too short.

BEATS: narration lines in order. Each beat lists its shots; each shot is a function that builds the scene (sets,
people, props, camera) for one still. 'fx' is the 2D motion added when the video is assembled."""
import math, random
import lowpoly as L

R = math.radians
YOU = dict(skin="fair", top="#F05A28", pants="#4F5260", hair="#2A1D16", hair_style="messy")
NEIGHBOR = dict(skin="light", top="#7A8F5A", pants="#4A4038", hair="#C9C9C9", hair_style="ring", beard="mustache",
                glasses=True, cardigan=True, hood=False)
ORANGE = "#FF7A1A"

TITLE = "two fucking inches"


def you(loc, face="neutral", pose="stand", rot_z=0, **kw):
    return L.Person(loc, rot_z=rot_z, face=face, pose=pose, **{**YOU, **kw})


def in_bed(face="tired", pose="lie", x=-1.4):
    return you((x, -0.95, 0.74), face=face, pose=pose)


def floor_cord_to_bed(plug_at=(0.75, 0.7, 0.05)):
    """Charger lying on the floor: plug end near the outlet, cable up onto the bed."""
    L.plug(plug_at, rot=(0, 0, 0), scale=0.8)
    L.cord([plug_at, (plug_at[0] - 0.4, plug_at[1] - 0.3, 0.03), (-0.5, 0.2, 0.05), (-0.75, 0.1, 0.45), (-1.1, 0.2, 0.62)],
           "#F4F1EA", 0.018)


def plate(loc):
    L.cyl(loc, 0.22, 0.03, "#FFFFFF", verts=10)
    for dx, dy, c in ((-0.07, 0.02, "#C9632F"), (0.06, -0.03, "#4FAE5A"), (0.02, 0.07, "#F2D04A")):
        L.gem((loc[0] + dx, loc[1] + dy, loc[2] + 0.05), 0.06, c)


def coil_pile(center, n=140, radius=3.2, height=3.0, seed=4):
    rnd = random.Random(seed)
    cols = [ORANGE, ORANGE, ORANGE, "#FFB22E", "#F4F1EA", "#3A8FE0"]
    for _ in range(n):
        u = rnd.random()
        rr = radius * math.sqrt(rnd.random()) * (1 - u * 0.7)
        a = rnd.uniform(0, 2 * math.pi)
        L.torus((center[0] + rr * math.cos(a), center[1] + rr * math.sin(a), center[2] + u * height), 0.35, 0.06,
                rnd.choice(cols), rot=(R(rnd.uniform(-35, 35)), R(rnd.uniform(-35, 35)), 0))


# ------------------------------------------------------------------ shots
def s_bed_wide():
    L.set_bedroom(True)
    in_bed("tired")
    L.phone((-1.1, 0.1, 0.95), rot=(70, 0, 0), pct=1, scale=0.3, glow=10)
    L.camera((0.7, -2.0, 1.9), (-1.2, 0.1, 0.75), 28)


def phone_closeup(pct):
    L.world("#1A2040", 0.6)
    L.box((0, 0, 0.3), (4, 4, 0.6), "#4C6FB8")                       # blanket
    for k in range(-4, 5):
        L.box((k * 0.4, 0, 0.605), (0.05, 4, 0.01), "#4466AA")
    L.phone((0, 0, 0.65), pct=pct, scale=0.9, lie=True, glow=9)
    L.lamp((-0.8, -0.6, 1.6), 60, "#FFCC88", 0.4)
    L.camera((0.05, -0.55, 1.6), (0, 0.02, 0.62), 35, fill_energy=25)


def s_phone_1():
    phone_closeup(1)


def s_gap(dist=0.12, low=True):
    L.set_bedroom(True, outlet_x=0.55)
    py = 1.19 - 0.015 - 0.11 - dist                  # plug held in front of the outlet, prongs toward the wall
    L.plug((0.55, py, 0.35), rot=(0, 0, 180), scale=1.0)
    L.cord([(0.55, py - 0.06, 0.35), (0.5, py - 0.25, 0.3), (0.35, py - 0.6, 0.05), (-0.4, -0.2, 0.03)], "#F4F1EA", 0.02)
    mid = (py + 1.17) / 2
    back = 0.55 + dist * 1.6
    L.camera((0.55 + back, mid - 0.3 - dist, 0.5), (0.5, mid, 0.35), 40, fill_energy=120)


def s_gap_far():
    s_gap(dist=0.3)


def s_face(face="furious", set_fn=None, cam_z=1.75, **kw):
    (set_fn or (lambda: L.set_bedroom(True)))()
    you((0.2, 0.3, 0), face=face, pose=kw.pop("pose", "stand"), **kw)
    L.camera((0.2, -1.6, cam_z), (0.2, 0.3, 1.72), 40)


def s_reach():
    L.set_bedroom(True, outlet_x=0.35)
    in_bed("pain", "lie_reach", x=-1.2)
    L.plug((-0.05, 0.55, 0.62), scale=0.8)
    L.camera((0.9, -2.6, 2.1), (-0.6, 0.2, 0.7), 28)


def s_pop():
    s_face("scream", pose="dangle", sweat=True)


def s_push():
    L.set_bedroom(True, bed_at=(-1.6, -0.8))
    you((-0.3, -1.6, 0), face="furious", pose="push", rot_z=-90, sweat=True)
    L.camera((1.2, -4.2, 1.8), (-0.8, -0.3, 0.8), 26)


def s_wrong_way():
    L.set_bedroom(True, bed_at=(-1.2, -3.2), bed_rot=0)
    you((0.4, -3.0, 0), face="neutral", pose="stand", rot_z=0)
    L.cord([(1.35, 1.15, 0.35), (1.3, 0.9, 0.03), (0.8, -0.6, 0.03), (0.6, -1.0, 0.03)], "#F4F1EA", 0.02)
    L.plug((0.6, -1.05, 0.05), scale=0.8)
    L.camera((0.2, -6.5, 6.5), (0.0, -1.0, 0.2), 26)


def s_fine():
    s_face("determined")


def s_buy_one():
    L.set_bedroom(True)
    you((0.2, 0.2, 0), face="happy", pose="hold")
    L.coil((0.2, -0.3, 1.0), 0.3, ORANGE, turns=4, rot=(R(80), 0, 0))
    L.camera((0.3, -2.6, 1.55), (0.2, 0.2, 1.2), 32)


def s_ten_more():
    L.set_bedroom(True)
    you((-0.3, 0.3, 0), face="smug", pose="hips")
    rnd = random.Random(1)
    for k in range(10):
        x, y = 0.6 + (k % 3) * 0.55, -0.4 + (k // 3) * 0.35
        L.coil((x, y, 0.02 + (k // 6) * 0.2), 0.25, ORANGE, turns=3)
    L.camera((0.6, -3.2, 2.0), (0.4, 0.0, 0.8), 30)


def s_every_cord():
    L.set_outside(day=False)
    L.world("#3B4A86", 1.2)
    L.sun((60, 0, 20), 1.6, "#C9D6FF")
    coil_pile((0, 6, 0), n=190, radius=3.4, height=3.0)
    you((0, 6, 2.6), face="smug", pose="carry_up", scale=1.3)
    L.camera((0.8, 0.2, 1.3), (0, 6, 3.0), 22)


def s_front_door():
    L.set_outside(day=False)
    L.world("#3B4A86", 1.2)
    L.sun((60, 0, 25), 1.6, "#C9D6FF")
    L.house((0, 4, 0), 4.0, 3.0, 2.6, "#E9D7B8", "#B5523B", lit=True, open_door=True)
    L.box((0, 1.0, 0.01), (0.9, 3.0, 0.02), "#C9C4BA")
    L.cord([(0, 2.45, 0.05), (0.1, 1.4, 0.05), (-0.2, 0.2, 0.05), (0.3, -1.0, 0.05), (0.2, -2.0, 0.05)], ORANGE, 0.04)
    you((0.25, -0.6, 0), face="furious", pose="run", rot_z=0)
    for x in (-2.6, 2.6):
        L.tree((x, 2.2, 0), 1.0)
    L.camera((1.6, -6.5, 1.9), (0, 1.5, 1.5), 26)


def s_neighbor_wide():
    L.set_living()
    L.Person((0.6, 0.3, -0.27), face="shocked", pose="sit", **NEIGHBOR)
    plate((0.6, -0.15, 0.78))
    L.cord([(-3, -0.6, 0.04), (-1, -0.7, 0.04), (1, -0.6, 0.04), (3.2, -0.8, 0.04)], ORANGE, 0.04)
    you((-1.2, -0.8, 0), face="determined", pose="run", rot_z=-90)
    L.camera((0.0, -4.4, 1.6), (0.0, 0.2, 0.9), 26)


def s_neighbor_mad():
    L.set_living()
    L.Person((0.6, 0.3, -0.27), face="furious", pose="sit", **NEIGHBOR)
    plate((0.6, -0.15, 0.78))
    L.camera((0.6, -1.5, 1.6), (0.6, 0.3, 1.45), 38)


def s_you_dont_care():
    s_face("smug", set_fn=L.set_living)


def s_main_street():
    L.set_street()
    L.world("#3B4A86", 1.2)
    L.cord([(0.3, -2, 0.06), (0.4, 6, 0.06), (0.2, 14, 0.06), (0.4, 24, 0.06), (0.3, 40, 0.06)], ORANGE, 0.06)
    you((0.5, 3.0, 0), face="furious", pose="run")
    L.camera((-0.8, -4.5, 2.2), (0.3, 6, 1.0), 30)


def s_country():
    L.set_country()
    L.world("#7A6AB8", 1.1)
    L.sun((78, 0, 20), 2.6, "#FFB070")
    pts = [(-60, 150, 8), (-30, 110, 6), (-10, 80, 5), (10, 50, 5), (0, 20, 4), (-5, 0, 3)]
    L.cord(pts, ORANGE, 0.6)
    L.camera((10, -40, 40), (0, 50, 0), 30)


def s_space():
    L.set_space()
    L.earth((0, 30, 0), 7.0)
    L.cord([(0.0, 25.0, 6.0), (0.4, 22, 9), (0.2, 16, 13), (0.6, 8, 18)], ORANGE, 0.12)
    L.sun((40, 0, 30), 2.0)
    L.camera((0, 0, 14), (0, 30, 2), 30)


def s_plug_sun():
    L.set_space()
    L.sun_star((8, 46, 6), 9)
    L.plug((2.6, 37.2, 4.2), rot=(0, 0, 160), scale=5.0)
    L.cord([(2.3, 36.5, 4.0), (0.5, 30, 3.0), (-1.5, 22, 1.6), (-2.2, 17, 0.6)], ORANGE, 0.18)
    you((-2.4, 16, -0.6), face="furious", pose="hold", rot_z=200, scale=1.0)
    L.sun((30, 0, 150), 2.5, "#FFC060")
    L.camera((-4.0, 10.5, 1.4), (2.0, 32, 3.0), 30)


def s_phone_100():
    phone_closeup(100)


def s_earth_lights():
    L.set_space()
    L.earth((0, 30, 0), 7.0, lights="on", dark=True)
    L.sun((10, 0, 120), 1.6, "#BFD0FF")
    L.camera((0, 10, 3), (0, 30, 0), 32, fill_energy=0)


def s_earth_dark():
    L.set_space()
    L.earth((0, 30, 0), 7.0, dark=True)
    L.sun((10, 0, 120), 1.0, "#9FB0E0")
    L.camera((0, 10, 3), (0, 30, 0), 32, fill_energy=0)


def s_worth_it():
    L.set_bedroom(True)
    L.world("#0B0E1E", 0.4)
    you((0.2, 0.3, 0), face="smug", pose="hold")
    L.phone((0.2, -0.2, 1.25), rot=(-15, 0, 180), pct=100, scale=0.35, glow=14)
    L.lamp((0.2, -0.35, 1.3), 40, "#7CFFAE", 0.1)
    L.camera((0.2, -1.7, 1.8), (0.2, 0.3, 1.65), 38, fill_energy=0)


def s_lie_down():
    L.set_bedroom(True)
    in_bed("happy")
    L.camera((-0.2, -2.6, 2.4), (-1.3, -0.1, 0.7), 28)


def s_phone_floor():
    L.set_bedroom(True)
    L.phone((-0.35, -0.1, 0.03), pct=100, scale=0.35, lie=True, glow=10)
    L.cord([(-0.35, 0.05, 0.02), (0.1, 0.6, 0.02), (0.55, 1.1, 0.3)], "#F4F1EA", 0.018)
    L.camera((-0.1, -0.75, 0.55), (-0.4, -0.05, 0.05), 34)


def s_reach_phone():
    L.set_bedroom(True)
    in_bed("pain", "lie_reach", x=-1.35)
    L.phone((-0.32, 0.25, 0.03), pct=100, scale=0.35, lie=True, glow=10)
    L.camera((0.5, -1.6, 1.0), (-0.5, 0.2, 0.4), 30)


def s_final_scream():
    s_face("scream", pose="scream", sweat=True)


def s_plug_together():
    L.set_bedroom(True)
    you((0.3, -0.3, -0.62), face="determined", pose="sit", scale=1.0)
    for k, (x, y) in enumerate(((-0.6, -0.9), (1.1, -0.8), (-0.3, -1.5), (1.0, -1.6))):
        L.coil((x, y, 0.02), 0.28, ORANGE, turns=3)
    L.plug((0.12, -0.75, 0.72), rot=(0, 0, 90), color=ORANGE, scale=1.2)
    L.plug((0.5, -0.75, 0.72), rot=(0, 0, -90), color=ORANGE, scale=1.2)
    L.cord([(0.0, -0.75, 0.72), (-0.4, -0.9, 0.3), (-0.6, -0.9, 0.05)], ORANGE, 0.035)
    L.cord([(0.62, -0.75, 0.72), (0.95, -0.8, 0.3), (1.1, -0.8, 0.05)], ORANGE, 0.035)
    L.camera((0.3, -3.0, 1.5), (0.3, -0.5, 0.6), 30)


def s_meatball():
    L.set_living()
    you((0.0, 0.3, 0), face="smug", pose="hold")
    L.gem((0.12, -0.42, 1.62), 0.09, "#7A3A1E", sub=1)
    L.cyl((0.12, -0.42, 1.5), 0.012, 0.25, "#C9C9CF", verts=6)
    L.camera((0.0, -1.7, 1.65), (0.0, 0.2, 1.5), 38)


def s_mountain():
    L.set_country()
    L.cone((0, 70, 23), 34, 0, 46, "#8C8E96", verts=6)
    L.cone((0, 70, 40.6), 8.2, 0, 11, "#F4F4F8", verts=6)
    L.cord([(-60, 30, 3), (-30, 52, 14), (-8, 66, 40), (2, 70, 46.5), (14, 78, 30), (40, 95, 4)], ORANGE, 0.9)
    L.camera((-26, -14, 12), (0, 66, 26), 30)


def s_ocean():
    L.world("#8FC8F5", 1.1)
    rnd = random.Random(7)
    import bpy
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=60, y_subdivisions=60, size=300, location=(0, 120, 0))
    g = bpy.context.object
    for v in g.data.vertices:
        v.co.z = 0.6 * math.sin(v.co.x * 0.3) * math.cos(v.co.y * 0.25) + rnd.uniform(-0.25, 0.25)
    L._finish(g, "#2B7FD6", rough=0.35)
    L.cord([(-2, -2, 1.0), (1, 15, 1.2), (-3, 40, 1.0), (4, 80, 1.0), (0, 200, 1.0)], ORANGE, 0.25)
    L.cone((30, 90, -1), 9, 0, 6, "#E8D49A", verts=7)
    L.tree((30, 90, 3), 3.0)
    L.sun((55, 0, 25), 3.2)
    L.camera((3, -10, 6), (0, 40, 1), 28)


def s_moon():
    L.set_space()
    L.gem((3, 26, 1), 5.0, "#B9B9C2", sub=2)
    rnd = random.Random(3)
    for _ in range(10):
        a, b = rnd.uniform(0, 6.28), rnd.uniform(-1.2, 1.2)
        L.gem((3 + 5 * math.cos(a) * math.cos(b), 26 + 5 * math.sin(a) * math.cos(b) - 0.6, 1 + 5 * math.sin(b)),
              rnd.uniform(0.6, 1.1), "#8E8E98", sub=1, scale=(1, 0.35, 1))
    L.earth((-18, 70, -6), 4.0)
    L.cord([(-14, 66, -3), (-8, 40, -1), (-3, 24, 0.5), (-2, 12, 4), (0, 0, 9)], ORANGE, 0.14)
    L.sun((40, 0, 30), 2.6)
    L.camera((-6, 6, 3), (0, 26, 0.5), 30)


def s_floor_sleep():
    L.set_bedroom(True)
    you((0.75, -1.25, 0.19), face="happy", pose="lie")
    L.phone((1.2, 0.75, 0.03), pct=100, scale=0.35, lie=True, glow=10)
    L.cord([(1.2, 0.9, 0.02), (1.3, 1.05, 0.05), (1.35, 1.15, 0.35)], "#F4F1EA", 0.018)
    L.camera((0.9, -2.8, 3.6), (0.75, -0.3, 0.2), 30)


def s_floor_close():
    L.set_bedroom(True)
    you((0.75, -1.25, 0.19), face="smug", pose="lie")
    L.camera((0.75, 0.2, 1.35), (0.75, 0.8, 0.2), 30, fill_energy=80)


# ------------------------------------------------------------------ narration
# (line on screen, what the voice says if different, shots with 2D motion)
BEATS = [
    ("Your phone is at one percent.", None, [("bed_wide", s_bed_wide, "push"), ("phone_1", s_phone_1, "push")]),
    ("And the charger is two inches too short.", None, [("gap", s_gap, "push")]),
    ("Two. Fucking. Inches.", None, [("gap2", s_gap, "snap"), ("face_mad", lambda: s_face("furious"), "shake")]),
    ("So you stretch.", None, [("reach", s_reach, "push")]),
    ("Your shoulder pops out of its socket.", None, [("pop", s_pop, "shake")]),
    ("So you drag the whole fucking bed.", None, [("push_bed", s_push, "pan")]),
    ("Wrong way.", None, [("wrong_way", s_wrong_way, "snap")]),
    ("Now it's four inches.", None, [("gap_far", s_gap_far, "push")]),
    ("Fine.", None, [("fine", s_fine, "push")]),
    ("You buy an extension cord.", None, [("buy_one", s_buy_one, "push")]),
    ("Then ten more.", None, [("ten_more", s_ten_more, "snap")]),
    ("Then every extension cord in the fucking state.", None, [("every_cord", s_every_cord, "pull")]),
    ("You plug them all together.", None, [("plug_together", s_plug_together, "push")]),
    ("Out the front door.", None, [("front_door", s_front_door, "push")]),
    ("Through your neighbor's living room.", None, [("neighbor_wide", s_neighbor_wide, "pan")]),
    ("He's eating dinner. You don't care.", None, [("neighbor_mad", s_neighbor_mad, "shake"), ("dont_care", s_you_dont_care, "push")]),
    ("You take a meatball.", None, [("meatball", s_meatball, "snap")]),
    ("Down Main Street.", None, [("main_street", s_main_street, "push")]),
    ("Across the whole fucking country.", None, [("country", s_country, "pull")]),
    ("Over a mountain.", None, [("mountain", s_mountain, "pull")]),
    ("Across the ocean.", None, [("ocean", s_ocean, "push")]),
    ("Into space.", None, [("space", s_space, "push")]),
    ("Past the moon.", None, [("moon", s_moon, "pan")]),
    ("And you plug it straight into the fucking sun.", None, [("plug_sun", s_plug_sun, "push")]),
    ("BOOM!", None, [("boom", s_plug_sun, "flash")]),
    ("One hundred percent in half a second.", None, [("phone_100", s_phone_100, "snap")]),
    ("Every light on Earth goes out.", None, [("earth_on", s_earth_lights, "push"), ("earth_off", s_earth_dark, "push")]),
    ("Worth it.", None, [("worth_it", s_worth_it, "push")]),
    ("Your neighbor is still screaming.", None, [("neighbor_still", s_neighbor_mad, "shake")]),
    ("You lie back down.", None, [("lie_down", s_lie_down, "push")]),
    ("The phone is on the floor.", None, [("phone_floor", s_phone_floor, "push")]),
    ("Two inches out of reach.", None, [("reach_phone", s_reach_phone, "push")]),
    ("Two. Fucking. Inches.", None, [("final", s_final_scream, "shake")]),
    ("So you sleep on the floor.", None, [("floor_sleep", s_floor_sleep, "pull")]),
    ("Problem. Fucking. Solved.", None, [("floor_close", s_floor_close, "push")]),
]
