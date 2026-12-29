"""Draw the weekly long-form episode (1920x1080) from its segments, scripts and voice timeline, and encode it in
parallel chunks straight from memory (no PNGs on disk: a 10-minute video would be 15,000+ frames).

Look: light "paper" background, ink text, square corners. Orange is reserved for the one thing each scene is about
(this week's winner, the chart leader, the record rank); everything else is ink, gray or team colors.

Every animation is started by a time registered in setup() and finishes within ANIM seconds, so a frame with no
animation running is identical to the frame where the last one finished. Those frames are reused, not redrawn."""
import bisect, math, multiprocessing as mp, os, subprocess, time
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm, patheffects as pe, ticker
from matplotlib.patches import Rectangle, FancyArrowPatch, Ellipse
from matplotlib.transforms import Bbox
from . import config as C, stories as ST
from .episode import chapter_title
from .episode_writer import nick

FPS, W, H = 24, 19.2, 10.8
PX_W, PX_H = 1920, 1080
PAPER, PANEL, INK, MUTED = "#F2EFE8", "#FFFFFF", "#15181F", "#6B6F78"
GRID, LINE, HILITE, FADED = "#DDD9D0", "#CDC8BD", "#E6E0D2", "#B9B4AA"
ACC = "#E2600B"                     # the one highlight per scene
UP, DOWN = "#1E8A4C", "#C0392B"
ANIM = 1.0          # every stage animation finishes within this many seconds of its trigger
CHAPTER_GAP = 1.7   # silence between segments, filled by the chapter card
for f in C.FONTS.glob("*.[ot]tf"):
    fm.fontManager.addfont(str(f))
ANTON = fm.FontProperties(fname=str(C.FONTS / "Anton-Regular.ttf"))
plt.rcParams["font.family"] = "Inter"
G = {}


# ------------------------------------------------------------------ helpers
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def prog(t, t0, dur): return clamp((t - t0) / dur) if dur > 0 else float(t >= t0)
def ease_out(x): return 1 - (1 - x) ** 3
def ease_back(x, s=1.70158):
    if x <= 0: return 0.0
    x -= 1
    return x * x * ((s + 1) * x + s) + 1
def rel_lum(h):
    lin = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = [lin(int(h.lstrip("#")[i:i + 2], 16) / 255) for i in (0, 2, 4)]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b
def team_ink(team):
    """The team's first color that reads on the light background (skips golds, silvers and whites)."""
    t = G["teams"].get(team)
    if t is None: return MUTED
    for c in t:
        if isinstance(c, str) and c.startswith("#") and rel_lum(c) <= 0.42 and not orangeish(c):
            return c
    return MUTED
