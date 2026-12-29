"""Off-field story checks: blocked topics, sourcing, and the script validator (no network, mocked AI)."""
import json
import pytest
from pipeline import offfield as O, writer as WR

ITEMS = [
    dict(id="n0", sport="nba", outlet="ESPN", title="Star guard requests trade from Kings", summary="Player X asked the Kings for a trade, sources said Tuesday.", link="https://espn.com/a", date="2026-12-01"),
    dict(id="n1", sport="nba", outlet="CBS Sports", title="Player X wants out of Sacramento", summary="Player X has requested a trade from the Sacramento Kings.", link="https://cbssports.com/b", date="2026-12-01"),
    dict(id="n2", sport="nfl", outlet="ESPN", title="Lineman arrested after incident", summary="Police said...", link="", date="2026-12-01"),
]
NUM = dict(sport="nba", credit="ESPN box scores via sportsdataverse", team="SAC", team_name="Sacramento Kings",
           team_stats=dict(games=20, record="2-18", wins=2, losses=18, margin=-12.9, pf=106.5), rank=(30, 30))


def pick_json(**over):
    p = {"sport": "nba", "kind": "trade request", "player": "Player X", "person": "", "team": "Sacramento Kings",
         "facts": [{"text": "Player X has requested a trade from the Sacramento Kings.", "items": ["n1"]},
                   {"text": "ESPN reported the request on Tuesday.", "items": ["n0"]}], "items": ["n0", "n1"]}
    p.update(over)
    return json.dumps(p)


def test_blocked_topics():
    assert O.BLOCK.search("Lineman arrested after incident")
    assert O.BLOCK.search("under league investigation")
    assert not O.BLOCK.search("Star guard requests trade; coach fired after 2-18 start")
    assert not O.BLOCK.search("drama off the court")


def test_pick_accepts_two_outlets(monkeypatch):
    monkeypatch.setattr(WR, "ai_draft", lambda p: (pick_json(), "mock"))
    pick = O.pick_story(ITEMS, [], log=lambda *a: None)
    assert pick and pick["sources"] == ["ESPN", "CBS Sports"]


def test_pick_never_sees_blocked_items(monkeypatch):
    seen = {}
    monkeypatch.setattr(WR, "ai_draft", lambda p: (seen.setdefault("p", p), pick_json())[1:] + ("mock",))
    O.pick_story(ITEMS, [], log=lambda *a: None)
    assert "arrested" not in seen["p"]


@pytest.mark.parametrize("over", [
    {"items": ["n0"]},                                                            # one outlet only
    {"facts": [{"text": "Player X was fined $50,000.", "items": ["n0"]},           # number not in the sources
               {"text": "ESPN reported it.", "items": ["n0"]}]},
    {"player": "Somebody Else"},                                                   # name not in the sources
])
def test_pick_rejected(monkeypatch, over):
    monkeypatch.setattr(WR, "ai_draft", lambda p: (pick_json(**over), "mock"))
    assert O.pick_story(ITEMS, [], log=lambda *a: None) is None


def _pick():
    p = json.loads(pick_json())
    p.update(sources=["ESPN", "CBS Sports"], links={}, source_text=" ".join(i["title"] + " " + i["summary"] for i in ITEMS[:2]))
    return p


GOOD = {"headline": ["THE KINGS HAVE", "A PROBLEM"], "title": "Player X wants out of Sacramento",
        "hook": [{"cap": "Player X wants out.", "say": "Player X wants out."}],
        "story": [{"cap": "According to ESPN,", "say": "According to ESPN,"},
                  {"cap": "he asked the Kings", "say": "he asked the Kings"}, {"cap": "for a trade.", "say": "for a trade."}],
        "means": [{"cap": "The Kings are 2-18.", "say": "The Kings are two and eighteen."}]}


def test_script_good():
    assert O.validate(GOOD, NUM, _pick()) == []


@pytest.mark.parametrize("part,chunk,err", [
    ("means", {"cap": "The Kings are 3-17.", "say": "The Kings are three and seventeen."}, "number not in facts"),
    ("means", {"cap": "The Kings are 2-18.", "say": "The Kings are 2-18."}, "digits in speech"),
    ("hook", {"cap": "Even LeBron James noticed.", "say": "Even LeBron James noticed."}, "name not in sources"),
    ("hook", {"cap": "Police are involved.", "say": "Police are involved."}, "blocked topic"),
])
def test_script_rejections(part, chunk, err):
    bad = json.loads(json.dumps(GOOD)); bad[part] = [chunk] + ([] if part != "story" else GOOD["story"])
    assert any(err in e for e in O.validate(bad, NUM, _pick()))


def test_story_must_credit_outlet():
    bad = json.loads(json.dumps(GOOD)); bad["story"] = [{"cap": "He asked for a trade.", "say": "He asked for a trade."}]
    assert any("credit" in e for e in O.validate(bad, NUM, _pick()))


def test_write_script_adds_numbers(monkeypatch):
    monkeypatch.setattr(WR, "ai_draft", lambda p: (json.dumps(GOOD), "mock"))
    sc, src = O.write_script(_pick(), NUM, log=lambda *a: None)
    assert src == "mock" and list(sc["beats"]) == ["hook", "story", "numbers", "means", "outro_cta"]
    assert sc["beats"]["numbers"][0]["say"] == "The Kings are two and eighteen,"


def test_caps_and_places_are_not_names():
    ok = json.loads(json.dumps(GOOD))
    ok["means"] = [{"cap": "THE KINGS ARE 2-18.", "say": "The Kings are two and eighteen."},
                   {"cap": "IN THE WEST,", "say": "In the West, that hurts."}]
    assert O.validate(ok, NUM, _pick()) == []


def test_block_list_has_no_word_fragments():
    for fine in ("He was waived and claimed", "His shooting slump", "They crash the boards", "He stepped away"):
        assert not O.BLOCK.search(fine), fine
