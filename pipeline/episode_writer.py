"""Narration for the weekly episode, one segment at a time. Same idea as writer.py: the AI drafts from facts,
a deterministic checker rejects numbers or players that aren't in the facts, and a template is the backup."""
import json, random, re, time
from . import config as C, stories as ST, writer as WR
from .episode import chapter_title

NICK = {}   # team abbreviation -> nickname ("PHI" -> "Eagles"); filled by set_teams()


def set_teams(teams_df):
    NICK.clear()
    for abbr, r in teams_df.iterrows():
        NICK[abbr] = str(r.get("team_nick", abbr))


def nick(t):
    return NICK.get(t, t)


# capitalized words that happen to be some player's last name (sentence starts, tags): not player mentions
NOT_NAMES = set("""Week Weeks Vegas Buy Sell Now Then Look Usage Fantasy Next Last Start Maybe Who Here That This So And But
The Best Top Over Under Close All Day Way Great Hot Cold Forget Score Decided Biggest Defense Expected Somebody Right
One Two Three Four Five New Subscribe Why Not Even Big Good Bad Long Short Deep Early Late High Low Blowout Shootout
Upset Nail Biter Headlines Trends Quarterbacks Running Backs Pass Catchers Rising Falling Spots Toughest Miles Ball
Red Zone Play Plays Season Seasons Since Chart Dot Dots Fans Game Games""".split())
NOT_NAMES |= WR.COMMON_WORDS


def fix_say(sc):
    """Spoken-text cleanups the checker would otherwise reject (the 49ers are 'the Niners' out loud)."""
    for part in [sc.get("lead", [])] + list(sc.get("items", [])) + [sc.get("close", [])]:
        for ch in part:
            ch["say"] = str(ch.get("say", "")).replace("49ers", "Niners")
    return sc


# ------------------------------------------------------------------ number words
def say_num(v):
    if isinstance(v, str):
        v = float(v)
    neg = v < 0
    v = abs(v)
    if float(v).is_integer():
        s = WR._w(int(v))
    else:
        whole, frac = f"{v:.2f}".rstrip("0").split(".")
        s = ("" if whole == "0" else WR._w(int(whole)) + " ") + "point " + " ".join(WR._w(int(c)) for c in frac)
    return ("minus " if neg else "") + s


def num_cap(v):
    return f"{v:g}" if isinstance(v, (int, float)) else str(v)