def orangeish(h):
    """Team oranges (Bengals, Browns, Broncos...) would look like the highlight color, so they're skipped."""
    import colorsys
    r, g, b = [int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    hh, ss, vv = colorsys.rgb_to_hsv(r, g, b)
    return 0.02 <= hh <= 0.11 and ss > 0.6 and vv > 0.6
def tcol(team, i=0):
    t = G["teams"].get(team)
    return t[i] if t is not None and isinstance(t[i], str) else MUTED


def text(fig, x, y, s, size, color=INK, a=1.0, ha="left", va="center", anton=False, weight="bold", z=6, halo=0, **kw):
    if a <= 0.003: return None
    if anton: kw["fontproperties"] = ANTON
    else: kw["weight"] = weight
    if halo: kw["path_effects"] = [pe.withStroke(linewidth=halo, foreground=PAPER)]
    return fig.text(x, y, s, fontsize=size, color=color, alpha=clamp(a), ha=ha, va=va, zorder=z, **kw)


def box(fig, x, y, w, h, fc=PANEL, ec="none", lw=0, a=1.0, z=2, ls="-"):
    if a <= 0.003 or w <= 0 or h <= 0: return
    fig.patches.append(Rectangle((x, y), w, h, transform=fig.transFigure, fc=fc, ec=ec, lw=lw, ls=ls, alpha=clamp(a), zorder=z))


def rect(fig, x, y, w, h, fc, a=1.0, z=3):
    box(fig, x, y, w, h, fc=fc, a=a, z=z)


def tag(fig, x, y, s, size, fc=INK, color=PANEL, a=1.0, ha="left", z=8):
    """Square label. fc=None draws just the text."""
    if a <= 0.003: return
    kw = {} if fc is None else dict(bbox=dict(boxstyle="square,pad=0.3", fc=fc, ec="none", alpha=clamp(a)))
    fig.text(x, y, s, fontproperties=ANTON, fontsize=size, color=color, alpha=clamp(a), ha=ha, va="center", zorder=z, **kw)


IMG = {}
def image(name):
    if name not in IMG:
        p = C.ROOT / "assets" / "brand" / name
        IMG[name] = plt.imread(str(p)) if p.exists() else False
    return IMG[name]


def logo(fig, cx, cy, h, a=1.0, name="badge_512.png", z=9):
    im = image(name)
    if im is False or a <= 0.003 or h <= 0: return
    w = h * H / W
    ax = fig.add_axes([cx - w / 2, cy - h / 2, w, h], zorder=z)
    ax.imshow(im, alpha=clamp(a)); ax.axis("off"); ax.patch.set_alpha(0)


def fit(s, size, max_chars):
    """Shrink a font size for long strings (Anton is roughly 0.5em wide per character)."""
    return size if len(s) <= max_chars else size * max_chars / len(s)


# ------------------------------------------------------------------ timeline bookkeeping
def EV(t0, dur=ANIM):
    G["events"].append((float(t0), float(dur)))
    return t0


def find(S, part, needles, frac=0.5):
    """Start of the first chunk in `part` whose caption mentions a needle, else the chunk `frac` of the way in."""
    P = S["parts"].get(part)
    if not P: return None
    ch = P["chunks"]
    for c in ch:
        if any(n and n.lower() in c["text"].lower() for n in needles):
            return EV(c["start"])
    return EV(ch[min(len(ch) - 1, int(frac * len(ch)))]["start"])


def part_start(S, part, default=None):
    P = S["parts"].get(part)
    return EV(P["start"]) if P else default


def cur_part(S, t):
    best, bt = None, -1
    for k, P in S["parts"].items():
        if bt < P["start"] <= t:
            best, bt = k, P["start"]
    return best


def active_item(S, t):
    k = cur_part(S, t)
    return int(k[4:]) if k and k.startswith("item") else (-1 if k in (None, "lead") else 99)


def caption_at(t):
    i = bisect.bisect_right(G["cstarts"], t) - 1
    if i < 0: return None
    c = G["chunks"][i]
    return c if t < c["off"] else None


def said(t, *names):
    c = caption_at(t)
    return bool(c) and any(n and n.lower() in c["text"].lower() for n in names)


# ------------------------------------------------------------------ setup
def setup(ep, scripts, timeline, teams):
    G.clear()
    G.update(ep=ep, teams=teams, dur=timeline["duration"] + 1.0, events=[])
    parts = {s["scene"]: s for s in timeline["segments"]}
    segs = []
    for i, (seg, sc) in enumerate(zip(ep["segments"], scripts)):
        keys = ["lead"] + [f"item{j}" for j in range(len(sc["script"]["items"]))] + ["close"]
        P = {k: parts[f"{i}:{k}"] for k in keys if f"{i}:{k}" in parts}
        if not P: continue
        segs.append(dict(i=i, kind=seg["kind"], data=seg, parts=P, title=chapter_title(seg),
                         start=min(p["start"] for p in P.values()), end=max(p["end"] for p in P.values()), T={}))
    for j, S in enumerate(segs):
        S["show"] = 0.0 if j == 0 else S["start"] - 0.35
        S["card"] = None if j == 0 else (segs[j - 1]["end"] + 0.15, S["start"] + 0.1)
        S["n"] = j + 1
        EV(S["show"]); EV(S["start"]); EV(S["end"])
        if S["card"]: EV(S["card"][0]); EV(S["card"][1])
        for P in S["parts"].values(): EV(P["start"]); EV(P["end"])
        SETUP.get(S["kind"], lambda S: None)(S)
    G["segs"] = segs
    G["shows"] = [S["show"] for S in segs]
    allc = [c for s in timeline["segments"] for c in s["chunks"]]
    allc.sort(key=lambda c: c["start"])
    for i, c in enumerate(allc):
        nxt = allc[i + 1]["start"] if i + 1 < len(allc) else G["dur"]
        c["off"] = min(nxt, c["end"] + 0.45)
        EV(c["start"], 0.2); EV(c["off"], 0.0)
    G["chunks"], G["cstarts"] = allc, [c["start"] for c in allc]
    EV(0.0)
    # quiet frames: the state equals the moment the latest animation finished
    ev = sorted(G["events"])
    G["ev_t"] = [e[0] for e in ev]
    G["ev_q"] = list(np.maximum.accumulate([e[0] + e[1] for e in ev]))
    G["chapters"] = [(0.0 if j == 0 else S["start"] - 0.4, S["title"]) for j, S in enumerate(segs)]


def rep_frame(i):
    t = i / FPS
    k = bisect.bisect_right(G["ev_t"], t) - 1
    if k < 0: return i
    q = G["ev_q"][k]
    return i if q > t else min(i, math.ceil(q * FPS - 1e-6))


# ------------------------------------------------------------------ chrome: top bar, captions, chapter cards
def draw_top(fig, t, S):
    ep = G["ep"]
    logo(fig, 0.034, 0.945, 0.075, name="badge.png")
    text(fig, 0.062, 0.945, f"WEEK {ep['week']} BY THE NUMBERS", 34, INK, anton=True)
    if S:
        s = S["title"].upper()
        text(fig, 0.962, 0.945, s, fit(s, 26, 36), INK, anton=True, ha="right")
        rect(fig, 0.969, 0.928, 0.006, 0.034, ACC)
    rect(fig, 0.02, 0.893, 0.96, 0.0025, INK, z=1)
    text(fig, 0.98, 0.018, "Data: nflverse, ffverse  •  Betting lines for context only", 12, MUTED, ha="right", weight="normal")


def draw_caption(fig, t):
    c = caption_at(t)
    if not c: return
    p = ease_out(prog(t, c["start"], 0.14))
    s = c["text"].upper()
    size = 58 if len(s) <= 28 else (48 if len(s) <= 36 else 40)
    text(fig, 0.5, 0.075 - (1 - p) * 0.01, s, size, INK, a=clamp(p * 2), anton=True, ha="center", halo=12, z=30)


def draw_card(fig, t, S):
    if not S or not S["card"]: return
    c0, c1 = S["card"]
    a = ease_out(prog(t, c0, 0.35)) * (1 - prog(t, c1, 0.3))
    if a <= 0: return
    rect(fig, 0, 0.13, 1, 0.76, PAPER, a=a, z=20)
    slide = (1 - ease_out(prog(t, c0, 0.45))) * 0.06
    text(fig, 0.5, 0.65 + slide, f"{S['n']:02d}", 56, ACC, a=a, anton=True, ha="center", z=21)
    text(fig, 0.5, 0.51 + slide, S["title"].upper(), fit(S["title"], 110, 22), INK, a=a, anton=True, ha="center", z=21)
    w = 0.3 * ease_out(prog(t, c0 + 0.1, 0.5))
    rect(fig, 0.5 - w / 2, 0.41 + slide, w, 0.005, INK, a=a, z=21)


# ------------------------------------------------------------------ reusable panels
def panel_head(fig, x, y, title, sub, color, a, active):
    tag(fig, x, y, title, 30, fc=color if active else None, color=PANEL if active else MUTED, a=a)
    text(fig, x, y - 0.062, sub, 18, MUTED, a=a, weight="semibold")


def bar_rows(fig, t, x, y_top, w, rows, t0, a=1.0, row_h=0.1, vmax=None, fmt=str, hl=None, first_acc=False, z=4):
    """Name above, bar below, value at the bar's end. rows: dict(name, sub, value, team). A row being talked about
    gets a light band behind it."""
    vmax = vmax or max(max(r["value"] for r in rows), 1e-6)
    bw = w * 0.80
    for i, r in enumerate(rows):
        y = y_top - i * row_h
        p = ease_out(prog(t, t0 + 0.08 * i, 0.5))
        if p <= 0: continue
        on = bool(hl and hl(r))
        if on:
            rect(fig, x - 0.008, y - 0.05, w + 0.016, row_h * 0.92, HILITE, a=a, z=z - 1)
        text(fig, x, y + 0.028, r["name"], 21, INK, a=a * clamp(p * 2), z=z)
        if r.get("sub"):
            text(fig, x + w, y + 0.028, r["sub"], 15, MUTED, a=a * clamp(p * 2), ha="right", weight="semibold", z=z)
        ww = max(0.004, bw * max(r["value"], 0) / vmax * p)
        col = ACC if (first_acc and i == 0) else team_ink(r["team"])
        box(fig, x, y - 0.03, ww, 0.034, fc=col, a=a, z=z)
        text(fig, x + ww + 0.008, y - 0.013, fmt(r["value"]), 26, INK, a=a * clamp((p - 0.3) * 2), anton=True, z=z)


def two_panels(fig, t, S, heads, draw_rows, a):
    k = active_item(S, t)
    for j, (title, sub, color) in enumerate(heads):
        x0 = 0.05 if j == 0 else 0.53
        on = k in (-1, 99) or k == j
        aa = a * (1.0 if on else 0.35)
        panel_head(fig, x0, 0.82, title, sub, color, aa, k == j)
        draw_rows(j, x0, 0.42, aa)
    rect(fig, 0.5, 0.2, 0.0015, 0.64, GRID, a=a, z=1)


# ------------------------------------------------------------------ OPEN
def setup_open(S):
    d, T = S["data"], S["T"]
    t5 = d["top5"]
    T["badge"] = part_start(S, "lead", S["start"])
    T["card"] = part_start(S, "item0", S["start"])
    T["vs"] = find(S, "item0", ["usage", "should", "expected"], 0.25)
    T["beat"] = find(S, "item0", ["beat", "over expected"], 0.4)
    T["top5"] = find(S, "item0", [t5[1]["last"]] if len(t5) > 1 else [], 0.6)


def draw_open(fig, t, S, a):
    d, T = S["data"], S["T"]
    w, t5 = d["winner"], d["top5"]
    if t < T["card"] + 0.4:
        p = ease_back(prog(t, T["badge"], 0.45), 1.6)
        out = 1 - prog(t, T["card"], 0.35)
        logo(fig, 0.5, 0.56, 0.5 * (0.7 + 0.3 * p), a=a * clamp(p * 2) * out)
        text(fig, 0.5, 0.235, "FOAM FINGA OF THE WEEK", 44, INK, a=a * prog(t, T["badge"] + 0.3, 0.4) * out, anton=True, ha="center")
        if t < T["card"]: return
    pc = ease_out(prog(t, T["card"], 0.5))
    ac = a * clamp(pc * 1.5)
    sl = (1 - pc) * 0.04
    tag(fig, 0.06 - sl, 0.835, f"{w['pos']}  •  {nick(w['team']).upper()}", 24, fc=team_ink(w["team"]), a=ac)
    text(fig, 0.06 - sl, 0.735, w["name"].upper(), fit(w["name"], 88, 16), INK, a=ac, anton=True)
    pp = ease_out(prog(t, T["card"] + 0.25, 0.5))
    text(fig, 0.06, 0.53, f"{w['pts']:g}", 170, ACC, a=a * clamp(pp * 2), anton=True)
    text(fig, 0.065, 0.4, "FANTASY POINTS (PPR)", 22, MUTED, a=a * clamp(pp * 2))
    pv = ease_out(prog(t, T["vs"], 0.7))
    if pv > 0:
        mx = max(w["pts"], w["exp"])
        for k, (lab, v, col) in enumerate((("ACTUAL", w["pts"], INK), ("EXPECTED FROM HIS USAGE", w["exp"], FADED))):
            y = 0.31 - k * 0.075
            ww = 0.34 * v / mx * pv
            box(fig, 0.06, y - 0.02, max(ww, 0.004), 0.04, fc=col, a=a)
            text(fig, 0.06 + ww + 0.01, y, f"{v:g}", 30, INK, a=a * pv, anton=True)
            text(fig, 0.06, y + 0.036, lab, 14, MUTED, a=a * pv)
    pb = ease_out(prog(t, T["beat"], 0.4))
    if pb > 0 and w.get("beat_by") is not None:
        tag(fig, 0.06, 0.16, f"+{w['beat_by']:g} OVER EXPECTED", 28, fc=INK, a=a * clamp(pb * 2))
    pt = prog(t, T["top5"], 0.3)
    if pt > 0:
        box(fig, 0.535, 0.2, 0.43, 0.66, fc=PANEL, ec=LINE, lw=1.5, a=a * pt, z=1)
        text(fig, 0.56, 0.81, f"TOP FANTASY GAMES  •  WEEK {G['ep']['week']}", 28, INK, a=a * pt, anton=True)
        rows = [dict(name=r["name"], sub=nick(r["team"]), value=r["pts"], team=r["team"]) for r in t5]
        bar_rows(fig, t, 0.56, 0.69, 0.38, rows, T["top5"], a=a, row_h=0.105, fmt=lambda v: f"{v:g}", first_acc=True,
                 hl=lambda r: said(t, r["name"].split()[-1]))


# ------------------------------------------------------------------ HEADLINES
def setup_headlines(S):
    S["T"]["cards"] = EV(S["start"])


def context_line(i):
    if i["tag"] == "BIGGEST UPSET": return f"Vegas had the {nick(i['fav'])} by {i['fav_by']:g}"
    if i["tag"] == "BLOWOUT": return f"Won by {i['margin']}  •  spread was {i['fav_by']:g}"
    if i["tag"] == "SHOOTOUT": return f"{i['total']} points  •  total was set at {i['total_line']:g}"
    return f"Decided by {i['margin']}  •  spread was {i['fav_by']:g}"


def draw_headlines(fig, t, S, a):
    d, T = S["data"], S["T"]
    k = active_item(S, t)
    pos = [(0.05, 0.53), (0.52, 0.53), (0.05, 0.18), (0.52, 0.18)]
    cw, chh = 0.43, 0.31
    for j, it in enumerate(d["items"][:4]):
        x0, y0 = pos[j]
        p = ease_out(prog(t, T["cards"] + 0.12 * j, 0.5))
        if p <= 0: continue
        on = k == j
        aa = a * clamp(p * 1.5) * (1.0 if k == -1 or on else 0.35)
        y0 -= (1 - p) * 0.03
        box(fig, x0, y0, cw, chh, fc=PANEL, ec=INK if on else LINE, lw=3 if on else 1.5, a=aa)
        rect(fig, x0, y0 + chh - 0.006, cw, 0.006, INK if on else LINE, a=aa, z=3)
        tag(fig, x0 + 0.02, y0 + chh - 0.05, it["tag"], 24, fc=INK if on else None, color=PANEL if on else MUTED, a=aa)
        for r, (team, score, col) in enumerate(((it["winner"], it["w_score"], INK), (it["loser"], it["l_score"], MUTED))):
            y = y0 + chh * (0.54 - 0.25 * r)
            rect(fig, x0 + 0.02, y - 0.03, 0.007, 0.06, team_ink(team), a=aa, z=4)
            text(fig, x0 + 0.037, y, nick(team).upper(), 46, col, a=aa, anton=True)
            text(fig, x0 + cw - 0.025, y, str(score), 58, col, a=aa, anton=True, ha="right")
        text(fig, x0 + 0.02, y0 + 0.035, context_line(it), 19, INK if on else MUTED, a=aa, weight="semibold")
    if k == 99:
        pc = ease_out(prog(t, S["parts"]["close"]["start"], 0.4))
        tag(fig, 0.5, 0.505, f"{d['close_games']} OF {d['n_games']} GAMES DECIDED BY 3 OR LESS", 38,
            fc=INK, a=a * clamp(pc * 2), ha="center", z=12)


# ------------------------------------------------------------------ STORY
AX = [0.075, 0.2, 0.5, 0.54]


def setup_story(S):
    s, T = S["data"]["story"], S["T"]
    pts = s["points"]
    xs, ys = [p["x"] for p in pts], [p["y"] for p in pts]
    px, py = (max(xs) - min(xs)) * 0.08, (max(ys) - min(ys)) * 0.1
    S["XL"], S["YL"] = (min(xs) - px, max(xs) + px), (min(ys) - py, max(ys) + py * 1.3)
    S["labels"] = solve_labels(S)
    T["dots"] = part_start(S, "item0", S["start"])
    T["mids"] = find(S, "item0", s["middle"], 0.8)
    T["leader"] = part_start(S, "item1", T["dots"] + 6)
    T["gap"] = find(S, "item1", ["#2", "lead", "over", s["second"]["name"]], 0.7) if s["gap"] else None
    T["hist"] = part_start(S, "item2", T["leader"] + 8)
    T["rank"] = find(S, "item2", ["rank", "#"], 0.85)


def story_axes(fig, S):
    ax = fig.add_axes(AX, facecolor=PAPER)
    for sp in ax.spines.values(): sp.set_visible(False)
    ax.set_xlim(*S["XL"]); ax.set_ylim(*S["YL"])
    return ax


def solve_labels(S):
    fig = plt.figure(figsize=(W, H), dpi=100)
    ax = story_axes(fig, S); fig.canvas.draw(); rend = fig.canvas.get_renderer()
    rest = S["data"]["story"]["points"][1:]
    L = S["data"]["story"]["points"][0]
    dots = [ax.transData.transform((p["x"], p["y"])) for p in rest]
    bx = ax.transData.transform((L["x"], L["y"]))
    blocked = [Bbox.from_extents(bx[0] - 230, bx[1] - 30, bx[0] + 30, bx[1] + 30)]
    axbb = ax.get_window_extent()
    cands = [(10, 0, "left", "center"), (-10, 0, "right", "center"), (0, 10, "center", "bottom"), (0, -10, "center", "top"),
             (8, 8, "left", "bottom"), (8, -8, "left", "top"), (-8, 8, "right", "bottom"), (-8, -8, "right", "top"),
             (20, 16, "left", "bottom"), (-20, 16, "right", "bottom"), (20, -16, "left", "top"), (-20, -16, "right", "top")]
    def hit(bb, c, r=10):
        x = min(max(c[0], bb.x0), bb.x1); y = min(max(c[1], bb.y0), bb.y1)
        return (x - c[0]) ** 2 + (y - c[1]) ** 2 < r * r
    dens = [sum(np.hypot(*(p - q)) < 80 for q in dots) for p in dots]
    placed, out = [], {}
    for k in np.argsort(dens)[::-1]:
        p = rest[k]; best, cost_best, bb_best = None, 1e9, None
        for dx, dy, ha, va in cands:
            tt = ax.annotate(p["label"], (p["x"], p["y"]), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va,
                             fontsize=14, weight="semibold")
            bb = tt.get_window_extent(rend).expanded(1.06, 1.15); tt.remove()
            cost = 10 * sum(bb.overlaps(q) for q in placed) + 10 * sum(bb.overlaps(q) for q in blocked)
            cost += 6 * sum(hit(bb, c) for c in dots)
            if not (axbb.contains(bb.x0, bb.y0) and axbb.contains(bb.x1, bb.y1)): cost += 50
            cost += (abs(dx) + abs(dy)) / 40
            if cost < cost_best: best, cost_best, bb_best = (dx, dy, ha, va), cost, bb
        placed.append(bb_best); out[p["label"]] = best
    plt.close(fig)
    return out


def draw_story(fig, t, S, a):
    s, T = S["data"]["story"], S["T"]
    L, rest = s["points"][0], s["points"][1:]
    SL = s["leader"]
    metric = s["y_name"] if s["hook"] == "y" else s["x_name"]
    hist_on = t >= T["hist"]
    a_sc = a * (1 - prog(t, T["hist"], 0.4))
    a_hi = a * prog(t, T["hist"] + 0.2, 0.4)
    halo = [pe.withStroke(linewidth=4, foreground=PAPER)]
    # header
    if not hist_on:
        text(fig, 0.05, 0.84, f"{s['short']}: {s['x_name']} vs {s['y_name']}".upper(), 40, INK, a=a, anton=True)
        text(fig, 0.05, 0.795, f"{s['subject'][:1].upper() + s['subject'][1:]} with {s['min_att']}+ {s['count']} {s['qual']}  •  {s['season']}, Weeks 1–{s['week']}",
             19, MUTED, a=a, weight="semibold")
    else:
        hd = f"{metric} on {s['nouns']}, Weeks 1–{s['week']}"
        text(fig, 0.05, 0.84, hd.upper(), fit(hd, 40, 46), INK, a=a_hi, anton=True)
        text(fig, 0.05, 0.795, f"Every season since {s['first_season']}  •  {s['n_hist']} {s['subject']} seasons with {s['min_att']}+ {s['count']}",
             19, MUTED, a=a_hi, weight="semibold")
    if a_sc > 0:
        ax = story_axes(fig, S)
        XL, YL = S["XL"], S["YL"]
        p_ax = prog(t, S["start"] - 0.2, 0.4)
        ax.grid(color=GRID, lw=1.1, alpha=p_ax * a_sc); ax.set_axisbelow(True)
        ax.tick_params(colors=MUTED, labelsize=15, length=0)
        for lab in ax.get_xticklabels() + ax.get_yticklabels(): lab.set_alpha(p_ax * a_sc)
        ax.yaxis.set_major_formatter(ticker.PercentFormatter(1.0, decimals=0))
        dec = 2 if XL[1] - XL[0] < 0.6 else 1
        ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: "0" if abs(v) < 1e-9 else f"{v:+.{dec}f}"))
        ax.text(XL[1] - (XL[1] - XL[0]) * 0.01, YL[0] + (YL[1] - YL[0]) * 0.03, f"{s['x_name']} →", ha="right", va="bottom",
                fontsize=17, weight="bold", color=INK, alpha=p_ax * a_sc)
        ax.text(XL[0] + (XL[1] - XL[0]) * 0.01, YL[1] - (YL[1] - YL[0]) * 0.03, f"↑ {s['y_name']}", ha="left", va="top",
                fontsize=17, weight="bold", color=INK, alpha=p_ax * a_sc)
        mids = set(s["middle"])
        lead_on = t >= T["leader"]
        order = sorted(range(len(rest)), key=lambda i: rest[i]["x"])
        for rk, i in enumerate(order):
            r = rest[i]
            p = prog(t, T["dots"] + 0.6 * rk / max(1, len(rest)), 0.3)
            if p <= 0: continue
            hi = r["label"] in mids and T["mids"] <= t < T["leader"]
            aa = a_sc * clamp(p * 2) * (0.4 if lead_on else 1.0)
            ax.scatter(r["x"], r["y"], s=200 * ease_out(p) * (1.4 if hi else 1), color=team_ink(r["team"]),
                       edgecolor=PANEL, lw=1.5, alpha=aa, zorder=3)
            if hi:
                ax.scatter(r["x"], r["y"], s=620, facecolor="none", edgecolor=INK, lw=2, alpha=a_sc, zorder=3)
            dx, dy, ha, va = S["labels"][r["label"]]
            ax.annotate(r["label"], (r["x"], r["y"]), xytext=(dx, dy), textcoords="offset points", fontsize=14,
                        color=INK if (hi or not lead_on) else MUTED, weight="bold" if hi else "semibold", alpha=aa,
                        ha=ha, va=va, zorder=5, path_effects=halo)
        pb = ease_out(prog(t, T["leader"], 0.5))
        if pb > 0:
            y = L["y"] + (1 - pb) * (YL[1] - YL[0]) * 0.12
            ax.scatter(L["x"], y, s=1500, color=ACC, alpha=0.15 * a_sc, zorder=3, lw=0)
            ax.scatter(L["x"], y, s=520, color=ACC, edgecolor=PANEL, lw=2.5, alpha=a_sc, zorder=4)
            ax.annotate(L["label"], (L["x"], y), xytext=(-20, 0), textcoords="offset points", ha="right", va="center",
                        fontsize=24, color=ACC, weight="bold", alpha=clamp(pb * 2) * a_sc, zorder=5,
                        path_effects=[pe.withStroke(linewidth=5, foreground=PAPER)])
        if T["gap"] and t >= T["gap"]:
            sec = s["points"][1]
            pg = ease_out(prog(t, T["gap"], 0.6))
            yv = YL[0] + (YL[1] - YL[0]) * 0.12
            ax.plot([sec["x"], sec["x"]], [yv, sec["y"]], ls=":", color=INK, lw=1.3, alpha=0.6 * a_sc)
            ax.plot([L["x"], L["x"]], [yv, L["y"]], ls=":", color=INK, lw=1.3, alpha=0.6 * a_sc * pg)
            ax.annotate("", xy=(sec["x"] + (L["x"] - sec["x"]) * pg, yv), xytext=(sec["x"], yv),
                        arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=2.5, mutation_scale=20, alpha=a_sc))
            ax.text((sec["x"] + L["x"]) / 2, yv + (YL[1] - YL[0]) * 0.015, f"+{s['gap']['value']:.2f} over #2", ha="center",
                    va="bottom", fontsize=17, weight="bold", color=INK, alpha=clamp(pg * 1.5) * a_sc, path_effects=halo)
        # how to read the chart, until the leader shows up
        pk = prog(t, T["dots"], 0.5) * (1 - prog(t, T["leader"], 0.3))
        if pk > 0:
            ak = a_sc * pk
            box(fig, 0.63, 0.36, 0.32, 0.34, fc=PANEL, ec=LINE, lw=1.5, a=ak)
            text(fig, 0.655, 0.655, "HOW TO READ IT", 28, INK, a=ak, anton=True)
            for n, line in enumerate([f"Each dot: one of {s['n_qual']} {s['subject']}",
                                      f"Right: more EPA per {s['noun']}",
                                      f"Up: better {s['y_name']}",
                                      "Up and to the right is elite"]):
                text(fig, 0.655, 0.59 - n * 0.055, line, 19, INK if n == 3 else MUTED, a=ak, weight="bold" if n == 3 else "semibold")
        # leader card
        pc = ease_out(prog(t, T["leader"] + 0.3, 0.5))
        if pc > 0:
            ac = a_sc * pc
            x0 = 0.63 + (1 - pc) * 0.03
            box(fig, x0, 0.25, 0.32, 0.5, fc=PANEL, ec=LINE, lw=1.5, a=ac)
            rect(fig, x0, 0.744, 0.32, 0.006, ACC, a=ac, z=3)
            full = f"{SL.get('first') or ''} {SL['name']}".strip()
            text(fig, x0 + 0.025, 0.69, full.upper(), fit(full, 50, 16), INK, a=ac, anton=True)
            tag(fig, x0 + 0.025, 0.625, nick(SL["team"]).upper(), 18, fc=team_ink(SL["team"]), a=ac)
            text(fig, x0 + 0.025, 0.535, ST.fmt_x(SL["x"]), 64, INK, a=ac, anton=True)
            text(fig, x0 + 0.025, 0.47, f"EPA per {s['noun']}", 19, MUTED, a=ac)
            text(fig, x0 + 0.025, 0.385, ST.fmt_y(SL["y"]), 64, INK, a=ac, anton=True)
            text(fig, x0 + 0.025, 0.32, s["y_name"], 19, MUTED, a=ac)
            text(fig, x0 + 0.025, 0.275, f"{SL['att']} {s['count']}  •  {s['n_qual']} qualified", 15, MUTED, a=ac, weight="semibold")
    if a_hi > 0:
        rows = s["history"]; n = len(rows)
        vals = [h["value"] for h in rows]
        lo = min(vals) - (max(vals) - min(vals)) * 0.6 - (0.01 if s["hook"] == "y" else 0.05)
        top = max(vals)
        fmt = ST.fmt_y if s["hook"] == "y" else ST.fmt_x
        row_h = min(0.054, 0.5 / max(1, n))
        for i, h in enumerate(rows):
            y = 0.72 - i * row_h
            p = ease_out(prog(t, T["hist"] + 0.2 + 0.05 * (n - 1 - i), 0.5))
            yy = f"'{h['season'] % 100:02d}"
            hl = said(t, h["name"]) and (said(t, yy) or said(t, str(h["season"])))
            if hl:
                rect(fig, 0.04, y - row_h * 0.48, 0.62, row_h * 0.96, HILITE, a=a_hi, z=1)
            col = ACC if h["is_leader"] else team_ink(h["team"])
            ww = 0.28 * (h["value"] - lo) / (top - lo) * p
            text(fig, 0.06, y, str(h["rank"]), 24, INK if h["is_leader"] else MUTED, a=a_hi, anton=True, ha="center")
            text(fig, 0.33, y, h["label"], 20 if h["is_leader"] else 19, INK, a=a_hi, ha="right")
            box(fig, 0.345, y - row_h * 0.34, max(ww, 0.003), row_h * 0.68, fc=col, a=a_hi * (1 if h["is_leader"] or hl else 0.85))
            text(fig, 0.345 + ww + 0.01, y, fmt(h["value"]), 22, INK, a=a_hi * clamp((p - 0.2) * 2), anton=True)
        other_rank = SL["rank_x"] if s["hook"] == "y" else SL["rank_y"]
        other = s["x_name"] if s["hook"] == "y" else s["y_name"]
        pr = ease_out(prog(t, T["rank"], 0.4))
        if pr > 0:
            ar = a_hi * clamp(pr * 2)
            box(fig, 0.7, 0.42, 0.25, 0.28, fc=PANEL, ec=LINE, lw=1.5, a=ar)
            rect(fig, 0.7, 0.694, 0.25, 0.006, ACC, a=ar, z=3)
            rk = SL["rank_y"] if s["hook"] == "y" else SL["rank_x"]
            text(fig, 0.825, 0.6, f"#{rk}" + ("*" if s.get("tied") else ""), 80, ACC, a=ar, anton=True, ha="center")
            text(fig, 0.825, 0.505, f"of {s['n_hist']} since {s['first_season']}", 20, INK, a=ar, ha="center")
            text(fig, 0.825, 0.46, f"{other}: #{other_rank}", 17, MUTED, a=ar, ha="center", weight="semibold")


