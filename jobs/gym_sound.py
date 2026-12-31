"""Music and sounds of the gym video. This time the friend has the earbud in, and you are on the outside."""
from crane2_sound import *
import gym, kit

FX, GHOST = {}, {}
VOL = {14: 1.1, 16: 1.1}


def music(sh, end):
    """very faint in the gym, full in his ear. The drop lands on the shot `song`."""
    h, a = sh["song"][0], gym.ins(); at = lambda t: DROP_AT + t - h; out_ = sh["dude"][0] + gym.OUT_AT; cuts = {0.0, a, out_, end - .02}; R_ = [(a, sh["bud"][1]), (sh["rip"][0], sh["rip"][1]), (sh["greatbody"][0], sh["song"][1]), (sh["dude"][0], out_)]
    for x, y in R_:
        cuts |= {x, y}
    cuts = sorted(cuts); P, ears = [], []
    for x, y in zip(cuts, cuts[1:]):
        full = any(p <= x < q for p, q in R_); pos = at(x)
        while pos < 0:
            pos += 4 * BAR
        P.append((x, y, pos, FULL if full else FAINT))
        if full:
            ears.append((x, y))
    return P, ears


def clank(g=1.0):
    t = T(.7); return sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, a, k in ((523, .5, 9), (1370, .35, 12), (2210, .25, 16), (3480, .15, 22))) * np.minimum(1, t / .001) * .5 * g


def score(F, X, sh, end, rec):
    L = lambda s: sh[s][1] - sh[s][0]; at = lambda s, u: sh[s][0] + u * L(s)
    F(rec("vent", 1.0, 0, min(20, sh["plates"][0])), 0, .10)
    for k in range(int(L("carry") / .35)):                      # his steps
        F(rec("thunk", .7), sh["carry"][0] + .10 + .35 * k, .55)
    F(rec("scream_raw", 1.35, 0, 1.0), .15, .10); F(S.pop(70), at("shape", .1), .4); F(S.bell(50, 1.2), at("die", .40), .30)
    F(S.pop(52), at("onebite", .5), .5); F(rec("creak", 1.6, 0, .4), at("onebite", .5), .25); F(whoosh(.4), at("pre", .30), .5); F(lp(hp(rnd.standard_normal(int(.35 * SR)), 400), 3000) * np.exp(-T(.35) * 9), sh["chalk"][0] + .08, .5); F(S.xylophone(84, .4), at("prepre", .1), .25)
    F(rec("creak", .8, 0, min(1.5, L("push"))), sh["push"][0] + .1, .4); F(rec("creak", 1.1, 0, .8), sh["notmoving"][0], .4); F(rec("wind", 1.0, 1.0, L("push") + L("notmoving") + L("brake") + L("roll")), sh["push"][0], .20)
    F(click(), at("brake", .85), 1.0); t = T(L("roll")); F(np.sign(np.sin(2 * np.pi * np.cumsum(55 + 130 * t / L("roll")) / SR)) * np.minimum(1, t / .05) * np.exp(-t * 1.2) * .3, sh["roll"][0], .5); F(rec("thunk", .8), sh["roll"][0] + .42, 1.0); F(rec("wood_slam", 1.2), sh["roll"][0] + .42, .45)
    for k in range(6):
        F(clank(), sh["plates"][0] + L("plates") * (.10 + .075 * k) + .13, .55); F(rec("metal_slam", 1.5, 0, .5), sh["plates"][0] + L("plates") * (.10 + .075 * k) + .13, .25)
    F(S.xylophone(88, .5), at("gotyou", .15), .3); F(rec("creak", 1.0, 0, .9), at("nospot", .2), .5); F(clank(.6), at("nospot", .55), .6); i = gym.ins(); X(S.pop(60), i - .02, .8); X(rec("snap"), i - .01, .35)
    for s in ("help1", "help2", "panini"):
        F(rec("creak", 1.2, 0, min(1.2, L(s))), sh[s][0], .35); F(clank(.4), at(s, .3), .3); F(clank(.4), at(s, .75), .3)
    r = at("rip", .62); y = hp(rnd.standard_normal(int(.32 * SR)), 1500) * np.sin(np.pi * T(.32)[:int(.32 * SR)] / .32) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 60 * T(.32)[:int(.32 * SR)]))); X(y, r - .10, .5); X(rec("cine_slam", 1.2, 0, 1.0), r, .45)
    for k in range(6):
        X(S.glass(84 + (0, 4, 7, 12, 16, 19)[k], .6), sh["greatbody"][0] + .15 + .12 * k, .08)
    F(rec("scream_raw", 1.2, 0, max(.3, L("song") - .1)), sh["song"][0] + .1, .5)
    for k in range(7):                                          # phones
        F(click(), at("film", .08 + .13 * k), .7); F(zap(2600, 1900, .03, .3), at("film", .08 + .13 * k), .5)
    p = at("panini", .42) + .14; F(whoosh(.4), p - .30, .7); F(rec("thunk", .7), p, 1.0); t = T(max(.3, sh["panini"][1] - p)); F(hp(rnd.standard_normal(len(t)), 2500) * (.6 + .4 * np.sin(2 * np.pi * 13 * t)) * np.exp(-t * .8) * .25, p, .6)
    F(S.bell(76, .8), sh["granny"][0] + .05, .15); c = sh["curl"][0]; F(whoosh(.35), c + .10, .5); F(clank(.7), c + .34, .7); F(S.bell(88, 1.2), c + .40, .22)
    for k in range(2):
        F(whoosh(.35), c + .55 + .84 * k, .35); F(clank(.4), c + .90 + .84 * k, .35)
    X(S.pop(52), sh["dude"][0] + gym.OUT_AT, .7)
    for k in range(5):
        F(S.glass(90 + (0, 5, 3, 7, 2)[k], .6), at("light", .1 + .17 * k), .08)
    F(S.pop(74), at("ceiling", .1), .3)
    for k in range(4):                                          # rubber arms
        F(zap(180, 330, .16, .3), at("noodles", .08 + .12 * k), .4)
    n = sh["legs"][0]; F(zap(900, 180, .55, .16), n + .10); F(whoosh(.3), n + .58, .5); F(S.pop(50), n + .80, .7); F(rec("thunk", 1.3), n + .80, .5); F(zap(1500, 2100, .05, .22), n + 1.45); F(zap(1500, 2100, .05, .22), n + 1.57)
