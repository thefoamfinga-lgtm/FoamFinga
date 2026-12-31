"""Music and sounds of the long crane video: those of crane_sound.py plus the new scenes."""
from crane_sound import *
import crane_sound as base, crane2


def megaphone(y):
    y = hp(lp(y, 3000), 520); y = np.tanh(y / (np.abs(y).max() + 1e-9) * 3.2); n = int(.11 * SR); z = y.copy(); z[n:] += .22 * y[:-n]; return z


def radio_voice(y):
    return np.tanh(hp(lp(y, 3400), 380) / (np.abs(y).max() + 1e-9) * 2.2)


FX = {7: radio_voice, 25: megaphone}
VOL = {8: 1.05, 13: 1.15, 17: 1.25, 25: 1.1, 27: 1.15}
GHOST = {7: lambda sh: [(sh["safety"][0] - .1, .45)], 13: lambda sh: [(sh["thanks"][0] + .1, .8), (sh["wave"][0] + .05, .8)], 27: lambda sh: [(sh["heard"][0] + .5, .8)]}
CALL = .22                                                    # the song while he is on the phone


def music(sh, end):
    """faint outside, full in his ear, low during the call, silent in mom's kitchen. The drop lands on the helicopter."""
    h, a = sh["helicopter"][0], crane.ins(); at = lambda t: DROP_AT + t - h; jump = 0.0
    while at(a) + jump < 0:
        jump += 4 * BAR
    start = at(0.0)
    while start < 0:
        start += 4 * BAR
    out_ = sh["airout"][0] + crane.OUT_AT; plug = sh["monday2"][0] + crane.UNPLUG * (sh["monday2"][1] - sh["monday2"][0]); j = sh["putdown"][0]
    R_ = [(a, sh["cool"][1], FULL), (sh["radio_kid"][0], sh["comes_up"][1], FULL), (sh["thanks"][0], sh["riding"][1], FULL), (sh["flyby"][0], sh["hired"][1], FULL), (sh["vibing"][0], sh["vibing"][1], FULL), (sh["mom"][0], sh["mom"][1], 0.0), (sh["call"][0], sh["call"][1], CALL),
          (sh["mom2"][0], sh["mom2"][1], 0.0), (sh["call2"][0], sh["call2"][1], CALL), (sh["where"][0], sh["where"][1], FULL), (sh["heard"][0], sh["flies"][1], FULL), (sh["airout"][0], out_, FULL)]
    cuts = sorted({0.0, a, j, plug, *[x for r in R_ for x in r[:2]]}); P, ears = [], []
    for x, y in zip(cuts, cuts[1:]):
        g = next((g for p, q, g in R_ if p <= x < q), FAINT); pos = start + x if x < a else at(x) + (jump if x < j else 0.0); P.append((x, y, pos, g))
        if g in (FULL, CALL):
            ears.append((x, y))
    return P, ears


def siren(d):
    t = T(d); f = 880 + 330 * np.sin(2 * np.pi * .9 * t); return np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.minimum(1, t / .1) * np.minimum(1, (d - t) / .1) * .14


def whoosh(d=.55):
    t = T(d); return lp(hp(rnd.standard_normal(len(t)), 250), 1500) * np.sin(np.pi * t / d) ** 3 * .8


def click():
    t = T(.12); return hp(rnd.standard_normal(len(t)), 1200) * np.exp(-t * 30) * .4


def score(F, X, sh, end, rec):
    quiet = [sh["mom"], sh["mom2"]]
    def F2(y, t, g=1.0):                                       # nothing from the building site in mom's kitchen
        y = np.array(y, dtype=float); n = int(.02 * SR)
        for a, b in quiet:
            i, k = int((a - t) * SR), int((b - t) * SR)
            if k > 0 and i < len(y):
                y[max(0, i):max(0, k)] = 0
        F(y, t, g)
    base.score(F2, X, sh, end, rec); L = lambda s: sh[s][1] - sh[s][0]; at = lambda s, u: sh[s][0] + u * L(s)
    F(rec("wind", 1.0, 2.0, L("safety")), sh["safety"][0], .20); 
    X(click(), sh["listen"][0], .6); X(click(), sh["listen"][1] - .1, .6); X(click(), sh["radio"][1] - .10, .5); X(click(), sh["radio_kid"][0] + .02, .5); X(click(), sh["radio_kid"][1] - .14, .5)
    for p in crane2.PASS:
        X(whoosh(), sh["flyby"][0] + p - .28, .55)
    X(zap(600, 760, .10, .18), sh["puzzle"][0] + .10); X(S.glass(84, .8), at("hired", .5), .12); X(S.glass(88, .8), at("hired", .5) + .07, .12)
    for k in range(2):                                         # his phone rings
        X(S.beep(88, .09), sh["mom"][0] + .16 * k - .02, .16)
    for s, r in (("call", 1.05), ("call2", 1.3)):
        X(rec("scream_raw", r, 0, max(.4, L(s) - .1)), sh[s][0] + .05, .17); X(whoosh(.8), sh[s][0] + L(s) * .42 - .4, .35)
    F(siren(L("cop")), sh["cop"][0], .55); X(siren(L("where")), sh["where"][0], .10)
    for k in range(2):                                         # the bird
        X(zap(760, 520, .13, .20) * np.sign(np.sin(2 * np.pi * 70 * T(.13))), at("where", .55) + .20 * k)
    d = L("letgo2"); k = sh["letgo2"][0] + crane2.LAND(d); X(zap(2300, 320, .95, .12), k - .95); X(rec("low_blast", 1.2, 0, 1.0), k - .02, 1.0); X(rec("wood_slam", 1.0), k, .8); X(rec("hinge", 1.0), k + .25, .35); F(rec("wind", 1.0, 3.0, L("hr") + d), sh["hr"][0], .22)
