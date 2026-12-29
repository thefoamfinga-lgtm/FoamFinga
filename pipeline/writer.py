"""Write the narration. An AI model drafts it from the story facts; a deterministic checker
rejects any number or player name that isn't in the facts. If the AI fails twice (or no key
is set) a built-in template writes it instead, so a run never fails for lack of a script."""
import json, os, random, re, time, urllib.error, urllib.request
from num2words import num2words
from . import config as C, stories as ST

BEATS = ["catch_intro", "hook", "axes", "axes_x", "axes_y", "dots", "dots_names", "leader", "leader_stats",
         "gap", "history", "history_top", "history_names", "history_rank", "outro", "outro_cta", "catch_outro"]
CODE_BEATS = {"catch_intro", "catch_outro"}   # added by add_catchphrases(), not written by the AI


def add_catchphrases(script, seed=None):
    """Closing catchphrase only. The opener ("...Foam Finga goes to...") was dropped 12/4 at the user's request:
    videos start straight on the data."""
    if C.CATCHPHRASES:
        rr = random.Random(seed)
        outro = rr.choice(C.CATCH_OUTROS)
        if C.OPENER:
            script["beats"]["catch_intro"] = [{"cap": a, "say": b} for a, b in rr.choice(C.CATCH_INTROS)]
        script["beats"]["catch_outro"] = [{"cap": a, "say": b} for a, b in outro]
        script["beats"] = {b: script["beats"][b] for b in BEATS if b in script["beats"]}
    return script


# number words a caption shouldn't spell out ("one" and "first"/"second" are left alone: "the one guy", "a second")
SPELLED = re.compile(r"\b(?:two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|"
                     r"seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|"
                     r"third|fourth|fifth|sixth|seventh|eighth|ninth|tenth)\b", re.I)


SPORTS_TERMS = re.compile(r"\b\w+-(?:down|downs|quarter|point|pointer|pointers|man|on-one)\b|\bfrom three\b|"
                          r"\bthree and d\b|\bthrees\b", re.I)     # "third-down", "three-point", "from three" are fine


# ---------------------------------------------------------------- number words
def _w(n):
    return num2words(n).replace(" and ", " ").replace(",", "")

def say_x(v):
    s = f"{abs(v):.2f}"
    whole, frac = s.split(".")
    words = ("" if whole == "0" else _w(int(whole)) + " ") + "point " + " ".join(_w(int(c)) for c in frac)
    return ("minus " if v < 0 else "") + words

def say_pct(v):
    p = round(v * 100, 1)
    whole, frac = int(p), round((p - int(p)) * 10)
    if frac == 0:
        return f"{_w(whole)} percent"
    if frac == 5:
        return f"{_w(whole)} and a half percent"
    return f"{_w(whole)} point {_w(frac)} percent"

def say_num1(v):
    whole, frac = f"{abs(v):.1f}".split(".")
    words = _w(int(whole)) + ("" if frac == "0" else f" point {_w(int(frac))}")
    return ("minus " if v < 0 else "") + words

def say_val(kind, v):
    return say_x(v) if kind == "epa" else say_pct(v) if kind == "pct" else say_num1(v)

def prof(s):
    """Sport fields with NFL defaults, so stories made before multi-sport still work."""
    return {**ST.SPORT["nfl"], **ST.week_period(s["week"]), "x_short": "EPA", "x_per": f"per {s['noun']}",
            "x_axis": f"more points added per {s['noun'].split()[-1]}", "hist_say": None, "season_label": str(s["season"]), **s}

def say_ord(n):
    return num2words(n, to="ordinal")

def say_year(y):
    return num2words(y, to="year")

def say_yy(y):
    """'05 -> "oh-five"; '20 -> "twenty-twenty" (a bare "twenty" sounds like a number, not a year)."""
    if y % 100 < 10:
        return f"oh-{_w(y % 100)}"
    return f"twenty-{_w(y % 100)}" if y % 10 == 0 else _w(y % 100)


# ---------------------------------------------------------------- template writer
# Names casual fans know on sight; only these go in "Not X. Not Y. Him." titles.
STARS = {"Brady", "Brees", "Manning", "Rodgers", "Mahomes", "Favre", "Allen", "Jackson", "Burrow", "Herbert", "Wilson",
         "Rivers", "Roethlisberger", "Ryan", "Stafford", "Romo", "Vick", "Newton", "Hurts", "Prescott", "Purdy", "Stroud",
         "Henry", "McCaffrey", "Barkley", "Peterson", "Tomlinson", "Faulk", "Lynch", "Gurley", "Taylor", "Chubb", "Gibbs",
         "Kelce", "Gronkowski", "Moss", "Rice", "Johnson", "Jefferson", "Chase", "Hill", "Adams", "Kupp", "Lamb", "Fitzgerald"}

def _art(metric):
    """'a ' before a rate, percentage or ratio ('a 64% success rate'); nothing before 'true shooting'."""
    return "a " if metric.split()[-1] in ("rate", "percentage", "ratio") else ""


