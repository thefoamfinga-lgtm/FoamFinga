"""Make one "In this town..." meme video (Huss Huss Huss format) from a short script.

Format (from the trend): the rule (2-3 s) -> three escalating examples (2-3 s each) -> hard cut to the one guy doing
the opposite, "huss, huss, huss" -> a flat deadpan last line, ending on his face. Blocky toy world rendered in
Blender, deadpan Kokoro voice, plain white lowercase captions across the middle, 15-25 seconds, 9:16."""
import json, math, os, re, subprocess, sys, time
from pathlib import Path
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
import bpy
import blocky as B

FPS = 20
SR = 24000
VOICE = os.environ.get("SLOP_VOICE", "am_liam")
SPEED = float(os.environ.get("SLOP_SPEED", "0.92"))
HUSS_BEAT = 0.55
KOKORO = Path(__file__).resolve().parents[1] / ".cache" / "kokoro"
FONT = next((str(p) for p in (Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
                               Path(__file__).resolve().parents[1] / "assets" / "fonts" / "Inter-Bold.otf") if p.exists()),
            str(Path(__file__).resolve().parents[1] / "assets" / "fonts" / "Anton-Regular.ttf"))

HERO = dict(shirt="#A8C8EE", pants="#1C2A4A", hat="cap", hat_color="#1F3E8C", logo="★", logo_color="#FFD23F")


# ------------------------------------------------------------------ voice
_K = None
def tts(text):
    global _K
    if _K is None:
        from kokoro_onnx import Kokoro
        _K = Kokoro(str(KOKORO / "kokoro-v1.0.onnx"), str(KOKORO / "voices-v1.0.bin"))
    a, sr = _K.create(text, voice=VOICE, speed=SPEED, lang="en-us")
    assert sr == SR
    a = np.asarray(a, dtype=np.float32)
    nz = np.where(np.abs(a) > 0.01)[0]                    # trim silence at both ends
    return a[max(0, nz[0] - 200): nz[-1] + 400] if len(nz) else a