# ------------------------------------------------------------------ STANDOUTS
def draw_standouts(fig, t, S, a):
    d = S["data"]
    k = active_item(S, t)
    for j, g in enumerate(d["groups"][:3]):
        x0 = 0.04 + j * 0.32
        on = k in (-1, 99) or k == j
        aa = a * (1.0 if on else 0.35)
        panel_head(fig, x0, 0.82, g["label"], "Total EPA this week" if g["metric"] == "epa" else "Receiving yards this week",
                   INK, aa, k == j)
        if j:
            rect(fig, x0 - 0.016, 0.2, 0.0015, 0.64, GRID, a=a, z=1)
        if g["metric"] == "epa":
            rows = [dict(name=r["name"], sub=f"{nick(r['team'])} • {r['plays']} plays", value=r["epa"], team=r["team"]) for r in g["rows"]]
            fmt = lambda v: f"{v:+.1f}"
        else:
            rows = [dict(name=r["name"], sub=f"{nick(r['team'])} • {r['plays']} tgts", value=r["yds"], team=r["team"]) for r in g["rows"]]
            fmt = lambda v: f"{v:g}"
        bar_rows(fig, t, x0, 0.64, 0.29, rows, S["start"] + 0.15 * j, a=aa, row_h=0.11, fmt=fmt,
                 hl=lambda r: said(t, r["name"].split()[-1]))


