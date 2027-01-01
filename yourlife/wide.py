"""The widescreen twin of noir.py for long YouTube videos: same engraved people, other pictures. No cells, no "after you", no word-by-word captions.
    python -m yourlife.wide NAME OUT.mp4 [--upto N] [--part k/n]      NAME = yourlife/long/NAME.py, words in episodes/scripts/NAME.json, voice in voice/NAME/whisper
    python -m yourlife.wide NAME --stills DIR [numbers]
A shot = dict(scene=f(c, t, d), bg=f(c), cam=, label=(name, what), quote=, chapter=, out="black" ...). Everything in 1920x1080."""
import importlib, json, math, os, random, subprocess, sys
from multiprocessing import Pool
from pathlib import Path

import cairocffi as cairo
import cv2
import numpy as np

from . import ink as I, kit as K, noir as N, plate, video as YV
from .ink import brush, g, shape

W, H, FPS = 1920, 1080, 30
N.W, N.H = I.W, I.H = W, H
RED = (0.98, 0.16, 0.10)
HERE = Path(__file__).parent


def matrix(cam, depth, base=1.0):
    z, dx, dy, a = cam; M = cv2.getRotationMatrix2D((W / 2, H / 2), math.degrees(a) * (0.6 + 0.4 * depth), base * (1 + (z - 1) * depth)); M[0, 2] += dx * depth; M[1, 2] += dy * depth * 0.6; return M


N.matrix = matrix
_V = None


