# Hex shorts (robot host)

Hex is the channel's original cartoon host: amber hex-nut head, dark glass face with two cyan oval eyes and **no mouth**, brass spring antenna, teal egg body with a speaker grille, brown tool belt. Bronsin approved the look, the mix and the voice (Miles) on Dec 26, 2026. Everything else (facts, topic choice, layout, captions, publishing) follows `PIPELINE.md`; this file only covers what is different.

**The strange-first rules at the top of `PIPELINE.md` apply to every Hex short.** What they mean here:
- **The opener picture is the first frame, so it must already show the strange thing happening to Hex**: gas creeping out of the drain at Hex, the cart wheel locked and Hex toppling over it. Not Hex standing next to a normal-looking object. Decide this before writing the picture prompt.
- **Do the sound-off test on the picture before paying for the clip.** If it fails, first try to fix it for free (our own drawing on top, the crop). A paid picture redo is the short's one allowed redo and stays within 15 credits. If it still fails, make the normal short.
- The strangeness must be true for the object. Hex can be clumsy; the mechanism can't be wrong.

## When to make one
- **Every second short: even episode numbers are Hex, odd numbers are the normal format.** That gives a fair side-by-side test at half the cost.
- Go ahead only if ALL are true, otherwise make the normal short:
  1. Higgsfield tools are available in this session (search tools for "Higgsfield").
  2. `curl` can download from `d8j0ntlcm91z4.cloudfront.net` (try the react clip URL in `hm/host.py`).
  3. Higgsfield balance is at least 150 credits.
  4. The `hex_credits` in `episodes.json` for the last 30 days add up to 180 or less.
- **If anything in the Hex steps fails and one retry doesn't fix it, make the regular cartoon short instead (`../cartoon/CARTOON.md`).** A day is never missed because of Hex. Say in the notification: "(normal format: <short reason>)".
- **Credits:** normally about 8-9 per short, hard limit **15 per short**, redos included. Check each price with the free estimate tools first. Always pass `use_unlim: false`. Never buy credits, change the plan or use the free-generation allowances.
- **Don't waste credits (Bronsin's rule; his approval prompts are off, so these rules are the only brake):**
  - Only three paid calls are allowed: one narration (`elevenlabs_v4`), one opener picture, one opener clip (`muse_video_2_0`, 5 s), each with `count: 1`. No other paid Higgsfield tool or model, no variants, no upscaling, no tests.
  - Before spending anything: topic, facts and script are final, setup.sh worked, the clip download site is reachable, `git push` access works, and the balance is written down.
  - Spend in this order and check each result before the next: narration, picture, clip. Never start the clip with a flawed picture.
  - At most **one redo in total per short**, only for something a viewer would notice, and only if it stays within 15 credits. If the price estimate is over 4 (narration), 2 (picture) or 6 (clip), stop and make the normal short.
  - After a timeout or error, check whether the job exists before sending it again. Never pay twice for the same thing.
  - If Hex is abandoned halfway, reuse the narration or picture for the next Hex short on that topic when possible.
  - End the notification with "Credits: used X, left Y."
- **Test review:** when 5 Hex shorts have been public for at least 48 hours, compare them with the 5 normal shorts around them at the same age (views, % watched, subscribers gained). Put a 2-line result with a recommendation in that day's notification, once, and add `Hex test reported: <date>` at the bottom of this file. **The test ends with #62: that is the last Hex short until Bronsin decides (he said so Jan 1, 2027). From #63 on, every number is the normal format, even ones included, unless this line is changed.**

## Where files go in Higgsfield (free)
Project **Hidden Mechanics**: `project_id 6dc36ae1-694a-4549-b685-5a18f7901cbc`, workspace `ee217b36-4303-41fa-9d4e-4953d480e3f4`.
- Before the first paid call, `create_folder` named `#NN topic` with `parent_folder_id 09643966-ecdc-4f04-a19e-f36180c1500a` ("2 Shorts"), and pass its `folder_id` on every generate call of that short. If the folder can't be made, pass the "2 Shorts" id instead; filing problems never stop a short.
- "1 Hex character" (`49f9c916-079b-4a92-a7a6-d4c0d43bf3a9`) holds the approved references. Never delete, move or add to it without Bronsin's OK.

## 1. Script
- `script.json` as usual (4-7 lines, at most 80 words, only what the story needs) with `"voice": "hex"`. Written in Hex's first person: Hex has a small everyday problem with the object, goes inside to see why, and ends back where it started.
- Line 1 = the strange thing that is happening, as a contradiction or question (under 4 s; the opener clip is only 4 s long at our speed). Last line leads back into it.
- Hex may be wrong or clumsy, but every explanation it gives is fact-checked. Hex never claims real personal experience as evidence, and never gives health, legal, financial or political advice.

