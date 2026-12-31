# "You lied on your resume" videos: how to make one

The same broke college grad (`KID` in `jobs/kit.py`: hoodie, backpack, graduation tassel on every hat), a new job he has no business doing, second person, dead serious narrator, he never notices anything is wrong. 30 to 35 seconds.

1. `jobs/NAME.json`: the lines (10 to 12, short, one joke each) and the voices with a description of each.
2. Actions > "narrator for a joke video" (`design.yml`): job = NAME, voices = JSON list. It checks its own reading and saves to `jobs/voice/NAME/VOICE/`. To keep a narrator, copy his `ref.wav` to `jobs/voice/VOICE.wav`.
3. `jobs/NAME.py`: `SHOTS` = (id, line, share of the line, build), `REST` = extra quiet, `TAGS` = yellow labels, `BLUR` = fast shots (drawn four times per frame, slow), `touch` = 2D effects. People and things are in `jobs/kit.py`.
4. Look: `python jobs/render.py NAME OUT --still [shot ...]`.
5. `python jobs/cut.py NAME times VOICE ...`, commit, Actions > "draw a joke video" (`joke.yml`): 20 jobs, about 20 minutes; the frames land as one silent mp4 in the branch `joke-frames`. One shot again: `render.py NAME OUT --part 0/1 --shot ID`.
6. `jobs/NAME_sound.py` = music and sounds, then `python jobs/cut.py NAME VOICE SILENT.mp4 OUT.mp4`.

The punchline has to be big in the picture: get close to a face. Whispers of detail in the distance are lost on a phone.
Original characters only. Music: public-domain tunes played by our own instruments. Sounds: CC0 (`yourlife/sfx/CREDITS.md`).
Nothing is posted from here.
