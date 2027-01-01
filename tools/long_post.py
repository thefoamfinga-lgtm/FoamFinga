"""Title, description, chapters and subtitles of a long video, and its upload.
    python tools/long_post.py check NAME                                   writes out/NAME.txt and out/NAME.srt, uploads nothing
    python tools/long_post.py upload NAME VIDEO.mp4 private|public|ISO     ISO = YouTube makes it public at that time
Words: floor/long/NAME.json (title, text, chapters by line number, sources, tags, thumb)."""
import json, sys, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def stamp(t, srt=False):
    return f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(t * 1000 % 1000):03d}" if srt else f"{int(t // 60)}:{int(t % 60):02d}"


def build(name):
    from yourlife import wide as W
    m = json.loads((ROOT / f"floor/long/{name}.json").read_text()); ep, B = W.load(name); _, tl, total = W.sound(name, B)
    ch = [(0.0, m["chapters"][0][1])] + [(tl[k][0], n) for k, n in m["chapters"][1:]]
    text = m["text"] + "\n\nCHAPTERS\n" + "\n".join(f"{stamp(t)} {n}" for t, n in ch) + "\n\nSOURCES\n" + "\n".join(m["sources"]) + "\n\n" + m["end"]
    cues = []                                                 # subtitles: at most about 80 letters at a time, cut at the ends of sentences
    for (s, e, words), b in zip(tl, B):
        src = b["line"].split(); cur = []
        for k, (w, a, z) in enumerate(words):
            cur.append((w, a, z)); n = sum(len(x[0]) + 1 for x in cur)
            if w.rstrip('"')[-1:] in ".!?:" or n > 74 or (n > 46 and w[-1:] == ","):
                cues.append(cur); cur = []
        if cur:
            cues.append(cur)
    srt = "\n".join(f"{i}\n{stamp(c[0][1], True)} --> {stamp(max(c[-1][2], c[0][1] + 0.7), True)}\n{' '.join(x[0] for x in c)}\n" for i, c in enumerate(cues, 1))
    assert len(m["title"]) <= 100 and len(text) < 5000 and "<" not in text
    return m, text, srt, total


def upload(name, mp4, when):
    from pipeline import publish as P
    m, text, srt, _ = build(name); st = {"privacyStatus": when if when in ("private", "public") else "private", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": False}
    if when not in ("private", "public"):
        st["publishAt"] = datetime.fromisoformat(when).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    tok = P.access_token(); v = P.send(Path(mp4), {"snippet": {"title": m["title"], "description": text, "categoryId": "27", "tags": m["tags"], "defaultLanguage": "en", "defaultAudioLanguage": "en"}, "status": st}, tok); vid = v["id"]; print("uploaded https://youtu.be/" + vid, v.get("status"))
    def post(url, data, kind):
        return urllib.request.urlopen(urllib.request.Request(url, data=data, method="POST", headers={"Authorization": f"Bearer {tok}", "Content-Type": kind}), timeout=120).read()
    try:
        post("https://www.googleapis.com/upload/youtube/v3/thumbnails/set?uploadType=media&videoId=" + vid, (ROOT / m["thumb"]).read_bytes(), "image/jpeg"); print("thumbnail set")
    except Exception as e:
        print("::warning::thumbnail failed", e, getattr(e, "read", lambda: b"")()[:300])
    try:
        b = "xxbutcherxx"; body = (f"--{b}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n" + json.dumps({"snippet": {"videoId": vid, "language": "en", "name": "English"}}) + f"\r\n--{b}\r\nContent-Type: application/octet-stream\r\n\r\n{srt}\r\n--{b}--\r\n").encode(); post("https://www.googleapis.com/upload/youtube/v3/captions?uploadType=multipart&part=snippet", body, f"multipart/related; boundary={b}"); print("subtitles set")
    except Exception as e:
        print("::warning::subtitles failed", e, getattr(e, "read", lambda: b"")()[:300])


if __name__ == "__main__":
    if sys.argv[1] == "check":
        m, text, srt, total = build(sys.argv[2]); (ROOT / "out").mkdir(exist_ok=True); (ROOT / f"out/{sys.argv[2]}.txt").write_text(m["title"] + "\n\n" + text); (ROOT / f"out/{sys.argv[2]}.srt").write_text(srt); print(m["title"], f"({len(m['title'])})\n\n{text}\n\n{len(text)} letters, {round(total)} s"); print(srt[:900])
    else:
        upload(*sys.argv[2:5])
