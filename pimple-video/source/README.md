# How "Inside a Pimple" was made

34.5 s, 1080x1920, 30 fps, 1034 frames. Every shot is a 3D scene rendered in Blender (Cycles) with real motion blur.

**3D scenes**
- `w.py`, `nose.py`: shared tools from the sneeze episode (sculpting with distance fields, tissue and liquid materials, cameras, lights, strands, droplets).
- `w2.py`: new shared tools: `Hero` (the liquid golden drop with squash, stretch and wobble), `Skin` (living skin with pores, hairs, redness, bulge, crater and ripples), `Head` (the see-through white head with the drop inside), `Finger` (sculpted fingertips with nails), `glow` (light that does not show up in reflections).
- `p1` race to the pimple, `p3` surfing up the hair, `p4` dead skin slams shut, `p5` germs doubling, `p6` alarm wave, `p7` white blood cells break in, `p8` pus and pressure, `p8b` time-lapse swelling, `p9` giant fingers, `p10` squeeze and held breath, `p11` pop, `p12` slow-motion freedom, `p13` what happens underneath, `p14` scar, `p15` patch, `p16` mosquito teaser. `p10w` is the wide version for the thumbnail.
- `p5b`, `p8d`, `p12b`, `p15b` are the final versions of those shots (round germs, matching white cells, cleaner goo, cleaner patch); `p5`, `p8`, `p12`, `p15` are the earlier ones.
- `final_p.sh`, `final_list.txt`: the render queue with the exact frame ranges used.

**Voice**
- `lines.py`, `record5.py`: narration with the Chatterbox voice model, from a synthetic reference voice (no real person was cloned). About 120 takes.
- `judge3.py`, `pickvo.py`, `choice.json`: takes scored for clarity, pitch movement and energy, then placed on the timeline.

**Edit, sound and checks**
- `tl.py`: timeline. `comp4.py`: grade, camera effects, rewind effect, pressure gauge, big words. `capspec4.json`, `caps4.py`: word-by-word captions. `proj4.py`: tracks the drop on screen for the YOU label.
- `snd4.py`, `mix2.py`, `build_audio4.sh`: synthesised music and effects, ducking, -14 LUFS master.
- `render_all4.py`, `need4.py`, `thumb4.py`, `thq4.sh`: final frames, delivery checks, thumbnails.

Files shared with the sneeze episode (`audio.py`, `core.py`, `blib.py`, `hud.py`, `gauge.py`, `encode2.sh`, `verify2.py`, `flash.py`, `asr2.py`) are in `sneeze-video/source/` and are put in place by `body-trip-kit/setup.sh`.

The fonts, textures, rendered frames, voice takes and voice model are not stored here, so these scripts are a record of the method and will not run on their own.
