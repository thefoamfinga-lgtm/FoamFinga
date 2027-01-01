"""Music and sounds of the million dollar video. The song is the radio of the toy car: on when he switches it on, loud when grandma is near, gone when she is gone."""
from dumbass_sound import *
import least as D, kit

FX = {11: lambda y: y, 20: lambda y: y}
VOL, GHOST = {20: 1.05}, {}


def music(sh, end):
    h = sh["drift"][0]; press = spot(sh, "radio", D.PRESS); rd = sh["round_"]; n = sh["notany"]; go = n[1] - .55; P = [(0.0, press, FAINT), (press, sh["radio"][1], FULL * .85), (*sh["never"], FULL * .50), (*sh["drift"], FULL)]; w = 2 * math.pi / 4.6; t = rd[0]; k = 0
    near = lambda x: FULL * (.62 + .36 * -math.sin(-1.9 + (x - rd[0]) * 4.6))          # she comes close to us once every round
    while t < rd[1] - 1e-6:
        b = t + w / 6 if t + w / 6 < rd[1] - .05 else rd[1]; P.append((t, b, (near(t), near(b)))); t = b
    a, b = sh["wheels"]; m = (a + b) / 2; P += [(a, m, (FULL * .5, FULL)), (m, b, (FULL, FULL * .45)), (*sh["brother"], FULL * .40), (n[0], go, FULL * .60), (go, n[1], (FULL * .55, FULL * .04)), (sh["comment"][0], end - .02, FULL * .55)]; out = []
    for a, b, g in P:
        pos = DROP_AT + a - h
        while pos < 0:
            pos += 4 * BAR
        while pos + b - a > 70:
            pos -= 8 * BAR
        out.append((a, b, pos, g))
    return out, []


def beep_no():
    t = T(.5); return np.sign(np.sin(2 * np.pi * 190 * t)) * ((t < .18) | (t > .27)) * .12


def screech(d):
    """small tyres"""
    t = T(d); f = 900 + 130 * np.sin(2 * np.pi * 5.5 * t) + 60 * np.sin(2 * np.pi * 23 * t); return (np.sin(2 * np.pi * np.cumsum(f) / SR) * .6 + hp(rnd.standard_normal(len(t)), 2500) * .25) * np.minimum(1, t / .04) * np.minimum(1, (d - t) / .08) * .16


def motor(d, f0=150, f1=210):
    t = T(d); f = np.linspace(f0, f1, len(t)) + 8 * np.sin(2 * np.pi * 9 * t); return lp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 1500) * .07


def score(F, X, sh, end, rec):
    L = lambda s: sh[s][1] - sh[s][0]; at = lambda s, u: spot(sh, s, u); q = sh["pose_"][0]
    for k in range(int(L("pose_") * 2.6) + 1):
        F(rec("snap", 1.0), q + k / 2.6, .40); F(whoosh(.16), q + k / 2.6 - .05, .30)
    [F(S.glass(84 + (0, 4, 7, 12, 16)[k % 5], .5), sh["rain_"][0] + .05 + .16 * k, .09) for k in range(int(L("rain_") / .16))]; F(lp(hp(rnd.standard_normal(int(L("rain_") * SR)), 1800), 6000) * .05, sh["rain_"][0], 1.0); F(rec("bang", 1.3, 0, .4), sh["check"][0] + .08, .35); F(whoosh(.25), sh["check"][0], .5); F(zap(1500, 2100, .05, .20), at("nine2", .80)); F(whoosh(.25), sh["thumbn"][0] + .03, .5); F(S.bell(84, .8), sh["thumbn"][0] + .18, .16)
    F(rec("thunk", .9), at("circ", .02), .5); F(crickets(L("expo") * .4), at("expo", .62), .9); l = sh["leave"][0]; [F(whoosh(.22), l + .22 + .05 * k, .9) for k in range(3)]; F(zap(700, 2200, .18, .16), l + .22); F(crickets(L("leave") - .6), l + .62, 1.2); F(rec("wind", 1.0, 2.0, sh["notgiving"][1] - l), l, .12)
    for s in ("grandma", "driveway", "notgiving"):
        [F(rec("snap", 2.2, 0, .03), sh[s][0] + .21 * k, .12) for k in range(int(L(s) / .21))]
    F(rec("chain", 1.4, 0, .9), sh["buys"][0], .30); F(rattle(L("buys")) * .6, sh["buys"][0], .7); F(rec("thunk", 1.0), at("allofit", .37), .9); F(beep_no(), sh["declined"][0] + .02, 1.0); F(beep_no(), sh["declined2"][0] + .0, .6); F(rec("gong", 1.3, 0, 1.4), sh["declined2"][0] + .05, .22)
    a = sh["wild"][0]; n = sh["day99"][1] - a; F(crickets(n), a, 1.2); F(rec("drum_rub_a", 1.0, 0, 1.6), a + .1, .25); [F(zap(1900 + 300 * (k % 2), 2600, .09, .07), a + .5 + .83 * k) for k in range(int(n / .83))]; F(zap(1500, 2100, .05, .20), at("eleven", .82)); F(S.bell(79, 1.0), sh["pizza"][0] + .02, .22); F(S.bell(84, 1.0), sh["pizza"][0] + .14, .20)
    s = sh["sheet"][0]; t = T(L("sheet")); F(hp(rnd.standard_normal(len(t)), 700) * np.exp(-((t * 17) % 1) * 7) * np.linspace(.03, .16, len(t)), s, 1.0); F(rec("cymbal_bow", 1.2, 0, 1.2), sh["toy"][0], .18); F(whoosh(.3), sh["toy"][0], .8); b = T(.16); F(np.sign(np.sin(2 * np.pi * 560 * b)) * .08, at("toy", .45)); F(np.sign(np.sin(2 * np.pi * 560 * b)) * .08, at("toy", .62)); F(zap(1500, 2100, .05, .20), at("toddlers", .82)); F(S.pop(50), at("radio", D.PRESS), 1.0); [F(rec("snap", .9), at("never", u), .5) for u in (.74, .86)]
    d = sh["drift"][0]; n = sh["wheels"][1] - d; F(rec("cine_slam", 1.1, 0, .5), d, .5); [F(screech(min(1.1, n - 1.3 * k)), d + 1.3 * k, .9) for k in range(int(n / 1.3) + 1) if n - 1.3 * k > .3]; F(motor(n), d, .9); F(whoosh(.5), at("wheels", .3), .9); F(rec("thunk", 1.5), at("brother", .02), .4); [F(rec("thunk", 1.6), sh["brother"][0] + .185 * i, .45) for i in range(int(L("brother") / .185))]
    n0, n1 = sh["notany"]; go = n1 - .55; F(motor(go - n0, 150, 160), n0, .7); F(screech(.35), go, 1.0); y = motor(.55, 200, 420); F(y * np.linspace(1.3, .2, len(y)), go, 1.0); F(zap(700, 2400, .5, .10), go)
    F(rec("wind", 1.0, 2.0, L("lost") + L("twelve") + L("onemore")), sh["lost"][0], .22); [F(S.bell(m, .8), sh["lost"][0] + .1 + .30 * k, .14) for k, m in enumerate((67, 66, 65, 64))]; F(S.pop(60), sh["twelve"][0] + .12, .6); F(zap(1500, 2100, .05, .20), at("onemore", .86)); [F(S.pop(64 + 4 * k), sh["comment"][0] + .39 * k, .5) for k in range(int(L("comment") / .39))]