def template_script(s, seed=None, all_beats=False):
    """Fallback script (used when the AI is unavailable). Every beat has several phrasings and some beats are
    optional, picked at random per story, so back-to-back videos don't read like the same form letter."""
    s = prof(s)
    r = random.Random(seed or s["id"])

    def pick(opts):
        """Random phrasing. The weekly episode (all_beats) needs length, so it picks from the wordier half."""
        if all_beats and opts and isinstance(opts[0], list) and opts[0] and isinstance(opts[0][0], dict):
            opts = sorted(opts, key=lambda o: -sum(len(ch["say"].split()) for ch in o))[:max(1, (len(opts) + 1) // 2)]
        return r.choice(opts)
    lg = s["league"]
    L, S2, H = s["leader"], s["second"], s["history"]
    name, noun, metric = L["name"], s["noun"], (s["y_name"] if s["hook"] == "y" else s["x_name"])
    full = f"{L['first']} {name}" if L.get("first") else name
    best = min(L["rank_x"], L["rank_y"])
    other_rank = L["rank_x"] if s["hook"] == "y" else L["rank_y"]
    other_name = s["x_name"] if s["hook"] == "y" else s["y_name"]
    yy = lambda h: (f"'{h['season'] % 100:02d}", say_yy(h["season"]))
    c = lambda cap, say=None: {"cap": cap, "say": say or cap}
    nouns, years, first, n_hist = s["nouns"], s["years"], s["first_season"], s["n_hist"]
    F, Fs = str(first), say_year(first)                 # "2004" / "two thousand and four"
    Y, Ys = f"{years} years", f"{_w(years)} years"
    tied = s.get("tied", False)
    nba = s["x_kind"] != "epa"
    field = "the country" if s["sport"] == "cfb" else "the league"
    rk, rks = f"#{best}", f"number {_w(best)}"
    b = {}

    # ---- hook: the video starts cold here, so it opens on the leader's full name and goes straight to the stat
    if best == 1 and tied:
        opts = [[c("He's tied for"), c(f"the best {metric}"), c(f"on {nouns}"), c(f"in {Y}", f"in {Ys}"), c(f"of {lg} data.")],
                [c(f"Tied for #1 since {F}", f"Tied for number one since {Fs}"), c(f"in {metric}.")]]
    elif best == 1 and nba:
        opts = [[c(f"His {metric}?"), c(f"Best start in {Y}", f"Best start in {Ys}"), c(f"of {lg} data.")],
                [c(f"Nobody since {F}", f"Nobody since {Fs}"), c(f"has started a season"), c(f"with a better {metric}.")],
                [c(f"Best {metric} start"), c(f"since {F}.", f"since {Fs}."), c("Period.")]]
    elif best == 1:
        opts = [[c(pick(["He's putting up", "He's having"])), c(f"the best {metric}"), c(f"on {nouns}"), c(f"in {Y}", f"in {Ys}"), c(f"of {lg} data.")],
                [c(f"Nobody in {Y}", f"Nobody in {Ys}"), c(f"has a better {metric}"), c(f"on {nouns}.")],
                [c(f"{Y} of {lg} data.", f"{Ys.capitalize()} of {lg} data."), c("Nobody's been better"), c(f"on {nouns}.")],
                [c(f"Best {metric}"), c(f"on {nouns}"), c(f"since {F}.", f"since {Fs}."), c("Not close, either.")]]
    elif s["gap"]:
        opts = [[c(pick(["He's lapping the league", "He's in a tier of his own"])), c(f"on {nouns}."),
                 c(pick(["And look, it's not close.", "And it's not even close."]))],
                [c(f"On {nouns},"), c("he's playing"), c("a different sport.")],
                [c("Look at the gap"), c("between him"), c(f"and everybody else on {nouns}.")],
                [c("There's him..."), c("and then there's"), c(f"everybody else on {nouns}.")]]
    elif nba:
        opts = [[c(f"His {metric}"), c(f"is the {rk} start", f"is the {say_ord(best)}-best start"), c(f"in {Y}", f"in {Ys}"), c(f"of {lg} data.")],
                [c(f"{rk} of {n_hist}.", f"{rks.capitalize()} of {_w(n_hist)}."), c(f"That's his {metric}"), c("against every start"), c(f"since {F}.", f"since {Fs}.")],
                [c(f"Only {best - 1} starts since {F}" if best > 2 else f"One start since {F}",
                   f"Only {_w(best - 1)} starts since {Fs}" if best > 2 else f"One start since {Fs}"),
                 c(f"beat his {metric}." if best > 2 else f"beats his {metric}.")]]
    else:
        opts = [[c("He's having"), c(f"the {rk} {metric}", f"the {rks} {metric}"), c(f"on {nouns}"), c(f"in {Y}", f"in {Ys}"), c(f"of {lg} data.")],
                [c(f"Only {best - 1} seasons since {F}" if best > 2 else f"One season since {F}",
                   f"Only {_w(best - 1)} seasons since {Fs}" if best > 2 else f"One season since {Fs}"),
                 c(f"beat what he's doing" if best > 2 else "beats what he's doing"), c(f"on {nouns}.")],
                [c(f"{rk} out of {n_hist} seasons.", f"{rks.capitalize()} out of {_w(n_hist)} seasons."), c("That's where he sits"), c(f"on {nouns}.")]]
    b["hook"] = [c(f"{full}.")] + pick(opts)
    if best == 1:
        heads = [[f"{name.upper()}'S {s['short']}", f"TIED FOR #1 IN {years} YEARS" if tied else f"IS #1 IN {years} YEARS"],
                 [f"NOBODY SINCE {first}", f"DOES THIS LIKE {name.upper()}"] if not tied else None]
    elif s["gap"]:
        heads = [[f"{name.upper()} IS LAPPING", f"THE {s['league_cap']} {s['phrase']}"],
                 [f"{name.upper()} VS.", "EVERYBODY ELSE"]]
    else:
        heads = [[f"{name.upper()}'S {s['short']}", f"IS #{best} IN {years} YEARS"],
                 [f"{name.upper()}: #{best}", f"OF {n_hist} SINCE {first}"]]
    heads = [h for h in heads if h and all(len(x) <= 24 for x in h)]
    head = pick(heads) if heads else [name.upper(), f"IS #{best} SINCE {first}"]

    # ---- the chart
    sing = s["subject"][:-1] if s["subject"].endswith("s") else s["subject"]
    mn, mns = f"{s['min_att']}+ {s['count']}", f"at least {_w(s['min_att'])} {s['count']}"
    q = [c(s["qual"], s["qual_say"])] if s["qual"] else []
    stop = [c(s["qual"] + ".", s["qual_say"] + ".")] if s["qual"] else []          # same, ending the sentence
    b["axes"] = pick([
        [c(f"Here's every {sing}"), c(f"with {mn}", f"with {mns}")] + q + [c("this season.")],
        [c(f"Every {sing}"), c(f"with {mn}", f"with {mns}")] + q + [c("on one chart.")],
        [c(f"This is every {sing}"), c(f"with {mn}", f"with {mns}")] + q + [c("so far.")],
        [c(f"{s['n_qual']} {s['subject']}", f"{_w(s['n_qual']).capitalize()} {s['subject']}")] +
        ([c(f"with {mn}", f"with {mns}")] + stop if stop else [c(f"with {mn}.", f"with {mns}.")]) + [c("Here they all are.")],
    ])
    if s["x_kind"] == "epa":
        per = noun.split()[-1]
        b["axes_x"] = pick([[c("Further right"), c("= more points", "means more points"), c(f"added per {per}.")],
                            [c("Left to right:"), c(f"points added per {per}.")],
                            [c("The further right,"), c("the more points"), c(f"he adds per {per}.")],
                            [c("Across the bottom:"), c(f"points added every {per}.")]])
    else:
        xa = s["x_axis"]
        b["axes_x"] = pick([[c("Further right"), c(f"= {xa}.", f"means {xa}.")],
                            [c("Left to right:"), c(f"{s['x_name']}.")],
                            [c("Across the bottom:"), c(f"{s['x_name']}.")]])
    yn = s["y_name"]
    more = "more" if "per game" in yn else f"{_art(yn)}better"
    b["axes_y"] = pick([[c("Higher"), c(f"= {more.replace('a better', 'better')} {yn}.", f"means {more} {yn}.")],
                        [c("Bottom to top:"), c(f"{yn}.")],
                        [c("Up the side:"), c(f"{yn}.")]])
    b["dots"] = pick([[c(f"Most of {field}"), c(pick(["lives in this cluster.", "sits right here."]))],
                      [c("Most guys land"), c("somewhere in this pile.")],
                      [c("This big cluster?"), c("That's normal.")],
                      [c("Here's the crowd.")]])
    m = s["middle"]
    if all_beats or r.random() < 0.75:                    # sometimes skip naming the middle of the pack
        b["dots_names"] = pick([[c(f"{m[0]}, {m[1]}, {m[2]},"), c("all in the middle"), c("of the pack.")],
                                [c(f"That's {m[0]},"), c(f"{m[1]} and {m[2]}."), c("Solid. Normal.")],
                                [c(f"{m[0]}. {m[1]}. {m[2]}."), c("Middle of the road.")],
                                [c("You'll find"), c(f"{m[0]}, {m[1]}"), c(f"and {m[2]} in there.")]])
    b["leader"] = pick([[c("And then..."), c(f"there's {name}.")],
                        [c("And way out here..."), c(f"{name}.")],
                        [c("Now look up here."), c(f"That's {name}.")],
                        [c("Then you find"), c(f"{name}.")]])
    xs = (c(f"{ST.fmt_x(L['x'], s)} EPA", f"{say_x(L['x'])} expected points added") if s["x_kind"] == "epa" else
          c(f"{ST.fmt_x(L['x'], s)} {s['x_short'].rstrip('%')}", f"{say_val(s['x_kind'], L['x'])} {s['x_say']}"))
    art = _art(s["y_name"]) if s["y_kind"] == "pct" and not s.get("y_stat") else ""
    yv = c(f"{art}{ST.fmt_y(L['y'], s)}", f"{art}{say_val(s['y_kind'], L['y'])}")
    ytail = c(f"{s.get('y_stat') or s['y_name']}.")
    with_y = lambda pre: c(f"{pre}{yv['cap']}", f"{pre}{yv['say']}")
    if s["x_kind"] == "epa":
        b["leader_stats"] = pick([[xs, c(f"on every {noun},"), with_y("and "), ytail],
                                  [c("That's"), xs, c(f"per {noun.split()[-1]},"), with_y("with "), ytail],
                                  [xs, c(f"a {noun.split()[-1]},"), with_y("plus "), ytail]])
    else:
        b["leader_stats"] = pick([[xs, with_y("and "), ytail],
                                  [c("That's"), xs, with_y("with "), ytail],
                                  [xs, c("to go with"), yv, ytail]])
    if s["gap"]:
        G = s["gap"]
        b["gap"] = pick([[c("His lead over #2,", "His lead over number two,"), c(f"{S2['name']},"), c("is bigger than"),
                          c(f"the gap from {S2['name']}"), c(f"to #{G['k']}.", f"to number {_w(G['k'])}.")],
                         [c(f"{S2['name']} is second."), c(f"From {name} to {S2['name']}?"), c("Bigger gap than"),
                          c(f"{S2['name']} to #{G['k']}.", f"{S2['name']} to number {_w(G['k'])}.")],
                         [c("The space between him"), c("and #2", "and number two"), c("is bigger than #2", "is bigger than number two"),
                          c(f"to #{G['k']}.", f"to number {_w(G['k'])}.")]])

    # ---- history
    if s["week_based"]:
        per_c, per_s = f"the first {s['week']} weeks", f"the first {_w(s['week'])} weeks"
    else:
        per_c, per_s = s["hist_cap"], (s["hist_say"] or s["hist_cap"])
    nn = c(f"{n_hist} seasons.", f"{_w(n_hist)} seasons.")
    b["history"] = pick([[c("So we went back"), c(f"to {F}", f"to {Fs},"), c(f"and pulled {per_c}" if s["week_based"] else "and pulled every season",
                                                                           f"and pulled {per_s}" if s["week_based"] else "and pulled every season"),
                          c("of every season." if s["week_based"] else per_c + ".", "of every season." if s["week_based"] else per_s + "."), nn],
                         [c("How rare is this?"), c("We checked every season"), c(f"since {F},", f"since {Fs},"),
                          c(f"{per_c}." if s["week_based"] else per_c + ".", f"{per_s}." if s["week_based"] else per_s + "."), nn],
                         [c("Now the fun part."), c(f"Every season since {F}", f"Every season since {Fs}"),
                          c(f"through {per_c}." if s["week_based"] else per_c + ".", f"through {per_s}." if s["week_based"] else per_s + "."), nn]])
    others = [h for h in H if not h["is_leader"]]
    if best == 1:
        b["history_top"] = pick([[c("Nobody"), c(f"has a better {metric}"), c(f"than {name}"), c("right now.")],
                                 [c(f"{name} is #1.", f"{name} is number one."), c("Nobody's touched it.")],
                                 [c("Top of the list?"), c(f"{name}.")]])
        picks = others[:3]
        def pre(i, h):
            if h.get("tied_with_leader"):
                return "Tied with"
            return "Not even" if i == len(picks) - 1 else "Not"
        if r.random() < 0.6 or any(h.get("tied_with_leader") for h in picks):
            b["history_names"] = [c(f"{pre(i, h)} {h['name']} in {yy(h)[0]}.", f"{pre(i, h)} {h['name']} in {yy(h)[1]}.")
                                  for i, h in enumerate(picks)]
        else:
            last = lambda i: "and " if i == len(picks) - 1 and i > 0 else ""
            b["history_names"] = [c("Ahead of")] + [c(f"{last(i)}{h['name']} in {yy(h)[0]}" + ("," if i < len(picks) - 1 else "."),
                                                    f"{last(i)}{h['name']} in {yy(h)[1]}" + ("," if i < len(picks) - 1 else "."))
                                                  for i, h in enumerate(picks)]
    else:
        b["history_top"] = pick([[c(f"{name} ranks"), c(f"{rk} in {metric}.", f"{rks} in {metric}.")],
                                 [c(f"{name} comes in"), c(f"at {rk}.", f"at {rks}.")],
                                 [c(f"{rk}.", f"{rks.capitalize()}."), c(f"That's {name}.")]])
        ahead = [h for h in others if h["rank"] < best][:2]
        more_ = best - 1 > len(ahead)
        end = lambda i: "," if (i < len(ahead) - 1 or more_) else "."
        names = [c(f"{h['name']} in {yy(h)[0]}" + end(i), f"{h['name']} in {yy(h)[1]}" + end(i)) for i, h in enumerate(ahead)]
        lead_in = pick([c("Only behind"), c("The only guys ahead:") if len(ahead) > 1 else c("Only behind"), c("Behind just")])
        b["history_names"] = [lead_in] + names + ([c("and a few others.")] if more_ else [])
    if other_rank <= 100 and (all_beats or r.random() < 0.7):   # a rank like 1,214th adds nothing; skipped sometimes anyway
        b["history_rank"] = pick([[c(f"In {other_name},"), c(f"he ranks {other_rank}{_sfx(other_rank)}.", f"he ranks {say_ord(other_rank)}.")],
                                  [c(f"And in {other_name}?"), c(f"{other_rank}{_sfx(other_rank)}.", f"{say_ord(other_rank).capitalize()}.")],
                                  [c(f"He's also {other_rank}{_sfx(other_rank)}", f"He's also {say_ord(other_rank)}"), c(f"in {other_name}.")]])
    b["outro"] = pick(outros(s, L, best, metric, name, others, c, yy))
    b["outro_cta"] = pick([[c("Follow for"), c("a new chart every day.")],
                           [c("New chart every day."), c("Follow.")],
                           [c("Follow for"), c("tomorrow's chart.")],
                           [c("More tomorrow."), c("Follow so you don't miss it.")]])

    # ---- title
    who = {"passer": "this QB", "rusher": "this ball carrier" if s["sport"] == "cfb" else "this running back", "receiver": "this receiver", "scorer": "this scorer",
           "shooter": "this shooter", "passer_nba": "this point guard", "defender": "this defender",
           "rebounder": "this rebounder", "allaround": "this guy"}.get(s["unit"], "this guy")
    legends = [h["name"] for h in others if h["rank"] > best]
    if best == 1 and not tied:
        options = [f"Nobody in {years} years has done what {who} is doing",
                   f"One dot on this chart is breaking the {lg}",
                   f"{name} is doing something nobody has done since {first}",
                   f"The best {s['short'].lower()} since {first} isn't who you think" if not nba else f"This {s['short'].lower()} start hasn't happened since {first}",
                   f"{years} years of data and nobody's done this"]
        stars = list(dict.fromkeys(n for n in legends if n in STARS))[:2]
        if len(stars) == 2:
            options.append(f"Not {stars[0]}. Not {stars[1]}. Him.")
    elif best == 1:
        options = [f"Only one other season since {first} looks like this",
                   f"{name} just matched a {years}-year-old record"]
    elif s["gap"]:
        options = [f"The most unfair chart in {s['game']} right now", f"{name} is lapping the entire {lg} and it's not close",
                   "One dot on this chart is way too far away", f"There's {name}, and then there's everybody else"]
    else:
        options = [f"Only {best - 1} seasons since {first} beat what {who} is doing" if best > 2 else f"One season since {first} beats {who}",
                   f"{name} is quietly doing something rare",
                   f"Nobody's talking about {who}. The chart is.",
                   f"#{best} out of {n_hist}. Guess who."]
    title = pick(options)
    return dict(headline=head, title=title[:95], description=_desc(s), beats={k: split_long(v) for k, v in b.items()})


def split_long(chunks, limit=30):
    """Split any caption longer than the on-screen limit into two chunks at a word break that both the caption
    and the spoken text share ("#4 in steals | plus blocks per game." / "number four in steals | plus ...")."""
    out = []
    for ch in chunks:
        cap, say = ch["cap"], ch["say"]
        if len(cap) <= limit:
            out.append(ch); continue
        words = cap.split()
        mid = len(words) // 2
        for k in sorted(range(1, len(words)), key=lambda k: abs(k - mid)):
            tail = " ".join(words[k:])
            if say.endswith(" " + tail) or say == cap:
                head_say = say[:len(say) - len(tail)].rstrip() if say != cap else " ".join(words[:k])
                out += split_long([{"cap": " ".join(words[:k]), "say": head_say}, {"cap": tail, "say": tail}], limit)
                break
        else:
            out.append(ch)
    return out


def outros(s, L, best, metric, name, others, c, yy):
    """Endings that change with the situation: games left and who he's chasing, or where a finished season lands.
    Claims stay qualified ("since 2004"), never "best ever"."""
    gl, first, n = L["games_left"], s["first_season"], s["n_hist"]
    f_cap, f_say = str(first), say_year(first)
    gl_cap = f"{gl} games left" if gl != 1 else "One game left"
    gl_say = f"{_w(gl)} games left" if gl != 1 else "One game left"
    top = next((h for h in others if h["rank"] == 1), others[0] if others else None)
    if gl == 0:
        opts = [[c("That's the final line."), c(f"#{best} since {f_cap}.", f"Number {_w(best)} since {f_say}.")],
                [c("Regular season's done."), c(f"#{best} of {n} seasons.", f"Number {_w(best)} of {_w(n)} seasons."),
                 c("That's the number.")]]
        if best == 1:
            opts.append([c("Season's over."), c(f"Nobody since {f_cap}", f"Nobody since {f_say}"), c("finished ahead of him.")])
        else:
            opts.append([c("Season's over."), c(f"Only {best - 1} seasons since {f_cap}", f"Only {_w(best - 1)} seasons since {f_say}"),
                         c("finished ahead of this one.")])
        return opts
    opts = [[c(gl_cap + ".", gl_say.capitalize() + "."), c("Keep your eye"), c("on this dot.")],
            [c("Nobody's talking about this."), c("The chart is.")]]
    if best == 1:
        opts += [[c(gl_cap + ".", gl_say.capitalize() + "."), c("Hold this pace and"), c(f"nobody since {f_cap}", f"nobody since {f_say}"),
                  c("comes close.")],
                 [c(gl_cap + ".", gl_say.capitalize() + "."), c("If this holds,"), c(f"it's #1 since {f_cap}.", f"it's number one since {f_say}.")]]
    elif top:
        opts += [[c(gl_cap, gl_say.capitalize()), c(f"to catch {top['name']}"), c(f"in {yy(top)[0]}.", f"in {yy(top)[1]}.")],
                 [c(f"Only {best - 1} seasons since {f_cap}" if best > 2 else f"One season since {f_cap}",
                    f"Only {_w(best - 1)} seasons since {f_say}" if best > 2 else f"One season since {f_say}"),
                  c("beat this." if best > 2 else "beats this."), c(f"{gl_cap} to change that.", f"{gl_say.capitalize()} to change that.")]]
    return opts


def _sfx(n):
    return "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")


def _desc(s):
    s = prof(s)
    L = s["leader"]
    xs = f"{ST.fmt_x(L['x'], s)} EPA per {s['noun']}" if s["x_kind"] == "epa" else f"{ST.fmt_x(L['x'], s)} {s['x_name']}"
    on = f"on {s['what']}" if s["sport"] != "nba" else f"among {s['subject']} {s['qual']}"
    return (f"{L['name']} ({L['team']}) {on}, {s['season_label']} {s['period_cap'].replace('–', '-')}: "
            f"{xs}, {ST.fmt_y(L['y'], s)} {s['y_name']}. "
            f"Compared with {s['n_hist']} player seasons {s['through']} since {s['first_season']} "
            f"(min. {s['min_att']} {s['count']}).\n\nData: {s['credit']}. "
            f"Narration is AI-generated.\n{' '.join(s['tags'][:2])} #{L['team']}")


# ---------------------------------------------------------------- AI writers
PROMPT = """You write narration for "{channel}", a faceless sports stats channel. This video is about {league}. Videos are ~60-75 seconds,
vertical, with a chart on screen and big captions. The narrator is a confident sports guy talking to a friend:
punchy, a little funny, never cringe. Write for the ear, not the page:
- short sentences and contractions ("he's", "that's", "isn't");
- a few natural spoken openers, used sparingly: "Look,", "And get this:", "Now,", "So yeah.";
- the occasional rhetorical question ("Second place? Not even close.");
- "..." right before a big number or reveal, so the narrator pauses.
The video starts cold on your hook: no intro, no channel name, no "Foam Finga". Get straight into the data:
the first sentence names the leader (as given in FACTS) and the stat that makes this story.
Captions ("cap") show numbers as digits ("#4", "38 guys", "4th"), never spelled out.

Make it sound fresh, not like a form letter. This channel posts every day, and viewers notice repeated wording.
- ANGLE for this video: {angle}
- Vary how each beat opens; don't start two beats with the same word.
- Our backup script uses these lines, so DON'T use them: "lives in this cluster", "middle of the pack",
  "And then... there's", "Further right means", "Higher means", "So we went back to", "Only behind",
  "lapping the league", "it's not close", "best ever", "real case", "serious case".
- Recent titles on the channel (don't reuse their wording or pattern): {recent}

Write the narration for this story. FACTS (the only numbers and players you may mention):
{facts}

Return JSON only, with this shape:
{{"headline": ["LINE 1", "LINE 2"],            // on-screen title, ALL CAPS, each line <= 22 characters
  "title": "YouTube title (rules below)",
  "description": "2 sentences",
  "beats": {{ "<beat>": [{{"cap": "caption chunk", "say": "spoken words"}}, ...], ... }} }}

Beats, in order (each is 1-6 chunks; each "cap" is 1-5 words, <= 26 characters):
{beats}

Rules:
- "cap" is what appears on screen; it may use numerals (0.87, 67.5%, #2, '07). Every number must come from FACTS.
- "say" is exactly what the narrator says for that chunk: same meaning, ALL numbers written as words
  (e.g. "point eight seven", "sixty-seven and a half percent", "number two", "oh-seven"). No digits in "say".
- Only mention players named in FACTS. Do not invent stats, records, injuries, or context not in FACTS.
- Total spoken words 140-200. Do not use "I"; use "we" if needed.
- history_names: mention 2-3 players from the history list (other than the leader), one per chunk, with their season.
- If "tied" is true, the leader is TIED for his rank: say "tied", never "best ever" or "nobody has matched".
- Records are only "since {first_season}" and only "{through}". Never say "ever", "all-time" or "in {league} history"
  without that qualifier, in the title, headline or narration. Use the stat's real name ("success rate", "EPA per throw")
  instead of vague words like "efficient". After the hook, refer to players by last name only.
- If there is no "gap" in FACTS, don't claim he's "lapping" the league.
- TITLE: curiosity-gap clickbait that is still TRUE. Tease the surprising fact but hold back the answer, so people
  have to watch: usually don't name the stat, and often don't name the player. 35-70 characters, no hashtags, no
  emoji, not all caps. Good patterns: "Nobody in 28 years has done what this QB is doing" / "Not Brady. Not Brees. Him."
  / "One dot on this chart is breaking the NFL" / "The most unfair chart in football right now" /
  (only use "Not X. Not Y. Him." when X and Y are household names) /
  "Only 8 seasons since 1999 beat this". Every number and name in the title must come from FACTS.
- dots_names: mention the three middle players.
"""

ANGLES = [
    "straight-up hype: build to the reveal, then let the number land",
    "the skeptic: start from what people assume, then let the chart prove them wrong",
    "debate bait: frame it as an argument fans would have, and settle it with the numbers",
    "underrated: nobody's talking about this, and they should be",
    "rapid fire: very short sentences, quick rhythm, no filler",
    "storyteller: set up the history first, then bring it back to this season",
    "legends: lean on the names in the history list and where he stands next to them",
    "deadpan: understated, dry humor, let the numbers do the shouting",
]


def recent_titles(n=10):
    try:
        return [p["title"] for p in json.loads(C.HISTORY_FILE.read_text())[-n:] if p.get("title")]
    except Exception:
        return []


BEAT_GUIDE = {
    "hook": "the claim that makes people stop scrolling (use the leader's best historical rank)",
    "axes": "what the chart shows: who qualifies and the minimum",
    "axes_x": "what the x axis means (further right = {x_axis})",
    "axes_y": "what the y axis means (higher = better {y_name})",
    "dots": "most of the league is clustered",
    "dots_names": "name the three middle players",
    "leader": "reveal the leader (short)",
    "leader_stats": "the leader's {x_name} and {y_name}",
    "gap": "the leader's lead over #2 is bigger than the spread from #2 to #k",
    "history": "we compared every season since the first season, {through}; say how many seasons",
    "history_top": "where the leader ranks all-time on the hook metric",
    "history_names": "who he's ahead of (from the history list)",
    "history_rank": "his rank on the other metric",
    "outro": "one or two short sentences on what's next: games left and whose season he's chasing (from the history list), "
             "or, if no games are left, where the season lands. Vary it. Never 'best ever', 'real case' or 'serious case'",
    "outro_cta": "ask viewers to follow for a new chart every day",
}


def facts_for_prompt(s):
    s = prof(s)
    L = s["leader"]
    f = {k: s[k] for k in ("season", "week", "subject", "what", "noun", "nouns", "tied", "x_name", "y_name", "min_att",
                           "n_qual", "n_hist", "first_season", "years")}
    f["hook_metric"] = s["y_name"] if s["hook"] == "y" else s["x_name"]
    f["league"], f["period"] = s["league"], s["through"]
    f["leader"] = dict(name=(f"{L['first']} {L['name']}" if L.get("first") else L["full"]), team=L["team"], attempts=L["att"],
                       x_value=ST.fmt_x(L["x"], s), y_value=ST.fmt_y(L["y"], s), historical_rank_x=L["rank_x"],
                       historical_rank_y=L["rank_y"], games_left=L["games_left"])
    f["second"] = dict(name=s["second"]["name"], x_value=ST.fmt_x(s["second"]["x"], s), y_value=ST.fmt_y(s["second"]["y"], s))
    if s["gap"]:
        f["gap"] = dict(lead_over_second=f"{s['gap']['value']:.2f}", k=s["gap"]["k"], kth_player=s["gap"]["kth_name"],
                        spread_second_to_k=f"{s['gap']['spread']:.2f}")
    f["middle_players"] = s["middle"]
    f["history_top"] = [dict(rank=h["rank"], player=h["name"], season=h["season"],
                             value=ST.fmt_y(h["value"], s) if s["hook"] == "y" else ST.fmt_x(h["value"], s))
                        for h in s["history"]]
    return json.dumps(f, indent=1)


OPTIONAL_BEATS = {"dots_names", "history_names", "history_rank"}   # a script may skip these, for variety


def wanted_beats(s, required_only=False):
    """Beats a script may have: no gap beat without a gap, no other-metric rank when it's outside the top 100."""
    other = s["leader"]["rank_x"] if s["hook"] == "y" else s["leader"]["rank_y"]
    out = [b for b in BEATS if b not in CODE_BEATS and (b != "gap" or s["gap"]) and (b != "history_rank" or other <= 100)]
    return [b for b in out if b not in OPTIONAL_BEATS] if required_only else out


def _beats_list(s):
    names = wanted_beats(s)
    p = prof(s)
    return "\n".join(f"- {b}{' (optional: skip it if the script flows better without it)' if b in OPTIONAL_BEATS else ''}: "
                     f"{BEAT_GUIDE[b].format(y_name=s['y_name'], x_name=s['x_name'], x_axis=p['x_axis'], through=p['through'])}"
                     for b in names)


def _post(url, body, headers):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json", **headers})
    with urllib.request.urlopen(req, timeout=180) as r:   # long JSON answers from "thinking" models take a while
        return json.load(r)


def _gemini_models(key):
    """Newest Flash models first; a couple of fallbacks in case one is overloaded."""
    if C.GEMINI_MODEL:
        return [C.GEMINI_MODEL]
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models?pageSize=200",
                                 headers={"x-goog-api-key": key})
    with urllib.request.urlopen(req, timeout=60) as r:
        models = json.load(r).get("models", [])
    def ver(n):
        m = re.search(r"gemini-(\d+(?:\.\d+)?)", n)
        return float(m.group(1)) if m else 0
    ok = [m["name"].split("/")[-1] for m in models if "generateContent" in m.get("supportedGenerationMethods", [])
          and "flash" in m["name"] and not any(x in m["name"] for x in ("image", "tts", "live", "audio", "exp", "preview"))]
    ok.sort(key=lambda n: (ver(n), "lite" not in n), reverse=True)
    if not ok:
        raise RuntimeError("no Gemini flash model available")
    return ok[:6]          # newest first, Lite and older Flash models as backups (their free limits are separate)


