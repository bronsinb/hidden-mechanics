# Hidden Mechanics: daily short runbook

Channel: Hidden Mechanics (@Hidden.Mechanics.Channel), YouTube channel ID UCqTSZ70ZSh30bof-sx5kROQ.
Niche: everyday engineering and tech explained (cars, phones, planes, appliances, buildings, the internet...).
Format (since Dec 2026, built for retention): vertical 1080x1920, 30 fps, **25-35 s**, animated explainer, AI narration, word-by-word captions, **no outro: the last line flows back into the first so the short loops**.
Owner: Bronsin (benyaminbronsin@gmail.com). Claude runs the channel and publishes one short per day.

Home of everything: GitHub repo **bronsinb/hidden-mechanics** (public). Attach it with `add_repo` (owner bronsinb, repo hidden-mechanics, access push) and clone to `/home/claude/hidden-mechanics`.
- `pipeline/` engine (`hm/`), `setup.sh`, this runbook, `episodes.json` (log of every episode)
- `pipeline/episodes/NN_slug/` script.json, scenes.py, meta.json
- `videos/` finished upload-size MP4s (YouTube Studio pulls the file from here)
- `branding/` logo, banner, watermark
Uploading is done by GitHub Actions (`.github/workflows/publish.yml` -> `pipeline/publish.py`) with the official YouTube Data API. It needs no Mac and no browser. Secrets YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN are set in the repo (Bronsin set them; never ask for or print them).
Bronsin's Chrome (Claude in Chrome, signed into the channel) is only a **fallback** uploader and for channel-page edits.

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
- Use WebSearch to check what is currently interesting, then research the mechanism. **Every factual claim must be checked against at least one solid source** (manufacturer/engineering/encyclopedic/reputable press). No made-up numbers: if a number can't be sourced, say it qualitatively. Put the sources in `meta.json`.

