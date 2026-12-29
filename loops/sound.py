"""Sounds for the physics loops: synthesized instruments and public-domain melodies (all written here as notes).

Every video picks an instrument, a way of choosing notes (a melody, a rising scale, a pentatonic wander or chord
arpeggios) and a key, so the bounces never sound the same two days running. Nothing is sampled or licensed."""
import numpy as np

SR = 44100

# ------------------------------------------------------------------ public-domain melodies (MIDI, 60 = middle C)
MELODIES = {
    "Twinkle Twinkle": [60, 60, 67, 67, 69, 69, 67, 65, 65, 64, 64, 62, 62, 60, 67, 67, 65, 65, 64, 64, 62,
                        67, 67, 65, 65, 64, 64, 62, 60, 60, 67, 67, 69, 69, 67, 65, 65, 64, 64, 62, 62, 60],
    "Mary Had a Little Lamb": [64, 62, 60, 62, 64, 64, 64, 62, 62, 62, 64, 67, 67, 64, 62, 60, 62, 64, 64, 64,
                               64, 62, 62, 64, 62, 60],
    "Ode to Joy": [64, 64, 65, 67, 67, 65, 64, 62, 60, 60, 62, 64, 64, 62, 62, 64, 64, 65, 67, 67, 65, 64, 62,
                   60, 60, 62, 64, 62, 60, 60, 62, 62, 64, 60, 62, 64, 65, 64, 60, 62, 64, 65, 64, 62, 60, 62, 55],
    "Für Elise": [76, 75, 76, 75, 76, 71, 74, 72, 69, 60, 64, 69, 71, 64, 68, 71, 72, 64, 76, 75, 76, 75, 76,
                  71, 74, 72, 69, 60, 64, 69, 71, 64, 72, 71, 69],
    "Hall of the Mountain King": [57, 59, 60, 62, 64, 60, 64, 63, 59, 63, 62, 58, 62, 57, 59, 60, 62, 64, 60,
                                  64, 69, 67, 64, 60, 64, 67],
    "Jingle Bells": [64, 64, 64, 64, 64, 64, 64, 67, 60, 62, 64, 65, 65, 65, 65, 65, 64, 64, 64, 64, 62, 62,
                     64, 62, 67, 64, 64, 64, 64, 64, 64, 64, 67, 60, 62, 64, 65, 65, 65, 65, 65, 64, 64, 64,
                     67, 67, 65, 62, 60],
    "Frère Jacques": [60, 62, 64, 60, 60, 62, 64, 60, 64, 65, 67, 64, 65, 67, 67, 69, 67, 65, 64, 60, 67, 69,
                      67, 65, 64, 60, 60, 55, 60, 60, 55, 60],
    "Row Row Row Your Boat": [60, 60, 60, 62, 64, 64, 62, 64, 65, 67, 72, 72, 72, 67, 67, 67, 64, 64, 64, 60,
                              60, 60, 67, 65, 64, 62, 60],
    "London Bridge": [67, 69, 67, 65, 64, 65, 67, 62, 64, 65, 64, 65, 67, 67, 69, 67, 65, 64, 65, 67, 62, 67,
                      64, 60],
    "Happy Birthday": [60, 60, 62, 60, 65, 64, 60, 60, 62, 60, 67, 65, 60, 60, 72, 69, 65, 64, 62, 70, 70, 69,
                       65, 67, 65],
    "Korobeiniki": [76, 71, 72, 74, 72, 71, 69, 69, 72, 76, 74, 72, 71, 72, 74, 76, 72, 69, 69, 74, 77, 81,
                    79, 77, 76, 72, 76, 74, 72, 71, 71, 72, 74, 76, 72, 69, 69],
    "Can-Can": [60, 62, 65, 64, 62, 67, 67, 67, 69, 64, 65, 62, 62, 62, 65, 64, 62, 60, 72, 71, 69, 67, 65,
                64, 62, 60],
    "Brahms' Lullaby": [64, 64, 67, 64, 64, 67, 64, 67, 72, 71, 69, 69, 67, 62, 64, 65, 62, 62, 64, 65, 62,
                        65, 71, 69, 67, 71, 72],
    "Old MacDonald": [67, 67, 67, 62, 64, 64, 62, 71, 71, 69, 69, 67, 62, 67, 67, 67, 62, 64, 64, 62, 71, 71,
                      69, 69, 67],
    "When the Saints": [60, 64, 65, 67, 60, 64, 65, 67, 60, 64, 65, 67, 64, 60, 64, 62, 64, 64, 62, 60, 60,
                        64, 67, 67, 65, 64, 65, 67, 64, 60, 62, 60],
    "Yankee Doodle": [60, 60, 62, 64, 60, 64, 62, 60, 60, 62, 64, 60, 59, 60, 60, 62, 64, 65, 64, 62, 60, 59,
                      55, 57, 59, 60, 60],
    "Deck the Halls": [67, 65, 64, 62, 60, 62, 64, 60, 62, 64, 65, 62, 64, 62, 60, 59, 60],
    "We Wish You a Merry Christmas": [62, 67, 67, 69, 67, 66, 64, 64, 64, 69, 69, 71, 69, 67, 66, 62, 62, 71,
                                      71, 72, 71, 69, 67, 64, 62, 62, 64, 69, 66, 67],
    "Silent Night": [67, 69, 67, 64, 67, 69, 67, 64, 74, 74, 71, 72, 72, 67, 69, 69, 72, 71, 69, 67, 69, 67, 64],
    "Pop Goes the Weasel": [60, 60, 62, 62, 64, 67, 64, 60, 60, 60, 62, 62, 64, 60, 60, 60, 62, 62, 64, 67,
                            64, 60, 69, 62, 65, 64, 60],
    "Auld Lang Syne": [60, 65, 65, 65, 69, 67, 65, 67, 69, 65, 65, 69, 72, 74, 74, 72, 69, 69, 65, 67, 65, 67,
                       69, 65, 62, 62, 60, 65],
    "Amazing Grace": [60, 65, 69, 65, 69, 67, 65, 62, 60, 60, 65, 69, 65, 69, 67, 72, 69, 72, 69, 65, 60, 62,
                      65, 65, 62, 60],
    "Greensleeves": [69, 72, 74, 76, 77, 76, 74, 71, 67, 69, 71, 72, 69, 69, 68, 69, 71, 68, 64, 69, 72, 74,
                     76, 77, 76, 74, 71, 67, 69, 71, 72, 71, 69, 68, 66, 68, 69, 69],
    "Minuet in G": [74, 67, 69, 71, 72, 74, 67, 67, 76, 72, 74, 76, 78, 79, 67, 67, 72, 74, 72, 71, 69, 71,
                    72, 71, 69, 67, 66, 67, 69, 71, 67, 71, 69],
    "Eine kleine Nachtmusik": [67, 62, 67, 62, 67, 62, 67, 71, 74, 72, 69, 72, 69, 72, 69, 66, 69, 62],
    "Rondo alla Turca": [71, 69, 68, 69, 72, 74, 72, 71, 72, 76, 77, 76, 75, 76, 83, 81, 80, 81, 83, 81, 80,
                         81, 84],
    "Habanera": [74, 73, 72, 72, 71, 70, 69, 69, 68, 67, 66, 65],
    "The Entertainer": [62, 63, 64, 72, 64, 72, 64, 72, 72, 74, 75, 76, 72, 74, 76, 71, 74, 72],
    "Morning Mood": [67, 64, 62, 60, 62, 64, 67, 64, 62, 60, 62, 64, 62, 64, 67, 64, 67, 69, 64, 69, 67, 64, 62, 60],
    "Canon in D": [78, 76, 74, 73, 71, 69, 71, 73, 74, 73, 71, 69, 67, 66, 67, 64],
    "La Cucaracha": [60, 60, 60, 65, 69, 60, 60, 60, 65, 69, 65, 65, 64, 64, 62, 62, 60],
    "Oh! Susanna": [60, 62, 64, 67, 67, 69, 67, 64, 60, 62, 64, 64, 62, 60, 62],
    "Scarborough Fair": [62, 62, 69, 69, 64, 65, 64, 62, 69, 72, 74, 72, 69, 71, 67, 69],
}

