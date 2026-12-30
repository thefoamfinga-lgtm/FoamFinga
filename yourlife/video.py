"""Turn a "Your Life As..." script (beats with scene specs) into a 1080x1920 video.

    python -m yourlife.video yourlife/scripts/titanic_stoker.json out/titanic.mp4
    python -m yourlife.video SCRIPT --stills DIR     # one still per beat, no audio (quick look)

Script format (JSON):
  title, cast {id: outfit}, beats [{line, say?, cap?, key, tag? [l1, l2], title_stamp?, bg {type, ...},
  camera, chars [{id, x, y, scale, face, expr, pose, enter, at, ...outfit overrides}], props [{type, at, ...}],
  sfx [names]}]"""
import json, math, os, random, subprocess, sys
from pathlib import Path

import numpy as np
import cairocffi as cairo

from . import kit as K, sets as S
from . import eerie as E          # registers the dark sets/props

W, H, FPS = K.W, K.H, 30
SR = 44100                     # final mix
VSR = 24000                    # Kokoro
ROOT = Path(__file__).resolve().parents[1]
YELLOW = "#FFD23F"
VOICE = os.environ.get("YL_VOICE", "am_michael:0.5,am_onyx:0.5")     # deep but natural (no pitch shifting)
PITCH = float(os.environ.get("YL_PITCH", "0"))                         # semitones, after synthesis
SPEED = float(os.environ.get("YL_SPEED", "1.05"))
DRIVE = float(os.environ.get("YL_DRIVE", "0"))                          # dB of grit (soft distortion), 0 = clean


# ------------------------------------------------------------------ voice + timing
def _style(k, spec):
    if ":" not in spec:
        return spec
    out = None
    for part in spec.split(","):
        name, w = part.split(":")
        v = k.get_voice_style(name.strip()) * float(w)
        out = v if out is None else out + v
    return out


def _deepen(a):
    from pedalboard import (Pedalboard, PitchShift, HighpassFilter, LowShelfFilter, PeakFilter, Compressor, Gain,
                            Limiter, Distortion, Mix)
    fx = ([PitchShift(semitones=PITCH)] if PITCH else []) + (
        [Mix([Gain(0), Pedalboard([Distortion(drive_db=DRIVE), Gain(-DRIVE - 6)])])] if DRIVE else []) + [
        HighpassFilter(55), LowShelfFilter(cutoff_frequency_hz=160, gain_db=4.0),
        PeakFilter(cutoff_frequency_hz=3000, gain_db=2.5, q=0.8),
        Compressor(threshold_db=-20, ratio=3.5, attack_ms=5, release_ms=120), Gain(4), Limiter(threshold_db=-1.0)]
    return Pedalboard(fx)(a.astype(np.float32), VSR)


def _clip(f):
    """One recorded clause: trimmed, and levelled so whispers and spoken lines sit at the same loudness."""
    import librosa
    y, _ = librosa.load(f, sr=VSR, mono=True)
    y, _ = librosa.effects.trim(y, top_db=44, frame_length=1024, hop_length=256)
    e = librosa.feature.rms(y=y, frame_length=1024, hop_length=256)[0]
    y = y * (0.09 / (np.sqrt(np.mean(e[e > e.max() * 0.15] ** 2)) + 1e-6))
    n = min(len(y) // 4, int(0.012 * VSR))
    y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n)
    return y.astype(np.float32)


def _brisk(a, rate):
    """The same voice, talking faster (pitch stays), and no hole longer than 0.09 s inside a clause."""
    from pedalboard import time_stretch
    n = int(0.02 * VSR)
    r = np.array([np.sqrt((a[i:i + n] ** 2).mean()) for i in range(0, max(n, len(a) - n + 1), n)])
    keep, run = [], 0
    for i, q in enumerate(r):
        run = run + 1 if q < r.max() * 0.03 else 0
        if run <= 6:
            keep.append(a[i * n:(i + 1) * n])
    a = np.concatenate(keep + [a[len(r) * n:]])
    return time_stretch(a[None].astype(np.float32), VSR, stretch_factor=rate, high_quality=True)[0]