## 3. Script (`episodes/NN_slug/script.json`)
- **5-7 lines, 65-85 words total, 25-35 s when voiced.** Line ids are short slugs; the first line is the hook. **No `cta` line** (no "follow" outro: it is dead air people swipe away from).
- Hook: the very first words are the question or the surprising claim (under ~2 s, no throat-clearing like "Ever wonder..."). One idea per line. Plain words. Cut every sentence that doesn't move toward the payoff.
- End on the twist, and write the last line so it leads naturally back into the hook (e.g. ends on "...and that's exactly why" / repeats the hook's key noun), so the loop feels seamless and replays count.
- Voice settings: `{"voice": "am_michael", "speed": 1.15}`.
- `python3 -m hm.studio voice EP` -> writes voice.wav + timeline.json (word timings). Read the timeline to place animation beats on words.

## 3b. Realistic opening shot (Higgsfield, optional, strict credit budget)
Bronsin has a Higgsfield Plus plan (1,000 credits a month, also used for his own projects) and wants the shorts to look great **without wasting credits**. The split: **Higgsfield makes one ~3 s realistic opening shot; our own animation does all the explaining.** Tests on Dec 24, 2026: AI clips look like real footage for "an everyday object being used", but get mechanisms wrong (a zipper slider that doesn't zip, bread falling into a toaster after the lever is down), so never use them to explain or show the inside of anything.
- **Skip it and open on the animation, without failing the run, if:** the Higgsfield tools aren't in the session, `balance` is under 300 credits, the clip host is blocked (below), or a good clip doesn't come out within budget. The hook title and first animated frame must still work on their own, because the short must be complete without the clip.
- **Budget: at most 15 credits per short (one take, plus one redo only if the first is unusable), and at most 250 per calendar month** (add up the `credits` in this month's `hook_clip` entries in episodes.json). Check the price with `estimate_video_cost` first (free). Never buy credits, start trials, change the plan, or use other paid Higgsfield tools (upscale, voice, images...).
- **Model:** `kling_4_5_preview`, `duration` 3, `resolution` "1080p", `aspect_ratio` "9:16" = 7.5 credits. Not `grok_video_v15_lite` (3 credits; water looked fake). One job at a time; it can take 10-15 minutes, so start it right after the script is final and animate meanwhile. Wait with `jobs_wait`; never resubmit because it is slow.
- **Prompt recipe:** "Photorealistic close-up..." + one everyday object + one simple action (a hand shakes / presses / opens it) + where + the light + "object in the middle of the vertical frame, plain background above and below. No text, no logos." Avoid faces, brands, several steps in one shot, and anything that shows the mechanism.
- **Getting the file:** `curl -fL -o EP/hook.mp4 "<result_url>"`. The host is `d8j0ntlcm91z4.cloudfront.net`. If curl says CONNECT 403, the session's network settings don't allow it: open on the animation, and mention in the notification that this domain must be allowed in Claude Settings > Capabilities.
- **Already made?** If the calendar slot has `hook_clip_ready`, download that `url` and generate nothing.
- **Look before using it** (ffmpeg contact sheet, ~6 frames): is anything physically wrong, warped, or misleading about the topic? Then don't use it.
- **Wire it up:** in script.json add `"hook_clip": {"dur": 2.6, "title": ["LINE ONE", "LINE TWO"]}` with the same two lines as `hook_title`. Optional `"start"` skips seconds at the head of the clip. The engine shows the clip with title and captions on top, then cross-fades into the scene at `dur`. Time `dur` to end between two spoken phrases. Stills at t=0, 1, `dur` and `dur`+0.3.
- **Be honest about it:** set `"synthetic_media": true` in meta.json (publish.py then ticks YouTube's altered/synthetic-content disclosure) and end the description with "Opening shot is AI-generated." Log `"hook_clip": {"model": ..., "credits": <total spent, including failed takes>}` in the episodes.json entry, also when the clip was not used.
- **Does it work?** From the 8th clip short on, compare views and average % viewed with the animated-only shorts at the same age. If there is no gain, say so in the notification and stop making clips.

## 4. Animation (`episodes/NN_slug/scenes.py`)
- `from hm.core import *` and `from hm.props import *`. Define `draw(c, t)` (cairo context, seconds) and `SFX()`.
- The engine draws the background and the captions; scenes draw everything else. (`cta_amount(t)` is 0 when there is no `cta` line; keep multiplying by `1 - cta_amount(t)` so old episodes still render.)
- **Frame 0 must already show the main visual and the hook title at full opacity**: no fade-in or pop-in at t=0 (the first frame is the thumbnail in the feed and decides the swipe). Animate *within* the scene from there.
- Keep it busy: something new appears or moves at least every ~1.5 s. The last ~0.5 s should look close to the first frame so the loop is smooth.
- Timing helpers: `S(id)`/`E(id)` line start/end, `wt(id, "word", nth=0, end=False)` the moment a word is spoken. Easing: `pr(t, start, dur)` progress 0..1, `ease`, `eout`, `eio`, `back` (pop-in). Drawing: `rr` rounded rect, `fill`, `text`, `pill`, `glow`, `check`, `cross`, `lock_icon`, `safe_scale` (use instead of c.scale). Colors: CYAN, AMBER, GREEN, RED, PURPLE, WHITE, MUTED, YEL.
- Helpers: `hook_title(c, t, "LINE ONE", "LINE TWO", S(second_line_id))`, `scene_label(c, t, line_id, "LABEL", color)` for the top pill of each beat.
- Layout (1080x1920): title/labels y 200-345, main stage y 420-1300, captions at y 1470 (keep 1380-1560 clear).
- Style: dark navy background, flat shapes with soft glows, one clear visual per line, things pop in exactly on the word that names them, labels as outlined pills, red = danger/problem, green = fix/success, amber = energy/data, cyan = signals/neutral. Every line must have something moving. Props in `hm/props.py` (top-view car, key fob, house, radio bubbles...) can be reused; add new reusable props to props.py when they're generic.
- Gotcha: when drawing a dashed polyline as separate segments, set the dash offset per segment from the cumulative length, or the dashes disappear.
- `SFX()` returns `[(seconds, cue)]`, cue names from `hm.mix.CUES`: pop, blip, ping, wake, ok, success, rumble, warn, low, tick, rise, resolve. Whooshes between lines and the outro chime are automatic.

## 5. Check, then render once
- `python3 -m hm.studio stills EP 0 t1 t2 ...` at ~10 moments: **always include t=0** (must be a strong, complete frame) and the busiest moment of every line. Look at `EP/frames/sheet*.jpg` with Read. Fix overlaps, text outside the frame, empty stretches, anything unreadable. Re-check only what changed.
- `python3 -m hm.studio video EP` -> `EP/final.mp4` (25-35 s; if it's over 36 s, cut words and re-voice) and `EP/upload.mp4` (same video under 10 MB, which is the Chrome file-attach limit; upload this one). Pull 4 frames from the MP4 with ffmpeg and look once. Check loudness (`volumedetect` max around -1 to -2 dB).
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
  `{n, slug, title, topic, category, date, video: "videos/hidden_mechanics_NN_slug.mp4", publish_at, sources, status: "ready"}`
- Commit the video, the episode folder (script.json, scenes.py, meta.json; generated files are gitignored), episodes.json and any engine changes in **one** commit, then `git push origin main`. The push of episodes.json starts the "Publish to YouTube" workflow, which uploads every `ready` entry with title/description/tags from meta.json, category Science & Technology, not made for kids, synthetic-media disclosure only if meta.json has `"synthetic_media": true`, scheduled with `publishAt`, and then commits the YouTube id/link back into episodes.json (`status: scheduled`).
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
