# Snack Run

A 4 second, seamlessly looping pelican on a bike (1920x1080, 60 fps, with sound).

- `pelican.mp4`: the finished video
- `index.html`: live preview in a browser (no sound)
- `scene.js`: all the art and animation, as a pure function of time
- `audio.py`: synthesizes the soundtrack (needs NumPy)
- `render.js`: renders frames with motion blur (needs Playwright and ffmpeg)

Rebuild: `python3 audio.py && node render.js`
