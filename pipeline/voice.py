"""Narration with Kokoro, a free open-source (Apache-2.0) voice model that runs on the CPU.
Returns the audio file and a timeline of when each beat and caption chunk is spoken."""
import re
import numpy as np, soundfile as sf
from . import config as C, data
from .writer import BEATS

import json, re

VOWELS = "aeiouæɑɐɒɔəɛɜɪʊʌɚɝʏøœɤɯɵɘɞɨʉ"
MARKS = "ˈˌːˑ"
PUNCT = ",.!?;:…—"
LEXICON = {k: v for k, v in json.loads((C.ROOT / "assets" / "pronunciations.json").read_text(encoding="utf-8")).items()
           if not k.startswith("_")}


def boston(ph):
    """Boston-style non-rhotic accent on espeak IPA.
    Drops an r unless a vowel follows (also across a word gap, like a real Boston linking r),
    and replaces it with the 'uh' glide Bostonians use: year -> yee-uh, there -> theh-uh, car -> cah."""
    ph = re.sub(r"ɜː?ɹ(?=[ˈˌ]?[" + VOWELS + "])", "ʌɹ", ph)    # Burrow, hurry, Murray -> BUH-roh (smoother)
    ph = ph.replace("ɑːɹ", "aː").replace("ɑɹ", "aː")            # park the car -> pahk the cah
    ph = ph.replace("aɪɚ", "aɪə").replace("aʊɚ", "aʊə")          # fire -> fiah, hour -> ouah
    ph = ph.replace("ɚ", "ə").replace("ɝ", "ɜː")                # fingered -> fingah'd
    out, n = [], len(ph)
    for i, ch in enumerate(ph):
        if ch == "ɹ":
            j = i + 1
            while j < n and (ph[j] in MARKS or ph[j] == " "):
                j += 1
            nxt = ph[j] if j < n else "."
            prev = ph[i - 1] if i > 0 else " "
            if nxt not in VOWELS and (prev in VOWELS or prev in MARKS):
                if prev in "ɪɛʊ":                               # year, there, sure -> glide to 'uh'
                    out.append("ə")
                continue
        out.append(ch)
    return "".join(out)


def _possessive(ph):
    return ph + ("ɪz" if ph[-1] in "sz" else "s" if ph[-1] in "ptkfθ" else "z")


_SPECIAL = None
def _special_re():
    global _SPECIAL
    if _SPECIAL is None:
        names = sorted(LEXICON, key=len, reverse=True)
        lex = "|".join(re.escape(n) for n in names)
        _SPECIAL = re.compile(rf"\b(?:{lex}|Ma?c[A-Z][a-z]+|[A-Z][a-z]+-[A-Z][a-z]+|[A-Z][a-z]*'[A-Z][a-z]+)(?:'s)?\b")
    return _SPECIAL


def to_phonemes(k, text):
    """Phonemize, using the name dictionary for tricky names and keeping odd names in one smooth word."""
    parts, last = [], 0
    def run(t):
        if not t.strip():
            return
        if all(ch in PUNCT + " " for ch in t):
            parts.append(t.strip()); return
        parts.append(k.tokenizer.phonemize(t.strip(), "en-us"))
    for m in _special_re().finditer(text):
        run(text[last:m.start()])
        word = m.group(0); poss = word.endswith("'s")
        base = word[:-2] if poss else word
        ph = LEXICON.get(base) or k.tokenizer.phonemize(base, "en-us").replace(" ", "")
        parts.append(_possessive(ph) if poss else ph)
        last = m.end()
    run(text[last:])
    ph = " ".join(p for p in parts if p)
    return re.sub(r"\s+([" + re.escape(PUNCT) + "])", r"\1", ph)


def _voice(k):
    """VOICE can be one voice or a blend, e.g. 'am_michael:0.6,am_fenrir:0.4'."""
    if ":" not in C.VOICE:
        return C.VOICE
    style = None
    for part in C.VOICE.split(","):
        name, w = part.split(":")
        s = k.get_voice_style(name.strip()) * float(w)
        style = s if style is None else style + s
    return style


