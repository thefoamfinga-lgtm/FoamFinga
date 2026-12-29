"""Weekly episode writer checks, from a saved Week 12 episode (no network)."""
import copy, json, pathlib, sys
from pipeline import episode_writer as EW

HERE = pathlib.Path(__file__).parent
FIX = json.loads((HERE / "episode_fixture.json").read_text())
EP = FIX["ep"]
KNOWN = set(json.loads((HERE / "known_fixture.json").read_text()))
EW.NICK.clear(); EW.NICK.update(FIX["nick"])
sys.path.insert(0, str(HERE.parent))
import weekly  # noqa: E402


def seg(kind):
    return next(s for s in EP["segments"] if s["kind"] == kind)


def test_every_template_segment_passes():
    for s in EP["segments"]:
        sc = EW.fix_say(EW.template(s, EP))
        assert EW.validate(sc, s, EP, KNOWN) == [], s["kind"]


def test_template_episode_is_long_enough():
    words = 0
    for s in EP["segments"]:
        sc = EW.template(s, EP)
        words += sum(len(c["say"].split()) for part in [sc["lead"]] + sc["items"] + [sc["close"]] for c in part)
    assert words >= 1150   # about 8 minutes at the episode voice speed, before the AI writes a longer one


def test_made_up_number_rejected():
    s = seg("headlines")
    sc = copy.deepcopy(EW.template(s, EP))
    sc["items"][0][2]["cap"] = "41-38."
    assert any("number not in facts" in e for e in EW.validate(sc, s, EP, KNOWN))


def test_digits_in_speech_rejected():
    s = seg("fantasy")
    sc = copy.deepcopy(EW.template(s, EP))
    sc["items"][0][1]["say"] = "Justin Jefferson, 13.6 a game,"
    assert any("digits" in e for e in EW.validate(sc, s, EP, KNOWN))


def test_wrong_item_count_rejected():
    s = seg("standouts")
    sc = copy.deepcopy(EW.template(s, EP))
    sc["items"] = sc["items"][:2]
    assert any("exactly 3 items" in e for e in EW.validate(sc, s, EP, KNOWN))


def test_player_not_in_segment_rejected():
    s = seg("matchups")
    sc = copy.deepcopy(EW.template(s, EP))
    sc["close"].append({"cap": "Mahomes loves this spot.", "say": "Mahomes loves this spot."})
    assert any("player not in facts" in e for e in EW.validate(sc, s, EP, KNOWN))


def test_niners_spoken_without_digits():
    sc = EW.fix_say({"lead": [{"cap": "49ers vs Giants: 26.", "say": "The 49ers against the Giants, twenty-six."}], "items": [], "close": []})
    assert sc["lead"][0]["say"] == "The Niners against the Giants, twenty-six."


def test_ai_draft_falls_back_to_template(monkeypatch):
    s = seg("trends")
    monkeypatch.setattr(EW.WR, "ai_draft", lambda prompt: ('{"lead": [], "items": [[{"cap": "Purdy +9.99", "say": "x"}]], "close": []}', "fake"))
    sc, src = EW.write_segment(s, EP, KNOWN, log=lambda *a: None)
    assert src == "template" and EW.validate(sc, s, EP, KNOWN) == []


def test_chapter_gap_between_segments():
    scripts = [dict(kind=s["kind"], script=EW.template(s, EP), writer="template") for s in EP["segments"]]
    plan, order, pauses = weekly.narration_plan(scripts)
    last_of = {}
    for name in order:
        last_of[name.split(":")[0]] = name
    ends = [last_of[k] for k in sorted(last_of, key=int)]
    assert all(pauses[n] == weekly.render_long.CHAPTER_GAP for n in ends[:-1])
    assert pauses[ends[-1]] != weekly.render_long.CHAPTER_GAP


def test_description_chapters_start_at_zero():
    title, desc = EW.title_and_description(EP, [(0.0, "Foam Finga of the Week"), (24.5, "Headlines"), (74.3, "Burrow on deep throws")])
    lines = [l for l in desc.splitlines() if l[:1].isdigit()]
    assert lines[0].startswith("0:00") and len(lines) == 3 and len(title) <= 100