def narrate(beats, lead=0.25, clips=None):
    """clips = folder of recorded clauses named BB_P.ogg (tools/voice_lab.py) to use instead of Kokoro.
    Speak every beat. Returns (audio at VSR, [(start, end, words with times)])."""
    sys.path.insert(0, str(ROOT))
    from pipeline import voice as V
    k = V._model()
    style = _style(k, VOICE)
    audio = [np.zeros(int(lead * VSR), np.float32)]
    t, out = lead, []
    for bi, b in enumerate(beats):
        say = b.get("say") or b["line"]
        cap_words = (b.get("cap") or b["line"]).split()
        start = t
        if b.get("hush"):                                     # a held silence before the line
            audio.append(np.zeros(int(b["hush"] * VSR), np.float32))
            t += b["hush"]
        if b.get("wait"):                                     # the picture first, then the line (the sound goes on, unlike hush)
            audio.append(np.zeros(int(b["wait"] * VSR), np.float32))
            t += b["wait"]
        pieces = [p.strip() for p in V.PIECE.findall(say) if p.strip()] or [say]
        clause_times = []
        for i, p in enumerate(pieces):
            if clips:
                a = _clip(Path(clips) / f"{bi:02d}_{i}.ogg") if any(ch.isalpha() for ch in p) else np.zeros(1, np.float32)
                if b.get("lift"):                             # a whisper that has to be heard at once: starts on its first sound, quiet parts up
                    a = a[int(np.argmax(np.abs(a) > np.abs(a).max() * 0.05)):]
                    a = np.tanh(a / np.abs(a).max() * b["lift"]) * 0.62
                if b.get("rate") and len(a) > 9:
                    a = _brisk(a, b["rate"])
            else:
                a, _ = k.create(V.to_phonemes(k, p), voice=style, speed=SPEED, lang="en-us", is_phonemes=True)
                a = V._trim(a.astype(np.float32))
            d = len(a) / VSR
            clause_times.append((t, t + d))
            audio.append(a)
            t += d
            gp = b.get("gap", min(V._end_pause(p), 0.3))
            gap = (gp[min(i, len(gp) - 1)] if isinstance(gp, (list, tuple)) else gp) if i < len(pieces) - 1 else b.get("pause", 0.16)
            audio.append(np.zeros(int(gap * VSR), np.float32))
            t += gap
        if t - start < b.get("min_dur", 0):                 # hold the scene (e.g. while the wheel spins)
            pad = b["min_dur"] - (t - start)
            audio.append(np.zeros(int(pad * VSR), np.float32))
            t += pad
        if b.get("ends_at"):                                  # this beat ends at a fixed moment of the video
            n = int(round(b["ends_at"] * VSR)) - sum(map(len, audio))
            if n < 0:
                audio[-1] = audio[-1][:n]
                assert len(audio[-1]) > 0, "the line is too long for this beat"
            else:
                audio.append(np.zeros(n, np.float32))
            t = b["ends_at"]
        def spread(ws, t0, t1):
            w = np.array([len(x) + 2 for x in ws], float)
            e = t0 + np.concatenate([[0], np.cumsum(w / w.sum())]) * (t1 - t0)
            return [(ws[i], float(e[i]), float(e[i + 1])) for i in range(len(ws))]
        caps = [p.split() for p in V.PIECE.findall(b.get("cap") or b["line"]) if p.strip()]
        if len(caps) == len(pieces) and sum(caps, []) == cap_words:           # each clause on its own clock, so pauses don't drift
            words = [w for ws, (t0, t1) in zip(caps, clause_times) for w in spread(ws, t0, t1)]
        else:
            words = spread(cap_words, clause_times[0][0], clause_times[-1][1])
        out.append((start, t, words))
    full = np.concatenate(audio) if clips else _deepen(np.concatenate(audio))
    full = full / max(1e-6, float(np.abs(full).max())) * 0.9
    return full, out


def load_music(path):
    """Decode any audio file to float stereo at SR."""
    import soundfile as sf, tempfile
    ff = os.environ.get("FFMPEG", "ffmpeg")
    with tempfile.TemporaryDirectory() as d:
        wav = Path(d) / "m.wav"
        subprocess.run([ff, "-v", "error", "-y", "-i", str(path), "-ac", "2", "-ar", str(SR), str(wav)], check=True)
        a, _ = sf.read(wav, dtype="float32")
    return a