# ------------------------------------------------------------------ facts per segment
def facts(seg, ep):
    k = seg["kind"]
    base = dict(season=ep["season"], week=ep["week"])
    if k == "open":
        w = seg["winner"]
        return {**base, "winner": dict(name=w["name"], team=nick(w["team"]), position=w["pos"], fantasy_points_ppr=w["pts"],
                                       expected_points=w["exp"], beat_expected_by=w.get("beat_by")),
                "top5": [dict(name=r["name"], team=nick(r["team"]), points=r["pts"]) for r in seg["top5"]]}
    if k == "headlines":
        items = []
        for i in seg["items"]:
            it = dict(tag=i["tag"], winner=nick(i["winner"]), loser=nick(i["loser"]), score=f"{i['w_score']}-{i['l_score']}",
                      vegas_favorite=nick(i["fav"]), favored_by=i["fav_by"])
            for key in ("spread", "margin", "total", "total_line", "over_by"):
                if key in i:
                    it[key] = i[key]
            items.append(it)
        return {**base, "items": items, "games_decided_by_3_or_less": seg["close_games"], "games": seg["n_games"]}
    if k == "story":
        return json.loads(WR.facts_for_prompt(seg["story"]))
    if k == "standouts":
        return {**base, "items": [dict(group=g["label"].title(), ranked_by=("total EPA" if g["metric"] == "epa" else "receiving yards"),
                                       players=[dict(name=r["name"], team=nick(r["team"]), epa=r["epa"], yards=r["yds"],
                                                     plays_or_targets=r["plays"]) for r in g["rows"]]) for g in seg["groups"]]}
    if k == "trends":
        def rows(rs):
            return [dict(name=r["name"], team=nick(r["team"]), epa_per_dropback_before=r["before"],
                         epa_per_dropback_last_4_weeks=r["after"], change=r["delta"]) for r in rs]
        return {**base, "before_weeks": f"1-{seg['split_week'] - 1}", "last_4_weeks": f"{seg['split_week']}-{seg['week']}",
                "items": [dict(group="rising", qbs=rows(seg["risers"])), dict(group="falling", qbs=rows(seg["fallers"]))]}
    if k == "fantasy":
        def rows(rs):
            return [dict(name=r["name"], team=nick(r["team"]), position=r["pos"], fantasy_ppg=r["ppg"],
                         expected_ppg=r["xppg"], difference=r["diff"]) for r in rs]
        return {**base, "window": f"weeks {seg['first_week']}-{seg['week']}", "scoring": "PPR",
                "items": [dict(group="buy low (scoring less than their usage says)", players=rows(seg["buy"])),
                          dict(group="sell high (scoring more than their usage says)", players=rows(seg["sell"]))]}
    if k == "matchups":
        def rows(rs):
            return [dict(team=nick(r["team"]), opponent=nick(r["opp"]), vegas_implied_points=r["implied"]) for r in rs]
        return {**base, "next_week": seg["next_week"],
                "items": [dict(group="best matchups", teams=rows(seg["best"])), dict(group="worst matchups", teams=rows(seg["worst"]))]}
    return base


def n_items(seg):
    return {"open": 1, "headlines": len(seg.get("items", [])), "story": 3, "standouts": 3, "trends": 2, "fantasy": 2,
            "matchups": 2, "outro": 0}[seg["kind"]]


WORDS = {"open": 70, "headlines": 220, "story": 180, "standouts": 200, "trends": 150, "fantasy": 180, "matchups": 120, "outro": 35}

GUIDE = {
    "open": "The video starts cold on this segment, no intro. Item 1: start with the winner's full name as its own "
            "sentence, then his fantasy points vs expected and why that's absurd, then the next two best games. The lead is empty. "
            "Close: one line teeing up the rest of the week.",
    "headlines": "One item per headline, in order. Each item: the tag, the result (teams, score), what Vegas expected, and why it "
                 "matters. Lead: one short line. Close: how many games were decided by 3 or less.",
    "story": "Item 1: what the chart shows (who qualifies, the axes) and that most of the league is clustered, naming the middle "
             "players. Item 2: the leader, his EPA and his other rate, and his lead if there's a gap. Item 3: how he ranks against "
             "every season since the first season through the same week, naming 2-3 history players with their seasons.",
    "standouts": "Item 1 quarterbacks, item 2 running backs, item 3 pass catchers: name the top 3-4 with their numbers, plus one "
                 "takeaway each.",
    "trends": "Item 1: the QBs rising most (before vs last 4 weeks). Item 2: the QBs falling most. Say what it could mean, hedged.",
    "fantasy": "Item 1: buy-low players (usage says they should score more). Item 2: sell-high players (scoring above their "
               "usage). Hedged advice, no betting talk.",
    "matchups": "Item 1: the offenses Vegas expects to score the most next week, as good fantasy spots. Item 2: the ones expected "
                "to score least. Say it's based on betting lines, but give no betting advice.",
    "outro": "Lead only: a 1-2 sentence recap of the week's theme, then ask people to subscribe for this every Tuesday. No items.",
}

