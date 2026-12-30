"""Two moments of every scene, with the real recordings and captions, on one sheet: python tools/scene_times.py EP OUT.png [0.35,0.93] [SCENE,SCENE ...]
Shows what `noir --stills` cannot: how a scene looks when it ends (things that fade, run out of the picture, or are still missing). Prints start and length of every scene. About a minute per episode."""
import importlib
import sys
from pathlib import Path

import cv2
import numpy as np

R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R))
from yourlife import noir as N, video as YV  # noqa: E402


def main():
    name, out = sys.argv[1:3]
    us = [float(x) for x in (sys.argv[3] if len(sys.argv) > 3 else "0.35,0.93").split(",")]
    only = {int(x) for x in sys.argv[4].split(",")} if len(sys.argv) > 4 else None
    B = importlib.import_module(f"yourlife.episodes.{name}").BEATS
    _, tl = YV.narrate(B, lead=0.02, clips=R / "yourlife" / "voice" / name / "whisper")
    tl = [(0 if k == 0 else tl[k - 1][1], e, w) for k, (s, e, w) in enumerate(tl)]
    im = []
    for k, (b, (s, e, w)) in enumerate(zip(B, tl)):
        d = e - s; print(f"{k:2d} {s:6.2f} {d:5.2f} {b['line'][:80]}")
        if b.get("raw") or (only and k not in only):
            continue
        g = YV.chunks(w, b.get("key"))
        for u in us:
            t = u * d; f = N.overlay(sys.modules[f"yourlife.episodes.{name}"], N.finish(N.shoot(N.draw(b, t, d), N.camera(b.get("cam", "push"), t, d, k)), k), b, g, s + t, t)
            im.append(cv2.resize(f[:, :, :3], (300, 533), interpolation=cv2.INTER_AREA))
    print("total", round(tl[-1][1] + 0.7, 1))
    n = 8
    im += [im[0] * 0] * (-len(im) % n)
    cv2.imwrite(out, np.vstack([np.hstack(im[k:k + n]) for k in range(0, len(im), n)]))


if __name__ == "__main__":
    main()
