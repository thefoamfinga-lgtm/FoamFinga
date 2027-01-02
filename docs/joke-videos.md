# "You lied on your resume" videos: how to make one

The same broke college grad (`KID` in `jobs/kit.py`: hoodie, backpack, graduation tassel on every hat), a new job he has no business doing, second person, dead serious narrator, he never notices anything is wrong. 30 to 35 seconds.

1. `jobs/NAME.json`: `lines` = `[who, words]` (or `["", seconds]` for a shot without words), `voices` = a description per voice, `refs` = what each voice says when it is designed, `pitch` = where it should sit in Hz (grown man, excited: 140 to 170; gruff boss: 115).
2. Actions > "narrator for a joke video" (`design.yml`): job = NAME, voices = JSON list. It checks its own reading and the pitch and saves to `jobs/voice/NAME/VOICE/`. A voice with a saved `jobs/voice/VOICE.wav` is used again (`refs` must hold the words of that recording). The narrator is then lowered: `python tools/deepen.py jobs/voice/NAME/narrator 155` (once per recording).
3. `jobs/NAME.py`: `SHOTS` = (id, line, share of the line, build), `REST` = extra quiet, `TAGS` = yellow labels, `BLUR` = fast shots (drawn four times per frame, slow), `touch` = 2D effects. People and things are in `jobs/kit.py`. `bounce(t)` moves on the beat, `talk()` flaps a mouth.
4. Look: `python jobs/render.py NAME OUT --still [shot ...]`.
5. `python jobs/cut.py NAME times`, commit, Actions > "draw a joke video" (`joke.yml`): 20 jobs, 25 to 35 minutes; the frames land as one silent mp4 in the branch `joke-frames-NAME`. One shot again: `render.py NAME OUT --part 0/1 --shot ID`.
6. `jobs/NAME_sound.py` = sounds and where the song is loud or faint, then `python jobs/cut.py NAME SILENT.mp4 OUT.mp4 jobs/music/la_playa.mp3`.

**The earbud:** without it the song is very faint and the world is loud; with it the song is full and the world is dull (`ears`). Everything he gets wrong, he gets wrong because he can't hear. Cut between both sides.
The song may only be cut and turned up or down. Its drop lands on the biggest gag. The mp3 stays out of this repo (`jobs/music/` is ignored).
The punchline has to be big in the picture: get close to a face.
Original characters only. Sounds: CC0 (`yourlife/sfx/CREDITS.md`).
**Posting:** put the mp4s in the branch `joke-queue`, the caption in `jobs/queue.json`, then run `joke_post.yml` with `now ID` (only when the owner says so; `look` shows what is live). It never posts the same video twice; `history/jokes.json` = what went out.

**Changing a finished video:** `joke.yml` has an input `shots` (names with commas): only those are drawn, about 9 minutes. Keep the old silent mp4 and its `times.json`, then `python jobs/patch.py NAME OLD.mp4 OLD.times.json NEW.mp4 shots OUT.mp4` puts both together, then `cut.py`.
**New words on finished drawings:** copy `NAME.times.json` to `NAME.drawn.json` (the timing the frames were drawn with), record, run `cut.py NAME times`, then cut: every shot is stretched to its new length. Shots on the beat of the song must keep their length.
**A new mood for a known voice:** `like` in the json (`{"snark": "guy"}`): of ten new voices the one that sounds most like the saved one wins (`jobs/mood.json`).
**A voice that failed:** the others are saved anyway; run `design.yml` again with only that voice. `rescue_voices.yml` (run id + job) saves recordings of a run whose save job did not run.
**Videos so far:** `crane` (48 s), `crane2` (80 s, the version to use), `gym` ("your meathead friend": `Bro` in `gym.py`, he has the earbud in, his legs stay in baggy pants until the last shot). `reta` ("your best friend", one week of gym; `reta_b.json` = the line without the name of the drug: copy `voice/reta` to `voice/reta_b`, put its `guy/05.wav` in, and cut with the same drawing), `surgeon` (script, voices and scenes are there, not drawn yet). `bits.py` = close-ups (`solo`), the earbud shot, a hospital. `kit.DROP` = the shot the drop of the song lands on. `FX` in the sound file = a voice through a radio or megaphone.

## The round-head look with the yelling narrator (since 1/1/2027, the one to use)
- `jobs/look.py`: class `Bean` (huge round head, egg body, half-closed glossy eyes), people `pal kid granny mama officer extra`, places `yard2 evening planks bulbs`, `cam2(place, look at, lens, f-stop, distance of focus)` = blurred background. `jobs/stunts.py` is the example.
- Captions: `CAPS` in the video's file (font Poppins ExtraBold from `assets/fonts`, as written: key words in CAPS in the script, at two thirds of the height).
- Narrator: `yell` (`jobs/voice/yell.wav`, the loudest) or `rage`, a guy screaming at YOU. Short lines, one swear word per line, one absurd fact per line, every stunt tops the one before, and the end pays off the start.
- `like` in the json now also saves every design as `design_SEED.wav`, so another one can be picked.
