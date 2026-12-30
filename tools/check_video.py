"""Checks on a finished episode: python tools/check_video.py EP VIDEO.mp4 OUTDIR  -> OUTDIR/EP.png (one frame per scene) and OUTDIR/EP.txt (PASS or what is wrong)."""
import json
import re
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))


def sh(*a):
    p = subprocess.run(a, capture_output=True, text=True)
    return p.stdout + p.stderr


def main():
    ep, mp4, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    bad, info = [], []
    dur = float(sh("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4))
    info.append(f"{dur:.1f} s, {Path(mp4).stat().st_size / 1e6:.0f} MB")
    if not 61.5 < dur < 82:
        bad.append(f"length {dur:.0f} s")
    if Path(mp4).stat().st_size > 95e6:
        bad.append("file over 95 MB")
    e = sh("ffmpeg", "-hide_banner", "-i", mp4, "-af", "ebur128=peak=true", "-f", "null", "-")
    lufs, peak = float(re.findall(r"I:\s+(-?[\d.]+)", e)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+)", e)[-1])
    info.append(f"loudness {lufs}, peak {peak}")
    if peak > -0.1:
        bad.append(f"peak {peak} dB")
    if not -22 < lufs < -8:
        bad.append(f"loudness {lufs}")
    for a, b in re.findall(r"black_start:([\d.]+).*?black_duration:([\d.]+)", sh("ffmpeg", "-hide_banner", "-i", mp4, "-vf", "blackdetect=d=0.9:pix_th=0.06", "-an", "-f", "null", "-")):
        bad.append(f"black for {b} s at {a}")
    v, n = cv2.VideoCapture(mp4), 40
    total, f = int(v.get(7)), []
    for k in range(n):
        v.set(1, int((k + 0.6) * total / n)); ok, im = v.read()
        f.append(cv2.resize(im if ok else np.zeros((1920, 1080, 3), np.uint8), (270, 480), interpolation=cv2.INTER_AREA))
    cv2.imwrite(str(out / f"{ep}.png"), np.vstack([np.hstack(f[r * 10:r * 10 + 10]) for r in range(n // 10)]))
    L = json.loads((R / "yourlife/voice" / ep / "lines.json").read_text())
    import soundfile as sf
    from tools.heard import score
    for k, t in L.items():
        g = R / "yourlife/voice" / ep / "whisper" / f"{k}.ogg"
        if not g.exists():
            bad.append(f"no recording {k}: {t}"); continue
        y, sr = sf.read(g, dtype="float32")
        r = score(y, sr, t)
        if r < 0.7:
            info.append(f"listen to {k} ({r:.2f}): {t}")
    txt = ("PASS" if not bad else "FAIL: " + "; ".join(bad)) + "\n" + "\n".join(info) + "\n"
    (out / f"{ep}.txt").write_text(txt); print(ep, txt)


if __name__ == "__main__":
    main()
