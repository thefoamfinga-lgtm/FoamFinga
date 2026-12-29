"""Four openings back to back: the same elevator and first line, four different stops. python -m yourlife.intro_demo OUT.mp4"""
import sys
from pathlib import Path
from types import SimpleNamespace

from . import elevator as lift, noir
from .claw import face
from .ink import BLUE, CAST

RED, ORANGE = (1.0, 0.13, 0.10), (1.0, 0.45, 0.05)
PICKS = [(dict(place="GOIÂNIA", year="1987", who=CAST["you"], color=BLUE), "This floor glows in the dark.", "glows", "Goy-ahnia, Brazil.", "Goiânia, Brazil."),
         (dict(place="CENTRALIA", year="1962", who=dict(CAST["old"], top=0.3), color=ORANGE, outside=lift.fire), "This floor is still on fire.", "on fire",
          "Centralia, Pennsylvania.", "Centralia, Pennsylvania."),
         (dict(place="LAKE NYOS", year="1986", who=dict(face(31), hair="long", hair_v=0.07, tone=0.5, mustache=False, stubble=False), color=RED, outside=lift.fog),
          "This floor went to sleep, and never woke up.", "never woke up", "Lake Nyos, Cameroon.", "Lake Nyos, Cameroon."),
         (dict(place="HALIFAX", year="1917", who=dict(CAST["brother"], hair="short", hair_v=0.3), color=(1.0, 0.80, 0.05), outside=lift.shards),
          "This floor was gone in seconds.", "gone in seconds", "Halifax, Canada.", "Halifax, Canada.")]
BEATS = []
for sp, tease, hot, say, line in PICKS:
    BEATS += [lift.beat(sp, tease, hot),
              dict(line=line, say=say, key=None, scene=lift.title(sp), over=lift.title_over(sp), pause=0.5, cam="slow", accent=sp["color"])]
if len(sys.argv) > 2:                                         # e.g. "1" = only the first stop
    BEATS = BEATS[:2 * int(sys.argv[2])]
if __name__ == "__main__":
    noir.build(SimpleNamespace(BEATS=BEATS, LEAD=0.12, ACCENT=BLUE), Path(sys.argv[1]))
