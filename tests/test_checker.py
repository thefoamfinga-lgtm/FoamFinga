"""Run with: python -m pytest tests  (uses a saved story so it needs no network)."""
import copy, json, pathlib
from pipeline import writer

HERE = pathlib.Path(__file__).parent
STORY = json.loads((HERE / "story_fixture.json").read_text())
KNOWN = set(json.loads((HERE / "known_fixture.json").read_text()))


def test_template_passes():
    assert writer.validate(writer.template_script(STORY), STORY, KNOWN) == []


def test_made_up_number_rejected():
    sc = writer.template_script(STORY)
    sc["beats"]["leader_stats"][0]["cap"] = "+0.95 EPA"
    assert any("number not in facts" in e for e in writer.validate(sc, STORY, KNOWN))


def test_made_up_player_rejected():
    sc = copy.deepcopy(writer.template_script(STORY))
    sc["beats"]["history_names"][0]["cap"] = "Not Mahomes in '18."
    errs = writer.validate(sc, STORY, KNOWN)
    assert any("history_names" in e for e in errs)


def test_digits_in_speech_rejected():
    sc = writer.template_script(STORY)
    sc["beats"]["leader_stats"][0]["say"] = "0.87 expected points"
    assert any("digits" in e for e in writer.validate(sc, STORY, KNOWN))


def test_ai_path_retries_then_accepts(monkeypatch):
    good = json.dumps(writer.template_script(STORY))
    bad = json.loads(good); bad["beats"]["leader_stats"][0]["cap"] = "+0.99 EPA"
    drafts = iter([(json.dumps(bad), "mock"), (good, "mock")])
    monkeypatch.setattr(writer, "ai_draft", lambda prompt: next(drafts))
    script, src = writer.write(STORY, KNOWN, log=lambda *a: None)
    assert src == "mock" and script["beats"]["leader_stats"][0]["cap"] != "+0.99 EPA"


def test_falls_back_to_template(monkeypatch):
    def boom(prompt): raise RuntimeError("no key")
    monkeypatch.setattr(writer, "ai_draft", boom)
    _, src = writer.write(STORY, KNOWN, log=lambda *a: None)
    assert src == "template"


def test_gemini_retries_when_busy(monkeypatch):
    import urllib.error
    calls = {"n": 0}
    def fake_post(url, body, headers):
        calls["n"] += 1
        assert headers.get("x-goog-api-key") == "test-key"
        if calls["n"] == 1:
            raise urllib.error.HTTPError(url, 503, "busy", {}, None)
        return {"candidates": [{"content": {"parts": [{"text": "{}"}]}}]}
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setattr(writer, "_gemini_models", lambda key: ["gemini-x-flash"])
    monkeypatch.setattr(writer, "_post", fake_post)
    monkeypatch.setattr(writer.time, "sleep", lambda s: None)
    text, src = writer.ai_draft("prompt")
    assert text == "{}" and src == "gemini:gemini-x-flash" and calls["n"] == 2