# ------------------------------------------------------------------ TRENDS
def draw_trends(fig, t, S, a):
    d = S["data"]
    allv = [v for r in d["risers"] + d["fallers"] for v in (r["before"], r["after"])]
    lo, hi = min(allv + [0]), max(allv + [0])
    pad = (hi - lo) * 0.12; lo, hi = lo - pad, hi + pad
    sub = f"EPA per dropback: Weeks 1–{d['split_week'] - 1}  →  Weeks {d['split_week']}–{d['week']}"
    def rows(j, x0, _y, aa):
        rs, col = (d["risers"], UP) if j == 0 else (d["fallers"], DOWN)
        X = lambda v: x0 + 0.02 + (v - lo) / (hi - lo) * 0.38
        zx = X(0)
        rect(fig, zx - 0.0007, 0.2, 0.0014, 0.53, FADED, a=aa, z=2)
        text(fig, zx, 0.185, "0", 13, MUTED, a=aa, ha="center")
        for i, r in enumerate(rs):
            y = 0.64 - i * 0.13
            p = ease_out(prog(t, S["start"] + 0.2 + 0.1 * i + 0.3 * j, 0.6))
            if p <= 0: continue
            if said(t, r["name"].split()[-1]):
                rect(fig, x0 - 0.008, y - 0.055, 0.436, 0.125, HILITE, a=aa, z=1)
            text(fig, x0, y + 0.045, r["name"], 21, INK, a=aa)
            text(fig, x0 + 0.42, y + 0.045, nick(r["team"]), 15, MUTED, a=aa, ha="right", weight="semibold")
            rect(fig, X(lo + pad * 0.2), y - 0.0015, 0.36, 0.003, GRID, a=aa)
            xb, xa = X(r["before"]), X(r["before"] + (r["after"] - r["before"]) * p)
            fig.patches.append(FancyArrowPatch((xb, y), (xa, y), transform=fig.transFigure, arrowstyle="-|>",
                                               mutation_scale=22, color=col, lw=4, alpha=clamp(aa), zorder=5))
            fig.patches.append(Ellipse((xb, y), 0.011, 0.011 * W / H, transform=fig.transFigure, fc=MUTED, alpha=clamp(aa), zorder=6))
            text(fig, xb, y - 0.035, f"{r['before']:+.2f}", 15, MUTED, a=aa, ha="center", weight="semibold")
            right = r["after"] >= r["before"]
            text(fig, xa + (0.014 if right else -0.014), y, f"{r['after']:+.2f}", 24, col, a=aa * clamp((p - 0.5) * 2),
                 ha="left" if right else "right", anton=True)
    two_panels(fig, t, S, [("HEATING UP", sub, UP), ("COOLING OFF", sub, DOWN)], rows, a)


