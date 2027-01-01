"""Music and sounds of the DUMBASS video. The song is the loudspeaker on the cart: it starts when he hits it, rolls away with him, and ends inside the ambulance."""
from reta_sound import *
import dumbass as D, kit


def squeaky(y):
    """a voice that has just been kicked: higher, same length"""
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"asetrate={int(SR * 1.62)},aresample={SR},atempo=0.62", "-f", "f32le", "-"], input=y.astype(np.float32).tobytes(), capture_output=True, check=True); return np.frombuffer(p.stdout, np.float32).copy()


FX, GHOST = {13: squeaky}, {}
VOL = {13: .9}


def spot(sh, s, u):
    return sh[s][0] + u * (sh[s][1] - sh[s][0])


def music(sh, end):
    h = sh["ride"][0]; press = spot(sh, "theme", D.PRESS); slam = spot(sh, "lands", D.SLAM); P = []
    for a, b, g in ((0.0, press, FAINT), (press, sh["push"][0], FULL), (*sh["push"], (FULL * .95, FULL * .10)), (sh["ride"][0], sh["passing"][0], FULL), (sh["passing"][0], sh["flight"][0], FULL), (*sh["flight"], FULL * .9), (sh["lands"][0], slam, (FULL * .35, FULL * .8)), (slam, slam + .26, (FULL * .7, FULL * .35)), (slam + .26, sh["lands"][1], (FULL * .30, FULL * .06)), (sh["lands"][1], end - .02, FAINT)):
        pos = DROP_AT + a - h
        while pos < 0:
            pos += 4 * BAR
        while pos + b - a > 70:
            pos -= 8 * BAR
        P.append((a, b, pos, g))
    return P, []


def rattle(d, k=1.0):
    """a shopping cart on a bad road"""
    n = int(d * SR); y = np.zeros(n); t = 0.0
    while t < d - .05:
        i = int(t * SR); u = T(.045); f = rnd.uniform(1700, 4200); c = (np.sin(2 * np.pi * f * u) + .6 * np.sin(2 * np.pi * f * 1.52 * u)) * np.exp(-u * 95) * rnd.uniform(.3, 1.0); y[i:i + len(c)] += c[:n - i]; t += rnd.uniform(.022, .07) / k
    return (y * .16 + lp(rnd.standard_normal(n), 260) * .5) * np.minimum(1, T(d)[:n] / .03)


def boing(f=190, d=.5):
    t = T(d); return np.sin(2 * np.pi * np.cumsum(f * (1 + .35 * np.sin(2 * np.pi * 13 * t) * np.exp(-t * 5))) / SR) * np.exp(-t * 6) * .5


def crickets(d):
    t = T(d); return np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 31 * t) > 0) * ((t * 1.7) % 1 < .32) * .045


