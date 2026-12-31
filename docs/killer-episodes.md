# Making serial-killer episodes, start to finish

One episode = 13 to 15 story lines with one shot each, **65 to 75 seconds** (never under 62). Since 12/30: in the first numbers most viewers left after a second and 6% finished a 105 second video. The slow parts run on GitHub; a session only writes, looks and approves.

## 1. Pick cases
Old and closed (before about 1970), adult victims, covered by more than one good source, not in `yourlife/episodes/` yet. Skip recent killers, mass shooters, sexual crimes and cases where children are the victims.
Check the list of suspected victims too: if children are on it, leave the case out.
Done so far: everything in `yourlife/episodes/`. Good next ones, not made yet: Johann Hoch (Chicago 1905: courts his dying wife's sister in the kitchen, marries her days later; Wikipedia, crimemagazine.com, americanheritage.com).
Ideas from memory, **nothing checked yet** (also check for children among the victims): Baba Anujka (Yugoslavia 1928: the old woman only asks how heavy your husband is), Caroline Grills (Sydney 1953: tea and cake, then your hair falls out), Catherine Wilson (London 1862: you spit out the medicine and it burns a hole in the blanket), Richard Brinkley (England 1907: you sign up for a trip to the seaside, it was your will), Antonio Boggia (Milan 1859), Diogo Alves (Lisbon 1839: his head is still in a glass jar; many sources say the famous part was never proven). Looked at on 12/31, sources in hand: Andreas Bichel (Bavaria 1808: a mirror that shows whom you will marry, and a sister who sees her dead sister's skirt at the tailor's; projekt-gutenberg.org, Der neue Pitaval, part 4, and Feuerbach on archive.org) - the ages of the two women are not given, make it only if a source says they were adults. Not too many poisoners in a row.
Dropped because children are among the victims or suspected victims: William Palmer, Tillie Klimek, Gesche Gottfried, Nannie Doss, Amelia Dyer, Karl Denke (a 15-year-old). Dropped because a 13-year-old was found near his house: Ernesto Picchioni (nails on the road). Dropped for sexual crimes: Robert James ("Rattlesnake James").
Look for **one odd, true, specific detail** that makes a stranger ask why (a one-way ticket; the same chair by the curtain; pills she only pretended to swallow). No such detail, no episode.

## 2. Check facts
At least two sources per case, listed in the episode's docstring with what each one supports. If sources disagree or call something a guess, say "they think" or leave it out. Numbers, dates and quotes only if a source has them. Newspaper legends are not facts. A web page is not always readable: Papers Past refuses robots after the first page, and Wikipedia opens only from an address a search has just shown, so run a search that lists it. Signs, letters and names drawn in a picture are facts too: a real quote, or a scribble.

## 3. Write `yourlife/episodes/scripts/ID.json`
Copy the shape of `landru.json` (`hunt`, `pace` 1.3, `caption`, `lines`). Lines 0 to 2 are the opening, then:
- two short lines with the odd detail and no explanation;
- year, place, who **you** are and what you need. Second person, present tense. The viewer hears about this for the first time: every detail needs its reason and a link to the next;
- he is ordinary and helpful. What do the others notice? Nothing about him as a killer until it comes out;
- how it came out, then the trick, how many fell for it, how many died, how he was caught or that he never was;
- the hook is answered. Last line: "Look up NAME."

Short plain sentences, few commas (he is recorded clause by clause). `key` = the words to highlight, taken from the line. `say` = the spoken version when years, numbers or names need help. No gore, no wounds, no praise. A suicide is said in one plain sentence without how, and never drawn. **180 to 205 words for the whole script** (205 gave 74 to 76 seconds, 215 gave 77 to 82), opening and last line included. Count them. Cut whole details instead of squeezing sentences: keep the hook, who you are, the lure, the turn, how it came out, the trick, the numbers, the ending. What is left still has to make sense to somebody who never heard of the case. Never mention a narrator or AI. Caption: the odd detail as one line with place and year, "A true story. Look up X.", hashtags as in the others.

## 4. Draw `yourlife/episodes/ID.py`
One shot per line, in order (`S.episode` refuses a wrong number). Copy `landru.py` or `haigh.py`.
- Ready-made scenes: `crime.py` (`him with_him two alone walks_away fade reads police people news signs tickets box_of route money dock at candles`; props `tub drum teeth pebble organ black_car bottles gator register postcard wine beer soap palms hearse cot pole customer piano pages locked big_key pot jar tag cards mask xmas open_coffin shovel broom stetson`; since 12/30 also `camera viewfinder photo card pancakes coal ringbox horse wheelchair pointing straps_chair hen egg mattress coin scraps pudding dress trench in_hole tall_ship soil one_arm cheque two_names xcandle`, since 12/31 `back_of praline choc_box dog bug_tin bike_down sack oats calendar cab_horse hay sings hooded_lamp purse heel lady_hat umbrella tent muddy shirt plaster rails hut tattoos files city_map fedora suit helix black_bag signed autograph torch phone`; places `platform prairie inn orchard shed court dining bathroom saloon pond beach kitchen rest_home barbershop subway stage church paris villa steps earth woods racetrack cottage coop mountains open_sea deck mansion basement garden moscow horse_market open_window brownout porch camp tent_in fair shanty tracks desert`), `murder.py` (`killer close letter bed pile count shade digger stove pit_view`; places `square lane farm shop roofs cell_room`), `stock.py` (`one face crowd empty words smoke rain mist`), `places.py` (`home hallway alley ward office graves river yard rays concrete`).
- Draw something new for the odd detail and two or three other shots. Put anything others can use in `crime.py`.
- A new killer: one entry in `hunt.WHO` (`wear` / `coat` reuse drawn clothes) and one in `hunt.NAMES`. An invented face, never from a photo. Women: `hair="long"`.
- Before the reveal: no accent colour and no lit eyes on the killer (`lit=False`).
- An accent colour different from the last few episodes. Each way out (`out=`) at most once per episode, about five in all.
- Two or three `cam="slam"` shots with `sfx=[("hit", "end", 1.1), ("gong", "end")]` and `pause=1.0`, on the real turns.
- Text between y 275 and 1540, at most 720 px wide.

Vary the rooms: not the same bed or the same wallpaper three times in a row. Before 1880 no light bulbs: `PL.home`, `X.shed`, `X.kitchen` have one; `X.cottage X.inn X.coop X.church M.lane S.hutroom M.cell_room` do not. Somebody who holds something: `arms="hold"`, never extra hands on top of hanging arms. Somebody who sings: `sing=True` in their dict (no teeth). A killer from behind: `X.back_of` (women: `skirt=0.13`). What lies on a floor: in most rooms the floor starts at y 1380, right under the captions; use `PL.hallway`, `PL.ward` or a table (`M.counter` at y 1050 to 1130). Dark spots on a face look like wounds (`M.pit_view(..., dirt=False)`).

## 5. Look before you render
`python -m yourlife.hunt --still OUT.png ID n1.6 c1.6` shows a new face. `python -m yourlife.noir ID --stills OUTDIR` (the folder comes last) takes half a minute per episode; one episode at a time, five at once run out of memory. Look at every frame: right number of people, women read as women, nothing over a face, nothing cut off, the picture shows what is being said.
Once the recordings are in (`git pull`), `python tools/scene_times.py ID OUT.png` shows each scene early and at its end with the real timing, and the length of the video.

## 6. Make
`python tools/export_lines.py ID ...`, commit, push, then run `make.yml` with `episodes="ID1 ID2 ..."`. It reads (a misread line is read again), draws, checks and puts the results in the branch `review`: `ID.mp4`, `ID.png` (40 frames), `ID.txt` (PASS or what is wrong). Only drawings changed? Run it again: recordings are kept.
Save time: push the scripts and `lines.json` first and start `make.yml` right away. Reading five episodes takes about 15 minutes, drawing 15; drawing uses whatever is on `main` when it starts, so the drawings can be made and pushed meanwhile. Pushed too late? The drawing jobs fail; run it again.

## 7. Approve
Look at `ID.png` and read `ID.txt`. For the good ones run `approve.yml` with their names: video to `floor-queue`, caption to `floor/queue.json`. `floor.yml` schedules the day's posts at 8:17 am Eastern: **three a day** since 12/31 (`floor/config.json`; ten a day on a new account stopped the views). Do not post more than that by hand and do not change the number; finished videos simply wait their turn.