def chunks(words, key, max_words=3, max_chars=15):
    """Caption groups of a few words; each word marked if it is part of the key phrase."""
    norm = lambda w: w.strip('.,!?"').lower()
    ks, ws = [norm(k) for k in (key or "").split()], [norm(w[0]) for w in words]
    at = next((i for i in range(len(ws) - len(ks) + 1) if ks and ws[i:i + len(ks)] == ks), None)      # the phrase itself, not every "a" or "it" in the line
    hot = {id(w) for w in words[at:at + len(ks)]} if at is not None else {id(w) for w, n in zip(words, ws) if n in ks}
    groups, cur = [], []
    for wd in words:
        cur.append(wd)
        txt = " ".join(x[0] for x in cur)
        if len(cur) >= max_words or len(txt) >= max_chars or wd[0][-1] in ".,?!":
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    return [([(x[0], id(x) in hot) for x in g], g[0][1], g[-1][2]) for g in groups]


# ------------------------------------------------------------------ sound
def _env(n, a=0.01, r=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(r, 1e-4))


def _lp(x, k):
    if k <= 1:
        return x
    return np.convolve(x, np.ones(k) / k, mode="same")


def sfx(name, rnd):
    if name == "whoosh":
        n = int(0.4 * SR)
        x = _lp(rnd.standard_normal(n), 6) * np.sin(np.linspace(0, math.pi, n)) ** 2
        return x * 0.22
    if name == "pop":
        n = int(0.09 * SR)
        f = np.linspace(700, 300, n)
        return np.sin(2 * math.pi * np.cumsum(f) / SR) * _env(n, 0.002, 0.03) * 0.3
    if name == "stamp":
        n = int(0.5 * SR)
        x = np.sin(2 * math.pi * 70 * np.arange(n) / SR) * _env(n, 0.002, 0.12)
        return (x + _lp(rnd.standard_normal(n), 3) * _env(n, 0.001, 0.03) * 0.6) * 0.55
    if name == "boom":
        n = int(1.8 * SR)
        x = np.sin(2 * math.pi * 48 * np.arange(n) / SR) * _env(n, 0.005, 0.5)
        return (x + _lp(rnd.standard_normal(n), 40) * _env(n, 0.002, 0.4) * 2) * 0.6
    if name == "water":
        n = int(2.6 * SR)
        x = _lp(rnd.standard_normal(n), 10) * np.minimum(1, np.arange(n) / (0.1 * SR)) * np.linspace(1, 0.3, n)
        return x * 0.35
    if name == "alarm":
        n = int(1.4 * SR)
        tt = np.arange(n) / SR
        f = np.where((tt * 4).astype(int) % 2 == 0, 880, 660)
        return np.sin(2 * math.pi * np.cumsum(f) / SR) * 0.12 * (np.clip(np.sin(math.pi * tt / tt[-1]), 0, 1) ** 0.3)
    if name == "tick":
        n = int(1.5 * SR)
        x = np.zeros(n)
        for k in range(3):
            i = int(k * 0.5 * SR)
            m = int(0.02 * SR)
            x[i:i + m] += np.sin(2 * math.pi * 2400 * np.arange(m) / SR) * _env(m, 0.0005, 0.004)
        return x * 0.4
    if name == "click":
        n = int(0.03 * SR)
        return (np.sin(2 * math.pi * 1800 * np.arange(n) / SR) * 0.5 + _lp(rnd.standard_normal(n), 2) * 0.5) * _env(n, 0.0005, 0.006) * 0.5
    if name == "ding":
        n = int(1.2 * SR)
        tt = np.arange(n) / SR
        return (np.sin(2 * math.pi * 1318 * tt) + 0.5 * np.sin(2 * math.pi * 1976 * tt)) * _env(n, 0.002, 0.35) * 0.18
    if name == "ping":
        n = int(2.2 * SR)
        return np.sin(2 * math.pi * 1250 * np.arange(n) / SR) * _env(n, 0.003, 0.5) * 0.2
    return np.zeros(1)


