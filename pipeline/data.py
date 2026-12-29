"""Download and cache nflverse data. Historical seasons are cut down to the columns the
story finder uses, so the cache stays small (about 60 MB for 1999 onward)."""
import time, urllib.request, shutil
import pandas as pd
from . import config as C

COLS = ["season", "week", "season_type", "qtr", "down", "yardline_100", "posteam", "defteam",
        "passer_player_id", "passer_player_name", "rusher_player_id", "rusher_player_name",
        "receiver_player_id", "receiver_player_name", "air_yards", "epa", "success",
        "pass_attempt", "sack", "qb_dropback", "rush_attempt", "qb_scramble", "complete_pass", "game_date",
        "yards_gained", "game_id"]


def download(url, dest, max_age_hours=None, tries=4):
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        if max_age_hours is None or (time.time() - dest.stat().st_mtime) < max_age_hours * 3600:
            return dest
    for i in range(tries):
        try:
            tmp = dest.with_suffix(dest.suffix + ".part")
            with urllib.request.urlopen(url, timeout=120) as r, open(tmp, "wb") as f:
                shutil.copyfileobj(r, f)
            tmp.replace(dest)
            return dest
        except Exception as e:  # network blips on CI runners happen; retry with backoff
            if i == tries - 1:
                raise RuntimeError(f"download failed: {url}: {e}")
            time.sleep(5 * (i + 1))


def _compact(year, max_age_hours=None):
    """Compact parquet for one season (only the columns we use)."""
    # finished seasons live in .cache/hist (cached between runs); the current one in .cache/current (always fresh)
    out = C.CACHE / ("hist" if max_age_hours is None else "current") / f"pbp_{year}.parquet"
    if out.exists() and (max_age_hours is None or time.time() - out.stat().st_mtime < max_age_hours * 3600):
        return pd.read_parquet(out)
    raw = download(f"{C.NFLVERSE}pbp/play_by_play_{year}.parquet",
                   C.CACHE / "raw" / f"play_by_play_{year}.parquet", max_age_hours)
    import pyarrow.parquet as pq
    have = set(pq.ParquetFile(raw).schema.names)
    df = pd.read_parquet(raw, columns=[c for c in COLS if c in have])
    df = df[df.season_type == "REG"]
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out, index=False)
    if max_age_hours is None:
        raw.unlink(missing_ok=True)          # historical raw files aren't needed again
    return df


def current_pbp(season):
    return _compact(season, max_age_hours=6)


def history_pbp(season, first=C.FIRST_SEASON):
    return pd.concat([_compact(y) for y in range(first, season)], ignore_index=True)


def teams():
    p = download(f"{C.NFLVERSE}teams/teams_colors_logos.csv", C.CACHE / "teams.csv", 24 * 30)
    return pd.read_csv(p).set_index("team_abbr")


def schedule():
    p = download(f"{C.NFLVERSE}schedules/games.csv", C.CACHE / "games.csv", 6)
    return pd.read_csv(p)


def completed_week(pbp, games, season):
    """Latest regular-season week whose games are all final."""
    g = games[(games.season == season) & (games.game_type == "REG")]
    done = g.groupby("week").apply(lambda x: x.home_score.notna().all(), include_groups=False)
    weeks = [w for w, ok in done.items() if ok and w <= pbp.week.max()]
    return int(max(weeks)) if weeks else 0


def games_left(games, season, team, week):
    g = games[(games.season == season) & (games.game_type == "REG") & (games.week > week)]
    return int(((g.home_team == team) | (g.away_team == team)).sum())


def player_names():
    """gsis_id -> (display name, last name), e.g. ("Amon-Ra St. Brown", "St. Brown")."""
    p = download(f"{C.NFLVERSE}players/players.csv", C.CACHE / "players.csv", 24 * 7)
    df = pd.read_csv(p, usecols=["gsis_id", "display_name", "last_name"], low_memory=False).dropna(subset=["gsis_id"])
    return {g: (dn, ln) for g, dn, ln in zip(df.gsis_id, df.display_name, df.last_name)}


def first_names():
    """gsis_id -> the first name people actually use (Joe, not Joseph; Tua, not Tuanigamanuolepola)."""
    p = download(f"{C.NFLVERSE}players/players.csv", C.CACHE / "players.csv", 24 * 7)
    df = pd.read_csv(p, usecols=["gsis_id", "football_name", "first_name"], low_memory=False).dropna(subset=["gsis_id"])
    df["use"] = df.football_name.fillna(df.first_name)
    return dict(zip(df.gsis_id, df.use))


def fantasy_weekly(season):
    """Weekly actual vs expected fantasy points (PPR) from ffverse/ffopportunity."""
    p = download(f"https://github.com/ffverse/ffopportunity/releases/download/latest-data/ep_weekly_{season}.parquet",
                 C.CACHE / "current" / f"ep_weekly_{season}.parquet", 12)
    return pd.read_parquet(p)
