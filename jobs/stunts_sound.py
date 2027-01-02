"""Music and sounds of the stunts video. The song is the loudspeaker on the cart: it starts when he hits it, rolls away with him and drowns in the pool."""
from dumbass_sound import *
import stunts as D, kit

def shout(y):
    """a microphone that is a little too close to somebody screaming"""
    r = np.sqrt(np.mean(y[np.abs(y) > .02] ** 2)) + 1e-9; return np.tanh(y / r * .62).astype(np.float32)


FX, GHOST, VOL = {k: shout for k in range(30) if k not in (3, 28)}, {}, {3: .85, 28: .85}


def splash_(d=1.5):
    t = T(d); y = lp(rnd.standard_normal(len(t)), 1800) * np.exp(-t * 3.0) + hp(rnd.standard_normal(len(t)), 2500) * np.exp(-t * 2.2) * .35 + np.sin(2 * np.pi * (70 * t + 14 * (1 - np.exp(-t * 20)))) * np.exp(-t * 9) * .9; return y * np.minimum(1, t / .004)


def scratch(d=.28):
    t = T(d); f = 500 + 2600 * np.abs(np.sin(2 * np.pi * 5.2 * t)); return (np.sin(2 * np.pi * np.cumsum(f) / SR) * .4 + hp(rnd.standard_normal(len(t)), 1800) * .5) * np.sin(np.pi * t / d) ** .6 * .6


def music(sh, end):
    h = sh["ride"][0]; press = spot(sh, "theme", D.PRESS); wet = spot(sh, "splash", D.DROP_IN); P = []
    for a, b, g in ((0.0, press, FAINT), (press, sh["push"][0], FULL), (*sh["push"], (FULL * .95, FULL * .30)), (sh["ride"][0], sh["ninety"][0], FULL), (sh["ninety"][0], sh["fly"][0], FULL * .8), (*sh["fly"], FULL * .9), (sh["splash"][0], wet, (FULL * .5, FULL * .9)), (wet, end - .02, FAINT)):
        pos = DROP_AT + a - h
        while pos < 0:
            pos += 4 * BAR
        while pos + b - a > 70:
            pos -= 8 * BAR
        P.append((a, b, pos, g))
    return P, []


