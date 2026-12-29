"""Draw the vertical (1080x1920) video frame by frame from a story, its script and the voice timeline."""
import math, textwrap, os
from multiprocessing import Pool
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm, patheffects as pe, transforms as mtr
from matplotlib.patches import FancyBboxPatch
from matplotlib.transforms import Bbox
from . import config as C, stories as ST

FPS, W, H = 30, 10.8, 19.2
BG, FG, MUTED, GRID, CARD, ACC = C.BG, C.FG, C.MUTED, C.GRID, C.CARD, C.ACCENT
LINE, FADED, MARKER = C.LINE, C.FADED, C.MARKER
for f in C.FONTS.glob("*.[ot]tf"):
    fm.fontManager.addfont(str(f))
ANTON = fm.FontProperties(fname=str(C.FONTS / "Anton-Regular.ttf"))
plt.rcParams["font.family"] = "Inter"
G = {}  # per-video state, filled by setup()


# ------------------------------------------------------------------ helpers
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def prog(t, t0, dur): return clamp((t - t0) / dur) if dur > 0 else float(t >= t0)
def ease_out(x): return 1 - (1 - x) ** 3
def ease_back(x, s=1.70158):
    if x <= 0: return 0.0
    x -= 1
    return x * x * ((s + 1) * x + s) + 1