# ------------------------------------------------------------------ FANTASY
def draw_fantasy(fig, t, S, a):
    d = S["data"]
    vmax = max(max(r["ppg"], r["xppg"]) for r in d["buy"] + d["sell"])
    sub = f"PPR points per game, Weeks {d['first_week']}–{d['week']}: actual vs expected from usage"
    def rows(j, x0, _y, aa):
        rs, col = (d["buy"], UP) if j == 0 else (d["sell"], DOWN)
        for i, r in enumerate(rs):
            y = 0.64 - i * 0.125
            p = ease_out(prog(t, S["start"] + 0.2 + 0.1 * i + 0.3 * j, 0.6))
            if p <= 0: continue
            if said(t, r["name"].split()[-1]):
                rect(fig, x0 - 0.008, y - 0.065, 0.436, 0.125, HILITE, a=aa, z=1)
            text(fig, x0, y + 0.035, r["name"], 21, INK, a=aa)
            text(fig, x0 + 0.42, y + 0.035, f"{r['pos']} • {nick(r['team'])}", 15, MUTED, a=aa, ha="right", weight="semibold")
            wa, we = 0.3 * r["ppg"] / vmax * p, 0.3 * r["xppg"] / vmax * p
            box(fig, x0, y - 0.012, max(wa, 0.003), 0.026, fc=team_ink(r["team"]), a=aa)
            box(fig, x0, y - 0.047, max(we, 0.003), 0.022, fc="none", ec=INK, lw=1.5, a=aa * 0.8, ls="--")
            text(fig, x0 + wa + 0.008, y + 0.001, f"{r['ppg']:g}", 22, INK, a=aa * p, anton=True)
            text(fig, x0 + we + 0.008, y - 0.036, f"exp {r['xppg']:g}", 14, MUTED, a=aa * p, weight="semibold")
            tag(fig, x0 + 0.42, y - 0.02, f"{r['diff']:+.1f}", 20, fc=col, a=aa * p, ha="right")
    two_panels(fig, t, S, [("BUY LOW", sub, UP), ("SELL HIGH", sub, DOWN)], rows, a)


