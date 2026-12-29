"""Sound for the scary-history channel, built from real recordings (yourlife/sfx, CC0) slowed far down in a big dark room.

No pitch sweeps, whistles, twangs, dings or whooshes: those sound like a cartoon. Two mixes of the elevator:
  A "violent": screaming metal and wind, dead silence for an instant, then a huge crash
  B "quiet":   almost nothing: breathing air, a groaning cable, whispers, one dull hit
Pick with DREAD=A|B.
"""
import os
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, resample, sosfilt

SR = 44100
DIR = Path(__file__).parent / "sfx"
MIX = os.environ.get("DREAD", "A")
SCREAM = os.environ.get("SCREAM", "fall")                     # raw = short torn shriek, fall = long falling scream


@lru_cache(None)
def raw(name):
    return sf.read(DIR / f"{name}.ogg", dtype="float32")[0]


@lru_cache(None)
def tape(name, speed=1.0):
    """Play a recording at another tape speed (0.25 = two octaves down and four times as long)."""
    y = raw(name)
    y = resample(y, int(len(y) / speed)).astype(np.float32)
    return y / (np.abs(y).max() + 1e-9)


def filt(x, lo=None, hi=None):
    if lo:
        x = sosfilt(butter(2, lo, "high", fs=SR, output="sos"), x)
    if hi:
        x = sosfilt(butter(2, hi, "low", fs=SR, output="sos"), x)
    return x.astype(np.float32)


def env(n, a, r):
    t = np.arange(n) / SR
    return (np.minimum(1, t / max(a, 1e-4)) * np.minimum(1, (n / SR - t) / max(r, 1e-4))).astype(np.float32)


