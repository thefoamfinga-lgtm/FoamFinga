"""the.floor.below: put finished episodes on TikTok through Buffer.

Each morning the workflow gives the next unposted episodes today's time slots. Finished videos wait in the branch `floor-queue`; captions in
floor/queue.json; what went out in history/floor.json. No repeats, and nothing is posted while floor/config.json has no account.

    python floor/post.py plan            what would go out today (posts nothing)
    python floor/post.py today           schedule today's posts
    python floor/post.py now EPISODE     one episode, right away
    python floor/post.py youtube EPISODE one episode to YouTube only, right away
    python floor/post.py views           public view counts on YouTube
    python floor/post.py clean [look]    delete videos that are out from the hosting site, for good ("look": only show which)

`today` cleans first (ten videos a day add up fast; the site may hold 1 GB). Only videos whose post Buffer calls "sent" are deleted.

YouTube Shorts gets the same videos at the same times when floor/config.json says "youtube": true (approved on 12/28).
"""
import json
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
ET = ZoneInfo("America/New_York")
HIST = ROOT / "history" / "floor.json"
DAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")


def load(p, default=None):
    return json.loads(Path(p).read_text()) if Path(p).exists() else default


def waiting(queue, done):
    ids = {d["id"] for d in done}
    return [q for q in queue if q["id"] not in ids]


def plan(cfg, queue, done, now):
    """[(when, episode)] for the rest of today."""
    left = waiting(queue, done)
    taken = {datetime.fromisoformat(d["due"]).astimezone(ET).replace(second=0, microsecond=0) for d in done}
    free = []
    for hhmm in cfg["slots"].get(DAYS[now.weekday()], [])[:cfg["per_day"]]:
        h, m = map(int, hhmm.split(":"))
        when = now.replace(hour=h, minute=m, second=0, microsecond=0)
        if when > now + timedelta(minutes=10) and when not in taken:               # extra posts made by hand don't cost a slot
            free.append(when)
    n = min(len(free), len(left))
    if cfg.get("spread") and 1 < n < len(free):                # fewer videos than slots: spread them over the day
        free = [free[round(k * (len(free) - 1) / (n - 1))] for k in range(n)]
    return list(zip(free, left))


def fetch(name):
    d = Path(tempfile.mkdtemp())
    subprocess.run(["git", "fetch", "-q", "--depth", "1", "origin", "floor-queue"], cwd=ROOT, check=True)
    (d / name).write_bytes(subprocess.run(["git", "show", f"FETCH_HEAD:{name}"], cwd=ROOT, check=True, capture_output=True).stdout)
    return d / name


