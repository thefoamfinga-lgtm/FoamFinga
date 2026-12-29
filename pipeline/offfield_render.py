"""Frames for the off-field Short (1080x1920, same look as the stats Shorts): the story as verified fact cards,
then his numbers, his share of the team, the record with and without him, and what it means."""
import os, textwrap
from multiprocessing import Pool
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
from . import render as R, config as C

FPS, W, H = R.FPS, R.W, R.H
BG, FG, MUTED, CARD, ACC, ANTON = R.BG, R.FG, R.MUTED, R.CARD, R.ACC, R.ANTON
LINE, FADED, UP, DOWN = R.LINE, R.FADED, "#1E8A4C", "#C0392B"
G = R.G
clamp, prog, ease_out, ease_back = R.clamp, R.prog, R.ease_out, R.ease_back


def setup(pick, num, script, timeline):
    G.clear()
    G.update(script=script, tl=timeline, pick=pick, num=num, seg={s["scene"]: s for s in timeline["segments"]},
             dur=timeline["duration"] + 0.6, chunks=[c for s in timeline["segments"] for c in s["chunks"]])
    order = [s["scene"] for s in timeline["segments"]]
    G["order"] = order
    c1, c2 = (num.get("team_cols") or {}).get(num.get("team"), ("#9ca3af", "#6b7280"))
    def lum(c):
        try:
            return R.lum(str(c))
        except Exception:
            return 0
    ok = lambda c: 0 < lum(c) <= 0.55 and not R.orangeish(str(c))
    G["tc"] = c1 if ok(c1) else (c2 if ok(c2) else MUTED)   # team color that reads on the light background


def window(scene):
    """(start, end) of a scene: from its first word to the next scene's first word."""
    if scene not in G["seg"]:
        return None
    i = G["order"].index(scene)
    t0 = G["seg"][scene]["start"]
    t1 = G["seg"][G["order"][i + 1]]["start"] if i + 1 < len(G["order"]) else G["dur"]
    return t0, t1


def alpha(t, scene):
    w = window(scene)
    if not w or t < w[0] - 0.15 or t > w[1] + 0.25:
        return 0.0
    return clamp(prog(t, w[0] - 0.15, 0.3)) * (1 - prog(t, w[1] - 0.05, 0.3))


def chunk_times(scene):
    return [c["start"] for c in G["seg"][scene]["chunks"]] if scene in G["seg"] else []


def draw_tag(fig, t):
    p = G["pick"]
    league = {"nfl": "NFL", "nba": "NBA", "cfb": "COLLEGE FOOTBALL"}[p["sport"]]
    fig.text(0.5, 0.818, f"OFF THE FIELD  •  {league}  •  REPORTING: {', '.join(p['sources']).upper()}", ha="center",
             va="center", fontsize=17, color=MUTED, weight="bold", alpha=clamp(prog(t, 0.2, 0.4)))


def draw_hook(fig, t):
    a = alpha(t, "hook")
    if a <= 0:
        return
    p, num = G["pick"], G["num"]
    sp = ease_back(prog(t, 0.4, 0.45), 2.2)
    kind = (p.get("kind") or "off the field").upper()
    size = 120 if len(kind) <= 10 else (96 if len(kind) <= 14 else 76)
    fig.text(0.5, 0.64, kind, ha="center", va="center", fontproperties=ANTON, fontsize=size * (0.6 + 0.4 * sp), color=FG,
             rotation=-5, alpha=a * clamp(sp),
             bbox=dict(boxstyle="square,pad=0.35", fc=CARD, ec=ACC, lw=8, alpha=a * clamp(sp)))
    who = p.get("player") or p.get("person") or num.get("team_name") or p["team"]
    pw = ease_out(prog(t, 1.0, 0.4))
    fig.text(0.5, 0.47, who.upper(), ha="center", va="center", fontproperties=ANTON, fontsize=78 if len(who) < 18 else 60,
             color=FG, alpha=a * pw)
    if num.get("team_name") and who != num["team_name"]:
        fig.text(0.5, 0.415, num["team_name"].upper(), ha="center", va="center", fontsize=28, weight="bold", color=G["tc"],
                 alpha=a * pw)


