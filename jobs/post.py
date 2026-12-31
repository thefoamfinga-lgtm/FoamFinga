"""Put finished cartoons on TikTok through Buffer, only when somebody starts it by hand (joke_post.yml). Never the same video twice.
python jobs/post.py look            what Buffer says about the posts so far
python jobs/post.py now ID [ID]     post these right away
The mp4s wait in the branch `joke-queue`; account and captions are in jobs/queue.json; what went out is in history/jokes.json."""
import json, subprocess, sys, tempfile, time
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from pipeline import tiktok as T
HIST = ROOT / "history" / "jokes.json"


def main():
    J = json.loads((ROOT / "jobs/queue.json").read_text()); done = json.loads(HIST.read_text()) if HIST.exists() else []; what, ids = sys.argv[1], sys.argv[2:]
    _, ch, _ = T.tiktok_channel(J["account"]); print("account:", ch["name"], "| paused:", ch["isQueuePaused"])
    if what == "now":
        vids = [next(v for v in J["videos"] if v["id"] == i) for i in ids]; d = Path(tempfile.mkdtemp()); subprocess.run(["git", "fetch", "-q", "--depth", "1", "origin", "joke-queue"], cwd=ROOT, check=True); new = []
        for v in vids:
            if any(x["id"] == v["id"] for x in done):
                print(v["id"], "has already been posted: left alone"); continue
            f = d / v["file"]; f.write_bytes(subprocess.run(["git", "show", f"FETCH_HEAD:{v['file']}"], cwd=ROOT, check=True, capture_output=True).stdout)
            new.append((v, T.host(f, f"{datetime.now(timezone.utc):%Y%m%d-%H%M}-{v['id']}.mp4", prune=False)))
        for v, url in new:                                      # both are ready first, so they go out together
            p = T.create_post(ch["id"], url, v["caption"], v["thumb_ms"], False); done.append(dict(id=v["id"], due=p["dueAt"], post=p["id"], account=J["account"])); HIST.write_text(json.dumps(done, indent=1)); print("scheduled", v["id"], p["dueAt"])
        end = time.time() + 14 * 60
        while new and time.time() < end and any(T.status(x["post"]) not in ("sent", "error") for x in done):
            time.sleep(30)
    for x in done:
        r = T.gql("query($i: PostInput!) { post(input: $i) { status sentAt externalLink error { message } } }", {"i": {"id": x["post"]}})["post"]; print(x["id"], r)


main()