def finish(img, i):
    """like the Shorts (glow, grain, dust), with a wide vignette"""
    global _V
    if _V is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = np.sqrt(((xx - W / 2) / 1230) ** 2 + ((yy - H / 2) / 800) ** 2); v = np.clip(1.12 - 0.50 * r ** 2.4, 0.18, 1); q = np.random.default_rng(1)
        gr = [cv2.resize(q.normal(0, 4.0, (H // 2, W // 2)).astype(np.float32), (W, H)) for _ in range(5)]
        _V = (cv2.merge([(v * 255).astype(np.uint8)] * 3), [cv2.merge([np.clip(x, 0, 255).astype(np.uint8)] * 3) for x in gr], [cv2.merge([np.clip(-x, 0, 255).astype(np.uint8)] * 3) for x in gr])
    sm = cv2.resize(img, (W // 8, H // 8), interpolation=cv2.INTER_AREA); halo = cv2.addWeighted(cv2.GaussianBlur(sm, (0, 0), 2.2), 0.20, cv2.GaussianBlur(sm, (0, 0), 9), 0.18, 0)
    img = cv2.add(img, cv2.resize(halo, (W, H), interpolation=cv2.INTER_LINEAR)); img = cv2.multiply(img, _V[0], scale=(0.95 + 0.05 * random.Random(i // 3).random()) / 255); j = random.Random(i // 2).randrange(5); img = cv2.subtract(cv2.add(img, _V[1][j]), _V[2][j]); r = random.Random(i // 2 * 17 + 3)
    for _ in range(r.choice((0, 0, 0, 1, 2))):
        cv2.circle(img, (r.randrange(W), r.randrange(H)), r.randrange(1, 4), (170, 170, 170) if r.random() < 0.6 else (0, 0, 0), -1, cv2.LINE_AA)
    return img


def ease(u):
    u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)


def text(c, s, x, y, size, col=(0.97, 0.97, 0.97), font="Anton", align="left", bold=False, outline=0):
    K.text(c, s, x, y, size, col, font, bold=bold, align=align, **({"outline": outline, "ink": (0, 0, 0)} if outline else {}))


def overlay(f, b, t, d, chapter):
    """labels: a name bottom left, a quote, the chapter top left"""
    if not (b.get("label") or b.get("quote") or b.get("over") or chapter):
        return f
    a = np.dstack([f, np.full((H, W), 255, np.uint8)]); s = cairo.ImageSurface.create_for_data(memoryview(bytearray(a.tobytes())), cairo.FORMAT_ARGB32, W, H, W * 4); c = cairo.Context(s)
    if chapter:
        c.set_source_rgba(0, 0, 0, 0.55); w = K.text_width(c, chapter, 30, "Courier Prime", True); c.rectangle(64, 52, w + 62, 54); c.fill(); c.set_source_rgb(*RED); c.rectangle(64, 52, 8, 54); c.fill(); text(c, chapter, 96, 90, 30, (0.92, 0.92, 0.92), "Courier Prime", bold=True)
    if b.get("label"):
        n, what = b["label"]; u = ease((t - b.get("label_at", 0.35)) / 0.4) * (1 - ease((t - d + 0.25) / 0.22))
        if u > 0:
            w = max(K.text_width(c, n, 66, "Anton", False), K.text_width(c, what, 34, "Courier Prime", True)); c.save(); c.translate(-60 * (1 - u), 0); c.push_group(); c.set_source_rgba(0, 0, 0, 0.72); c.rectangle(96, 850, w + 78, 148); c.fill(); c.set_source_rgb(*RED); c.rectangle(96, 850, 10, 148); c.fill(); text(c, n, 134, 924, 66); text(c, what, 134, 974, 34, (0.80, 0.80, 0.80), "Courier Prime", bold=True); c.pop_group_to_source(); c.paint_with_alpha(u); c.restore()
    if b.get("quote"):
        q, at = b["quote"]; u = ease((t - d * at) / 0.18)
        if u > 0:
            c.push_group(); text(c, q, W / 2, 940, 92, (0.98, 0.98, 0.98), "Anton", "center", outline=16); c.pop_group_to_source(); c.paint_with_alpha(u)
    if b.get("over"):
        b["over"](c, t, d)
    return N.arr(s)


def fade(f, b, t, d):
    k = 1.0
    if b.get("in") == "black":
        k *= ease(t / 0.5)
    if b.get("out") == "black":
        k *= 1 - ease((t - d + 0.45) / 0.40)
    return f if k >= 0.999 else cv2.multiply(f, (k, k, k, 0), scale=1.0)


def one(b, t, d, i, k, chapter, cache):
    """a finished frame"""
    n = int(t * FPS / 2 + 1e-6)
    if b.get("raw"):
        f = b["raw"](t, d, i)
    else:
        if cache.get("key") != (k, n):
            cache["img"] = N.draw({**{"pool": (960, 480, 1500, 1.5), "shadow": (70, -20, 1.06)}, **b}, n * 2 / FPS, d); cache["key"] = (k, n)
        f = N.shoot(cache["img"], N.camera(b.get("cam", "slow"), t, d, k))
    return fade(overlay(finish(f, i), b, t, d, chapter), b, t, d)


def load(name):
    ep = importlib.import_module(f"yourlife.long.{name}"); L = json.loads((HERE / "episodes/scripts" / f"{name}.json").read_text())["lines"]; B, ch = [], ""
    for k, l in enumerate(L[:len(ep.SHOTS)]):
        s = dict(ep.SHOTS[k]); ch = s.pop("chapter", ch); from pipeline import voice as V
        cl = [q.strip() for q in V.PIECE.findall(l.get("say") or l["line"]) if q.strip()]
        b = dict(l, **s); b["chap"] = ch; b["accent"] = RED; b.setdefault("rate", ep.PACE); b.setdefault("gap", [0.42 if q.rstrip('"')[-1:] in ".!?:" else 0.16 for q in cl] or [0.2]); b.setdefault("pause", 0.55)
        if not l["line"]:
            b.setdefault("min_dur", 3.4)
        B.append(b)
    return ep, B


def scene(a):
    name, k, i0, i1, s, d, out, upto = a; cv2.setNumThreads(1); ep, B = load(name); b = B[k]; cache = {}; tmp = Path(str(out) + ".tmp.mp4")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-g", "60", "-threads", "2", "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
    for i in range(i0, i1):
        p.stdin.write(one(b, i / FPS - s, d, i, k, b["chap"], cache).tobytes())
    p.stdin.close(); p.wait(); tmp.rename(out); return k


def sound(name, B):
    clips = HERE / "voice" / name / "whisper"; audio, tl = YV.narrate(B, lead=0.6, clips=clips); tl = [(0 if k == 0 else tl[k - 1][1], e, w) for k, (s, e, w) in enumerate(tl)]; total = tl[-1][1] + 1.0; tl[-1] = (tl[-1][0], total, tl[-1][2]); return audio, tl, total


def main():
    sys.path.insert(0, str(HERE.parent)); name, out = sys.argv[1], Path(sys.argv[2] if sys.argv[2] != "--stills" else sys.argv[3]); ep, B = load(name)
    if "--stills" in sys.argv:
        out.mkdir(parents=True, exist_ok=True); pick = [int(x) for x in sys.argv[4:]] or range(len(B))
        for k in pick:
            d = max(3.0, len(B[k]["line"].split()) * 0.36)
            cv2.imwrite(str(out / f"{k:02d}.png"), one(B[k], B[k].get("still", float(os.environ.get("AT", 0.62))) * d, d, k, k, B[k]["chap"], {})); print(k, flush=True)
        return
    audio, tl, total = sound(name, B); out.parent.mkdir(parents=True, exist_ok=True); wav = out.with_suffix(".wav"); N.mixdown(audio, tl, B, total, wav); marks = [math.ceil(s * FPS - 1e-6) for s, _, _ in tl] + [int(total * FPS)]
    (out.with_suffix(".json")).write_text(json.dumps([(round(s, 2), round(e, 2), B[k]["line"]) for k, (s, e, _) in enumerate(tl)])); store = out.parent / (out.stem + "_scenes"); store.mkdir(exist_ok=True); jobs = []
    a, n = (int(x) for x in sys.argv[sys.argv.index("--part") + 1].split("/")) if "--part" in sys.argv else (0, 1)
    for k, (s, e, _) in enumerate(tl):
        if k % n == a and not (store / f"{k:03d}.mp4").exists():
            jobs.append((name, k, marks[k], marks[k + 1], s, e - s, store / f"{k:03d}.mp4", None))
    jobs.sort(key=lambda j: j[2] - j[3])
    with Pool(min(os.cpu_count() or 2, max(1, len(jobs))), maxtasksperchild=3) as pool:
        for k in pool.imap_unordered(scene, jobs):
            print("scene", k, flush=True)
    if n == 1:
        join(out, store, wav, len(B))
    print("total", round(total, 1))


def join(out, store, wav, n):
    l = out.with_suffix(".txt"); l.write_text("".join(f"file '{(store / f'{k:03d}.mp4').resolve()}'\n" for k in range(n))); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(l), "-i", str(wav), "-c:v", "copy", "-af", "volume=-1.5dB", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True); l.unlink()


if __name__ == "__main__":
    main()
