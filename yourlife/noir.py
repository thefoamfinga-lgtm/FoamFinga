"""Scary-history episodes in the hand-inked black-and-white style (ink.py): narration -> scenes -> 1080x1920 mp4.

    python -m yourlife.noir goiania OUT.mp4
    python -m yourlife.noir goiania --stills DIR

Rules of the look: greys only + at most 2 accent colours per episode, tied to the story. Nobody blinks.
Opening (every episode): the elevator (elevator.py). Same start, different pick each time.
"""
import importlib
import math
import os
import random
import subprocess
import sys
from multiprocessing import Pool
from pathlib import Path

import cairocffi as cairo
import cv2
import numpy as np

for _k, _v in (("YL_VOICE", "am_onyx:0.7,am_michael:0.3"), ("YL_SPEED", "0.96"), ("YL_PITCH", "-1")):
    os.environ.setdefault(_k, _v)                            # slow, low narrator

from . import cuts, ink as I, kit as K, plate, reuse, video as YV

VOICE = os.environ.get("NARRATOR", "whisper")               # folder of ready-made clauses in yourlife/voice/<episode>/ (soft|whisper); missing = Kokoro

W, H, FPS, SR = 1080, 1920, 30, YV.SR
STEP = 2                     # drawings are made on twos (15 a second); the camera moves every frame


def surface():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    c.set_source_rgb(0.02, 0.02, 0.025)
    c.paint()
    return s, c


def arr(s):
    s.flush()
    return np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4)[:, :, :3].copy()


# ------------------------------------------------------------------ camera
def _ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


SLAM = [1.03]                                                 # seconds before the end of the shot; 0.80 in the fast episodes (hunt.py)


def camera(kind, t, d, seed=0):
    """(zoom, dx, dy, roll) at time t. Never perfectly still, like a held camera."""
    u = min(1, t / max(d, 0.1))
    z, dx, dy, a = 1.03, 0.0, 0.0, 0.0
    hx = 5 * math.sin(t * 1.1 + seed) + 3 * math.sin(t * 2.7 + seed * 2)
    hy = 5 * math.sin(t * 0.9 + seed * 3) + 3 * math.sin(t * 2.1)
    a = 0.003 * math.sin(t * 0.8 + seed)
    if kind == "still":
        return 1.0, 0.0, 0.0, 0.0
    if kind == "push":
        z = 1.02 + 0.16 * u
    elif kind == "slow":
        z = 1.02 + 0.07 * u
    elif kind == "pull":
        z = 1.22 - 0.18 * _ease(u)
    elif kind == "crash":                                    # creeps, then lunges at the face
        z = 1.02 + 0.05 * u + 0.30 * _ease((t - d * 0.45) / 0.22)
    elif kind == "left":
        z, dx = 1.12, 60 - 120 * u
    elif kind == "right":
        z, dx = 1.12, -60 + 120 * u
    elif kind == "up":
        z, dy = 1.12, -80 + 150 * _ease(u)
    elif kind == "down":
        z, dy = 1.12, 80 - 150 * _ease(u)
    elif kind == "dutch":                                    # the room slowly tips over
        z, a = 1.12 + 0.05 * u, -0.02 + 0.085 * u
    elif kind == "slam":                                     # dead still, then the hit lands 1.03 s before the end
        s0 = t - (d - SLAM[0])
        if s0 < 0:
            return 1.02 + 0.05 * u, 0.0, 0.0, 0.0
        r, k = random.Random(int(t * 15)), math.exp(-s0 * 2.2)
        z, hx, hy, a = 1.10 + 0.14 * k, r.uniform(-40, 40) * k, r.uniform(-40, 40) * k, r.uniform(-0.03, 0.03) * k
    elif kind == "shake":
        r = random.Random(int(t * 15))
        z, hx, hy, a = 1.08 + 0.05 * u, r.uniform(-11, 11), r.uniform(-11, 11), r.uniform(-0.008, 0.008)
    return z, dx + hx, dy + hy, a


def matrix(cam, depth, base=1.0):
    z, dx, dy, a = cam
    M = cv2.getRotationMatrix2D((W / 2, 800), math.degrees(a) * (0.6 + 0.4 * depth), base * (1 + (z - 1) * depth))
    M[0, 2] += dx * depth
    M[1, 2] += dy * depth
    return M


