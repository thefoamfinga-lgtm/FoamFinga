# Foam Finga

A faceless sports stats channel (NFL, NBA, college football) that runs itself. GitHub Actions does all the work for free:

**data → story → script → fact check → voice → chart animation → video → YouTube → weekly stats**

- **Data (all free):** NFL: nflverse play-by-play since 1999. NBA: ESPN box scores since 2002. College football: ESPN play-by-play since 2004. NBA and college data come from sportsdataverse's GitHub releases.
- **Story finder:** scans each sport's stat types. NFL and college: deep throws, short throws, dropbacks, 3rd down, red zone, 4th quarter, rushing, targets. NBA: scoring, threes, playmaking, efficiency, shooting, all-around, steals + blocks, rim protection, free throws, rebounding. It picks the player whose season so far is the most historic (top 25, or top 2% of a big history pool), and skips the same story type or player if it was in that sport's last few posts.
- **Daily rotation (Eastern time):** Mon NBA, Tue NFL, Wed college football, Thu NBA, Fri NFL, Sat off-the-field story, Sun college football = 7 a week. The run starts at 4:17 pm Eastern on weekdays and 10:17 am on weekends; YouTube gets the video as soon as it's made, and TikTok posts at 6:45 pm on weekdays and 12:30 pm on weekends (`POST_TIME` in `pipeline/tiktok.py`). If a sport is out of season or has nothing new, the next sport fills the slot (NFL, then NBA, then college).
- **Saturday off-the-field story:** reads CBS Sports, Yahoo Sports and NBC Sports (PFT) news feeds; the AI picks the week's biggest off-field story (suspension, trade request, holdout, firing, feud). It must be reported by two outlets, and anything about crimes, lawsuits, investigations, allegations, health or deaths is skipped. Every number and name in the script has to come from the reporting or from our stats. The video shows the facts with the outlets credited, then what it means: his season, his share of the team's production, and the team's record with and without him. If anything fails, a regular stats Short posts instead.
- **Script:** written by Gemini's free tier (or Claude, if `ANTHROPIC_API_KEY` is set). A checker rejects any number or player that isn't in the data. If the AI fails twice, a built-in template writes the script, so a run never fails for lack of a script.
- **Voice:** Kokoro, an open-source voice (Apache-2.0, fine on a monetized channel). It runs on GitHub's machines.
- **Video:** 1080×1920, about 60–75 s. It posts as a YouTube Short, every day.
- **TikTok:** each Short also goes to TikTok @foam.finga through Buffer (free plan), whose TikTok app is approved for public posts. Buffer needs a public link to the video, so it's published on the GitHub Pages site under `/v/` and removed after 14 days. Posts carry TikTok's AI-generated label. Videos under a minute are padded to 61 s (Creator Rewards only counts 1-minute+ videos). In review mode the TikTok post arrives as a reminder in the Buffer app instead of auto-publishing.
- **Weekly episode:** "NFL Week N by the Numbers", 1920×1080, about 8–10 minutes, posted every Tuesday (Wednesday if Monday night's data is late). It has chapters: the Foam Finga of the Week, the headlines (biggest upset, blowout, shootout, nail-biter), three stat stories, what we learned, rising and falling QBs, fantasy buy-low and sell-high, and next week's matchups. Each segment's script gets the same fact check and template backup as the Shorts. Long videos count toward Partner Program watch hours, and 8+ minutes allows mid-roll ads.

## One-time setup

1. **Secrets:** repo **Settings → Secrets and variables → Actions → Secrets** must contain:
   - `YT_CLIENT_ID`
   - `YT_CLIENT_SECRET`
   - `YT_REFRESH_TOKEN`
   - `GEMINI_API_KEY`
   - `BUFFER_API_KEY` and `PAGES_TOKEN` (TikTok; optional). Test them with **Actions → Check TikTok setup → Run workflow**.
2. **Test it:** **Actions → Make and post a video → Run workflow**, with *dry run* ticked. It makes a video without uploading. Download it from the run page under **Artifacts → video**.
3. **First real run:** run it again with *dry run* unticked. The video uploads to YouTube as **private**, and you get a GitHub issue (and an email) with the link.

## Day to day

| You want to… | Do this |
|---|---|
| Let videos post on their own | Nothing. **Review is off by default** (since 12/2/2026): Shorts and episodes go public on YouTube, and Shorts auto-publish on TikTok. You still get an email (GitHub issue) for each one. |
| Review each video before it goes public | **Settings → Secrets and variables → Actions → Variables → New variable**: `REVIEW_MODE` = `true`. YouTube uploads go up as private, and TikTok posts arrive as a reminder in the Buffer app. |
| Change how often it posts | Edit the `cron` line in `.github/workflows/publish.yml` (Shorts) or `weekly.yml` (episode). Times are UTC. |
| Test the weekly episode | **Actions → Make and post the weekly episode → Run workflow** with *dry run* ticked, then download it under **Artifacts → episode**. |
| Force a sport or story type | Run the workflow by hand: pick a sport (`nfl`, `nba`, `cfb`, `offfield`) and/or type a lens, e.g. `rush` or `scoring`. |
| Preview a sport's charts without the voice | `python tools/preview_stills.py nba` writes still frames to `out/preview/`. |
| Add background music | Put a few `.mp3` files from the YouTube Audio Library in `assets/music/`. One is picked at random and mixed quietly under the voice. |
| Use a better voice later | Planned upgrade: ElevenLabs ($6/mo Starter plan includes a commercial license). |
| See what's working | `history/analytics.csv` updates every Monday. Story types whose videos hold viewers longer get picked a bit more often. |

## When something breaks

- **A run fails:** you get a GitHub issue titled "Video run failed" (or "Episode run failed") with a link to the log.
- **`invalid_grant` in the log:** the YouTube login expired. Make sure the Google Cloud consent screen says **In production**, then get a new refresh token from the OAuth Playground and update `YT_REFRESH_TOKEN`.
- **Offseasons:** a sport with no games in the last ~10 days hands its slot to the next sport. NFL runs Sept–Jan, college football Aug/Sept–Jan, NBA late Oct–April, so July–August has the least to post.
- **Gemini quota:** the free tier has a daily limit. If it's used up, Shorts fall back to the built-in template script and the off-field story is skipped (a stats Short posts instead).

## Run it on your own computer

```bash
pip install -r requirements.txt
DRY_RUN=1 python run.py            # writes out/<time>-<lens>/video.mp4
DRY_RUN=1 python weekly.py         # writes out/<time>-episode/video.mp4 (takes a while)
python -m pytest -q tests          # fact-checker tests
```
