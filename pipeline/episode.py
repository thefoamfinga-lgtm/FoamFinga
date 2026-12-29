"""Facts for the weekly long-form episode ("Week N by the Numbers"). Every number the narration may use
comes from here; the checker in episode_writer rejects anything else."""
import pandas as pd
from . import stories as ST


NAMES = {}   # gsis_id -> (display, last); filled by build()


def _name(first_names, pid, short):
    if pid in NAMES and isinstance(NAMES[pid][0], str):
        return NAMES[pid][0], str(NAMES[pid][1])
    last = str(short).split(".")[-1].strip()
    first = (first_names or {}).get(pid)
    return (f"{first} {last}" if first else last), last


def foam_finga_of_week(fw, week):
    w = fw[(fw.week == week) & fw.total_fantasy_points.notna()].sort_values("total_fantasy_points", ascending=False)
    if w.empty:
        return None
    top = w.head(5)
    rows = [dict(name=r.full_name, last=str(r.full_name).split()[-1], team=r.posteam, pos=r.position,
                 pts=round(float(r.total_fantasy_points), 1), exp=round(float(r.total_fantasy_points_exp), 1))
            for r in top.itertuples()]
    rows[0]["beat_by"] = round(rows[0]["pts"] - rows[0]["exp"], 1)
    return dict(kind="open", winner=rows[0], top5=rows)


def headlines(games, season, week):
    g = games[(games.season == season) & (games.week == week) & (games.game_type == "REG") & games.home_score.notna()].copy()
    if g.empty:
        return None
    g["margin"] = g.home_score - g.away_score
    g["total"] = g.home_score + g.away_score
    items = []
    def game(r):
        win_home = r.margin > 0
        fav = r.home_team if r.spread_line > 0 else r.away_team
        return dict(fav=fav, fav_by=float(abs(r.spread_line)), total_line=float(r.total_line), total=int(r.total),winner=r.home_team if win_home else r.away_team, loser=r.away_team if win_home else r.home_team,
                    w_score=int(max(r.home_score, r.away_score)), l_score=int(min(r.home_score, r.away_score)),
                    home=r.home_team, away=r.away_team, home_score=int(r.home_score), away_score=int(r.away_score))
    # upset: the underdog (by the closing spread) won outright; spread_line > 0 means the home team was favored
    g["dog_won"] = ((g.spread_line > 0) & (g.margin < 0)) | ((g.spread_line < 0) & (g.margin > 0))
    ups = g[g.dog_won].assign(sz=lambda x: x.spread_line.abs()).sort_values("sz", ascending=False)
    if len(ups):
        r = ups.iloc[0]
        items.append(dict(tag="BIGGEST UPSET", line=f"{abs(r.spread_line):g}-point underdogs", spread=float(abs(r.spread_line)), **game(r)))
    used = {items[0]["home"]} if items else set()
    bl = g[~g.home_team.isin(used)].assign(m=lambda x: x.margin.abs()).sort_values("m", ascending=False)
    if len(bl):
        r = bl.iloc[0]
        items.append(dict(tag="BLOWOUT", line=f"won by {int(abs(r.margin))}", margin=int(abs(r.margin)), **game(r)))
        used.add(r.home_team)
    sh = g[~g.home_team.isin(used)].assign(over=lambda x: x.total - x.total_line).sort_values("total", ascending=False)
    if len(sh):
        r = sh.iloc[0]
        items.append(dict(tag="SHOOTOUT", line=f"{int(r.total)} total points (line was {r.total_line:g})",
                          over_by=float(r.total - r.total_line), **game(r)))
        used.add(r.home_team)
    cl = g[~g.home_team.isin(used)].assign(m=lambda x: x.margin.abs()).sort_values(["m", "total"], ascending=[True, False])
    if len(cl):
        r = cl.iloc[0]
        items.append(dict(tag="NAIL-BITER", line=f"decided by {int(abs(r.margin))}", margin=int(abs(r.margin)), **game(r)))
    close_games = int((g.margin.abs() <= 3).sum())
    return dict(kind="headlines", items=items[:4], close_games=close_games, n_games=int(len(g)))


def standouts(cur, week, first_names):
    w = cur[(cur.week == week) & cur.epa.notna()]
    out = []
    qb = w[(w.pass_attempt == 1) | (w.sack == 1)].groupby("passer_player_id").agg(
        short=("passer_player_name", "last"), team=("posteam", "last"), plays=("epa", "size"), epa=("epa", "sum"),
        yds=("yards_gained", "sum")).query("plays >= 15").sort_values("epa", ascending=False).head(5)
    rb = w[(w.rush_attempt == 1) & (w.qb_scramble == 0)].groupby("rusher_player_id").agg(
        short=("rusher_player_name", "last"), team=("posteam", "last"), plays=("epa", "size"), epa=("epa", "sum"),
        yds=("yards_gained", "sum")).query("plays >= 8").sort_values("epa", ascending=False).head(5)
    rec = w[(w.pass_attempt == 1) & (w.sack == 0) & w.receiver_player_id.notna()].copy()
    rec["ryds"] = rec.yards_gained.where(rec.complete_pass == 1, 0)
    wr = rec.groupby("receiver_player_id").agg(short=("receiver_player_name", "last"), team=("posteam", "last"),
                                               plays=("epa", "size"), epa=("epa", "sum"), yds=("ryds", "sum")
                                               ).query("plays >= 4").sort_values("yds", ascending=False).head(5)
    for label, df, metric, unit in (("QUARTERBACKS", qb, "epa", "EPA"), ("RUNNING BACKS", rb, "epa", "EPA"),
                                    ("PASS CATCHERS", wr, "yds", "yards")):
        rows = []
        for pid, r in df.iterrows():
            full, last = _name(first_names, pid, r.short)
            rows.append(dict(name=full, last=last, team=r.team, plays=int(r.plays), epa=round(float(r.epa), 1),
                             yds=int(r.yds), value=round(float(r[metric]), 1)))
        out.append(dict(label=label, metric=metric, unit=unit, rows=rows))
    return dict(kind="standouts", groups=out)