PROMPT = """You write narration for "{channel}", a faceless NFL stats YouTube channel. This is one segment of a
10-minute weekly episode, "Week {week} by the Numbers". The narrator is a confident sports guy talking to a friend:
punchy, a little funny, never cringe. Write for the ear: short sentences, contractions, a few natural openers
("Look,", "Now,", "And get this:"), "..." before a big number.

SEGMENT: {title}
WHAT TO SAY: {guide}
FACTS (the only numbers and players you may mention):
{facts}

Return JSON only: {{"lead": [chunks], "items": [[chunks], ...exactly {n} lists...], "close": [chunks]}}
Each chunk is {{"cap": "caption text", "say": "spoken words"}}. Captions are subtitles: 2-7 words, <= 40 characters,
numerals allowed (47.7, 39-38, +0.29). "say" is exactly what's spoken for that chunk, with ALL numbers as words
("forty-seven point seven", "thirty-nine to thirty-eight"); no digits in "say". About {words} spoken words in total.
Use team nicknames as given (say "Niners" for the 49ers). Records are "since {first_season}", never "ever". Only players named in FACTS.
"""


def allowed(fx, ep):
    txt = json.dumps(fx)
    nums = set()
    for m in re.findall(r"-?\d+(?:\.\d+)?", txt):
        v = abs(float(m))
        nums.update({m, m.lstrip("-"), f"{v:g}", f"{v:.1f}", f"{v:.2f}", str(round(v)), f"{v:.2f}".lstrip("0"), f"{v:.1f}".lstrip("0")})
    nums.update(str(x) for x in (ep["season"], ep["week"], ep["week"] + 1, ep["week"] - 1, ep["first_season"],
                                 ep["season"] - ep["first_season"] + 1, 1, 2, 3, 4, 5, 10))
    names = set(re.findall(r"[A-Z][a-zA-Z'\-]+", txt))
    return nums, names


def validate(sc, seg, ep, known):
    errs = []
    fx = facts(seg, ep)
    nums, names = allowed(fx, ep)
    if seg["kind"] == "story":
        nums |= {str(x) for x in ST.allowed_numbers(seg["story"])}
    n = n_items(seg)
    items = sc.get("items", [])
    if len(items) != n:
        errs.append(f"need exactly {n} items, got {len(items)}")
    words = 0
    for part in [sc.get("lead", [])] + list(items) + [sc.get("close", [])]:
        for ch in part:
            cap, say = str(ch.get("cap", "")), str(ch.get("say", ""))
            if not cap or not say:
                errs.append("empty chunk")
            if len(cap) > 44:
                errs.append(f"caption too long: {cap}")
            if re.search(r"\d", say):
                errs.append(f"digits in spoken text: {say}")
            words += len(say.split())
            for m in WR.NUM.findall(cap):
                t = m.lstrip("'")
                if t not in nums and t.lstrip(".") not in nums and ("0" + t) not in nums:
                    errs.append(f"number not in facts: {m} in '{cap}'")
            for tok in re.findall(r"[A-Z][a-zA-Z'\-]+", cap):
                if tok in known and tok not in names and tok not in NOT_NAMES:
                    errs.append(f"player not in facts: {tok}")
    target = WORDS[seg["kind"]]
    if not (0.5 * target <= words <= 1.8 * target):
        errs.append(f"length {words} words (want about {target})")
    return errs


# ------------------------------------------------------------------ templates
def _c(cap, say=None):
    return {"cap": cap, "say": say or cap}


