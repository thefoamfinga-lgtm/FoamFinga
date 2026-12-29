"""Find story candidates in the data. Every number a video may say comes from here,
so the fact checker can reject anything the script writer made up."""
import re
import numpy as np, pandas as pd

def _qb(d):
    return (d.pass_attempt == 1) & (d.sack == 0)

LENSES = {
    "deep": dict(nouns="deep throws", unit="passer", per_week=5, count="throws", qual="of 10+ air yards", qual_say="of ten-plus air yards", short="DEEP BALL", phrase="ON DEEP BALLS", subject="QBs", what="throws of 10+ air yards",
                 noun="deep throw", x_name="EPA per throw", y_name="success rate", y_col="success",
                 filt=lambda d: _qb(d) & (d.air_yards >= 10)),
    "short": dict(nouns="short throws", unit="passer", per_week=12, count="throws", qual="under 10 air yards", qual_say="under ten air yards", short="SHORT GAME", phrase="ON SHORT THROWS", subject="QBs", what="throws under 10 air yards",
                  noun="short throw", x_name="EPA per throw", y_name="success rate", y_col="success",
                  filt=lambda d: _qb(d) & (d.air_yards < 10)),
    "third": dict(nouns="third-down dropbacks", unit="passer", per_week=3, count="dropbacks", qual="on 3rd down", qual_say="on third down", short="THIRD-DOWN GAME", phrase="ON THIRD DOWN", subject="QBs", what="3rd-down dropbacks",
                  noun="third-down dropback", x_name="EPA per dropback", y_name="success rate", y_col="success",
                  filt=lambda d: (d.qb_dropback == 1) & (d.down == 3)),
    "redzone": dict(nouns="red-zone dropbacks", unit="passer", per_week=3, count="dropbacks", qual="in the red zone", qual_say="in the red zone", short="RED-ZONE GAME", phrase="IN THE RED ZONE", subject="QBs", what="red-zone dropbacks",
                    noun="red-zone dropback", x_name="EPA per dropback", y_name="success rate", y_col="success",
                    filt=lambda d: (d.qb_dropback == 1) & (d.yardline_100 <= 20)),
    "fourth_q": dict(nouns="fourth-quarter dropbacks", unit="passer", per_week=3, count="dropbacks", qual="in the 4th quarter", qual_say="in the fourth quarter", short="CRUNCH-TIME GAME", phrase="IN CRUNCH TIME", subject="QBs", what="4th-quarter dropbacks",
                     noun="fourth-quarter dropback", x_name="EPA per dropback", y_name="success rate", y_col="success",
                     filt=lambda d: (d.qb_dropback == 1) & (d.qtr == 4)),
    "rush": dict(nouns="carries", unit="rusher", per_week=8, count="carries", qual="on designed runs", qual_say="on designed runs", short="RUN GAME", phrase="ON THE GROUND", subject="rushers", what="designed runs",
                 noun="carry", x_name="EPA per carry", y_name="success rate", y_col="success",
                 filt=lambda d: (d.rush_attempt == 1) & (d.qb_scramble == 0)),
    "targets": dict(nouns="targets", unit="receiver", per_week=4, count="targets", qual="", qual_say="", short="RECEIVING", phrase="AS A TARGET", subject="pass catchers", what="targets",
                    noun="target", x_name="EPA per target", y_name="catch rate", y_col="complete_pass",
                    filt=lambda d: _qb(d)),
}


def _agg(df, lens, by_season):
    L = LENSES[lens]; u = L["unit"]
    d = df[L["filt"](df) & df[f"{u}_player_id"].notna() & df.epa.notna()]
    d = d.sort_values(["season", "week"])
    keys = (["season"] if by_season else []) + [f"{u}_player_id"]
    g = d.groupby(keys).agg(name=(f"{u}_player_name", "last"), team=("posteam", "last"),
                            att=("epa", "size"), x=("epa", "mean"), y=(L["y_col"], "mean")).reset_index()
    return g.rename(columns={f"{u}_player_id": "pid"})


def _last(name):
    return str(name).split(".")[-1]


def _labels(names):
    """Last names, but initials where two players share one (C.Williams vs J.Williams)."""
    last = [_last(n) for n in names]
    dup = {l for l in last if last.count(l) > 1}
    return [f"{n.split('.')[0]}. {_last(n)}" if _last(n) in dup else _last(n) for n in names]


