# How the video was made

24.1 s, 1080x1920, 30 fps, 723 frames.

- `prep.py`, `prep2.py`: cut the photoreal stills into layers.
- `blib.py`, `rbc_loop.py`: Blender (Cycles) render of the blood-cell flow.
- `core.py`, `shots.py`, `hud.py`, `render.py`: animate the 8 shots, captions and health bars.
- `vo1.py`, `vo2.py`: narration with the Kokoro v1.0 voice model (60% am_onyx, 40% am_adam).
- `audio.py`, `mix.py`: synthesised music and effects, ducking, -14 LUFS master.
- `encode.sh`, `verify.py`, `asr.py`: final encode and delivery checks.

The stills, cut-out layers, fonts and voice model are not stored here, so these scripts are a record of the method and will not run on their own.
