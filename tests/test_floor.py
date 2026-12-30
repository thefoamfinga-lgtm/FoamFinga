import importlib.util
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("floor_post", ROOT / "floor" / "post.py")
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)
CFG = json.loads((ROOT / "floor" / "config.json").read_text())


def test_slots_stay_in_the_window():
    assert set(CFG["slots"]) == set(P.DAYS)
    for s in CFG["slots"].values():
        m = [int(t[:2]) * 60 + int(t[3:]) for t in s]
        assert len(m) == CFG["per_day"] == 10 and min(m) >= 600 and max(m) <= 1260 and all(b - a >= 55 for a, b in zip(m, m[1:]))


def test_ten_a_day_no_repeats():
    now, q = datetime(2026, 12, 29, 8, 17, tzinfo=P.ET), [{"id": f"e{k}"} for k in range(13)]
    jobs = P.plan(CFG, q, [], now)
    assert [e["id"] for _, e in jobs] == [f"e{k}" for k in range(10)]
    done = [dict(id=e["id"], due=w.isoformat()) for w, e in jobs]
    assert P.plan(CFG, q, done, now) == []                       # a second run the same day adds nothing
    jobs = P.plan(CFG, q, done, now.replace(day=30))
    assert [(w.strftime("%H:%M"), e["id"]) for w, e in jobs] == [("10:15", "e10"), ("15:15", "e11"), ("20:55", "e12")]      # few videos: over the whole day


def test_youtube_is_scheduled_and_off_by_default():
    ep = dict(id="x", caption="This floor glows. Brazil, 1987.\n\nA true story.\n\n#creepy #x")
    when = datetime(2026, 12, 29, 10, 30, tzinfo=P.ET)
    m = P.youtube_meta(ep, when)
    assert m["status"]["publishAt"] == "2026-12-29T15:30:00Z" and m["status"]["privacyStatus"] == "private"
    assert m["snippet"]["title"] == "This floor glows. Brazil, 1987." and m["snippet"]["tags"] == ["creepy", "x"]
    assert P.youtube_meta(ep)["status"]["privacyStatus"] == "public"


def test_a_post_by_hand_does_not_cost_a_slot():
    cfg = dict(per_day=5, slots={"tue": ["10:30", "14:00"]})
    q = [dict(id=k) for k in "abc"]
    now = datetime(2026, 12, 29, 8, 17, tzinfo=P.ET)
    hand = [dict(id="z", due="2026-12-29T02:15:07-05:00")]
    assert [e["id"] for _, e in P.plan(cfg, q, hand, now)] == ["a", "b"]
    used = hand + [dict(id="a", due="2026-12-29T10:30:00-05:00")]
    assert [(w.hour, e["id"]) for w, e in P.plan(cfg, q, used, now)] == [(14, "b")]      # run twice: a taken slot isn't filled again
