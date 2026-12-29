"""The physics loops: every mode finishes on its own in a TikTok-friendly length, the sound mixes cleanly,
and nothing ever draws text on the video."""
import random
from pathlib import Path

import numpy as np
import pytest

from loops import engine as E
from loops import sound
from loops import run_loops


@pytest.mark.parametrize("mode", list(E.MODES))
def test_mode_ends_in_time(mode):
    for seed in (1, 2):
        sim, _ = E.build(mode, seed)
        assert sim.end is not None, mode
        assert 22 <= sim.duration <= 46, (mode, seed, sim.duration)
        kinds = {k for _, k, _ in sim.events}
        assert kinds <= {"hit", "note", "break", "end"}
        assert "end" in kinds
        assert sum(1 for e in sim.events if e[1] in ("hit", "note")) >= 15, (mode, "too quiet")
        for trail, top in sim.frames[::3]:                       # every color is a valid 0-255 RGB(A)
            for c in trail + top:
                col = c[2] if c[0] == "poly" else c[4] if c[0] in ("ball", "dot", "glow", "ring") else c[-2]
                assert len(col) in (3, 4) and all(isinstance(v, int) and 0 <= v <= 255 for v in col), (mode, c)


def test_sound_mixes_every_instrument():
    sim, _ = E.build("rings", 3)
    for inst in sound.INSTRUMENTS:
        rnd = random.Random(1)
        a = sound.mix(sim.events, sim.duration, sound.Notes(rnd), inst, rnd)
        assert len(a) == int(sim.duration * sound.SR)
        assert np.isfinite(a).all() and 0.1 < np.abs(a).max() <= 0.91


def test_notes_stay_in_range():
    for strat in ("melody", "rising", "pentatonic", "arp"):
        for mel in sound.MELODIES:
            n = sound.Notes(random.Random(5), strat, mel)
            assert all(40 <= n.next() <= 100 for _ in range(200)), (strat, mel)


def test_no_text_on_video():
    src = Path(E.__file__).read_text()
    for word in ("drawString", "TextBlob", "Font(", "drawText"):
        assert word not in src


def test_every_mode_has_captions():
    assert set(E.MODES) <= set(run_loops.CAPTIONS)
