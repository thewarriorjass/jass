# Snack Run

A 4 second, seamlessly looping pelican on a bike (1920x1080, 60 fps, with sound).

- `pelican.mp4`: the finished video
- `index.html`: live preview in a browser (no sound)
- `scene.js`: all the art and animation, as a pure function of time
- `audio.py`: synthesizes the soundtrack (needs NumPy)
- `render.js`: renders frames with motion blur (needs Playwright and ffmpeg)

Rebuild: `python3 audio.py && node render.js`

## Realistic 3D version

`realistic/pelican_realistic.mp4` (1280x720, 30 fps) is modelled, animated and rendered in Blender.
Rebuild from `realistic/` with Python 3.13 and `pip install bpy numpy`:

    python scene3d.py --out frames --device optix   # NVIDIA RTX; omit --device for CPU. --scale 150 for 1080p
    python audio_real.py
    ffmpeg -framerate 30 -i frames/%04d.png -i soundtrack.wav -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -t 4 pelican_realistic.mp4
