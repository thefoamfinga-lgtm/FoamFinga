"""Make (and post) one video.

    python run.py                 # find the best story, make the video, upload it
    DRY_RUN=1 python run.py       # make the video but don't upload
    python run.py --lens deep     # force a story type (deep, short, third, redzone, fourth_q, rush, targets)
    python run.py --tiktok-only --count 3   # three videos straight to TikTok, no YouTube
    python run.py --sport nba               # today's sport is picked automatically; this forces one
    python run.py --story ID1,ID2           # re-make specific stories (YouTube + TikTok)
"""
import argparse, json, os, shutil, sys, time
from datetime import datetime, timezone
from pipeline import tiktok, sports, config as C, data, stories, writer, voice, render, assemble, publish, thumbnail


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def posted_today():
    """True if today's (Eastern) daily video already went out, not counting re-makes."""
    from zoneinfo import ZoneInfo
    et, utc = ZoneInfo("America/New_York"), ZoneInfo("UTC")
    today = datetime.now(et).date()
    for p in load_history():
        try:
            when = datetime.strptime(str(p.get("date", ""))[:15], "%Y%m%d-%H%M%S").replace(tzinfo=utc).astimezone(et)
        except ValueError:
            continue
        if when.date() == today and not p.get("remake") and (p.get("video_id") or p.get("tiktok")):
            return True
    return False


def load_history():
    try:
        return json.loads(C.HISTORY_FILE.read_text())
    except Exception:
        return []


def lens_boost():
    """Story types whose public videos hold viewers longer get a small boost (feedback loop)."""
    import csv
    try:
        rows = [x for x in csv.DictReader(open(C.ANALYTICS_FILE)) if x.get("privacy") == "public" and x.get("avg_view_pct")]
    except FileNotFoundError:
        return {}
    if len(rows) < 6:
        return {}
    avg = sum(float(x["avg_view_pct"]) for x in rows) / len(rows)
    out = {}
    for lens in {x["lens"] for x in rows}:
        v = [float(x["avg_view_pct"]) for x in rows if x["lens"] == lens]
        out[lens] = max(0.7, min(1.4, 1 + 0.5 * (sum(v) / len(v) / avg - 1)))
    return out


def pick(cands, posted, lens=None):
    boost = lens_boost()
    cands = sorted(cands, key=lambda s: -s["score"] * boost.get(s["lens"], 1.0))
    recent_lens = [p["lens"] for p in posted[-4:]]
    recent_players = [p["player"] for p in posted[-3:]]
    for s in cands:
        if lens and s["lens"] != lens:
            continue
        if any(p["id"] == s["id"] for p in posted):
            continue
        if not lens and (s["lens"] in recent_lens[-2:] or s["leader"]["name"] in recent_players):
            continue
        return s
    return None


# Daily rotation (Eastern time): Mon NBA, Tue NFL, Wed CFB, Thu NBA, Fri NFL, Sat off-field story, Sun CFB.
SCHEDULE = {0: "nba", 1: "nfl", 2: "cfb", 3: "nba", 4: "nfl", 5: "offfield", 6: "cfb"}
FALLBACK = ["nfl", "nba", "cfb"]     # if a sport is out of season or has nothing fresh, the next one fills the slot