# How each sport's numbers look and read. NFL and college football use EPA (x) and a rate (y); the NBA uses per-game
# numbers. Stories carry these fields so the writer, checker and renderer never assume a sport.
SPORT = {
    "nfl": dict(sport="nfl", league="NFL", league_cap="NFL", game="football", credit="nflverse play-by-play",
                x_kind="epa", y_kind="pct", tags=["#NFL", "#NFLstats", "#FantasyFootball"]),
    "cfb": dict(sport="cfb", league="college football", league_cap="COLLEGE FOOTBALL", game="college football",
                credit="ESPN play-by-play via sportsdataverse", x_kind="epa", y_kind="pct",
                tags=["#CollegeFootball", "#CFB", "#CFBstats"]),
    "nba": dict(sport="nba", league="NBA", league_cap="NBA", game="basketball", credit="ESPN box scores via sportsdataverse",
                x_kind="num", y_kind="pct", tags=["#NBA", "#NBAstats", "#Basketball"]),
}


def fmt_val(kind, v):
    if kind == "epa":
        return f"{v:+.2f}"
    if kind == "pct":
        return f"{v * 100:.1f}%"
    return f"{v:.1f}"


def fmt_x(v, s=None):
    return fmt_val((s or {}).get("x_kind", "epa"), v)


def fmt_y(v, s=None):
    return fmt_val((s or {}).get("y_kind", "pct"), v)


def week_period(week):
    """Period wording for week-based sports."""
    return dict(period_cap=f"Weeks 1–{week}", through=f"through Week {week}", hist_cap=f"the first {week} weeks",
                hist_say=None, week_based=True)


def season_label(sport, season):
    """2026 for football; '2026-27' for the NBA (whose data labels seasons by the year they end)."""
    return f"{season - 1}-{str(season)[2:]}" if sport == "nba" else str(season)


def find(cur, hist, season, week, teams, games_left_fn, first_names=None, sport="nfl", lenses=None):
    """Play-by-play sports (NFL, college football): one candidate per lens, the season's leader in EPA."""
    out = []
    for lens, L in LENSES.items():
        if lenses and lens not in lenses:
            continue
        mn = L["per_week"] * week
        c = _agg(cur[cur.week <= week], lens, True)
        c = c[c.att >= mn].sort_values("x", ascending=False).reset_index(drop=True)
        if len(c) < 12:
            continue
        h = _agg(hist[hist.week <= week], lens, True)
        h = h[h.att >= mn]
        fields = dict(**SPORT[sport], **week_period(week), x_short="EPA", x_per=f"per {L['noun']}",
                      x_axis=f"more points added per {L['noun'].split()[-1]}",
                      id=f"{season}-w{week}-{lens}-{{pid}}" if sport == "nfl" else f"{sport}-{season}-w{week}-{lens}-{{pid}}",
                      lens=lens, season=int(season), week=int(week), season_label=season_label(sport, int(season)),
                      unit=L["unit"], subject=L["subject"], what=L["what"], noun=L["noun"], nouns=L["nouns"], count=L["count"],
                      qual=L["qual"], qual_say=L["qual_say"], short=L["short"], phrase=L["phrase"],
                      x_name=L["x_name"], y_name=L["y_name"], min_att=int(mn), first_season=int(hist.season.min()))
        st = story_from(c, h, season, fields, first_names, games_left_fn)
        if st:
            out.append(st)
    return sorted(out, key=lambda s: -s["score"])


