"""How well a recording matches its text (0..1), by speech recognition. Names that the recogniser cannot spell cost a little; nonsense, cut or stretched lines cost a lot."""
import re
from difflib import SequenceMatcher

import numpy as np

_M = {}


def words(s):
    from num2words import num2words
    s = re.sub(r"\d+", lambda m: " " + num2words(int(m[0]), to="year" if len(m[0]) == 4 else "cardinal") + " ", s.lower().replace(",", ""))
    return re.sub(r"[^a-z ]", "", s.replace("-", " ")).split()


def heard(y, sr):
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    if "m" not in _M:
        _M["m"] = WhisperModel("base.en", device="cpu", compute_type="int8")
    y = resample_poly(y, 16000, sr).astype(np.float32)
    y = np.concatenate([np.zeros(6000, np.float32), y / max(1e-6, abs(y).max()) * 0.7, np.zeros(9000, np.float32)])
    return " ".join(x.text for x in _M["m"].transcribe(y, language="en", beam_size=3)[0])


def score(y, sr, text):
    a, b = "".join(words(text)), "".join(words(heard(y, sr)))
    r = SequenceMatcher(None, a, b, False).ratio()
    d, n = len(y) / sr, len(words(text))
    return r * (0.6 if d > 1.1 + 0.62 * n or d < 0.12 * n else 1.0)
