"""Make a narrator deeper: every line is lowered (body of the voice included) until it sits at about HZ, by 1.5 to 4 half tones.
python tools/deepen.py jobs/voice/NAME/VOICE HZ"""
import subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf


def pitch(y, sr):
    n, P = int(.04 * sr), []
    for i in range(0, len(y) - n, n // 2):
        z = y[i:i + n] - y[i:i + n].mean()
        if np.sqrt((z ** 2).mean()) > .03:
            a = np.correlate(z, z, "full")[n - 1:]; lo, hi = int(sr / 400), int(sr / 70); k = lo + a[lo:hi].argmax()
            if a[k] > .5 * a[0]:
                P.append(sr / k)
    return float(np.median(P)) if P else 150.0


for f in sorted(Path(sys.argv[1]).glob("[0-9]*.wav")):
    y, s = sf.read(f); a = pitch(y, s); st = float(np.clip(12 * np.log2(float(sys.argv[2]) / a), -4, -1.5)); t = f.with_suffix(".tmp.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-af", f"rubberband=pitch={2 ** (st / 12):.5f}:formant=shifted:pitchq=quality", str(t)], check=True); t.replace(f); z, s = sf.read(f); print(f.name, "%.0f -> %.0f Hz (%.1f)" % (a, pitch(z, s), st))