## 2. Voice (about 2 credits)
- `generate_audio`, model `elevenlabs_v4`, one `dialogue` turn: `voice_type: preset`, `voice_id: e18664a7-ee4f-5273-acf8-533eb24cd366` (Miles).
- The text is the script lines joined in order, word for word, plus 3-5 emotion tags in square brackets such as `[puzzled] [curious] [excited] [sheepish]`. Tags are not spoken. No `[laughs]` or `[sighs]`: they upset the word timing.
- Save as `EP/narration.mp3`, then `python3 -m hm.hexvoice EP` writes `voice.wav` + `timeline.json` (about 18-30 s). Look at the printed line times: a line under 0.8 s or over 8 s means the match failed.

## 3. Opener picture (1 credit)
- `generate_image`, `model: auto`, `use_case: characters`, `aspect_ratio: 9:16`, reference (`image_references`) = job `4d6eebe4-2fb3-4a47-a025-a9818093684b` (Hex at the door).
- Prompt pattern: "The exact same robot character as in the reference (amber hexagonal nut head, dark round glass face with two glowing cyan oval eyes and no mouth, brass spring antenna, teal egg body with speaker grille, grey arms, brown tool belt). New scene: <the strangest moment, already happening: Hex caught in the middle of it, full body in the lower two thirds>. The object is large, simple and correct: <what must be true>. Dark navy surroundings, soft blue rim light, empty dark area in the top third. No text, no letters, no logos, no brands, no other characters."
- Look at it. Check that Hex matches, there is exactly one of the object, it is built correctly, and it passes the sound-off test. One redo at most.
- Generic objects only: no brand designs, logos or known characters.

## 4. Opener clip (5 credits)
- `generate_video`, `model: muse_video_2_0`, `mode: generate`, `duration: 5`, `aspect_ratio: 9:16`, `image_references` = the picture's job id.
- Prompt pattern: "Animate exactly this picture ... The video opens on this exact composition and the camera is completely locked. 0 to 2.5 seconds: <the strange thing keeps happening and Hex reacts; movement starts at once>. 2.5 to 5 seconds: turns its head to the camera, blinks, tilts its head and shrugs, confused. <What must stay true.> No mouth at any time. Polished 3D cartoon animation, smooth weighty movement. The dark top third stays empty. No text, no new objects, no other characters. No speech."
- Download as `EP/opener.mp4`. Make a contact sheet (2 frames per second) and look: object stays correct, no extra limbs, no mouth. One redo at most, and only for something a viewer would notice.

## 5. Scenes
- Copy the structure of `pipeline/host/example_lock/scenes.py` (its opening is older than the strange-first rules: copy the code, not how calm it starts):
  - `host.load(folder)` at the top.
  - `host.frame_story(c, t, inside, outside, focus, line1, line2)` draws the opener, the zoom into the object, the titles and the loop back. `focus` = where the object is in the opener at 1080x1920.
  - `host.reactions(c, t, beats, a)` puts Hex in the corner. Moods: `curious`, `stuck`, `happy`, `oops`. Pick the mood that fits each beat. Reaction clips are reused for free.
- Keep the area x 30-400, y 1010-1375 clear for Hex. Mechanism y 480-1010, pills at y 385.
- The mechanism is always **our own drawing**, never AI video: that is what keeps it correct. Use `grad()` with `STEEL`, `COPPER`, `BRASS`, `REDS` for a shaded, polished look.
- Include a "what goes wrong" moment when the topic allows it (Hex's wrong key), not only how it works.

## 6. Check, log, publish
- Stills as in PIPELINE.md, plus: Hex visible in every beat, never covering the mechanism; last frame = first frame.
- `episodes.json` entry gets `"format": "hex"` and `"hex_credits": <credits used>` (balance before minus after). Normal shorts get `"format": "normal"`.
- Commit `script.json`, `scenes.py`, `meta.json` and `opener.mp4`. The first time, also commit `pipeline/host/react.mp4`, so it no longer depends on Higgsfield's link.
- Description: add the line "Hex is an animated character." YouTube's altered-content setting stays "no": this is clearly a cartoon. Never make realistic people or scenes in this format.

## Known mistakes (add new ones)
| Mistake | Prevention |
|---|---|
| Extra parts on the object (a second keyhole) | Say "exactly ONE ..." and describe the object fully |
| Antenna glitches when Hex is startled | Trim around it; don't use react.mp4 3.3-4.9 s |
| Text-only prompts get mechanisms wrong | Mechanism is always our own animation |
| Picture gives Hex a frown, pupils or eyebrows when the prompt asks for "worried" eyes | Never ask for a facial emotion; say "only two plain solid cyan ovals, no eyebrows, no mouth". Retouched files cannot be uploaded from the cloud session (upload host blocked), so a fix costs the one redo |
| "Dragged behind" the object looks like Hex is pushing it (#58) | Let the clip fix it: Hex lets go, steps back with empty hands, and the object keeps moving |
| Object described as "walking" or "hopping" gets robot legs (#58) | Put Hex's whole body in plain view and say the object has only its own short feet |
