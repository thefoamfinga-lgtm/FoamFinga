"""Saturday's off-the-field story.

The week's biggest off-the-field story in the NFL, NBA or college football (a suspension, trade request, contract
fight, firing, feud...), told neutrally from reputable reporting, then what it means for the player or team in real
numbers: his season, his share of the team's production, and how the team does with and without him.

Guard rails (this posts with no human review):
- news comes only from major outlets' RSS feeds (ESPN, CBS Sports, Yahoo Sports, NBC Sports);
- a story must be carried by at least two different outlets;
- anything touching crime, lawsuits, investigations, abuse, health or death is skipped outright, before and after the AI;
- every number and name the script uses must appear in the reporting or in the stats we computed;
- the narration attributes the reporting ("according to ESPN") and adds no speculation.
If any step fails, run() returns 0 and the daily rotation fills the slot with a regular stats video.
"""
import email.utils, html, json, re, shutil, time, unicodedata, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
import pandas as pd
from . import config as C, writer as WR

FEEDS = {
    "nfl": ["https://www.espn.com/espn/rss/nfl/news", "https://www.cbssports.com/rss/headlines/nfl/",
            "https://sports.yahoo.com/nfl/rss/", "https://profootballtalk.nbcsports.com/feed/"],
    "nba": ["https://www.espn.com/espn/rss/nba/news", "https://www.cbssports.com/rss/headlines/nba/",
            "https://sports.yahoo.com/nba/rss/"],
    "cfb": ["https://www.espn.com/espn/rss/ncf/news", "https://www.cbssports.com/rss/headlines/college-football/",
            "https://sports.yahoo.com/college-football/rss/"],
}
OUTLETS = {"espn.com": "ESPN", "cbssports.com": "CBS Sports", "yahoo.com": "Yahoo Sports", "nbcsports.com": "NBC Sports"}
LEAGUE = {"nfl": "NFL", "nba": "NBA", "cfb": "college football"}
# Stories we never touch: legal trouble, allegations, health, death. Checked on the news and on everything we write.
BLOCK = re.compile(r"arrest|\bcharged\b|\bcharges\b|police|indict|lawsuit|\bsue[ds]?\b|\bsuing\b|alleg|accus|assault|"
                   r"domestic|sexual|harass|\bdui\b|\bdwi\b|weapon|\bguns?\b|gunfire|\bshot (?:at|dead|and)\b|"
                   r"shooting (?:incident|death|victim|suspect)|\bdied\b|death|\bdies\b|passed away|"
                   r"overdose|investigat|custody|hospital|injur|surgery|concussion|mental health|abuse|victim|"
                   r"courtroom|\bjudge\b|court (?:case|date|hearing|appearance|filing)|prison|jail|"
                   r"car crash|crashed (?:his|her|a|into)|\bminor\b|"
                   r"\bteen\b|gambl|betting|\bdrugs?\b|substance|\bpeds?\b|steroid|cancer|illness|funeral", re.I)


def _norm(s):
    """'Amon-Ra St. Brown Jr.' -> 'amonra st brown' (for matching names across sources)."""
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z& ]", "", s.replace("-", ""))
    return " ".join(w for w in s.split() if w not in ("jr", "sr", "ii", "iii", "iv"))


def _text(x):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x or ""))).strip()


# ------------------------------------------------------------------ news
def fetch_news(days=7, log=print):
    """Recent items from every feed: id, sport, outlet, title, summary, link, date."""
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    items, seen = [], set()
    for sport, urls in FEEDS.items():
        for url in urls:
            outlet = next((v for k, v in OUTLETS.items() if k in url), None)
            try:
                req = urllib.request.Request(url, headers={
                    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131 Safari/537.36",
                    "Accept": "application/rss+xml, application/xml;q=0.9, */*;q=0.8"})
                body = urllib.request.urlopen(req, timeout=30).read()
                if not body.strip():
                    raise ValueError("empty response")
                root = ET.fromstring(body)
            except Exception as e:
                log(f"news feed unavailable ({url}): {e}")
                continue
            n = 0
            for it in root.iter("item"):
                title = _text(it.findtext("title"))
                link = (it.findtext("link") or "").strip()
                if not title or title in seen:
                    continue
                try:
                    when = email.utils.parsedate_to_datetime(it.findtext("pubDate") or "")
                    when = when if when.tzinfo else when.replace(tzinfo=timezone.utc)
                except Exception:
                    when = None
                if when and when < cutoff:
                    continue
                seen.add(title); n += 1
                items.append(dict(id=f"n{len(items)}", sport=sport, outlet=outlet, title=title,
                                  summary=_text(it.findtext("description"))[:320], link=link,
                                  date=when.strftime("%Y-%m-%d") if when else ""))
            log(f"news: {n} items from {outlet} {sport}")
    return items


