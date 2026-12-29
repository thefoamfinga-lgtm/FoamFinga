"""One loader per sport. Each returns the same bundle, so run.py can make a video for any of them:

    dict(sport, cands=[story...], known={last names}, team_cols={abbr: (c1, c2, c3)}, nick={abbr: nickname})

NFL comes from nflverse; NBA and college football come from sportsdataverse (ESPN data) release files.
History files are cached for a long time (finished seasons never change); the current season refreshes every few hours."""
import math, re
from datetime import date, datetime, timedelta, timezone
import numpy as np, pandas as pd
from . import config as C, data, stories as ST

SDV = "https://github.com/sportsdataverse/sportsdataverse-data/releases/download"
NFL_LENSES = ["deep", "short", "third", "redzone", "fourth_q", "rush", "targets"]
CFB_LENSES = ["dropbacks", "third", "redzone", "fourth_q", "rush", "targets"]
SUFFIX = {"jr", "jr.", "sr", "sr.", "ii", "iii", "iv", "v"}

ST.LENSES.setdefault("dropbacks", dict(
    nouns="dropbacks", unit="passer", per_week=15, count="dropbacks", qual="", qual_say="", short="PASSING GAME",
    phrase="THROWING IT", subject="QBs", what="dropbacks", noun="dropback", x_name="EPA per dropback",
    y_name="success rate", y_col="success", filt=lambda d: d.qb_dropback == 1))


def sd_file(tag, name, current=False):
    sub = "current" if current else "hist"
    return data.download(f"{SDV}/{tag}/{name}", C.CACHE / "sdv" / sub / name, 6 if current else 24 * 365)


def short_name(full):
    """'Jalen Milroe' -> 'J.Milroe'; 'Billy Edwards Jr.' -> 'B.Edwards' (nflverse style, which the stories expect)."""
    parts = [p for p in str(full).replace(",", "").split() if p]
    while len(parts) > 1 and parts[-1].lower() in SUFFIX:
        parts = parts[:-1]
    if len(parts) < 2:
        return str(full)
    return f"{parts[0][0]}.{parts[-1]}"


def _hex(c):
    c = str(c or "").strip().lstrip("#")
    return f"#{c}" if re.fullmatch(r"[0-9a-fA-F]{6}", c) else None


# ------------------------------------------------------------------ NFL
def load_nfl(season=None):
    season = season or C.current_season()
    cur, hist, games, teams = data.current_pbp(season), data.history_pbp(season), data.schedule(), data.teams()
    week = data.completed_week(cur, games, season)
    out = dict(sport="nfl", season=season, cands=[], known=set(), team_cols={}, nick={}, fresh=week >= 4)
    if week < 4:
        return out
    try:
        firsts = data.first_names()
    except Exception:
        firsts = {}
    out["cands"] = ST.find(cur, hist, season, week, teams, lambda tm: data.games_left(games, season, tm, week), firsts,
                           sport="nfl", lenses=NFL_LENSES)
    for col in ("passer_player_name", "rusher_player_name", "receiver_player_name"):
        for df in (cur, hist):
            out["known"] |= {str(n).split(".")[-1] for n in df[col].dropna().unique()}
    out["team_cols"] = {a: (r.team_color, r.team_color2, r.team_color3) for a, r in teams.iterrows()}
    out["nick"] = {a: str(r.team_nick) for a, r in teams.iterrows()}
    out["teams"] = teams
    return out


# ------------------------------------------------------------------ college football
def cfb_season(today=None):
    d = today or date.today()
    return d.year if d.month >= 8 else d.year - 1