def fit(x, d):
    n = int(d * SR)
    return np.tile(x, n // len(x) + 1)[:n]


def room(x, wet=0.5, size=0.95, tail=3.0, damp=0.55):
    """A concrete shaft. Returns stereo."""
    from pedalboard import Pedalboard, Reverb
    s = np.stack([np.pad(x, (0, int(tail * SR)))] * 2)
    return Pedalboard([Reverb(room_size=size, damping=damp, wet_level=wet, dry_level=1 - wet * 0.6, width=1.0)])(s, SR).T


def add(dst, x, at, k=1.0):
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    i = int(max(0, at) * SR)
    m = min(len(dst) - i, len(x))
    if m > 0:
        dst[i:i + m] += x[:m] * k


def lv(x, db):
    """Scale so the loudest tenth of a second sits at `db` (dBFS rms). Contrast is what scares: keep the numbers far apart."""
    m = x if x.ndim == 1 else x.mean(1)
    w = int(0.1 * SR)
    e = np.sqrt(np.convolve(m ** 2, np.ones(w) / w, "same")[::200].max() + 1e-12)
    return x * (10 ** (db / 20) / e)


@lru_cache(None)
def whisper(text, seed=1):
    """The narrator with his voice taken out: only breath, shaped like the words."""
    import librosa
    from . import video as YV
    y, _ = YV.narrate([dict(line=text, pause=0.05)], lead=0.0)
    y = librosa.resample(y.astype(np.float32), orig_sr=YV.VSR, target_sr=22050)
    n, h, p = 512, 128, 20
    r = np.random.default_rng(seed)
    out = np.zeros(len(y) + n, np.float32)
    w = np.hanning(n).astype(np.float32)
    for i in range(0, len(y) - n, h):
        f = y[i:i + n] * w
        e = float(np.sqrt((f ** 2).mean()))
        if e < 1e-3:
            continue
        a = librosa.lpc(f + 1e-6 * r.normal(size=n), order=p)
        z = sosfilt(np.array([[1, 0, 0, 1, 0, 0]], float), r.normal(size=n))
        from scipy.signal import lfilter
        z = lfilter([1], a, z)
        out[i:i + n] += (z / (np.sqrt((z ** 2).mean()) + 1e-9) * e).astype(np.float32) * w
    out = filt(librosa.resample(out, orig_sr=22050, target_sr=SR), lo=350)
    return out / (np.abs(out).max() + 1e-9)


def groan(which="knife_a", speed=0.2, d=3.0):
    x = filt(fit(tape(which, speed), d), lo=45, hi=2600)
    x = x / (np.abs(x).max() + 1e-9)
    return x * env(len(x), 0.35 * d, 0.45 * d)


def elevator(d, snap, stop, open_, lunge, mix=None):
    """The whole opening, `d` seconds, stereo."""
    mix = mix or MIX
    o = np.zeros((int((d + 4.5) * SR), 2), np.float32)
    n = lambda s: int(s * SR)
    fall = stop - snap
    # the cabin before anything happens
    A = mix == "A"
    tone = filt(fit(tape("ac", 0.6), stop + 0.02) + 0.5 * fit(tape("fan", 0.7), stop + 0.02), hi=420)
    add(o, lv(tone * env(len(tone), 0.01, 0.03), -27 if A else -33), 0)
    add(o, lv(room(groan("saw_a", 0.22, 1.1), 0.5, tail=0.6), -24 if A else -23), 0.0)
    m = n(fall - 0.10)
    u = np.linspace(0, 1, m, dtype=np.float32)
    if A:
        sn = np.zeros(n(1.6), np.float32)
        for nm, sp, k in (("bang", 0.7, 0.9), ("snap", 0.8, 0.5), ("chain", 0.55, 0.5), ("metal_slam", 0.7, 0.8)):
            y = tape(nm, sp)[:len(sn)]
            sn[:len(y)] += y * k
        add(o, lv(room(sn * env(len(sn), 0.0005, 0.6), 0.3, tail=0.2), -10)[:n(fall - 0.10)], snap)
        rush = filt(fit(tape("wind", 1.0)[SR * 9:], fall), lo=90)[:m] + 0.9 * filt(fit(tape("train", 0.62), fall), lo=60, hi=3500)[:m] + 0.7 * filt(fit(tape("thunder", 0.8), fall), hi=900)[:m]
        metal = filt(fit(tape("knife_b", 0.30), fall), lo=120, hi=4200)[:m] + 0.8 * filt(fit(tape("knife_c", 0.19), fall), lo=70, hi=3000)[:m]
        rattle = fit(tape("nails", 0.7), fall)[:m] + fit(tape("rummage", 0.8), fall)[:m]
        x = np.tanh((rush * (0.25 + 0.9 * u) + metal / (np.abs(metal).max() + 1e-9) * (0.2 + 1.0 * u) + 0.5 * rattle * u) * 1.5) * (0.16 + 0.84 * u ** 2.2)
        x[-n(0.004):] *= np.linspace(1, 0, n(0.004))
        add(o, lv(x, -13), snap + 0.02)                    # cut dead 0.08 s before the bottom
        hit = [("slam", 0.6, 1.0, 0), ("metal_slam", 0.42, 1.0, 0), ("low_blast", 0.85, 1.0, 0), ("cine_slam", 0.8, 0.9, 0), ("metal_sheet", 0.36, 0.55, 0.01),
               ("debris", 0.55, 0.5, 0.10), ("metal_fall", 0.6, 0.28, 0.32)]
    else:
        add(o, lv(room(tape("thunk", 0.5), 0.35, tail=0.3), -20)[:n(fall - 0.10)], snap)
        x = filt(fit(tape("vent", 0.8), fall), hi=700)[:m] * (0.3 + 1.1 * u) + 0.9 * filt(fit(tape("knife_c", 0.15), fall), lo=50, hi=1500)[:m] * u
        x[-n(0.004):] *= np.linspace(1, 0, n(0.004))
        add(o, lv(np.tanh(x) * (0.2 + 0.8 * u ** 2), -21), snap + 0.02)
        hit = [("cine_drum", 0.7, 1.0, 0), ("wood_slam", 0.4, 0.9, 0), ("low_blast", 0.6, 0.7, 0)]
    o[n(stop - 0.08):] = 0                                   # nothing at all, for one held breath
    b = np.zeros(n(4.0), np.float32)
    for nm, sp, k, at in hit:
        y = tape(nm, sp)
        i = n(at)
        q = min(len(b) - i, len(y))
        b[i:i + q] += y[:q] * k
    tb = np.arange(len(b)) / SR
    b = np.tanh(b * 1.4) * (0.10 + 0.90 * np.exp(-tb / 0.30)) * np.exp(-tb / 1.1)      # huge, then gone: the quiet after it is the scary part
    h = room(b, 0.30, size=0.85, tail=1.5)
    add(o, lv(h, -3.0 if A else -8), stop)
    # darkness: something whispers, then the light comes back on
    add(o, lv(room(whisper("get off. get off. get off here."), 0.5), -27 if A else -21), stop + 0.16)
    add(o, lv(room(tape("thunk", 0.62), 0.3, tail=0.8), -21), stop + 0.30)
    # doors: a drawer and a knife, dragged very slowly
    dr = filt(tape("drawer", 0.42)[n(0.5):n(2.0)], lo=40, hi=2600)
    add(o, lv(room(dr * env(len(dr), 0.03, 0.5), 0.4), -21), open_ - 0.04)
    add(o, lv(room(groan("knife_a", 0.17, max(1.2, lunge - open_ + 0.3)), 0.55), -23 if A else -25), open_)
    # a woman, somewhere down that hallway, the moment the doors crack open (noir.py keeps her under the narrator)
    y = filt(tape("scream_raw", 0.80) if SCREAM == "raw" else tape("scream_fall", 0.92), lo=250, hi=7000)
    y = np.tanh(1.6 * y / np.abs(y).max()) * env(len(y), 0.012, 0.25)
    add(o, lv(room(y, 0.42, size=0.9, tail=2.2, damp=0.4), -12.0), open_ + 0.02)
    # the recorded riser peaks as the camera lunges
    r = raw("riser_hit")
    pk = int(np.abs(r).argmax())
    lead = min(pk, n(max(0.4, lunge - open_)))
    r = r[pk - lead:pk + n(1.6)].copy()
    r[:n(0.25)] *= np.linspace(0, 1, n(0.25))
    add(o, lv(room(r * env(len(r), 0.01, 0.9), 0.3, tail=1.2), -10 if A else -16), lunge - lead / SR)
    return o


LEVEL = {"hit": -11, "slam": -10, "groan": -23, "groan2": -23, "creak": -23, "drag": -24, "thunder": -20, "drops": -26, "engine": -24, "whisper": -26,
         "gong": -11, "gong_soft": -17, "scrape": -20, "rub": -20, "rub2": -20, "bow": -23, "door": -15}


def one(name):
    return lv(_one(name), LEVEL[name.split(':')[0]])


def _one(name):
    """Single accents for story scenes (stereo)."""
    if name == "hit":
        return room(np.tanh(1.2 * tape("cine_drum", 0.6)), 0.45)
    if name == "slam":
        return room(np.tanh(1.2 * tape("wood_slam", 0.42)), 0.5)
    if name == "groan":
        return room(groan("knife_b", 0.16, 3.2), 0.6)
    if name == "groan2":
        return room(groan("saw_a", 0.2, 3.4), 0.6)
    if name == "creak":
        return room(filt(tape("creak", 0.38), lo=60, hi=3000), 0.55)
    if name == "drag":
        return room(filt(tape("drawer", 0.35)[SR // 2:SR * 3], hi=2200), 0.45)
    if name == "thunder":
        return room(tape("thunder_mat", 0.9)[SR * 3:SR * 9], 0.3)
    if name == "drops":
        return room(tape("drops", 0.6)[:SR * 5], 0.6)
    if name == "engine":
        x = filt(fit(tape("train", 0.4), 4.0) + fit(tape("ac", 0.8), 4.0), hi=900)
        return room(x * env(len(x), 0.4, 0.8), 0.25)
    if name.startswith("whisper:"):
        return room(whisper(name[8:]), 0.6)
    if name == "gong":                                       # orchestra recordings, slowed: huge and far away
        return room(tape("gong", 0.62)[:SR * 9] * env(min(SR * 9, len(tape("gong", 0.62))), 0.002, 4.0), 0.45)
    if name == "gong_soft":
        return room(tape("gong_soft", 0.55)[:SR * 9] * env(min(SR * 9, len(tape("gong_soft", 0.55))), 0.004, 4.0), 0.5)
    if name == "door":
        return room(filt(tape("metal_slam", 0.62), lo=50, hi=4500), 0.4)
    if name == "scrape":
        return room(tape("gong_scrape", 0.6), 0.6)
    if name in ("rub", "rub2"):                              # a drum skin rubbed until it moans
        return room(filt(tape("drum_rub_a" if name == "rub" else "drum_rub_b", 0.55), lo=60, hi=3500), 0.6)
    if name == "bow":
        return room(filt(tape("cymbal_bow", 0.5), lo=120, hi=5000), 0.65)
    raise KeyError(name)


def bed(d, start=0.0):
    """Room tone for the whole video: two recorded ambiences and wind, slowed, low, breathing in and out."""
    n = int(d * SR)
    t = np.arange(n) / SR
    a = fit(tape("eerie", 0.75), d) * 0.55 + fit(tape("ominous", 0.6), d) * 0.55 * (0.6 + 0.4 * np.sin(2 * np.pi * t / 17))
    w = filt(fit(tape("wind", 0.6), d), lo=120, hi=2200) * 0.22 * (0.5 + 0.5 * np.sin(2 * np.pi * t / 11 + 2))
    k = np.clip((t - start) / 2.0, 0, 1) * np.clip((d - t) / 1.5, 0, 1)
    m = int(0.011 * SR)                                      # slight left/right offset for width
    x = (a + w) * k
    return lv(np.stack([x, np.roll(x, m)], 1).astype(np.float32), -33)


def breath(y, sr, keep=0.12, seed=3):
    """A real whisper made from a recording: the shape of every sound stays, the vocal cords are replaced by air. keep = how much voice is left under it."""
    import librosa
    from scipy.signal import lfilter
    y = librosa.resample(y.astype(np.float32), orig_sr=sr, target_sr=24000)
    y = np.pad(y / (np.abs(y).max() + 1e-9), 600)
    pre = np.append(y[0], y[1:] - 0.94 * y[:-1])              # flatten the tilt of the voice first, so the formants come out clean
    n, h, p = 600, 120, 26
    r = np.random.default_rng(seed)
    air = r.normal(size=len(y) + n)
    out, wt = np.zeros(len(y) + n), np.zeros(len(y) + n)
    w = np.hanning(n)
    for i in range(0, len(y) - n, h):
        f = pre[i:i + n] * w
        e = float(np.sqrt((f ** 2).mean()))
        if e > 2e-4:
            a = librosa.lpc(f + 1e-6 * r.normal(size=n), order=p)
            a = a * 0.985 ** np.arange(p + 1)                 # slightly wider formants, no ringing
            z = lfilter([1], a, air[max(0, i - 200):i + n])[-n:]
            out[i:i + n] += z / (np.sqrt((z ** 2).mean()) + 1e-9) * e * w
        wt[i:i + n] += w
    out = out[:len(y)] / np.maximum(wt[:len(y)], 0.5)
    out = lfilter([1], [1, -0.45], out)                       # a little of the tilt back: whispers are bright
    x = filt(librosa.resample(out.astype(np.float32), orig_sr=24000, target_sr=SR), lo=220, hi=9500)
    v = librosa.resample(y, orig_sr=24000, target_sr=SR)[:len(x)]
    x = x[:len(v)]
    x = x / np.sqrt((x ** 2).mean()); v = v / np.sqrt((v ** 2).mean())
    x = x * (1 - keep) + v * keep
    return (x / np.abs(x).max()).astype(np.float32)


def air(y, sr, low=-14.0, high=5.0, seed=5):
    """A true whisper of a recording: WORLD takes his voice apart, the vocal cords are left out completely, and air goes through the same mouth. -> 24 kHz
    low/high: dB below 500 Hz / above 2 kHz (whispers have hardly any bass)."""
    import librosa
    import pyworld as pw
    y = librosa.resample(np.asarray(y, np.float32), orig_sr=sr, target_sr=24000).astype(np.float64)
    f0, tt = pw.harvest(y, 24000, f0_floor=55, f0_ceil=400, frame_period=5.0)
    f0 = pw.stonemask(y, f0, tt, 24000)
    sp = pw.cheaptrick(y, f0, tt, 24000, f0_floor=55)
    f = np.linspace(0, 12000, sp.shape[1])
    sp = sp * 10 ** (np.interp(f, [0, 150, 500, 900, 2000, 6000, 12000], [low - 14, low, low * 0.45, 0, high, high, high - 6]) / 10)
    np.random.seed(seed)
    x = pw.synthesize(np.zeros_like(f0), sp, np.ones_like(sp), 24000, 5.0)
    return (x / np.abs(x).max()).astype(np.float32)