PENTATONIC = [0, 2, 4, 7, 9]
MAJOR = [0, 2, 4, 5, 7, 9, 11]
PROGRESSION = [[0, 4, 7], [7, 11, 14], [9, 12, 16], [5, 9, 12]]       # I - V - vi - IV


class Notes:
    """Hands out the next pitch for each bounce, following the chosen strategy."""

    def __init__(self, rnd, strategy=None, melody=None):
        self.rnd = rnd
        self.strategy = strategy or rnd.choice(["melody", "melody", "melody", "rising", "pentatonic", "arp"])
        self.melody = melody or rnd.choice(list(MELODIES))
        self.key = rnd.choice([-5, -3, -2, 0, 0, 2, 3, 5])
        self.i = 0
        self.walk = 0

    @property
    def label(self):
        return self.melody if self.strategy == "melody" else {"rising": "rising scale", "pentatonic": "pentatonic",
                                                              "arp": "chord arpeggios"}[self.strategy]

    def next(self):
        i = self.i
        self.i += 1
        if self.strategy == "melody":
            m = MELODIES[self.melody]
            return m[i % len(m)] + self.key + (12 if (i // len(m)) % 2 else 0)
        if self.strategy == "rising":                            # climbs the scale, two octaves, then again
            n = i % 15
            return 60 + self.key + 12 * (n // 7) + MAJOR[n % 7]
        if self.strategy == "pentatonic":                        # a random walk that can't sound wrong
            self.walk = max(0, min(12, self.walk + self.rnd.choice([-2, -1, 1, 1, 2])))
            return 60 + self.key + 12 * (self.walk // 5) + PENTATONIC[self.walk % 5]
        chord = PROGRESSION[(i // 6) % 4]
        k = i % 6
        return 60 + self.key + chord[k % 3] + (12 if k >= 3 else 0)


# ------------------------------------------------------------------ instruments
def _t(dur):
    return np.arange(int(dur * SR)) / SR


def _f(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def pluck(m, dur=0.7):
    f, t = _f(m), _t(dur)
    return (np.sin(2 * np.pi * f * t) * np.exp(-t * 5) + 0.45 * np.sin(4 * np.pi * f * t) * np.exp(-t * 8)
            + 0.18 * np.sin(6 * np.pi * f * t) * np.exp(-t * 13))


def marimba(m, dur=0.6):
    f, t = _f(m), _t(dur)
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 9) + 0.25 * np.sin(2 * np.pi * 4.0 * f * t) * np.exp(-t * 30)


def bell(m, dur=1.4):
    f, t = _f(m), _t(dur)
    return np.sin(2 * np.pi * f * t + 2.2 * np.exp(-t * 2.5) * np.sin(2 * np.pi * 3.5 * f * t)) * np.exp(-t * 2.6)


def kalimba(m, dur=0.9):
    f, t = _f(m), _t(dur)
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 4.5) + 0.3 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-t * 22)


def glass(m, dur=1.6):
    f, t = _f(m + 12), _t(dur)
    return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t * 3)
            + 0.25 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-t * 6)) * np.exp(-t * 2.2)


def chip(m, dur=0.25):
    f, t = _f(m), _t(dur)
    return 0.45 * np.sign(np.sin(2 * np.pi * f * t)) * np.exp(-t * 9)


def blip(m, dur=0.18):
    """8-bit coin-style blip with a quick upward slide."""
    t = _t(dur)
    f = _f(m) * (1 + 0.5 * np.minimum(1, t / 0.04))
    return 0.4 * np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t * 14)