def breath(dur=0.28, seed=0):
    """A sharp exhale: band-passed noise with a fast attack, so each "huss" lands like real effort."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    x = rng.standard_normal(n).astype(np.float32)
    f = np.fft.rfft(x)
    fr = np.fft.rfftfreq(n, 1 / SR)
    f *= np.exp(-((fr - 2600) / 1800) ** 2)
    x = np.fft.irfft(f, n).astype(np.float32)
    env = np.minimum(1, np.arange(n) / (0.02 * SR)) * np.exp(-np.arange(n) / (0.09 * SR))
    return 0.35 * x * env / (np.abs(x).max() + 1e-9)


def party_bass(dur, bpm=124):
    """Muffled party thump for the town shots (synthesized, so no music rights involved)."""
    n = int(dur * SR)
    out = np.zeros(n, np.float32)
    step = 60 / bpm
    k = np.arange(int(0.25 * SR)) / SR
    kick = (np.sin(2 * np.pi * (55 + 90 * np.exp(-k * 30)) * k) * np.exp(-k * 9)).astype(np.float32)
    t = 0.0
    while t < dur:
        i = int(t * SR)
        seg = kick[: max(0, min(len(kick), n - i))]
        out[i:i + len(seg)] += seg
        t += step
    return 0.22 * out


# ------------------------------------------------------------------ scenes
def _push(cam, start, end, target, t, dur):
    u = min(1.0, t / max(dur, 1e-6))
    u = u * u * (3 - 2 * u)
    cam.location = tuple(a + (b - a) * u for a, b in zip(start, end))
    B.aim(cam, target)


def scene_party_wide(shot):
    ds = B.party_yard(dancers=5)
    c0, c1, tgt = (1.5, -17, 5.5), (1.0, -13.5, 4.6), (0, 4, 2.8)
    cam = B.camera(c0, tgt, lens=26)
    def update(t, talk):
        for i, g in enumerate(ds):
            g.pose(t, "dance", phase=i * 1.3)
        _push(cam, c0, c1, tgt, t, shot["dur"])
    return update


def scene_party_close(shot):
    ds = B.party_yard(dancers=3, seed=11)
    c0, c1, tgt = (-1.0, -10.5, 3.6), (-0.6, -9.2, 3.4), (0, 2.5, 2.8)
    cam = B.camera(c0, tgt, lens=28)
    def update(t, talk):
        for i, g in enumerate(ds):
            g.pose(t, "dance", phase=i * 2.1)
        _push(cam, c0, c1, tgt, t, shot["dur"])
    return update


def scene_mailman(shot):
    B.night_street(seed=5)
    m = B.Guy(-3, 4, rot=0.2, shirt="#3E5C9A", pants="#2B3550", hat="cap", hat_color="#24304F", prop="bag",
              logo="✉", logo_color="#F2F2F2")
    m.root["base_rot"] = m.root.rotation_euler[2]
    B.light("POINT", (-6, 6, 5), 400, B.hexc("#FF3DD6"))
    c0, c1, tgt = (0, -7.5, 3.5), (-0.4, -6.3, 3.4), (-3, 4, 3.0)
    cam = B.camera(c0, tgt, lens=35)
    def update(t, talk):
        m.pose(t, "dance")
        _push(cam, c0, c1, tgt, t, shot["dur"])
    return update


def scene_dog(shot):
    B.party_yard(dancers=0, seed=3)
    d = B.Dog(0, 2, rot=0.5)
    c0, c1, tgt = (2.8, -5.0, 2.3), (2.2, -4.0, 2.1), (0, 2, 1.4)
    cam = B.camera(c0, tgt, lens=35)
    def update(t, talk):
        d.pose(t)
        _push(cam, c0, c1, tgt, t, shot["dur"])
    return update


def scene_court(shot):
    B.court()
    hero = B.Guy(1.5, 2, rot=0.15, **HERO)
    bb = B.ball((0, 0, 0), 0.42, B.hexc("#D9561C"), rough=0.6)
    c0, c1, tgt = (5.5, -9, 4.6), (4.8, -7.6, 4.3), (1.5, 2, 3.0)
    cam = B.camera(c0, tgt, lens=35)
    def update(t, talk):
        hero.pose(t, "dribble", talk=talk, beat=HUSS_BEAT, phase=shot.get("dribble_phase", 0.0), ball=bb)
        _push(cam, c0, c1, tgt, t, shot["dur"])
    return update


def scene_face(shot):
    B.court()
    hero = B.Guy(1.5, 2, rot=0.15, **HERO)
    c0, c1, tgt = (2.5, -5.6, 4.7), (2.3, -4.9, 4.6), (1.5, 2, 4.3)
    cam = B.camera(c0, tgt, lens=50)
    def update(t, talk):
        hero.pose(t, "idle", talk=talk)
        _push(cam, c0, c1, tgt, t, shot["dur"])
    return update


SCENES = {"party_wide": scene_party_wide, "party_close": scene_party_close, "mailman": scene_mailman,
          "dog": scene_dog, "court": scene_court, "face": scene_face}
TALKS = {"court", "face"}          # the hero narrates on screen in these (lip-dub style)
PARTY = {"party_wide", "party_close", "mailman", "dog"}


# ------------------------------------------------------------------ build
def plan_audio(shots):
    """Voice each line, lay out the shots, and return the full soundtrack plus per-shot timing."""
    t, parts = 0.0, []
    for i, sh in enumerate(shots):
        v = tts(sh["line"])
        dur = len(v) / SR + 0.25
        sh["voice_at"], sh["voice"] = t + 0.08, v
        sh["huss_at"] = []
        if sh.get("huss"):
            first = t + dur + 0.15
            sh["huss_at"] = [first + k * HUSS_BEAT for k in range(sh["huss"])]
            dur += 0.15 + sh["huss"] * HUSS_BEAT + 0.2
            sh["dribble_phase"] = -(sh["huss_at"][0] - t) + HUSS_BEAT * 0.5   # ball hits the floor on each huss
        dur += sh.get("hold", 0.0)
        sh["start"], sh["dur"] = t, dur
        t += dur
    total = t
    mix = np.zeros(int(total * SR) + SR, np.float32)
    talk_env = np.zeros(int(total * FPS) + 2, np.float32)
    def place(a, at):
        i = int(at * SR)
        mix[i:i + len(a)] += a[: len(mix) - i]
    huss = tts("Huss.")
    for i, sh in enumerate(shots):
        place(sh["voice"], sh["voice_at"])
        for k, h in enumerate(sh["huss_at"]):
            place(0.9 * huss, h - 0.05)
            place(breath(seed=k), h)
        if sh["scene"] in PARTY:
            place(party_bass(sh["dur"]), sh["start"])
        if sh["scene"] in TALKS:                              # mouth follows the voice loudness
            segs = [(sh["voice_at"], sh["voice"])] + [(h - 0.05, huss) for h in sh["huss_at"]]
            for at, a in segs:
                hop = SR // FPS
                for f in range(len(a) // hop):
                    gf = int(round(at * FPS)) + f
                    if gf < len(talk_env):
                        talk_env[gf] = max(talk_env[gf], float(np.sqrt(np.mean(a[f * hop:(f + 1) * hop] ** 2))) * 6)
    mix /= max(1.0, np.abs(mix).max() / 0.9)
    return shots, mix[: int(total * SR)], np.clip(talk_env, 0, 1), total


def caption(img, line):
    """Plain white lowercase text across the middle, like the trend's captions."""
    W, H = img.size
    d = ImageDraw.Draw(img)
    size = int(W * 0.075)
    f = ImageFont.truetype(FONT, size)
    lines = []
    for sentence in re.split(r"(?<=[.!?])\s+", line.lower().strip()):     # new sentence, new line
        cur = ""
        for w in sentence.split():
            nxt = (cur + " " + w).strip()
            if f.getlength(nxt) > W * 0.84 and cur:
                lines.append(cur); cur = w
            else:
                cur = nxt
        lines.append(cur)
    y = H * 0.66 - len(lines) * size * 0.6           # just below the middle, so faces stay visible
    for ln in lines:
        x = (W - f.getlength(ln)) / 2
        d.text((x, y), ln, font=f, fill=(255, 255, 255), stroke_width=max(2, size // 14), stroke_fill=(0, 0, 0))
        y += size * 1.2
    return img


def render(shots, talk_env, frames_dir):
    frames_dir.mkdir(parents=True, exist_ok=True)
    gi = 0
    for sh in shots:
        n = int(round(sh["dur"] * FPS))
        B.reset(samples=int(os.environ.get("SLOP_SAMPLES", "8")))
        update = SCENES[sh["scene"]](sh)
        sc = bpy.context.scene
        t0 = time.time()
        for f in range(n):
            out = frames_dir / f"f{gi:05d}.png"
            if not out.exists():
                talk = float(talk_env[min(gi, len(talk_env) - 1)]) if sh["scene"] in TALKS else 0.0
                update(f / FPS, talk)
                sc.render.filepath = str(out)
                bpy.ops.render.render(write_still=True)
            gi += 1
        print(f"shot {sh['scene']}: {n} frames in {time.time() - t0:.0f}s", flush=True)
    return gi


def finish(shots, frames_dir, wav, out_mp4, n):
    """Captions on, upscale to 1080x1920 (soft, low-res look kept on purpose), mux the audio."""
    cap_dir = frames_dir.parent / "cap"
    cap_dir.mkdir(exist_ok=True)
    gi = 0
    for sh in shots:
        k = int(round(sh["dur"] * FPS))
        for _ in range(k):
            im = Image.open(frames_dir / f"f{gi:05d}.png").convert("RGB").resize((1080, 1920), Image.BICUBIC)
            label = sh["line"] if not sh["huss_at"] or gi / FPS < sh["huss_at"][0] - 0.1 else \
                " ".join(["huss"] * (1 + sum(gi / FPS >= h - 0.1 for h in sh["huss_at"][1:])))
            caption(im, label).save(cap_dir / f"c{gi:05d}.png")
            gi += 1
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", str(cap_dir / "c%05d.png"), "-i", str(wav),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-r", "30",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(out_mp4)], check=True)


def make(script, work):
    work = Path(work)
    work.mkdir(parents=True, exist_ok=True)
    shots, mix, talk_env, total = plan_audio([dict(s) for s in script["shots"]])
    sf.write(work / "audio.wav", mix, SR)
    (work / "plan.json").write_text(json.dumps([{k: v for k, v in s.items() if k != "voice"} for s in shots], indent=1))
    print(f"{total:.1f}s, {int(total * FPS)} frames", flush=True)
    n = render(shots, talk_env, work / "frames")
    finish(shots, work / "frames", work / "audio.wav", work / "video.mp4", n)
    return work / "video.mp4"


DEMO = {"shots": [
    {"scene": "party_wide", "line": "in this town, everybody goes out partying."},
    {"scene": "party_close", "line": "the neighbors party."},
    {"scene": "mailman", "line": "the mailman parties."},
    {"scene": "dog", "line": "even the dog parties."},
    {"scene": "court", "line": "except me.", "huss": 3},
    {"scene": "face", "line": "they have fun. i have a jumpshot.", "hold": 1.0},
]}

if __name__ == "__main__":
    print(make(DEMO, sys.argv[1] if len(sys.argv) > 1 else "/tmp/huss/demo"))
