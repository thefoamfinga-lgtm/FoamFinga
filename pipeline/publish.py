"""Upload to YouTube (Data API v3, resumable upload) and open a GitHub issue so you get an email."""
import json, os, urllib.parse, urllib.request
from . import config as C


def access_token():
    body = urllib.parse.urlencode({
        "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
    with urllib.request.urlopen(urllib.request.Request("https://oauth2.googleapis.com/token", data=body), timeout=60) as r:
        return json.load(r)["access_token"]


def upload(mp4, script, story=None, tags=None):
    tok = access_token()
    if not tags:
        league = story.get("league", "NFL")
        tags = [league, f"{league} stats", "sports analytics", story["leader"]["name"], story["leader"]["team"],
                story.get("x_short", "EPA")]
    meta = {
        "snippet": {"title": script["title"][:100], "description": script["description"][:4900], "tags": tags,
                    "categoryId": "17"},
        "status": {"privacyStatus": "private" if C.REVIEW_MODE else "public", "selfDeclaredMadeForKids": False,
                   "containsSyntheticMedia": C.LABEL_SYNTHETIC},
    }
    video = send(mp4, meta, tok)
    asked = meta["status"]["privacyStatus"]
    got = video.get("status", {}).get("privacyStatus", asked)
    if asked == "public" and got != "public":
        # YouTube can lock uploads from unaudited API projects as private; say so instead of failing quietly
        alert("YouTube kept a video private",
              f"https://studio.youtube.com/video/{video['id']}/edit was uploaded as public but YouTube set it to **{got}**. "
              "If Studio says it's locked, YouTube wants the Google Cloud project audited before API uploads can be public "
              "(YouTube API Services audit form). Until then, set the repo variable REVIEW_MODE=true and publish by hand.")
        print(f"warning: YouTube set {video['id']} to {got}, not public")
    return video["id"]


def send(mp4, meta, tok=None):
    """Resumable upload with ready-made metadata; returns YouTube's answer."""
    tok = tok or access_token()
    size = mp4.stat().st_size
    req = urllib.request.Request(
        "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        data=json.dumps(meta).encode(), method="POST",
        headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8",
                 "X-Upload-Content-Length": str(size), "X-Upload-Content-Type": "video/mp4"})
    with urllib.request.urlopen(req, timeout=60) as r:
        url = r.headers["Location"]
    with open(mp4, "rb") as f:
        put = urllib.request.Request(url, data=f, method="PUT",
                                     headers={"Authorization": f"Bearer {tok}", "Content-Type": "video/mp4",
                                              "Content-Length": str(size)})
        with urllib.request.urlopen(put, timeout=1800) as r:
            return json.load(r)


def notify(video_id, script, story, writer_src):
    """Open a GitHub issue; GitHub emails the repo owner. Needs GITHUB_TOKEN with issues: write."""
    repo, tok = os.environ.get("GITHUB_REPOSITORY"), os.environ.get("GITHUB_TOKEN")
    if not (repo and tok):
        return
    lines = "\n".join(f"- **{b}**: " + " ".join(c["cap"] for c in chunks) for b, chunks in script["beats"].items())
    status = ("🔒 **Uploaded as private (review mode).** Watch it, then set it to Public in YouTube Studio "
              "if it looks right." if C.REVIEW_MODE else "✅ **Published publicly.**")
    body = (f"{status}\n\n- Watch: https://youtu.be/{video_id}\n- Edit / publish: https://studio.youtube.com/video/{video_id}/edit\n"
            f"- Story: `{story['id']}` (score {story['score']})\n- Script written by: `{writer_src}`\n\n"
            f"### Captions\n{lines}\n\n---\nTo stop reviewing and post automatically: repo **Settings → Secrets and variables → "
            f"Actions → Variables** → set `REVIEW_MODE` to `false`. Close this issue when you're done with it.")
    req = urllib.request.Request(f"https://api.github.com/repos/{repo}/issues", method="POST",
                                 data=json.dumps({"title": f"New video: {script['title'][:80]}", "body": body}).encode(),
                                 headers={"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json"})
    try:
        urllib.request.urlopen(req, timeout=60).read()
    except Exception as e:
        print("could not open GitHub issue:", e)


def alert(title, body):
    repo, tok = os.environ.get("GITHUB_REPOSITORY"), os.environ.get("GITHUB_TOKEN")
    if not (repo and tok):
        return
    req = urllib.request.Request(f"https://api.github.com/repos/{repo}/issues", method="POST",
                                 data=json.dumps({"title": title, "body": body}).encode(),
                                 headers={"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json"})
    try:
        urllib.request.urlopen(req, timeout=60).read()
    except Exception as e:
        print("could not open GitHub issue:", e)


def set_thumbnail(video_id, jpg, tries=6, wait=60):
    """Custom thumbnail. YouTube accepts it once the upload has finished processing, so retry for a few minutes.
    Needs a phone-verified channel; if YouTube says no, the video keeps its auto-picked frame."""
    import time
    data = open(jpg, "rb").read()
    last = None
    for i in range(tries):
        try:
            tok = access_token()
            req = urllib.request.Request(
                f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={video_id}&uploadType=media",
                data=data, method="POST", headers={"Authorization": f"Bearer {tok}", "Content-Type": "image/jpeg"})
            urllib.request.urlopen(req, timeout=120).read()
            return True
        except Exception as e:
            last = e
            body = getattr(e, "read", lambda: b"")().decode(errors="ignore")[:300]
            print(f"thumbnail attempt {i + 1} failed: {e} {body}")
            if getattr(e, "code", None) == 403:      # not allowed (channel not phone-verified): retrying won't help
                break
            time.sleep(wait)
    print("thumbnail not set:", last)
    return False