PICK_PROMPT = """You pick the story for "Off the Field", a weekly short video on a sports stats channel. From the news items
below (last 7 days, NFL / NBA / college football, from major outlets), choose the single biggest OFF-THE-FIELD story:
a suspension or fine for conduct or policy, a trade request, a contract dispute or holdout, a coach or GM firing or
hiring, a public feud between a player and team/coach/teammate, a benching for conduct, a transfer or eligibility
saga, a player leaving the team. Big, current, and something fans argue about. Routine roster moves (waivers,
signings, ordinary trades, practice-squad moves) are NOT drama unless there's a public conflict behind them.

NEVER pick anything involving: crimes, arrests, police, lawsuits, investigations, allegations or accusations of any
kind, abuse, gambling, drugs, health, injuries, deaths, or anyone under 18. Never pick game results or on-field play.
Skip anything already covered recently: {recent}.

The story must be reported by at least TWO different outlets in the list (cite the item ids).
Then state the key facts: 2 to 4 short, neutral, factual sentences, each fully supported by the cited items' text.
Copy numbers exactly as the items give them. No opinions, no speculation, no adjectives like "shocking".

Return JSON only:
{{"sport": "nfl"|"nba"|"cfb", "kind": "one or two words, e.g. suspension, trade request, fired, holdout, feud",
 "player": "full name of the player at the center, or empty string if it is about a coach/team",
 "person": "full name of the coach/executive at the center if not a player, else empty string",
 "team": "full team name as written in the items, e.g. Dallas Cowboys or Texas A&M",
 "facts": [{{"text": "...", "items": ["n3", "n17"]}}],
 "items": ["every item id you relied on"]}}
If nothing qualifies, return {{"sport": ""}}.

News items:
{items}"""


# Words that mark an off-field story; used to shrink the list the AI reads (a shorter prompt answers faster).
DRAMA = re.compile(r"suspen|\bfine[ds]?\b|trade request|request(?:s|ed)? (?:a )?trade|wants? out|holdout|hold out|"
                   r"contract|extension|fired|firing|\bhire|coach|feud|\bbench(?:ed|es|ing)?\b|team rules|violat|conduct|leav(?:e|es|ing) the team|quit|"
                   r"transfer|portal|eligib|\bban(?:ned)?\b|disciplin|apologi|criticiz|blast|\brips?\b|slam|frustrat|"
                   r"drama|rift|tension|dispute|ultimatum|walk(?:ed|s)? out|sent home|kicked|releas|\bcut\b|waive|"
                   r"demand|unhappy|beef|clash|spat|tirade|outburst|controvers|reprimand|ejected|altercation", re.I)


def pick_story(items, recent, log=print):
    """AI picks the story; we then check it against the guard rails ourselves."""
    ok = [i for i in items if not BLOCK.search(i["title"] + " " + i["summary"])]
    if len({i["outlet"] for i in ok}) < 2:
        log("off-field: fewer than two outlets reachable; skipping")
        return None
    drama = [i for i in ok if DRAMA.search(i["title"] + " " + i["summary"])]
    show = drama if len(drama) >= 25 else ok
    show = sorted(show, key=lambda i: i["date"], reverse=True)[:140]
    log(f"off-field: {len(ok)} usable items, {len(drama)} look off-field; the AI reads {len(show)}")
    listing = "\n".join(f"{i['id']} [{i['sport']}] {i['outlet']} {i['date']}: {i['title']} | {i['summary'][:200]}" for i in show)
    text, src = WR.ai_draft(PICK_PROMPT.format(items=listing, recent=", ".join(recent) or "none"))
    m = re.search(r"\{.*\}", text, re.S)
    pick = json.loads(m.group(0)) if m else {}
    if pick.get("sport") not in LEAGUE:
        log("off-field: AI found no qualifying story"); return None
    by_id = {i["id"]: i for i in ok}
    used = [by_id[x] for x in pick.get("items", []) if x in by_id]
    errs = []
    if len({i["outlet"] for i in used}) < 2:
        errs.append("fewer than two outlets")
    blob = " ".join(json.dumps(pick).split())
    if BLOCK.search(blob):
        errs.append("touches a blocked topic")
    for f in pick.get("facts", []):
        src_text = " ".join(by_id[x]["title"] + " " + by_id[x]["summary"] for x in f.get("items", []) if x in by_id)
        if not src_text:
            errs.append(f"fact cites no items: {f.get('text')}")
        for n in re.findall(r"\d[\d,.]*", f.get("text", "")):
            if n.rstrip(".,") not in src_text:
                errs.append(f"number {n} not in its sources")
    for who in (pick.get("player"), pick.get("person")):
        if who and _norm(who.split()[-1]) not in _norm(" ".join(i["title"] + " " + i["summary"] for i in used)):
            errs.append(f"{who} not in the cited items")
    if not 2 <= len(pick.get("facts", [])) <= 4:
        errs.append("needs 2-4 facts")
    if errs:
        log("off-field pick rejected:", "; ".join(errs)); return None
    pick["sources"] = list(dict.fromkeys(i["outlet"] for i in used))
    pick["links"] = {i["outlet"]: i["link"] for i in used}
    pick["source_text"] = " ".join(i["title"] + " " + i["summary"] for i in used)
    pick["writer"] = src
    return pick