def template(seg, ep):
    k, r = seg["kind"], random.Random(f"{ep['id']}-{seg['kind']}")
    W = ep["week"]
    if k == "open":
        w, t5 = seg["winner"], seg["top5"]
        items = [_c(f"{w['name']}."), _c(f"{num_cap(w['pts'])} fantasy points.", f"{say_num(w['pts'])} fantasy points."),
                 _c(f"His usage said {num_cap(w['exp'])}.", f"Based on his usage, he should've had {say_num(w['exp'])}."),
                 _c(f"He beat that by {num_cap(w['beat_by'])}.", f"He beat that by {say_num(w['beat_by'])}."),
                 _c("Look, that's not a typo.")]
        if len(t5) >= 3:
            items += [_c("Next best this week:"),
                      _c(f"{t5[1]['name']}, {num_cap(t5[1]['pts'])}.", f"{t5[1]['name']}, with {say_num(t5[1]['pts'])}."),
                      _c(f"Then {t5[2]['name']}, {num_cap(t5[2]['pts'])}.", f"Then {t5[2]['name']}, {say_num(t5[2]['pts'])}.")]
        return {"lead": [], "items": [items],
                "close": [_c(f"Now, the rest of Week {W}.", f"Now, let's get into the rest of week {WR._w(W)}.")]}
    if k == "headlines":
        items = []
        for i in seg["items"]:
            sc = f"{i['w_score']}-{i['l_score']}"
            ss = f"{WR._w(i['w_score'])} to {WR._w(i['l_score'])}"
            ch = [_c(f"{i['tag'].title()}.", f"{i['tag'].lower().replace('-', ' ').capitalize()}."),
                  _c(f"{nick(i['winner'])} over the {nick(i['loser'])},", f"The {nick(i['winner'])} over the {nick(i['loser'])},"),
                  _c(f"{sc}.", f"{ss}.")]
            fav, fb = nick(i["fav"]), i["fav_by"]
            if i["tag"] == "BIGGEST UPSET":
                ch += [_c(f"Vegas had the {fav} by {num_cap(fb)}.", f"Vegas had the {fav} by {say_num(fb)}."),
                       _c("Didn't matter."), _c(f"Biggest upset of Week {W}.", f"Biggest upset of week {WR._w(W)}."),
                       _c(f"{nick(i['loser'])} fans, look away.")]
            elif i["tag"] == "BLOWOUT":
                ch += [_c(f"A {i['margin']}-point beatdown.", f"A {WR._w(i['margin'])}-point beatdown."),
                       _c(f"The line was only {num_cap(fb)}.", f"The line was only {say_num(fb)}."), _c("This one wasn't close."),
                       _c(f"The {nick(i['loser'])} scored {i['l_score']}.", f"The {nick(i['loser'])} scored {WR._w(i['l_score'])}."),
                       _c("All day.")]
            elif i["tag"] == "SHOOTOUT":
                ch += [_c(f"{i['total']} total points.", f"{WR._w(i['total'])} total points."),
                       _c(f"Vegas set it at {num_cap(i['total_line'])}.", f"Vegas set the total at {say_num(i['total_line'])}."),
                       _c(f"They cleared it by {num_cap(i['over_by'])}.", f"They cleared it by {say_num(i['over_by'])}."),
                       _c("Defense optional."), _c("Fantasy managers? Thrilled.")]
            else:
                ch += [_c(f"Decided by {i['margin']}.", f"Decided by {WR._w(i['margin'])}."),
                       _c(f"Vegas had the {fav} by {num_cap(fb)}.", f"Vegas had the {fav} by {say_num(fb)}."),
                       _c("Right down to the wire."), _c("This is why you watch to the end.")]
            items.append(ch)
        return {"lead": [_c("Let's hit the headlines.")], "items": items,
                "close": [_c(f"{seg['close_games']} of {seg['n_games']} games", f"{WR._w(seg['close_games'])} of {WR._w(seg['n_games'])} games"),
                          _c("were decided by 3 or less.", "were decided by three or less.")]}
    if k == "story":
        b = WR.template_script(seg["story"], seed=ep["id"], all_beats=True)["beats"]
        flat = lambda *names: [ch for nm in names for ch in b.get(nm, [])]
        return {"lead": [], "items": [flat("axes", "axes_x", "axes_y", "dots", "dots_names"), flat("leader", "leader_stats", "gap"),
                                      flat("history", "history_top", "history_names", "history_rank")], "close": []}
    if k == "standouts":
        items = []
        for g in seg["groups"]:
            ch = [_c(f"{g['label'].title()}.")]
            for j, row in enumerate(g["rows"]):
                if g["metric"] == "epa":
                    ch.append(_c(f"{row['name']}: {num_cap(row['epa'])} EPA", f"{row['name']}, {say_num(row['epa'])} E P A"))
                    ch.append(_c(f"on {row['plays']} plays.", f"on {WR._w(row['plays'])} plays."))
                else:
                    ch.append(_c(f"{row['name']}: {row['yds']} yards", f"{row['name']}, {WR._w(row['yds'])} yards"))
                    ch.append(_c(f"on {row['plays']} targets.", f"on {WR._w(row['plays'])} targets."))
                if j == 0:
                    ch.append(_c(r.choice(["Nobody else was close.", "That's the top of the week.", "Best in the league this week."])))
            items.append(ch)
        return {"lead": [_c("So what did we learn this week?"), _c("Here are the standouts.")], "items": items,
                "close": [_c("One week doesn't make a season,"), _c("but those are loud numbers.")]}
    if k == "trends":
        def lines(rs, word, tail):
            out = [_c(f"{word}.")]
            for row in rs:
                out.append(_c(f"{row['name']}: {row['before']:+.2f} to {row['after']:+.2f}.",
                              f"{row['name']}, from {say_num(row['before'])} to {say_num(row['after'])}."))
            return out + [_c(t) for t in tail]
        return {"lead": [_c("Now the trends."), _c("Forget one week."), _c("Who's actually changing?"),
                         _c("EPA per dropback,", "E P A per dropback,"),
                         _c(f"Weeks 1 to {seg['split_week'] - 1}", f"weeks one through {WR._w(seg['split_week'] - 1)}"),
                         _c("versus the last 4 weeks.", "versus the last four weeks.")],
                "items": [lines(seg["risers"], "Who's heating up", ["That's a real jump."]),
                          lines(seg["fallers"], "Who's cooling off", ["Somebody check on these guys."])],
                "close": [_c("Hot streaks end. So do slumps."), _c("But this is where it's heading.")]}
    if k == "fantasy":
        def lines(rs, head, tail):
            out = [_c(head)]
            for row in rs:
                out.append(_c(f"{row['name']}: {num_cap(row['ppg'])} a game,", f"{row['name']}, {say_num(row['ppg'])} a game,"))
                out.append(_c(f"usage says {num_cap(row['xppg'])}.", f"usage says {say_num(row['xppg'])}."))
            return out + [_c(t) for t in tail]
        return {"lead": [_c("Fantasy time."), _c("Last 4 weeks, PPR scoring,", "Last four weeks, P P R scoring,"),
                         _c("actual points versus expected."), _c("Expected points come from usage:"),
                         _c("targets, carries,"), _c("and where on the field they happen."),
                         _c("Score way under that, and you're due."), _c("Way over, and you're running hot.")],
                "items": [lines(seg["buy"], "Buy low.", ["The touches are there.", "The points should follow."]),
                          lines(seg["sell"], "Sell high.", ["Great run.", "See what someone will give you."])],
                "close": [_c("Usage wins in the long run.")]}
    if k == "matchups":
        def lines(rs, head):
            out = [_c(head)]
            for row in rs:
                out.append(_c(f"{nick(row['team'])} vs {nick(row['opp'])}: {num_cap(row['implied'])}.",
                              f"The {nick(row['team'])} against the {nick(row['opp'])}, {say_num(row['implied'])}."))
            return out
        return {"lead": [_c(f"Looking ahead to Week {seg['next_week']},", f"Looking ahead to week {WR._w(seg['next_week'])},"),
                         _c("here's how many points"), _c("Vegas expects each offense to score."),
                         _c("That number comes from the spread"), _c("and the over-under.")],
                "items": [lines(seg["best"], "Start your guys here."), lines(seg["worst"], "Maybe not here.")],
                "close": [_c("That's context, not betting advice.")]}
    return {"lead": [_c(f"That's Week {W} by the numbers.", f"That's week {WR._w(W)} by the numbers."),
                     _c("New episode every Tuesday,"), _c("and new charts all week."), _c("Subscribe so you don't miss them.")],
            "items": [], "close": []}


