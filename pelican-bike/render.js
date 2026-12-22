// Renders the loop with motion blur and muxes the soundtrack.
//   python3 audio.py && node render.js            -> pelican.mp4
//   node render.js --stills 0,1.7,2.2 outdir      -> preview PNGs
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const FPS = 60, SUB = 6, SHUTTER = 0.5;

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  page.on('pageerror', e => { console.error(e); process.exit(1); });
  await page.goto('file://' + path.join(__dirname, 'index.html') + '#render');
  const grab = (t, sub) => page.evaluate(([t, sub, fps, shutter]) => {
    const out = document.getElementById('c').getContext('2d');
    const buf = window.buf ||= Object.assign(document.createElement('canvas'), { width: 1920, height: 1080 });
    const b = buf.getContext('2d');
    for (let i = 0; i < sub; i++) {
      drawScene(b, t + (sub > 1 ? (i / (sub - 1) - .5) * shutter / fps : 0));
      out.globalAlpha = 1 / (i + 1);
      out.drawImage(buf, 0, 0);
    }
    out.globalAlpha = 1;
    return out.canvas.toDataURL('image/png').split(',')[1];
  }, [t, sub, FPS, SHUTTER]).then(s => Buffer.from(s, 'base64'));

  if (process.argv[2] === '--stills') {
    const dir = process.argv[4];
    for (const t of process.argv[3].split(',')) fs.writeFileSync(path.join(dir, `t${t}.png`), await grab(+t, 1));
  } else {
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
      '-i', path.join(__dirname, 'soundtrack.wav'), '-c:v', 'libx264', '-preset', 'slow', '-crf', '17',
      '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-t', '4', '-movflags', '+faststart',
      path.join(__dirname, 'pelican.mp4')], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let f = 0; f < FPS * 4; f++) {
      if (!ff.stdin.write(await grab(f / FPS, SUB))) await new Promise(r => ff.stdin.once('drain', r));
    }
    ff.stdin.end();
    const code = await new Promise(r => ff.on('close', r));
    if (code) process.exitCode = code;
  }
  await browser.close();
})();
