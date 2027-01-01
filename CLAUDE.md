# Automated video channels

Faceless short-video channels that run on their own on GitHub Actions. Working notes (history, decisions, preferences) are not in this repo:
they are in the owner's private claude.ai project, `claude/foamfinga-repo-private-notes.md` and `claude/scary-history-channel.md`. Read those first.
**This repo is public. Never commit private notes, names, emails, chat quotes, unlicensed music or keys. Job logs are public too: never print anything private.**

## Serial-killer channel, TikTok the.next.victim (live; the account is set in `floor/config.json`)
- `yourlife/`: `ink.py` characters, `plate.py` engraving, `places.py`, `stock.py`, `murder.py` sets and props, `cuts.py` scene changes (never the same one twice in an episode),
  `noir.py` renderer, `dread.py` / `score.py` sound, `hunt.py` and `globe.py` openings, `episodes/` one file per video with its sources, `episodes/scripts/` the words.
- Render: `python -m yourlife.noir NAME OUT.mp4` (`--stills DIR` = one frame per scene). Finished scenes are cached in `.cache/scenes/`.
- New lines: `python tools/export_lines.py NAME`, then `narrate.yml` with `episodes=NAME`; recordings land in the branch `voices` as wav; convert to `yourlife/voice/NAME/whisper/KEY.ogg`.
- Finished mp4s wait in the branch `floor-queue`, captions in `floor/queue.json`. `floor.yml` schedules the day's posts at 8:17 am Eastern: three a day (`floor/config.json`), the owner's decision, not to be raised without him. `history/floor.json` = what went out.
  `floor/post.py`: `plan | today | list | swap EP... | replace EP... | youtube EP | clean [look]`.
- Videos are hosted for TikTok on the Pages site (1 GB limit). `today` first deletes the ones whose posts were sent, for good (files and history; `tiktok.clean`). Scheduled, failed or unknown ones stay.
- On-screen text stays between y 275 and 1540 of 1080x1920 (`noir.SAFE_*`).

### Long videos for YouTube ("case files", about 10 minutes, widescreen)
- `yourlife/wide.py` renderer, `yourlife/long/` one file per case plus places (`sets.py`, `sets2.py`) and thumbnails, `floor/long/NAME.json` title, text, chapters, sources.
- Record: `make.yml` with `draw=no`. Draw: `long.yml` (small copy in the branch `long`, full quality in the artifact `full`). Upload: `long_post.yml`, only after the owner said yes to that video.

## Others
- `pipeline/`, `run.py`, `weekly.py`: sports-stats Shorts, stopped. `loops/`: physics loops. `blender/`: low-poly test.
- `jobs/`: "You lied on your resume" 3D cartoons (test stage, nothing posted), see `docs/joke-videos.md`.
- Tests: `python -m pytest -q tests`.

## Rules
- Secrets live only in GitHub Secrets. Never print, log or commit one.
- Original work only: no copyrighted characters, songs or clips, no real people's faces.
- Every fact in a video needs a source, listed in the episode's file.
