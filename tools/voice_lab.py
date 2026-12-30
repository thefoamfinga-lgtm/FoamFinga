"""Narrate an episode in a designed voice with Qwen3-TTS (Apache-2.0; one of the engines in VoiceStudio). Runs on GitHub Actions.
1) VoiceDesign invents the voice from a description. 2) The Base model reads every clause in that same voice, so it stays one person.
No real person's voice is used or imitated.  python tools/voice_lab.py design|VOICE:PART/PARTS EPISODE OUTDIR"""
import json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np, soundfile as sf, torch
from qwen_tts import Qwen3TTSModel

OLD = ("An old American man in his seventies with a very deep, gravelly, worn-out voice, as if he saw all of this happen and has never slept since. "
       "Dry, bleak, slow, low pitch, long pauses. ")
VOICES = {
    "soft": OLD + "He speaks very softly and quietly, almost under his breath, right up against the microphone, gentle and breathy, like telling a secret to a child in the dark.",
    "whisper": OLD + "He is whispering. The whole time he only whispers, breathy and hoarse with almost no voice, lips touching the microphone, like someone in the room must not wake up.",
}
REF = ("You must get off here. Something in the dark is glowing. She sits in the dust, and she shows her mother how she glows. "
       "One by one, the people around you get sick.")
EXTRA = {"g1": "Goy-ahnia, Brazil.", "g2": "Goyânia, Brazil.", "g3": "Goy-yah-nya, Brazil.", "h1": "Look up the Goy-ahnia accident.", "h2": "Look up the Goyânia accident.", "h3": "Look up the Goy-yah-nya accident."}

what, ep, out = sys.argv[1], sys.argv[2], Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
load = lambda n: Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-" + n, device_map="cpu", dtype=torch.float32)
if what == "design":
    m = load("VoiceDesign")
    for k, d in VOICES.items():
        torch.manual_seed(7)
        w, sr = m.generate_voice_design(text=REF, language="English", instruct=d, max_new_tokens=500)
        sf.write(out / f"ref_{k}.wav", np.asarray(w[0], np.float32), sr); print("ref", k, len(w[0]) / sr, flush=True)
elif what.startswith("saved:"):                             # saved:PART/PARTS "ep1 ep2": the channel's narrator (yourlife/voice/ref) reads new lines
    a, b = map(int, what.split(":")[1].split("/"))
    jobs = [(e, q, t) for e in ep.split() for q, t in json.loads((Path("yourlife/voice") / e / "lines.json").read_text()).items()]
    have = Path("/tmp/have")                                # what the branch `voices` already has: only missing or reworded lines are read
    old = lambda e, q, t: (have / e / f"{q}.wav").exists() and (not (have / e / f"{q}.txt").exists() or (have / e / f"{q}.txt").read_text() == t)
    jobs = [j for j in jobs if not old(*j)][a::b]
    print(len(jobs), "lines to read", flush=True)
    if not jobs:
        sys.exit(0)
    m = load("Base")
    ref, sr = sf.read("yourlife/voice/ref/ref_whisper.wav", dtype="float32")
    pr = m.create_voice_clone_prompt(ref_audio=(ref, sr), ref_text=REF)
    if any(q.startswith("w_") for _, q, _ in jobs):         # w_*: really whispered, from the same narrator with his vocal cords taken out (dread.air)
        r2, s3 = sf.read("yourlife/voice/ref/ref_air.wav", dtype="float32")
        pr2 = m.create_voice_clone_prompt(ref_audio=(r2, s3), ref_text=REF)
    from tools.heard import score                            # speech recognition: a line that was misread is read again
    for e, q, text in jobs:
        t, best = time.time(), None
        for seed in (11, 12, 13, 14):
            torch.manual_seed(seed + (int(q[2:]) if q.startswith("w_") else 0))
            w, s2 = m.generate_voice_clone(text=text, language="English", voice_clone_prompt=pr2 if q.startswith("w_") else pr, max_new_tokens=130)
            r = 1.0 if q.startswith("w_") else score(np.asarray(w[0], np.float32), s2, text)
            if best is None or r > best[0]:
                best = (r, w, s2)
            if r >= 0.82:
                break
        r, w, s2 = best
        print("heard %.2f" % r, "LOOK" if r < 0.7 else "", flush=True)
        (out / e).mkdir(exist_ok=True)
        sf.write(out / e / f"{q}.wav", np.asarray(w[0], np.float32), s2)
        (out / e / f"{q}.txt").write_text(text)
        print(e, q, "%.1fs audio, %.0fs" % (len(w[0]) / s2, time.time() - t), flush=True)
else:                                                       # read VOICE:PART/PARTS, e.g. whisper:0/3
    k, part = what.split(":"); a, b = map(int, part.split("/"))
    lines = json.loads((Path("yourlife/voice") / ep / "lines.json").read_text())
    if ep == "goiania":
        lines.update(EXTRA)
    m = load("Base")
    ref, sr = sf.read(out / f"ref_{k}.wav", dtype="float32")
    pr = m.create_voice_clone_prompt(ref_audio=(ref, sr), ref_text=REF)
    (out / k).mkdir(exist_ok=True)
    for q in list(lines)[a::b]:
        t = time.time()
        torch.manual_seed(11)
        w, s2 = m.generate_voice_clone(text=lines[q], language="English", voice_clone_prompt=pr, max_new_tokens=130)
        sf.write(out / k / f"{q}.wav", np.asarray(w[0], np.float32), s2)
        print(k, q, "%.1fs audio, %.0fs" % (len(w[0]) / s2, time.time() - t), flush=True)
