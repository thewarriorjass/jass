# Voice 2: the Splinter narrator, acted

The first voice of this episode drifted far too high (typical pitch about 270 Hz in the mix). Version 2 goes back to the narrator of episode #2.

- `ref2.py`: makes the reference performances in the Splinter narrator's voice (Kokoro, 60% am_onyx + 40% am_adam, synthetic) with wider pitch movement.
- `record6.py`, `lines.py`: Chatterbox takes from those references. Do not write words in ALL CAPS: the voice spells them out. Record one-word shouts inside a sentence and cut them out.
- `judge6.py`, `who.py`, `voxcheck.py`: score words, voice match with the Splinter narrator, pitch and movement. Aim for a match of 0.8 or more on full lines and a middle pitch of 120 to 180 Hz.
- `mkchoice.py`: the chosen takes. `mix.flac` is the finished soundtrack, `voice_only.flac` the narration alone.
