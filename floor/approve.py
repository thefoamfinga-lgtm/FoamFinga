"""Move looked-at episodes from the branch `review` into the queue: videos to `floor-queue` (posted ones are dropped there), captions to floor/queue.json.
Runs in approve.yml. The caption is "caption" in yourlife/episodes/scripts/NAME.json."""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def git(*a, cwd=ROOT):
    return subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True, text=True).stdout


def branch(name, d):
    subprocess.run(f"git fetch -q --depth 1 origin {name} && git archive FETCH_HEAD | tar -x -C {d}", shell=True, cwd=ROOT, check=True)
    return Path(d)


def push(d, name):
    git("init", "-q", cwd=d); git("config", "user.name", "episodes", cwd=d); git("config", "user.email", "actions@users.noreply.github.com", cwd=d)
    git("add", "-A", cwd=d); git("commit", "-qm", "Finished episodes" if name == "floor-queue" else "To look at", "--allow-empty", cwd=d)
    head = subprocess.run(["git", "config", "--get-regexp", r"^http\..*extraheader$"], cwd=ROOT, capture_output=True, text=True).stdout.strip().split(" ", 1)
    git(*(["-c", f"{head[0]}={head[1]}"] if len(head) == 2 else []), "push", "-q", "-f", git("remote", "get-url", "origin").strip(), f"HEAD:refs/heads/{name}", cwd=d)


def main(eps):
    git("config", "user.name", "episodes"); git("config", "user.email", "actions@users.noreply.github.com")
    git("pull", "-q", "--rebase", "origin", "main")
    r, q = branch("review", tempfile.mkdtemp()), branch("floor-queue", tempfile.mkdtemp())
    queue, done = json.loads((ROOT / "floor/queue.json").read_text()), json.loads((ROOT / "history/floor.json").read_text())
    out = {d["id"] for d in done}
    for e in eps:
        if e in out:
            sys.exit(f"{e} has already been posted")
        S = json.loads((ROOT / f"yourlife/episodes/scripts/{e}.json").read_text())
        shutil.move(r / f"{e}.mp4", q / f"{e}.mp4")
        for x in r.glob(f"{e}.*"):
            x.unlink()
        queue = [x for x in queue if x["id"] != e] + [dict(id=e, file=f"{e}.mp4", thumb_ms=3600, caption=S["caption"])]
    keep = {x["file"] for x in queue if x["id"] not in out}
    for x in q.glob("*.mp4"):
        if x.name not in keep and x.stem not in {d["id"] for d in done if not d.get("youtube")}:      # YouTube may still need it
            x.unlink()
    push(q, "floor-queue"); push(r, "review")
    (ROOT / "floor/queue.json").write_text(json.dumps(queue, indent=2, ensure_ascii=False))
    git("add", "floor/queue.json"); git("commit", "-qm", "Queue: " + " ".join(eps), "--allow-empty");      # a new version of a waiting video changes nothing here
     git("pull", "-q", "--rebase", "origin", "main"); git("push", "-q", "origin", "HEAD:main")
    print("waiting:", [x["id"] for x in queue if x["id"] not in out])


if __name__ == "__main__":
    main(sys.argv[1:])