_WORKED = []


def ai_draft(prompt):
    if os.environ.get("ANTHROPIC_API_KEY"):
        r = _post("https://api.anthropic.com/v1/messages",
                  {"model": C.ANTHROPIC_MODEL, "max_tokens": 3000, "messages": [{"role": "user", "content": prompt}]},
                  {"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01"})
        text = "".join(b.get("text", "") for b in r["content"])
        return text, f"claude:{C.ANTHROPIC_MODEL}"
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("no AI key set")
    last = None
    models = _gemini_models(key)
    models = [m for m in _WORKED if m in models] + [m for m in models if m not in _WORKED]   # last model that answered goes first
    for model in models:
        for wait in (0, 15, 45):            # free-tier models are often briefly overloaded (500/503)
            time.sleep(wait)
            try:
                # AI Studio now issues "AQ." auth keys; the documented way to send them is the x-goog-api-key header
                r = _post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                          {"contents": [{"parts": [{"text": prompt}]}],
                           "generationConfig": {"responseMimeType": "application/json", "temperature": 0.9}},
                          {"x-goog-api-key": key})
                text = r["candidates"][0]["content"]["parts"][0]["text"]
                _WORKED[:] = [model]
                return text, f"gemini:{model}"
            except urllib.error.HTTPError as e:
                last = e
                if e.code not in (429, 500, 503):
                    raise
                if e.code == 429:           # this model's free quota is used up for now: waiting won't help, move on
                    break
            except (urllib.error.URLError, TimeoutError, OSError) as e:   # too slow to answer: try the next model
                last = e
                break
        print(f"Gemini model {model} busy ({last}); trying the next one")
    raise RuntimeError(f"all Gemini models busy: {last}")


