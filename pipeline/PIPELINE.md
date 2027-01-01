# Hidden Mechanics: daily short runbook

Channel: Hidden Mechanics (@Hidden.Mechanics.Channel), YouTube channel ID UCqTSZ70ZSh30bof-sx5kROQ.
Niche: everyday engineering and tech explained (cars, phones, planes, appliances, buildings, the internet...).
Format (since Dec 2026, built for retention): vertical 1080x1920, 30 fps, **up to 35 s (only as long as the story needs)**, animated explainer, AI narration, word-by-word captions, **no outro: the last line flows back into the first so the short loops**.
Owner: Bronsin (benyaminbronsin@gmail.com). Claude runs the channel and publishes one short per day.

Home of everything: GitHub repo **bronsinb/hidden-mechanics** (public). Attach it with `add_repo` (owner bronsinb, repo hidden-mechanics, access push) and clone to `/home/claude/hidden-mechanics`.
- `pipeline/` engine (`hm/`), `setup.sh`, this runbook, `episodes.json` (log of every episode)
- `pipeline/episodes/NN_slug/` script.json, scenes.py, meta.json
- `videos/` finished upload-size MP4s (YouTube Studio pulls the file from here)
- `branding/` logo, banner, watermark
Uploading is done by GitHub Actions (`.github/workflows/publish.yml` -> `pipeline/publish.py`) with the official YouTube Data API. It needs no Mac and no browser. Secrets YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN are set in the repo (Bronsin set them; never ask for or print them).
Bronsin's Chrome (Claude in Chrome, signed into the channel) is only a **fallback** uploader and for channel-page edits.

## Formats (since Jan 1, 2027)
- **Regular shorts = cartoon style, Grady's voice, quiet natural sound. Read `pipeline/cartoon/CARTOON.md` first.** Where steps 3-5 below say something else about voice, look or sound, CARTOON.md wins. Used for #59, #61 and every number from #63 on.
- **Hex test shorts: only #60 and #62.** Read `pipeline/host/HEX.md`. If Hex can't be made, make a regular cartoon short that day. After #62 no more Hex until Bronsin decides; the test result is reported as HEX.md says.

