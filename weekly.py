"""Weekly long-form episode: "NFL Week N by the Numbers" (8-12 minutes, horizontal, with chapters).
Runs Tuesdays after Monday Night Football. Same safety rails as the Shorts: facts-checked script, template fallback,
review mode, one episode per week."""
import argparse, json, os, shutil, sys, traceback
from datetime import datetime, timezone
from pipeline import config as C, data, stories, episode, episode_writer as EW, voice, render_long, assemble, thumbnail, publish

EPISODES_FILE = C.ROOT / "history" / "episodes.json"


def log(*a):
    print(datetime.now(timezone.utc).strftime("%H:%M:%S"), *a, flush=True)


def pick_stories(cands, n=3):
    """Top stories with a different player and a different stat lens each."""
    out, players, lenses = [], set(), set()
    for s in sorted(cands, key=lambda s: -s["score"]):
        if s["leader"]["name"] in players or s["lens"] in lenses:
            continue
        out.append(s); players.add(s["leader"]["name"]); lenses.add(s["lens"])
        if len(out) == n:
            break
    return out


def narration_plan(scripts):
    """Flatten the segment scripts into voice beats: '3:item1' = segment 3, item 1."""
    beats, order, pauses = {}, [], {}
    for i, s in enumerate(scripts):
        sc = s["script"]
        keys = [("lead", sc.get("lead", []))] + [(f"item{j}", it) for j, it in enumerate(sc.get("items", []))] + [("close", sc.get("close", []))]
        keys = [(k, v) for k, v in keys if v]
        for n, (k, chunks) in enumerate(keys):
            name = f"{i}:{k}"
            beats[name] = chunks; order.append(name)
            pauses[name] = 0.8 if (s["kind"] == "open" and k == "lead") else (0.45 if k.startswith("item") else 0.35)
            if n == len(keys) - 1 and i < len(scripts) - 1:
                pauses[name] = render_long.CHAPTER_GAP
    return {"beats": beats}, order, pauses


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--season", type=int); ap.add_argument("--force", action="store_true")
    ap.add_argument("--stills", help="comma-separated seconds: render just these frames (for checking the look)")
    args = ap.parse_args()
    season = args.season or C.current_season()
    cur, hist, games, teams = data.current_pbp(season), data.history_pbp(season), data.schedule(), data.teams()
    week = data.completed_week(cur, games, season)
    log("season", season, "week", week)
    if week < 4:
        log("too early in the season for an episode"); return 0
    done = json.loads(EPISODES_FILE.read_text()) if EPISODES_FILE.exists() else []
    ep_id = f"{season}-w{week}-episode"
    if any(e["id"] == ep_id for e in done) and not args.force:
        log("already posted", ep_id); return 0
    try:
        firsts = data.first_names()
    except Exception as e:
        log("first names unavailable:", e); firsts = {}
    try:
        fw = data.fantasy_weekly(season)
    except Exception as e:
        log("fantasy data unavailable:", e); fw = None
    try:
        pn = data.player_names()
    except Exception as e:
        log("player names unavailable:", e); pn = {}
    cands = stories.find(cur, hist, season, week, teams, lambda tm: data.games_left(games, season, tm, week), firsts)
    ep = episode.build(season, week, cur, hist, games, teams, firsts, fw, pick_stories(cands), pn)
    log("segments:", ", ".join(s["kind"] for s in ep["segments"]))
    EW.set_teams(teams)
    known = set()
    for col in ("passer_player_name", "rusher_player_name", "receiver_player_name"):
        for df in (cur, hist):
            known |= {str(n).split(".")[-1] for n in df[col].dropna().unique()}
    scripts = EW.write_episode(ep, known, log)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M")
    work = C.OUT / f"{stamp}-episode"
    if work.exists(): shutil.rmtree(work)
    work.mkdir(parents=True)
    (work / "episode.json").write_text(json.dumps(ep, indent=1, default=str))
    (work / "scripts.json").write_text(json.dumps(scripts, indent=1))
    words = sum(len(c["say"].split()) for s in scripts for part in [s["script"]["lead"]] + s["script"]["items"] + [s["script"]["close"]] for c in part)
    log("script:", words, "words;", ", ".join(f"{s['kind']}={s['writer']}" for s in scripts))
    plan, order, pauses = narration_plan(scripts)
    C.VOICE_SPEED = float(os.environ.get("EPISODE_VOICE_SPEED", "1.0"))   # a touch slower than the Shorts
    tl = voice.narrate(plan, work / "vo.wav", order=order, pauses=pauses)
    (work / "timeline.json").write_text(json.dumps(tl, indent=1))
    log(f"voice {tl['duration'] / 60:.1f} min")
    team_cols = {a: (r.team_color, r.team_color2, r.team_color3) for a, r in teams.iterrows()}
    if args.stills:
        render_long.render_video(ep, scripts, tl, team_cols, work, still_times=[float(x) for x in args.stills.split(",")])
        log("stills in", work); return 0
    n, drawn, chapters = render_long.render_video(ep, scripts, tl, team_cols, work)
    log(f"rendered {n} frames ({drawn} drawn, the rest reused)")
    mp4 = work / "video.mp4"
    music = assemble.mux(work / "video_silent.mp4", work / "vo.wav", mp4, seed=ep_id)
    log("music:", ", ".join(music) or "none")
    (work / "video_silent.mp4").unlink()
    title, desc = EW.title_and_description(ep, chapters)
    if music:
        desc += "\nMusic: " + "; ".join(music)
    meta = {"title": title, "description": desc, "chapters": chapters}
    (work / "meta.json").write_text(json.dumps(meta, indent=1))
    log("title:", title)
    thumb = thumbnail.make_episode(ep, team_cols, work / "thumbnail.jpg")
    log("video", mp4, "| thumbnail", thumb)
    if C.DRY_RUN:
        log("DRY_RUN: not uploading"); return 0
    missing = [k for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN") if not os.environ.get(k)]
    if missing:
        log("YouTube isn't set up (missing " + ", ".join(missing) + "): made the episode but skipped the upload"); return 0
    tags = ["NFL", f"NFL Week {week}", "NFL stats", "fantasy football", "NFL analytics", "EPA", "NFL highlights by the numbers"]
    vid = publish.upload(mp4, meta, tags=tags)
    log("uploaded", vid, "private (review mode)" if C.REVIEW_MODE else "public")
    log("thumbnail set" if publish.set_thumbnail(vid, thumb) else "thumbnail skipped")
    done.append(dict(id=ep_id, video_id=vid, title=title, date=stamp, words=words, minutes=round(tl["duration"] / 60, 1),
                     writers={s["kind"]: s["writer"] for s in scripts}, review=C.REVIEW_MODE))
    EPISODES_FILE.parent.mkdir(exist_ok=True)
    EPISODES_FILE.write_text(json.dumps(done, indent=1))
    status = ("🔒 **Uploaded as private (review mode).** Watch it, then set it to Public in YouTube Studio."
              if C.REVIEW_MODE else "✅ **Published publicly.**")
    chap = "\n".join(l for l in desc.splitlines() if l[:1].isdigit())
    publish.alert(f"New episode: {title[:80]}", f"{status}\n\n- Watch: https://youtu.be/{vid}\n- Edit: https://studio.youtube.com/video/{vid}/edit\n"
                  f"- Length: {tl['duration'] / 60:.1f} min, {words} words\n- Writers: " +
                  ", ".join(f"{s['kind']}={s['writer']}" for s in scripts) + f"\n\n### Chapters\n{chap}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        traceback.print_exc()
        sys.exit(1)