def score(F, X, sh, end, rec):
    L = lambda s: sh[s][1] - sh[s][0]; at = lambda s, u: spot(sh, s, u); beep = lambda s, u: F(zap(1500, 2100, .05, .20), at(s, u))
    F(S.pop(60), sh["post"][0] + .05, .5); F(S.pop(70), sh["eleven"][0] + .12, .8); [F(S.bell(72 + 2 * (i % 3), .4), sh["moms"][0] + .05 + .11 * i, .14) for i in range(int((L("moms") - .1) / .11))]
    beep("quits", .34); F(rec("thunk", 1.9), at("quits", .34) + .42, .35); F(crickets(L("creator")), sh["creator"][0], 1.0); F(rec("drops", 1.0, 0, 1.4), sh["still_in"][0], .30); F(crowd(L("still_in")), sh["still_in"][0], .45)
    k = at("helmet", .46); F(rec("bang", 1.3, 0, .5), k, .6); F(rec("gong_soft", 1.6, 0, .9), k, .18); [F(lp(hp(rnd.standard_normal(int(.07 * SR)), 1800), 7000) * .22, at("salad", .52) + .17 * i) for i in range(3)]
    F(rec("thunk", 1.2), at("versus", .03), .6); F(rec("thunk", 1.0), at("versus", .30), .7); [F(rec("thunk", 1.5), sh["noask"][0] + .15 * i, .5) for i in range(int(L("noask") / .15))]
    k = sh["kick"][0]; [F(rec("thunk", 1.5), k + .03 + .095 * i, .5) for i in range(5)]; F(rec("cine_slam", 1.1, 0, .6), k + D.HIT, .9); F(pop_(), k + D.HIT, .9); F(boing(), k + D.HIT + .02, .9); F(rec("scream_fall", 1.25, 0, .95), k + D.HIT + .08, .6); F(zap(500, 1900, .6, .14), k + D.HIT + .05)
    F(zap(1900, 2500, .5, .05), sh["lookup"][0]); F(scratch(), sh["pocket"][0], .7); F(boing(240, .4), sh["again"][0] + .02, .7); [F(rec("snap", 1.3), sh["cleats"][0] + .05 + .42 * i, .35) for i in range(int(L("cleats") / .42))]
    o = sh["orbit"][0]; F(rec("cine_slam", 1.1, 0, .5), o, .6); F(boing(), o + .02, .7); F(rec("scream_fall", 1.35, 0, L("orbit") - .1), o + .06, .45)
    F(rec("drops", 1.0, 0, 1.4), sh["rodeo"][0], .25); [F(whoosh(.22), sh["rodeo"][0] + .48 * i, .30) for i in range(int(L("rodeo") / .48))]; beep("there", .40); g = at("sitting", .50); F(rec("bass_trem", 1.0, 0, 1.2), g, .6); F(rec("creak", .6, 0, .5), g, .6)
    c = sh["chase"][0]; F(rec("scream_raw", 1.25, 0, L("chase")), c, .55); [F(rec("thunk", 1.6), c + .137 * i, .5) for i in range(int(L("chase") / .137))]; [F(rec("snap", .8), c + .25 + .37 * i, .45) for i in range(int((L("chase") - .3) / .37))]; F(scratch(.2), sh["pants"][0], .5)
    F(rec("chain", 1.3, 0, .6), sh["cart"][0], .6); F(rec("gong_soft", .8, 0, 1.6), sh["hill"][0], .35); F(rec("wind", 1.0, 1.0, L("hill") + L("nobrakes")), sh["hill"][0], .30); F(rec("creak", 1.5, 0, .4), at("nobrakes", .4), .4)
    X(S.pop(50), at("theme", D.PRESS), 1.0); y = rattle(L("push")); F(y * np.linspace(1.2, .25, len(y)), sh["push"][0], 1.0); r = sh["ride"][0]; w = sh["ride2"][1] - r; F(rattle(w, 1.4), r, .75); F(rec("scream_raw", 1.2, 0, L("ride") * .45), r + .05, .50); F(rec("wind", 1.2, 1.0, w), r, .30)
    F(whoosh(.55), at("ninety", .30), 1.0); F(rattle(.7, 1.6), at("ninety", .30), .9); beep("ninety", .30 + .36 / max(.5, L("ninety")))
    f = sh["fly"][0]; F(rec("wood_slam", 1.0), f - .03, .8); F(whoosh(.5), f, .9); F(rec("wind", 1.0, 1.0, L("fly")), f, .45); F(zap(1900, 2400, .07, .16), at("fly", .30)); F(zap(1900, 2400, .07, .16), at("fly", .40)); F(zap(1300, 420, .55, .14), at("fly", .66))
    a, s = sh["splash"][0], at("splash", D.DROP_IN); F(zap(1700, 500, max(.1, s - a), .10), a); F(splash_(), s, 1.1); F(rec("slam", 1.1), s, .7); F(crowd(.9), s + .1, .4); F(rec("drops", 1.0, 0, 1.4), at("stillin", .05), .5); F(crickets(L("stillin")), sh["stillin"][0], .6)
    [F(boing(420, .12), at("dry", .05) + .24 * i, .30) for i in range(int(L("dry") / .24))]; F(crowd(L("dry") * .55), at("dry", .42), .7); m = sh["medal"][0]; F(crowd(L("medal")), m, .7); F(claps_(L("medal")) * .5, m, .8); [F(S.bell(n, .9), m + .03 + .09 * i, .16) for i, n in enumerate((72, 76, 79, 84, 88))]
    F(crickets(L("nah")), sh["nah"][0], 1.0); F(scratch(.2), sh["nah"][0], .4); beep("record", .05); F(rec("thunk", .8), end - .32, .5)