def _cfb_frame(df, teams):
    """ESPN model play-by-play -> the nflverse-like columns stories.find() uses. Success = positive EPA."""
    abbr = teams.set_index("team_id").abbreviation
    typ = df["type.text"].fillna("")
    out = pd.DataFrame({
        "season": df.season, "week": df.week, "posteam": df.pos_team.map(abbr), "epa": df.epa,
        "success": (df.epa > 0).astype(float),
        "pass_attempt": df["pass"].astype(int), "sack": typ.str.contains("Sack").astype(int),
        "qb_dropback": df["pass"].astype(int), "down": df["start.down"], "yardline_100": df["start.yardsToEndzone"],
        "qtr": df.period, "rush_attempt": df.rush.astype(int), "qb_scramble": 0,
        "complete_pass": df.completion.astype(float), "air_yards": np.nan,
    })
    for u in ("passer", "rusher", "receiver"):
        out[f"{u}_player_id"] = df[f"{u}_player_id"].map(lambda v: None if pd.isna(v) else str(int(v)))
        out[f"{u}_player_name"] = df[f"{u}_player_name"].map(lambda v: None if pd.isna(v) else short_name(v))
    fbs = set(teams[teams.is_fbs.astype(bool)].abbreviation)
    return out[out.posteam.isin(fbs)], df


def load_cfb(season=None, first=2004):
    season = season or cfb_season()
    teams = pd.read_parquet(sd_file("espn_cfb_teams", f"cfb_teams_{season}.parquet", True))
    raw = pd.read_parquet(sd_file("espn_cfb_model_pbp", f"model_pbp_{season}.parquet", True))
    cur, raw = _cfb_frame(raw, teams)
    out = dict(sport="cfb", season=season, cands=[], known=set(), team_cols={}, nick={}, fresh=False)
    if cur.empty:
        return out
    # the latest week counts only once it has most of a normal week's plays (games still being added otherwise)
    per_week = cur.groupby("week").size()
    week = int(per_week.index.max())
    if per_week.loc[week] < 0.6 * per_week.median():
        week -= 1
    newest = pd.to_datetime(raw.scored_date, errors="coerce", utc=True).max() if "scored_date" in raw else None
    out["fresh"] = week >= 4 and (newest is None or pd.isna(newest) or newest > pd.Timestamp.now(tz="UTC") - pd.Timedelta(days=12))
    if week < 4:
        return out
    hist = []
    for y in range(first, season):
        try:
            hist.append(_cfb_frame(pd.read_parquet(sd_file("espn_cfb_model_pbp", f"model_pbp_{y}.parquet")), teams)[0])
        except Exception as e:
            print("cfb history", y, "unavailable:", e)
    hist = pd.concat(hist, ignore_index=True)
    firsts = {}
    for u in ("passer", "rusher", "receiver"):
        m = raw[[f"{u}_player_id", f"{u}_player_name"]].dropna()
        firsts.update({str(int(i)): str(n).split()[0] for i, n in zip(m[f"{u}_player_id"], m[f"{u}_player_name"])})
    try:
        sched = pd.read_parquet(sd_file("espn_cfb_schedules", f"cfb_schedule_{season}.parquet", True))
    except Exception:
        sched = None
    abbr2id = teams.set_index("abbreviation").team_id.to_dict()

    def games_left(team):
        """Regular-season games left. The schedule file only lists games once they're played, so this is
        12 (an FBS regular season) minus games played, or the listed unplayed games if the file has any."""
        if sched is None or team not in abbr2id or "status" not in sched:
            return 0
        tid = str(abbr2id[team])
        mine = sched[((sched.home_id.astype(str) == tid) | (sched.away_id.astype(str) == tid)) & (sched.season_type == 2)]
        listed = int((mine.status.astype(str) != "STATUS_FINAL").sum())
        played = int((mine.status.astype(str) == "STATUS_FINAL").sum())
        return listed or max(0, 12 - played)

    out["cands"] = ST.find(cur, hist, season, week, teams, games_left, firsts, sport="cfb", lenses=CFB_LENSES)
    for col in ("passer_player_name", "rusher_player_name", "receiver_player_name"):
        for df in (cur, hist):
            out["known"] |= {str(n).split(".")[-1] for n in df[col].dropna().unique()}
    for _, r in teams.iterrows():
        out["team_cols"][r.abbreviation] = (_hex(r.color) or "#6b7280", _hex(r.alternate_color) or "#9ca3af", None)
        out["nick"][r.abbreviation] = str(r.school)
    return out