def draw_story(fig, t):
    a = alpha(t, "story")
    if a <= 0:
        return
    facts = [f["text"] for f in G["pick"]["facts"]]
    t0, t1 = window("story")
    step = (t1 - t0) / len(facts)
    y = 0.775
    for i, f in enumerate(facts):
        lines = textwrap.wrap(f, 40)
        h = 0.0254 * len(lines) + 0.032          # 27 pt text at 1.3 line spacing is ~0.025 of the frame per line
        pi = ease_out(prog(t, t0 + i * step - 0.1, 0.35))
        if pi > 0:
            on = t0 + i * step <= t < t0 + (i + 1) * step
            fig.patches.append(FancyBboxPatch((0.08, y - h), 0.84, h, boxstyle="square,pad=0.004",
                                              transform=fig.transFigure, fc=CARD, ec=LINE, lw=2, alpha=a * pi))
            if on:
                fig.patches.append(Rectangle((0.076, y - h - 0.004), 0.008, h + 0.008, transform=fig.transFigure, fc=ACC,
                                             ec="none", alpha=a * pi))
            fig.text(0.11, y - 0.015, "\n".join(lines), ha="left", va="top", fontsize=27, weight="semibold",
                     color=FG if on else MUTED, linespacing=1.3, alpha=a * pi)
        y -= h + 0.02
    fig.text(0.5, max(y - 0.005, 0.30), "via " + "  ·  ".join(G["pick"]["sources"]), ha="center", va="top", fontsize=20,
             color=MUTED, weight="bold", alpha=a)


def draw_numbers(fig, t):
    a = alpha(t, "numbers")
    if a <= 0:
        return
    num = G["num"]
    times = chunk_times("numbers")
    if num.get("tiles"):
        who = (num.get("player") or "").split()[-1].upper()
        fig.text(0.5, 0.76, f"{who}'S SEASON", ha="center", va="center", fontproperties=ANTON, fontsize=54, color=FG, alpha=a)
        for i, tile in enumerate(num["tiles"]):
            ts = times[i + 1] if i + 1 < len(times) else times[-1] + 0.6 * i
            p = ease_back(prog(t, ts, 0.35))
            if p <= 0:
                continue
            y = 0.655 - i * 0.12
            fig.patches.append(Rectangle((0.08, y - 0.05), 0.84, 0.1, transform=fig.transFigure, fc=CARD, ec=LINE, lw=2, alpha=a * clamp(p)))
            fig.patches.append(Rectangle((0.08, y - 0.05), 0.012, 0.1, transform=fig.transFigure, fc=G["tc"], ec="none", alpha=a * clamp(p)))
            fig.text(0.12, y, tile["v"], ha="left", va="center", fontproperties=ANTON, fontsize=84 * (0.7 + 0.3 * p), color=FG,
                     alpha=a * clamp(p))
            fig.text(0.52, y, "\n".join(textwrap.wrap(tile["label"], 20)), ha="left", va="center", fontsize=28, weight="bold",
                     color=FG, alpha=a * clamp(p), linespacing=1.2)
    elif num.get("team_stats"):
        _record_card(fig, t, a, times[0] if times else 0)


def _record_card(fig, t, a, t0):
    num = G["num"]; ts = num["team_stats"]
    p = ease_back(prog(t, t0, 0.4))
    fig.text(0.5, 0.74, num["team_name"].upper(), ha="center", va="center", fontproperties=ANTON, fontsize=50, color=G["tc"], alpha=a)
    fig.text(0.5, 0.6, ts["record"], ha="center", va="center", fontproperties=ANTON, fontsize=200 * (0.7 + 0.3 * p), color=FG,
             alpha=a * clamp(p))
    fig.text(0.5, 0.47, f"{ts['margin']:+.1f} POINTS PER GAME", ha="center", va="center", fontproperties=ANTON, fontsize=46,
             color=UP if ts["margin"] > 0 else DOWN, alpha=a * clamp(p))
    if num.get("rank"):
        r, n = num["rank"]
        fig.text(0.5, 0.41, f"#{r} of {n} in point margin", ha="center", va="center", fontsize=28, weight="bold", color=MUTED,
                 alpha=a * clamp(p))


def draw_share(fig, t):
    a = alpha(t, "share")
    if a <= 0 or not G["num"].get("share"):
        return
    sh = G["num"]["share"]
    t0 = window("share")[0]
    p = ease_back(prog(t, t0, 0.4))
    fig.text(0.5, 0.735, f"{sh['pct']}%", ha="center", va="center", fontproperties=ANTON, fontsize=150 * (0.7 + 0.3 * p),
             color=FG, alpha=a * clamp(p))
    fig.text(0.5, 0.645, f"OF THE TEAM'S {sh['what'].upper()}", ha="center", va="center", fontproperties=ANTON, fontsize=40,
             color=FG, alpha=a)
    top = max(b["value"] for b in sh["bars"])
    for i, b in enumerate(sh["bars"]):
        y = 0.575 - i * 0.065
        pb = ease_out(prog(t, t0 + 0.5 + 0.15 * i, 0.6))
        fig.text(0.29, y, b["name"], ha="right", va="center", fontsize=26 if b["me"] else 23, weight="bold",
                 color=FG if b["me"] else MUTED, alpha=a)
        w = 0.5 * b["value"] / top * pb
        fig.patches.append(Rectangle((0.31, y - 0.02), w, 0.04, transform=fig.transFigure, fc=ACC if b["me"] else FADED,
                                     ec="none", alpha=a))
        if pb > 0.3:
            fig.text(0.32 + w, y, f"{b['value']:,}", ha="left", va="center", fontsize=23, weight="bold",
                     color=FG if b["me"] else MUTED, alpha=a * clamp((pb - 0.3) * 2))