# ------------------------------------------------------------------ MATCHUPS
def draw_matchups(fig, t, S, a):
    d = S["data"]
    vmax = max(r["implied"] for r in d["best"] + d["worst"])
    sub = f"Vegas implied points, Week {d['next_week']}"
    def rows(j, x0, _y, aa):
        rs = d["best"] if j == 0 else d["worst"]
        rr = [dict(name=f"{nick(r['team'])} vs {nick(r['opp'])}", sub="home" if r.get("home") else "away", value=r["implied"],
                   team=r["team"]) for r in rs]
        bar_rows(fig, t, x0, 0.64, 0.42, rr, S["start"] + 0.2 + 0.3 * j, a=aa, row_h=0.11, vmax=vmax, fmt=lambda v: f"{v:g}",
                 hl=lambda r: said(t, r["name"]))
    two_panels(fig, t, S, [("BEST SPOTS", sub, UP), ("TOUGHEST SPOTS", sub, DOWN)], rows, a)
    text(fig, 0.5, 0.155, "From betting lines. Context, not betting advice.", 16, MUTED, a=a, ha="center", weight="semibold")


# ------------------------------------------------------------------ OUTRO
def setup_outro(S):
    T = S["T"]
    T["sub"] = find(S, "lead", ["subscribe"], 0.9)
    T["close"] = part_start(S, "close", S["end"] + 5)


