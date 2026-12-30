"""Post Shorts to TikTok through Buffer (Buffer's TikTok app is already approved by TikTok, so posts can be public).

Buffer only accepts media by public link, so each video is first published on the channel's GitHub Pages site
(https://thefoamfinga-lgtm.github.io/v/...), which needs PAGES_TOKEN: a fine-grained token with Contents
read/write on that one repo. Videos older than KEEP_DAYS are removed from the site on later runs; clean() deletes videos for good,
from the site's files and from its history (floor/post.py does that every day with videos whose posts were sent).

Review mode: the post is sent as a Buffer *reminder* (you tap Post in the Buffer app). Otherwise it auto-publishes.
Run `python -m pipeline.tiktok --check` to test the Buffer key, the TikTok channel and the Pages token."""
import json, os, re, shutil, subprocess, sys, tempfile, time, urllib.error, urllib.request
from datetime import datetime, timedelta, timezone
from . import config as C

API = "https://api.buffer.com"
PAGES_REPO = "thefoamfinga-lgtm/thefoamfinga-lgtm.github.io"
PAGES_URL = "https://thefoamfinga-lgtm.github.io"
KEEP_DAYS = int(os.environ.get("TIKTOK_KEEP_DAYS", "14"))
MIN_SECONDS = int(os.environ.get("TIKTOK_MIN_SECONDS", "61"))   # Creator Rewards only pays on videos of a minute+
AI_LABEL = os.environ.get("TIKTOK_AI_LABEL", "1") == "1"           # AI-narrated videos must carry TikTok's AI label


def ready():
    return bool(os.environ.get("BUFFER_API_KEY") and os.environ.get("PAGES_TOKEN"))


# ------------------------------------------------------------------ Buffer GraphQL
def gql(query, variables=None):
    body = json.dumps({"query": query, "variables": variables or {}}).encode()
    req = urllib.request.Request(API, data=body, method="POST", headers={
        "Content-Type": "application/json", "Authorization": f"Bearer {os.environ['BUFFER_API_KEY']}"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            out = json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Buffer API HTTP {e.code}: {e.read()[:400]!r}")
    if out.get("errors"):
        raise RuntimeError("Buffer API: " + "; ".join(e.get("message", str(e)) for e in out["errors"]))
    return out["data"]


CHANNEL = os.environ.get("TIKTOK_ACCOUNT", "foam.finga")    # which connected TikTok account this pipeline posts to


def tiktok_channel(account=None):
    """The Buffer channel for `account` (a TikTok username). Never falls back to a different TikTok account."""
    want = (account or CHANNEL).lstrip("@").lower()
    orgs = gql("query { account { organizations { id name } } }")["account"]["organizations"]
    seen = []
    for o in orgs:
        chans = gql("query { channels(input: {organizationId: %s}) { id name displayName service isQueuePaused } }"
                    % json.dumps(o["id"]))["channels"]
        for c in chans:
            if c["service"].lower() == "tiktok":
                seen.append(c.get("name") or c.get("displayName"))
                if want in {str(c.get("name", "")).lstrip("@").lower(), str(c.get("displayName", "")).lstrip("@").lower()}:
                    return o, c, chans
    raise RuntimeError(f"TikTok account '{want}' isn't connected in Buffer (connected TikTok accounts: {', '.join(seen) or 'none'}).")


# When TikTok posts go live (Eastern): weekday evenings before tip-off, weekend lunchtime (user's pick, 12/4).
POST_TIME = {"weekday": (18, 45), "weekend": (12, 30)}


def due_time(now=None):
    """Today's posting slot in Eastern time, or 5 minutes from now if the slot has already passed (a late run)."""
    from zoneinfo import ZoneInfo
    et = ZoneInfo("America/New_York")
    now = (now or datetime.now(timezone.utc)).astimezone(et)
    h, m = POST_TIME["weekend" if now.weekday() >= 5 else "weekday"]
    if os.environ.get("TIKTOK_POST_TIME"):                     # e.g. "20:30" for another account's schedule
        h, m = (int(x) for x in os.environ["TIKTOK_POST_TIME"].split(":"))
    slot = now.replace(hour=h, minute=m, second=0, microsecond=0)
    if os.environ.get("TIKTOK_POST_NOW") == "1" or slot - now < timedelta(minutes=5):
        slot = now + timedelta(minutes=5)
    return slot.astimezone(timezone.utc)


def create_post(channel_id, video_url, caption, thumb_ms, review):
    """Due a few minutes from now so Buffer has time to fetch the video."""
    due = due_time().strftime("%Y-%m-%dT%H:%M:%S.000Z")
    q = """mutation($input: CreatePostInput!) {
      createPost(input: $input) {
        ... on PostActionSuccess { post { id dueAt } }
        ... on MutationError { message }
      }
    }"""
    inp = {"channelId": channel_id, "text": caption, "mode": "customScheduled", "dueAt": due,
           "schedulingType": "notification" if review else "automatic",
           "assets": [{"video": {"url": video_url, "metadata": {"thumbnailOffset": int(thumb_ms)}}}],
           "metadata": {"tiktok": {"isAiGenerated": AI_LABEL}}}
    res = gql(q, {"input": inp})["createPost"]
    if "post" not in res:
        raise RuntimeError(f"Buffer refused the post: {res.get('message')}")
    return res["post"]


# ------------------------------------------------------------------ video prep + hosting
def duration(mp4):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def prepare(mp4, out):
    """TikTok copy: at least a minute long (holds the last frame if needed)."""
    if MIN_SECONDS <= 0:
        shutil.copy(mp4, out)
        return out
    d = duration(mp4)
    if d >= MIN_SECONDS:
        shutil.copy(mp4, out)
    else:
        pad = MIN_SECONDS - d + 0.3
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp4), "-vf", f"tpad=stop_mode=clone:stop_duration={pad}",
                        "-af", f"apad=pad_dur={pad}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                        "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out)], check=True)
    return out


