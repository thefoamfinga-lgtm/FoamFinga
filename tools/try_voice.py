"""Put a designed voice (tools/voice_lab.py) into real scenes: python tools/try_voice.py VOICE.wav OUT.mp4"""
import itertools, sys
from pathlib import Path
from types import SimpleNamespace

import librosa
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from yourlife import elevator as lift, noir, video as YV
from yourlife.episodes import goiania as E

SENT = ["You must get off here.", "This floor glows in the dark.", "That night, something in your junkyard is glowing.", "You think it might be supernatural.",
        "So you carry it into your home.", "Your niece is six.", "She sits in the dust and eats an egg.", "Then she shows her mother how she glows.", "Her coffin is lined with lead."]


def split(y, sr):
    """Cut the track into its sentences: pick the silences that best fit the sentence lengths."""
    iv = librosa.effects.split(y, top_db=34, frame_length=1024, hop_length=256)
    gaps = [(iv[i][1], iv[i + 1][0]) for i in range(len(iv) - 1) if iv[i + 1][0] - iv[i][1] > 0.12 * sr]
    want = np.array([len(s) + 4 for s in SENT], float); want /= want.sum()
    best = None
    for c in itertools.combinations(sorted(gaps, key=lambda g: g[0] - g[1])[:15], len(SENT) - 1):
        c = sorted(c)
        st, en = [iv[0][0]] + [b for _, b in c], [a for a, _ in c] + [iv[-1][1]]
        ln = np.array(en) - np.array(st)
        cost = ((ln / ln.sum() - want) ** 2).sum() * 400 - sum(b - a for a, b in c) / sr
        if best is None or cost < best[0]:
            best = (cost, st, en)
    return [y[max(0, a - 400):b + 900] for a, b in zip(*best[1:])]


y, sr = librosa.load(sys.argv[1], sr=YV.VSR)
parts = split(y, sr)
by = {b["line"][:14]: b for b in E.BEATS}
pick = [E.BEATS[0]] + [next(b for b in E.BEATS if b["line"].startswith(p)) for p in ("That night", "You think", "So you carry", "Your niece", "She sits", "Then she shows", "Her coffin")]
t, audio, tl = E.LEAD, [np.zeros(int(E.LEAD * sr), np.float32)], []
def say(p, s, gap):
    global t
    t0 = t; audio.append(p); t += len(p) / sr
    w = s.split(); n = np.array([len(x) + 2 for x in w], float); e = t0 + np.concatenate([[0], np.cumsum(n / n.sum())]) * (t - t0)
    audio.append(np.zeros(int(gap * sr), np.float32)); t += gap
    return [(w[i], float(e[i]), float(e[i + 1])) for i in range(len(w))]
start = t
w = say(parts[0], SENT[0], max(0.3, 2.95 - E.LEAD - len(parts[0]) / sr)) + say(parts[1], SENT[1], 0.35)
tl.append((start, t, w))
for p, s in zip(parts[2:], SENT[2:]):
    a = t; w = say(p, s, 0.45); tl.append((a, t, w))
noir.build(SimpleNamespace(BEATS=pick, LEAD=E.LEAD, ACCENT=E.ACCENT), Path(sys.argv[2]), (np.concatenate(audio), tl))