# ------------------------------------------------------------------ AI + fallback
AI_BUDGET = float(__import__("os").environ.get("EPISODE_AI_MINUTES", "15")) * 60   # then templates for the rest


def write_segment(seg, ep, known, log=print, use_ai=True):
    k = seg["kind"]
    fx = facts(seg, ep)
    prompt = PROMPT.format(channel=C.CHANNEL_NAME, week=ep["week"], title=chapter_title(seg), guide=GUIDE[k],
                           facts=json.dumps(fx, indent=1), n=n_items(seg), words=WORDS[k], first_season=ep["first_season"])
    for attempt in range(2 if use_ai else 0):
        try:
            text, src = WR.ai_draft(prompt)
            sc = json.loads(re.search(r"\{.*\}", text, re.S).group(0))
            sc = fix_say({"lead": sc.get("lead", []), "items": sc.get("items", []), "close": sc.get("close", [])})
            errs = validate(sc, seg, ep, known)
            if not errs:
                return sc, src
            log(f"  {k}: AI draft rejected: {errs[:4]}")
            prompt += "\n\nYour previous draft was rejected for: " + "; ".join(errs[:8]) + ". Fix these."
        except Exception as e:
            log(f"  {k}: AI writer unavailable: {e}")
            break
    sc = fix_say(template(seg, ep))
    errs = validate(sc, seg, ep, known)
    if errs:
        log(f"  {k}: template warnings: {errs[:4]}")
    return sc, "template"