def youtube_meta(ep, when=None):
    """What YouTube is told about a video. With a time it is uploaded private and YouTube makes it public then."""
    first = ep["caption"].split("\n")[0]
    status = {"privacyStatus": "private" if when else "public", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": False}
    if when:
        status["publishAt"] = when.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {"snippet": {"title": first[:100], "description": ep["caption"], "categoryId": "27",
                        "tags": [w[1:] for w in ep["caption"].split() if w.startswith("#")]}, "status": status}


def youtube(ep, mp4, when=None):
    from pipeline import publish as P
    try:
        v = P.send(mp4, youtube_meta(ep, when))
    except Exception as e:
        raise RuntimeError(f"YouTube said {e}: {getattr(e, 'read', lambda: b'')()[:400]!r}") from None
    vid = v["id"]
    print("youtube", ep["id"], "https://youtu.be/" + vid, v.get("status", {}))      # shows if YouTube kept it private
    return vid


def send(cfg, when, ep, yt=None):
    from pipeline import tiktok as T
    _, ch, _ = T.tiktok_channel(cfg["account"])
    mp4 = fetch(ep["file"])
    url = T.host(mp4, f"{datetime.now(timezone.utc):%Y%m%d-%H%M}-{ep['id']}.mp4", prune=False)      # clean() decides what goes, not the date
    when = max(when, datetime.now(ET) + timedelta(minutes=2))      # hosting takes a few minutes
    T.due_time = lambda now=None: when.astimezone(timezone.utc)
    p = T.create_post(ch["id"], url, ep["caption"], ep["thumb_ms"], False)
    done = load(HIST, [])
    done.append(dict(id=ep["id"], due=when.isoformat(), post=p["id"], account=cfg["account"]))
    HIST.write_text(json.dumps(done, indent=1))                # saved first: a YouTube problem must not cause a second TikTok
    if yt:                                                     # swap: the YouTube copy stays what it is
        done[-1]["youtube"] = yt; HIST.write_text(json.dumps(done, indent=1))
    elif cfg.get("youtube") and yt is None:
        try:
            done[-1]["youtube"] = youtube(ep, mp4, when)
            HIST.write_text(json.dumps(done, indent=1))
        except Exception as e:
            print("::warning::YouTube upload failed for", ep["id"], e, getattr(e, "read", lambda: b"")()[:300])
    print("scheduled", ep["id"], when, p["id"])


def is_out(name, done, now, status):
    """May this hosted file ("v/20261230-0541-petiot.mp4") be deleted? Only if every post of that episode was due an hour ago or more and was really sent."""
    m = re.fullmatch(r"v/\d{8}-\d{4}-(.+)\.mp4", name)
    posts = [d for d in done if m and d["id"] == m[1]]
    if not posts or any(datetime.fromisoformat(d["due"]) > now - timedelta(hours=1) for d in posts):
        return False
    for d in posts:
        try:
            s = status(d["post"])
        except Exception as e:
            s = f"unknown ({str(e)[:120]})"
        if s != "sent":
            print(f"::warning::{d['id']}: its TikTok post is '{s}', so its video stays on the site")
            return False
    return True


def clean(done, now, dry=False):
    """Posted videos leave the hosting site for good. A problem here never stops the posts."""
    from pipeline import tiktok as T
    seen = {}
    ask = lambda p: seen[p] if p in seen else seen.setdefault(p, T.status(p))
    try:
        for d in done[-12:] if dry else []:
            print(" ", d["id"], "due", d["due"][:16], "Buffer says:", ask(d["post"]))
        T.clean(lambda f: is_out(f, done, now, ask), dry=dry)
    except Exception as e:                                     # never print the command: it holds the token
        print("::warning::the hosting site was not cleaned:", type(e).__name__, "" if isinstance(e, subprocess.SubprocessError) else str(e)[:200])


def pull(done, eps, youtube=True):
    """Take posts back that haven't gone out yet, on both sites. Never touches anything that is already public."""
    import urllib.request
    from pipeline import publish as P, tiktok as T
    for e in eps:
        d = next(x for x in done if x["id"] == e)
        if datetime.fromisoformat(d["due"]) < datetime.now(ET) + timedelta(minutes=3):
            sys.exit(f"{e} is already out, or about to go out: left alone")
        r = T.gql("mutation($i: DeletePostInput!) { deletePost(input: $i) { __typename ... on VoidMutationError { message } } }", {"i": {"id": d["post"]}})["deletePost"]
        if r["__typename"] != "DeletePostSuccess":
            sys.exit(f"Buffer kept {e}: {r}")
        if d.get("youtube") and youtube:
            tok = P.access_token()
            head = {"Authorization": "Bearer " + tok}
            with urllib.request.urlopen(urllib.request.Request("https://www.googleapis.com/youtube/v3/videos?part=status&id=" + d["youtube"], headers=head), timeout=60) as q:
                it = json.load(q)["items"]
            if it and it[0]["status"]["privacyStatus"] == "private":
                urllib.request.urlopen(urllib.request.Request("https://www.googleapis.com/youtube/v3/videos?id=" + d["youtube"], headers=head, method="DELETE"), timeout=60).close()
            else:
                print("::warning::YouTube", e, "was left alone:", it and it[0]["status"])
        done.remove(d)
        HIST.write_text(json.dumps(done, indent=1))
        print("pulled", e)
    return done


def listing(cfg):
    """What is really on both sites: the check on history/floor.json."""
    import urllib.request
    from pipeline import publish as P, tiktok as T
    o, ch, _ = T.tiktok_channel(cfg["account"])
    q = ('query { posts(input: {organizationId: %s, filter: {channelIds: [%s]}}) { edges { node { id status dueAt text } } } }') % (json.dumps(o["id"]), json.dumps(ch["id"]))
    for e in T.gql(q)["posts"]["edges"][:12]:
        n = e["node"]
        print("TT", n["id"], n["status"], n["dueAt"], n["text"].splitlines()[0][:60])
    head = {"Authorization": "Bearer " + P.access_token()}
    get = lambda u: json.load(urllib.request.urlopen(urllib.request.Request("https://www.googleapis.com/youtube/v3/" + u, headers=head), timeout=60))
    up = get("channels?part=contentDetails&mine=true")["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    ids = [x["contentDetails"]["videoId"] for x in get("playlistItems?part=contentDetails&maxResults=15&playlistId=" + up)["items"]]
    for v in get("videos?part=status,snippet,processingDetails&id=" + ",".join(ids))["items"]:
        print("YT", v["id"], v["status"]["privacyStatus"], v["status"].get("publishAt"), v["status"]["uploadStatus"], v["snippet"]["title"][:60])


def views():
    """Public view counts of the channel's videos, and whether it may upload long videos."""
    import urllib.request
    from pipeline import publish as P
    head = {"Authorization": "Bearer " + P.access_token()}
    get = lambda u: json.load(urllib.request.urlopen(urllib.request.Request("https://www.googleapis.com/youtube/v3/" + u, headers=head), timeout=60))
    c = get("channels?part=contentDetails,statistics,status&mine=true")["items"][0]
    print("channel: subscribers", c["statistics"].get("subscriberCount"), "| views", c["statistics"].get("viewCount"), "| videos", c["statistics"].get("videoCount"), "| long uploads:", c["status"].get("longUploadsStatus"))
    up, ids, tok = c["contentDetails"]["relatedPlaylists"]["uploads"], [], ""
    while len(ids) < 150:
        r = get("playlistItems?part=contentDetails&maxResults=50&playlistId=" + up + ("&pageToken=" + tok if tok else ""))
        ids += [x["contentDetails"]["videoId"] for x in r["items"]]; tok = r.get("nextPageToken", "")
        if not tok:
            break
    for i in range(0, len(ids), 50):
        for v in get("videos?part=status,snippet,statistics,contentDetails&id=" + ",".join(ids[i:i + 50]))["items"]:
            if v["status"]["privacyStatus"] == "public":
                print("V", v["snippet"]["publishedAt"][:16], v["statistics"].get("viewCount"), "views", v["statistics"].get("likeCount"), "likes", v["statistics"].get("commentCount"), "comments", v["contentDetails"]["duration"], v["snippet"]["title"][:80])
            elif v["status"].get("publishAt"):
                print("SCHEDULED", v["status"]["publishAt"], v["status"].get("uploadStatus"), v["contentDetails"].get("definition"), v["contentDetails"]["duration"], "own thumbnail:", "maxres" in v["snippet"]["thumbnails"], v["status"].get("rejectionReason", ""), v["contentDetails"].get("contentRating") or "", v["snippet"]["title"][:80])


def probe():
    """What this login may do (prints no secrets)."""
    import urllib.request
    from pipeline import publish as P, tiktok as T
    f = T.gql('query { __type(name: "Mutation") { fields { name args { name type { name ofType { name } } } } } }')["__type"]["fields"]
    print("buffer:", [(x["name"], [(y["name"], y["type"]["name"] or (y["type"]["ofType"] or {}).get("name")) for y in x["args"]]) for x in f if "ost" in x["name"]])
    q = T.gql('query { __type(name: "Query") { fields { name args { name type { name ofType { name } } } } } }')["__type"]["fields"]
    print("buffer asks:", [(x["name"], [(y["name"], y["type"]["name"] or (y["type"]["ofType"] or {}).get("name")) for y in x["args"]]) for x in q if "ost" in x["name"]])
    print("statuses:", [v["name"] for v in (T.gql('query { __type(name: "PostStatus") { enumValues { name } } }')["__type"] or {}).get("enumValues", [])])
    for n in ("DeletePostInput", "DeletePostPayload", "PostInput"):
        t = T.gql('query { __type(name: "%s") { kind inputFields { name type { name ofType { name } } } possibleTypes { name fields { name } } } }' % n)["__type"]
        print(n, t)
    with urllib.request.urlopen("https://oauth2.googleapis.com/tokeninfo?access_token=" + P.access_token(), timeout=30) as r:
        print("youtube may:", json.load(r).get("scope"))


def main():
    cfg, queue, done = load(ROOT / "floor/config.json"), load(ROOT / "floor/queue.json"), load(HIST, [])
    now, what = datetime.now(ET), sys.argv[1]
    if what == "probe":
        return probe()
    if what == "clean":
        return clean(done, now, dry="look" in sys.argv[2:])
    if what == "views":
        return views()
    if what == "list":
        return listing(cfg)
    if what == "pull":                                        # pull ep1 ep2: take scheduled posts back so that they can be replaced
        return pull(done, sys.argv[2:])
    if what == "swap":                                        # swap ep1 ep2: like replace, but TikTok only (YouTube's daily upload limit is used up)
        for e in sys.argv[2:]:
            d = next(x for x in load(HIST, []) if x["id"] == e)
            ep, when = next(q for q in queue if q["id"] == e), datetime.fromisoformat(d["due"])
            fetch(ep["file"])
            pull(load(HIST, []), [e], youtube=False)
            send(cfg, when, ep, yt=d.get("youtube") or False)
        return
    if what == "replace":                                     # replace ep1 ep2: the new file from floor-queue, at the time that was planned
        for e in sys.argv[2:]:
            d = next(x for x in load(HIST, []) if x["id"] == e)
            ep, when = next(q for q in queue if q["id"] == e), datetime.fromisoformat(d["due"])
            fetch(ep["file"])                                 # the new one must be there before the old one goes
            pull(load(HIST, []), [e])                         # fresh every time: send() writes the same file
            send(cfg, when, ep)
        return
    if what in ("plan", "today"):
        jobs = plan(cfg, queue, done, now)
    elif what == "youtube":
        ep = next(q for q in queue if q["id"] == sys.argv[2])
        d = next((d for d in done if d["id"] == ep["id"]), None)
        if d and d.get("youtube"):
            sys.exit(f"{ep['id']} is already on YouTube")
        when = datetime.fromisoformat(d["due"]) if d else None      # not out on TikTok yet: YouTube waits for the same moment
        vid = youtube(ep, fetch(ep["file"]), when if when and when > datetime.now(ET) + timedelta(minutes=10) else None)
        if d:
            d["youtube"] = vid
            HIST.write_text(json.dumps(done, indent=1))
        return
    else:
        ep = next(q for q in queue if q["id"] == sys.argv[2])
        if ep not in waiting(queue, done):
            sys.exit(f"{ep['id']} has already been posted")
        jobs = [(now, ep)]
    print(f"{len(waiting(queue, done))} waiting, {len(jobs)} for today")
    for when, ep in jobs:
        print(" ", when.strftime("%a %H:%M"), ep["id"])
    if what == "plan":
        return
    if not cfg["account"]:
        print("no account set in floor/config.json: nothing posted")
        return
    if what == "today":
        clean(done, now)
    for when, ep in jobs:
        send(cfg, when, ep)
    if what == "today" and cfg.get("youtube"):
        catch_up(queue, now)


def catch_up(queue, now):
    """YouTube takes about ten uploads in 24 hours: what it refused goes up later, newest first, until it refuses again."""
    done = load(HIST, [])
    for d in reversed(done):
        ep = next((q for q in queue if q["id"] == d["id"]), None)
        if d.get("youtube") or not ep or datetime.fromisoformat(d["due"]) < now - timedelta(days=4):
            continue
        due = datetime.fromisoformat(d["due"])
        try:
            d["youtube"] = youtube(ep, fetch(ep["file"]), due if due > datetime.now(ET) + timedelta(minutes=10) else None)
        except Exception as e:
            print("::warning::YouTube", ep["id"], str(e)[:200])
            return
        HIST.write_text(json.dumps(done, indent=1))


if __name__ == "__main__":
    main()