def music_bed(dur, rnd, root=45):
    """Quiet, tense underscore: a minor drone, a slow pulse and a few high notes."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f0 = 440 * 2 ** ((root - 69) / 12)
    drone = sum(np.sin(2 * math.pi * f0 * m * t + p) * a for m, a, p in ((1, 0.5, 0), (1.5, 0.22, 1), (2, 0.18, 2), (3, 0.06, 0.5)))
    drone *= 0.6 + 0.4 * np.sin(2 * math.pi * 0.07 * t)
    pulse = np.zeros(n)
    beat = 60 / 76
    for k in range(int(dur / beat)):
        i = int(k * beat * SR)
        m = min(n - i, int(0.35 * SR))
        pulse[i:i + m] += np.sin(2 * math.pi * f0 / 2 * np.arange(m) / SR) * _env(m, 0.005, 0.12) * (1 if k % 2 == 0 else 0.6)
    bell = np.zeros(n)
    scale = [0, 3, 7, 10, 12, 15]
    for k in range(int(dur / (beat * 4))):
        i = int(k * beat * 4 * SR)
        m = min(n - i, int(2.5 * SR))
        f = f0 * 4 * 2 ** (rnd.choice(scale) / 12)
        bell[i:i + m] += np.sin(2 * math.pi * f * np.arange(m) / SR) * _env(m, 0.01, 0.9)
    x = drone * 0.5 + pulse * 0.8 + bell * 0.18
    fade = np.minimum(1, np.minimum(t / 1.5, (dur - t) / 2.0))
    return x / np.abs(x).max() * 0.16 * fade


def dark_bed(dur, rnd, root=38):
    """Original eerie underscore: low minor drone with slow swells, a heartbeat pulse and sparse music-box notes."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f0 = 440 * 2 ** ((root - 69) / 12)
    swell = 0.55 + 0.45 * np.sin(2 * math.pi * 0.045 * t - 1.2)
    drone = sum(np.sin(2 * math.pi * f0 * m * t + 0.3 * np.sin(2 * math.pi * 0.11 * t * m)) * a
                for m, a in ((1, 0.55), (1.189, 0.18), (1.498, 0.22), (2, 0.14), (2.997, 0.05)))
    drone *= swell
    hb = np.zeros(n)
    beat = 60 / 58
    for k in range(int(dur / beat)):
        for off, amp in ((0.0, 1.0), (0.24, 0.6)):
            i = int((k * beat + off) * SR)
            m = min(n - i, int(0.3 * SR))
            if m > 0:
                hb[i:i + m] += np.sin(2 * math.pi * 52 * np.arange(m) / SR) * _env(m, 0.004, 0.09) * amp
    box = np.zeros(n)
    notes = [0, 3, 7, 8, 12, 15, 14, 10]
    step = beat * 3
    for k in range(int(dur / step)):
        if rnd.random() < 0.35:
            continue
        i = int(k * step * SR)
        m = min(n - i, int(3.0 * SR))
        f = f0 * 8 * 2 ** (notes[k % len(notes)] / 12)
        tt = np.arange(m) / SR
        box[i:i + m] += (np.sin(2 * math.pi * f * tt) + 0.3 * np.sin(2 * math.pi * f * 2.01 * tt)) * _env(m, 0.002, 0.7)
    x = drone * 0.55 + hb * 0.5 + box * 0.12
    fade = np.minimum(1, np.minimum(t / 2.0, (dur - t) / 2.5))
    return (x / np.abs(x).max() * 0.22 * fade).astype(np.float32)


