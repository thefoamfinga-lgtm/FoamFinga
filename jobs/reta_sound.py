"""Music and sounds of the best friend video. He has the earbud in from the stage until the judges are done."""
from crane2_sound import *
import reta, bits, kit

FX, GHOST = {}, {18: lambda sh: []}
VOL = {17: 1.1, 21: 1.1}
OUTRO = 8 * BAR


def music(sh, end):
    h, a = sh["pose"][0], bits.ins("bud", "pose"); at = lambda t: DROP_AT + t - h; out_ = sh["last"][0] + reta.OUT_AT; R_ = [(a, sh["bud"][1]), (sh["freaky"][0], sh["fly"][0] + reta.POPS[0]), (sh["fly"][0] + .76, sh["fly"][1]), (sh["numberone"][0], sh["numberone"][1]), (sh["last"][0], out_)]
    cuts = sorted({0.0, a, out_, end - .02, *[x for r in R_ for x in r]}); P, ears = [], []
    for x, y in zip(cuts, cuts[1:]):
        full = any(p <= x < q for p, q in R_); pos = at(x)
        while pos < 0:
            pos += 4 * BAR
        P.append((x, y, pos, FULL if full else FAINT))
        if full and not (sh["fly"][0] <= x < sh["fly"][1]):          # the flight: music and the whole hall
            ears.append((x, y))
    return P, ears


def rub(d=.22, f0=700, f1=1500):
    """a balloon being rubbed"""
    t = T(d); f = f0 + (f1 - f0) * np.sin(np.pi * t / d) + 60 * np.sign(np.sin(2 * np.pi * 47 * t)); y = np.sin(2 * np.pi * np.cumsum(f) / SR); return np.tanh(3 * y * (.6 + .4 * np.sin(2 * np.pi * 90 * t))) * np.sin(np.pi * t / d) ** .5 * .28


def pop_():
    t = T(.16); return (hp(rnd.standard_normal(len(t)), 500) * np.exp(-t * 70) + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 45)) * .9


def raspberry(d):
    """a balloon letting go"""
    t = T(d); f = 95 + 70 * np.sin(2 * np.pi * 1.7 * t) ** 2 + 60 * t / d; p = np.cumsum(f) / SR; y = np.sign(np.sin(2 * np.pi * p) - .35) * (.6 + .4 * np.sin(2 * np.pi * 3 * p)); return (lp(y, 2600) * .5 + hp(rnd.standard_normal(len(t)), 2500) * .22) * np.minimum(1, t / .03) * np.linspace(1, .25, len(t))


def crowd(d, up=True):
    t = T(d); y = sum(lp(hp(rnd.standard_normal(len(t)), f), f * 1.7) * (1 + .5 * np.sin(2 * np.pi * r * t + k)) for k, (f, r) in enumerate(((350, 1.1), (700, 1.7), (1200, 2.3)))); return y * np.minimum(1, t / .25) * np.minimum(1, (d - t) / .3) * .30


def claps_(d):
    n = int(d * SR); y = np.zeros(n)
    for k in range(int(d * 38)):
        i = rnd.integers(0, max(1, n - 3000)); t = T(.05); c = hp(rnd.standard_normal(len(t)), 900) * np.exp(-t * 90) * rnd.uniform(.2, .6); y[i:i + len(c)] += c[:n - i]
    return y


def buzz(d):
    t = T(d); return np.sign(np.sin(2 * np.pi * (520 * t + 6 * np.sin(2 * np.pi * 7 * t)))) * .10 * np.minimum(1, t / .05)