def trends(cur, week, first_names):
    if week < 8:
        return None
    d = cur[(cur.qb_dropback == 1) & cur.epa.notna() & cur.passer_player_id.notna()]
    cut = week - 3
    early = d[d.week < cut].groupby("passer_player_id").agg(short=("passer_player_name", "last"), team=("posteam", "last"),
                                                            n=("epa", "size"), epa=("epa", "mean"))
    late = d[d.week >= cut].groupby("passer_player_id").agg(n=("epa", "size"), epa=("epa", "mean"))
    j = early.join(late, lsuffix="_early", rsuffix="_late", how="inner")
    j = j[(j.n_early >= 100) & (j.n_late >= 80)]
    j["delta"] = j.epa_late - j.epa_early
    def rows(df):
        out = []
        for pid, r in df.iterrows():
            full, last = _name(first_names, pid, r.short)
            out.append(dict(name=full, last=last, team=r.team, before=round(float(r.epa_early), 2),
                            after=round(float(r.epa_late), 2), delta=round(float(r.delta), 2)))
        return out
    return dict(kind="trends", split_week=int(cut), week=int(week),
                risers=rows(j.sort_values("delta", ascending=False).head(4)),
                fallers=rows(j.sort_values("delta").head(4)))


def fantasy(fw, week):
    if fw is None or fw.empty:
        return None
    last4 = fw[(fw.week > week - 4) & (fw.week <= week) & fw.position.isin(["RB", "WR", "TE"])]
    g = last4.groupby(["player_id", "full_name", "position"]).agg(team=("posteam", "last"), games=("week", "nunique"),
                                                                    pts=("total_fantasy_points", "sum"),
                                                                    exp=("total_fantasy_points_exp", "sum")).reset_index()
    g = g[g.games >= 3]
    g["ppg"], g["xppg"] = g.pts / g.games, g.exp / g.games
    g["diff"] = g.ppg - g.xppg
    def rows(df):
        return [dict(name=r.full_name, last=str(r.full_name).split()[-1], team=r.team, pos=r.position,
                     ppg=round(float(r.ppg), 1), xppg=round(float(r.xppg), 1), diff=round(float(r.diff), 1))
                for r in df.itertuples()]
    buy = g[g.xppg >= 12].sort_values("diff").head(4)
    sell = g[g.ppg >= 12].sort_values("diff", ascending=False).head(4)
    if buy.empty or sell.empty:
        return None
    return dict(kind="fantasy", weeks=4, first_week=int(max(1, week - 3)), week=int(week), buy=rows(buy), sell=rows(sell))


def matchups(games, season, week):
    nxt = games[(games.season == season) & (games.week == week + 1) & (games.game_type == "REG")
                & games.spread_line.notna() & games.total_line.notna()]
    if nxt.empty:
        return None
    rows = []
    for r in nxt.itertuples():
        rows.append(dict(team=r.home_team, opp=r.away_team, implied=round(r.total_line / 2 + r.spread_line / 2, 1), home=True))
        rows.append(dict(team=r.away_team, opp=r.home_team, implied=round(r.total_line / 2 - r.spread_line / 2, 1), home=False))
    rows.sort(key=lambda x: -x["implied"])
    return dict(kind="matchups", next_week=int(week + 1), best=rows[:5], worst=rows[-4:][::-1])


def build(season, week, cur, hist, games, teams, first_names, fw, story_cands, player_names=None):
    NAMES.clear(); NAMES.update(player_names or {})
    segs = []
    o = foam_finga_of_week(fw, week) if fw is not None else None
    if o:
        segs.append(o)
    h = headlines(games, season, week)
    if h and h["items"]:
        segs.append(h)
    for s in story_cands[:3]:
        segs.append(dict(kind="story", story=s))
    segs.append(standouts(cur, week, first_names))
    t = trends(cur, week, first_names)
    if t and t["risers"] and t["fallers"]:
        segs.append(t)
    f = fantasy(fw, week)
    if f:
        segs.append(f)
    m = matchups(games, season, week)
    if m:
        segs.append(m)
    segs.append(dict(kind="outro"))
    return dict(season=int(season), week=int(week), first_season=int(hist.season.min()),
                id=f"{season}-w{week}-episode", segments=segs)


CHAPTERS = {"open": "Foam Finga of the Week", "headlines": "Headlines", "story": None, "standouts": "What we learned",
            "trends": "Trends: rising and falling", "fantasy": "Fantasy: buy low, sell high",
            "matchups": "Next week's matchups", "outro": "Final whistle"}


def chapter_title(seg):
    if seg["kind"] == "story":
        s = seg["story"]
        return f"{s['leader']['name']} on {s['nouns']}"
    return CHAPTERS[seg["kind"]]
