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


def exact(y, sr, text, model="small.en"):
    """(share of the words that were understood exactly, what was understood): a bigger recogniser, word by word. One wrong word shows here; in score() it hides"""
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    if model not in _M:
        _M[model] = WhisperModel(model, device="cpu", compute_type="int8")
    y = resample_poly(y, 16000, sr).astype(np.float32); y = np.concatenate([np.zeros(6000, np.float32), y / max(1e-6, abs(y).max()) * 0.7, np.zeros(9000, np.float32)])
    h = " ".join(x.text for x in _M[model].transcribe(y, language="en", beam_size=5)[0]); a, b = words(text), words(h); return sum(m.size for m in SequenceMatcher(None, a, b, False).get_matching_blocks()) / max(len(a), len(b), 1), h.strip()
