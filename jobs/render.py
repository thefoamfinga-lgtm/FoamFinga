"""Frames of a joke video. python jobs/render.py NAME OUT --still [shot ...]   (two small pictures per shot)
python jobs/render.py NAME OUT --part 3/12   (a share of all frames in full size; times from jobs/NAME.times.json, made by cut.py)"""
import importlib, json, sys, time
from pathlib import Path
H = Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import bpy, kit
from kit import L
FPS = 15


def setup(res, samples):
    sc = L.reset(res, samples); sc.camera = None; sc.render.use_persistent_data = True; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
    sc.render.image_settings.file_format = "PNG" if res[0] < 700 else "JPEG"; sc.render.image_settings.quality = 95
    return sc


def main():
    name, out = sys.argv[1], Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); m = importlib.import_module(name)
    if "--still" in sys.argv:
        only = sys.argv[sys.argv.index("--still") + 1:]
        for k, (sid, line, share, build) in enumerate(m.SHOTS):
            if only and sid not in only:
                continue
            t0 = time.time(); setup((360, 640), 8); an = build()
            for i, u in enumerate((0.42, 0.92)):
                an(2.6 * u, 2.6); bpy.context.view_layer.update(); L.render(out / f"{k:02d}_{sid}_{i}.png")
            print(sid, "%.1fs" % (time.time() - t0), flush=True)
        return
    a, b = map(int, sys.argv[sys.argv.index("--part") + 1].split("/")); T = json.loads((H / f"{name}.times.json").read_text()); jobs = []; kit.SH.update({x: (y, z) for x, y, z in T["shots"]})
    for sid, s, e in T["shots"]:
        jobs += [(sid, f, f / FPS - s, e - s) for f in range(round(s * FPS), round(e * FPS))]
    if "--shot" in sys.argv:                                      # only the frames of one shot, e.g. --part 0/1 --shot riding
        jobs = [j for j in jobs if j[0] in sys.argv[sys.argv.index("--shot") + 1].split(",")]
    lo, hi = len(jobs) * a // b, len(jobs) * (a + 1) // b; cur = None; by = {s[0]: s[3] for s in m.SHOTS}
    for sid, f, t, d in jobs[lo:hi]:
        if sid != cur:
            kit.T0 = kit.SH[sid][0]; setup((720, 1280), 7 if sid in m.BLUR else 14); an = by[sid](); cur = sid
        t0 = time.time()
        if sid in m.BLUR:                                       # fast things: several moments in one frame
            import cv2, numpy as np; acc = 0
            for k in range(4):
                an(max(0.0, t + (k - 1.5) * 0.6 / FPS / 4), d); bpy.context.view_layer.update(); L.render(out / "sub.jpg"); acc = acc + cv2.imread(str(out / "sub.jpg")).astype(np.float32)
            cv2.imwrite(str(out / f"{f:05d}.jpg"), (acc / 4).astype(np.uint8), [1, 95]); (out / "sub.jpg").unlink()
        else:
            an(max(0.0, t), d); bpy.context.view_layer.update(); L.render(out / f"{f:05d}.jpg")
        print(sid, f, "%.1fs" % (time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
