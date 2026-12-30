# Body Trip: series style guide and starter kit

Everything needed to make the next episode look, sound and feel exactly like the last one. **Reference episode: `hiccup-video/inside_a_hiccup.mp4` (#10), which follows `brainfreeze-video/inside_a_brain_freeze.mp4` (#6), the one that got the views.** Also worth a look: `pepper-video/inside_the_hottest_pepper.mp4` (#9), `fart-video/inside_a_fart.mp4` (#7), `cavity-video/inside_a_cavity.mp4` (#8), `mosquito-video/inside_a_mosquito.mp4` (#5), `pimple-video/inside_a_pimple_v2.mp4` (#4), `sneeze-video/inside_a_sneeze_realistic.mp4` (#3). Match them, then beat them.

| # | Episode | Folder |
|---|---|---|
| 2 | Splinter vs Your Body | `splinter-video/` |
| 3 | Inside a Sneeze | `sneeze-video/` |
| 4 | Inside a Pimple | `pimple-video/` |
| 5 | Inside a Mosquito | `mosquito-video/` |
| 6 | Inside a Brain Freeze | `brainfreeze-video/` |
| 7 | Inside a Fart | `fart-video/` |
| 8 | Inside a Cavity | `cavity-video/` |
| 9 | Inside the Hottest Pepper | `pepper-video/` |
| 10 | Inside a Hiccup | `hiccup-video/` |
| 11 | Inside a Yawn (promised at the end of #10: "Next trip: inside a yawn! Subscribe, before you catch it!") | `yawn-video/` |

## What the audience liked (read this first)

- **#6 Brain Freeze did much better than #8 Cavity.** One result per video proves nothing by itself, but the two films differ in clear ways, and #9 goes back to the side that worked:

| | #6 Brain Freeze (did well) | #8 Cavity (did not) |
|---|---|---|
| Length | 39 s | 57 s |
| Idea | a feeling everybody has had | germs who buy a house |
| Look | realistic close-ups of a body | cartoon characters |
| Payoff | one huge picture (the head freezes) | many small jokes |
| End | a twist and a tip you can use today | mostly comedy |

- So: 36 to 42 seconds, one feeling everybody knows, named in the first two seconds, a real-looking body, one chain of cause and effect, 3-2-1, one huge picture, a twist ("nothing is burning"), a tip, a true story, the next trip.
- After every upload, look at the average watch time and the second at which people leave. That is worth more than any opinion.
- "Inside a Snore" was promised at the end of #8. It can come back later, short and in the realistic style.

## Start here

```
bash body-trip-kit/setup.sh <work folder> pz
```

It builds a Blender (Python) environment, a voice environment, the narrator voice model and a speech checker, and puts a working copy of the hiccup project (older episodes fill the gaps) in `<work folder>/pz/`, ready to adapt. It prints `READY` when everything is verified. Run it first, in the background, and write the script while it works.

Before writing anything, look at the reference: make a contact sheet of the finished video (about 36 frames), look at `hiccup-video/stills/`, and read `README.md`, `plan10.py`, `tl.py`, `comp10_shots.py`, `snd10_parts.py`, `air.py` and two or three `h*.py` scenes in `hiccup-video/source/`. If you need fire, make the clips with `python firesim2.py wall`, `torch` and `burst`.

## The format (do not change)

- Vertical 1080x1920, 30 fps, 36 to 42 seconds, one take of pure momentum.
- **You are the character.** Second person, present tense. A tiny hero object travels through the body ("You're a speck of pollen, and you just flew up the wrong nose!"). It gets a yellow "YOU" label with an arrow in the first two seconds and stays on screen in most shots.
- About 17 shots in 32 seconds, average under 2 seconds. Something hits, bursts, slams, snaps or zooms every 1 to 2 seconds. The camera never rests, except for one deliberate breath-hold just before the biggest moment.
- Story shape: hook in the first line, a fast chain of cause and effect, a pressure build-up, a held breath, one huge explosion, a slow-motion payoff with a number, a "never do this" warning, a true story, then the teaser for the next trip plus subscribe. The last frames flash into the first ones so the video loops.
- Red pill badge at the top for the first seconds: `BODY TRIP #11` (change the number in `hud.py`).
- Realistic macro photography look, wet, glossy, saturated. Believable, not gory. No cartoon faces, eyes or outlines on anything. No real people; faces are sculpted and wear mirrored sunglasses.
- Simple words. Short sentences. A 10-year-old should follow it with the sound off.

## Picture

- Every shot is a real 3D scene in Blender (Cycles) with real motion blur and denoising: see `w.py` for the toolbox (sculpting with distance fields, `tissue`, `glassy`, `princ`, `tunnel`, `points`, `strands`, `cam`, `light`, `key`, `shk`). Final frames at 0.75 to 0.9 of 720x1280, then upscaled and sharpened in `comp.py`.
- Colour: hot reds, magentas and oranges against electric blue, toxic green and deep violet. One dominant colour per shot, and it must change at every cut. Two coloured lights minimum: warm key, cool rim.
- `comp.py` adds the energy: camera shake on hits, whip pans between shots, radial zoom blur, speed lines, colour fringing, one-frame flashes, liquid on the lens, lightning, light grain and vignette. Use the same functions.
- Captions: Anton, capitals, white, thick black outline, spoken word turns yellow, 92 to 118 px, centred at about y = 430 (350 when something important is behind them), two short lines at most. Code: `captions()` in `comp.py`, text in `capspec.json`, timing from the real speech via `caps.py`.
- Impact words: huge tilted Anton words that punch in on the hits (SPLAT! ZAP! SLAM! RIIIP!), colour matched to the shot. A dial, counter or meter that escalates over the build-up (`gauge.py`). Subscribe button that gets clicked by a cursor.

## Voice

- Same narrator every time, on the user's request: the male Splinter narrator of #2, but more enthusiastic. Chatterbox with `voice/ref_act1.wav` and `voice/ref_act2.wav` as references (a synthetic voice, not a real person; never clone a real person). Who he is: `voice/narrator_splinter.flac`. Listen target: `voice/narrator_example_pimple.flac`. Keep the watermark on.
- Do not use `ref_hype.wav` any more (sneeze and first pimple version): it drifted up to a middle pitch of 200 to 270 Hz and no longer sounded like a man. The user turned that voice down.
- Record with `record_voice.py`, score with `judge_voice.py`, and check the cut lines with `voxcheck.py`. Aim for a voice match of 0.75 or more on full lines and a middle pitch of 120 to 200 Hz per line, about 150 to 160 Hz over the whole narration. Very short shouts always score a low match, so compare those by pitch.
- Do not write words in ALL CAPS in the text to be spoken: he spells them out ("S, L, L"). One-word shouts recorded alone drift to another voice: record them inside a sentence ("And it goes, pop!") and cut them out with `a` in `choice.json`.
- Two voice processes at most: each needs about 4.3 GB.
- Settings that worked best: exaggeration 0.85 to 1.1, cfg 0.30 to 0.40, temperature 0.8 to 0.9. Record 6 or more takes of every line, with a few different wordings, then choose in `mkchoice.py`, which writes `choice.json`.
- He acts: whispers, yells, gasps, laughs, screams. Spell for performance ("Eww! Snot!", "GET IT OUT!", "Aah! Aaah! Aaaaaah!"). Lines are trimmed and sped up 1.0 to 1.2 times, and key words are locked to the picture hits (`on` in `choice.json`).
- Speech must stay clearly on top: at least 6 dB above music and effects in the speech band, 10 or more for normal lines (`mix2.py` prints it).

## Sound

- All synthesised (`audio.py`, `snd.py`): 150 bpm trailer-electro locked to the cuts, a hit on every cut, wet detail sounds everywhere, risers into every big moment, hard silence during the breath-hold, then the loudest hit of the video. Heartbeats speed up under tension.
- Master: -14 LUFS, true peak about -1.5 dB.

## Checks before delivery (all of them)

1. `need.py`: every 3D frame the edit asks for exists (a missing frame is silently replaced by its neighbour).
2. View the raw frames of every shot at start, middle and end. Look for holes, shapes poking through walls, flat cut edges, hard seams in the sky, blank areas. View a few finished frames at full size.
3. `flash.py`: no more than 3 brightness or red flashes in any second. Flickering red light is a seizure risk: keep light flicker slower than 3 per second or very faint.
4. `verify2.py`: length, frame count, cut times, no frozen, black or long white stretches, loudness, true peak.
5. `asr2.py` on the sound taken from the finished file: every line must be transcribed correctly.
6. Contact sheet of the finished file. Fix the weakest shot, then check again.
7. Facts: every claim backed by a good source, linked in `description.txt`.

## Delivery

`<topic>-video/`: the mp4 under 95 MB (GitHub refuses 100 MB; CRF 23 gives about 50 MB), `thumbnail_vertical.jpg` (1080x1920), `thumbnail_wide.jpg` (1280x720), `description.txt` (same layout as the sneeze one: titles, description with sources, tags, TikTok and Instagram caption, pinned comment), `stills/`, `source/` with a README. Thumbnails: one giant readable subject, 3 to 5 word warning in Anton (white plus yellow), checked at small size, rendered separately at high resolution (`thumb2.py`, `s10w.py`).

## Lessons that cost time

- **Look at the finished hook in steps of 4 frames (`fsheet.py`), not only at one picture per shot.** In #9 this caught a title that stayed on screen under the next two captions, and a "YOU" arrow that jumped from side to side. Rules now: a giant word ends before the next caption starts, a label stays on one side for the whole shot, and frame 0 already shows the first words and the arrow.
- **Do not touch the finished frames while the film is being encoded:** the file comes out cut short without a clear error. Check the frame count (`verify2.py`) of the very file you send.
- 4 processor cores, 16 GB, no graphics card. Four single-thread render jobs run well together; more than two heavy tests on top of them runs out of memory and the system kills something. Budget 10 to 45 s per frame per job, about 900 frames: two hours or more for the final frames. Lock story, voice and timing first, test with small stills (`tt2.sh TAG shot:frame ...`), then render everything in one restartable queue (`final3.sh`) that skips finished frames.
- Start long jobs with `setsid nohup ... &` and a log file. Do not wait on them with `pgrep -f`: it finds itself.
- Never overwrite or delete: write new versions to new folder names and point `tl.py` at them.
- Do not put liquid drops on the lens over red shots: they look like brown beans.
- A white flash longer than 3 or 4 frames looks like an error.
- Give wide shots of a face hair, sunglasses, ears and sky, or it looks like clay. Close-ups are safer and stronger.
- Say it once: do not repeat a big counter in the caption.
- Match directions: when the voice says "left", the picture must go left.
- The voice says "choo" like "shoo": layer two takes at different pitches with a big reverb.

- (#4) Order that worked: record the first two rounds of takes, fix the shot lengths from their word times, then render. Later takes of the same line are swapped in with a small speed change, so rendering never has to wait for the voice.
- (#4) Voice recording and rendering fight over the four cores: with both running, a frame took 75 s instead of 25 s. Record first, stop the recorder, then render with four workers.
- (#4) Render a rough moving draft of every scene (every 4th frame, quarter size, `anim.sh`) and look at it as film strips (`strip.py`). It showed what stills hide: calm cameras, subjects too small, fingers out of frame.
- (#4) `comp4.py` runs on the rough draft too (put it in `an/`), so captions, big words and effects can be checked before any final frame exists.
- (#4) A light close to a shiny drop shows up in it as a white eyeball. Use `glow()` from `w2.py`, and keep flash lights behind the drop, not in front of it.
- (#4) Fingerprint ridges must be fine and faint, or fingertips look like seashells.
- (#4) Goo that is only balls looks like balloons: add two smaller balls trailing behind each one and blend them.
- (#4) Do not show the same word as a caption and as a giant word at once (list of exceptions in `caps4.py`).
- (#4) Trailing sound of one line must not overlap the next one: the table printed by `mix2.py` shows start and end of each line.
- (#4) `ed.py` applies several text edits to a file only if every one of them matches: safer than sed on long lines.
- (#4) Before the long render, make one full-size frame of every shot (about 2 minutes in total) and look at it closely. It showed faceted germs and cube-like cells that small test pictures had hidden.
- (#4) `final_p.sh` reads its list once at the start. After changing `final_list.txt`, stop it and start it again: finished frames are kept.
- (#4) The final frames took a little under 3 hours on four cores, including four shots redone. `render_all4.py` in 3 parts took under 10 minutes; `need4.py` takes about 10 minutes on one core, so run it in the background.
- (#4) Run `flash.py` on the rough draft too: the rewind effect broke the limit (3.5 flashes in one second) long before the final frames existed.
- (#4) Keep the very first frame clean (no white flash on it): it is what people see before the video plays.
- (#4) Giant words must start with their own voice line, not with the shot.

- (#5) Real places behind the subject make it look filmed: `env()` in `hdri.py` puts the blurred skies and rooms that ship inside Blender behind a macro subject (forest, sunrise, sunset, home, night). Shallow focus plus a real sky did more for the "live action" look than any surface detail. Try three or four rotations of each and pick the one without a building in it.
- (#5) `shots.json` holds the shot list and the moment of every hit. Voice, sound, scenes and words all read it, so changing one number moves everything together. `build_audio5.sh` rebuilds the whole sound in seconds.
- (#5) Two voice recorders and the judge fill the memory completely: a render on top of them gets one of them killed. Record two rounds of every line (about 84 takes, 25 minutes), stop the recorders, then render.
- (#5) Make a complete rough cut from the drafts, with voice, words and sound, before the final frames. It showed that the victim was missing in the splat shot, that a caption covered the face in the first second, and that a giant word came before it was spoken.
- (#5) In the first shot, use one-line captions and leave the top third free for them.
- (#5) Grow brain folds or other winding patterns with `gyri.py` (short-range on, long-range off, repeated). Random noise looks like crumpled cloth. Carve the grooves where the pattern crosses zero.
- (#5) Thin wavy strands need at least 8 points per wave, or they show corners at full size.
- (#5) Pose the thumbnail as its own picture (`pw.py`) instead of taking a frame from the video.

- (#6) `snd6.py` and `comp6.py` are built from a parts file plus the shared code (`snd6_parts.py` + `mk_snd6.py`, `comp6_shots.py` + `mk_comp6.py`). Edit the parts file, run the `mk_` script: the new episode's code stays short and separate from the shared effects.
- (#6) `cs6.py out.jpg 8 7.0 19.8 ...` shows finished frames (colour, words, captions) at any film times, straight from the drafts. The quickest way to find a caption that hides the straw or a word that covers a mouth.
- (#6) When a face is the payoff (the frozen scream), take the giant words off after 0.8 seconds so people can enjoy the face.
- (#6) A hero in clear ice disappears against anything busy. Mixing in a pale blue body colour, a little of its own light, and inner cracks keeps it readable; keep the slush around it a darker, stronger blue.
- (#6) Captions per shot: one function (`CAPY` in `comp6_shots.py`) moves them up, down or lower when something important sits behind the normal place.
- (#6) A scream needs a dropped jaw and a deep mouth, not only a bigger opening (`head2.py`). Shallow mouths look painted on.
- (#6) Check that the camera never goes behind or under a big object: shoot a ray from the camera to the hero for every frame (one second of work) before drafting. One shot was completely black because the camera sat under the tongue.
- (#6) Electric sparks: broken lines that split sideways. Smooth curves look like string.
- (#6) At the biggest moment, let shake and zoom blur die within half a second. The first finished version blurred the frozen face the whole time; sharp, it hits much harder.
- (#6) Look at the finished film once as a contact sheet (every 10th frame) and fix only the frames that need it: link the good frames into a new folder and re-run `render_all6.py`, which fills in the missing ones in a minute.
- (#6) Sparks that pass right in front of the camera turn into pale smears. Switch them off when the camera overtakes them.
- (#6) A cut plus a white flash plus an explosion within half a second is already three flashes. Keep the flashes at such a cut small (`flash.py`, aim for 2.5 or less).
- (#6) Let the speech checker listen to the finished mix, not only to the takes. A word that trails off at the end of a line can get lost ("mouth" was heard as "mound"); lift that word a little in `mix2.py`.
- (#6) Never compute a big sculpted mesh while two voice recorders are running: the memory runs out and one of them is killed.
- (#7) Funny comes from contrast, not from jokes: a dead serious narrator, a silly subject, and a pause before the punch line. Set every pause by hand (`gaps` in `mkchoice7.py`). "You are a fart. ... I'm so sorry." works only with the gap.
- (#7) Voice acting: record short mood clips first (deadpan, sly, happy, panic, guard, disgust, warm, straining, evil; `mood7.py`; #8 added a house seller and a whisper), pick the best clip per mood, and let the narrator hear it right before he speaks a line of that mood. The eleven best clips are ready in `voice/moods/`, and `setup.sh` puts them in place. Same voice, far more range than one setting for everything. Two different wordings per line give the judge something real to choose from.
- (#7) Check the start of every line: "Gut bugs" was heard as "Cut buds". Adding a soft word in front ("Your gut bugs") fixed it.
- (#7) Other characters: move pitch and throat size with Praat (`character()` in `pickvo7.py`), plus a small-speaker filter for the elevator voice. One short line each is enough.
- (#7) One recorder alone makes a take in 20 seconds; two recorders, a judge and a render together make everything four times slower. Record, then judge, then render.
- (#7) Several people in a story: one long scene file with sections (`g2.py`) and `BASE` in `tl.py`. Every person has a pose function with smile, puffed cheeks, blush, green face, sweat, open mouth and hair blown up, so the reaction shots cost nothing extra.
- (#7) People without a "cartoon" look: sculpted heads, real hair strands, and mirrored sunglasses instead of eyes. The reflections in the glasses do half the work.
- (#7) Gas and smoke: a small 3D volume that shades itself (`smoke.py`), drawn over the picture. A flat 2D cloud looked like slime. Start puffs small at the mouth and let them grow while they drift.
- (#7) The biggest laugh needs silence on both sides: cut the music, one tiny "pip", a short line, then the blast; afterwards an empty second, a polite "ding-dong", and only then the next line.
- (#7) Make low sounds buzzy (energy between 300 and 2700 Hz), or a phone speaker will not play them at all.
- (#7) Two worlds, two kinds of music: action groove inside the body, polite elevator music that carries on where it left off every time we are back in the elevator.
- (#7) Around a big blast, cut straight to the moment it happens. Two dark frames between a bright cut and a bright cloud count as an extra flash.
- (#7) In a wide shot with faces, captions go on the ceiling, not on the back row (`CAPY` in `comp7_shots.py`).
- (#7) Keep something awkward abstract: the "exit" is a yellow balloon neck, not body parts. It is funnier and it can stay up on every platform.
- (#7) A fast ride through a red tunnel failed the red-flash check: the wall jumped between pure red, orange and pink. `deflick.py` steadies the brightness, and one line in `comp7_shots.py` ("flash safety") turns the extra red into hot magenta while the camera is fast. That took red from 3.5 to 1.5 per second and stays vivid; plain desaturating made the shot dusty. Check single stretches early with `segflash.sh`.
- (#7) `thumb7.py` was used with `VS=236 VY=268 WS=272 WX=470 WYT=470 GW=216 GV=203`, on pictures from `thq7b.sh tf 1.5 20`. Leave every pair of glasses uncovered: the faces are the joke.
- (#8) Give the subject one silly human idea and follow it to the end. Here a cavity is a house: for sale, sold, building work, party, landlord, evicted, next house. Every science fact then has a place in the story and nothing needs a separate explanation.
- (#8) A cast needs colours, not faces. Seven fuzzy germs differ only in colour, hat and glasses (`germ.py`), and everybody can tell them apart on a phone. Check the actor against the wall: a pink arm in front of a pink wall was invisible, so the blue germ got the job.
- (#8) Cut the subject open like a dollhouse (`c5.py`). One picture shows the rooms, the layers and the nerve, and it is also the thumbnail.
- (#8) One prop per joke, readable in half a second: a sugar cube as a toilet, a newspaper with Grandma on the front page, a SOLD sticker, an EVICTED sign, a suitcase.
- (#8) The same person four times (grin, scream, gold tooth, asleep) is funnier than four people. `gran8.py` keeps one Grandma with real curved teeth and four mouths.
- (#8) A dive or fly-out needs a complete object. The cut tooth got roots, nerves, bone and gums because the camera pulls back to show all of it.
- (#8) Whisper's word times drift by up to 0.4 seconds in lines with long pauses. `pickvo8.py` finds the real pauses in the sound and moves the words to them; after that captions and hits fit without any work by hand.
- (#8) Record one round of every line, build the whole film with it, and record second takes while the pictures are being drafted (`jloop.sh` judges them as they arrive). Five of them were livelier and went in without changing a single cut.
- (#8) Finished frames come out of Blender almost unpacked. `repng.py fin` repacks them in the background without loss, to a third of the size.
- (#8) Raise the camera picture (`shift_y`) when a giant word would cover the hero, before the final render.
- (#8) Run the speech checker on the finished mix and read it as an automatic subtitle: a whispered one-syllable "boop" came back as a swear word. Tiny one-word lines are safer as a made sound (see `BOOPV` in `snd8_parts.py`) with the word on screen.
- (#8) Arms and other tubes that bend to straight up: call `strands(..., carry=True)`, otherwise the tube flips and shows a gap at the elbow. Look at every joint at full size before the final frames.
- (#8) After a late fix, set only the changed frames aside and run `render_all8.py` again: it skips frames that exist, so a new film takes about ten minutes.
- (#9) Build the cut from the voice, not the other way round: `plan9.py` reads the spoken words and puts every hit on its word. Changing a take then takes half a minute, and nothing has to be moved by hand.
- (#9) Record short second versions of every line early. The first script ran 47 seconds; shorter lines brought it to 42 without cutting a single idea. Take the liveliest take for the very first line.
- (#9) Fire must be simulated, not drawn. `firesim2.py` makes three small loops, `hot.py` bends them around a head. Never squash a flame clip to make it lower: fade it instead, or it looks like lava.
- (#9) Sparks and glowing drops: keep emission below about 1.5. Stronger ones turn pale pink instead of orange.
- (#9) Take the giant word away after one second when the picture behind it is the payoff.
- (#9) Look at every anatomy shot as a stranger would. A correct picture of the vocal cords could be misread, so the hiccup is now told on the face, which is also clearer and funnier.
- (#9) In a shot that waits for something (water, then milk), move the camera closer while it waits.

- (#10) `mkchoice10.py rel` writes an empty timeline on the very first run, so `build_audio10.sh` works from nothing as soon as the takes are scored.
- (#10) `onscreen()` in `air.py` puts a thing at a fixed place on the screen in front of a moving camera. Use it for the hero in every shot where the hero only watches: twice he had silently floated out of the picture.
- (#10) Faces come from `mkf.py`: one line of numbers per face (puffed cheeks, five steps of a yawn), sculpted once and kept as a file. Make the box bigger for puffed cheeks, or they are cut open. Never pinch the lips between two puffed cheeks: that shape can be misread.
- (#10) Clear glasses of water look milky with much body colour: keep `body` near .2 and make the mixed colour a strong blue.
- (#10) In a red tunnel, pale and pink rings along the wall give speed and depth that wall texture alone does not.
- (#10) A ride out of the body needs somewhere to arrive: end it in a bright sky, reached before the cut, not a small light at the end.
- (#10) After the first complete rough cut, throw out the three weakest shots, even when they are good enough. The opening, the ice water and the doctor were all rebuilt that way, and each one got clearly better.
- (#10) If the voice carries on while the picture calms down (a joke that needs a pause, "nobody knows"), let drawn things keep moving: `qmarks()` in `comp10_shots.py` pops up question marks one after the other with a rising sound, and it needs no new 3D frames.
- (#10) Start with the event itself: the first hiccup hits on frame 2, before the first word, and snaps the camera from a close-up to the whole face. Compare two or three openings as strips of small frames (`strip.py`) before choosing.
- (#10) A dull object shot (a glass on a table) comes alive with a face behind it that reacts: near, middle and far in one picture.
- (#10) A fly-through instead of a cut: the camera dives into the soda, green with bubbles fills the picture, and it opens again in the stomach (`dive()` in `comp10_shots.py`).
- (#10) Record a second round of takes for the key lines after the first cut. Of eleven lines, six got a livelier take in the same voice. Two voice processes fill the memory completely: run nothing else next to them, not even small drafts.
- (#10) Hiccup sounds: record "Oh no! Hic! Hic!" as one line and cut the single hics out with `a` and `b`. "Hic!" alone drifts to another voice.

## Where #11 can beat #10

- A yawn spreads: people yawn when they see, hear or even read about one. Say it in the first two seconds ("Try to watch this without yawning") and count the viewers who failed. No other episode has a built-in challenge for the comments.
- You could again be a breath of air: the jaw drops, a huge slow breath pulls you in, the ears pop, the lungs stretch, the eyes water, and out you go into the next person, who then yawns too. That is a chain across faces, a bus, a city, a zoo.
- One huge picture: a yawn that travels around the whole Earth.
- Honest twist, to check with sources first: nobody is sure why we yawn. Cooling the brain and waking up are ideas, not facts, and "you need more oxygen" was tested and did not hold up.
- Many animals yawn too, and some dogs seem to catch yawns from people. Check before using it.
- `h16.py` already has the face that yawns (`yw1` to `yw4` in `mkf.py`), and `yawnsnd()` in `snd10_parts.py` has a yawn sound.
- Slow is the danger: a yawn is long. Keep the cuts fast and let only one yawn play in full length, at the big moment.