def lum(h):
    r, g, b = [int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b
def orangeish(h):
    """Team oranges would look like the highlight color, so they're skipped."""
    import colorsys
    r, g, b = [int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    hh, ss, vv = colorsys.rgb_to_hsv(r, g, b)
    return 0.02 <= hh <= 0.11 and ss > 0.6 and vv > 0.6
def bright(team, fallback=FADED):
    """The team's first color that reads on the light background (no golds, silvers, whites or team oranges)."""
    t = G["teams"].get(team)
    if t is None: return fallback
    for c in t:
        try:
            if isinstance(c, str) and c.startswith("#") and lum(c) <= 0.55 and not orangeish(c): return c
        except ValueError:
            pass
    return fallback
def tcol(team, i=0):
    return bright(team)
def seg(name, which="start", default=None):
    s = G["seg"].get(name)
    return s[which] if s else default
def chunk_with(beat, needle, fallback_index=0):
    s = G["seg"].get(beat)
    if not s: return None
    for c in s["chunks"]:
        if needle and needle.lower() in c["text"].lower():
            return c["start"]
    ch = s["chunks"]
    return ch[min(fallback_index, len(ch) - 1)]["start"]


def setup(story, script, timeline, teams):
    from .writer import prof
    story = prof(story)
    G.clear()
    G.update(story=story, script=script, tl=timeline, teams=teams,
             seg={s["scene"]: s for s in timeline["segments"]}, dur=timeline["duration"] + 0.6)
    pts = story["points"]
    xs, ys = [p["x"] for p in pts], [p["y"] for p in pts]
    pad_x = (max(xs) - min(xs)) * 0.1
    G["XL"] = (min(xs) - pad_x, max(xs) + pad_x)
    pad_y = (max(ys) - min(ys)) * 0.1
    G["YL"] = (min(ys) - pad_y * 1.2, max(ys) + pad_y * 1.4)
    G["lead"], G["rest"] = pts[0], pts[1:]
    G["second"] = pts[1]
    G["kth"] = pts[story["gap"]["k"] - 1] if story["gap"] else None
    G["chunks"] = [c for s in timeline["segments"] for c in s["chunks"]]
    G["labels"] = solve_labels()
    G["card"] = place_card(story, G["XL"], G["YL"], G["lead"])
    G["ink2"] = bright(story["leader"]["team"], FG)


AX_RECT = (0.13, 0.335, 0.70, 0.455)


def place_card(story, XL, YL, lead):
    """Pick the stat card's corner: the one covering the fewest dots, never the leader's dot or name."""
    fx = lambda x: AX_RECT[0] + AX_RECT[2] * (x - XL[0]) / (XL[1] - XL[0])
    fy = lambda y: AX_RECT[1] + AX_RECT[3] * (y - YL[0]) / (YL[1] - YL[0])
    w = max(0.42, 0.27 + 0.0092 * max(len(story["x_per"]), len(story["y_name"])))
    h = 0.105
    lx, ly = fx(lead["x"]), fy(lead["y"])
    name_box = (lx - 0.04 - 0.016 * len(lead["label"]), ly - 0.03, lx + 0.03, ly + 0.03)
    best = None
    for i, (x0, y0) in enumerate([(0.15, 0.665), (0.83 - w, 0.665), (0.15, 0.36), (0.83 - w, 0.36)]):
        box = (x0 - 0.01, y0 - 0.01, x0 + w + 0.01, y0 + h + 0.01)
        hits = sum(box[0] <= fx(p["x"]) <= box[2] and box[1] <= fy(p["y"]) <= box[3] for p in story["points"])
        if not (name_box[2] < box[0] or name_box[0] > box[2] or name_box[3] < box[1] or name_box[1] > box[3]):
            hits += 100
        score = (hits, i)
        if best is None or score < best[0]:
            best = (score, (x0, y0, w))
    return best[1]


def scatter_axes(fig):
    ax = fig.add_axes(list(AX_RECT), facecolor=BG)
    for s in ax.spines.values(): s.set_visible(False)
    ax.set_xlim(*G["XL"]); ax.set_ylim(*G["YL"])
    return ax


def gap_rows():
    y0, y1 = G["YL"]
    return y0 + (y1 - y0) * 0.17, y0 + (y1 - y0) * 0.09


def solve_labels():
    """Greedy label placement: try 12 spots around each dot, keep the one with fewest collisions."""
    fig = plt.figure(figsize=(W, H), dpi=100)
    ax = scatter_axes(fig); fig.canvas.draw(); rend = fig.canvas.get_renderer()
    pt = fig.dpi / 72
    rest = G["rest"]
    dots = [(ax.transData.transform((p["x"], p["y"])), 9 * pt) for p in rest]
    L = G["lead"]; bx = ax.transData.transform((L["x"], L["y"]))
    blocked = [Bbox.from_extents(bx[0] - 30 - 20 * len(L["label"]), bx[1] - 40, bx[0] + 45, bx[1] + 40)]
    if G["story"]["gap"]:
        ga, gb = gap_rows()
        p0 = ax.transData.transform((G["kth"]["x"], gb - (G["YL"][1] - G["YL"][0]) * 0.03))
        p1 = ax.transData.transform((L["x"], ga + (G["YL"][1] - G["YL"][0]) * 0.06))
        blocked.append(Bbox.from_extents(p0[0], p0[1], p1[0], p1[1]))
    axbb = ax.get_window_extent()
    cands = [(12, 0, "left", "center"), (-12, 0, "right", "center"), (0, 12, "center", "bottom"), (0, -12, "center", "top"),
             (9, 9, "left", "bottom"), (9, -9, "left", "top"), (-9, 9, "right", "bottom"), (-9, -9, "right", "top"),
             (22, 18, "left", "bottom"), (-22, 18, "right", "bottom"), (22, -18, "left", "top"), (-22, -18, "right", "top")]
    def hit(bb, c, r):
        x = min(max(c[0], bb.x0), bb.x1); y = min(max(c[1], bb.y0), bb.y1)
        return (x - c[0]) ** 2 + (y - c[1]) ** 2 < r * r
    dens = [sum(np.hypot(*(p[0] - q[0])) < 90 for q in dots) for p in dots]
    # names the script says out loud (and the top of the chart) always get a label; in a crowded chart the rest
    # are dropped where they'd sit on another name
    st = G["story"]
    must = {G["second"]["label"]} | ({G["kth"]["label"]} if G["kth"] else set())
    must |= {p["label"] for p in rest if p["label"].split(". ")[-1] in set(st["middle"])}
    must |= {p["label"] for p in sorted(rest, key=lambda p: -p["x"])[:8]}
    order = sorted(range(len(rest)), key=lambda k: (rest[k]["label"] not in must, -dens[k]))
    placed, out = [], {}
    for k in order:
        p = rest[k]; best, cost_best, bb_best = None, 1e9, None
        for dx, dy, ha, va in cands:
            t = ax.annotate(p["label"], (p["x"], p["y"]), xytext=(dx, dy), textcoords="offset points",
                            ha=ha, va=va, fontsize=14, weight="semibold")
            bb = t.get_window_extent(rend).expanded(1.06, 1.15); t.remove()
            cost = 10 * sum(bb.overlaps(q) for q in placed) + 10 * sum(bb.overlaps(q) for q in blocked)
            cost += 6 * sum(hit(bb, c, r) for c, r in dots)
            if not (axbb.contains(bb.x0, bb.y0) and axbb.contains(bb.x1, bb.y1)): cost += 50
            cost += (abs(dx) + abs(dy)) / 40
            if cost < cost_best: best, cost_best, bb_best = (dx, dy, ha, va), cost, bb
        if cost_best >= 10 and p["label"] not in must and len(rest) > 45:
            out[p["label"]] = None; continue
        placed.append(bb_best); out[p["label"]] = best
    plt.close(fig)
    return out


# ------------------------------------------------------------------ layers
def draw_headline(fig, t):
    p = ease_back(prog(t, 0.0, 0.45)); a = clamp(p * 1.5)
    l1, l2 = G["script"]["headline"]
    size = 80 if max(len(l1), len(l2)) <= 20 else 70
    fig.text(0.5, 0.925, l1.upper(), ha="center", va="center", fontproperties=ANTON, fontsize=size * (0.7 + 0.3 * p), color=FG, alpha=a)
    fig.text(0.5, 0.862, l2.upper(), ha="center", va="center", fontproperties=ANTON, fontsize=size * (0.7 + 0.3 * p),
             color=G.get("ink2", FG), alpha=a)


def draw_subtitle(fig, t):
    s = G["story"]; th = seg("history")
    metric = s["y_name"] if s["hook"] == "y" else s["x_name"]
    if th is None or t < th + 0.3:
        txt = f"{s['subject']} with {s['min_att']}+ {s['count']} {s['qual']}  •  {s['season_label']}, {s['period_cap']}".replace("  •", " •").replace("  ", " ")
        txt = txt[0].upper() + txt[1:]
        a = prog(t, seg("axes"), 0.4)
    else:
        txt = f"{metric[0].upper() + metric[1:]}  •  {s['hist_cap'][0].upper() + s['hist_cap'][1:]} of every season since {s['first_season']}"
        a = prog(t, th + 0.3, 0.4)
    if a > 0:
        fig.text(0.5, 0.818, txt, ha="center", va="center", fontsize=19 if len(txt) < 62 else 16, color=MUTED, weight="semibold", alpha=a)


def draw_caption(fig, t):
    allc, cur = G["chunks"], None
    for i, c in enumerate(allc):
        nxt = allc[i + 1]["start"] if i + 1 < len(allc) else G["dur"]
        if c["start"] <= t < min(nxt, c["end"] + 0.45):
            cur = c; break
    if not cur: return
    p = ease_back(prog(t, cur["start"], 0.14), 2.2)
    txt = cur["text"].upper()
    key = any(ch.isdigit() for ch in txt) or any(ch in txt for ch in "#%+=")
    size = 70 if len(txt) <= 16 else (60 if len(txt) <= 22 else 50)
    kw = dict(bbox=dict(boxstyle="square,pad=0.22", fc=MARKER, ec="none")) if key else \
        dict(path_effects=[pe.withStroke(linewidth=10, foreground=BG)])
    fig.text(0.5, 0.215, txt, ha="center", va="center", fontproperties=ANTON, fontsize=size * (0.8 + 0.2 * p), color=FG, **kw)


LOGO = None
def _logo():
    global LOGO
    if LOGO is None:
        p = C.ROOT / "assets" / "brand" / "badge.png"
        LOGO = plt.imread(str(p)) if p.exists() else False
    return LOGO


def draw_footer(fig):
    s = G["story"]
    lg = _logo()
    if lg is not False:
        size = 0.075                                   # badge width as a fraction of frame width
        lax = fig.add_axes([0.30, 0.094 - size * W / H / 2, size, size * W / H])
        lax.imshow(lg); lax.axis("off"); lax.patch.set_alpha(0)
        fig.text(0.39, 0.094, C.CHANNEL_NAME.upper(), ha="left", va="center", fontproperties=ANTON, fontsize=28, color=FG)
    else:
        fig.text(0.5, 0.085, C.CHANNEL_NAME.upper(), ha="center", fontproperties=ANTON, fontsize=22, color=FG, alpha=0.9)
    fig.text(0.5, 0.045, f"Data: {s['credit']}  •  min. {s['min_att']} {s['count']}", ha="center", fontsize=15, color=MUTED)


def draw_hook(fig, t):
    s = G["story"]; L = s["leader"]; t_out = seg("axes"); th = seg("hook")
    if t >= t_out + 0.35: return
    best = min(L["rank_x"], L["rank_y"])
    metric = s["y_name"] if L["rank_y"] <= L["rank_x"] else s["x_name"]
    a_out = 1 - prog(t, t_out - 0.05, 0.4)
    p1 = ease_back(prog(t, th + 0.8, 0.5))
    if p1 > 0:
        fig.text(0.5, 0.58, f"#{best}" + ("*" if s.get("tied") else ""), ha="center", va="center", fontproperties=ANTON, fontsize=260 * (0.6 + 0.4 * p1),
                 color=FG, alpha=clamp(p1) * a_out)
        fig.patches.append(matplotlib.patches.Rectangle((0.5 - 0.14 * ease_out(clamp(p1)), 0.49), 0.28 * ease_out(clamp(p1)), 0.009,
                                                        transform=fig.transFigure, fc=ACC, ec="none", alpha=clamp(p1) * a_out))
    p2 = ease_out(prog(t, th + 2.0, 0.5))
    if p2 > 0:
        fig.text(0.5, 0.455, ("tied, " if s.get("tied") else "") + f"of {s['n_hist']} seasons since {s['first_season']}", ha="center", va="center",
                 fontsize=34, color=FG, weight="bold", alpha=p2 * a_out)
        sub = f"in {metric} on {s['nouns']} {s['through']}"
        if len(sub) > 58:                       # two balanced lines rather than one word on its own
            sub = textwrap.fill(sub, len(sub) // 2 + 8)
        fig.text(0.5, 0.43, sub, ha="center", va="top", linespacing=1.35,
                 fontsize=24, color=MUTED, weight="semibold", alpha=p2 * a_out)


def draw_scatter(fig, t):
    s = G["story"]; t_in, t_out = seg("axes"), seg("history", default=G["dur"])
    if t < t_in - 0.1 or t > t_out + 0.6: return
    XL, YL = G["XL"], G["YL"]
    a_scene = prog(t, t_in, 0.45) * (1 - prog(t, t_out, 0.5))
    ax = scatter_axes(fig)
    ax.grid(color=GRID, lw=1.2, alpha=a_scene); ax.set_axisbelow(True)
    ax.tick_params(colors=MUTED, labelsize=17, length=0)
    for lab in ax.get_xticklabels() + ax.get_yticklabels(): lab.set_alpha(a_scene)
    if s["y_kind"] == "pct":
        ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    if s["x_kind"] == "pct":
        ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    tx, ty, td = seg("axes_x", default=t_in + 4), seg("axes_y", default=t_in + 7), seg("dots", default=t_in + 10)
    px, py = ease_out(prog(t, tx, 0.4)), ease_out(prog(t, ty, 0.4))
    hx, hy = 1 - prog(t, ty, 0.5), 1 - prog(t, td, 0.5)
    if px > 0:
        fig.text(0.48, 0.302, f"{s['x_name']}  →  " + ("more points added" if s["x_kind"] == "epa" else "more"), ha="center", fontsize=20 + 3 * hx, weight="bold",
                 color=FG, alpha=px * a_scene)
        if hx > 0:
            ax.annotate("", xy=(XL[1] - (XL[1] - XL[0]) * 0.02, YL[0] + (YL[1] - YL[0]) * 0.03),
                        xytext=(XL[0] + (XL[1] - XL[0]) * 0.02, YL[0] + (YL[1] - YL[0]) * 0.03),
                        arrowprops=dict(arrowstyle="-|>", color=ACC, lw=5, mutation_scale=34, alpha=hx * px))
    if py > 0:
        fig.text(0.045, 0.56, f"{s['y_name'][0].upper() + s['y_name'][1:]}  →  higher is better", rotation=90, ha="center", va="center",
                 fontsize=19 + 3 * hy, weight="bold", color=FG, alpha=py * a_scene)
        if hy > 0:
            ax.annotate("", xy=(XL[0] + (XL[1] - XL[0]) * 0.012, YL[1] - (YL[1] - YL[0]) * 0.02),
                        xytext=(XL[0] + (XL[1] - XL[0]) * 0.012, YL[0] + (YL[1] - YL[0]) * 0.02),
                        arrowprops=dict(arrowstyle="-|>", color=ACC, lw=5, mutation_scale=34, alpha=hy * py))
    t_names, t_b = seg("dots_names", default=1e9), seg("leader", default=td + 4)   # no names spoken -> none highlighted
    t_gap = seg("gap", default=1e9)
    mids = set(s["middle"]); gapset = {G["second"]["label"]} | ({G["kth"]["label"]} if G["kth"] else set())
    dim_after_b = 1 - 0.55 * prog(t, t_b, 0.4)
    order = sorted(range(len(G["rest"])), key=lambda i: G["rest"][i]["x"])
    for rank_i, i in enumerate(order):
        r = G["rest"][i]
        p = prog(t, td + 0.05 * rank_i, 0.3)
        if p <= 0: continue
        sc = ease_back(p, 2.5)
        last = r["label"].split(". ")[-1]
        hi = last in mids and t_names <= t < t_b + 0.2
        in_gap = r["label"] in gapset and t >= t_gap
        a = a_scene * clamp(p * 2) * (1.0 if (hi or in_gap) else dim_after_b)
        if t_names <= t < t_b and not hi: a *= 0.3
        c1, c2 = tcol(r["team"], 0), tcol(r["team"], 1)
        ax.scatter(r["x"], r["y"], s=330 * sc * (1.6 if hi else 1), color=c1, edgecolor="white", lw=2, alpha=a, zorder=3)
        if hi or in_gap:
            ax.scatter(r["x"], r["y"], s=1000 if hi else 900, facecolor="none", edgecolor=FG, lw=2.5, alpha=a_scene, zorder=3)
        if G["labels"].get(r["label"]) is None:
            continue
        dx, dy, ha, va = G["labels"][r["label"]]
        ax.annotate(r["label"], (r["x"], r["y"]), xytext=(dx, dy), textcoords="offset points", fontsize=19 if hi else 14,
                    color=FG if (hi or in_gap) else MUTED, weight="bold" if (hi or in_gap) else "semibold",
                    alpha=a, zorder=5, ha=ha, va=va,
                    arrowprops=dict(arrowstyle="-", color=MUTED, lw=1.2, alpha=a, shrinkA=1, shrinkB=8) if math.hypot(dx, dy) > 18 else None,
                    path_effects=[pe.withStroke(linewidth=4, foreground=BG)])
    L = G["lead"]
    pb = prog(t, t_b + 0.1, 0.7)
    if pb > 0:
        y = L["y"] + (1 - ease_back(pb, 1.4)) * (YL[1] - YL[0]) * 0.15
        glow = 0.5 + 0.5 * math.sin((t - t_b) * 5)
        ax.scatter(L["x"], y, s=2600 + 600 * glow, color=ACC, alpha=0.18 * a_scene, zorder=3, lw=0)
        ax.scatter(L["x"], y, s=950, color=bright(L["team"], FG), edgecolor=ACC, lw=4, alpha=a_scene, zorder=4)
        ax.annotate(L["label"], (L["x"], y), xytext=(-26, 0), textcoords="offset points", ha="right", va="center",
                    fontsize=27, color=FG, weight="bold", alpha=clamp(pb * 2) * a_scene, zorder=5,
                    path_effects=[pe.withStroke(linewidth=5, foreground=BG)])
    # stat card
    t_st = seg("leader_stats")
    if t_st is not None:
        SL = s["leader"]
        ps = ease_back(prog(t, t_st, 0.35))
        ps2 = ease_back(prog(t, chunk_with("leader_stats", ST.fmt_y(SL["y"], s).rstrip("%").split(".")[0], 2), 0.35))
        card_a = (1 - prog(t, min(t_gap, t_out), 0.4)) * a_scene
        if ps > 0 and card_a > 0:
            cx, cy, cw = G["card"]
            fig.patches.append(FancyBboxPatch((cx, cy), cw * clamp(ps), 0.105, boxstyle="square,pad=0.006",
                                              transform=fig.transFigure, fc=CARD, ec=LINE, lw=2, alpha=card_a, zorder=10))
            fig.patches.append(matplotlib.patches.Rectangle((cx - 0.006, cy - 0.006), 0.008, 0.117, transform=fig.transFigure,
                                                            fc=ACC, ec="none", alpha=card_a, zorder=11))
            fig.text(cx + 0.02, cy + 0.07, f"{ST.fmt_x(SL['x'], s)} {s['x_short'].rstrip('%')}", fontproperties=ANTON, fontsize=44 * (0.7 + 0.3 * ps), color=FG,
                     alpha=clamp(ps) * card_a, va="center", zorder=11)
            fig.text(cx + 0.25, cy + 0.07, s["x_per"], fontsize=17, color=MUTED, weight="semibold", alpha=clamp(ps) * card_a, va="center", zorder=11)
            if ps2 > 0:
                fig.text(cx + 0.02, cy + 0.025, ST.fmt_y(SL["y"], s), fontproperties=ANTON, fontsize=44 * (0.7 + 0.3 * ps2), color=FG,
                         alpha=clamp(ps2) * card_a, va="center", zorder=11)
                fig.text(cx + 0.25, cy + 0.025, s["y_name"], fontsize=17, color=MUTED, weight="semibold", alpha=clamp(ps2) * card_a, va="center", zorder=11)
    # gap arrows
    if s["gap"] and t_gap < 1e9:
        Gp = s["gap"]; sec, kth = G["second"], G["kth"]
        ga, gb = gap_rows()
        t2 = chunk_with("gap", G["kth"]["label"].split(". ")[-1] if False else f"#{Gp['k']}", 3)
        for p, x0, x1, yv, col, lab, y0dot, y1dot in [
                (ease_out(prog(t, t_gap, 0.6)), sec["x"], L["x"], ga, ACC, f"+{Gp['value']:.2f}  {L['label']} over #2", sec["y"], L["y"]),
                (ease_out(prog(t, t2, 0.6)), kth["x"], sec["x"], gb, MUTED, f"{Gp['spread']:.2f}  #2 over #{Gp['k']}", kth["y"], sec["y"])]:
            if p <= 0: continue
            if col == ACC:
                xa, xb = x0, x0 + (x1 - x0) * p
            else:
                xa, xb = x1 - (x1 - x0) * p, x1
            ax.plot([x0, x0], [yv, y0dot], ls=":", color=col, lw=1.6, alpha=0.7 * a_scene)
            ax.plot([x1, x1], [yv, y1dot], ls=":", color=col, lw=1.6, alpha=0.7 * a_scene * p)
            ax.annotate("", xy=(xb, yv), xytext=(xa, yv), arrowprops=dict(arrowstyle="<|-|>", color=col, lw=4, mutation_scale=26, alpha=a_scene))
            ax.text((x0 + x1) / 2, yv + (YL[1] - YL[0]) * 0.012, lab, ha="center", va="bottom", fontsize=19, weight="bold",
                    color=FG, alpha=clamp(p * 1.5) * a_scene, path_effects=[pe.withStroke(linewidth=5, foreground=BG)])


def draw_history(fig, t):
    s = G["story"]; t_in = seg("history")
    if t_in is None or t < t_in + 0.2: return
    a_in = prog(t, t_in + 0.3, 0.45)
    t_top = seg("history_top", default=t_in + 6)
    if t < t_top + 0.5:
        a_tick = a_in * (1 - prog(t, t_top, 0.45))
        ch = G["seg"]["history"]["chunks"]
        t0, t1 = ch[min(1, len(ch) - 1)]["start"], ch[-1]["start"]
        yr = int(round(s["first_season"] + prog(t, t0, max(0.1, t1 - t0)) * (s["season"] - s["first_season"])))
        fig.text(0.5, 0.6, str(yr), ha="center", va="center", fontproperties=ANTON, fontsize=190, color=FG, alpha=a_tick)
        pc = ease_back(prog(t, t1, 0.4))
        if pc > 0:
            fig.text(0.5, 0.46, f"{s['n_hist']} SEASONS", ha="center", va="center", fontproperties=ANTON,
                     fontsize=72 * (0.7 + 0.3 * pc), color=MUTED, alpha=clamp(pc) * a_tick)
    if t < t_top: return
    rows = s["history"]; n = len(rows)
    vals = [h["value"] for h in rows]
    kind = s["y_kind"] if s["hook"] == "y" else s["x_kind"]
    lo = min(vals) - (max(vals) - min(vals)) * 0.6 - {"pct": 0.01, "epa": 0.05}.get(kind, 0.5)
    hi_ = max(vals) + (max(vals) - lo) * 0.18
    ax = fig.add_axes([0.30, 0.37, 0.55, 0.40], facecolor=BG)
    for sp in ax.spines.values(): sp.set_visible(False)
    ax.set_xlim(lo, hi_); ax.set_ylim(n - 0.4, -0.7); ax.set_xticks([]); ax.set_yticks([])
    a_b = prog(t, t_top, 0.4)
    hl_times = {}
    for i, h in enumerate(rows):
        yy = f"'{h['season'] % 100:02d}"
        for c in (G["seg"].get("history_names") or {}).get("chunks", []):
            if h["name"].lower() in c["text"].lower() and (yy in c["text"] or str(h["season"]) in c["text"]):
                hl_times[i] = c["start"]; break
    bt = mtr.blended_transform_factory(fig.transFigure, ax.transData)
    fmt = (lambda v: ST.fmt_y(v, s)) if s["hook"] == "y" else (lambda v: ST.fmt_x(v, s))
    for i, h in enumerate(rows):
        p = ease_out(prog(t, t_top + 0.15 + 0.12 * (n - 1 - i), 0.7))
        is_l = h["is_leader"]
        hl = i in hl_times and hl_times[i] <= t < hl_times[i] + 1.7
        col = ACC if is_l else bright(h["team"])
        w = (h["value"] - lo) * p
        ax.barh(i, w, left=lo, height=0.68, color=col, alpha=a_b * (1 if (is_l or hl) else 0.75), edgecolor=FG if hl else "none", lw=3)
        ax.text(lo - (hi_ - lo) * 0.005, i, h["label"], ha="right", va="center", clip_on=False,
                fontsize=(21 if is_l else 19) * min(1.0, 15 / max(1, len(h["label"]))), weight="bold",
                color=FG if (is_l or hl) else MUTED, alpha=a_b)
        ax.text(0.04, i, f"{h['rank']}", transform=bt, clip_on=False, ha="center", va="center",
                fontproperties=ANTON, fontsize=26 if h["rank"] < 100 else 20, color=FG if is_l else FADED, alpha=a_b)
        if p > 0.2:
            ax.text(lo + w + (hi_ - lo) * 0.015, i, fmt(h["value"]), va="center", ha="left", fontsize=24 if is_l else 20,
                    weight="bold", color=FG if is_l else MUTED, alpha=a_b * clamp((p - 0.2) * 2))
    L = s["leader"]
    other_rank = L["rank_x"] if s["hook"] == "y" else L["rank_y"]
    other_name = s["x_name"] if s["hook"] == "y" else s["y_name"]
    t_r, t_o = seg("history_rank"), seg("outro", default=G["dur"])
    if t_r is not None:
        pr = ease_back(prog(t, t_r, 0.4)) * (1 - prog(t, t_o, 0.3))
        if pr > 0:
            fig.patches.append(FancyBboxPatch((0.16, 0.285), 0.68, 0.06, boxstyle="square,pad=0.004",
                                              transform=fig.transFigure, fc=CARD, ec=LINE, lw=2, alpha=clamp(pr)))
            fig.text(0.5, 0.315, f"{other_name[0].upper() + other_name[1:]}:  #{other_rank} of {s['n_hist']}", ha="center", va="center",
                     fontsize=30 * (0.8 + 0.2 * pr), weight="bold", color=FG, alpha=clamp(pr))
    pg = ease_back(prog(t, t_o, 0.4))
    if pg > 0:
        gl = L["games_left"]
        txt = f"{gl} GAMES LEFT" if gl > 1 else ("1 GAME LEFT" if gl == 1 else "FINAL REGULAR-SEASON NUMBERS")
        fig.text(0.5, 0.315, txt, ha="center", va="center", fontproperties=ANTON, fontsize=40 * (0.7 + 0.3 * pg), color=BG,
                 alpha=clamp(pg), bbox=dict(boxstyle="square,pad=0.4", fc=FG, ec="none", alpha=clamp(pg)))


BIG = None
def _big_logo():
    global BIG
    if BIG is None:
        p = C.ROOT / "assets" / "brand" / "badge_512.png"
        BIG = plt.imread(str(p)) if p.exists() else False
    return BIG


def draw_stinger(fig, t):
    """Logo pops in for the catchphrases at the start and the end."""
    lg = _big_logo()
    if lg is False:
        return
    for beat, end in (("catch_intro", (seg("hook") or 0) + 0.5), ("catch_outro", G["dur"])):
        t0 = seg(beat)
        if t0 is None or t < t0 - 0.1 or t > end + 0.25:
            continue
        p = ease_back(prog(t, t0 - 0.1, 0.35), 2.0)
        a = clamp(prog(t, t0 - 0.1, 0.2)) * (1 - prog(t, end - 0.05, 0.3))
        if beat == "catch_outro":
            fig.patches.append(matplotlib.patches.Rectangle((0, 0.26), 1, 0.57, transform=fig.transFigure,
                                                            fc=BG, ec="none", alpha=0.92 * a, zorder=20))
        size = 0.56 * (0.6 + 0.4 * p)
        cx, cy = 0.5, 0.55
        lax = fig.add_axes([cx - size / 2, cy - size * W / H / 2, size, size * W / H], zorder=21)
        lax.imshow(lg, alpha=a); lax.axis("off"); lax.patch.set_alpha(0)


def frame(t):
    fig = plt.figure(figsize=(W, H), dpi=100, facecolor=BG)
    draw_headline(fig, t); draw_subtitle(fig, t); draw_hook(fig, t)
    draw_scatter(fig, t); draw_history(fig, t); draw_stinger(fig, t); draw_caption(fig, t); draw_footer(fig)
    return fig


def _init(args):
    setup(*args)

def _work(job):
    i, path = job
    if os.path.exists(path): return
    f = frame(i / FPS); f.savefig(path + ".tmp.png", facecolor=BG); plt.close(f)
    os.replace(path + ".tmp.png", path)


def render_frames(story, script, timeline, teams, frames_dir, still_times=None):
    frames_dir.mkdir(parents=True, exist_ok=True)
    args = (story, script, timeline, teams)
    if still_times:
        setup(*args)
        for tt in still_times:
            f = frame(tt); f.savefig(frames_dir / f"still_{tt:05.1f}.png", facecolor=BG); plt.close(f)
        return
    n = int((timeline["duration"] + 0.6) * FPS)
    jobs = [(i, str(frames_dir / f"f{i:05d}.png")) for i in range(n)]
    with Pool(os.cpu_count() or 2, initializer=_init, initargs=(args,)) as pool:
        pool.map(_work, jobs, chunksize=20)
    return n