def write_episode(ep, known, log=print):
    out, t0 = [], time.time()
    for seg in ep["segments"]:
        use_ai = time.time() - t0 < AI_BUDGET
        if not use_ai:
            log(f"  {seg['kind']}: AI time budget used up, using the template")
        sc, src = write_segment(seg, ep, known, log, use_ai)
        if seg["kind"] == "open" and C.CATCHPHRASES and C.OPENER:
            sc["lead"] = [{"cap": a, "say": b} for a, b in C.CATCH_INTRO] + sc["lead"]
        if seg["kind"] == "outro" and C.CATCHPHRASES:
            sc["close"] = sc.get("close", []) + [{"cap": a, "say": b} for a, b in C.CATCH_OUTROS[0]]
        out.append(dict(kind=seg["kind"], script=sc, writer=src))
        log(f"  {seg['kind']}: {src}")
        time.sleep(4)   # stay under the free tier's requests-per-minute limit
    return out


def title_and_description(ep, chapters):
    """Curiosity title + description with YouTube chapters (first at 0:00)."""
    W = ep["week"]
    segs = {s["kind"]: s for s in ep["segments"]}
    r = random.Random(ep["id"])
    opts = [f"NFL Week {W} by the Numbers: the stats nobody is talking about",
            f"NFL Week {W} by the Numbers (one of these is insane)"]
    if "open" in segs:
        opts.append(f"NFL Week {W} by the Numbers: {segs['open']['winner']['pts']:g} points?!")
    if "headlines" in segs and segs["headlines"]["items"] and segs["headlines"]["items"][0]["tag"] == "BIGGEST UPSET":
        u = segs["headlines"]["items"][0]
        opts.append(f"NFL Week {W} by the Numbers: nobody saw the {nick(u['winner'])} coming")
    title = r.choice(opts)
    lines = [f"Every Tuesday: the NFL week in charts. Week {W} of the {ep['season']} season.", "", "Chapters:"]
    for t, name in chapters:
        m, s = divmod(int(t), 60)
        lines.append(f"{m}:{s:02d} {name}")
    lines += ["", "Data: nflverse play-by-play and ffverse ffopportunity (PPR). Betting lines are for context only.",
              "Narration is AI-generated.", "", f"#NFL #NFLWeek{W} #FantasyFootball #NFLstats"]
    return title[:100], "\n".join(lines)