def _git(*args, cwd=None):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True, timeout=300)      # a push once hung for 25 minutes


def status(post_id):
    """What Buffer says about a post: draft, error, needs_approval, scheduled, sending or sent."""
    return gql("query($i: PostInput!) { post(input: $i) { status } }", {"i": {"id": post_id}})["post"]["status"]


def clean(gone, log=print, dry=False, url=None):
    """Delete hosted videos for good: gone(path) says which ones ("v/20261230-0541-x.mp4"). Copies that are only left in the history go too.
    Nothing else on the site changes, and if anybody pushed in the meantime nothing is deleted. Returns the paths that went."""
    url = url or f"https://x-access-token:{os.environ['PAGES_TOKEN']}@github.com/{PAGES_REPO}.git"
    tmp = tempfile.mkdtemp()
    repo = os.path.join(tmp, "site.git")
    env = {**os.environ, "FILTER_BRANCH_SQUELCH_WARNING": "1"}
    git = lambda *a: subprocess.run(["git", "-c", "core.quotepath=off", *a], cwd=repo, env=env, check=True, capture_output=True, text=True, timeout=600).stdout
    try:
        _git("clone", "-q", "--bare", "--filter=blob:none", url, repo)      # names only: the videos themselves are not downloaded
        git("config", "user.name", "foam-finger-bot"); git("config", "user.email", "actions@users.noreply.github.com")
        head, old = git("symbolic-ref", "--short", "HEAD").strip(), git("rev-parse", "HEAD").strip()
        tree = lambda: {l.split("\t", 1)[1]: l.split("\t", 1)[0] for l in git("ls-tree", "-r", "HEAD").splitlines()}
        before = tree()
        ever = {f for f in git("log", "--format=", "--name-only", "--no-renames", "HEAD", "--", "v").splitlines() if f}
        drop = sorted(f for f in ever if f.startswith("v/") and (f not in before or gone(f)))
        log(f"site: {len([f for f in before if f.startswith('v/')])} videos, {len(drop)} to delete for good" + (" (not deleted, only looking)" if dry else ""))
        for f in drop:
            log(f"  {f}" + ("" if f in before else " (only in the history)"))
        if dry or not drop:
            return drop
        lst = os.path.join(tmp, "drop.txt")
        with open(lst, "w") as o:
            o.write("\n".join(drop) + "\n")
        git("filter-branch", "-f", "--prune-empty", "--index-filter", f"git --literal-pathspecs rm -rq --cached --ignore-unmatch --pathspec-from-file={lst}", "--", head)
        if tree() != {k: v for k, v in before.items() if k not in drop}:
            raise RuntimeError("the cleaned site isn't the old one minus those videos: nothing deleted")
        git("push", "-q", f"--force-with-lease={head}:{old}", "origin", f"{head}:{head}")
        log(f"deleted {len(drop)}")
        return drop
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def host(mp4, name, log=print, prune=True):
    """Commit the video to the Pages site and wait until its public URL serves it. prune = take videos older than KEEP_DAYS off the site."""
    tok = os.environ["PAGES_TOKEN"]
    tmp = tempfile.mkdtemp()
    repo = os.path.join(tmp, "site")
    _git("clone", "-q", "--depth", "1", f"https://x-access-token:{tok}@github.com/{PAGES_REPO}.git", repo)
    vdir = os.path.join(repo, "v")
    os.makedirs(vdir, exist_ok=True)
    cutoff = (datetime.now(timezone.utc) - timedelta(days=KEEP_DAYS)).strftime("%Y%m%d")
    for f in os.listdir(vdir):                      # files are named YYYYMMDD-...; old ones come off the site
        m = re.match(r"(\d{8})-", f)
        if prune and m and m.group(1) < cutoff:
            os.remove(os.path.join(vdir, f))
    shutil.copy(mp4, os.path.join(vdir, name))
    if not os.path.exists(os.path.join(repo, ".nojekyll")):
        open(os.path.join(repo, ".nojekyll"), "w").close()      # serve files as-is, deploy faster
    _git("config", "user.name", "foam-finger-bot", cwd=repo)
    _git("config", "user.email", "actions@users.noreply.github.com", cwd=repo)
    _git("add", "-A", cwd=repo)
    _git("commit", "-q", "-m", f"Video for TikTok: {name}", cwd=repo)
    _git("push", "-q", "origin", "HEAD", cwd=repo)
    shutil.rmtree(tmp, ignore_errors=True)
    url = f"{PAGES_URL}/v/{name}"
    size = os.path.getsize(mp4)
    for i in range(40):                             # Pages usually deploys in 1-3 minutes
        time.sleep(15)
        try:
            req = urllib.request.Request(url, method="HEAD")
            with urllib.request.urlopen(req, timeout=30) as r:
                if r.status == 200 and int(r.headers.get("Content-Length", size)) == size:
                    log(f"video is live at {url}")
                    return url
        except Exception:
            pass
    raise RuntimeError(f"GitHub Pages didn't serve {url} within 10 minutes")


