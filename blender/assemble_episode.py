"""Turn rendered stills + narration into the finished vertical video.

    python blender/assemble_episode.py charger STILLS_DIR OUT.mp4

Each beat's narration is spoken (Kokoro), its shots split the beat's time, and every still gets 2D motion
(push, pull, pan, snap, shake, flash). Captions are 1-3 words, white with a black outline, swears in red.
Sound: voice, whooshes on cuts, a few cartoon effects, and music under it."""
import importlib, math, os, random, subprocess, sys
from pathlib import Path

import numpy as np
import cv2
import cairocffi as cairo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(HERE / "episodes"), str(ROOT)]
os.environ.setdefault("YL_VOICE", "am_michael:0.5,am_onyx:0.5")
os.environ.setdefault("YL_SPEED", "1.05")
os.environ.setdefault("YL_PITCH", "0")
from yourlife import video as YV        # voice, sound effects, music loading

W, H, FPS = 1080, 1920, 30
SR = YV.SR
SWEARS = ("fuck", "shit", "damn", "bitch", "ass")
CAP_Y = 1200
FONT = "Anton"


def key_of(sid, fn):
    return fn.__name__ if fn.__name__ != "<lambda>" else sid


# ------------------------------------------------------------------ captions
def cap_image(words, size=128):
    """RGBA (premultiplied BGRA) image of one caption chunk."""
    tmp = cairo.ImageSurface(cairo.FORMAT_ARGB32, 10, 10)
    c = cairo.Context(tmp)
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    gap = size * 0.22
    ws = [c.text_extents(w.upper())[4] for w in words]
    total = sum(ws) + gap * (len(words) - 1)
    scale = min(1.0, 960 / total)
    sw, sh = int(total * scale) + 60, int(size * 1.35 * scale) + 40
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, sw, sh)
    c = cairo.Context(surf)
    c.translate(30, 20 + size * 1.0 * scale)
    c.scale(scale, scale)
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    x = 0
    for w, ww in zip(words, ws):
        hot = any(s in w.lower() for s in SWEARS)
        c.move_to(x, 0)
        c.text_path(w.upper())
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.set_source_rgb(0, 0, 0)
        c.set_line_width(22)
        c.stroke_preserve()
        c.set_source_rgb(*((1.0, 0.23, 0.12) if hot else (1, 1, 1)))
        c.fill()
        x += ww + gap
    surf.flush()
    a = np.ndarray((sh, sw, 4), np.uint8, surf.get_data()).copy()
    return a


def chunks(words, max_words=3, max_chars=14):
    out, cur = [], []
    for wd in words:
        cur.append(wd)
        txt = " ".join(x[0] for x in cur)
        if len(cur) >= max_words or len(txt) >= max_chars or wd[0][-1] in ".,?!":
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return [([x[0] for x in g], g[0][1], g[-1][2]) for g in out]


def blend(dst, img, cx, cy, scale=1.0):
    if scale != 1.0:
        img = cv2.resize(img, (max(1, int(img.shape[1] * scale)), max(1, int(img.shape[0] * scale))), interpolation=cv2.INTER_LINEAR)
    h, w = img.shape[:2]
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xs, ys = max(0, x0), max(0, y0)
    xe, ye = min(W, x0 + w), min(H, y0 + h)
    if xe <= xs or ye <= ys:
        return
    sub = img[ys - y0:ye - y0, xs - x0:xe - x0]
    a = sub[..., 3:4].astype(np.uint16)
    roi = dst[ys:ye, xs:xe]
    roi[:] = (sub[..., :3].astype(np.uint16) + roi.astype(np.uint16) * (255 - a) // 255).astype(np.uint8)


# ------------------------------------------------------------------ motion
def motion(img, fx, t, dur, seed):
    u = min(1.0, t / max(dur, 0.05))
    e = u * u * (3 - 2 * u)
    z, dx, dy = 1.0, 0.0, 0.0
    if fx == "push":
        z = 1.02 + 0.07 * e
    elif fx == "pull":
        z = 1.12 - 0.09 * e
    elif fx == "pan":
        z, dx = 1.1, 50 - 100 * e
    elif fx == "snap":
        z = 1.06 + 0.12 * math.exp(-t * 10) + 0.03 * e
    elif fx in ("shake", "flash"):
        z = 1.08 + 0.03 * e
        amp = 26 * math.exp(-t * 2.5)
        dx, dy = math.sin(t * 61 + seed) * amp, math.cos(t * 47 + seed * 2) * amp
    z += 0.05 * math.exp(-t * 16)                     # punch on every cut
    M = np.float32([[z, 0, (1 - z) * W / 2 + dx], [0, z, (1 - z) * H / 2 + dy]])
    out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if fx == "flash":
        a = max(0.0, 1 - t / 0.5)
        if a > 0:
            out = cv2.addWeighted(out, 1 - a, np.full_like(out, 255), a, 0)
    return out


# ------------------------------------------------------------------ sound effects (on top of yourlife's)
def sfx(name, rnd):
    n = lambda s: int(s * SR)
    t = lambda s: np.arange(n(s)) / SR
    if name == "scratch":
        tt = t(0.35)
        f = 300 + 1400 * np.abs(np.sin(tt * 2 * math.pi * 6))
        x = YV._lp(rnd.standard_normal(len(tt)), 3) * 0.6 + np.sin(2 * math.pi * np.cumsum(f) / SR) * 0.4
        return x * np.minimum(1, (0.35 - tt) * 8) * 0.35
    if name == "drag":
        tt = t(1.0)
        return YV._lp(rnd.standard_normal(len(tt)), 25) * (0.6 + 0.4 * np.sin(tt * 2 * math.pi * 9)) * 1.6
    if name == "powerdown":
        tt = t(1.3)
        f = 600 * np.exp(-tt * 2.5) + 40
        return np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-tt * 1.2) * 0.4
    if name == "zip":
        tt = t(0.25)
        f = 400 + 2600 * tt / 0.25
        return np.sin(2 * math.pi * np.cumsum(f) / SR) * np.sin(math.pi * tt / 0.25) * 0.18
    return YV.sfx(name, rnd)


