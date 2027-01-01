"""Every finished episode loads, has a shot for each line, and never repeats a scene change."""
import importlib
from pathlib import Path

import pytest

from yourlife import cuts

EPS = sorted(p.stem for p in (Path(__file__).parents[1] / "yourlife/episodes/scripts").glob("*.json"))
LONG = [e for e in EPS if (Path(__file__).parents[1] / f"yourlife/long/{e}.py").exists()]
EPS = [e for e in EPS if e not in LONG]


@pytest.mark.parametrize("ep", EPS)
def test_episode(ep):
    m = importlib.import_module("yourlife.episodes." + ep)
    cuts.check(m.BEATS)
    assert all(b["out"] in cuts.OUT for b in m.BEATS if b.get("out"))
    if m.BEATS[0]["line"] == "One of these serial killers is after you.":      # hunt.py, since 12/30/2026
        assert m.BEATS[2]["line"] == "You are absolutely cooked." and m.BEATS[-1]["line"].startswith("Look up ")
    elif m.BEATS[0].get("raw"):                              # the globe
        assert m.BEATS[0]["line"] == "Where did you die in your past life?" and m.BEATS[-1]["line"].startswith("Look up ")
        assert "Going down" not in m.BEATS[-1]["line"] + m.BEATS[-1]["say"]
    else:
        assert m.BEATS[0]["line"].startswith("You must get off here.") and m.BEATS[-1]["line"].endswith("Going down.")


@pytest.mark.parametrize("ep", LONG)
def test_long(ep):
    """Long videos: a shot and a recording for every line. Own process: they change the picture size."""
    import subprocess, sys
    code = f"""
import json, importlib
from pathlib import Path
L = json.loads(Path('yourlife/episodes/scripts/{ep}.json').read_text())['lines']
m = importlib.import_module('yourlife.long.{ep}')
assert len(L) == len(m.SHOTS)
for k in json.loads(Path('yourlife/voice/{ep}/lines.json').read_text()):
    assert Path('yourlife/voice/{ep}/whisper/' + k + '.ogg').exists(), k
"""
    subprocess.run([sys.executable, "-c", code], check=True, cwd=Path(__file__).parents[1])