def caption(script, story, team_nick=None):
    """Hook title, a plain keyword line for TikTok search, credits, then up to 7 hashtags."""
    from .writer import prof
    s = prof(story)
    L = s["leader"]
    tag = lambda x: "#" + re.sub(r"[^A-Za-z0-9]", "", str(x).title().replace(" ", "")) if x else ""
    full = f"{L.get('first') or ''} {L['name']}".strip()
    topic = str(s.get("short", "")).title()
    when = {"nfl": f"NFL Week {s['week']}", "cfb": f"College Football Week {s['week']}"}.get(s["sport"], f"{s['league']} {s['season_label']}")
    keywords = " · ".join(x for x in (full, f"{topic} stats" if topic else "", when) if x)
    music = f"\nMusic: {'; '.join(script['music'])}" if script.get("music") else ""
    week_tag = {"nfl": f"#NFLWeek{s['week']}", "cfb": f"#CFBWeek{s['week']}"}.get(s["sport"], "")
    tags = list(s["tags"]) + [week_tag, tag(full), tag(team_nick or L["team"]), tag(topic)]
    tags = list(dict.fromkeys(t for t in tags if len(t) > 1))[:7]
    return f"{script['title']}\n\n{keywords}\nStats: {s['credit']}. AI-narrated.{music}\n\n" + " ".join(tags)