# ------------------------------------------------------------------ drawing
def _grain(seed=1):
    rnd = np.random.default_rng(seed)
    g = (rnd.random((H // 2, W // 2)) * 255).astype(np.uint8)
    import cv2
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
    a = np.full((H, W), 14, np.uint8)
    rgba = np.dstack([g, g, g, a])
    rgba[..., :3] = (rgba[..., :3].astype(np.uint16) * 14 // 255).astype(np.uint8)   # premultiplied
    surf = cairo.ImageSurface.create_for_data(memoryview(bytearray(rgba.tobytes())), cairo.FORMAT_ARGB32, W, H, W * 4)
    return surf


def draw_tag(ctx, lines, t):
    if not lines:
        return
    u = K.ease_out_back(t / 0.4)
    ctx.save()
    ctx.translate(540, 300)
    ctx.rotate(-0.025)
    ctx.translate(0, -260 * (1 - u))
    w1 = K.text_width(ctx, lines[0], 52, "Courier Prime")
    w2 = K.text_width(ctx, lines[1], 40, "Courier Prime") if len(lines) > 1 else 0
    w = max(w1, w2) + 150
    h = 150 if len(lines) > 1 else 100
    K.rrect(ctx, -w / 2 + 8, -h / 2 + 10, w, h, 14)
    K.paint(ctx, "#000000", 0, alpha=0.3)
    K.rrect(ctx, -w / 2, -h / 2, w, h, 14)
    K.paint(ctx, "#F4ECD8", 6)
    ctx.set_dash([10, 10])
    K.line(ctx, [(-w / 2 + 50, -h / 2 + 12), (-w / 2 + 50, h / 2 - 12)], "#B3261E", 4)
    ctx.set_dash([])
    if len(lines) > 1:
        K.text(ctx, lines[0], 25, -8, 52, K.INK, "Courier Prime")
        K.text(ctx, lines[1], 25, 46, 40, "#B3261E", "Courier Prime")
    else:
        K.text(ctx, lines[0], 25, 16, 52, K.INK, "Courier Prime")
    ctx.restore()


def draw_title(ctx, series, title, t, color="#B3261E"):
    u = K.ease_out_back(t / 0.3)
    s = 1.6 - 0.6 * u
    ctx.save()
    ctx.translate(540, 960)
    ctx.rotate(-0.05)
    ctx.scale(s, s)
    w = max(K.text_width(ctx, title, 110, "Lilita One", False), K.text_width(ctx, series, 60, "Lilita One", False)) + 90
    K.rrect(ctx, -w / 2, -150, w, 270, 20)
    K.paint(ctx, color, 9, alpha=min(1, t / 0.12))
    K.text(ctx, series, 0, -60, 60, "#F4ECD8", "Lilita One", bold=False, alpha=min(1, t / 0.12))
    K.text(ctx, title, 0, 70, 110, "#FFFFFF", "Lilita One", bold=False, alpha=min(1, t / 0.12))
    ctx.restore()


def draw_caption(ctx, group, t, accent=YELLOW):
    words, start, _ = group
    u = K.ease_out_back((t - start) / 0.16)
    size = 104
    gap = 26
    widths = [K.text_width(ctx, w.upper(), size, "Lilita One", False) for w, _ in words]
    total = sum(widths) + gap * (len(words) - 1)
    scale = min(1.0, 940 / total)
    ctx.save()
    ctx.translate(540, 1440)
    ctx.scale(scale * (0.85 + 0.15 * u), scale * (0.85 + 0.15 * u))
    x = -total / 2
    for (w, hot), ww in zip(words, widths):
        if hot:
            K.rrect(ctx, x - 14, -96, ww + 28, 124, 16)
            K.paint(ctx, accent, 8)
            K.text(ctx, w.upper(), x, 0, size, K.INK, "Lilita One", bold=False, align="left")
        else:
            K.text(ctx, w.upper(), x, 0, size, "#FFFFFF", "Lilita One", bold=False, align="left", outline=18)
        x += ww + gap
    ctx.restore()


def camera(ctx, kind, t, dur, seed):
    z, dx, dy = 1.0, 0.0, 0.0
    u = t / max(dur, 0.1)
    if kind == "push":
        z = 1.0 + 0.08 * K.ease(u)
    elif kind == "pull":
        z = 1.1 - 0.1 * K.ease(u)
    elif kind == "pan_right":
        z, dx = 1.08, 50 - 100 * K.ease(u)
    elif kind == "pan_left":
        z, dx = 1.08, -50 + 100 * K.ease(u)
    elif kind == "shake":
        z = 1.06
        amp = 22 * math.exp(-t * 1.2)
        dx, dy = math.sin(t * 47 + seed) * amp, math.cos(t * 39 + seed) * amp
    else:
        z = 1.0 + 0.025 * u
    z += 0.04 * math.exp(-t * 14)                          # a small punch on every cut
    ctx.translate(540 + dx, 900 + dy)
    ctx.scale(z, z)
    ctx.translate(-540, -900)


def draw_scene(ctx, script, beat, t, dur, idx):
    cast = script["cast"]
    bg = dict(beat["bg"])
    ctx.save()
    camera(ctx, beat.get("camera", "still"), t, dur, idx)
    S.BACKGROUNDS[bg.pop("type")](ctx, t, **bg)
    items = [("prop", p) for p in beat.get("props", []) if not p.get("front")]
    items += [("char", c) for c in beat.get("chars", [])]
    items += [("prop", p) for p in beat.get("props", []) if p.get("front")]
    for kind, it in items:
        at = it.get("at", 0.0)
        tl = t - at
        if tl < 0:
            continue
        if kind == "prop":
            p = {k: v for k, v in it.items() if k not in ("type", "at", "front")}
            S.PROPS[it["type"]](ctx, tl, **p)
        else:
            c = dict(cast.get(it.get("id"), {}))
            c.update({k: v for k, v in it.items() if k not in ("id", "x", "y", "scale", "face", "expr", "pose", "enter", "at")})
            x, y, sc = it.get("x", 540), it.get("y", S.GROUND), it.get("scale", 1.0)
            enter = it.get("enter", "pop")
            if enter == "pop":
                sc *= K.ease_out_back(tl / 0.35)
            elif enter == "slide_l":
                x = -300 + (x + 300) * K.ease(tl / 0.45)
            elif enter == "slide_r":
                x = W + 300 - (W + 300 - x) * K.ease(tl / 0.45)
            if sc > 0.01:
                K.person(ctx, c, x, y, sc, it.get("face", 1), it.get("expr", "neutral"), it.get("pose", "down"), t=tl,
                         seed=hash(it.get("id", "")) % 7)
    ctx.restore()


def grade_dark(ctx):
    """Cold, dim look: multiply by a steel blue and darken the edges hard."""
    ctx.save()
    ctx.set_operator(cairo.OPERATOR_MULTIPLY)
    ctx.set_source_rgb(0.72, 0.78, 0.86)
    ctx.paint()
    ctx.restore()
    g = cairo.RadialGradient(540, 900, 380, 540, 900, 1150)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0.02, 0.03, 0.06, 0.6)
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g)
    ctx.fill()


def vignette(ctx):
    g = cairo.RadialGradient(540, 900, 500, 540, 900, 1250)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.45)
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g)
    ctx.fill()


