"""Original eerie music for the scary-history channel, played on recorded instruments (CC0, yourlife/sfx).

  cello: two sick-sounding cellos: a low drone, a slow falling lament, sour half-step clusters when things go wrong
  piano: a broken piano at the wrong speed, a breath-like choir and the same low cello underneath
Pick with SCORE=cello|piano|none. Every beat of an episode can push the music up or down with music=dB.
"""
import os

import numpy as np

from .dread import SR, add, env, filt, fit, lv, raw, room

SCORE = os.environ.get("SCORE", "cello")
CELLO = {36: "cello_c2", 43: "cello_g2", 50: "cello_d3", 57: "cello_a3"}
R = np.random.default_rng(13)


def bend(y, speed, cents=14.0, seed=0):
    """Tape playback whose speed drifts a little, so nothing is ever quite in tune."""
    r = np.random.default_rng(seed)
    n = int(len(y) / speed)
    k = max(4, n // (SR // 2))
    w = np.interp(np.arange(n), np.linspace(0, n, k), r.normal(0, 1, k))
    pos = np.cumsum(speed * 2 ** (cents * w / 1200))
    return np.interp(pos, np.arange(len(y)), y, right=0).astype(np.float32)


def bow(midi, d, seed=0, a=0.9, r=1.6, cents=14.0):
    """One long cello note."""
    base = min(CELLO, key=lambda m: abs(m - midi))
    y = raw(CELLO[base])[int(0.4 * SR):int(12.5 * SR)]
    y = bend(y, 2 ** ((midi - base) / 12), cents, seed)
    x = 700
    while len(y) < (d + 0.1) * SR:                           # overlap two bows to go on longer
        m = SR
        f = np.linspace(0, 1, m, dtype=np.float32)
        y = np.concatenate([y[:-m], y[-m:] * (1 - f) + y[x:x + m] * f, y[x + m:]])
    y = y[:int(d * SR)]
    return y / (np.abs(y).max() + 1e-9) * env(len(y), a, r)


def small_speaker(y):
    """Phones play nothing under ~300 Hz, so add worn-tape overtones of the low notes and trim the sub."""
    y = y / (np.abs(y).max() + 1e-9)
    low = filt(y, hi=350)
    grit = filt(np.tanh(5 * low + 0.6) - np.tanh(0.6), lo=300, hi=2600)
    return filt(y, lo=55) * 0.8 + grit * 0.45


LAMENT = [(51, 2.7), (50, 2.7), (48, 3.2), (47, 4.4), (None, 1.6), (55, 2.7), (54, 2.7), (51, 3.2), (50, 4.4), (None, 2.2),
          (56, 3.4), (55, 2.6), (51, 3.0), (48, 2.6), (47, 5.0), (None, 2.4)]


def cello(d, hot):
    """hot(t) -> 0..1, how bad things are at time t."""
    o = np.zeros((int((d + 8) * SR), 2), np.float32)
    t = 0.0
    k = 0
    while t < d:                                             # drone: low C with its octave, breathing
        add(o, bow(36, 9.0, k, 2.5, 3.0) * 0.9, t); add(o, bow(24 + 12, 9.0, k + 50, 3.0, 3.0, 25) * 0.5, t + 0.4)
        add(o, bow(43, 8.0, k + 90, 3.0, 3.0) * 0.35, t + 1.5)
        if hot(t + 4) > 0.45:
            add(o, bow(37, 7.0, k + 130, 2.0, 2.5) * 0.7 * hot(t + 4), t + 1.0)       # the half-step that makes it sick
        t += 6.0; k += 1
    t, i = 3.0, 0
    while t < d - 2:                                         # the lament
        m, L = LAMENT[i % len(LAMENT)]
        if m is not None:
            add(o, room(bow(m, L + 0.9, i + 200, 0.55, 1.3, 18), 0.45, tail=2.0) * 0.62, t)
            if hot(t) > 0.6:
                add(o, room(bow(m + 1, L + 0.6, i + 300, 0.9, 1.3, 26), 0.5, tail=2.0) * 0.34 * hot(t), t + 0.15)
        t += L; i += 1
    t = 0.0
    while t < d:                                             # blunt low strokes, only when it is bad
        if hot(t) > 0.55:
            h = bend(raw("cello_hit"), 0.75, 8, int(t))[:int(2.2 * SR)]
            add(o, h * env(len(h), 0.004, 1.2) * 0.75 * hot(t), t)
        if hot(t) > 0.8:                                     # high whine: three notes that should not touch
            for q, m in enumerate((67, 68, 69)):
                add(o, room(bow(m, 2.6, int(t * 10) + q, 1.0, 1.2, 30), 0.6, tail=1.5) * 0.13, t)
        t += 1.9
    return o[:int(d * SR)]


def piano(d, hot):
    o = np.zeros((int((d + 12) * SR), 2), np.float32)
    sp = 0.7492                                              # down five half-steps: C becomes G
    p = bend(raw("piano_broken"), sp, 16, 3)
    p = room(filt(p, lo=70, hi=3800), 0.5, tail=3.0)
    t = 1.0
    while t < d:
        add(o, p * 0.95, t); t += len(raw("piano_broken")) / sp / SR + 0.6
    v = filt(bend(raw("vocal_mist"), 0.375, 20, 4), lo=140, hi=4000)
    v = v / np.abs(v).max() * env(len(v), 2.2, 3.2)
    t = 4.0
    while t < d:
        add(o, room(v, 0.65, tail=3.0) * (0.30 + 0.35 * hot(t + 3)), t); t += 7.4
    t, k = 0.0, 0
    while t < d:
        add(o, bow(43, 9.0, k, 2.6, 3.0) * 0.45, t)
        if hot(t + 4) > 0.45:
            add(o, bow(44, 7.0, k + 70, 2.4, 2.6, 25) * 0.5 * hot(t + 4), t + 1.2)
        t += 6.4; k += 1
    return o[:int(d * SR)]


def orchestra(total, timeline, beats):
    """Under the cello, only where the story turns: trembling violins that climb (swell=0..1) and a slow drum like a pulse (pulse=bpm)."""
    o = np.zeros((int((total + 6) * SR), 2), np.float32)
    beat = None
    for (s, e, _), b in zip(timeline, beats):
        d = e - s
        if b.get("swell"):
            x = np.zeros(int((d + 0.1) * SR), np.float32)
            for k, (src, sp) in enumerate((("violin_c", 0.75), ("violin_c", 0.7945), ("violin_a", 0.63), ("violin_a", 0.667), ("bass_trem", 1.0), ("bass_trem", 1.06))):
                y = bend(raw(src), sp, 10, 70 + k)
                while len(y) < len(x):
                    m = SR // 2; f = np.linspace(0, 1, m, dtype=np.float32)
                    y = np.concatenate([y[:-m], y[-m:] * (1 - f) + y[m:2 * m] * f, y[2 * m:]])
                x += y[:len(x)] / np.abs(y).max() * (0.5 if k < 4 else 0.7)
            u = np.linspace(0, 1, len(x), dtype=np.float32)
            y = room(filt(x, lo=90, hi=6500) * (0.10 + 0.90 * u ** 1.8), 0.35, tail=1.2)
            add(o, lv(y, -19.0 + 20 * np.log10(b["swell"])), s)
        if b.get("pulse"):
            t = s if beat is None else max(s, beat)
            while t < e:
                for at, k in ((0.0, 1.0), (0.27, 0.62)):
                    y = bend(raw("bass_drum"), 0.62, 0)
                    y = np.tanh(2.2 * y / np.abs(y).max())
                    add(o, lv(room(filt(y, lo=45, hi=900), 0.3), -17.0) * k, t + at)
                t += 60 / b["pulse"]
            beat = t
        else:
            beat = None
    return o[:int(total * SR)]


def score(total, timeline, beats, start):
    """Stereo music for the whole video, following the story. Silent until `start`."""
    if SCORE == "none":
        return np.zeros((int(total * SR), 2), np.float32)
    d = total - start
    ts, lv_ = [0.0], [beats[0].get("music", 0)]
    for (s, e, _), b in zip(timeline, beats):
        q = b.get("music", 0)
        ts += [max(s - start + 0.15, ts[-1] + 1e-3), max(e - start - 0.15, ts[-1] + 2e-3)]; lv_ += [q, q]
    hot = lambda t: float(np.clip(0.35 + np.interp(t, ts, lv_) / 9, 0, 1))
    x = (piano if SCORE == "piano" else cello)(d, hot)
    x = np.stack([small_speaker(x[:, c]) for c in (0, 1)], 1)
    x = lv(x, {"piano": -16.5}.get(SCORE, -17.5))
    t = np.arange(len(x)) / SR
    g = 10 ** (np.interp(t, ts, lv_) / 20)
    w = int(0.8 * SR)
    c = np.cumsum(np.pad(g, (w // 2, w - w // 2), mode="edge")); g = (c[w:] - c[:-w])[:len(x)] / w
    x = x * (g * np.clip(t / 3.0, 0, 1) * np.clip((d - t) / 1.2, 0, 1))[:, None].astype(np.float32)
    o = np.zeros((int(total * SR), 2), np.float32)
    add(o, x, start)
    q = orchestra(total, timeline, beats)
    o[:len(q)] += q[:len(o)]
    return o
