"""Remember finished scenes, so a change only re-renders the scenes it touches.

A scene's fingerprint is the compiled code of everything it can reach (its drawing functions, the sets, the renderer), its settings and
its timing. Comments and unrelated functions don't change it.
"""
import hashlib
import types
from pathlib import Path

OURS = ("yourlife", "__main__")                               # noir.py itself is "__main__" when it is run with python -m: its captions were not noticed until 12/29
ROOT = Path(__file__).resolve().parents[1] / ".cache" / "scenes"


def _code(co, h):
    h.update(co.co_code)
    for c in co.co_consts:
        if isinstance(c, types.CodeType):
            _code(c, h)
        elif isinstance(c, frozenset):
            h.update(repr(sorted(map(repr, c))).encode())
        elif not (isinstance(c, str) and len(c) > 60):       # not docstrings
            h.update(repr(c).encode())
    h.update(repr(co.co_names).encode())


def _names(co):
    out = set(co.co_names)
    for c in co.co_consts:
        if isinstance(c, types.CodeType):
            out |= _names(c)
    return out


def _plain(v, depth=0):
    if isinstance(v, (int, float, str, bool, type(None))):
        return True
    if depth < 4 and isinstance(v, (list, tuple)):
        return all(_plain(x, depth + 1) for x in v)
    return depth < 4 and isinstance(v, dict) and all(_plain(k) and _plain(x, depth + 1) for k, x in v.items())


def feed(v, h, seen, skip=()):
    """Hash a value; functions and classes from this package are followed into everything they call."""
    if _plain(v):
        h.update(repr(v).encode())
    elif isinstance(v, (list, tuple)):
        for x in v:
            feed(x, h, seen, skip)
    elif isinstance(v, dict):
        for k in sorted(v, key=str):
            h.update(str(k).encode()); feed(v[k], h, seen, skip)
    elif isinstance(v, type) and v.__module__.startswith(OURS):
        if id(v) not in seen:
            seen.add(id(v))
            for k in sorted(vars(v)):
                if callable(vars(v)[k]):
                    feed(vars(v)[k], h, seen, skip)
    elif isinstance(v, types.FunctionType) and v.__module__.startswith(OURS):
        if id(v) in seen or v.__name__ in skip:
            return
        seen.add(id(v))
        _code(v.__code__, h)
        for d in (v.__defaults__ or ()):
            feed(d, h, seen, skip)
        for c in (v.__closure__ or ()):
            try:
                feed(c.cell_contents, h, seen, skip)
            except ValueError:
                pass
        g, names = v.__globals__, _names(v.__code__)
        for n in sorted(names):
            x = g.get(n)
            if isinstance(x, types.ModuleType) and x.__name__.startswith("yourlife"):
                for m in sorted(names):
                    y = vars(x).get(m)
                    if isinstance(y, (types.FunctionType, type)) or (m.isupper() and not m.startswith("_") and _plain(y)):
                        feed(y, h, seen, skip)
            elif isinstance(x, (types.FunctionType, type)) or (n.isupper() and not n.startswith("_") and _plain(x)):
                feed(x, h, seen, skip)


SOUND = {"music", "swell", "pulse", "sfx", "clicks", "elevator", "say", "pause", "gap", "still", "line", "cap", "key", "min_dur"}


def look(b):
    """Only what can be seen."""
    return {k: v for k, v in b.items() if k not in SOUND}


def fingerprint(root, beats, k, timing, extra=()):
    h, seen = hashlib.sha256(), set()
    b, prev = beats[k], beats[k - 1] if k else {}
    changes = b.get("out") or prev.get("out")
    feed(root, h, seen, skip=() if changes else ("through",))     # scenes with a hard cut don't care about cuts.py
    feed(look(b), h, seen)
    feed([prev.get("out"), prev.get("eyes"), prev.get("cam")] if prev.get("out") else [], h, seen)
    if b.get("out") in ("burn", "drop") and k + 1 < len(beats):
        feed(look(beats[k + 1]), h, seen)
    feed(timing, h, seen); feed(list(extra), h, seen)
    return h.hexdigest()[:20]