def draw_outro(fig, t, S, a):
    T, ep = S["T"], G["ep"]
    out = 1 - prog(t, T["close"], 0.35)
    p = ease_out(prog(t, S["start"], 0.5))
    text(fig, 0.5, 0.64, f"WEEK {ep['week']}", 130, INK, a=a * clamp(p * 2) * out, anton=True, ha="center")
    text(fig, 0.5, 0.49, "BY THE NUMBERS", 84, ACC, a=a * prog(t, S["start"] + 0.2, 0.4) * out, anton=True, ha="center")
    text(fig, 0.5, 0.39, "NEW EPISODE EVERY TUESDAY  •  NEW CHARTS ALL WEEK", 24, MUTED, a=a * prog(t, S["start"] + 0.4, 0.4) * out, ha="center")
    ps = ease_out(prog(t, T["sub"], 0.4))
    tag(fig, 0.5, 0.27, "SUBSCRIBE", 38, fc=INK, a=a * clamp(ps * 2) * out, ha="center")
    pc = ease_back(prog(t, T["close"], 0.45), 1.4)
    if pc > 0:
        logo(fig, 0.5, 0.53, 0.58 * (0.7 + 0.3 * pc), a=a * clamp(pc * 2))


SETUP = {"open": setup_open, "headlines": setup_headlines, "story": setup_story, "outro": setup_outro}
DRAW = {"open": draw_open, "headlines": draw_headlines, "story": draw_story, "standouts": draw_standouts,
        "trends": draw_trends, "fantasy": draw_fantasy, "matchups": draw_matchups, "outro": draw_outro}