# ------------------------------------------------------------------ NBA
NBA_LENSES = {
    "scoring": dict(subject="scorers", unit="scorer", what="games, 10+ shots a game", qual="taking 10+ shots a game",
                    qual_say="taking ten-plus shots a game", short="SCORING", phrase="SCORING",
                    x_name="points per game", x_short="PPG", x_say="points per game", x_per="points per game",
                    x_axis="more points per game", y_name="true shooting", y_kind="pct"),
    "threes": dict(subject="shooters", unit="shooter", what="games, 4+ threes a game", qual="taking 4+ threes a game",
                   qual_say="taking four-plus threes a game", short="THREE-POINT GAME", phrase="FROM DEEP",
                   x_name="threes per game", x_short="3PM", x_say="made threes per game", x_per="made threes per game",
                   x_axis="more made threes per game", y_name="three-point percentage", y_kind="pct",
                   y_stat="from three"),
    "playmaking": dict(subject="playmakers", unit="passer_nba", what="games, 4+ assists a game", qual="averaging 4+ assists",
                       qual_say="averaging four-plus assists", short="PLAYMAKING", phrase="AS A PASSER",
                       x_name="assists per game", x_short="APG", x_say="assists per game", x_per="assists per game",
                       x_axis="more assists per game", y_name="assist-to-turnover ratio", y_kind="num"),
    "efficiency": dict(subject="scorers", unit="scorer", what="games, 15+ points a game", qual="scoring 15+ a game",
                       qual_say="scoring fifteen-plus a game", short="EFFICIENCY", phrase="ON EFFICIENCY",
                       x_name="true shooting", x_short="TS%", x_say="true shooting", x_per="true shooting",
                       x_axis="more efficient scoring", y_name="points per game", y_kind="num", x_kind="pct"),
    "stocks": dict(subject="defenders", unit="defender", what="games, 2+ steals plus blocks a game", qual="averaging 2+ steals + blocks",
                   qual_say="averaging two-plus steals and blocks", short="DEFENSE", phrase="ON DEFENSE",
                   x_name="steals plus blocks per game", x_short="STK", x_say="steals plus blocks per game",
                   x_per="steals + blocks", x_axis="more steals and blocks", y_name="blocks per game", y_kind="num"),
    "freethrows": dict(subject="players", unit="scorer", what="games, 5+ free throws a game", qual="taking 5+ free throws a game",
                       qual_say="taking five-plus free throws a game", short="FREE-THROW GAME", phrase="AT THE LINE",
                       x_name="free throw attempts per game", x_short="FTA", x_say="free throw attempts per game",
                       x_per="free throw tries", x_axis="more trips to the line", y_name="free throw percentage", y_kind="pct",
                       y_stat="at the line"),
    "boards": dict(subject="rebounders", unit="rebounder", what="games, 8+ rebounds a game", qual="grabbing 8+ boards a game",
                   qual_say="grabbing eight-plus boards a game", short="REBOUNDING", phrase="ON THE GLASS",
                   x_name="rebounds per game", x_short="RPG", x_say="rebounds per game", x_per="rebounds per game",
                   x_axis="more rebounds per game", y_name="offensive rebounds per game", y_kind="num"),
    "allaround": dict(subject="players", unit="allaround", what="games, 25+ points + rebounds + assists a game",
                      qual="with 25+ combined pts/reb/ast", qual_say="with twenty-five-plus combined points, rebounds and assists",
                      short="ALL-AROUND GAME", phrase="DOING IT ALL", x_name="points, rebounds and assists per game",
                      x_short="PRA", x_say="points, rebounds and assists per game", x_per="pts + reb + ast",
                      x_axis="more total production", y_name="assists per game", y_kind="num"),
    "shooting": dict(subject="scorers", unit="scorer", what="games, 12+ shots a game", qual="taking 12+ shots a game",
                     qual_say="taking twelve-plus shots a game", short="SHOOTING", phrase="SHOOTING THE BALL",
                     x_name="field goal percentage", x_short="FG%", x_say="from the field", x_per="from the field",
                     x_axis="more accurate shooting", y_name="points per game", y_kind="num", x_kind="pct"),
    "rim": dict(subject="rim protectors", unit="defender", what="games, 1+ blocks a game", qual="averaging 1+ blocks",
                qual_say="averaging one-plus blocks", short="RIM PROTECTION", phrase="AT THE RIM",
                x_name="blocks per game", x_short="BPG", x_say="blocks per game", x_per="blocks per game",
                x_axis="more blocked shots", y_name="rebounds per game", y_kind="num"),
}


