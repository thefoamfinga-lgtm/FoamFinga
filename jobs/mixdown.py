"""Voice, captions, music and sounds for a joke video. The song is a file outside this repo (jobs/music/ is not committed).
The recorded sounds are the CC0 ones in yourlife/sfx (see CREDITS.md there)."""
import json, math, re, subprocess
from pathlib import Path
import cairocffi as cairo, cv2, numpy as np, soundfile as sf
from cut import H, ROOT, SR, line
from loops import sound as S
S.SR = SR
W, HH, FPS = 1080, 1920, 30
rnd = np.random.default_rng(5)
T = lambda d: np.arange(int(d * SR)) / SR


def lp(x, hz):
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(f / np.sqrt(1 + (q / hz) ** 6), len(x))


def hp(x, hz):
    return x - lp(x, hz)


def rec(n, rate=1.0, a=0.0, d=None):
    y, s = sf.read(ROOT / "yourlife" / "sfx" / f"{n}.ogg", dtype="float32"); y = y if y.ndim == 1 else y.mean(1); i = np.arange(0, len(y) - 1, rate * s / SR); y = np.interp(i, np.arange(len(y)), y); y = y / (np.abs(y).max() + 1e-9)
    y = y[int(a * SR):None if d is None else int((a + d) * SR)]; n = min(len(y), int(.03 * SR)); y = y.copy(); y[-n:] *= np.linspace(1, 0, n); return y


def tuba(m, d=0.22):
    t = T(d); f = S._f(m); y = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.3 for k in range(1, 7)); return y * np.minimum(1, t / .012) * np.exp(-t * 7) * 0.5


def pizz(m, d=0.35):
    return S.harp(m, d) * np.exp(-T(d) * 9)[:len(S.harp(m, d))]


def bassoon(m, d):
    t = T(d); f = S._f(m); v = 1 + 0.004 * np.sin(2 * np.pi * 5.5 * t); ph = 2 * np.pi * np.cumsum(f * v) / SR
    return sum(a * np.sin(k * ph) for k, a in ((1, .5), (2, 1), (3, .7), (4, .35), (5, .2))) * np.minimum(1, t / .015) * np.minimum(1, (d - t) / .03) * 0.35


def drum(kind):
    if kind == "k":
        t = T(.25); return np.sin(2 * np.pi * (55 * t + 22 * (1 - np.exp(-t * 28)))) * np.exp(-t * 14)
    if kind == "s":
        t = T(.16); return hp(rnd.standard_normal(len(t)), 900) * np.exp(-t * 26) * .5
    t = T(1.4); return hp(rnd.standard_normal(len(t)), 3500) * np.exp(-t * 3.2) * .45


# the theme: (step from the root, eighths)
A = [(0, 1), (2, 1), (3, 1), (5, 1), (7, 1), (3, 1), (7, 2), (6, 1), (2, 1), (6, 2), (5, 1), (1, 1), (5, 2), (0, 1), (2, 1), (3, 1), (5, 1), (7, 1), (3, 1), (7, 1), (12, 1), (10, 1), (7, 1), (3, 1), (7, 1), (10, 4)]
TUNE = [(0, A), (0, A), (7, A), (7, A), (0, A), (0, A), (7, A), (7, A)] * 3
ROOT_ = 47


