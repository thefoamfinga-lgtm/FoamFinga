"""Design a narrator from a description and read a script in it, line by line (Qwen3-TTS, Apache-2.0). Nobody real is imitated. Runs in design.yml.
python tools/voice_design.py jobs/NAME.json VOICE OUTDIR   -> ref.wav, 00.wav, 01.wav ...; a saved jobs/voice/VOICE.wav is used again instead of a new design"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np, soundfile as sf, torch
from qwen_tts import Qwen3TTSModel
from tools.heard import score

J, v, out = json.loads(Path(sys.argv[1]).read_text()), sys.argv[2], Path(sys.argv[3]) / sys.argv[2]
out.mkdir(parents=True, exist_ok=True)
load = lambda n: Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-" + n, device_map="cpu", dtype=torch.float32)
saved = Path("jobs/voice") / f"{v}.wav"
if saved.exists():
    ref, sr = sf.read(saved, dtype="float32")
else:
    m = load("VoiceDesign"); best = None
    for seed in (7, 8, 9):
        torch.manual_seed(seed)
        w, sr = m.generate_voice_design(text=J["ref"], language="English", instruct=J["voices"][v], max_new_tokens=400)
        y = np.asarray(w[0], np.float32); r = score(y, sr, J["ref"]); print("design", seed, "%.2f" % r, "%.1fs" % (len(y) / sr), flush=True)
        if best is None or r > best[0] + 0.03:
            best = (r, y)
    ref = best[1]; del m
sf.write(out / "ref.wav", ref, sr)
m = load("Base")
pr = m.create_voice_clone_prompt(ref_audio=(ref, sr), ref_text=J["ref"])
for k, text in enumerate(J["lines"]):
    if J.get("only") and k not in J["only"]:                  # reworded lines only; the other recordings stay
        continue
    best = None
    for seed in (11, 12, 13, 14, 15):
        torch.manual_seed(seed)
        w, s2 = m.generate_voice_clone(text=text, language="English", voice_clone_prompt=pr, max_new_tokens=160)
        y = np.asarray(w[0], np.float32); r = score(y, s2, text)
        if best is None or r > best[0]:
            best = (r, y, s2)
        if r > 0.9:
            break
    print(k, "%.2f" % best[0], "%.1fs" % (len(best[1]) / best[2]), text, flush=True)
    sf.write(out / f"{k:02d}.wav", best[1], best[2])
