"""NBA and college football stories (saved from real data) go through the same writer and checks as the NFL."""
import json, pathlib
from datetime import datetime
import pytest
from pipeline import writer, tiktok
import run

HERE = pathlib.Path(__file__).parent
F = json.loads((HERE / "sports_fixture.json").read_text())
STORIES = {k: v for k, v in F.items() if not k.endswith("known")}


@pytest.mark.parametrize("key", sorted(STORIES))
def test_template_passes_checks(key):
    s = STORIES[key]
    known = set(F[key.split("-")[0] + "-known"])
    sc = writer.template_script(s)
    assert writer.validate(sc, s, known) == []
    assert all(len(c["cap"]) <= 30 for beat in sc["beats"].values() for c in beat)


@pytest.mark.parametrize("key", sorted(STORIES))
def test_no_football_words_in_basketball(key):
    s = STORIES[key]
    text = json.dumps(writer.template_script(s)) + tiktok.caption(writer.template_script(s), s)
    if s["sport"] == "nba":
        assert "EPA" not in text and "Week" not in text and "NFL" not in text
    else:
        assert "NFL" not in text and "#CFB" in text


def test_split_long_keeps_speech_in_step():
    out = writer.split_long([{"cap": "#4 in steals plus blocks per game.", "say": "number four in steals plus blocks per game."}])
    assert [c["cap"] for c in out] == ["#4 in steals", "plus blocks per game."]
    assert out[0]["say"] == "number four in steals" and out[1]["say"] == "plus blocks per game."


def test_rotation():
    days = {d: run.todays_sport(datetime(2026, 11, 30 + d) if d < 1 else datetime(2026, 12, d)) for d in range(0, 7)}
    # Nov 30 2026 is a Monday
    assert [days[d] for d in range(7)] == ["nba", "nfl", "cfb", "nba", "nfl", "offfield", "cfb"]


def test_years_spoken_naturally():
    assert writer.say_yy(2005) == "oh-five" and writer.say_yy(2020) == "twenty-twenty" and writer.say_yy(2016) == "sixteen"


def test_endings_vary_and_never_say_best_ever():
    endings = set()
    for key, s in STORIES.items():
        for seed in range(8):
            sc = writer.template_script(s, seed=seed)
            text = " ".join(c["say"] for c in sc["beats"]["outro"])
            assert "best ever" not in text and "real case" not in text
            endings.add(text)
    assert len(endings) >= 10


def test_backup_scripts_vary_and_pass_checks():
    """Many seeds per story: every version passes the checker, and the wording really changes."""
    for key, s in STORIES.items():
        known = set(F[key.split("-")[0] + "-known"])
        versions = set()
        for seed in range(25):
            sc = writer.template_script(s, seed=seed)
            assert writer.validate(sc, s, known) == [], (key, seed, writer.validate(sc, s, known))
            assert all(len(c["cap"]) <= 30 for beat in sc["beats"].values() for c in beat)
            versions.add(" ".join(c["say"] for beat in sc["beats"].values() for c in beat))
        assert len(versions) >= 20, key
