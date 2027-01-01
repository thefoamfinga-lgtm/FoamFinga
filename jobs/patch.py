"""Put redrawn shots into an older drawing of the same video.
python jobs/patch.py NAME OLD.mp4 OLD.times.json NEW.mp4 shot,shot,... OUT.mp4   (NEW = the frames of those shots only, from joke.yml with `shots`)"""
import json, subprocess, sys
from pathlib import Path
import cv2
name, old, oldt, new, shots, out = sys.argv[1:7]; H = Path(__file__).resolve().parent; FPS = 15
Z, O = json.loads((H / f"{name}.times.json").read_text())["shots"], {s: (a, b) for s, a, b in json.loads(Path(oldt).read_text())["shots"]}; shots = shots.split(",")


def read(p):
    c = cv2.VideoCapture(p); f = []
    while True:
        ok, x = c.read()
        if not ok:
            return f
        f.append(cv2.imencode(".jpg", x, [1, 97])[1])


A, B = read(old), read(new); j = 0; e = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "13", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE); n = 0
for s, a, b in Z:
    for i in range(round(b * FPS) - round(a * FPS)):
        if s in shots:
            x = B[j]; j += 1
        else:
            x = A[min(round(O[s][0] * FPS) + int(i * (round(O[s][1] * FPS) - round(O[s][0] * FPS)) / (round(b * FPS) - round(a * FPS))), len(A) - 1)]
        e.stdin.write(x.tobytes()); n += 1
e.stdin.close(); e.wait(); print(len(A), "old frames,", j, "of", len(B), "new ones used,", n, "in all"); assert j == len(B)
