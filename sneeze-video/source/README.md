# How "Inside a Sneeze" was made

31.9 s, 1080x1920, 30 fps, 958 frames. Every shot is a 3D scene rendered in Blender (Cycles) with real motion blur.

**3D scenes**
- `w.py`, `blib.py`: shared tools (sculpting with distance fields, tissue and liquid materials, cameras, lights, strands, droplets).
- `nose.py`, `head2.py`: the face: hollow nose with flaring nostrils and hairs, lips, sunglasses, hair.
- `s1` dive into the nostril, `s2` hair slalom, `s3` mucus splat, `s4` nerve spark, `s4b` brain, `s5` lungs, `s6` vocal cords closing, `s7` pressure, `s7b` the wind-up, `s9` blast, `s10g` droplet cloud, `s11` pinched nose, `s11b` windpipe tear, `s12` next-trip teaser. `s10w` is the wide version for the thumbnail.
- `final3.sh` to `final6.sh`: the render queues with the exact frame ranges used.

**Voice**
- `ref.py`, `record*.py`: narration with the Chatterbox voice model, from a synthetic reference voice (no real person was cloned). About 180 takes.
- `judge*.py`, `pickvo.py`: takes scored for clarity, pitch movement and energy, then placed on the timeline.

**Edit, sound and checks**
- `tl.py`: timeline. `comp.py`, `gauge.py`, `hud.py`, `caps.py`: grade, camera effects, pressure gauge, big words, word-by-word captions.
- `snd.py`, `audio.py`, `mix2.py`, `build_audio.sh`: synthesised music and effects, ducking, -14 LUFS master.
- `render_all.py`, `encode2.sh`, `need.py`, `flash.py`, `asr2.py`, `thumb2.py`: final frames, encode, delivery checks, thumbnails.

The fonts, textures, rendered frames, voice takes and voice model are not stored here, so these scripts are a record of the method and will not run on their own.
