# Regular shorts: cartoon style, Grady's voice, quiet natural sound

Approved by Bronsin on Jan 1, 2027 ("this is perfect") after several rounds. **Every regular short uses this from #59 on.** Topic choice, facts, strange-first rules, publishing and logging stay as in `PIPELINE.md`; this file replaces its voice, look and sound. Hex shorts (#60 and #62) keep `host/HEX.md`.
The model to match is `pipeline/cartoon/example_cork/`. Before drawing, render a few stills of it and look at them: that is the quality bar. Copy its structure and finish, never its topic.

## What Bronsin asked for (don't drift from this)
- **Better cartoon, not realistic.** No photos, no photo textures, no AI images or video.
- **Grady, American accent, easy to keep up with.** Never speed the voice up.
- **Nothing distracting in the sound.** No dings, chimes, beeps, blips, whooshes, ticking, melodies, or sounds for labels, captions or scene changes. He rejected all of these.
- **As little Higgsfield as possible:** the narration only.

## 1. Script
- `script.json`: `"voice": "grady"`, `"style": "cartoon"`, 5-7 lines, **70-85 words**, short sentences, one idea each. Aim for 28-35 s at his natural pace (about 155-160 words a minute). Too long = cut words, never speed up.
- Line 1 is the strange thing; the last line leads back into it. Plain words, no jokes that need explaining.

## 2. Voice (about 2.3 credits, the only Higgsfield use)
- Before paying: script and facts final, `setup.sh` worked, `git push` access works, and the free `estimate_audio_cost` is **4 or less**.
- `generate_audio` with exactly these params (other models change his accent: Turbo was rejected):
  `model: elevenlabs_v4`, `use_case: voiceover`, `count: 1`, `use_unlim: false`, `similarity_boost: 0.9`, `prompt: "#NN narration"`, `folder_id: 8e7a7728-733f-4b9f-bb63-b5445fef95e1`, one `dialogue` turn with `voice_type: preset`, `voice_id: e2a2d2e6-9ed2-59cd-82af-feaa27f8a678`, and `text` = the script lines word for word, with a **blank line between lines**. No emotion tags.
- Save the result as `EP/narration.mp3` (curl from `d8j0ntlcm91z4.cloudfront.net`), then `python3 -m hm.studio voice EP`. Read the printed sentence starts and pace; fix any warning by shortening the script.
- **Credit limits:** one recording per short, at most one redo, only for something clearly wrong (missing words, wrong script). **Never more than 5 credits per short**, 90 per 30 days (`voice_credits` in `episodes.json`), stop if the balance is under 150. Never buy credits, change the plan or use free-generation allowances. After a timeout check whether the job exists before sending it again.
- **If Higgsfield fails for any reason** (not connected, over a limit, download blocked): use the free voice, `"voice": "am_michael", "speed": 1.0`, keep `"style": "cartoon"` and everything else, and say "(free voice: <short reason>)" in the notification. A day is never missed because of the voice.

## 3. Look (`scenes.py`, `from hm.cartoon import *`)
- **Full screen.** No boxed picture, no empty bottom third, no plain navy background.
- **A real place for the topic**, drawn in 2-3 layers: a far room or street (moves slowly), a few props (middle), the object (near). Draw still layers once with `layer()`. Two or three small things move in the background (lights, steam, a passing car). Keep the background darker and less colourful than the object (`dim()`).
- **Bold cartoon finish:** outline every object in `INK` (9-12 px), flat colour, one shadow shape on the right, one highlight shape on the left. Saturated colours that contrast with the room. Rounded, chunky shapes.
- **One big object**, 35-60% of the screen height, with its mechanism shown as a clean cutaway. Correct construction matters more than style: check how the real thing is built before drawing it.
- **A moving camera:** `camera(t, [(time, (x, y, zoom)), ...])`, a new framing for each line, zooming in on what is being explained. First and last key are equal.
- **Cartoon movement:** wind up before a hit, squash on impact, overshoot and settle (`back()`), a small shake on big moments.
- **A face only where the object is the "character" of the story** and its feelings help explain what happens (the cork being squeezed). Use `face()` with moods strain, calm, shock, worry, jail, push, joy, no. Most mechanisms don't need one. Never on people, on more than one object, or covering the mechanism.
- **Numbers as things you can see** (three tires = three times the pressure) rather than bars or gauges.
- Labels: `chip()`, one or two at a time, never covering the mechanism, captions (y 1380-1560) or each other. Titles: `title()` at y 235 and 335. Hands: `hand()`.

## 4. Sound (`SFX()`)
- Music is automatic and very quiet. Don't add or change it.
- **4-8 effects, only for things the viewer can see making that noise**, from the list in `hm/sound.py`: thud, tap, latch, snap, creak, squeak, scrape, slide, rustle, rattle, paper, crackle, pop, fizz, air, wind, water, splash, bubbles, motor, rumble. If none fits, leave it silent or add a new one there, built from noise, never from a musical tone.

## 5. Check before the full render
- Stills: t=0, the middle of every line, every moment something appears, and the last frame (must match the first). Look at them and ask: would this look at home next to the cork example? Is anything flat, empty, cut off, overlapping or built wrong? Fix, then look again.
- The t=0 still must pass the sound-off test (`PIPELINE.md`).
- Then `python3 -m hm.studio video EP`, and look at 6 frames of the finished file.

## 6. Log
- `episodes.json`: `"format": "cartoon"`, `"voice_credits": <balance before minus after>` (0 with the free voice), `"opening"`. Commit `narration.mp3` too, so the short can be rendered again for free.
- The description doesn't need the Hex line. End the notification with "Credits: used X, left Y."

## Known mistakes (add new ones)
| Mistake | Prevention |
|---|---|
| Word timing off by up to half a second at pauses | `studio voice` snaps to the real pauses; still check one still right after every sentence start |
| A label fades in over the previous one | End the first label before the second starts |
| Big text covers the object at its best moment | Put it beside the object, slightly tilted |