# ------------------------------------------------------------------ frames + encoding
def frame(t):
    fig = plt.figure(figsize=(W, H), dpi=100, facecolor=PAPER)
    j = bisect.bisect_right(G["shows"], t) - 1
    S = G["segs"][j] if j >= 0 else None
    draw_top(fig, t, S)
    if S:
        a = prog(t, S["show"], 0.35) if j > 0 else 1.0
        DRAW[S["kind"]](fig, t, S, a)
        draw_card(fig, t, S)
    draw_caption(fig, t)
    return fig


def rgba(t):
    fig = frame(t)
    fig.canvas.draw()
    b = bytes(fig.canvas.buffer_rgba())
    plt.close(fig)
    return b


def _init(args):
    setup(*args)


def _encode(job):
    a, b, out = job
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{PX_W}x{PX_H}", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-threads", "1", out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    last, buf, drawn = None, None, 0
    for i in range(a, b):
        r = rep_frame(i)
        if r != last:
            buf, last = rgba(r / FPS), r
            drawn += 1
        pr.stdin.write(buf)
    pr.stdin.close()
    if pr.wait() != 0:
        raise RuntimeError(f"ffmpeg failed on frames {a}-{b}")
    print(f"  frames {a}-{b}: {drawn} drawn", flush=True)
    return drawn


def render_video(ep, scripts, timeline, teams, work, still_times=None):
    """Writes work/video_silent.mp4. Returns (n_frames, n_drawn, chapters)."""
    work.mkdir(parents=True, exist_ok=True)
    args = (ep, scripts, timeline, teams)
    setup(*args)
    if still_times:
        for tt in still_times:
            f = frame(tt); f.savefig(work / f"still_{tt:06.1f}.png", facecolor=PAPER); plt.close(f)
        return 0, 0, G["chapters"]
    n = int(math.ceil(G["dur"] * FPS))
    cores = os.cpu_count() or 2
    size = max(120, n // (cores * 6))
    parts = [(a, min(n, a + size), str((work / f"part_{k:04d}.mp4").resolve())) for k, a in enumerate(range(0, n, size))]
    # forkserver: fresh workers, so nothing inherited from the voice model's thread pools can stall them
    with mp.get_context("forkserver").Pool(cores, initializer=_init, initargs=(args,)) as pool:
        drawn = sum(pool.imap_unordered(_encode, parts, chunksize=1))
    lst = work / "parts.txt"
    lst.write_text("".join(f"file '{p[2]}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                    str(work / "video_silent.mp4")], check=True)
    for p in parts:
        os.remove(p[2])
    return n, drawn, G["chapters"]