def score(F, X, sh, end, rec):
    L = lambda s: sh[s][1] - sh[s][0]; at = lambda s, u: sh[s][0] + u * L(s); F(rec("vent", 1.0, 0, min(20, sh["signup"][0])), 0, .10)
    for k in range(int(L("walkin") / .483)):
        F(rec("thunk", 1.0), .08 + .483 * k, .40)
    for k in range(6):
        F(S.glass(84 + (0, 4, 7, 12, 16, 19)[k], .7), sh["mirror"][0] + .10 + .10 * k, .10)
    F(whoosh(.3), sh["dont"][0] + .05, .5); F(zap(1500, 2100, .05, .20), at("same", .78)); F(S.pop(60), at("proud", .1), .5); F(rec("wind", 1.0, 2.0, L("gary")), sh["gary"][0], .35); F(S.bell(50, 1.0), sh["gary"][0] + .02, .22)
    for k in range(3):
        F(rec("creak", 1.4, 0, .3), at("door", .08 + .27 * k), .6); F(rec("thunk", 1.1), at("door", .05 + .27 * k), .7)
    F(rec("creak", 1.5, 0, .3), at("lats_", .5), .4); F(zap(300, 900, .18, .25), sh["pump"][0] + .12); F(S.pop(80), sh["pump"][0] + .32, .5); F(S.glass(96, .5), at("bite", .05), .12); F(zap(1500, 2100, .05, .20), at("bite", .85))
    F(lp(hp(rnd.standard_normal(int(min(.9, L("signup")) * SR)), 1200), 4000) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 9 * T(min(.9, L("signup")))))) * .12, sh["signup"][0] + .05, 1.0); F(crowd(L("lineup")), sh["lineup"][0], .5)
    for k in range(int(L("squeak") / .349) + 1):
        F(rub(.16, 800, 1500 + 200 * (k % 2)), sh["squeak"][0] + .10 + .698 * k * .5, .85) if .10 + .349 * k < L("squeak") - .2 else None
    F(rub(.26, 600, 1300), at("pure", .72), .9); F(rub(.18, 900, 1700), at("pure", .88), .7); F(crowd(L("onstage") + L("bud")), sh["onstage"][0], .45); i = bits.ins("bud", "pose"); X(S.pop(60), i - .02, .8); X(rec("snap"), i - .01, .35)
    n = L("leaking") + L("freaky"); F(hp(rnd.standard_normal(int(n * SR)), 3000) * .10 * np.minimum(1, T(n)[:int(n * SR)] / .1), sh["leaking"][0], 1.0); X(hp(rnd.standard_normal(int(L("freaky") * SR)), 3500) * .05, sh["freaky"][0], 1.0)
    t = T(L("pose")); X(np.sin(2 * np.pi * np.cumsum(220 + 500 * (t / L("pose")) ** 2) / SR) * .05 * np.minimum(1, t / .2), sh["pose"][0]); [X(rub(.2, 700 + 150 * k, 1500 + 200 * k), sh["pose"][0] + L("pose") * (.45 + .17 * k), .6) for k in range(3)]
    a = sh["fly"][0]; [F(pop_(), a + p, 1.0) for p in reta.POPS]; F(raspberry(1.45), a + .76, 1.0); F(zap(400, 1400, .5, .10), a + .78); F(zap(1400, 300, .9, .10), a + 1.3); F(rec("wood_slam", 1.1), a + 2.38, .8); F(rec("thunk", .7), a + 2.38, 1.0)
    F(rec("creak", .9, 0, .5), sh["judge"][0], .3); F(S.pop(66), at("judge", .47), .5); w = sh["winner"][0]; F(crowd(L("winner")), w, .9); F(claps_(L("winner")), w, .9); [F(S.bell(m, 1.2), w + .05 + .11 * k, .20) for k, m in enumerate((72, 76, 79, 84))]
    X(S.pop(52), sh["last"][0] + reta.OUT_AT, .7); F(crowd(L("last") + L("topten")), sh["last"][0], .15); F(zap(1500, 2100, .05, .20), at("topten", .85))
    t = T(.55); F(np.sin(2 * np.pi * (2350 * t + 9 * np.sin(2 * np.pi * 26 * t))) * np.minimum(1, t / .02) * np.minimum(1, (.55 - t) / .05) * .22, sh["coach"][0] + .02); F(rec("vent", 1.0, 0, L("coach") + L("rule") + L("once") + L("lookat")), sh["coach"][0], .10); F(zap(1500, 2100, .05, .20), at("once", .82))
    d = L("lookat"); k = sh["lookat"][0] + d - 1.05; b = buzz(1.0) * np.r_[np.linspace(.05, 1, int(.75 * SR)), np.linspace(1, .2, len(T(1.0)) - int(.75 * SR))]; F(b, k - .80, .9); F(S.pop(84), k + .36, .7); F(zap(260, 900, .16, .3), k + .38)
