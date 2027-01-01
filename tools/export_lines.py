"""Write an episode's narration, one entry per spoken clause: python tools/export_lines.py goiania nyos ..."""
import importlib, json, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R))
from pipeline import voice as V
for name in sys.argv[1:]:
    script = R / "yourlife" / "episodes" / "scripts" / f"{name}.json"
    beats = json.loads(script.read_text())["lines"] if script.exists() else importlib.import_module(f"yourlife.episodes.{name}").BEATS
    d = {}
    for i, b in enumerate(beats):
        if script.exists() and '"hunt"' in script.read_text() and i in (0, 2):
            continue                                          # the same in every video: yourlife/voice/hunt
        say = b.get("say") or b["line"]
        if not say:
            continue                                          # a chapter card: nobody speaks
        for j, p in enumerate([p.strip() for p in V.PIECE.findall(say) if p.strip()] or [say]):
            if any(ch.isalpha() for ch in p):
                d[f"{i:02d}_{j}"] = p.replace("Goy-ahnia", "Goiânia").strip('"')
    o = R / "yourlife" / "voice" / name; o.mkdir(parents=True, exist_ok=True)
    (o / "lines.json").write_text(json.dumps(d, indent=1, ensure_ascii=False)); print(name, len(d), "clauses")
