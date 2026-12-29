"""TikTok via Buffer: post shape, caption, minimum length (no network)."""
import json, pathlib, shutil, subprocess
import pytest
from pipeline import tiktok, config as C

HERE = pathlib.Path(__file__).parent
STORY = json.loads((HERE / "story_fixture.json").read_text())


def test_post_is_ai_labeled_and_scheduled(monkeypatch):
    seen = {}
    def fake_gql(q, v=None):
        seen["input"] = v["input"]
        return {"createPost": {"post": {"id": "p1", "dueAt": "x"}}}
    monkeypatch.setattr(tiktok, "gql", fake_gql)
    p = tiktok.create_post("ch1", "https://thefoamfinga-lgtm.github.io/v/a.mp4", "cap", 2500, review=False)
    i = seen["input"]
    assert p["id"] == "p1"
    assert i["metadata"]["tiktok"]["isAiGenerated"] is True
    assert i["schedulingType"] == "automatic" and i["mode"] == "customScheduled"
    assert i["assets"][0]["video"]["url"].startswith("https://")


def test_review_mode_sends_a_reminder_instead(monkeypatch):
    seen = {}
    monkeypatch.setattr(tiktok, "gql", lambda q, v=None: seen.update(v) or {"createPost": {"post": {"id": "p", "dueAt": "x"}}})
    tiktok.create_post("ch1", "https://x/v.mp4", "cap", 0, review=True)
    assert seen["input"]["schedulingType"] == "notification"


def test_refused_post_raises(monkeypatch):
    monkeypatch.setattr(tiktok, "gql", lambda q, v=None: {"createPost": {"message": "video too short"}})
    with pytest.raises(RuntimeError, match="too short"):
        tiktok.create_post("ch1", "https://x/v.mp4", "cap", 0, review=False)


def test_caption_has_title_ai_note_and_tags():
    cap = tiktok.caption({"title": "Nobody in 28 years has done what this QB is doing"}, STORY, "Bengals")
    assert cap.startswith("Nobody in 28 years") and "AI-narrated" in cap and "#NFL" in cap and "#Bengals" in cap
    assert len(cap) < 2200


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")
def test_short_videos_are_padded_to_a_minute(tmp_path):
    src = tmp_path / "s.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=gray:s=108x192:d=3", "-f", "lavfi",
                    "-i", "sine=d=3", "-shortest", "-c:v", "libx264", "-c:a", "aac", str(src)], check=True)
    out = tiktok.prepare(src, tmp_path / "t.mp4")
    assert tiktok.duration(out) >= tiktok.MIN_SECONDS


def test_post_times():
    from datetime import datetime
    from zoneinfo import ZoneInfo
    from pipeline import tiktok as T
    et = ZoneInfo("America/New_York")
    slot = lambda iso: T.due_time(datetime.fromisoformat(iso)).astimezone(et).strftime("%a %H:%M")
    assert slot("2026-12-04T21:40:00+00:00") == "Fri 18:45"     # weekday: evening slot
    assert slot("2026-12-05T15:45:00+00:00") == "Sat 12:30"     # weekend: lunchtime slot
    assert slot("2026-12-05T18:00:00+00:00") == "Sat 13:05"     # slot already passed: 5 minutes from now
    assert slot("2026-07-06T21:40:00+00:00") == "Mon 18:45"     # summer time too
