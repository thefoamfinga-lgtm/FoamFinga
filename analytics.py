"""Weekly: pull views and retention for every posted video into history/analytics.csv.
run.py reads this file and leans toward the story types that perform best."""
import csv, json, urllib.parse, urllib.request
from datetime import date
from pipeline import config as C, publish


def get(url, tok):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"Authorization": f"Bearer {tok}"}), timeout=60) as r:
        return json.load(r)


def main():
    posted = json.loads(C.HISTORY_FILE.read_text()) if C.HISTORY_FILE.exists() else []
    ids = [p["video_id"] for p in posted if p.get("video_id")]
    if not ids:
        print("no videos yet"); return
    tok = publish.access_token()
    rows = {}
    for i in range(0, len(ids), 50):
        batch = ids[i:i + 50]
        q = urllib.parse.urlencode({"part": "statistics,status", "id": ",".join(batch)})
        for v in get(f"https://www.googleapis.com/youtube/v3/videos?{q}", tok).get("items", []):
            st = v["statistics"]
            rows[v["id"]] = dict(video_id=v["id"], privacy=v["status"]["privacyStatus"], views=int(st.get("viewCount", 0)),
                                 likes=int(st.get("likeCount", 0)), comments=int(st.get("commentCount", 0)))
        q = urllib.parse.urlencode({"ids": "channel==MINE", "startDate": "2020-01-01", "endDate": date.today().isoformat(),
                                    "metrics": "averageViewDuration,averageViewPercentage,subscribersGained",
                                    "dimensions": "video", "filters": "video==" + ",".join(batch)})
        try:
            rep = get(f"https://youtubeanalytics.googleapis.com/v2/reports?{q}", tok)
            for r in rep.get("rows", []):
                if r[0] in rows:
                    rows[r[0]].update(avg_view_sec=r[1], avg_view_pct=r[2], subs_gained=r[3])
        except Exception as e:
            print("analytics report unavailable (new channels can take a few days):", e)
    by_id = {p["video_id"]: p for p in posted if p.get("video_id")}
    fields = ["video_id", "date", "lens", "player", "privacy", "views", "likes", "comments",
              "avg_view_sec", "avg_view_pct", "subs_gained", "title"]
    with open(C.ANALYTICS_FILE, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore"); w.writeheader()
        for vid, r in rows.items():
            p = by_id.get(vid, {})
            w.writerow({**r, "date": p.get("date"), "lens": p.get("lens"), "player": p.get("player"), "title": p.get("title")})
    print("wrote", C.ANALYTICS_FILE, len(rows), "videos")


if __name__ == "__main__":
    main()