def post_short(mp4, script, story, timeline, work, team_nick=None, log=print):
    """Returns the Buffer post id."""
    o, ch, _ = tiktok_channel()
    tk = prepare(mp4, work / "tiktok.mp4")
    name = f"{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M')}-{story['lens']}.mp4"
    url = host(tk, name, log)
    hook = next((s for s in (timeline or {}).get("segments", []) if s["scene"] == "hook"), None)
    thumb_ms = int(((hook["start"] + 1.5) if hook else 3.0) * 1000)
    text = script.get("tiktok_caption") or caption(script, story, team_nick)
    p = create_post(ch["id"], url, text, thumb_ms, C.REVIEW_MODE)
    log(f"TikTok post {p['id']} due {p['dueAt']} ({'reminder in the Buffer app' if C.REVIEW_MODE else 'auto-publish'})")
    return p["id"]


def check():
    """Setup test: Buffer key, TikTok channel, Pages token (pushes and removes a tiny test file)."""
    ok = True
    if not os.environ.get("BUFFER_API_KEY"):
        print("✗ BUFFER_API_KEY secret is missing"); ok = False
    else:
        try:
            o, ch, chans = tiktok_channel()
            print("✓ Buffer key works")
            print("  channels:", ", ".join(f"{c['service']}:{c.get('displayName') or c['name']}" for c in chans))
            print(f"✓ TikTok channel connected: {ch.get('displayName') or ch['name']}" + ("  (queue is PAUSED in Buffer)" if ch["isQueuePaused"] else ""))
        except Exception as e:
            print("✗", e); ok = False
        try:
            q = ('query { posts(input: {organizationId: %s, filter: {channelIds: [%s]}}) '
                 '{ edges { node { id status dueAt sentAt text error { message } } } } }') % (json.dumps(o["id"]), json.dumps(ch["id"]))
            edges = gql(q)["posts"]["edges"]
            print(f"  recent TikTok posts ({len(edges)}):")
            for e in edges[:8]:
                n = e["node"]
                err = f"  ERROR: {n['error']['message']}" if n.get("error") else ""
                print(f"   - {n['status']}: due {n['dueAt']}, sent {n.get('sentAt')}: {n['text'].splitlines()[0][:60]}{err}")
        except Exception as e:
            print("  (couldn't list posts:", e, ")")
        try:
            t = gql('query { __type(name: "ShareMode") { enumValues { name } } }')["__type"]
            print("  share modes:", ", ".join(v["name"] for v in t["enumValues"]))
        except Exception:
            pass
    if not os.environ.get("PAGES_TOKEN"):
        print("✗ PAGES_TOKEN secret is missing"); ok = False
    else:
        try:
            tmp = tempfile.mkdtemp(); repo = os.path.join(tmp, "site")
            _git("clone", "-q", "--depth", "1", f"https://x-access-token:{os.environ['PAGES_TOKEN']}@github.com/{PAGES_REPO}.git", repo)
            _git("push", "--dry-run", "-q", "origin", "HEAD", cwd=repo)
            print("✓ PAGES_TOKEN can write to the website repo")
        except subprocess.CalledProcessError as e:
            print("✗ PAGES_TOKEN can't write to the website repo:", (e.stderr or "")[-300:]); ok = False
    return ok


if __name__ == "__main__" and "--check" in sys.argv:
    sys.exit(0 if check() else 1)