# ------------------------------------------------------------------ numbers
def _record(w, l, t=0):
    return f"{w}-{l}" + (f"-{t}" if t else "")


def _team_games(rows):
    """rows: one per team game with 'pf', 'pa'. -> games, record, margin per game."""
    if rows.empty:
        return None
    w, l = int((rows.pf > rows.pa).sum()), int((rows.pf < rows.pa).sum())
    return dict(games=len(rows), record=_record(w, l, len(rows) - w - l), wins=w, losses=l,
                margin=round(float((rows.pf - rows.pa).mean()), 1), pf=round(float(rows.pf.mean()), 1))


def _with_without(team_rows, played_ids):
    w = _team_games(team_rows[team_rows.game_id.isin(played_ids)])
    wo = _team_games(team_rows[~team_rows.game_id.isin(played_ids)])
    return dict(with_=w, without=wo) if (w and wo and w["games"] >= 2 and wo["games"] >= 2) else None


def _league_rank(all_rows, team):
    m = all_rows.assign(d=all_rows.pf - all_rows.pa).groupby("team").d.mean().sort_values(ascending=False)
    return (int(list(m.index).index(team)) + 1, len(m)) if team in m.index else None


def nfl_numbers(pick):
    from . import data
    season = C.current_season()
    pbp, games, teams = data.current_pbp(season), data.schedule(), data.teams()
    g = games[(games.season == season) & (games.game_type == "REG") & games.home_score.notna()]
    rows = pd.concat([g.assign(team=g.home_team, pf=g.home_score, pa=g.away_score),
                      g.assign(team=g.away_team, pf=g.away_score, pa=g.home_score)])[["game_id", "team", "pf", "pa", "week"]]
    team = _match_team(pick["team"], {a: (str(r.team_name), str(r.team_nick)) for a, r in teams.iterrows()})
    out = dict(sport="nfl", credit="nflverse play-by-play", team=team,
               team_name=str(teams.loc[team, "team_name"]) if team else pick["team"],
               team_cols={a: (r.team_color, r.team_color2) for a, r in teams.iterrows()})
    pid = None
    if pick.get("player"):
        names = data.player_names()
        want = _norm(pick["player"])
        ids = {i for i, (dn, _) in names.items() if _norm(dn) == want}
        roles = {r: pbp[f"{r}_player_id"] for r in ("passer", "rusher", "receiver")}
        counts = {i: sum(int((v == i).sum()) for v in roles.values()) for i in ids}
        pid = max(counts, key=counts.get) if counts and max(counts.values()) > 0 else None
    if pid:
        mine = pbp[(pbp.passer_player_id == pid) | (pbp.rusher_player_id == pid) | (pbp.receiver_player_id == pid)]
        team = team or mine.posteam.mode().iat[0]
        out["team"] = team
        tp = pbp[pbp.posteam == team]
        comp = tp.complete_pass == 1
        pas = tp[(tp.passer_player_id == pid) & (tp.pass_attempt == 1) & (tp.sack != 1)]
        rush = tp[(tp.rusher_player_id == pid) & (tp.rush_attempt == 1)]
        rec = tp[(tp.receiver_player_id == pid) & comp]
        games_p = int(mine.game_id.nunique())
        tiles = []
        if len(pas) >= 50:
            yds = int(tp[(tp.passer_player_id == pid) & comp].yards_gained.sum())
            tiles.append(dict(v=f"{yds:,}", say=WR._w(yds), label="passing yards"))
            db = pbp[(pbp.qb_dropback == 1)].groupby("passer_player_id").epa.agg(["mean", "size"])
            db = db[db["size"] >= 15 * max(1, pbp.week.max() // 3)].sort_values("mean", ascending=False)
            if pid in db.index:
                rk = list(db.index).index(pid) + 1
                tiles.append(dict(v=f"#{rk}", say=f"number {WR._w(rk)}", label=f"of {len(db)} QBs in EPA per dropback"))
            share = None
        else:
            sy = int(rush.yards_gained.sum() + rec.yards_gained.sum())
            tiles.append(dict(v=f"{sy:,}", say=WR._w(sy), label="scrimmage yards"))
            if len(rec):
                tiles.append(dict(v=str(len(rec)), say=WR._w(len(rec)), label="catches"))
            if len(rush) >= 20:
                tiles.append(dict(v=str(len(rush)), say=WR._w(len(rush)), label="carries"))
            ry = tp[tp.rush_attempt == 1].groupby("rusher_player_id").yards_gained.sum()
            cy = tp[comp].groupby("receiver_player_id").yards_gained.sum()
            tot = ry.add(cy, fill_value=0).sort_values(ascending=False)
            share = _share(tot, pid, lambda i: names.get(i, (str(i), str(i)))[1], "scrimmage yards")
        tiles.append(dict(v=str(games_p), say=WR._w(games_p), label="games played"))
        out.update(player=pick["player"], tiles=tiles[:3], share=share,
                   with_without=_with_without(rows[rows.team == team], set(mine.game_id)))
    if out["team"]:
        out["team_stats"] = _team_games(rows[rows.team == out["team"]])
        out["rank"] = _league_rank(rows, out["team"])
    return out


def nba_numbers(pick):
    from .sports import sd_file, nba_season
    season = nba_season()
    box = pd.read_parquet(sd_file("espn_nba_player_boxscores", f"player_box_{season}.parquet", True))
    box = box[box.season_type == 2]
    tg = box.drop_duplicates(["game_id", "team_abbreviation"])
    rows = tg.assign(team=tg.team_abbreviation, pf=tg.team_score.astype(float), pa=tg.opponent_team_score.astype(float))
    rows = rows[["game_id", "team", "pf", "pa"]]
    names = {a: (str(d), str(n)) for a, d, n in zip(tg.team_abbreviation, tg.team_display_name, tg.team_name)}
    team = _match_team(pick["team"], names)
    cols = {a: ("#" + str(c).lstrip("#"), "#" + str(c2).lstrip("#")) for a, c, c2 in zip(tg.team_abbreviation, tg.team_color, tg.team_alternate_color)}
    out = dict(sport="nba", credit="ESPN box scores via sportsdataverse", team=team, team_name=names.get(team, (pick["team"],))[0],
               team_cols=cols)
    if pick.get("player"):
        want = _norm(pick["player"])
        me = box[box.athlete_display_name.map(_norm) == want]
        played = me[(me.did_not_play != True) & (pd.to_numeric(me.minutes, errors="coerce").fillna(0) > 0)]
        if len(played):
            team = team or played.team_abbreviation.mode().iat[0]
            out["team"], out["team_name"] = team, names[team][0]
            played = played[played.team_abbreviation == team]
            n = len(played)
            ppg, rpg, apg = played.points.mean(), played.rebounds.mean(), played.assists.mean()
            out["tiles"] = [dict(v=f"{ppg:.1f}", say=WR.say_num1(ppg), label="points per game"),
                            dict(v=f"{rpg:.1f}", say=WR.say_num1(rpg), label="rebounds per game"),
                            dict(v=f"{apg:.1f}", say=WR.say_num1(apg), label="assists per game")]
            tb = box[box.team_abbreviation == team]
            pts = tb.groupby("athlete_display_name").points.sum().sort_values(ascending=False)
            out["share"] = _share(pts, me.athlete_display_name.iat[0], lambda x: str(x).split()[-1], "points")
            out["with_without"] = _with_without(rows[rows.team == team], set(played.game_id))
            out["player"] = pick["player"]
            out["games_played"] = n
    if out["team"]:
        out["team_stats"] = _team_games(rows[rows.team == out["team"]])
        out["rank"] = _league_rank(rows, out["team"])
    return out


def cfb_numbers(pick):
    from .sports import sd_file, cfb_season, _hex
    season = cfb_season()
    teams = pd.read_parquet(sd_file("espn_cfb_teams", f"cfb_teams_{season}.parquet", True))
    sched = pd.read_parquet(sd_file("espn_cfb_schedules", f"cfb_schedule_{season}.parquet", True))
    sched = sched[sched.status.astype(str) == "STATUS_FINAL"]
    id2ab = dict(zip(teams.team_id.astype(str), teams.abbreviation))
    rows = pd.concat([sched.assign(team=sched.home_id.astype(str).map(id2ab), pf=sched.home_score, pa=sched.away_score),
                      sched.assign(team=sched.away_id.astype(str).map(id2ab), pf=sched.away_score, pa=sched.home_score)])
    rows = rows.dropna(subset=["team"])[["game_id", "team", "pf", "pa"]].astype({"pf": float, "pa": float})
    fbs = set(teams[teams.is_fbs == True].abbreviation) if "is_fbs" in teams else set(rows.team)
    names = {r.abbreviation: (str(r.display_name), str(r.school)) for r in teams.itertuples()}
    team = _match_team(pick["team"], names)
    out = dict(sport="cfb", credit="ESPN play-by-play via sportsdataverse", team=team,
               team_name=names.get(team, (pick["team"],))[0],
               team_cols={r.abbreviation: (_hex(r.color) or "#6b7280", _hex(r.alternate_color) or "#9ca3af") for r in teams.itertuples()})
    if pick.get("player"):
        pbp = pd.read_parquet(sd_file("espn_cfb_model_pbp", f"model_pbp_{season}.parquet", True))
        pbp["posteam"] = pbp.pos_team.astype(str).map(id2ab)
        want = _norm(pick["player"])
        hit = {r: pbp[f"{r}_player_name"].map(lambda v: _norm(v) == want if isinstance(v, str) else False) for r in ("passer", "rusher", "receiver")}
        mine = pbp[hit["passer"] | hit["rusher"] | hit["receiver"]]
        if len(mine):
            team = team or mine.posteam.mode().iat[0]
            out["team"], out["team_name"] = team, names[team][0]
            tp = pbp[pbp.posteam == team]
            comp = tp.completion == True
            tiles = []
            pas = tp[hit["passer"].loc[tp.index] & comp]
            if hit["passer"].sum() >= 50:
                yds = int(pas.statYardage.sum())
                tiles.append(dict(v=f"{yds:,}", say=WR._w(yds), label="passing yards"))
                share = None
            else:
                ru = tp[(tp.rush == True)].groupby("rusher_player_name").statYardage.sum()
                rc = tp[comp].groupby("receiver_player_name").statYardage.sum()
                tot = ru.add(rc, fill_value=0).sort_values(ascending=False)
                me_name = mine.rusher_player_name.dropna().iat[0] if hit["rusher"].any() else mine.receiver_player_name.dropna().iat[0]
                sy = int(tot.get(me_name, 0))
                tiles.append(dict(v=f"{sy:,}", say=WR._w(sy), label="scrimmage yards"))
                share = _share(tot, me_name, lambda x: str(x).split()[-1], "scrimmage yards")
            gp = int(mine.game_id.nunique())
            tiles.append(dict(v=str(gp), say=WR._w(gp), label="games played"))
            out.update(player=pick["player"], tiles=tiles, share=share,
                       with_without=_with_without(rows[rows.team == team], set(mine.game_id.astype(str)) | set(mine.game_id)))
    if out["team"]:
        out["team_stats"] = _team_games(rows[rows.team == out["team"]])
        out["rank"] = _league_rank(rows[rows.team.isin(fbs)], out["team"])
    return out


def _share(totals, me, short, what):
    """Player's share of a team total plus the next few teammates, for the bar chart."""
    totals = totals[totals > 0]
    if me not in totals.index or totals.sum() <= 0:
        return None
    top = list(totals.index[:4])
    if me not in top:
        top = top[:3] + [me]
    tot = float(totals.sum())
    bars = [dict(name=short(i), value=int(totals[i]), pct=round(100 * float(totals[i]) / tot), me=(i == me)) for i in top]
    return dict(what=what, total=int(tot), bars=bars, pct=round(100 * float(totals[me]) / tot))


def _match_team(text, names):
    """names: abbr -> (full name, short name). Matches 'Dallas Cowboys', 'Cowboys', 'Texas A&M'."""
    t = _norm(text)
    if not t:
        return None
    for a, (full, short) in names.items():
        if _norm(full) == t or _norm(short) == t:
            return a
    for a, (full, short) in names.items():
        if _norm(full) and _norm(full) in t:
            return a
    hits = [a for a, (full, short) in names.items() if _norm(short) and re.search(rf"\b{re.escape(_norm(short))}\b", t)]
    return hits[0] if len(hits) == 1 else None


NUMBERS = {"nfl": nfl_numbers, "nba": nba_numbers, "cfb": cfb_numbers}


# ------------------------------------------------------------------ script
BEATS = ["hook", "story", "numbers", "share", "impact", "means", "outro_cta"]
COMMON = WR.COMMON_WORDS | {"He", "She", "They", "The", "And", "But", "So", "Now", "Look", "That", "This", "What", "His",
                            "Their", "It", "It's", "That's", "He's", "They're", "With", "Without", "According", "Per",
                            "Here's", "Why", "Who", "Off", "Field", "NFL", "NBA", "College", "Football", "Week", "Season",
                            "Saturday", "Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Follow", "If",
                            "When", "Then", "Just", "Even", "Yet", "Still", "In", "On", "For", "Of", "A", "An", "To",
                            "January", "February", "March", "April", "May", "June", "July", "August", "September",
                            "October", "November", "December", "Not", "No", "Yes", "We", "You", "Your", "Our", "One"}

SCRIPT_PROMPT = """You write narration for "Off the Field", a weekly segment on "{channel}", a faceless sports stats channel.
The narrator is a confident sports guy talking to a friend: punchy, plain words, never cringe.
This one is about {league}. The story (verified facts from {sources}):
{facts}

Our numbers (use ONLY these numbers, exactly as given; never compute new ones):
{numbers}

Write three parts. Each part is a list of chunks; a chunk is a short phrase shown as a caption while it is spoken:
{{"cap": "caption, at most 30 characters, numbers as digits", "say": "the same words for the voice, every number in words"}}
- "hook": 1-2 short sentences (10-18 words) that set up what happened. Make people want to hear it.
- "story": the facts above in 35-55 words. Attribute the reporting by outlet name ("according to ESPN", "ESPN reports").
  Neutral: no opinions about anyone's character, no speculation, nothing beyond the facts.
- "means": what it means for {subject}, in 30-45 words, built on our numbers (season, share of the team, record with
  and without him, team record). Analysis of the numbers only; end on the stakes.
Also "headline": two lines for the top of the screen, each at most 20 characters (e.g. ["THE COWBOYS HAVE", "A PROBLEM"]),
and "title": a YouTube title under 80 characters, curious but factual.
Never mention: crimes, police, lawsuits, investigations, allegations, health, injuries. Never invent names or numbers.
Return JSON only: {{"headline": [..], "title": "..", "hook": [..], "story": [..], "means": [..]}}"""


def _c(cap, say=None):
    return {"cap": cap, "say": say or cap}


def _say_record(rec):
    parts = [int(x) for x in rec.split("-")]
    return " and ".join(WR._w(x) for x in parts[:2]) + (f" and {WR._w(parts[2])}" if len(parts) > 2 else "")


def _say_margin(m):
    return ("plus " if m > 0 else "minus " if m < 0 else "") + WR.say_num1(abs(m))


def numbers_text(num):
    """The numbers block for the AI prompt, in both written and spoken form."""
    lines = []
    for t in num.get("tiles", []):
        lines.append(f"- {num.get('player')}: {t['v']} {t['label']} (say: {t['say']})")
    sh = num.get("share")
    if sh:
        lines.append(f"- his share of the team's {sh['what']}: {sh['pct']}% (say: {WR._w(sh['pct'])} percent)")
    ww = num.get("with_without")
    if ww:
        for k, lab in (("with_", "with him"), ("without", "without him")):
            g = ww[k]
            lines.append(f"- team {lab}: {g['record']} in {g['games']} games (say: {_say_record(g['record'])}), "
                         f"{g['margin']:+.1f} points per game margin (say: {_say_margin(g['margin'])})")
    ts = num.get("team_stats")
    if ts:
        lines.append(f"- {num['team_name']} this season: {ts['record']} (say: {_say_record(ts['record'])}), "
                     f"{ts['margin']:+.1f} point margin per game (say: {_say_margin(ts['margin'])})")
    if num.get("rank"):
        r, n = num["rank"]
        lines.append(f"- point margin ranks #{r} of {n} teams (say: {WR.say_ord(r)} of {WR._w(n)})")
    return "\n".join(lines)


def allowed(num, pick):
    nums = set(re.findall(r"\d[\d,]*(?:\.\d+)?", numbers_text(num) + " " + " ".join(f["text"] for f in pick["facts"])))
    nums |= {n.replace(",", "") for n in nums}
    for g in ([num["team_stats"]] if num.get("team_stats") else []) + list((num.get("with_without") or {}).values()):
        nums |= {str(g["wins"]), str(g["losses"]), str(g["games"]), f"{abs(g['margin']):.1f}"}
    nums |= {str(datetime.now().year), str(datetime.now().year - 1)}
    return nums


def code_beats(num):
    """The numbers part is built from the data, not written by the AI."""
    b = {}
    who = (num.get("player") or "").split()[-1] if num.get("player") else None
    if num.get("tiles"):
        b["numbers"] = [_c(f"{who}'s season:", f"{who}'s season?")] + \
                       [_c(f"{t['v']} {t['label']}"[:30] if len(f"{t['v']} {t['label']}") <= 30 else t["v"],
                           f"{t['say']} {t['label']}") for t in num["tiles"]]
        b["numbers"] = WR.split_long(b["numbers"])
    elif num.get("team_stats"):
        ts = num["team_stats"]
        b["numbers"] = [_c(f"The {_nick(num)} are {ts['record']},", f"The {_nick(num)} are {_say_record(ts['record'])},"),
                        _c(f"{ts['margin']:+.1f} points a game.", f"{_say_margin(ts['margin'])} points a game.")]
    sh = num.get("share")
    if sh:
        b["share"] = [_c(f"That's {sh['pct']}% of", f"That's {WR._w(sh['pct'])} percent of"),
                      _c(f"the team's {sh['what']}.")]
    ww = num.get("with_without")
    if ww:
        w, wo = ww["with_"], ww["without"]
        b["impact"] = [_c(f"With him: {w['record']}.", f"With him, they're {_say_record(w['record'])}."),
                       _c(f"Without him: {wo['record']}.", f"Without him, {_say_record(wo['record'])}.")]
    b["outro_cta"] = [_c("Follow for the numbers"), _c("behind the noise.")]
    return b


def _nick(num):
    return num["team_name"].split()[-1] if num.get("sport") != "cfb" else num["team_name"]


def validate(script, num, pick):
    errs = []
    ok_nums = allowed(num, pick)
    vocab = " ".join([pick["source_text"], " ".join(f["text"] for f in pick["facts"]), num.get("team_name") or "",
                      pick.get("player") or "", pick.get("person") or "", pick["team"], " ".join(OUTLETS.values()),
                      " ".join(x["name"] for x in (num.get("share") or {}).get("bars", []))])
    vocab_words = {w.strip(".,'’!?:;").lower() for w in vocab.split()} | {w.lower() for w in COMMON}
    for part in ("hook", "story", "means"):
        chunks = script.get(part) or []
        if not chunks:
            errs.append(f"missing {part}")
        for ch in chunks:
            cap, say = str(ch.get("cap", "")), str(ch.get("say", ""))
            if not cap or not say:
                errs.append(f"empty chunk in {part}")
            if len(cap) > 30:
                errs.append(f"caption too long: {cap}")
            if re.search(r"\d", say):
                errs.append(f"digits in speech: {say}")
            for n in re.findall(r"\d[\d,]*(?:\.\d+)?", cap):
                if n not in ok_nums and n.replace(",", "") not in ok_nums:
                    errs.append(f"number not in facts: {n} in '{cap}'")
            # people named in the speech must come from the reporting: a run of two capitalized words ("Micah Parsons")
            # where neither word appears in the sources is treated as an invented name. Captions are often ALL CAPS,
            # so they're checked through the speech, which carries the same words.
            known = lambda w: re.sub(r"['’]s$", "", w.strip(".,!?:;")).lower() in vocab_words
            toks = say.split()
            for w1, w2 in zip(toks, toks[1:]):
                if (re.fullmatch(r"[A-Z][a-z][\w'’.-]*[,.!?:;]?", w1) and re.fullmatch(r"[A-Z][a-z][\w'’.-]*[,.!?:;]?", w2)
                        and not w1.endswith((".", ",", "!", "?", ":", ";")) and not known(w1) and not known(w2)):
                    errs.append(f"name not in sources: {w1} {w2.strip('.,!?:;')}")
    story_say = " ".join(c.get("say", "") for c in script.get("story", []))
    if not any(o in story_say for o in pick["sources"]):
        errs.append("story doesn't credit the reporting outlet")
    every = json.dumps(script)
    if BLOCK.search(every):
        errs.append(f"blocked topic in script: {BLOCK.search(every).group(0)}")
    hl = script.get("headline") or []
    if len(hl) != 2 or any(len(x) > 22 for x in hl):
        errs.append("headline must be two lines of at most 22 characters")
    if not script.get("title") or len(script["title"]) > 95:
        errs.append("title missing or too long")
    return sorted(set(errs))


def write_script(pick, num, log=print):
    subject = pick.get("player") or pick.get("person") or num.get("team_name") or pick["team"]
    prompt = SCRIPT_PROMPT.format(channel=C.CHANNEL_NAME, league=LEAGUE[pick["sport"]], sources=", ".join(pick["sources"]),
                                  facts="\n".join(f"- {f['text']}" for f in pick["facts"]), numbers=numbers_text(num),
                                  subject=subject)
    errs = []
    for attempt in range(3):
        p = prompt if not errs else prompt + "\n\nYour last draft had these problems; fix every one:\n- " + "\n- ".join(errs[:12])
        try:
            text, src = WR.ai_draft(p)
            m = re.search(r"\{.*\}", text, re.S)
            sc = json.loads(m.group(0))
        except Exception as e:
            log("off-field script attempt failed:", e); errs = ["return valid JSON"]; continue
        for part in ("hook", "story", "means"):
            sc[part] = WR.split_long([dict(cap=str(c.get("cap", "")), say=str(c.get("say", ""))) for c in sc.get(part) or []])
        errs = validate(sc, num, pick)
        if not errs:
            beats = {"hook": sc["hook"], "story": sc["story"], **code_beats(num), "means": sc["means"]}
            beats = {b: beats[b] for b in BEATS if beats.get(b)}
            return dict(headline=[x.upper() for x in sc["headline"]], title=sc["title"].strip(), beats=beats), src
        log(f"off-field script draft {attempt + 1} rejected:", "; ".join(errs[:6]))
    return None, None


def describe(script, pick, num):
    league = {"nfl": "NFL", "nba": "NBA", "cfb": "College Football"}[pick["sport"]]
    tag = lambda x: "#" + re.sub(r"[^A-Za-z0-9]", "", str(x).title()) if x else ""
    tags = [f"#{league.replace(' ', '')}", f"#{league.replace(' ', '')}News", tag(pick.get("player") or pick.get("person")),
            tag(num.get("team_name"))]
    tags = [t for t in dict.fromkeys(tags) if len(t) > 1]
    srcs = "\n".join(f"- {o}: {pick['links'].get(o, '')}" for o in pick["sources"])
    facts = " ".join(f["text"] for f in pick["facts"])
    desc = (f"{facts}\n\nReporting:\n{srcs}\n\nStats: {num['credit']}. Narration is AI-generated; facts are from the "
            f"reporting above, numbers from the stats.\n{' '.join(tags)}")
    music = f"\nMusic: {'; '.join(script['music'])}" if script.get("music") else ""
    caption = (f"{script['title']}\n\nReporting: {', '.join(pick['sources'])}. Stats: {num['credit']}. AI-narrated.{music}"
               f"\n\n" + " ".join(tags + ["#OffTheField", "#SportsNews"])[:300])
    yt_tags = [league, f"{league} news", pick.get("player") or pick.get("person") or "", num.get("team_name") or "",
               pick.get("kind", ""), "sports stats"]
    return desc, caption, [t for t in yt_tags if t]


# ------------------------------------------------------------------ make and post
def recent_subjects(posted, days=28):
    cut = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y%m%d")
    return [p.get("player") for p in posted if p.get("sport") == "offfield" and str(p.get("date", "")) >= cut and p.get("player")]


def run(log=print, tiktok_only=False):
    """Make (and post) the off-field Short. Returns 1 if a video was made, 0 to let another sport fill the slot."""
    from . import voice, assemble, publish, tiktok, offfield_render as OR
    try:
        posted = json.loads(C.HISTORY_FILE.read_text())
    except Exception:
        posted = []
    items = fetch_news(log=log)
    if not items:
        log("off-field: no news reachable"); return 0
    pick = None
    for attempt in range(3):          # Gemini is sometimes busy (429/503) for a few minutes; wait it out before giving up
        try:
            pick = pick_story(items, recent_subjects(posted), log)
            break
        except Exception as e:
            log(f"off-field pick attempt {attempt + 1} failed: {e}")
            if attempt < 2:
                time.sleep(240)
    if not pick:
        return 0
    log(f"off-field story ({pick['sport']}, {pick.get('kind')}):", pick.get("player") or pick.get("person"), "/", pick["team"],
        "| sources:", ", ".join(pick["sources"]))
    num = NUMBERS[pick["sport"]](pick)
    if not num.get("team_stats") and not num.get("tiles"):
        log("off-field: couldn't match the story to any stats; skipping"); return 0
    script, src = write_script(pick, num, log)
    if not script:
        log("off-field: no script passed the checks; skipping"); return 0
    log("script by", src, "|", " / ".join(script["headline"]))
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    work = C.OUT / f"{stamp}-offfield"
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    (work / "pick.json").write_text(json.dumps(pick, indent=1))
    (work / "numbers.json").write_text(json.dumps(num, indent=1, default=str))
    (work / "script.json").write_text(json.dumps(script, indent=1))
    tl = voice.narrate(script, work / "vo.wav", order=BEATS)
    (work / "timeline.json").write_text(json.dumps(tl, indent=1))
    log(f"voice {tl['duration']:.1f}s")
    n = OR.render_frames(pick, num, script, tl, work / "frames")
    log("rendered", n, "frames")
    mp4 = work / "video.mp4"
    subject = pick.get("player") or pick.get("person") or num.get("team_name")
    music = assemble.build(work / "frames", work / "vo.wav", mp4, seed=f"off-{stamp}")
    shutil.rmtree(work / "frames")
    script["music"] = music or []
    script["description"], script["tiktok_caption"], yt_tags = describe(script, pick, num)
    if music:
        script["description"] += "\n\nMusic: " + "; ".join(music)
    (work / "script.json").write_text(json.dumps(script, indent=1))
    log("video", mp4)
    if C.DRY_RUN:
        log("DRY_RUN: not uploading"); return 1
    story = dict(id=f"off-{stamp}-{_norm(subject).replace(' ', '-')}", score=0, lens="offfield")
    vid = None
    if not tiktok_only:
        import os
        if all(os.environ.get(k) for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")):
            vid = publish.upload(mp4, script, tags=yt_tags)
            log("uploaded", vid)
        else:
            log("YouTube isn't set up; skipped the upload")
    tk = None
    if tiktok.ready():
        try:
            tk = tiktok.post_short(mp4, script, story, tl, work, None, log)
        except Exception as e:
            log("TikTok post failed:", e)
            publish.alert("TikTok post failed", f"Off-field video. YouTube: {vid}. TikTok failed:\n\n```\n{e}\n```")
    posted.append(dict(id=story["id"], sport="offfield", lens="offfield", player=subject, video_id=vid, title=script["title"],
                       writer=src, date=stamp, review=C.REVIEW_MODE, tiktok=tk, sources=pick["sources"]))
    C.HISTORY_FILE.parent.mkdir(exist_ok=True)
    C.HISTORY_FILE.write_text(json.dumps(posted, indent=1))
    if vid:
        publish.notify(vid, script, story, src)
    return 1 if (vid or tk) else 0