def score(F, X, sh, end, rec):
    L = lambda s: sh[s][1] - sh[s][0]; at = lambda s, u: spot(sh, s, u); day = lambda a, b, g=.07: F(rec("wind", 1.0, 2.0, min(12, sh[b][1] - sh[a][0])), sh[a][0], g)
    F(crickets(L("views")), sh["views"][0], .0); F(S.pop(60), sh["views"][0] + .14, .6); F(zap(1500, 2100, .05, .20), at("views", .8)); F(claps_(.5) * .5, sh["famous"][0] + .1, .5); F(crickets(L("famous")), sh["famous"][0] + .5, .9); day("famous", "getup")
    F(zap(1500, 2100, .05, .20), at("nine", .80)); [F(lp(hp(rnd.standard_normal(int(.10 * SR)), 1500), 5000) * .10, sh["fan"][0] + .2 + .16 * k, 1.0) for k in range(int(L("fan") * .55 / .16))]
    F(whoosh(.35), sh["getup"][0], .6); F(rec("gong_soft", 1.2, 0, 1.4), sh["getup"][0] + .05, .22); F(rec("bang", 1.2, 0, .5), at("welcome", .46), .35); F(crowd(.9), at("welcome", .46), .0)
    for k in range(4):
        F(S.bell(67, .35), sh["helmet"][0] + L("helmet") * (.32 + .12 * k), .22)
    F(zap(900, 300, .25, .12), at("helmet", .55)); F(rec("thunk", 1.2), at("standoff", .03), .6); F(rec("thunk", 1.2), at("standoff", .45), .6)
    k = sh["kick"][0]; [F(rec("thunk", 1.5), k + .03 + .095 * i, .5) for i in range(6)]; F(rec("cine_slam", 1.1, 0, .6), k + D.HIT, .8); F(pop_(), k + D.HIT, .9); F(boing(), k + D.HIT + .02, .9); F(rec("scream_fall", 1.25, 0, .95), k + D.HIT + .08, .55); F(zap(500, 1900, .6, .14), k + D.HIT + .05)
    F(boing(240, .4), sh["squeak"][0] + .02, .7); F(whoosh(.2), at("again", .1), .3); [F(rec("snap", 1.0), at("love", u), .45) for u in (.72, .84)]
    o = sh["over"][0]; F(rec("cine_slam", 1.1, 0, .5), o, .5); F(boing(), o + .02, .6); F(rec("scream_fall", 1.35, 0, L("over") - .1), o + .08, .38)
    F(rec("drops", 1.0, 0, 1.4), sh["ride_it"][0], .25); [F(whoosh(.22), sh["ride_it"][0] + .57 * i, .30) for i in range(int(L("ride_it") / .57))]; F(zap(1500, 2100, .05, .20), at("overthere", .85)); g = at("sitting", .52); F(rec("bass_trem", 1.0, 0, 1.2), g, .55); F(rec("creak", .6, 0, .5), g, .6)
    c = sh["chase"][0]; F(rec("scream_raw", 1.25, 0, L("chase")), c, .50); [F(rec("thunk", 1.6), c + .15 * i, .5) for i in range(int(L("chase") / .15))]; [F(rec("snap", .8), c + .25 + .37 * i, .4) for i in range(int((L("chase") - .3) / .37))]
    F(rec("chain", 1.3, 0, .6), sh["cartshot"][0], .6); F(rec("wood_slam", 1.1), sh["rampshot"][0], .7); F(rec("gong_soft", .8, 0, 1.6), sh["hillshot"][0], .35); F(rec("wind", 1.0, 1.0, L("hillshot") + L("brakes")), sh["hillshot"][0], .30); F(rec("creak", 1.5, 0, .4), at("brakes", .5), .4)
    X(S.pop(50), at("theme", D.PRESS), 1.0); p = sh["push"]; X(rattle(L("push")) * np.linspace(1, .12, len(rattle(L("push")))), p[0], 1.0) if False else None
    y = rattle(L("push")); F(y * np.linspace(1.2, .10, len(y)), p[0], 1.0); r = sh["ride"][0]; F(rattle(L("ride"), 1.4), r, .75); F(rec("scream_raw", 1.2, 0, L("ride") * .42), r + .05, .45); F(rec("wind", 1.2, 1.0, L("ride")), r, .30)
    F(whoosh(.55), sh["passing"][0], 1.0); F(rattle(L("passing"), 1.6), sh["passing"][0], .9); f = sh["flight"][0]; F(rec("wood_slam", 1.0), f - .03, .8); F(whoosh(.5), f, .9); F(rec("wind", 1.0, 1.0, L("flight")), f, .45); F(zap(1900, 2400, .07, .16), at("flight", .35)); F(zap(1900, 2400, .07, .16), at("flight", .45)); F(zap(1300, 420, .55, .14), at("flight", .68))
    a, s = sh["lands"][0], at("lands", D.SLAM); F(rec("scream_fall", 1.1, 0, s - a), a, .55); F(zap(1700, 500, s - a, .10), a); F(rec("metal_slam", 1.0, 0, 1.0), s, .9); F(rec("debris", 1.0, 0, .8), s, .5); F(rec("slam", 1.2), s + .24, .8); F(siren(max(.3, sh["lands"][1] - s - .3)), s + .30, .9)
    for i in range(int((sh["million"][1] - sh["cast"][0]) / .85)):
        x = sh["cast"][0] + .1 + .85 * i
        if not sh["viral"][0] <= x < sh["viral"][1]:
            F(np.sin(2 * np.pi * 980 * T(.07)) * .07, x)
    F(rec("creak", 1.3, 0, .3), at("cast", .05), .4); F(S.pop(70), at("selfie", .08), .5); F(zap(1500, 2100, .05, .20), at("selfie", .88)); v = sh["viral"][0]; [F(S.bell(m, .9), v + .03 + .10 * i, .16) for i, m in enumerate((72, 76, 79, 84, 88))]; [F(S.pop(70 + 3 * (i % 5)), v + .35 + .17 * i, .30) for i in range(int((L("viral") - .4) / .17))]
    F(rec("creak", 1.5, 0, .3), at("million", .38), .5); F(buzz(1.2) * .35, sh["dollars"][0] + .3, .30); F(zap(1500, 2100, .05, .20), at("dollars", .74))