## Strange-first rules (approved by Bronsin Dec 27, 2026; BOTH formats, from episode 54)
Why: most of our good shorts stall at 1,000-1,300 views. YouTube shows a new short to a small group first; if they swipe away, it stops there. So the first second and the idea decide. (From a creator's study of 3,098 shorts on 47 channels, youtube.com/watch?v=mq-lTGn-ykM: a good bet, not proof. It found time, day and frequency barely matter.) **If an older rule in this file or HEX.md conflicts with these, these win. Fact-checking, credit limits, the daily schedule and the Hex/normal alternation always stay as they are.**
1. **Open on the strangest moment, explain later.** Frame 0 shows the surprising thing already happening (sewer gas creeping up the drain), not a calm diagram of the parts with a question mark. Cutaways and labels come after the hook line.
   - It must be **true**: something that really happens, or would happen if the part failed (then the words say so: "Without this bend..."). Never exaggerate danger, and never promise something the short doesn't explain.
2. **Sound-off test, before the full render.** Look at the t=0 still at phone size (about 360 px wide), ignoring the narration. Two questions: is it obvious what the object is, and is something visibly strange or wrong? Cover the title and ask again: the picture alone must look strange. Any "no" = redraw the opening and test again.
3. **Topic needs a surprise or a consequence**, not only a neat mechanism. Before scripting, finish this sentence: "Wait, <everyday object> does / would do WHAT?" If the answer isn't surprising to someone who doesn't care about engineering, pick another topic. The one-second format is always "the hidden story behind something you use every day".
   - Hook wording: prefer a contradiction ("Your zipper has no glue. So what holds it shut?"). All 12 of these in #28-47 got 536+ views; plain "why does..." questions ranged from 12 to 1,298.
4. **Only as long as the story needs.** After the script is done, delete each line in turn; if the story still works without it, leave it out. Under 25 s is fine. Never cut a line that keeps a fact correct or safe.
5. **Follow a winner.** When a short passes **2,500 views**, the next five shorts use its recipe (same kind of object, surprise, hook wording and first frame) with a new topic each. This overrides category rotation; never repeat the topic itself. Hex and normal keep alternating. Write it in the log below and say so in that day's notification.
6. **Review after ten shorts (#54-#63).** Once #63 has been public for 48 hours (about Jan 10, 2027), put in that day's notification, once: how many passed 2,500, average views and % watched against #41-50. Compare the two looks as well: old regular (#55, #57) and cartoon (#59, #61, #63). If none passed 2,500, recommend one bigger change of idea. **Don't make that change without Bronsin's OK.**

Each `episodes.json` entry gets `"opening"`: a few words on what is strange in frame 0.
**Log** (add a line when rule 5 or 6 happens):
- Dec 27, 2026: rules start with #54. Best short so far: #35, 1,367 views.
- Jan 1, 2027: #55 (old look, strange opening) reached 1,417 views in two days, the best so far. New cartoon look starts with #59.

## 0. Preflight: look at what's working
- Snapshot view counts: `gh api -X POST repos/bronsinb/hidden-mechanics/actions/workflows/publish.yml/dispatches -f ref=main -f 'inputs[mode]=stats'`, wait for the run, `git pull`, then read the newest entry in `pipeline/stats.json` (views, likes, and, once Bronsin re-authorizes with analytics access, average % viewed per short).
- Baseline before the new format (Nov 30): viewers watched ~50% on average (~20-25 s of 45-50 s shorts); the two best shorts held 69-81%, the worst 31-39%. Goal for the new format: average viewed 70%+. Watch-time data lags YouTube by ~1-2 days.
- Shorts get almost all their views in the first 48 hours, so compare shorts at the same age. Note which topics/hooks beat the channel median and lean today's choice toward them; drop angles that keep landing at the bottom.
- Everything else happens in the cloud. (Chrome is only needed if the API upload fails, see 6.)

## 1. Set up the cloud workspace
- `add_repo` bronsinb/hidden-mechanics (push), then `git clone --depth 1 https://github.com/bronsinb/hidden-mechanics /home/claude/hidden-mechanics`.
- `bash pipeline/setup.sh` (installs packages, downloads the voice model from GitHub ~350 MB).
- Work from `/home/claude/hidden-mechanics/pipeline` (commands are `python3 -m hm.studio ...`). Look at the two most recent `episodes/*/scenes.py` as style references.

## 2. Pick today's topic
- **First check `pipeline/calendar.json`.** Work out the publish date for this run (see step 6). If `slots` has an entry for that date, make that topic with its angle, and follow the rules of its series (e.g. `gta6_week`: no Rockstar assets, no unconfirmed claims about the game, GTA 6 in title/tags only for these episodes, not-affiliated line in the description). Otherwise pick a topic as below.
- Read `episodes.json`; never repeat a topic or a close variant. Rotate categories (don't do cars twice in a row).
- A good topic is a "wait, how does that work?" question about something people **see or touch every day but never think about**, with one satisfying mechanism and a twist. Best performers so far (Nov 2026): car key fob (1,175 views), plane windows (566), store security gates (440), traffic light sensors / open-world loading (355), steel ships float (281). Worst: abstract or niche topics (game AI pathfinding, golf dimples, pulse oximeter, crumple zones, speed cameras: 40-90 views). Prefer concrete, visible, universal objects; avoid topics that need a diagram of something the viewer has never seen.
- The hook must be answerable as a yes/no curiosity gap in one glance ("Why are plane windows round?"), not a lecture topic.
- The topic must also pass rule 3 of the strange-first rules (a surprise or a consequence).
- Use WebSearch to check what is currently interesting, then research the mechanism. **Every factual claim must be checked against at least one solid source** (manufacturer/engineering/encyclopedic/reputable press). No made-up numbers: if a number can't be sourced, say it qualitatively. Put the sources in `meta.json`.

## 3. Script (`episodes/NN_slug/script.json`)
- **4-7 lines, at most 85 words, at most 35 s when voiced; as short as the story allows (strange-first rule 4).** Line ids are short slugs; the first line is the hook. **No `cta` line** (no "follow" outro: it is dead air people swipe away from).
- Hook: the very first words are the question or the surprising claim (under ~2 s, no throat-clearing like "Ever wonder..."). One idea per line. Plain words. Cut every sentence that doesn't move toward the payoff.
- End on the twist, and write the last line so it leads naturally back into the hook (e.g. ends on "...and that's exactly why" / repeats the hook's key noun), so the loop feels seamless and replays count.
- Voice: see `cartoon/CARTOON.md` (Grady; the free voice at speed 1.0 only as the fallback).
- `python3 -m hm.studio voice EP` -> writes voice.wav + timeline.json (word timings). Read the timeline to place animation beats on words.

## 4. Animation (`episodes/NN_slug/scenes.py`)
- **Look and sound: `cartoon/CARTOON.md`.** The notes below are the technical basics; their old navy, flat, boxed style and the old sound cues are no longer used.
- `from hm.core import *` and `from hm.cartoon import *`. Define `draw(c, t)` (cairo context, seconds) and `SFX()`.
- The engine draws the background and the captions; scenes draw everything else. (`cta_amount(t)` is 0 when there is no `cta` line; keep multiplying by `1 - cta_amount(t)` so old episodes still render.)
- **Frame 0 must already show the strangest moment, mid-action (strange-first rule 1), and the hook title at full opacity**: no fade-in or pop-in at t=0 (the first frame is the thumbnail in the feed and decides the swipe). Animate *within* the scene from there.
- Keep it busy: something new appears or moves at least every ~1.5 s. The last ~0.5 s should look close to the first frame so the loop is smooth.
- Timing helpers: `S(id)`/`E(id)` line start/end, `wt(id, "word", nth=0, end=False)` the moment a word is spoken. Easing: `pr(t, start, dur)` progress 0..1, `ease`, `eout`, `eio`, `back` (pop-in). Drawing: `rr` rounded rect, `fill`, `text`, `pill`, `glow`, `check`, `cross`, `lock_icon`, `safe_scale` (use instead of c.scale). Colors: CYAN, AMBER, GREEN, RED, PURPLE, WHITE, MUTED, YEL.
- Helpers: `hook_title(c, t, "LINE ONE", "LINE TWO", S(second_line_id))`, `scene_label(c, t, line_id, "LABEL", color)` for the top pill of each beat.
- Layout (1080x1920): title/labels y 200-345, main stage y 420-1300, captions at y 1470 (keep 1380-1560 clear).
- Every line must have something moving, and things appear exactly on the word that names them. Red = danger/problem, green = fix/success. Put reusable new props in `hm/cartoon.py`.
- Gotcha: when drawing a dashed polyline as separate segments, set the dash offset per segment from the cumulative length, or the dashes disappear.
- `SFX()`: natural noises only, see `cartoon/CARTOON.md` step 4. The old cues in `hm.mix` (pop, blip, ok, success...) are the dings Bronsin rejected: only Hex shorts still use that file.

## 5. Check, then render once
- `python3 -m hm.studio stills EP 0 t1 t2 ...` at ~10 moments: **always include t=0** (must pass the sound-off test, strange-first rule 2, before you render) and the busiest moment of every line. Look at `EP/frames/sheet*.jpg` with Read. Fix overlaps, text outside the frame, empty stretches, anything unreadable. Re-check only what changed.
- `python3 -m hm.studio video EP` -> `EP/final.mp4` (if it's over 36 s, cut words and re-voice) and `EP/upload.mp4` (same video under 10 MB, which is the Chrome file-attach limit; upload this one). Pull 4 frames from the MP4 with ffmpeg and look once. Check loudness (`volumedetect` max around -1 to -2 dB).
- Name: `hidden_mechanics_NN_slug.mp4`.

## 6. Save and publish (cloud, via GitHub Actions)
- Copy `EP/upload.mp4` to `/home/claude/hidden-mechanics/videos/hidden_mechanics_NN_slug.mp4`.
- Pick the publish **date**: the first day that has no episode yet = the day after the latest `publish_at` in episodes.json (one-day buffer, so one missed run doesn't leave a gap).
- Pick the publish **time** from this weekday table (since Dec 2026, from industry-wide research, not channel data). Times are US Eastern, where most of the US audience lives (ET plus CT is roughly 80% of the US):

  | Day | Post at (ET) | = PT |
  |---|---|---|
  | Mon | 7:00 PM | 4:00 PM |
  | Tue | 7:00 PM | 4:00 PM |
  | Wed | 6:00 PM | 3:00 PM |
  | Thu | 6:00 PM | 3:00 PM |
  | Fri | 3:00 PM | 12:00 PM |
  | Sat | 6:00 PM | 3:00 PM |
  | Sun | 6:00 PM | 3:00 PM |

  How it was built (Nov 30, 2026): Buffer's study of 1.8M videos gives the top Shorts slot per day (Mon 8 PM, Tue 8 PM, Wed 7 PM, Thu 7 PM, Fri 4 PM, Sat 7 PM, Sun 7 PM). Each slot is moved 1 hour earlier, because vidIQ (80M Shorts) advises posting Shorts 60-90 minutes before the peak so the first test audience is in place when traffic peaks. PostEverywhere (6,500 Shorts, lift vs. each channel's own median) agrees on the Friday late-afternoon (best single hour Fri 5 PM, +42%) and Thursday/Saturday evening windows. Friday is the strongest day; Mon/Tue are the weakest. Timing is a modest lever (vidIQ: ~17% more 30-day views in Science & Tech between good and bad windows); the hook and retention matter more. Sources: https://buffer.com/resources/best-time-to-post-on-youtube/ · https://vidiq.com/blog/post/best-time-publish-video-youtube/ · https://posteverywhere.ai/blog/best-time-to-schedule-youtube-shorts
- If that time is less than 1 hour from now, use the next day instead. Compute the RFC3339 string with zoneinfo so the daylight-saving offset is right:
  ```python
  from datetime import datetime, date; from zoneinfo import ZoneInfo
  SLOT = {0: 19, 1: 19, 2: 18, 3: 18, 4: 15, 5: 18, 6: 18}   # weekday -> hour ET
  d = date(2026, 12, 2); print(datetime(d.year, d.month, d.day, SLOT[d.weekday()], tzinfo=ZoneInfo("America/New_York")).isoformat())
  # -> 2026-12-02T18:00:00-05:00
  ```
- Append the episode to `pipeline/episodes.json` with `"status": "ready"`:
  `{n, slug, title, topic, category, date, video: "videos/hidden_mechanics_NN_slug.mp4", publish_at, sources, format, opening, status: "ready"}`
- Commit the video, the episode folder (script.json, scenes.py, meta.json; generated files are gitignored), episodes.json and any engine changes in **one** commit, then `git push origin main`. The push of episodes.json starts the "Publish to YouTube" workflow, which uploads every `ready` entry with title/description/tags from meta.json, category Science & Technology, not made for kids, no synthetic media, scheduled with `publishAt`, and then commits the YouTube id/link back into episodes.json (`status: scheduled`).
- Watch it: `gh api "repos/bronsinb/hidden-mechanics/actions/runs?per_page=3"` -> take the newest run, wait with an until-loop on `.status == "completed"` (`gh api repos/bronsinb/hidden-mechanics/actions/runs/<id> --jq .status`), then check `.conclusion` and the steps (`.../runs/<id>/jobs`). Then `git pull` and read the episode's `video_url` from episodes.json.
- To re-run after a fix: `gh api -X POST repos/bronsinb/hidden-mechanics/actions/workflows/publish.yml/dispatches -f ref=main -f 'inputs[mode]=upload'` (`mode=check` only tests the login).
- If the workflow fails: a login error ("refresh token may be expired or revoked") means Bronsin must redo the OAuth Playground step and update YT_REFRESH_TOKEN -> notify him. Any other failure: try the **Chrome fallback** if `list_connected_browsers` shows a browser:
  - New tab -> `https://studio.youtube.com/channel/UCqTSZ70ZSh30bof-sx5kROQ/videos/upload?d=ud`. Hand the file to the dialog in-page (the extension's own file attach refuses generated files):
    ```js
    const url = 'https://raw.githubusercontent.com/bronsinb/hidden-mechanics/<SHA>/videos/hidden_mechanics_NN_slug.mp4';
    const blob = await (await fetch(url, {cache: 'no-store'})).blob();   // retry for ~1 min if 404 right after a push
    const input = document.querySelector('ytcp-uploads-dialog input[type=file], input[type=file]');
    const dt = new DataTransfer(); dt.items.add(new File([blob], 'hidden_mechanics_NN_slug.mp4', {type: 'video/mp4'}));
    input.files = dt.files; input.dispatchEvent(new Event('change', {bubbles: true}));
    ```
  - Fill the form in-page (title/description are contenteditable divs, `form_input` refuses them):
    ```js
    const boxes = [...document.querySelectorAll('ytcp-uploads-dialog #textbox')];   // [title, description]
    const setText = (el, txt) => { el.focus(); document.execCommand('selectAll'); document.execCommand('insertText', false, txt); el.dispatchEvent(new Event('input', {bubbles: true})); el.blur(); };
    setText(boxes[0], TITLE); setText(boxes[1], DESCRIPTION);
    document.querySelector('tp-yt-paper-radio-button[name="VIDEO_MADE_FOR_KIDS_NOT_MFK"]').click();
    document.querySelector('ytcp-uploads-dialog #toggle-button').click();            // "Show more", then after ~1 s:
    const tags = document.querySelector('ytcp-uploads-dialog #tags-container input');
    tags.focus(); document.execCommand('insertText', false, TAGS.join(',') + ','); tags.blur();
    document.querySelector('tp-yt-paper-radio-button[name="VIDEO_HAS_ALTERED_CONTENT_NO"]').click();
    for (let i = 0; i < 3; i++) { document.querySelector('ytcp-uploads-dialog #next-button').click(); await new Promise(r => setTimeout(r, 1500)); }
    ```
  - On Visibility, confirm "Checks complete. No issues found." Expand Schedule ("Click to expand"), set the date, set the slot time from the step 6 table (PT column, e.g. "3:00 PM": focus the time input, select, `execCommand('insertText', false, '3:00 PM')`), pick the "Los Angeles" time zone from its dropdown, zoom to confirm, click **Schedule**. The confirmation dialog shows the `youtube.com/shorts/<id>` link. Close the tab.

## 7. Log and notify
- episodes.json is updated by the workflow (or, after a Chrome fallback upload, set `status: scheduled`, `youtube_id`, `video_url` yourself and push).
- Notify Bronsin with a push notification (PushNotification tool): "Short #N scheduled: <title> - goes live <weekday> <time> PT. <link>". If a step failed, say which step and what's needed.
- If push isn't available, or the failure means the short can't go out today, also email benyaminbronsin@gmail.com from the connected Gmail with the same message (subject starts with "Hidden Mechanics:").