def nba_season(today=None):
    d = today or date.today()
    return d.year + 1 if d.month >= 8 else d.year


def _nba_box(df):
    df = df[(df.season_type == 2) & (~df.did_not_play.fillna(False).astype(bool)) & (df.minutes.fillna(0) > 0)].copy()
    df["game_date"] = pd.to_datetime(df.game_date)
    return df


def _nba_agg(df, days):
    """Per player, regular-season games within `days` days of that season's opening night."""
    start = df.groupby("season").game_date.transform("min")
    d = df[df.game_date <= start + pd.Timedelta(days=days)]
    g = d.groupby(["season", "athlete_id"]).agg(
        name=("athlete_display_name", "last"), team=("team_abbreviation", "last"), gp=("game_id", "nunique"),
        pts=("points", "sum"), fga=("field_goals_attempted", "sum"), fta=("free_throws_attempted", "sum"),
        fg3m=("three_point_field_goals_made", "sum"), fg3a=("three_point_field_goals_attempted", "sum"),
        ast=("assists", "sum"), tov=("turnovers", "sum"), ftm=("free_throws_made", "sum"),
        reb=("rebounds", "sum"), oreb=("offensive_rebounds", "sum"), stl=("steals", "sum"),
        blk=("blocks", "sum"), fgm=("field_goals_made", "sum")).reset_index()
    team_gp = d.groupby(["season", "team_abbreviation"]).game_id.nunique().groupby("season").median()
    g["team_gp"] = g.season.map(team_gp)
    g["pid"] = g.athlete_id.astype(str)
    g["name"] = g.name.map(short_name)
    return g


def _nba_lens(g, lens):
    g = g[g.gp >= np.ceil(0.6 * g.team_gp)].copy()
    if lens == "scoring":
        g = g[g.fga / g.gp >= 10]
        g["x"], g["y"] = g.pts / g.gp, g.pts / (2 * (g.fga + 0.44 * g.fta))
    elif lens == "threes":
        g = g[g.fg3a / g.gp >= 4]
        g["x"], g["y"] = g.fg3m / g.gp, g.fg3m / g.fg3a
    elif lens == "efficiency":
        g = g[g.pts / g.gp >= 15]
        g["x"], g["y"] = g.pts / (2 * (g.fga + 0.44 * g.fta)), g.pts / g.gp
    elif lens == "stocks":
        g = g[(g.stl + g.blk) / g.gp >= 2]
        g["x"], g["y"] = (g.stl + g.blk) / g.gp, g.blk / g.gp
    elif lens == "freethrows":
        g = g[g.fta / g.gp >= 5]
        g["x"], g["y"] = g.fta / g.gp, g.ftm / g.fta
    elif lens == "boards":
        g = g[g.reb / g.gp >= 8]
        g["x"], g["y"] = g.reb / g.gp, g.oreb / g.gp
    elif lens == "allaround":
        g = g[(g.pts + g.reb + g.ast) / g.gp >= 25]
        g["x"], g["y"] = (g.pts + g.reb + g.ast) / g.gp, g.ast / g.gp
    elif lens == "shooting":
        g = g[g.fga / g.gp >= 12]
        g["x"], g["y"] = g.fgm / g.fga, g.pts / g.gp
    elif lens == "rim":
        g = g[g.blk / g.gp >= 1]
        g["x"], g["y"] = g.blk / g.gp, g.reb / g.gp
    else:
        g = g[(g.ast / g.gp >= 4) & (g.tov > 0)]
        g["x"], g["y"] = g.ast / g.gp, g.ast / g.tov
    g["att"] = g.gp
    return g[["season", "pid", "name", "team", "att", "x", "y"]]


