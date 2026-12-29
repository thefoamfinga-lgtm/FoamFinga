"""Render every shot of an episode as one still each (cached), plus a contact sheet.

    python blender/render_episode.py charger OUT_DIR [--preview] [--only id,id]"""
import importlib, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "episodes")]
import lowpoly as L


def shots(ep):
    seen = {}
    for line, say, sh in ep.BEATS:
        for sid, fn, fx in sh:
            key = fn.__name__ if fn.__name__ != "<lambda>" else sid
            seen.setdefault(key, (sid, fn))
    return seen


def key_of(sid, fn):
    return fn.__name__ if fn.__name__ != "<lambda>" else sid


def main():
    name, out = sys.argv[1], Path(sys.argv[2])
    preview = "--preview" in sys.argv
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
    force = "--force" in sys.argv
    ep = importlib.import_module(name)
    out.mkdir(parents=True, exist_ok=True)
    res, samples = ((360, 640), 6) if preview else ((720, 1280), 12)
    for key, (sid, fn) in shots(ep).items():
        if only and key not in only and sid not in only:
            continue
        f = out / f"{key}.png"
        if f.exists() and not force and not only:
            continue
        t = time.time()
        L.reset(res, samples)
        fn()
        L.render(f)
        print(f"{key}: {time.time() - t:.1f}s", flush=True)


if __name__ == "__main__":
    main()