def warp(img, cam, depth, base=1.0, border=cv2.BORDER_REFLECT):
    z, dx, dy, a = cam
    if abs(base * (1 + (z - 1) * depth) - 1) < 1e-4 and not dx and not dy and not a:
        return img
    M = matrix(cam, depth, base)
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=border, borderValue=(0, 0, 0, 0))


_V = None


def finish(img, i):
    """Projected print: glow round the highlights, vignette, uneven lamp, grain, dust, a little weave in the gate."""
    global _V
    if _V is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / 760) ** 2 + ((yy - 850) / 1230) ** 2)
        v = np.clip(1.14 - 0.62 * r ** 2.2, 0.12, 1)
        rnd = np.random.default_rng(1)
        gr = [cv2.resize(rnd.normal(0, 4.5, (H // 2, W // 2)).astype(np.float32), (W, H)) for _ in range(5)]
        _V = (cv2.merge([(v * 255).astype(np.uint8)] * 3), [cv2.merge([np.clip(x, 0, 255).astype(np.uint8)] * 3) for x in gr],
              [cv2.merge([np.clip(-x, 0, 255).astype(np.uint8)] * 3) for x in gr])
    sm = cv2.resize(img, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    halo = cv2.addWeighted(cv2.GaussianBlur(sm, (0, 0), 2.2), 0.22, cv2.GaussianBlur(sm, (0, 0), 9), 0.20, 0)
    img = cv2.add(img, cv2.resize(halo, (W, H), interpolation=cv2.INTER_LINEAR))
    k = 0.93 + 0.07 * random.Random(i // 2).random()
    img = cv2.multiply(img, _V[0], scale=k / 255)
    j = random.Random(i // 2).randrange(5)
    img = cv2.subtract(cv2.add(img, _V[1][j]), _V[2][j])
    r = random.Random(i // 2 * 17 + 3)
    for _ in range(r.choice((0, 0, 1, 2, 3))):               # dust on the print
        x, y, q = r.randrange(W), r.randrange(H), r.randrange(2, 5)
        cv2.circle(img, (x, y), q, (170, 170, 170) if r.random() < 0.6 else (0, 0, 0), -1, cv2.LINE_AA)
    return img


# What TikTok leaves free, measured on a phone (12/29, 1186x2576): it covers the top 250 px, everything below 1590, and x > 905 below y 890 (buttons); it also trims 54 px off each side.
SAFE_TOP, SAFE_BOTTOM, SAFE_W = 275, 1540, 720                # SAFE_W = width of a centred line that stays clear of the buttons


def caption(ctx, group, t, accent, y=1440):
    words, start, _ = group
    size, gap = 78, 19
    ws = [K.text_width(ctx, w.upper(), size, "Anton", False) for w, _ in words]
    total = sum(ws) + gap * (len(words) - 1)
    s = min(1, SAFE_W / total) * (0.9 + 0.1 * min(1, max(0, t - start) / 0.08))
    ctx.save()
    ctx.translate(540, y)
    ctx.scale(s, s)
    x = -total / 2
    for (w, hot), ww in zip(words, ws):
        K.text(ctx, w.upper(), x, 0, size, accent if hot else (0.97, 0.97, 0.97), "Anton", bold=False, align="left", outline=14, ink=(0, 0, 0))
        x += ww + gap
    ctx.restore()


# ------------------------------------------------------------------ sound (see dread.py)
def crackle(d, rate, rnd):
    """Meter clicks; rate = clicks a second."""
    n = int(d * SR)
    x = np.zeros(n + 400, np.float32)
    c = np.exp(-np.arange(180) / 22) * np.sin(np.arange(180) * 0.55)
    for _ in range(int(d * rate)):
        i = int(rnd.random() * n)
        x[i:i + 180] += c * (0.025 + 0.05 * rnd.random())
    return x


def mixdown(audio, timeline, beats, total, wav):
    from scipy.signal import resample_poly
    from pedalboard import Limiter, Pedalboard, Reverb
    import soundfile as sf
    from . import dread
    rnd = np.random.default_rng(7)
    n = int(total * SR)
    v = resample_poly(audio, 147, 80).astype(np.float32)[:n]
    v = Pedalboard([Reverb(room_size=0.32, damping=0.75, wet_level=0.11, dry_level=0.92)])(v, SR)     # an empty-room voice
    x = np.zeros((n, 2), np.float32)
    v = np.pad(dread.lv(v, -12.0), (0, max(0, n - len(v))))[:n]
    gate = np.ones(n, np.float32)
    for (s, e, words), b in zip(timeline, beats):
        off = 0.0
        if b.get("hush"):                                    # nothing at all until the first sentence has been said
            end = next((w1 for w, _, w1 in words if w.rstrip('"')[-1:] in ".!?"), e) + 0.12
            off = end - s
            a, z = int((s - 0.02) * SR), int(end * SR)
            gate[a:z] = 0
            gate[a - 1500:a] = np.linspace(1, 0, 1500)
        if b.get("elevator"):
            dread.add(x, dread.elevator(e - s, *b["elevator"](e - s)), s)
        if b.get("sound"):
            dread.add(x, b["sound"](e - s), s)
        for item in b.get("sfx", []):
            name, at, k = (list(item) + [0, 1.0])[:3] if isinstance(item, (list, tuple)) else (item, 0, 1.0)
            if at == "end":                                  # the moment the camera slams: right after his last word
                off, at = 0.0, e - s - (0.98 if b.get("rate") else 1.03)
            dread.add(x, dread.one(name), s + off + at, k)
        if b.get("clicks"):
            dread.add(x, crackle(e - s, b["clicks"], rnd) * 0.7, s)
    x += dread.bed(total + 0.05, start=1.6)[:n]
    w = int(0.09 * SR)                                       # everything pulls back while he talks
    talk = np.sqrt(np.convolve(v ** 2, np.ones(w) / w, "same"))
    talk = np.convolve(np.clip(talk / 0.045, 0, 1), np.ones(w) / w, "same")
    x *= (1 - (1 - 10 ** (-10 / 20)) * talk)[:, None].astype(np.float32)
    from . import score
    m = score.score(total + 0.05, timeline, beats, 2.9 if beats[0].get("elevator") else timeline[beats[0].get("music_at", 1)][1] - 1.2 if beats[0].get("music_from") else 0.0)[:n]      # music starts after the crash
    x *= gate[:, None]
    m *= gate[:len(m), None]
    x += m * (1 - (1 - 10 ** (-3.5 / 20)) * talk)[:, None].astype(np.float32)
    x[:len(v)] += v[:, None]
    y = Pedalboard([Limiter(threshold_db=-2.0, release_ms=180)])(x.T, SR).T
    sf.write(wav, y, SR)


# ------------------------------------------------------------------ render
def frames(ep, timeline, groups, i0, i1, out):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "29", "-maxrate", "10M", "-bufsize", "14M", "-g", "60", "-threads", "2",
                          "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    cv2.setNumThreads(1)
    if ep.ACCENT != I.BLUE:
        cuts.tint(ep.ACCENT)
    SLAM[0] = 0.98 if ep.BEATS[-1].get("rate") else 1.03
    last, img = None, None
    for i in range(i0, i1):
        t = i / FPS
        bi = next((k for k, (s, e, _) in enumerate(timeline) if t < e), len(timeline) - 1)
        s, e, _ = timeline[bi]
        if ep.BEATS[bi].get("raw"):                          # a scene that makes its own finished pictures (globe.py)
            b = ep.BEATS[bi]
            f = cuts.through(b["raw"](t - s, e - s, i), b, ep.BEATS[bi - 1] if bi else None, t - s, e - s, np.eye(3)[:2], [], lambda: upcoming(ep, timeline, bi), np.eye(3)[:2])
            p.stdin.write(cv2.cvtColor(overlay(ep, f, b, groups[bi], t, t - s)[:, :, :3], cv2.COLOR_BGR2RGB).tobytes())
            continue
        key = (bi, int((t - s) * FPS / STEP + 1e-6))
        if key != last:
            img = draw(ep.BEATS[bi], key[1] * STEP / FPS, e - s)
            last, eyes = key, list(I.EYES)
        b = ep.BEATS[bi]
        cam = camera(b.get("cam", "push"), t - s, e - s, bi)
        f = cuts.through(shoot(img, cam), b, ep.BEATS[bi - 1] if bi else None, t - s, e - s, matrix(cam, 1.0), eyes, lambda: upcoming(ep, timeline, bi), last_matrix(ep, timeline, bi))
        f = finish(f, i)
        f = overlay(ep, f, ep.BEATS[bi], groups[bi], t, t - s)
        p.stdin.write(cv2.cvtColor(f, cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close()
    p.wait()


_SETS = {}


def u8(x):
    return (np.clip(x, 0, 1) * 255).astype(np.uint8)


def people(a, empty):
    """1 where there is a person, 0 on the surroundings (from the same drawing with and without people)."""
    m = (cv2.absdiff(a, empty).max(2) > 5).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((13, 13), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    return cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2.0)[:, :, None]


def two_hands(a, m, k, ang, pitch):
    """People in fine engraving, everything around them in the quiet one."""
    calm = plate.engrave(a, k, ang=0.12, pitch=15.0, relief=0.45, calm=1.0)
    if m.max() < 0.01:
        return calm
    return calm * (1 - m) + plate.engrave(a, k, ang=ang, pitch=pitch) * m


def lurk(b, t, d):
    """The operator, far back in the set: only there while the lens happens to find him."""
    q = b["lurk"]
    u = t / max(d, 0.1)
    a = _ease((u - q.get("a", 0.22)) / 0.16) * (1 - _ease((u - q.get("z", 0.88)) / 0.07))
    if a <= 0.01:
        return None
    focus = _ease((u - 0.42) / 0.14) * (1 - _ease((u - 0.74) / 0.12))
    from . import elevator
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    if q.get("clip"):
        I.trace(c, q["clip"]); c.clip()
    c.translate(q["x"], q["y"]); c.scale(q["s"] * q.get("flip", 1), q["s"])
    if q.get("who"):                                         # the killer of this episode (hunt.py), with his eyes lit
        from . import hunt
        hunt.figure(c, q["who"], 0, 230, 1.0, q=q.get("q", 0.0), col=b.get("accent", I.BLUE), lit=True)
    else:
        c.translate(-190, -560); elevator.operator(c, True, 0.0)      # (x, y) = his face
    s.flush()
    m = np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4)
    m = cv2.GaussianBlur(m, (0, 0), 1.0 + 11.0 * (1 - focus)).astype(np.float32) / 255
    return m * a, q.get("v", 0.62)


def backdrop(fn, k):
    """The set, engraved once in the dark and once in full light (3 boil drawings, kept)."""
    key = (fn, k)
    if key not in _SETS:
        if len(_SETS) > 6:
            _SETS.clear()
        I._boil[0] = k
        s, c = surface()
        fn(c)
        a = arr(s)
        lit = np.clip(a.astype(np.float32) * 1.7 + 62 * (a.max(2, keepdims=True) > 14), 0, 255).astype(np.uint8)
        _SETS[key] = tuple(cv2.GaussianBlur(plate.engrave(q, k, pitch=15.0, ang=0.12, relief=0.45, calm=1.0), (0, 0), 1.1) for q in (a, lit))
    return _SETS[key]


_NEXT = {}


def upcoming(ep, timeline, bi):
    """The first picture of the next scene, for changes that show both at once."""
    if bi not in _NEXT:
        _NEXT.clear()
        n = min(bi + 1, len(ep.BEATS) - 1)
        b, d, eyes = ep.BEATS[n], timeline[n][1] - timeline[n][0], list(I.EYES)
        _NEXT[bi] = b["raw"](0.0, d, 0) if b.get("raw") else shoot(draw(b, 0.0, d), camera(b.get("cam", "push"), 0.0, d, n))
        I.EYES[:] = eyes
    return _NEXT[bi]


def last_matrix(ep, timeline, bi):
    """Where the camera stood on the last frame of the scene before."""
    if not bi:
        return None
    d = timeline[bi - 1][1] - timeline[bi - 1][0]
    return matrix(camera(ep.BEATS[bi - 1].get("cam", "push"), d, d, bi - 1), 1.0)


def scene_file(args):
    """Render one scene to its own file (in a worker process)."""
    ep, timeline, groups, k, i0, i1, out = args
    ep = importlib.import_module(ep)
    tmp = out.with_suffix(".tmp.mp4")
    frames(ep, timeline, groups, i0, i1, tmp)
    tmp.rename(out)
    return k


def draw(b, t, d):
    """One drawing -> (set, people, foreground), each its own layer. The set takes the light and the shadows of the people."""
    I.boil(t)
    I.EYES.clear()
    k = I._boil[0]
    if not b.get("bg"):
        s, c = surface()
        b["scene"](c, max(0.0, t), d)
        a = arr(s)
        eyes = list(I.EYES)
        s, c = surface()
        I.HIDE[0] = True
        try:
            b["scene"](c, max(0.0, t), d)
        finally:
            I.HIDE[0] = False
        I.EYES[:] = eyes
        return u8(two_hands(a, people(a, arr(s)), k, 0.30, 9.0)), None, None
    set0, set1 = backdrop(b["bg"], k % 3)
    I._boil[0] = k
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ls, lc = surface()
    lc.set_source_rgb(0, 0, 0); lc.paint()
    I.LIGHTS[0] = lc
    try:
        b["scene"](cairo.Context(s), max(0.0, t), d)
    finally:
        I.LIGHTS[0] = None
    s.flush()
    m = np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4).copy()
    L = arr(ls).astype(np.float32) / 255
    al = m[:, :, 3].astype(np.float32) / 255
    sm = cv2.resize(al, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    sx, sy, sz = b.get("shadow", (90, -30, 1.10))            # the shadow they throw on the wall
    M = np.float32([[sz, 0, 135 * (1 - sz) + sx / 4], [0, sz, 330 * (1 - sz) + sy / 4]])
    sh = cv2.GaussianBlur(cv2.warpAffine(sm, M, (W // 4, H // 4)), (0, 0), 3.0)
    halo = cv2.GaussianBlur(cv2.dilate(sm, np.ones((5, 5), np.uint8)), (0, 0), 2.2)
    dim = cv2.resize((1 - 0.74 * np.clip(sh, 0, 1)) * (1 - 0.88 * np.clip(halo, 0, 1)), (W, H))
    px, py, pr, pa = b.get("pool", (540, 720, 1050, 1.55))    # how much of the set the lamp reaches
    yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32) * 8
    pool = cv2.resize(pa * np.exp(-(((xx - px) ** 2 + ((yy - py) * 0.8) ** 2) / pr ** 2) ** 1.3) + 0.16, (W, H))
    if b.get("flicker") and random.Random(int(t * 15) * 5 + 1).random() < b["flicker"]:
        pool = pool * 0.35
    bgim = set0 * (dim * pool)[:, :, None] + set1 * L * (dim * 1.5)[:, :, None] + L * 0.10
    him = lurk(b, t, d) if b.get("lurk") else None
    if him:
        bgim = bgim * (1 - him[0][:, :, 3:]) + him[0][:, :, :3] * him[1]
    mf = np.clip(m[:, :, :3].astype(np.float32) + 255 * L * al[:, :, None] * 0.38, 0, 255).astype(np.uint8)
    if b.get("calm"):                                        # furniture in this shot belongs to the surroundings
        s2 = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        eyes, I.HIDE[0], I.LIGHTS[0] = list(I.EYES), True, surface()[1]
        try:
            b["scene"](cairo.Context(s2), max(0.0, t), d)
        finally:
            I.HIDE[0], I.LIGHTS[0] = False, None
        I.EYES[:] = eyes
        s2.flush()
        m2 = np.frombuffer(s2.get_data(), np.uint8).reshape(H, W, 4)
        e = two_hands(mf, people(m[:, :, :3].copy(), m2[:, :, :3].copy()), k, 0.34, b.get("pitch", 9.0))
        e = u8(np.dstack([e, al]))
    else:
        e = u8(plate.engrave(np.dstack([mf, m[:, :, 3]]), k, ang=0.34, pitch=b.get("pitch", 9.0)))
    fg = None
    if b.get("fg"):                                          # something close to the lens, black and out of focus
        fs = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 2, H // 2)
        fc = cairo.Context(fs); fc.scale(0.5, 0.5)
        b["fg"](fc, max(0.0, t), d)
        fs.flush()
        q = np.frombuffer(fs.get_data(), np.uint8).reshape(H // 2, W // 2, 4)
        fg = cv2.resize(cv2.GaussianBlur(q, (0, 0), 4), (W, H))
    return u8(bgim), e, fg


def shoot(layers, cam):
    bg, mid, fg = layers
    if mid is None:
        return warp(bg, cam, 1.0)
    out = warp(bg, cam, 0.45, 1.05)
    for im, depth in ((mid, 1.0), (fg, 2.1)):
        if im is None:
            continue
        w = warp(im, cam, depth, border=cv2.BORDER_CONSTANT)
        inv = cv2.merge([255 - w[:, :, 3]] * 3)
        out = cv2.add(cv2.multiply(out, inv, scale=1 / 255), w[:, :, :3])
    return out


def overlay(ep, f, b, groups, t, tl):
    a = np.dstack([f, np.full((H, W), 255, np.uint8)])
    s = cairo.ImageSurface.create_for_data(memoryview(bytearray(a.tobytes())), cairo.FORMAT_ARGB32, W, H, W * 4)
    c = cairo.Context(s)
    if b.get("over"):
        b["over"](c, tl)
    past = [q for q in groups if q[1] <= t + 0.04]
    q = past[-1] if past else (groups[0] if groups and not b.get("hush") else None)
    if q and not b.get("nocap"):
        caption(c, q, t, b.get('accent', ep.ACCENT))
    return arr(s)


def main():
    name, out = sys.argv[1], Path(sys.argv[-1])
    ep = importlib.import_module(f"yourlife.episodes.{name}")
    B = ep.BEATS
    if "--stills" in sys.argv:
        out.mkdir(parents=True, exist_ok=True)
        for k, b in enumerate(B):
            words = b["line"].split()
            gr = YV.chunks([(w, 0.3 * j, 0.3 * j + 0.3) for j, w in enumerate(words)], b.get("key"))
            t, d = b.get("still", 1.6), b.get("still", 1.6) * 1.5
            if b.get("raw"):
                cv2.imwrite(str(out / f"{k:02d}.png"), overlay(ep, b["raw"](t, max(d, 3.0), 0), b, gr[-1:], 9, t)[:, :, :3])
                continue
            f = overlay(ep, finish(shoot(draw(b, t, d), camera(b.get("cam", "push"), t, d, k)), k), b, gr[-1:], 9, t)
            cv2.imwrite(str(out / f"{k:02d}.png"), f)
        return
    build(ep, out)


def build(ep, out, spoken=None):
    """spoken = (audio at YV.VSR, timeline) to use a ready-made voice track instead of Kokoro."""
    B = ep.BEATS
    cuts.check(B)
    clips = Path(__file__).parent / "voice" / ep.__name__.split(".")[-1] / (VOICE or "none")
    audio, tl = spoken or YV.narrate(B, lead=0.02 if B[0].get("lift") else ep.LEAD, clips=clips if clips.is_dir() else None)
    tl = [(0 if k == 0 else tl[k - 1][1], e, w) for k, (s, e, w) in enumerate(tl)]
    total = tl[-1][1] + 0.7
    tl[-1] = (tl[-1][0], total, tl[-1][2])
    groups = [YV.chunks(w, b.get("key")) for (_, _, w), b in zip(tl, B)]
    out.parent.mkdir(parents=True, exist_ok=True)
    wav = out.with_suffix(".wav")
    mixdown(audio, tl, B, total, wav)
    n, jobs, name = int(total * FPS), os.cpu_count() or 2, ep.__name__.split(".")[-1]
    marks = [math.ceil(s * FPS - 1e-6) for s, _, _ in tl] + [n]
    store = reuse.ROOT / name
    store.mkdir(parents=True, exist_ok=True)
    files, todo = [], []
    for k, (s, e, _) in enumerate(tl):
        rel = [[[w, bool(h)] for w, h in q[0]] + [round(x - s, 2) for x in q[1:] if isinstance(x, (int, float))] for q in groups[k]]
        timing = [round(e - s, 3), round(marks[k] / FPS - s, 3), marks[k + 1] - marks[k], rel]
        f = store / f"{k:02d}_{reuse.fingerprint(frames, B, k, timing, (ep.ACCENT, k))}.mp4"
        files.append(f)
        if not f.exists():
            todo.append((ep.__name__, tl, groups, k, marks[k], marks[k + 1], f))
    print(f"{len(todo)} of {len(B)} scenes to draw", flush=True)
    todo.sort(key=lambda q: q[4] - q[5])                     # longest first
    if todo:
        with Pool(min(jobs, len(todo)), maxtasksperchild=4) as pool:
            for k in pool.imap_unordered(scene_file, todo):
                print("scene", k, B[k]["line"][:40], flush=True)
    lst = out.with_suffix(".txt")
    lst.write_text("".join(f"file '{p.resolve()}'\n" for p in files))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(wav), "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
    lst.unlink()
    for f in store.glob("*.mp4"):                            # keep only what this version uses
        if f not in files:
            f.unlink()
    for k, (s, e, _) in enumerate(tl):
        print(f"{s:6.2f} {e - s:5.2f} {B[k]['line']}")
    print("total", round(total, 2))


if __name__ == "__main__":
    main()
