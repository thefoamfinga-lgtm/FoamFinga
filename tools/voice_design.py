"""Design a narrator from a description and read a script in it, line by line (Qwen3-TTS, Apache-2.0). Nobody real is imitated. Runs in design.yml.
python tools/voice_design.py jobs/NAME.json VOICE OUTDIR   -> ref.wav, 00.wav, 01.wav ...; a saved jobs/voice/VOICE.wav is used again instead of a new design"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np, soundfile as sf, torch
from qwen_tts import Qwen3TTSModel
from tools.heard import exact, score


def say(x):
    """words in CAPS are for the captions only: the voice reads them wrong"""
    import re; return re.sub(r"\b[A-Z]{2,}\b", lambda m: m[0].lower(), x)

def pitch(y, sr):
    """middle of the voice's pitch in Hz: a grown man is about 85 to 200, even excited; 250 and up sounds like a child"""
    n, P = int(.04 * sr), []
    for i in range(0, len(y) - n, n // 2):
        z = y[i:i + n] - y[i:i + n].mean()
        if np.sqrt((z ** 2).mean()) > .03:
            a = np.correlate(z, z, "full")[n - 1:]; lo, hi = int(sr / 400), int(sr / 70); k = lo + a[lo:hi].argmax()
            if a[k] > .5 * a[0]:
                P.append(sr / k)
    return float(np.median(P)) if P else 999.0


J, v, out = json.loads(Path(sys.argv[1]).read_text()), sys.argv[2], Path(sys.argv[3]) / sys.argv[2]
out.mkdir(parents=True, exist_ok=True)
REF = J.get("refs", {}).get(v, J["ref"]); HZ = J.get("pitch"); HZ = HZ.get(v) if isinstance(HZ, dict) else HZ
LINES = [(k, x) for k, x in enumerate(J["lines"]) if isinstance(x, str)] or [(k, x[1]) for k, x in enumerate(J["lines"]) if x[0] == J.get("same_lines_as", {}).get(v, v)]      # [who, words]: every voice reads its own lines
def load(n):
    """the model's site is sometimes busy: wait and ask again"""
    import time
    for k in range(4):
        try:
            return Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-" + n, device_map="cpu", dtype=torch.float32)
        except OSError as e:
            if k == 3:
                raise
            print("model not there yet, waiting:", str(e)[:120], flush=True); time.sleep(90 * (k + 1))



saved = Path("jobs/voice") / f"{v}.wav"
if saved.exists():
    ref, sr = sf.read(saved, dtype="float32")
else:
    m = load("VoiceDesign"); best = None; want = HZ; LIKE = J.get("like", {}).get(v); ALL = []
    for seed in range(7, 17 if want else 10):
        torch.manual_seed(seed)
        w, sr = m.generate_voice_design(text=REF, language="English", instruct=J["voices"][v], max_new_tokens=400)
        y = np.asarray(w[0], np.float32); r = score(y, sr, REF); hz = pitch(y, sr); print("design", seed, "%.2f" % r, "%.1fs" % (len(y) / sr), "%.0f Hz" % hz, flush=True)
        q = r - (abs(np.log2(hz / want)) if want else 0)
        ALL.append((y, r, hz))
        if LIKE:
            sf.write(out / f"design_{seed}.wav", y, sr)
        if best is None or q > best[0] + 0.03:
            best = (q, y)
        if not LIKE and want and r > .95 and abs(np.log2(hz / want)) < .2:
            break
    ref = best[1]; del m
    if LIKE:                                                   # a new mood for a known voice: of all designs the one that sounds most like the saved voice LIKE
        m = load("Base"); o, so = sf.read(Path("jobs/voice") / f"{LIKE}.wav", dtype="float32"); e = lambda y, s, t: (lambda x: x / x.norm())(m.create_voice_clone_prompt(ref_audio=(y, s), ref_text=t)[0].ref_spk_embedding.float().flatten()); base = e(o, so, J["refs"][LIKE]); R = []
        for i, (y, r, hz) in enumerate(ALL):
            sim = float((e(y, sr, REF) * base).sum()); R.append(sim - .35 * abs(float(np.log2(hz / HZ))) - 2 * max(0.0, .93 - r)); print("   design", i, "like %s %.3f" % (LIKE, sim), "%.0f Hz" % hz, "words %.2f" % r, flush=True)
        ref = ALL[int(np.argmax(R))][0]; del m
sf.write(out / "ref.wav", ref, sr)
m = load("Base")
pr = m.create_voice_clone_prompt(ref_audio=(ref, sr), ref_text=REF)
SAME = v in J.get("match", [])                                 # one voice from the first to the last line: several takes, the one closest to the sample wins


def who(y, sr, text):
    """the model's own fingerprint of a speaker"""
    e = m.create_voice_clone_prompt(ref_audio=(y, sr), ref_text=text)[0].ref_spk_embedding.float().flatten(); return e / e.norm()


if SAME:
    me = who(ref, sr, REF)
for k, text in LINES:
    if J.get("only") and k not in J["only"]:                  # reworded lines only; the other recordings stay
        continue
    best = None
    for seed in range(11, 19 if SAME else 16):
        torch.manual_seed(seed)
        w, s2 = m.generate_voice_clone(text=say(text), language="English", voice_clone_prompt=pr, max_new_tokens=160)
        y = np.asarray(w[0], np.float32); r = score(y, s2, text) - (0.5 * max(0.0, float(np.log2(pitch(y, s2) / HZ)) - 0.45) if HZ else 0)
        if SAME:
            sim, hz = float((who(y, s2, text) * me).sum()), pitch(y, s2); ok, h = exact(y, s2, text); r = sim - 0.35 * abs(float(np.log2(hz / HZ))) - 2 * (1 - ok); print("   take", k, seed, "words %.2f same voice %.3f %.0f Hz" % (ok, sim, hz), h if ok < 1 else "", flush=True)
        if best is None or r > best[0]:
            best = (r, y, s2)
        if r > 0.9 and not SAME:
            break
    print(k, "%.2f" % best[0], "%.1fs" % (len(best[1]) / best[2]), "%.0f Hz" % pitch(best[1], best[2]), text, flush=True)
    sf.write(out / f"{k:02d}.wav", best[1], best[2])