def frame(ctx, script, timeline, groups, i, grain, title_at):
    t = i / FPS
    bi = max(0, min(len(timeline) - 1, next((k for k, (s, e, _) in enumerate(timeline) if t < e), len(timeline) - 1)))
    s, e, _ = timeline[bi]
    beat = script["beats"][bi]
    draw_scene(ctx, script, beat, max(0.0, t - s), e - s, bi)
    if script.get("mood") == "dark" and not beat.get("no_grade"):
        grade_dark(ctx)
    vignette(ctx)
    ctx.set_source_surface(grain, 0, 0)
    ctx.paint()
    # tag: the most recent beat that set one
    tag_bi = max((k for k in range(bi + 1) if "tag" in script["beats"][k]), default=None)
    if tag_bi is not None and script["beats"][tag_bi]["tag"]:                                # the opening tag is already up on the first frame
        draw_tag(ctx, script["beats"][tag_bi]["tag"], t - timeline[tag_bi][0] + (5 if tag_bi == 0 else 0))
    if title_at is not None and title_at[0] <= t < title_at[1]:
        draw_title(ctx, script.get("series", "YOUR LIFE AS"), script["title"], t - title_at[0],
                   script.get("title_color", "#B3261E"))
    g = next((g for g in groups[bi] if g[1] <= t + 0.04 and t < g[2] + 0.25), None)
    if g is None:
        past = [g for g in groups[bi] if g[1] <= t]
        g = past[-1] if past else (groups[0][0] if bi == 0 and groups[0] else None)   # first words show from frame 1
    if g:
        draw_caption(ctx, g, t, script.get("accent", YELLOW))