def song(put, a, b, i0, e0, e1, vol, band):
    """play from a to b, eighths going from e0 to e1 seconds, starting i0 eighths into the tune; returns the place where it stopped"""
    seq = [(tr + n, d) for tr, ph in TUNE for n, d in ph]; pos = 0; k = 0
    while pos < i0:
        pos += seq[k][1]; k += 1
    t = a
    while t < b - 0.05:
        n, d = seq[k]; e = e0 * (e1 / e0) ** ((t - a) / (b - a)); u = (t - a) / (b - a); m = ROOT_ + n
        put(pizz(m + 12), t, vol * .75); put(pizz(m, .4), t, vol * .6)
        if band >= 1:
            put(bassoon(m, min(.9, d * e * .8)), t, vol * .34)
        if band >= 2:
            put(S.xylophone(m + 12, .25), t, vol * .30)
        for q in range(d):
            p, x = pos + q, t + q * e
            if x > b - .05:
                break
            if p % 4 == 0:
                put(tuba(ROOT_ - 12 + (n // 7 * 7 if n >= 7 else 0) * 0), x, vol * .8)
            if p % 4 == 2:
                put(tuba(ROOT_ - 5 - 12 + 12 * 0), x, vol * .6)
            if band >= 2:
                put(drum("k" if p % 4 == 0 else "s"), x, vol * (.8 if p % 4 == 0 else .5)) if p % 2 == 0 else None
            if band >= 3:
                put(drum("s"), x, vol * .35)
        t += d * e; pos += d; k += 1
    return pos


def cut_song(path, parts, end):
    """The song only gets cut and turned up or down, never changed (the NCS rules). parts = (from, to, place in the song, loudness or (loudness at the start, at the end))"""
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True); y = np.frombuffer(p.stdout, np.float32).astype(float); y = y / (np.sqrt(np.mean(y[:30 * SR] ** 2)) + 1e-9) * .16
    N = int(end * SR); out = np.zeros(N); f = int(.012 * SR)
    for a, b, pos, g in parts:
        n, m, k = int(a * SR), int(b * SR), int(pos * SR); assert k >= 0, (a, b, pos); q = y[k:k + m - n].copy(); q = q * (np.linspace(*g, len(q)) if isinstance(g, tuple) else g); e = np.ones(len(q)); e[:f] = np.linspace(0, 1, f); e[-f:] = np.linspace(1, 0, f); out[n:n + len(q)] += (q * e)[:N - n]
    return out


# ------------------------------------------------------------------ captions
def pic(words, size, col, edge=20, maxw=720, font="Anton", box=None, upper=True):
    words = [w.upper() if upper else w for w in words]
    sf_ = cairo.ImageSurface(cairo.FORMAT_ARGB32, 8, 8); c = cairo.Context(sf_); c.select_font_face(font); c.set_font_size(size); s = " ".join(words); tw = c.text_extents(s)[4]; k = min(1.0, maxw / tw); w, h = int(tw * k) + 70, int(size * 1.3 * k) + 50
    sf_ = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(sf_)
    if box:
        c.set_source_rgb(*box); r = 22; c.arc(r, r, r, math.pi, 1.5 * math.pi); c.arc(w - r, r, r, -.5 * math.pi, 0); c.arc(w - r, h - r, r, 0, .5 * math.pi); c.arc(r, h - r, r, .5 * math.pi, math.pi); c.fill()
    c.translate(35, h / 2 + size * k * .43); c.scale(k, k); c.select_font_face(font); c.set_font_size(size); x = 0
    for i, wd in enumerate(words):
        hot = "*" in wd; c.move_to(x, 0); c.text_path(wd); c.set_line_join(cairo.LINE_JOIN_ROUND)
        if edge:
            c.set_source_rgb(.05, .05, .08); c.set_line_width(edge); c.stroke_preserve()
        c.set_source_rgb(*((1, .26, .18) if hot else col)); c.fill(); x += c.text_extents(wd)[4] + c.text_extents("n n")[4] - 2 * c.text_extents("n")[4]
    sf_.flush(); return np.ndarray((h, w, 4), np.uint8, sf_.get_data()).copy()


def blend(f, im, cx, cy, s=1.0):
    if s != 1.0:
        im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR)
    h, w = im.shape[:2]; x, y = int(cx - w / 2), int(cy - h / 2); r = f[y:y + h, x:x + w]; a = im[..., 3:].astype(np.uint16); r[:] = (im[..., :3] + r.astype(np.uint16) * (255 - a) // 255).clip(0, 255).astype(np.uint8)


def words_of(text, y, t0):
    """(word, start, end): sentences start after the real pauses, words share the time by their length"""
    parts = [p.split() for p in re.findall(r"[^.!?]+[.!?]+", text)]; e = np.convolve(np.abs(y), np.ones(int(.03 * SR)) / int(.03 * SR), "same"); q = e < .012; g = []; i = 0
    d = np.flatnonzero(np.diff(np.r_[0, q.astype(int), 0])); g = [(b - a, a, b) for a, b in zip(d[::2], d[1::2]) if a > .1 * SR and b < len(y) - .1 * SR]
    cut = sorted(sorted(g, reverse=True)[:len(parts) - 1], key=lambda z: z[1]); 
    if len(cut) < len(parts) - 1:
        parts, cut = [sum(parts, [])], []
    lo = [0] + [z[2] for z in cut]; hi = [z[1] for z in cut] + [len(y)]; out = []
    for p, a, b in zip(parts, lo, hi):
        L = [len(re.sub(r"\W", "", w)) + 1.6 for w in p]; c = np.cumsum([0] + L) / sum(L); out += [(w, t0 + (a + (b - a) * c[i]) / SR, t0 + (a + (b - a) * c[i + 1]) / SR) for i, w in enumerate(p)]
    return out


def clean(w):
    return re.sub(r"(?i)fuck", "f**k", re.sub(r"(?i)shit", "sh*t", w))


COL = {"narrator": (1, 1, 1), "kid": (1, .88, .25), "boss": (1, .62, .35), "worker": (.55, .92, 1), "guy": (1, 1, 1), "snark": (1, 1, 1), "mom": (1, .66, .80), "cop": (.56, .74, 1), "hr": (.60, 1, .78), "bro": (.78, 1, .30), "granny": (.82, .72, 1), "pal": (.45, .95, 1), "nurse": (1, .66, .80)}


def loud(wav, out, target=-14.0):
    """one steady gain for the whole video (so quiet parts stay quiet), then a limiter"""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(wav), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr; I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-af", f"volume={target - I:.2f}dB,aresample=192000,alimiter=limit=0.80:level=false:attack=3:release=60,aresample=48000", "-c:a", "pcm_s24le", str(out)], check=True)


def fit(y, room):
    """a recording that is a little longer than its place in the drawn video is read a little faster"""
    if len(y) / SR <= room:
        return y
    q = len(y) / SR / room; print("  line %.2f s in %.2f s: %.2f times faster" % (len(y) / SR, room, q)); p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"atempo={q:.4f}", "-f", "f32le", "-"], input=y.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).copy()