def story_from(c, h, season, fields, first_names, games_left_fn, max_best=25):
    """c: this season's qualified players (pid, name, team, att, x, y), sorted by x, best first.
    h: the same for every earlier season. Returns a story dict, or None if nothing is historic enough."""
    c = c.sort_values("x", ascending=False).reset_index(drop=True)
    allh = pd.concat([h, c], ignore_index=True)
    n_hist = len(allh)
    lead, sec = c.iloc[0], c.iloc[1]
    eps = 1e-9
    rank_x = int((allh.x > lead.x + eps).sum()) + 1
    rank_y = int((allh.y > lead.y + eps).sum()) + 1
    tied_x = int(((allh.x - lead.x).abs() < eps).sum()) > 1
    tied_y = int(((allh.y - lead.y).abs() < eps).sum()) > 1
    hook = "y" if (rank_y, tied_y) < (rank_x, tied_x) else "x"
    tied = tied_y if hook == "y" else tied_x
    best = min(rank_x, rank_y)
    gap = lead.x - sec.x
    # biggest k where the leader's lead over #2 beats the spread from #2 to #k
    k = 2
    for i in range(2, len(c)):
        if sec.x - c.x.iloc[i] < gap:
            k = i + 1
    big_gap = k >= 6 and gap >= 0.18 * (c.x.max() - c.x.min())
    score = (100.0 / best) * (0.6 if tied else 1.0) + (2 * k if big_gap else 0)
    # top 25, or the top 2% when the history pool is bigger (NBA and college football have thousands of player-seasons)
    if best > max(max_best, round(0.02 * n_hist)) and not big_gap:
        return None
    mid = c.iloc[len(c) // 3: 2 * len(c) // 3].sort_values("att", ascending=False).head(3)
    hcol = hook
    hist_sorted = allh.sort_values(hcol, ascending=False).reset_index(drop=True)
    top = hist_sorted.head(8).copy()
    lead_in_top = ((top.season == season) & (top.pid == lead.pid)).any()
    if not lead_in_top:
        top = pd.concat([hist_sorted.head(7), hist_sorted[(hist_sorted.season == season) & (hist_sorted.pid == lead.pid)]])
    top["rank"] = [int((allh[hcol] > v + 1e-9).sum()) + 1 for v in top[hcol]]
    labels = _labels(list(c.name))
    first_season = fields["first_season"]
    story = dict(**{k_: v for k_, v in fields.items() if k_ != "id"},
        id=fields["id"].format(pid=lead.pid),
        n_qual=int(len(c)), n_hist=int(n_hist), years=int(season - first_season + 1),
        hook=hook, tied=bool(tied), score=round(score, 2),
        leader=dict(name=_last(lead["name"]), full=str(lead["name"]), team=lead.team, att=int(lead.att),
                    first=str((first_names or {}).get(lead.pid) or ""),
                    x=float(lead.x), y=float(lead.y), rank_x=rank_x, rank_y=rank_y,
                    games_left=int(games_left_fn(lead.team))),
        second=dict(name=_last(sec["name"]), team=sec.team, x=float(sec.x), y=float(sec.y)),
        gap=dict(value=float(gap), k=int(k), kth_name=_last(c.iloc[k - 1]["name"]),
                 kth_x=float(c.x.iloc[k - 1]), spread=float(sec.x - c.x.iloc[k - 1])) if big_gap else None,
        middle=[_last(n) for n in mid.name],
        points=[dict(label=lab, team=r.team, x=float(r.x), y=float(r.y), att=int(r.att))
                for lab, (_, r) in zip(labels, c.iterrows())],
        history=[dict(label=f"{str(r['name']).split('.')[0]}. {_last(r['name'])} '{str(int(r.season))[2:]}",
                      name=_last(r["name"]), season=int(r.season), team=r.team,
                      value=float(r[hcol]), rank=int(r["rank"]),
                      is_leader=bool(r.season == season and r.pid == lead.pid),
                      tied_with_leader=bool(abs(r[hcol] - (lead.y if hook == "y" else lead.x)) < 1e-9)) for _, r in top.iterrows()],
    )
    return story


def allowed_numbers(s):
    """Every number the captions may show, in the forms a writer might use."""
    L = s["leader"]; nums = set()
    def add_kind(kind, v):
        if kind == "pct":
            p = v * 100
            for t in (f"{p:.1f}", f"{round(p)}", f"{int(p)}"):
                nums.add(t)
        elif kind == "epa":
            for t in (f"{v:.2f}", f"{abs(v):.2f}", f"{abs(v):.2f}".lstrip("0"), f"{v:.1f}"):
                nums.add(t.lstrip("+"))
        else:
            for t in (f"{v:.1f}", f"{round(v)}", f"{int(v)}", f"{v:.2f}"):
                nums.add(t)
    add_x = lambda v: add_kind(s.get("x_kind", "epa"), v)
    add_y = lambda v: add_kind(s.get("y_kind", "pct"), v)
    add_x(L["x"]); add_y(L["y"]); add_x(s["second"]["x"]); add_y(s["second"]["y"])
    if s["gap"]:
        add_x(s["gap"]["value"]); add_x(s["gap"]["spread"]); nums.add(str(s["gap"]["k"]))
    for h in s["history"]:
        (add_y if s["hook"] == "y" else add_x)(h["value"])
        nums.update({str(h["season"]), f"{h['season'] % 100:02d}", str(h["rank"])})
    nums.update(str(v) for v in s.get("extra_numbers", []))
    nums.update(re.findall(r"\d+", f"{s.get('qual', '')} {s.get('what', '')}"))      # "taking 12+ shots a game"
    nums.update(str(v) for v in (s["season"], s["week"], s["min_att"], s["n_qual"], s["n_hist"],
                                 s["first_season"], s["years"], L["rank_x"], L["rank_y"], L["att"],
                                 L["games_left"], min(L["rank_x"], L["rank_y"]) - 1, 1, 2, 3, 4, 10))
    nums.update({f"{s['first_season'] % 100:02d}"})
    return nums
