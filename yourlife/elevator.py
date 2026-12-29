"""The opening of every scary-history episode: the elevator.

Always the same: the floor sign starts at 2026 and falls, and the operator (too tall, neck bent under the ceiling) faces the wall. The lights
strobe and the cable snaps. Free fall: everything shakes and floats, floors streak past, the years blur. Then it slams into the bottom, the lights
die, and when they come back his head is facing us. It stops on a different year each episode, the doors open, and whoever you are this episode is already standing right outside.

    SPEC = dict(place="GOIÂNIA", year="1987", who=CAST dict, color=BLUE)
"""
import math
import random

import cairocffi as cairo

from . import ink as I, kit as K
from .claw import ease, title, title_over          # noqa: F401  (the name card is shared)
from .ink import brush, g, light, shape

W, H = 1080, 1920
NOW = 2026
SNAP, STOP, OPEN, END = 0.30, 1.50, 1.86, 3.5
SAY = "You must get off here."          # always the same; then one line that belongs to this episode ("This floor ...")


def slam(d):
    """When the camera lunges out of the doors, given how long the lines take."""
    return max(2.6, d - 0.42)


L, R, T, B = 250, 830, 430, 1370                     # door opening
OPERATOR = dict(hair="bald", hair_v=0.10, tone=0.93, top=0.20, jaw=0.80, cheek=0.86, long=1.12, age=0.9, bags=1.7, brow=5, iris=7.5, pupil=0.6,
                eye=1.12, build=0.86, pants=0.14, collar=False)


def poly(c, pts, v):
    I.trace(c, pts); c.set_source_rgb(*g(v)); c.fill()


def cap(c):
    """His little round cap, in head coordinates."""
    shape(c, [(-78, -150), (-70, -226), (70, -226), (78, -150), (0, -134)], g(0.16), 6, smooth=False, salt=300)
    shape(c, [(-80, -160), (0, -142), (80, -160), (79, -140), (0, -122), (-79, -140)], g(0.62), 5, smooth=False, salt=301)


def operator(c, front, t, fl=0.0):
    """fl 0..1 = how weightless he is."""
    if I.HIDE[0]:
        return
    c.save()
    c.translate(150, 1000 - 70 * fl); c.scale(1.12, 1.12)
    I.body(c, OPERATOR, back=True, shade=-1, arms="float" if fl > 0.25 else "down")
    # a neck that goes up, meets the ceiling and folds over
    st = 70 * fl                                             # the neck stretches as he lifts
    I.limb(c, [(0, 10), (-14, -120), (-16, -250 - st * 0.6), (6, -330 - st)], 88, 66, g(0.46), 302, 6)
    for k in range(6):
        y = -50 - k * 38
        brush(c, [(-44 + k, y), (-8, y + 9), (30 + k, y - 2)], 4, salt=303 + k)
    c.translate(40, -396 - st); c.rotate(0.62 - 0.35 * fl + (0.02 * math.sin(t * 40) if front else 0)); c.scale(0.96, 0.96)
    if front:
        I.head(c, OPERATOR, opn=1.4, smile=1.35, mouth_open=0.7, look=(0.0, 0.1), brow=0.2, shade=-1)
    else:
        I.head_rear(c, OPERATOR)
    c.translate(20 * fl, -115 * fl); c.rotate(0.5 * fl)
    cap(c)
    c.restore()


def floor_sign(c, txt, lit, col, t, down=True):
    shape(c, [(250, 120), (830, 120), (830, 350), (250, 350)], g(0.02), 10, smooth=False)
    if lit:
        light(c, 540, 235, 560, col, 0.55)
    v = tuple(min(1, q + 0.15) for q in col) if lit else (0.95, 0.95, 0.95)
    K.text(c, txt, 575, 315, 215, v, "Anton", bold=False)
    b = 10 * ((t * 5) % 1) if not lit else 0
    s = 1 if down else -1
    I.trace(c, [(292, 235 - s * 26 + b), (352, 235 - s * 26 + b), (322, 235 + s * 28 + b)]); c.set_source_rgb(*v); c.fill()