def render(script_path, out_mp4, stills=None):
    script = json.loads(Path(script_path).read_text())
    beats = script["beats"]
    rnd = np.random.default_rng(7)
    if stills:
        timeline, t = [], 0.4
        for b in beats:
            d = max(1.6, len((b.get("say") or b["line"]).split()) * 0.36)
            words = (b.get("cap") or b["line"]).split()
            per = d / max(1, len(words))
            timeline.append((t, t + d, [(w, t + k * per, t + (k + 1) * per) for k, w in enumerate(words)]))
            t += d
        audio = None
    else:
        audio, timeline = narrate(beats)
    groups = [chunks(words, b.get("key")) for (s, e, words), b in zip(timeline, beats)]
    tb = next((k for k, b in enumerate(beats) if b.get("title_stamp")), None)
    title_at = (timeline[tb][0], timeline[tb][1]) if tb is not None else None
    grain = _grain()
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    total = timeline[-1][1] + 0.8
    if stills:
        d = Path(stills)
        d.mkdir(parents=True, exist_ok=True)
        for k, (s, e, _) in enumerate(timeline):
            frame(ctx, script, timeline, groups, int((s + (e - s) * 0.7) * FPS), grain, title_at)
            surf.write_to_png(str(d / f"beat{k:02d}.png"))
        return d
    # sound: voice + effects + music, stereo at SR
    from scipy.signal import resample_poly
    voice = resample_poly(audio, 147, 80).astype(np.float32)          # 24k -> 44.1k
    n = int(total * SR)
    vo = np.zeros(n, np.float32)
    vo[:min(n, len(voice))] = voice[:n]
    fx = np.zeros(n, np.float32)
    def put(x, t0, gain=1.0):
        i0 = int(max(0.0, t0) * SR)
        m = min(len(x), n - i0)
        if m > 0:
            fx[i0:i0 + m] += x[:m] * gain
    for k, ((s, e, _), b) in enumerate(zip(timeline, beats)):
        names = list(b.get("sfx", []))
        if k > 0 and b["bg"]["type"] != beats[k - 1]["bg"]["type"]:
            names.append("whoosh")
        for nm in names:
            put(sfx(nm, rnd), s - (0.12 if nm == "whoosh" else 0))
        for pr in b.get("props", []):
            if pr["type"] == "wheel" and not pr.get("landed"):
                spec = dict(pr, n=len(pr["labels"]))
                spec.pop("type", None)
                for tk in S.wheel_ticks(**{kk: spec[kk] for kk in ("n", "target") }, spin=pr.get("spin", 3.4), turns=pr.get("turns", 4)):
                    put(sfx("click", rnd), s + pr.get("at", 0) + tk, 1.8)
                put(sfx("ding", rnd), s + pr.get("at", 0) + pr.get("spin", 3.4))
    mix = np.stack([vo + fx, vo + fx], axis=1)
    mus = script.get("music")
    if mus and mus.get("synth"):
        mix += (dark_bed(total + 1, rnd)[:n] * 10 ** (mus.get("gain_db", 0) / 20))[:, None]
        mus = None
    if mus:
        m = load_music(ROOT / mus["file"]) if not Path(mus["file"]).is_absolute() else load_music(mus["file"])
        db = next((k for k, b in enumerate(beats) if b.get("drop")), None)
        off = mus.get("drop", 0.0) - (timeline[db][0] if db is not None else 0.0)    # music time at video t=0
        i0 = int(off * SR)
        seg = m[max(0, i0):max(0, i0) + n]
        if i0 < 0:
            seg = np.concatenate([np.zeros((-i0, 2), np.float32), m[:n + i0]])
        seg = np.pad(seg, ((0, max(0, n - len(seg))), (0, 0)))[:n]
        env = np.convolve(np.abs(vo), np.ones(int(0.08 * SR)) / int(0.08 * SR), mode="same")
        talk = env > 0.02
        v_rms = float(np.sqrt(np.mean(vo[talk] ** 2))) if talk.any() else 0.1
        pre = int(timeline[db][0] * SR) if db is not None else 0
        body = seg[pre:] if len(seg) > pre + SR else seg
        m_rms = float(np.sqrt(np.mean(body ** 2))) + 1e-6
        # music sits a few dB under the voice (reference TikToks keep it loud), dipping 3 dB more while he talks
        g = v_rms / m_rms * 10 ** (mus.get("level_db", -4) / 20)
        duck = 1.0 - (1 - 10 ** (-3 / 20)) * np.clip(env / 0.05, 0, 1)
        tt = np.arange(n) / SR
        fade = np.clip((total - tt) / 2.0, 0, 1) * np.clip(tt / 0.3, 0, 1)
        if db is not None:                                  # the quieter intro before the drop comes up a bit
            boost = np.ones(n)
            boost[:pre] = 10 ** (mus.get("pre_gain_db", 6) / 20)
            g = g * boost
        mix += seg * (g * duck * fade)[:, None]
    from pedalboard import Pedalboard, Limiter
    mix = Pedalboard([Limiter(threshold_db=-1.0)])(mix.T.astype(np.float32), SR).T
    import soundfile as sf
    out_mp4 = Path(out_mp4)
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    wav = out_mp4.with_suffix(".wav")
    sf.write(wav, mix, SR)
    ff = os.environ.get("FFMPEG", "ffmpeg")
    p = subprocess.Popen([ff, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out_mp4)], stdin=subprocess.PIPE)
    for i in range(int(total * FPS)):
        frame(ctx, script, timeline, groups, i, grain, title_at)
        surf.flush()
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    p.wait()
    return out_mp4


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--stills" in a:
        print(render(a[0], None, stills=a[a.index("--stills") + 1]))
    else:
        print(render(a[0], a[1]))
