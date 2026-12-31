import importlib.util
import json
import subprocess
from datetime import datetime
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("floor_post", ROOT / "floor" / "post.py")
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)
CFG = json.loads((ROOT / "floor" / "config.json").read_text())


def test_slots_stay_in_the_window():
    assert set(CFG["slots"]) == set(P.DAYS)
    for s in CFG["slots"].values():
        m = [int(t[:2]) * 60 + int(t[3:]) for t in s]
        assert len(m) >= CFG["per_day"] and min(m) >= 600 and max(m) <= 1260 and all(b - a >= 55 for a, b in zip(m, m[1:]))


TEN = dict(CFG, per_day=10, slots={d: ["10:15", "11:30", "12:45", "14:00", "15:15", "16:30", "17:45", "19:00", "20:00", "20:55"] for d in CFG["slots"]})


def test_ten_a_day_no_repeats():
    now, q = datetime(2026, 12, 29, 8, 17, tzinfo=P.ET), [{"id": f"e{k}"} for k in range(13)]
    jobs = P.plan(TEN, q, [], now)
    assert [e["id"] for _, e in jobs] == [f"e{k}" for k in range(10)]
    done = [dict(id=e["id"], due=w.isoformat()) for w, e in jobs]
    assert P.plan(TEN, q, done, now) == []                       # a second run the same day adds nothing
    jobs = P.plan(TEN, q, done, now.replace(day=30))
    assert [(w.strftime("%H:%M"), e["id"]) for w, e in jobs] == [("10:15", "e10"), ("15:15", "e11"), ("20:55", "e12")]      # few videos: over the whole day


def test_never_more_than_per_day():
    now, q = datetime(2026, 12, 31, 8, 17, tzinfo=P.ET), [{"id": f"e{k}"} for k in range(13)]
    jobs = P.plan(CFG, q, [], now)
    assert len(jobs) == CFG["per_day"]
    done = [dict(id=e["id"], due=w.isoformat()) for w, e in jobs]
    assert P.plan(CFG, q, done, now) == [] == P.plan(CFG, q, done, now.replace(hour=14))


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


# ------------------------------------------------------------------ deleting posted videos from the hosting site
NOW = datetime(2026, 12, 31, 8, 17, tzinfo=P.ET)
DONE = [dict(id="old", due="2026-12-30T10:15:00-05:00", post="p1"), dict(id="late", due="2026-12-31T19:00:00-05:00", post="p2"), dict(id="broken", due="2026-12-30T11:30:00-05:00", post="p3"),
        dict(id="lost", due="2026-12-30T12:45:00-05:00", post="p4"), dict(id="stuck", due="2026-12-30T14:00:00-05:00", post="p5"), dict(id="just", due="2026-12-31T08:00:00-05:00", post="p6")]
SAYS = dict(p1="sent", p2="sent", p3="error", p5="scheduled", p6="sent")


def _out(n):
    return P.is_out(n, DONE, NOW, lambda p: SAYS[p])


def test_only_sent_videos_may_go():
    assert _out("v/20261230-0541-old.mp4")
    for n in ("late", "broken", "lost", "stuck", "just", "loop", "old2"):      # due later, failed, Buffer doesn't answer, still waiting, minutes old, not ours
        assert not _out(f"v/20261230-0541-{n}.mp4"), n
    assert not _out("logo.png") and not _out("v/old.mp4")


def test_clean_deletes_for_good_and_nothing_else(tmp_path):
    from pipeline import tiktok as T
    g = lambda *a, cwd: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=cwd, check=True, capture_output=True, text=True).stdout
    work, far = tmp_path / "work", tmp_path / "far.git"
    (work / "v").mkdir(parents=True); g("init", "-q", "-b", "main", cwd=work)
    def commit(name, text):
        (work / name).write_text(text); g("add", "-A", cwd=work); g("commit", "-qm", name, cwd=work)
    commit("index.html", "home"); commit("v/20261201-1000-gone.mp4", "G" * 50000); (work / "v/20261201-1000-gone.mp4").unlink()
    commit("v/20261230-0541-old.mp4", "O" * 50000); commit("v/20261230-0605-late.mp4", "L" * 50000); commit("v/20261230-0610-broken.mp4", "B" * 50000)
    g("clone", "-q", "--bare", str(work), str(far), cwd=tmp_path); g("config", "uploadpack.allowFilter", "true", cwd=far)
    url, tree = far.as_uri(), lambda: g("ls-tree", "-r", "--name-only", "main", cwd=far).split()
    first, full = g("rev-parse", "main", cwd=far), tree()
    assert T.clean(_out, dry=True, url=url) == ["v/20261201-1000-gone.mp4", "v/20261230-0541-old.mp4"] and g("rev-parse", "main", cwd=far) == first
    T.clean(_out, url=url)
    assert tree() == [f for f in full if "old" not in f] and "index.html" in tree()
    assert g("show", "main:v/20261230-0605-late.mp4", cwd=far) == "L" * 50000
    past = g("log", "--name-only", "--format=", "main", cwd=far)
    assert "old" not in past and "gone" not in past and "late" in past
    now = g("rev-parse", "main", cwd=far)
    assert T.clean(_out, url=url) == [] and g("rev-parse", "main", cwd=far) == now      # nothing left to do: nothing is pushed


def test_clean_stops_if_somebody_else_pushed(tmp_path):
    from pipeline import tiktok as T
    g = lambda *a, cwd: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=cwd, check=True, capture_output=True, text=True).stdout
    work, far = tmp_path / "work", tmp_path / "far.git"
    (work / "v").mkdir(parents=True); g("init", "-q", "-b", "main", cwd=work)
    (work / "v/20261230-0541-old.mp4").write_text("O"); g("add", "-A", cwd=work); g("commit", "-qm", "a", cwd=work)
    g("clone", "-q", "--bare", str(work), str(far), cwd=tmp_path); g("config", "uploadpack.allowFilter", "true", cwd=far)
    def meanwhile(f):
        (work / "v/20261231-0800-new.mp4").write_text("N"); g("add", "-A", cwd=work); g("commit", "-qm", "b", "--allow-empty", cwd=work); g("push", "-q", str(far), "main", cwd=work)
        return _out(f)
    with pytest.raises(subprocess.CalledProcessError):
        T.clean(meanwhile, url=far.as_uri())
    assert g("ls-tree", "-r", "--name-only", "main", cwd=far).split() == ["v/20261230-0541-old.mp4", "v/20261231-0800-new.mp4"]


def test_cleaning_trouble_never_stops_the_posts(monkeypatch, capsys):
    from pipeline import tiktok as T
    def boom(*a, **k):
        raise subprocess.CalledProcessError(128, ["git", "clone", "https://x-access-token:SECRET@github.com/x.git"])
    monkeypatch.setattr(T, "clean", boom)
    P.clean(DONE, NOW)
    out = capsys.readouterr().out
    assert "not cleaned" in out and "SECRET" not in out


def test_every_script_compiles():
    import py_compile
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    for d in ("floor", "tools", "yourlife", "yourlife/episodes"):
        for f in (root / d).glob("*.py"):
            py_compile.compile(str(f), doraise=True)