def todays_sport(now=None):
    from zoneinfo import ZoneInfo
    now = now or datetime.now(ZoneInfo("America/New_York"))
    return SCHEDULE[now.weekday()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sport", default="auto", help="nfl, nba, cfb, offfield, or auto (today's slot in the rotation)")
    ap.add_argument("--lens"); ap.add_argument("--season", type=int)
    ap.add_argument("--tiktok-only", action="store_true", help="post to TikTok only (no YouTube upload)")
    ap.add_argument("--count", type=int, default=1, help="how many videos to make in this run")
    ap.add_argument("--story", help="remake these story ids (comma-separated), even if they were posted before")
    args = ap.parse_args()
    if args.story:
        return remake(args.story.split(","), args.tiktok_only)
    if args.sport == "auto" and not C.DRY_RUN and posted_today():
        log("today's video is already up (a late scheduled run after a manual one); nothing to do")
        return 0
    first = todays_sport() if args.sport == "auto" else args.sport
    order = [first] + [x for x in FALLBACK if x != first]
    if args.tiktok_only and not tiktok.ready():
        log("TikTok isn't set up (BUFFER_API_KEY and PAGES_TOKEN secrets)"); return 1
    made = 0
    for sport in order:
        if made >= args.count:
            break
        if sport == "offfield":
            try:
                from pipeline import offfield
                made += offfield.run(log, tiktok_only=args.tiktok_only)
            except ImportError:
                log("off-field story isn't built yet; filling the slot with another sport")
            except Exception as e:
                log("off-field story failed:", e)
            continue
        try:
            bundle = sports.LOADERS[sport](args.season) if sport == "nfl" else sports.LOADERS[sport]()
        except Exception as e:
            log(f"{sport} data unavailable: {e}")
            continue
        if not bundle["fresh"] or not bundle["cands"]:
            log(f"{sport}: out of season or nothing historic right now; trying the next sport")
            continue
        log(f"sport: {sport} (season {bundle['season']}), {len(bundle['cands'])} candidates")
        while made < args.count:
            posted = load_history()
            mine = [p for p in posted if p.get("sport", "nfl") == sport]
            # TikTok-only runs may reuse a story that only went to YouTube; everything else skips anything already posted
            pool = [p for p in mine if p.get("tiktok")] if args.tiktok_only else mine
            s = pick(bundle["cands"], pool, args.lens)
            if not s:
                log(f"{sport}: no fresh story left"); break
            log(f"video {made + 1}/{args.count}: story", s["id"], "score", s["score"])
            make_and_post(s, bundle["known"], bundle["nick"], bundle["team_cols"], posted, args.tiktok_only)
            made += 1
    if not made:
        log("nothing to post today")
    return 0


def remake(ids, tiktok_only=False):
    """Re-make specific stories from the current data (e.g. to re-post them in a new look)."""
    bundles = {}
    for sid in [x.strip() for x in ids if x.strip()]:
        sport = sid.split("-")[0] if sid.split("-")[0] in ("nba", "cfb") else "nfl"
        if sport not in bundles:
            bundles[sport] = sports.LOADERS[sport]()
        b = bundles[sport]
        s = next((c for c in b["cands"] if c["id"] == sid), None)
        if not s:
            log(f"story {sid} isn't in the current data any more; skipped"); continue
        log("remaking", sid)
        make_and_post(s, b["known"], b["nick"], b["team_cols"], load_history(), tiktok_only, remake=True)
    return 0


def make_and_post(s, known, nick, team_cols, posted, tiktok_only=False, remake=False):
    script, src = writer.write(s, known, log)
    log("script by", src, "|", " / ".join(script["headline"]))
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    work = C.OUT / f"{stamp}-{s['lens']}"
    if work.exists(): shutil.rmtree(work)
    work.mkdir(parents=True)
    (work / "story.json").write_text(json.dumps(s, indent=1))
    (work / "script.json").write_text(json.dumps(script, indent=1))
    tl = voice.narrate(script, work / "vo.wav")
    (work / "timeline.json").write_text(json.dumps(tl, indent=1))
    log(f"voice {tl['duration']:.1f}s")
    n = render.render_frames(s, script, tl, team_cols, work / "frames")
    log("rendered", n, "frames")
    mp4 = work / "video.mp4"
    music = assemble.build(work / "frames", work / "vo.wav", mp4, seed=s["id"])
    if music:
        script["music"] = music
        script["description"] = script.get("description", "").rstrip() + "\n\nMusic: " + "; ".join(music)
        log("music:", ", ".join(music))
    shutil.rmtree(work / "frames")
    log("video", mp4)
    if C.DRY_RUN:
        log("DRY_RUN: not uploading"); return
    nick_ = nick.get(s["leader"]["team"])
    vid = None
    if not tiktok_only:
        thumb = thumbnail.make(s, team_cols, work / "thumbnail.jpg")
        log("thumbnail", thumb)
        missing = [k for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN") if not os.environ.get(k)]
        if missing:
            log("YouTube isn't set up yet (missing " + ", ".join(missing) + "): made the video but skipped the upload")
            return
        vid = publish.upload(mp4, script, s)
        log("uploaded", vid, "private (review mode)" if C.REVIEW_MODE else "public")
        log("thumbnail set" if publish.set_thumbnail(vid, thumb) else "thumbnail skipped (YouTube said no; video keeps its auto frame)")
    tk = None
    if tiktok.ready():
        try:
            tk = tiktok.post_short(mp4, script, s, tl, work, nick_, log)
        except Exception as e:                       # YouTube already worked; don't fail the run over TikTok
            log("TikTok post failed:", e)
            publish.alert("TikTok post failed", f"YouTube: {vid or 'not uploaded (TikTok-only run)'}. TikTok failed:\n\n```\n{e}\n```")
            if tiktok_only:
                raise
    else:
        log("TikTok not set up (BUFFER_API_KEY and PAGES_TOKEN secrets); skipped")
    posted.append(dict(id=s["id"], sport=s.get("sport", "nfl"), lens=s["lens"], player=s["leader"]["name"], video_id=vid,
                       title=script["title"], writer=src, date=stamp, review=C.REVIEW_MODE, tiktok=tk, remake=remake))
    C.HISTORY_FILE.parent.mkdir(exist_ok=True)
    C.HISTORY_FILE.write_text(json.dumps(posted, indent=1))
    if vid:
        publish.notify(vid, script, s, src)


if __name__ == "__main__":
    sys.exit(main())
