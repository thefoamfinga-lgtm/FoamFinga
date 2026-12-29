import importlib
import pkgutil

import pytest

pytest.importorskip("cairocffi")
pytest.importorskip("cv2")


def test_no_scene_change_repeats():
    """Every scene change in an episode is a different one."""
    from yourlife import cuts, episodes
    for m in pkgutil.iter_modules(episodes.__path__):
        cuts.check(importlib.import_module(f"yourlife.episodes.{m.name}").BEATS)
    with pytest.raises(ValueError):
        cuts.check([{"out": "eye"}, {"out": "eye"}])


def test_only_changed_scenes_are_redrawn():
    from yourlife import noir, reuse
    from yourlife.episodes import goiania as ep
    B = [dict(b) for b in ep.BEATS]
    prints = lambda: [reuse.fingerprint(noir.frames, B, k, [1.0]) for k in range(len(B))]
    before = prints()
    assert before == prints()
    B[5]["music"] = 9                                        # sound only
    assert before == prints()
    B[5]["cam"] = "dutch"                                    # one hard-cut scene
    assert [k for k, (a, b) in enumerate(zip(before, prints())) if a != b] == [5]