def scene(c, t, spec, back=None, slam_at=9.0):
    """back = seconds left (ending: doors shut again, sign climbs to 2026, he turns to the wall)."""
    col, yr = spec["color"], int(spec["year"])
    idle = back is not None
    moving = idle or t < STOP
    open_ = 0 if idle else ease((t - OPEN) / 0.32)
    stopped = not idle and t >= STOP
    c.save()
    if not idle and t > slam_at:
        z = 1 + 1.9 * ease((t - slam_at) / 0.2)
        c.translate(540, 640); c.scale(z, z); c.translate(-540, -640)
    f = int(t * 15)
    q = random.Random(f * 77 + 5)
    falling = not idle and SNAP <= t < STOP
    fu = (t - SNAP) / (STOP - SNAP) if falling else 0.0        # 0..1 through the fall
    c.translate(540, 960); c.scale(1.09, 1.09)
    if idle or t < SNAP:
        c.translate(q.uniform(-2, 2), q.uniform(-3, 3))
    elif falling:
        amp = 16 + 52 * fu
        jolt = -70 * math.exp(-(t - SNAP) * 9)
        c.rotate(q.uniform(-1, 1) * (0.012 + 0.050 * fu)); c.translate(q.uniform(-amp, amp), q.uniform(-amp, amp) + jolt + 60 * fu)
        c.scale(1 + 0.05 * fu, 1 + 0.05 * fu)
    elif not idle:                                           # the slam, then it settles
        s0 = t - STOP
        k = math.exp(-s0 * 6.5)
        c.translate(q.uniform(-40, 40) * k, 210 * k * math.cos(s0 * 34)); c.rotate(0.06 * k * math.sin(s0 * 28)); c.scale(1 + 0.05 * k, 1 - 0.07 * k)
    c.translate(-540, -960)
    # outside the doors
    c.rectangle(-200, -200, W + 400, H + 400); c.set_source_rgb(0.02, 0.02, 0.025); c.fill()
    c.save(); c.rectangle(L, T, R - L, B - T); c.clip()
    if open_:
        light(c, 540, 1250, 900, col, 0.75 * open_)
        u = ease((t - OPEN - 0.2) / 0.4)
        if spec.get("outside"):
            spec["outside"](c, t)
        near = 0.80 + 0.34 * ease((t - OPEN) / max(0.5, slam_at - OPEN))          # they drift toward the doors while the line is said
        I.person(c, spec["who"], 560, 800 + 90 * (near - 0.8), near, glow=1.0, col=col, eye_col=col, opn=1.15 + 0.3 * u, smile=-0.2 + 0.2 * u, tilt=0.12 * u, brow=0.4)
    half = (R - L) / 2
    for s in (-1, 1):
        x0 = (L if s < 0 else 540) + s * half * 0.93 * open_
        pts = [(x0, T), (x0 + half, T), (x0 + half, B), (x0, B)]
        shape(c, pts, g(0.40 if s < 0 else 0.33), 7, smooth=False, salt=310 + s)
        shape(c, [(x0 + 46, T + 60), (x0 + half - 46, T + 60), (x0 + half - 46, B - 70), (x0 + 46, B - 70)], g(0.33 if s < 0 else 0.26), 5, smooth=False, salt=312 + s)
        for k in range(4):
            brush(c, [(x0 + 70 + k * 44, T + 120), (x0 + 78 + k * 44, 900), (x0 + 72 + k * 44, B - 130)], 3, g(0.18), salt=315 + k)
    if moving:                                               # floors going past the crack between the doors
        sp, ln = (6200, 420) if falling else (900, 170)
        for k in range(3):
            y = B - ((t * sp + k * 420) % 1260)
            c.rectangle(536, y, 9, ln); c.set_source_rgb(*g(0.98)); c.fill()
            light(c, 540, y + 85, 130, (1, 1, 1), 0.30)
    c.restore()
    # walls, ceiling, floor
    poly(c, [(-160, -160), (W + 160, -160), (R, 60), (L, 60)], 0.55)
    poly(c, [(L, 60), (R, 60), (R, T), (L, T)], 0.22)
    poly(c, [(-160, -160), (L, 60), (L, B), (-160, H + 160)], 0.20)
    poly(c, [(W + 160, -160), (R, 60), (R, B), (W + 160, H + 160)], 0.15)
    poly(c, [(-160, H + 160), (L, B), (R, B), (W + 160, H + 160)], 0.12)
    if open_:                                                # their light on the floor
        I.trace(c, [(L, B), (R, B), (R + 170, H), (L - 170, H)])
        gr = cairo.LinearGradient(0, B, 0, H); gr.add_color_stop_rgba(0, *col, 0.65 * open_); gr.add_color_stop_rgba(1, *col, 0.05)
        c.set_source(gr); c.fill()
    for a, b in (((-160, -160), (L, 60)), ((W + 160, -160), (R, 60)), ((-160, H + 160), (L, B)), ((W + 160, H + 160), (R, B)), ((L, 60), (L, B)), ((R, 60), (R, B)),
                 ((L, 60), (R, 60)), ((L, B), (R, B)), ((L, T), (R, T))):
        brush(c, [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b], 8, taper=0.1, salt=int(a[0] + b[1]))
    shape(c, [(440, -20), (640, -20), (610, 34), (470, 34)], g(0.98), 6, smooth=False)
    light(c, 540, 20, 700, (1, 1, 1), 0.22)
    shape(c, [(905, 700), (1010, 672), (1010, 1190), (905, 1130)], g(0.42), 7, smooth=False)          # buttons
    for k in range(12):
        x, y = 936 + (k % 2) * 42, 740 + (k // 2) * 62 - (k % 2) * 8
        c.arc(x, y, 15, 0, 7); c.set_source_rgb(*g(0.92 if moving and (k + int(t * 15)) % 5 == 0 else 0.15)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(4); c.stroke()
    brush(c, [(R + 20, 1250), (960, 1330), (1100, 1420)], 20, g(0.5), taper=0.1)
    if idle:
        n = round(yr + (NOW - yr) * (1 - ease((back - 1.4) / 1.9)))
    elif t < SNAP:
        n = NOW
    else:
        n = round(yr + (NOW - yr) * (1 - min(1, fu if falling else 1) ** 1.5))
    s0 = t - STOP
    c.save()
    if stopped:                                              # the sign hangs crooked after the crash
        c.translate(250, 120); c.rotate(0.045 + 0.05 * math.exp(-s0 * 3) * math.sin(s0 * 16)); c.translate(-250, -120)
    if falling and fu > 0.2:                                 # years blur past
        for dy, a in ((-70, 0.25), (70, 0.25)):
            c.push_group(); floor_sign(c, str(n + (7 if dy < 0 else -5)), False, col, t); c.pop_group_to_source()
            c.save(); c.rectangle(255, 125, 570, 220); c.clip(); c.translate(0, 0); c.paint_with_alpha(a); c.restore()
    floor_sign(c, str(n), stopped, col, t, down=not idle or back < 1.4)
    c.restore()
    fl = ease(fu / 0.35) if falling else (max(0.0, 1 - s0 / 0.10) if stopped else 0.0)
    operator(c, stopped and t > STOP + 0.10, t, fl)
    if falling:
        dq = random.Random(12)
        for k in range(16):                                  # screws, paper, dust: all weightless
            x, y0, r = dq.uniform(60, 1020), dq.uniform(500, 1800), dq.uniform(8, 30)
            y = y0 - 620 * fu * dq.uniform(0.5, 1.4)
            a = dq.uniform(0, 6) + t * dq.uniform(-6, 6)
            pts = [(x + math.cos(a + z) * r * (1.4 if z in (0, 3.14) else 0.8), y + math.sin(a + z) * r) for z in (0, 1.57, 3.14, 4.71)]
            shape(c, pts, g(dq.uniform(0.4, 0.95)), 4, smooth=False, salt=k)
        for k in range(26):                                  # speed lines tearing up the walls
            x = dq.uniform(-60, L - 20) if k % 2 else dq.uniform(R + 20, W + 60)
            y, ln = 2100 - (t * dq.uniform(5200, 9000) + dq.uniform(0, 2600)) % 2600, dq.uniform(180, 560) * (0.3 + fu)
            brush(c, [(x, y), (x, y + ln / 2), (x, y + ln)], dq.uniform(4, 11), g(0.9), j=0, alpha=0.20 + 0.45 * fu)
        y = 1900 - ((t * 7000) % 2700)                       # light of each floor sweeping up the cabin
        gr = cairo.LinearGradient(0, y - 300, 0, y + 300)
        gr.add_color_stop_rgba(0, 1, 1, 1, 0); gr.add_color_stop_rgba(0.5, 1, 1, 1, 0.34); gr.add_color_stop_rgba(1, 1, 1, 1, 0)
        c.save(); c.set_operator(cairo.OPERATOR_ADD); c.set_source(gr); c.rectangle(-200, y - 300, W + 400, 600); c.fill(); c.restore()
    if stopped:
        for pts in ([(540, 1385), (470, 1480), (520, 1560), (400, 1700), (430, 1960)], [(520, 1560), (640, 1650), (620, 1790), (720, 1950)], [(470, 1480), (330, 1530), (210, 1650)],
                    [(830, 520), (900, 470), (930, 340), (1010, 260)], [(610, 60), (660, 20), (650, -40)]):
            brush(c, pts, 11, taper=0.3, salt=int(pts[0][0]))
        dq = random.Random(5)
        for k in range(70):                                  # dust and grit raining from the ceiling
            x, v, r = dq.uniform(0, W), dq.uniform(500, 1500), dq.uniform(2, 8)
            y = 60 + v * s0 + dq.uniform(-60, 500)
            c.arc(x, y, r, 0, 7); c.set_source_rgba(0.8, 0.8, 0.8, max(0, 0.8 - s0 * 0.5)); c.fill()
    if stopped:
        light(c, 540, 900, 900, col, 0.18 * open_)
    # strobing on the way down; dead for a moment after the slam
    dark = 0.0
    if not idle and SNAP <= t < SNAP + 0.10:
        dark = 0.90
    elif falling:
        # three real blackouts with a nervous flutter between them (kept irregular and slow enough not to be a hard strobe)
        dark = 0.90 if any(a <= t < b for a, b in ((0.66, 0.78), (1.06, 1.20))) else random.Random(f).uniform(0.0, 0.45)
    elif stopped and 0.06 <= s0 < 0.30:
        dark = 0.95
    elif stopped and 0.36 <= s0 < 0.42:
        dark = 0.7
    if dark:
        c.set_source_rgba(0.01, 0.01, 0.012, dark); c.rectangle(-200, -200, W + 400, H + 400); c.fill()
        if falling:
            floor_sign(c, str(n), False, col, t)
        if stopped and 0.14 <= s0 < 0.30:                    # only his eyes
            for e in (-1, 1):
                x, y = 200 + e * 42, 545 + e * 30
                c.arc(x, y, 21, 0, 7); c.set_source_rgb(*g(0.98)); c.fill(); c.arc(x, y, 6, 0, 7); c.set_source_rgb(*I.INK); c.fill()
    if stopped and s0 < 0.06:                                # impact flash
        c.set_source_rgba(1, 1, 1, 0.7); c.rectangle(-200, -200, W + 400, H + 400); c.fill()
    c.restore()


def hook(spec):
    return lambda c, t, d: scene(c, t, spec, slam_at=slam(d))


def loop(spec):
    return lambda c, t, d: scene(c, t, spec, back=max(0.0, d - t))


def beat(spec, tease, hot):
    """The opening beat: fixed line, a held breath after the slam, then this episode's line."""
    return dict(line=f"{SAY} {tease}", key=hot, scene=hook(spec), min_dur=END, pause=0.25, gap=1.55, cam="still", accent=spec["color"],
                elevator=lambda d: (SNAP, STOP, OPEN, slam(d)))


# ------------------------------------------------------------------ what's outside the doors
def fire(c, t):
    for row, (n, h, v) in enumerate(((7, 620, 0.45), (6, 430, 0.75), (8, 260, 1.0))):
        for k in range(n):
            x = L + (k + 0.5) * (R - L) / n
            q = random.Random(int(t * 12) * 31 + k * 7 + row)
            hh, w = h * q.uniform(0.65, 1.1), 62
            shape(c, [(x - w, B + 10), (x - w * 0.8, B - hh * 0.4), (x - 14, B - hh * 0.62), (x + q.uniform(-20, 20), B - hh), (x + 26, B - hh * 0.55), (x + w, B - hh * 0.3),
                      (x + w, B + 10)], (1.0 * v, 0.45 * v, 0.05 * v), 0, salt=k)


def fog(c, t):
    q = random.Random(3)
    for k in range(26):
        x = L + (q.uniform(0, 1) * 700 + t * 60 * q.uniform(0.4, 1.4)) % 700 - 60
        y = B - q.uniform(0, 1) ** 2 * 560
        r = q.uniform(90, 190)
        gr = cairo.RadialGradient(x, y, 0, x, y, r)
        gr.add_color_stop_rgba(0, 0.9, 0.9, 0.92, 0.20); gr.add_color_stop_rgba(1, 0.9, 0.9, 0.92, 0)
        c.set_source(gr); c.arc(x, y, r, 0, 7); c.fill()


def shards(c, t):
    q = random.Random(8)
    u = ease((t - OPEN) / 1.2)
    for k in range(34):
        a, d = q.uniform(0, 6.28), q.uniform(140, 620) * (0.35 + 0.65 * u)
        x, y, r = 540 + math.cos(a) * d, 820 + math.sin(a) * d, q.uniform(14, 44)
        b = q.uniform(0, 6)
        shape(c, [(x + math.cos(b) * r, y + math.sin(b) * r), (x + math.cos(b + 2) * r * 0.6, y + math.sin(b + 2) * r * 0.6), (x + math.cos(b + 3.6) * r, y + math.sin(b + 3.6) * r)],
              g(q.uniform(0.5, 0.95)), 3, smooth=False, salt=k)
