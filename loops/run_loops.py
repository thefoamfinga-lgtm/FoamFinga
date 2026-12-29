"""Make one physics loop and post it to the cheddar.chips TikTok (through its own Buffer login).

    python loops/run_loops.py              # random recipe, posted at TIKTOK_POST_TIME
    python loops/run_loops.py --mode rings

No text goes on the video; the words live only in the TikTok caption. A mode that has never been posted goes
first (so new ones debut right away); otherwise it avoids the last few modes, instruments and melodies.
If a mode crashes, another one is made instead. History: history/loops.json."""
import argparse, json, os, random, sys, traceback
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from loops import engine as E
from loops import sound
from pipeline import tiktok

HISTORY = ROOT / "history" / "loops.json"
CAPTIONS = {
    "grow": ["It grows every bounce", "Watch it fill the whole thing", "Every bounce it gets bigger...", "Wait for the end"],
    "multiply": ["Every bounce adds a ball", "It gets out of hand at the end", "One ball. Then..."],
    "rings": ["Can it escape?", "Wait for the last ring...", "It's trapped. Or is it?", "How long until it gets out?"],
    "polygons": ["Can it break out?", "Every wall has one gap", "Wait for the last one..."],
    "lines": ["Every bounce leaves a string", "It draws its own art", "Watch the pattern build"],
    "chaos": ["They all start in the same spot...", "Same start. Watch what happens.", "Chaos in 3... 2... 1..."],
    "split": ["Every bounce splits it", "One ball becomes 200", "It never stops splitting"],
    "shrink": ["The walls close in every bounce", "It runs out of room...", "Wait for the end"],
    "pendulums": ["Wait for them to line back up", "Every pendulum swings a little faster", "Watch the patterns"],
    "orbit": ["Caught in orbit", "They can't escape the center", "Hypnotic"],
    "galton": ["Every ball takes a random path...", "Random every time. Same shape every time.",
               "Watch the curve build itself", "Wait for the last ball"],
}
DEFAULT_CAPTIONS = ["Wait for the end", "So satisfying", "Watch till the end"]
TAGS = "#satisfying #oddlysatisfying #physics #simulation #asmr #fyp"


def log(*a):
    print(*a, flush=True)


def pick(rnd, options, recent):
    fresh = [o for o in options if o not in recent]
    return rnd.choice(fresh or list(options))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=list(E.MODES))
    args = ap.parse_args()
    hist = json.loads(HISTORY.read_text()) if HISTORY.exists() else []
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    rnd = random.Random(stamp)
    seen = {h.get("mode") for h in hist}
    new = [m for m in E.MODES if m not in seen and hist]          # brand-new modes debut first
    order = [args.mode] if args.mode else ([rnd.choice(new)] if new else [])
    recent_modes = [h.get("mode") for h in hist[-min(4, len(E.MODES) - 1):]]
    rest = [m for m in E.MODES if m not in order]
    rnd.shuffle(rest)
    order += sorted(rest, key=lambda m: m in recent_modes)        # unused-lately first, then the rest as backups
    instrument = pick(rnd, sound.INSTRUMENTS, [h.get("instrument") for h in hist[-4:]])
    melody = pick(rnd, sound.MELODIES, [h.get("melody") for h in hist[-8:]])
    strategy = rnd.choice(["melody", "melody", "melody", "rising", "pentatonic", "arp"])
    mp4 = info = None
    for mode in order[:4]:
        seed = rnd.randint(1, 10 ** 6)
        try:
            mp4, info = E.make(mode, seed, ROOT / "out" / f"{stamp}-loop-{mode}", instrument, strategy, melody, log)
            break
        except Exception:                                            # a broken mode shouldn't stop the day's post
            log(f"mode {mode} failed, trying another:\n{traceback.format_exc()}")
    if mp4 is None:
        log("every mode failed")
        return 1
    mode = info["mode"]
    caption = rnd.choice(CAPTIONS.get(mode, DEFAULT_CAPTIONS))
    if info["strategy"] == "melody" and mode != "pendulums":
        caption += f"\n\n🎵 {info['notes']} (public domain)"
    caption += f"\n\n{TAGS}"
    entry = dict(date=stamp, melody=info["notes"] if info["strategy"] == "melody" else None,
                 caption=caption.split("\n")[0], tiktok=None, **info)
    log(json.dumps(entry))
    if os.environ.get("DRY_RUN", "").lower() in ("1", "true"):
        log("DRY_RUN: not posting", mp4)
        return 0
    if not tiktok.ready():                # until the cheddar.chips Buffer key is added, just make the video
        log("cheddar.chips isn't connected yet (secret BUFFER_API_KEY_CHEDDAR); video made, not posted")
        return 0
    entry["tiktok"] = tiktok.post_short(mp4, {"tiktok_caption": caption}, {"lens": f"loop-{mode}"}, None,
                                        mp4.parent, None, log)
    hist.append(entry)
    HISTORY.parent.mkdir(exist_ok=True)
    HISTORY.write_text(json.dumps(hist, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
