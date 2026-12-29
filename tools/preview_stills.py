"""Render a few still frames of a Short without the voice model, for checking a sport's charts and text.

    python tools/preview_stills.py nba            # best NBA story
    python tools/preview_stills.py cfb --lens rush
Writes PNGs to out/preview/<sport>/ and prints the template script.
"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import sports, writer, render, voice, config as C


def fake_timeline(script, per_word=0.36, gap=0.3):
    t, segs = 0.6, []
    for beat in voice.BEATS:
        chunks = script["beats"].get(beat)
        if not chunks:
            continue
        start, out = t, []
        for ch in chunks:
            d = max(0.5, per_word * len(ch["say"].split()))
            out.append({"text": ch["cap"], "start": t, "end": t + d})
            t += d
        segs.append({"scene": beat, "start": start, "end": t, "chunks": out})
        t += gap
    return {"duration": t, "segments": segs}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sport"); ap.add_argument("--lens"); ap.add_argument("--n", type=int, default=1)
    a = ap.parse_args()
    b = sports.LOADERS[a.sport]()
    cands = [c for c in b["cands"] if not a.lens or c["lens"] == a.lens]
    print(a.sport, "fresh" if b["fresh"] else "NOT fresh", len(b["cands"]), "candidates")
    for s in cands[:a.n]:
        script = writer.template_script(s)
        tl = fake_timeline(script)
        out = C.OUT / "preview" / a.sport / s["lens"]
        times = [seg["start"] + 0.9 * (seg["end"] - seg["start"]) for seg in tl["segments"]]
        render.render_frames(s, script, tl, b["team_cols"], out, still_times=times)
        print(s["id"], s["leader"]["name"], s["leader"]["team"], "->", out)
        print(" title:", script["title"])
        for beat in voice.BEATS:
            if script["beats"].get(beat):
                print(f"  {beat:15s}", " ".join(ch["say"] for ch in script["beats"][beat]))


if __name__ == "__main__":
    main()