def draw_impact(fig, t):
    a = alpha(t, "impact")
    ww = G["num"].get("with_without")
    if a <= 0 or not ww:
        return
    times = chunk_times("impact") + [window("impact")[0] + 1.5]
    fig.text(0.5, 0.76, "THE TEAM'S RECORD", ha="center", va="center", fontproperties=ANTON, fontsize=50, color=FG, alpha=a)
    for i, (k, lab) in enumerate((("with_", "WITH HIM"), ("without", "WITHOUT HIM"))):
        g = ww[k]
        p = ease_back(prog(t, times[min(i, len(times) - 1)], 0.4))
        if p <= 0:
            continue
        x = 0.28 + 0.44 * i
        fig.text(x, 0.68, lab, ha="center", va="center", fontsize=28, weight="bold", color=MUTED, alpha=a * clamp(p))
        fig.text(x, 0.585, g["record"], ha="center", va="center", fontproperties=ANTON, fontsize=120 * (0.7 + 0.3 * p),
                 color=FG, alpha=a * clamp(p))
        fig.text(x, 0.49, f"{g['margin']:+.1f}", ha="center", va="center", fontproperties=ANTON, fontsize=56,
                 color=UP if g["margin"] > 0 else DOWN, alpha=a * clamp(p))
        fig.text(x, 0.445, "points per game", ha="center", va="center", fontsize=22, weight="semibold", color=MUTED, alpha=a * clamp(p))
        fig.text(x, 0.405, f"{g['games']} games", ha="center", va="center", fontsize=22, weight="semibold", color=MUTED, alpha=a * clamp(p))


def draw_means(fig, t):
    a = alpha(t, "means")
    if a <= 0:
        return
    if G["num"].get("team_stats"):
        _record_card(fig, t, a, window("means")[0])


def draw_outro(fig, t):
    a = alpha(t, "outro_cta")
    lg = R._big_logo()
    if a <= 0 or lg is False:
        return
    p = ease_back(prog(t, window("outro_cta")[0], 0.35), 2.0)
    size = 0.5 * (0.6 + 0.4 * p)
    lax = fig.add_axes([0.5 - size / 2, 0.55 - size * W / H / 2, size, size * W / H])
    lax.imshow(lg, alpha=a); lax.axis("off"); lax.patch.set_alpha(0)


def draw_footer(fig):
    lg = R._logo()
    if lg is not False:
        size = 0.075
        lax = fig.add_axes([0.30, 0.094 - size * W / H / 2, size, size * W / H])
        lax.imshow(lg); lax.axis("off"); lax.patch.set_alpha(0)
        fig.text(0.39, 0.094, C.CHANNEL_NAME.upper(), ha="left", va="center", fontproperties=ANTON, fontsize=28, color=FG)
    fig.text(0.5, 0.045, f"Reporting: {', '.join(G['pick']['sources'])}  •  Stats: {G['num']['credit']}", ha="center",
             fontsize=15, color=MUTED)


def frame(t):
    fig = plt.figure(figsize=(W, H), dpi=100, facecolor=BG)
    R.draw_headline(fig, t); draw_tag(fig, t)
    for f in (draw_hook, draw_story, draw_numbers, draw_share, draw_impact, draw_means, draw_outro):
        f(fig, t)
    R.draw_caption(fig, t); draw_footer(fig)
    return fig


def _init(args):
    setup(*args)


def _work(job):
    i, path = job
    if os.path.exists(path):
        return
    f = frame(i / FPS); f.savefig(path + ".tmp.png", facecolor=BG); plt.close(f)
    os.replace(path + ".tmp.png", path)


def render_frames(pick, num, script, timeline, frames_dir, still_times=None):
    frames_dir.mkdir(parents=True, exist_ok=True)
    args = (pick, num, script, timeline)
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