SFX_AT = {"Your shoulder": ["pop"], "Wrong way": ["scratch"], "drag the whole": ["drag"], "BOOM": ["boom"], "meatball": ["pop"], "Problem.": ["ding"],
          "One hundred": ["ding"], "goes out": ["powerdown"], "Into space": ["zip"], "Then ten": ["pop"],
          "Two. Fucking": ["boom"]}


def main():
    name, stills, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    ep = importlib.import_module(name)
    beats = [dict(line=l, say=s, pause=0.2, min_dur=1.3 if l.startswith("BOOM") else 0) for l, s, _ in ep.BEATS]
    audio, timeline = YV.narrate(beats, lead=0.15)
    total = max(timeline[-1][1] + 1.0, float(os.environ.get("MIN_SECONDS", "61.5")))   # TikTok pays on 1 min+
    # shot schedule
    sched = []
    for (s, e, words), (_, _, shots) in zip(timeline, ep.BEATS):
        n = len(shots)
        for k, (sid, fn, fx) in enumerate(shots):
            a = s + (e - s) * k / n
            b = s + (e - s) * (k + 1) / n
            sched.append((a, b, key_of(sid, fn), fx))
    sched[-1] = (sched[-1][0], total, sched[-1][2], sched[-1][3])
    caps = []
    for (s, e, words) in timeline:
        for ws, a, b in chunks(words):
            caps.append((a, b, cap_image(ws)))
    imgs = {}

    def still(k):
        if k not in imgs:
            im = cv2.imread(str(stills / f"{k}.png"))
            imgs[k] = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
        return imgs[k]

    # sound
    from scipy.signal import resample_poly
    voice = resample_poly(audio, 147, 80).astype(np.float32)
    N = int(total * SR)
    vo = np.zeros(N, np.float32)
    vo[:min(N, len(voice))] = voice[:N]
    fxs = np.zeros(N, np.float32)
    rnd = np.random.default_rng(3)

    def put(x, t0, g=1.0):
        i0 = int(max(0, t0) * SR)
        m = min(len(x), N - i0)
        if m > 0:
            fxs[i0:i0 + m] += x[:m] * g

    for i, (a, b, k, fx) in enumerate(sched):
        if i:
            put(YV.sfx("whoosh", rnd), a - 0.1, 0.55)
    for (s, e, words), (line, _, _) in zip(timeline, ep.BEATS):
        for key, names in SFX_AT.items():
            if line.startswith(key) or key in line:
                for nm in names:
                    put(sfx(nm, rnd), s + (0.05 if nm != "boom" else 0.0), 0.9)
    mix = np.stack([vo + fxs, vo + fxs], 1)
    mus = ROOT / "yourlife" / "music" / "district-99.mp3"
    if mus.exists() and os.environ.get("NO_MUSIC") != "1":
        m = YV.load_music(mus)
        seg = m[int(13.6 * SR):int(13.6 * SR) + N]
        seg = np.pad(seg, ((0, max(0, N - len(seg))), (0, 0)))[:N]
        env = np.convolve(np.abs(vo), np.ones(int(0.08 * SR)) / int(0.08 * SR), mode="same")
        talk = env > 0.02
        v_rms = float(np.sqrt(np.mean(vo[talk] ** 2))) if talk.any() else 0.1
        m_rms = float(np.sqrt(np.mean(seg ** 2))) + 1e-6
        g = v_rms / m_rms * 10 ** (float(os.environ.get("MUSIC_DB", "-9")) / 20)
        duck = 1.0 - (1 - 10 ** (-3 / 20)) * np.clip(env / 0.05, 0, 1)
        tt = np.arange(N) / SR
        fade = np.clip((total - tt) / 1.5, 0, 1)
        mix += seg * (g * duck * fade)[:, None]
    from pedalboard import Pedalboard, Limiter
    mix = Pedalboard([Limiter(threshold_db=-1.0)])(mix.T.astype(np.float32), SR).T
    import soundfile as sf
    out.parent.mkdir(parents=True, exist_ok=True)
    wav = out.with_suffix(".wav")
    sf.write(wav, mix, SR)
    # frames
    ff = os.environ.get("FFMPEG", "ffmpeg")
    p = subprocess.Popen([ff, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                          str(out)], stdin=subprocess.PIPE)
    si = 0
    for i in range(int(total * FPS)):
        t = i / FPS
        while si < len(sched) - 1 and t >= sched[si][1]:
            si += 1
        a, b, k, fx = sched[si]
        frame = motion(still(k), fx, t - a, b - a, si)
        cap = next((c for c in caps if c[0] <= t + 0.03 and t < c[1] + 0.2), None)
        if cap is None:
            past = [c for c in caps if c[0] <= t]
            cap = past[-1] if past and t - past[-1][1] < 0.6 else None
        if cap:
            pop = min(1.0, (t - cap[0]) / 0.1)
            blend(frame, cap[2], W / 2, CAP_Y, 0.82 + 0.18 * pop)
        p.stdin.write(frame.tobytes())
    p.stdin.close()
    p.wait()
    print(out, f"{total:.1f}s", len(sched), "shots")


if __name__ == "__main__":
    main()
