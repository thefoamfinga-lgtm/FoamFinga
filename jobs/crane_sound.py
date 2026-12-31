"""Music and sounds of the crane video."""
from mixdown import *
import crane, kit


def claps(n=1):
    t = T(.09); return sum(hp(rnd.standard_normal(len(t)), 700) * np.exp(-t * 60) for _ in range(n)) * .5


def rotor(d, r0, r1):
    t = T(d); f = r0 + (r1 - r0) * t / d; p = np.cumsum(f) / SR; return lp(rnd.standard_normal(len(t)), 420) * np.maximum(0, np.sin(2 * np.pi * p)) ** 3 * 3.2 * np.minimum(1, t / .3)


def zap(f0, f1, d, g=1.0):
    t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR) * np.minimum(1, t / .01) * np.minimum(1, (d - t) / .05) * g


DROP_AT, BAR = 32 * 60 / 130, 4 * 60 / 130                    # the song's big drop: beat 32 at 130 beats a minute
FAINT, FULL = .055, .92
VOL = {8: 1.15, 13: 1.15}
GHOST = {8: lambda sh: [(sh["thanks"][0] + .1, .8), (sh["wave"][0] + .05, .8)], 13: lambda sh: [(sh["heard"][0] + .5, .8)]}


def music(sh, end):
    """The song is faint until the earbud goes in. The drop lands on the helicopter. Faint again whenever we stand outside, and after he takes it out."""
    h, a = sh["helicopter"][0], crane.ins(); at = lambda t: DROP_AT + t - h; j = sh["putdown"][0]; jump = 0.0
    while at(a) + jump < 0:                                    # before the drop there may not be enough song: start four bars later and go back while it is faint
        jump += 4 * BAR
    out_ = sh["airout"][0] + crane.OUT_AT; plug = sh["monday2"][0] + crane.UNPLUG * (sh["monday2"][1] - sh["monday2"][0])
    P = [(0.0, a, at(0.0) + 16 * BAR, FAINT), (a, sh["boss_in_it"][0], at(a) + jump, FULL), (sh["boss_in_it"][0], j, at(sh["boss_in_it"][0]) + jump, FAINT), (j, sh["thanks"][0], at(j), FAINT)]
    full = [("thanks", "riding"), ("vibing", "vibing"), ("heard", "flies")]; ears = [(a, sh["boss_in_it"][0])]
    t = sh["thanks"][0]
    for x, y in full:
        if sh[x][0] > t:
            P.append((t, sh[x][0], at(t), FAINT))
        P.append((sh[x][0], sh[y][1], at(sh[x][0]), FULL)); ears.append((sh[x][0], sh[y][1])); t = sh[y][1]
    P += [(t, out_, at(t), FULL), (out_, plug, at(out_), FAINT)]; ears.append((t, out_)); return P, ears


def alarm(d):
    """a car alarm far away"""
    t = T(d); return np.sign(np.sin(2 * np.pi * np.where((t * 2.2) % 1 < .5, 780, 620) * t)) * .10


def score(F, X, sh, end, rec):
    L = lambda s: sh[s][1] - sh[s][0]
    at = lambda s, u: sh[s][0] + u * L(s)
    F(S.pop(64), .02, .4); F(S.bell(88, .9), .58, .18)
    for k in range(6):                                          # a dull buzz for every no
        t = T(.13); F(np.sign(np.sin(2 * np.pi * (150 - 9 * k) * t)) * np.exp(-t * 12) * np.minimum(1, t / .004), sh["rejected"][0] + .12 + .20 * k, .13)
    F(S.pop(74), sh["birds"][0] + .35, .4); F(zap(1500, 2100, .05, .20), at("stare", .55)); F(zap(1500, 2100, .05, .20), at("stare", .55) + .12); F(rec("wind", 1.0, 3.0, L("stare")), sh["stare"][0], .30)
    F(rec("wind", 1.0, 1.0, L("high") + .4), sh["high"][0], .34); F(zap(900, 260, 1.0, .10), at("high", .10)); i = crane.ins(); F(rec("wind", 1.0, 2.0, max(.2, i - sh["earbud"][0])), sh["earbud"][0], .22); X(S.pop(60), i - .02, .8); X(rec("snap"), i - .01, .35)
    for k in range(9):
        X(S.glass(76 + (0, 4, 7, 11, 12, 16, 19, 23, 24)[k], .7), sh["pretty"][0] + .1 + .09 * k, .07)
    X(rec("thunk"), at("pretty", .81), .7); F(rec("chain", .9), at("comes_up", .30), 1.0); F(rec("low_blast", 1.3, 0, 1.2), at("comes_up", .36), 1.0)
    b = sh["boss_in_it"][0]; F(rec("creak", 1.25, 0, .5), b + .05, .55); F(rec("wood_slam", 1.1), b + .42, .45); F(rec("wind", 1.0, 2.0, L("boss_in_it") + L("putdown")), b, .32); F(rec("hinge", .8), sh["putdown"][0] + .3, .25)
    for k in range(4):
        X(S.pop(60 + 3 * k), at("searching", k / 4), .22)
    X(rec("thunk", .9), at("faster", .62), .8); X(zap(90, 520, L("faster") * .34, .18), at("faster", .66))
    h0, h1 = sh["helicopter"][0], at("let_go", .56); F(rotor(h1 - h0, 5, 11), h0, .62)
    for x in ("screaming", "dontlet"):
        for k, (r, d) in enumerate(((1.25, 0), (.95, .10), (1.45, .22), (.80, .34))):
            y = rec("scream_raw", r, 0, max(.3, L(x) - d)); F(y, sh[x][0] + d, .24 if x == "screaming" else .10)
    F(rec("scream_raw", 1.1), sh["vibing"][0] + .1, .5)
    X(rec("thunk", .8), at("let_go", .33), .9); X(rec("snap"), at("let_go", .58), .7)
    a = sh["flies"][0]; n = L("flies") * .7; X(zap(1900, 240, n, .20), a); y = rec("scream_fall", 1.0, 0, n); F(y * np.linspace(1, .05, len(y)), a, 1.0); X(S.glass(96, 1.2), a + n + .2, .35)
    w = sh["airout"][0]; k = w + crane.OUT_AT; X(S.pop(52), k, .6); F(rec("wind", 1.0, 3.0, L("airout")), w, .34); F(rec("low_blast", 1.0, 0, 1.0), k + .20, .16); F(alarm(sh["airout"][1] - k - .55), k + .55, .30); F(rec("scream_raw", 1.0), k + .8, .035); F(zap(1500, 2100, .05, .22), at("airout", .90))
    e = at("monday2", crane.UNPLUG); t = sh["monday"][0] + .2
    while t < e:
        F(S.beep(76, .11), t, .15); t += .62
    F(rec("thunk", .8), e, .9); F(zap(520, 45, .55, .4), e + .03)
