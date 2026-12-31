"""Timing and final cut of a joke video.
python jobs/cut.py NAME times                     -> jobs/NAME.times.json, from the recordings
python jobs/cut.py NAME SILENT.mp4 OUT.mp4 SONG   -> voices, captions, song and sounds on the drawn frames"""
import importlib, json, math, re, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
H = Path(__file__).resolve().parent; ROOT = H.parent
sys.path[:0] = [str(ROOT), str(H), str(ROOT / "blender")]
SR, PACE, GAP = 48000, 1.14, 0.17


def line(name, v, k):
    y, s = sf.read(H / "voice" / name / v / f"{k:02d}.wav", dtype="float32"); y = y if y.ndim == 1 else y.mean(1)
    e = np.convolve(np.abs(y), np.ones(int(.02 * s)) / int(.02 * s), "same"); i = np.where(e > 0.010)[0]; y = y[max(0, i[0] - int(.03 * s)):i[-1] + int(.06 * s)]
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(s), "-ac", "1", "-i", "-", "-af", f"atempo={PACE},highpass=f=60", "-ar", str(SR), "-f", "f32le", "-"], input=y.tobytes(), capture_output=True, check=True)
    y = np.frombuffer(p.stdout, np.float32).copy(); n = int(.008 * SR); y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n); return y


def plan(name):
    """J["lines"] = [who, words] or ["", seconds] for a shot without words"""
    J = json.loads((H / f"{name}.json").read_text()); m = importlib.import_module(name); t, L, S = 0.0, [], []
    for k, (who, x) in enumerate(J["lines"]):
        a, b = m.REST.get(k, (0.0, 0.0)); s = t; e = t + a + 0.06 + len(line(name, who, k)) / SR + b + GAP if who else t + x; L.append([round(s, 3), round(s + a + 0.06, 3), round(e, 3)]); t = e; q = s
        for sid, i, share, _ in m.SHOTS:
            if i == k:
                S.append([sid, round(q, 3), round(q + (e - s) * share, 3)]); q += (e - s) * share
    return {"lines": L, "shots": S}


if __name__ == "__main__":
    if sys.argv[2] == "times":
        Z = plan(sys.argv[1]); (H / f"{sys.argv[1]}.times.json").write_text(json.dumps(Z, indent=1)); print("%.1f s" % Z["lines"][-1][2], Z["shots"])
    else:
        import mixdown; mixdown.main(*sys.argv[1:5])