def speak(k, text):
    ph = to_phonemes(k, text)
    if C.VOICE_ACCENT == "boston":
        ph = boston(ph)
    return k.create(ph, voice=_voice(k), speed=C.VOICE_SPEED, lang="en-us", is_phonemes=True,
                    sentence_pause=C.SENTENCE_PAUSE, clause_pause=C.COMMA_PAUSE)


PAUSE = {"catch_intro": 0.8, "catch_outro": 0.9, "hook": 0.35, "axes": 0.2, "axes_x": 0.1, "axes_y": 0.3, "dots": 0.1, "dots_names": 0.35,
         "leader": 0.25, "leader_stats": 0.35, "gap": 0.4, "history": 0.3, "history_top": 0.2,
         "history_names": 0.3, "history_rank": 0.4, "outro": 0.35, "outro_cta": 0.3}
SR = 24000


def _model():
    from kokoro_onnx import Kokoro
    d = C.CACHE / "kokoro"
    m = data.download(C.KOKORO_URL + "kokoro-v1.0.onnx", d / "kokoro-v1.0.onnx")
    v = data.download(C.KOKORO_URL + "voices-v1.0.bin", d / "voices-v1.0.bin")
    return Kokoro(str(m), str(v))


# Silence after punctuation. Kokoro ignores punctuation pauses when given phonemes,
# so the narration is synthesized clause by clause and these gaps are inserted here.
PUNCT_PAUSE = {",": 0.22, ";": 0.3, ":": 0.3, ".": 0.42, "!": 0.42, "?": 0.48, "…": 0.8}
PIECE = re.compile(r"[^,;:.!?…]+(?:\.\.\.|[,;:.!?…])*")


def _end_pause(piece):
    p = piece.rstrip()
    if p.endswith("...") or p.endswith("…"):
        return PUNCT_PAUSE["…"]
    return PUNCT_PAUSE.get(p[-1:], 0.0) if p else 0.0


def _trim(a):
    idx = np.where(np.abs(a) > 0.01)[0]
    return a[max(idx[0] - 240, 0): idx[-1] + 480] if len(idx) else a


def narrate(script, out_wav, order=None, pauses=None, lead=0.6):
    """order: beat names in speaking order (default: the Shorts BEATS); pauses: silence after each beat."""
    k = _model()
    pauses = PAUSE if pauses is None else pauses
    audio = [np.zeros(int(lead * SR), np.float32)]
    t, segs = lead, []
    for beat in (order or BEATS):
        chunks = script["beats"].get(beat)
        if not chunks:
            continue
        # split every chunk's words at punctuation; a clause ends at any piece that ends in punctuation
        pieces = []                         # (chunk index, text, pause after)
        for ci, ch in enumerate(chunks):
            for p in PIECE.findall(ch["say"]) or [ch["say"]]:
                if p.strip():
                    pieces.append((ci, p.strip(), _end_pause(p)))
        starts, ends = {}, {}
        seg_start, clause = t, []
        for i, (ci, text, pause) in enumerate(pieces):
            clause.append((ci, text))
            last = i == len(pieces) - 1
            if pause > 0 or last:
                a, _ = speak(k, " ".join(x for _, x in clause))
                a = _trim(a.astype(np.float32))
                dur = len(a) / SR
                w = np.array([len(x) + 3 for _, x in clause], float); w /= w.sum()
                edges = t + np.concatenate([[0], np.cumsum(w)]) * dur
                for j, (cj, _) in enumerate(clause):
                    starts.setdefault(cj, float(edges[j])); ends[cj] = float(edges[j + 1])
                audio.append(a); t += dur
                if not last:
                    audio.append(np.zeros(int(pause * SR), np.float32)); t += pause
                else:
                    tail = max(pauses.get(beat, 0.3), pause)
                    seg_end = t
                    audio.append(np.zeros(int(tail * SR), np.float32)); t += tail
                clause = []
        segs.append({"scene": beat, "start": seg_start, "end": seg_end,
                     "chunks": [{"text": ch["cap"], "start": starts.get(i, seg_start), "end": ends.get(i, seg_end)}
                                for i, ch in enumerate(chunks)]})
    full = np.concatenate(audio)
    full = full / max(1e-6, float(np.abs(full).max())) * 0.89
    sf.write(out_wav, full, SR)
    return {"duration": len(full) / SR, "segments": segs}
