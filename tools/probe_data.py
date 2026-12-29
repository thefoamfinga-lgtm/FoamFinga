"""Print what free NBA / college football data is available (run on GitHub Actions; posts nothing)."""
import io, json, re, urllib.request
import pandas as pd

def get(url, raw=False):
    req = urllib.request.Request(url, headers={"User-Agent": "foamfinga", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read() if raw else json.load(r)

repo = "sportsdataverse/sportsdataverse-data"
rels, page = [], 1
while True:
    batch = get(f"https://api.github.com/repos/{repo}/releases?per_page=100&page={page}")
    if not batch: break
    rels += batch; page += 1
print("releases:", len(rels))
keep = [r for r in rels if re.match(r"^(espn_nba|espn_cfb|espn_mfb|nba_|cfb_|ncaa_mfb|mfb)", r["tag_name"])]
for r in sorted(keep, key=lambda r: r["tag_name"]):
    names = [a["name"] for a in r["assets"]]
    recent = sorted(n for n in names if ("2026" in n or "2027" in n) and n.endswith(".parquet"))
    upd = max([a["updated_at"] for a in r["assets"]] or ["-"])[:10]
    print(f"{r['tag_name']:45s} {len(names):4d} upd {upd} {recent[:4]}")

def peek(tag, name):
    url = f"https://github.com/{repo}/releases/download/{tag}/{name}"
    try:
        df = pd.read_parquet(io.BytesIO(get(url, raw=True)))
        print(f"\nOK {tag}/{name}: {len(df)} rows\n  cols: {list(df.columns)[:80]}")
        for c in ("game_date", "season", "week", "game_date_time"):
            if c in df.columns:
                print("   ", c, "min/max:", df[c].min(), df[c].max())
    except Exception as e:
        print("FAIL", tag, name, e)

for r in keep:
    t = r["tag_name"]
    if any(k in t for k in ("player_box", "pbp", "schedule", "team_box", "player_stats", "teams")):
        names = [a["name"] for a in r["assets"] if a["name"].endswith(".parquet")]
        pick = [n for n in names if "2027" in n] or [n for n in names if "2026" in n]
        if pick:
            peek(t, sorted(pick)[0])