# ---------------------------------------------------------------- checker
NUM = re.compile(r"(?<![A-Za-z])'?\.?\d{1,3}(?:,\d{3})+(?:\.\d+)?|(?<![A-Za-z\d,])'?\.?\d+(?:\.\d+)?")

# Capitalized everyday words that are also some player's last name ("Best way to put it..."): not player mentions.
# Surnames of current stars (Young, Love, Smith, Hill, Brown...) are deliberately left out so they stay checked.
COMMON_WORDS = set("""Best Way All Day Great Hot Cold Look Now Then Here That This So And But The Top Over Under Close Next
Last Start Maybe Who Why Not Even Big Good Bad Long Short Deep Early Late High Low Miles Ball Red Zone Play Plays Season
Seasons Since Chart Dot Dots Fans Game Games Week Weeks Vegas One Two Three Four Five New Right Story Number""".split())


def validate(script, s, known_names):
    errs = []
    allowed = ST.allowed_numbers(s)
    ok_names = {p["label"].split(". ")[-1] for p in s["points"]} | {h["name"] for h in s["history"]}
    if s["leader"].get("first"):
        ok_names.add(s["leader"]["first"])
    need = wanted_beats(s, required_only=True)
    beats = script.get("beats", {})
    for b in need:
        if not beats.get(b):
            errs.append(f"missing beat {b}")
    words = 0
    hl = script.get("headline", [])
    if len(hl) != 2 or any(len(x) > 24 for x in hl):
        errs.append("headline must be 2 lines of <= 24 chars")
    texts = list(hl) + [script.get("title", "")]
    for b, chunks in beats.items():
        if b not in BEATS:
            errs.append(f"unknown beat {b}"); continue
        for ch in chunks:
            cap, say = str(ch.get("cap", "")), str(ch.get("say", ""))
            if not cap or not say:
                errs.append(f"empty chunk in {b}")
            if len(cap) > 30:
                errs.append(f"caption too long: {cap}")
            if re.search(r"\d", say):
                errs.append(f"digits in spoken text: {say}")
            if re.search(r"best ever|real case|serious case", say, re.I):
                errs.append(f"worn-out or unqualified claim: {say}")
            if re.search(r"foam fing", say + " " + ch["cap"], re.I):
                errs.append(f"don't mention the channel or its catchphrase: {say}")
            if SPELLED.search(SPORTS_TERMS.sub(" ", ch["cap"])):
                errs.append(f"caption spells out a number, use digits: {ch['cap']}")
            words += len(say.split())
            texts.append(cap)
    for t in texts:
        for m in NUM.findall(t):
            n = m.lstrip("'").replace(",", "")          # 3,050 -> 3050
            if n not in allowed and n.lstrip(".") not in allowed and ("0" + n) not in allowed:
                errs.append(f"number not in facts: {m} in '{t}'")
        for tok in re.findall(r"[A-Z][a-zA-Z'\-]+", t):
            if tok in known_names and tok not in ok_names and tok not in COMMON_WORDS:
                errs.append(f"player not in facts: {tok}")
    # history_names must pair each player with a season that is really in the history list
    hist_pairs = {(h["name"], h["season"] % 100) for h in s["history"]}
    hist_names = {h["name"] for h in s["history"]}
    for ch in beats.get("history_names", []):
        cap = str(ch.get("cap", ""))
        names = [t for t in re.findall(r"[A-Z][a-zA-Z'\-]+", cap) if t in known_names]
        years = [int(y) for y in re.findall(r"'(\d{2})\b", cap)] + [int(y) % 100 for y in re.findall(r"\b(19\d\d|20\d\d)\b", cap)]
        for n in names:
            if n not in hist_names:
                errs.append(f"history_names mentions {n}, who isn't in the history list")
        for n in names:
            for y in years:
                if (n, y) not in hist_pairs:
                    errs.append(f"history_names pairs {n} with '{y:02d}, which isn't in the history list")
    if not 110 <= words <= 230:
        errs.append(f"spoken length {words} words (want 140-200)")
    return errs


