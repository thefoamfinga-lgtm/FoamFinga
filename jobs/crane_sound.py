"""Music and sounds of the crane video."""
from mixdown import *
import mixdown


def claps(n=1):
    t = T(.09); return sum(hp(rnd.standard_normal(len(t)), 700) * np.exp(-t * 60) for _ in range(n)) * .5


def rotor(d, r0, r1):
    t = T(d); f = r0 + (r1 - r0) * t / d; p = np.cumsum(f) / SR; return lp(rnd.standard_normal(len(t)), 420) * np.maximum(0, np.sin(2 * np.pi * p)) ** 3 * 3.2 * np.minimum(1, t / .3)


def zap(f0, f1, d, g=1.0):
    t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR) * np.minimum(1, t / .01) * np.minimum(1, (d - t) / .05) * g


def muzak(put, a, b, vol):
    e, ch = .30, ((0, 4, 7, 11), (9, 12, 16, 19), (2, 5, 9, 12), (7, 11, 14, 17)); t, k = a, 0
    while t < b - .05:
        c = ch[(k // 4) % 4]; put(S.marimba(60 + c[k % 4]), t, vol); 
        if k % 4 == 0:
            put(tuba(36 + c[0], .5), t, vol * .8)
        t += e; k += 1


DROP, QUIET = "helicopter", ("boss_in_it", "wave", "well"); DROP_AT, STOP = 14.8, ("monday2", .74)            # with a real song: where its drop lands, and where it stops for the joke


def score(M, F, sh, end, rec, song):
    L = lambda s: sh[s][1] - sh[s][0]
    at = lambda s, u: sh[s][0] + u * L(s)
    if not mixdown.SONG:
        # the tune: sneaky, stops dead at the boss, comes back, runs away
        p = song(M, 0.0, sh["boss_in_it"][0], 0, .25, .215, .26, 1)
        p = song(M, sh["searching"][0], sh["faster"][0] + L("faster") * .66, p, .20, .165, .27, 2)
        song(M, sh["helicopter"][0], at("let_go", .56), p, .145, .098, .30, 3); M(drum("c"), sh["helicopter"][0], .5)
        muzak(M, sh["monday"][0], at("monday2", .74), .20)
    # sounds
    F(S.pop(64), .02, .4); F(S.bell(88, .9), .58, .18); F(rec("wind", 1.0, 1.0, L("high")), sh["high"][0], .30); F(zap(900, 260, 1.5, .10), at("high", .12))
    for k in range(6):                                          # a dull buzz for every no
        t = T(.13); F(np.sign(np.sin(2 * np.pi * (150 - 9 * k) * t)) * np.exp(-t * 12) * np.minimum(1, t / .004), sh["rejected"][0] + .12 + .20 * k, .13)
    for k in range(9):
        F(S.glass(76 + (0, 4, 7, 11, 12, 16, 19, 23, 24)[k], .7), sh["pretty"][0] + .1 + .09 * k, .07)
    F(rec("thunk"), at("pretty", .81), .7); F(rec("rummage", 1.0, 0, .25), at("pretty", .72), .2)
    F(rec("chain", .9), at("comes_up", .30), .45); F(rec("low_blast", 1.3, 0, 1.2), at("comes_up", .36), .4); F(rec("creak", 1.0, 0, 1.0), at("comes_up", .5), .22)
    b = sh["boss_in_it"][0]; F(rec("creak", 1.25, 0, .5), b + .05, .55); F(rec("wood_slam", 1.1), b + .42, .45); F(rec("wind", 1.0, 2.0, L("boss_in_it") + L("wave")), b, .32); F(rec("hinge", .8), sh["wave"][0] + .5, .30); F(rec("hinge", .7), sh["wave"][0] + 1.7, .30)
    F(zap(1500, 2100, .05, .20), at("wave", .62)); F(zap(1500, 2100, .05, .20), at("wave", .62) + .11)
    for k in range(6):
        F(S.pop(60 + 3 * k), at("searching", k / 6), .30)
    F(rec("thunk", .9), at("faster", .62), .8); F(zap(90, 520, L("faster") * .34, .22), at("faster", .66))
    h0, h1 = sh["helicopter"][0], at("let_go", .56); F(rotor(h1 - h0, 5, 11), h0, .55)
    for k, (r, d) in enumerate(((1.25, 0), (.95, .10), (1.45, .22), (.80, .34))):
        F(rec("scream_raw", r), sh["screaming"][0] + d, .26)
    F(rec("scream_fall", 1.15, 0, 1.2), sh["screaming"][0] + .15, .26); t = sh["clapping"][0]
    while t < sh["clapping"][1]:
        F(claps(), t, .75); t += 2 * math.pi / 21
    F(rec("thunk", .8), at("let_go", .33), .9); F(rec("snap"), at("let_go", .58), .8)
    a = sh["flies"][0]; F(zap(1900, 240, L("flies") * .70, .20), a); F(rec("scream_fall", 1.0, 0, L("flies") * .7) * np.linspace(1, .05, len(rec("scream_fall", 1.0, 0, L("flies") * .7))), a, .5); F(S.glass(96, 1.2), a + L("flies") * .70 + .2, .35)
    w = sh["well"][0]; F(rec("wind", 1.0, 3.0, L("well")), w, .30); F(zap(1500, 2100, .05, .22), at("well", .62)); F(zap(2100, 1500, .05, .22), at("well", .62) + .13)
    t = sh["monday"][0] + .2
    while t < at("monday2", .74):
        F(S.beep(76, .11), t, .16); t += .62
    F(rec("thunk", .8), at("monday2", .74), .9); F(zap(520, 45, .55, .4), at("monday2", .77))