def main(name, silent, out, song_file, *swaps):
    swap = dict(x.split("=") for x in swaps)                   # narrator=streamer: another recording of the same lines
    J = json.loads((H / f"{name}.json").read_text()); Z = json.loads((H / f"{name}.times.json").read_text()); dr = H / f"{name}.drawn.json"; Z0 = json.loads(dr.read_text()) if dr.exists() else Z; src = {s: (a, b) for s, a, b in Z0["shots"]}      # Z0 = the timing the frames were drawn with
    sh = {s: (a, b) for s, a, b in Z["shots"]}; end = Z["lines"][-1][2]; N = int(end * SR); vo, fx, hi = np.zeros(N), np.zeros(N), np.zeros(N); caps = []
    import kit; kit.SH.clear(); kit.SH.update(sh); snd = __import__(name + "_sound")
    def adder(tr):
        def put(y, t, g=1.0):
            i = int(max(0, t) * SR); n = min(len(y), N - i)
            if n > 0:
                tr[i:i + n] += y[:n] * g
        return put
    V, F, X = adder(vo), adder(fx), adder(hi); CS = {**dict(font="Anton", size=104, y=1400, upper=True, edge=20, maxw=720, n=3, chars=11), **getattr(__import__(name), "CAPS", {})}                    # X = sounds he hears himself, even with the earbud in
    for k, (who, text) in enumerate(J["lines"]):
        if not who:
            continue
        y = fit(line(name, swap.get(who, who), k), Z["lines"][k][2] - Z["lines"][k][1] - .04); y = getattr(snd, "FX", {}).get(k, lambda v: v)(y); y = y / (np.sqrt(np.mean(y[np.abs(y) > .02] ** 2)) + 1e-9) * .16 * snd.VOL.get(k, 1.0); t0 = Z["lines"][k][1]; V(y, t0); ws = words_of(text, y, t0); cur = []
        for t1, g in snd.GHOST.get(k, lambda sh: [])(sh):         # the same words again, heard through the music
            F(y, t1, g)
        for i, w in enumerate(ws):
            cur.append(w); s = " ".join(x[0] for x in cur)
            if len(cur) == CS["n"] or len(s) > CS["chars"] or w[0][-1] in ".,!?" or i == len(ws) - 1:
                caps.append([cur[0][1], cur[-1][2], pic([clean(x[0]).rstrip(".,!") for x in cur], CS["size"], COL.get(who, (1, 1, 1)), CS["edge"], CS["maxw"], CS["font"], upper=CS["upper"])]); cur = []
    for a, b in zip(caps, caps[1:]):
        a[1] = b[0] if b[0] - a[1] < .35 else a[1] + .22
    snd.score(F, X, sh, end, rec); parts, ears = snd.music(sh, end); mu = cut_song(song_file, parts, end)
    g = np.zeros(N)
    for a, b in ears:
        g[int(a * SR):int(b * SR)] = 1
    f = int(.03 * SR); c = np.cumsum(np.r_[np.zeros(f), g]); g = (c[f:] - c[:-f]) / f; fx = fx * (1 - g) + lp(fx, 380) * .40 * g          # earbud in: the world is dull and far away
    e = np.convolve(np.abs(vo), np.ones(int(.12 * SR)) / int(.12 * SR), "same"); q = np.clip(e / .06, 0, 1)
    mix = vo + mu * (1 - .50 * q) + (fx + hi) * (1 - .25 * q); mix[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR)); raw, wav = Path(out).with_suffix(".raw.wav"), Path(out).with_suffix(".wav"); sf.write(raw, np.stack([mix, mix], 1) / max(1, np.abs(mix).max() / .98), SR, subtype="PCM_24"); loud(raw, wav); raw.unlink()
    # ---- picture
    m = __import__(name); tags = [(s, e_, pic([t], 62, (.08, .08, .1), edge=0, maxw=640, box=(1, .82, .16))) for t, s, e_ in m_tags(m, sh)]
    cap = cv2.VideoCapture(silent); fps = cap.get(5); frames = []
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", silent, "-vf", f"scale={W}:{HH}:flags=lanczos,unsharp=5:5:0.4", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-", "-i", str(wav), "-ar", "48000", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", f"{end:.3f}", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    k, fr = -1, None
    for i in range(int(end * FPS)):
        t = i / FPS
        s_ = next((x for x in Z["shots"] if x[1] <= t < x[2]), Z["shots"][-1]); a_, b_ = src[s_[0]]; want = min(round(b_ * fps) - 1, max(round(a_ * fps), int((a_ + (b_ - a_) * (t - s_[1]) / (s_[2] - s_[1])) * fps + 1e-6)))
        while k < want:
            b = dec.stdout.read(W * HH * 3); k += 1
            if len(b) == W * HH * 3:
                fr = np.frombuffer(b, np.uint8).reshape(HH, W, 3)
        f = m.touch(fr.copy(), t, sh, end) if hasattr(m, "touch") else fr.copy()
        for a, b, im in tags:
            if a <= t < b:
                blend(f, im, W / 2, getattr(m, "TAGY", {}).get(s_[0], 335), .6 + .4 * min(1, (t - a) / .12))
        c = [z for z in caps if z[0] - .02 <= t < z[1]]
        if c:
            blend(f, c[-1][2], W / 2, getattr(m, "CAPY", {}).get(s_[0], CS["y"]), .80 + .20 * min(1, (t - c[-1][0] + .03) / .09))
        enc.stdin.write(f.tobytes())
    enc.stdin.close(); enc.wait(); dec.kill(); wav.unlink(); print(out, "%.1f s" % end)


def m_tags(m, sh):
    return [(t, sh[a][0], sh[b][1]) for t, a, b in m.TAGS]