def write(s, known_names, log=print):
    p = prof(s)
    prompt = (PROMPT.replace("{first_season}", str(s["first_season"])).replace("{week}", str(s["week"]))
              .replace("{through}", p["through"]).replace("{league}", p["league"]))
    prompt = prompt.format(channel=C.CHANNEL_NAME, facts=facts_for_prompt(s), beats=_beats_list(s),
                           angle=random.choice(ANGLES), recent=" / ".join(recent_titles()) or "none yet")
    for attempt in range(2):
        try:
            text, src = ai_draft(prompt)
            m = re.search(r"\{.*\}", text, re.S)
            script = json.loads(m.group(0))
            script["beats"] = {b: script["beats"][b] for b in BEATS if b in script.get("beats", {})}
            errs = validate(script, s, known_names)
            if not errs:
                script.setdefault("description", _desc(s))
                script["description"] = script["description"].strip() + "\n\n" + _desc(s)
                return add_catchphrases(script, s["id"]), src
            log(f"AI draft rejected ({src}): {errs[:6]}")
            prompt += "\n\nYour previous draft was rejected for: " + "; ".join(errs[:10]) + ". Fix these."
        except Exception as e:
            log(f"AI writer unavailable: {e}")
            break
    script = template_script(s)
    errs = validate(script, s, known_names)
    if errs:
        raise RuntimeError(f"template script failed checks: {errs}")
    return add_catchphrases(script, s["id"]), "template"