def load_nba(season=None, first=2002):
    season = season or nba_season()
    raw = pd.read_parquet(sd_file("espn_nba_player_boxscores", f"player_box_{season}.parquet", True))
    cur = _nba_box(raw)
    out = dict(sport="nba", season=season, cands=[], known=set(), team_cols={}, nick={}, fresh=False)
    if cur.empty:
        return out
    opener, last = cur.game_date.min(), cur.game_date.max()
    days = int((last - opener).days)
    out["fresh"] = days >= 14 and last > pd.Timestamp.now() - pd.Timedelta(days=10)
    if days < 14:
        return out
    hist = []
    for y in range(first, season):
        try:
            hist.append(_nba_box(pd.read_parquet(sd_file("espn_nba_player_boxscores", f"player_box_{y}.parquet"))))
        except Exception as e:
            print("nba history", y, "unavailable:", e)
    hist = pd.concat(hist, ignore_index=True)
    gc, gh = _nba_agg(cur, days), _nba_agg(hist, days)
    team_gp = cur.groupby("team_abbreviation").game_id.nunique()
    firsts = {str(i): str(n).split()[0] for i, n in zip(cur.athlete_id, cur.athlete_display_name)}
    when = f"{last:%b} {last.day}"
    period = dict(period_cap=f"through {when}", through=f"through the first {days} days of the season",
                  hist_cap=f"through its first {days} days", hist_say=f"through its first {_words(days)} days",
                  week_based=False)
    games = int(round(team_gp.median()))
    for lens, L in NBA_LENSES.items():
        c, h = _nba_lens(gc, lens), _nba_lens(gh, lens)
        if len(c) < 12:
            continue
        mn = int(np.ceil(0.6 * games))
        fields = {**ST.SPORT["nba"], **period, **L,
                  "id": f"nba-{season}-d{days}-{lens}-{{pid}}", "lens": lens, "season": int(season), "week": games,
                  "season_label": ST.season_label("nba", int(season)), "noun": "game", "count": "games",
                  "nouns": {"scoring": "scoring", "threes": "threes", "playmaking": "playmaking", "efficiency": "efficiency",
                            "stocks": "defense", "freethrows": "free throws", "boards": "the boards",
                            "allaround": "all-around production", "shooting": "shooting", "rim": "rim protection"}[lens],
                  "min_att": mn, "first_season": first, "extra_numbers": [days, games]}
        st = ST.story_from(c, h, season, fields, firsts, lambda tm: int(max(0, 82 - team_gp.get(tm, games))))
        if st:
            out["cands"].append(st)
    out["cands"].sort(key=lambda s: -s["score"])
    out["known"] = {str(n).split(".")[-1] for n in pd.concat([gc.name, gh.name]).unique()}
    for _, r in cur.drop_duplicates("team_abbreviation").iterrows():
        out["team_cols"][r.team_abbreviation] = (_hex(r.team_color) or "#6b7280", _hex(r.team_alternate_color) or "#9ca3af", None)
        out["nick"][r.team_abbreviation] = str(r.team_name)
    return out


def _words(n):
    from .writer import _w
    return _w(n)


LOADERS = {"nfl": load_nfl, "cfb": load_cfb, "nba": load_nba}