def triangle(m, dur=0.5):
    f, t = _f(m), _t(dur)
    return 0.9 * (2 / np.pi) * np.arcsin(np.sin(2 * np.pi * f * t)) * np.exp(-t * 6)


def beep(m, dur=0.16):
    f, t = _f(m + 12), _t(dur)
    return 0.7 * np.sin(2 * np.pi * f * t) * np.minimum(1, (dur - t) / 0.03)


def xylophone(m, dur=0.5):
    f, t = _f(m + 12), _t(dur)
    return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t * 20)) * np.exp(-t * 11)


def pop(m, dur=0.12):
    """A pitched bubble pop."""
    t = _t(dur)
    f = _f(m) * (1 + 1.5 * t / dur)
    return 0.8 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30)


def piano(m, dur=1.2):
    f, t = _f(m), _t(dur)
    out = sum(a * np.sin(2 * np.pi * k * f * t * (1 + 0.0004 * k * k)) * np.exp(-t * (2.2 + 1.3 * k))
              for k, a in ((1, 1.0), (2, 0.5), (3, 0.3), (4, 0.15), (5, 0.08)))
    return out * np.minimum(1, t / 0.003)


_HARP = {}


def harp(m, dur=1.1):
    """A plucked string (Karplus-Strong): a pluck-shaped wave fed round a loop one period long, so it rings at the
    note's pitch and mellows as it fades. The loop's two taps are weighted to tune it exactly, and high notes run
    at a higher sample rate so the loop doesn't choke them."""
    if (m, dur) in _HARP:
        return _HARP[(m, dur)]
    f = _f(m)
    over = 1 if f < 400 else 2 if f < 800 else 4 if f < 1600 else 8
    p = SR * over / f
    P = int(p)
    a = 1.0 - (p - P)                            # weight on y[n-P]; the rest on y[n-P-1] adds the fractional delay
    gain = np.exp(-1.0 / (0.55 * f))             # rings for about half a second at any pitch
    n = int(dur * SR)
    y = np.zeros(n * over + P + 1)
    x = np.arange(P + 1) / (P + 1)
    shape = np.where(x < 0.3, x / 0.3, (1 - x) / 0.7)          # the string pulled aside a third of the way along
    noise = np.random.default_rng(int(m * 31)).uniform(-1, 1, P + 1)
    y[:P + 1] = shape + 0.25 * noise
    y[:P + 1] -= y[:P + 1].mean()                              # no DC: it would never decay
    s = P + 1
    while s < len(y):
        e = min(s + P, len(y))
        y[s:e] = gain * (a * y[s - P:e - P] + (1 - a) * y[s - P - 1:e - P - 1])
        s = e
    out = y[:n * over]
    if over > 1:                                               # back down to SR, cutting everything above Nyquist
        out = np.fft.irfft(np.fft.rfft(out)[:n // 2 + 1], n)
    out = out * np.minimum(1, (dur - _t(dur)) / 0.05)
    out = 0.9 * out / (np.abs(out).max() or 1)
    _HARP[(m, dur)] = out
    return out


INSTRUMENTS = {"pluck": pluck, "marimba": marimba, "bell": bell, "kalimba": kalimba, "glass": glass,
               "chiptune": chip, "coin blip": blip, "triangle": triangle, "beep": beep, "xylophone": xylophone,
               "bubble pop": pop, "piano": piano, "harp": harp}


def mix(events, dur, notes, instrument, rnd, gap=0.065):
    """events: (time, kind, strength). Every 'hit' plays the next note (no faster than `gap` apart);
    'break' adds a crunch, 'end' plays a closing chord."""
    play = INSTRUMENTS[instrument]
    n = int(dur * SR) + 2 * SR
    out = np.zeros(n, np.float32)
    def add(a, at, vol):
        i = int(at * SR)
        if i >= n:
            return
        a = (vol * a).astype(np.float32)[: n - i]
        out[i:i + len(a)] += a
    last = -1.0
    for t, kind, s in sorted(events):
        if kind == "hit":
            if t - last < gap:
                continue
            last = t
            add(play(notes.next()), t, 0.5 * min(1.0, 0.5 + 0.5 * s))
        elif kind == "note":                         # a fixed pitch (pendulums): s is a pentatonic step, no gap limit
            d = int(s)
            add(play(52 + notes.key + 12 * (d // 5) + PENTATONIC[d % 5]), t, 0.28)
        elif kind == "break":
            noise = np.random.default_rng(int(t * 1000)).standard_normal(int(0.4 * SR))
            add(noise * np.exp(-np.arange(len(noise)) / (0.07 * SR)), t, 0.22)
            add(play(notes.next() + 12), t, 0.5)
        elif kind == "end":
            root = 60 + notes.key
            for j, m in enumerate((root, root + 4, root + 7, root + 12)):
                add(play(m, 1.6) if instrument not in ("chiptune", "coin blip", "beep", "bubble pop") else play(m), t + 0.07 * j, 0.42)
    out = out[: int(dur * SR)]
    return out / max(1.0, float(np.abs(out).max()) / 0.9)
