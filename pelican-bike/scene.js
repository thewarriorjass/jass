// "Snack Run": a 4 second seamless loop. drawScene(ctx, t) is a pure function of time.
'use strict';

const W = 1920, H = 1080, DUR = 4;
const TAU = Math.PI * 2;
const INK = '#2b2440';

// ---------- maths ----------
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp = (a, b, u) => a + (b - a) * u;
const smooth = u => { u = clamp(u); return u * u * (3 - 2 * u); };
const seg = (t, a, b) => smooth((t - a) / (b - a));
const pulse = (t, a, b, c, d) => seg(t, a, b) * (1 - seg(t, c, d));
const wrap = (v, p) => ((v % p) + p) % p;
const rnd = i => { const s = Math.sin(i * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const rot = (x, y, a) => [x * Math.cos(a) - y * Math.sin(a), x * Math.sin(a) + y * Math.cos(a)];

// ---------- drawing helpers ----------
function ink(c, fill, lw = 5) {
  if (fill) { c.fillStyle = fill; c.fill(); }
  if (lw) { c.lineWidth = lw; c.strokeStyle = INK; c.lineJoin = c.lineCap = 'round'; c.stroke(); }
}
function circle(c, x, y, r, fill, lw = 0) { c.beginPath(); c.arc(x, y, r, 0, TAU); ink(c, fill, lw); }
function ellipse(c, x, y, rx, ry, a, fill, lw = 0) { c.beginPath(); c.ellipse(x, y, rx, ry, a, 0, TAU); ink(c, fill, lw); }
function line(c, pts, color, w, outline = 0) {
  c.lineCap = c.lineJoin = 'round';
  const path = () => { c.beginPath(); pts.forEach((p, i) => i ? c.lineTo(...p) : c.moveTo(...p)); };
  if (outline) { path(); c.strokeStyle = INK; c.lineWidth = w + outline * 2; c.stroke(); }
  path(); c.strokeStyle = color; c.lineWidth = w; c.stroke();
}
function lg(c, x0, y0, x1, y1, stops) {
  const g = c.createLinearGradient(x0, y0, x1, y1);
  stops.forEach(s => g.addColorStop(...s));
  return g;
}
const bez = (p0, p1, p2, p3, u) => {
  const v = 1 - u;
  return [0, 1].map(k => v * v * v * p0[k] + 3 * v * v * u * p1[k] + 3 * v * u * u * p2[k] + u * u * u * p3[k]);
};

// ---------- timing ----------
const WHEEL_HZ = 2, CRANK_HZ = 1.25, BOB_HZ = 2.5;          // all complete whole cycles in 4 s
const R = 165, GROUND = 930, SPEED = TAU * R * WHEEL_HZ;     // road moves exactly with the tyres
const T_LAUNCH = 1.05, T_CATCH = 2.12;

// ---------- background ----------
function sky(c, t) {
  c.fillStyle = lg(c, 0, 0, 0, 640, [[0, '#3f5fa8'], [.45, '#8e86c4'], [.75, '#f2a7a0'], [1, '#ffd9a0']]);
  c.fillRect(0, 0, W, 660);
  const g = c.createRadialGradient(1540, 430, 40, 1540, 430, 520);
  g.addColorStop(0, 'rgba(255,240,190,.95)'); g.addColorStop(.25, 'rgba(255,200,130,.45)'); g.addColorStop(1, 'rgba(255,180,120,0)');
  c.fillStyle = g; c.fillRect(0, 0, W, 660);
  circle(c, 1540, 430, 82, '#fff3c4');
  // clouds: one tile per loop
  for (let i = 0; i < 7; i++) {
    const x = wrap(i * 340 + rnd(i) * 120 - t / DUR * 2380, 2380) - 230;
    const y = 90 + rnd(i + 9) * 250, s = .6 + rnd(i + 3) * .7;
    c.save(); c.translate(x, y); c.scale(s, s);
    for (const [dy, col] of [[9, 'rgba(226,130,150,.55)'], [0, 'rgba(255,236,224,.92)']]) {
      c.beginPath();
      c.roundRect(-110, dy - 12, 230, 42, 21);
      c.arc(-45, dy - 8, 38, 0, TAU); c.moveTo(75, dy - 24); c.arc(20, dy - 24, 55, 0, TAU);
      c.moveTo(103, dy - 4); c.arc(70, dy - 4, 33, 0, TAU);
      c.fillStyle = col; c.fill();
    }
    c.restore();
  }
}

function seaAndFar(c, t) {
  // headlands
  const hill = (period, speed, base, amp, col, seed) => {
    const off = t / DUR * speed;
    c.beginPath(); c.moveTo(0, 650);
    for (let x = 0; x <= W; x += 12) {
      const u = (x + off) / period * TAU;
      const h = Math.max(0, Math.sin(u + seed) * .7 + Math.sin(u * 3 + seed * 2) * .3);
      c.lineTo(x, base - h * amp);
    }
    c.lineTo(W, 650); c.closePath(); c.fillStyle = col; c.fill();
  };
  hill(1600, 1600, 612, 105, '#a583ae', 1.3);
  // sea
  c.fillStyle = lg(c, 0, 605, 0, 800, [[0, '#f0a996'], [.12, '#6f8fbd'], [1, '#2c6f93']]);
  c.fillRect(0, 608, W, 200);
  // sun glitter
  for (let i = 0; i < 90; i++) {
    const d = rnd(i), y = 614 + d * d * 165;
    const x = 1540 + (rnd(i + 50) - .5) * (90 + d * 380);
    const tw = Math.sin(TAU * (t * (1 + (i % 3)) / 2 + rnd(i + 7)));
    if (tw > 0) { c.fillStyle = `rgba(255,236,180,${tw * .85})`; c.fillRect(x - 14 * tw, y, 28 * tw + 4, 2 + d * 3); }
  }
  // lighthouse and boat drift past once per loop
  const P = 2600;
  const lx = wrap(1750 - t / DUR * P, P) - 250;
  c.save(); c.translate(lx, 612);
  ellipse(c, 0, 8, 130, 22, 0, '#6d567f');
  c.beginPath(); c.moveTo(-26, 0); c.lineTo(-16, -130); c.lineTo(16, -130); c.lineTo(26, 0); c.closePath(); ink(c, '#fbefe4', 3);
  c.fillStyle = '#d9574f';
  for (const y of [-42, -98]) { c.beginPath(); c.moveTo(-23 - y * .02, y); c.lineTo(-20, y - 24); c.lineTo(20, y - 24); c.lineTo(23 + y * .02, y); c.fill(); }
  c.fillStyle = '#ffe9a0'; c.fillRect(-13, -152, 26, 22);
  c.beginPath(); c.moveTo(-20, -152); c.lineTo(0, -172); c.lineTo(20, -152); c.closePath(); ink(c, '#d9574f', 3);
  c.restore();
  const bx = wrap(560 - t / DUR * P, P) - 250, by = 660 + Math.sin(TAU * t / 2) * 3;
  c.beginPath(); c.moveTo(bx, by - 96); c.lineTo(bx + 46, by - 14); c.lineTo(bx, by - 14); c.closePath(); ink(c, '#fff4e6', 3);
  c.beginPath(); c.moveTo(bx - 6, by - 76); c.lineTo(bx - 40, by - 14); c.lineTo(bx - 6, by - 14); c.closePath(); ink(c, '#ffc9b0', 3);
  c.beginPath(); c.moveTo(bx - 52, by - 8); c.lineTo(bx + 56, by - 8); c.lineTo(bx + 34, by + 12); c.lineTo(bx - 34, by + 12); c.closePath(); ink(c, '#b9445a', 3);
  // wave lines
  for (let row = 0; row < 5; row++) {
    const y = 650 + row * row * 7 + row * 12, per = 240, off = wrap(t / DUR * per * (row + 2), per);
    for (let x = -per; x < W + per; x += per) {
      const px = x - off + rnd(row) * per;
      line(c, [[px, y], [px + 25 + row * 8, y - 3], [px + 50 + row * 16, y]], 'rgba(220,240,255,.35)', 3);
    }
  }
}

function midground(c, t) {
  // dunes with grass
  const P = 1920, off = t / DUR * P * 2;
  const top = x => 775 - 26 * Math.sin((x + off) / P * TAU * 2) - 12 * Math.sin((x + off) / P * TAU * 5 + 1);
  c.beginPath(); c.moveTo(0, 900);
  for (let x = 0; x <= W; x += 10) c.lineTo(x, top(x));
  c.lineTo(W, 900); c.closePath();
  c.fillStyle = lg(c, 0, 740, 0, 860, [[0, '#f4c58c'], [1, '#d99a73']]); c.fill();
  for (let i = 0; i < 26; i++) {
    const x = wrap(i * 148 + rnd(i) * 90 - off, P * 2) - 100;
    if (x > W + 60) continue;
    const y = top(x) + 14 + rnd(i + 4) * 24;
    for (let k = -3; k <= 3; k++) {
      const sway = Math.sin(TAU * (t + rnd(i + k))) * 4 - 12;
      c.beginPath(); c.moveTo(x + k * 5, y);
      c.quadraticCurveTo(x + k * 9, y - 28, x + k * 14 + sway, y - 40 - rnd(i * 7 + k) * 24);
      c.strokeStyle = k % 2 ? '#5f8a6b' : '#7aa273'; c.lineWidth = 4; c.lineCap = 'round'; c.stroke();
    }
  }
  // promenade fence
  const sp = SPEED * .55 * DUR / 19, fo = wrap(t * SPEED * .55, sp);
  for (const y of [790, 825]) line(c, [[-10, y], [W + 10, y]], '#a9677a', 9);
  for (let x = -fo; x < W + sp; x += sp) {
    line(c, [[x, 768], [x, 866]], '#8d516c', 18);
    line(c, [[x - 4, 772], [x - 4, 860]], '#c98388', 5);
  }
}

function road(c, t) {
  c.fillStyle = lg(c, 0, 855, 0, H, [[0, '#8b6f8c'], [.2, '#6b5878'], [1, '#3c3355']]);
  c.fillRect(0, 855, W, H - 855);
  c.fillStyle = '#e9b9a0'; c.fillRect(0, 852, W, 12);
  const d = t * SPEED;
  for (let i = 0; i < 90; i++) {
    const depth = rnd(i + 2), y = 878 + depth * 190;
    const x = wrap(rnd(i) * 2400 - d, SPEED * DUR / 7) % 2400;
    for (let k = -1; k < 2; k++) ellipse(c, x + k * SPEED * DUR / 7, y, 3 + depth * 7, 1.5 + depth * 2, 0, i % 2 ? 'rgba(255,220,200,.22)' : 'rgba(30,20,50,.28)');
  }
  const sp = SPEED / 4;            // dash period: whole number per loop
  for (let x = -wrap(d, sp); x < W + sp; x += sp) {
    c.beginPath(); c.moveTo(x, 1000); c.lineTo(x + 220, 1000); c.lineTo(x + 205, 1022); c.lineTo(x - 15, 1022); c.closePath();
    c.fillStyle = '#ffe3b3'; c.fill();
  }
}

function foreground(c, t) {
  const P = SPEED * DUR / 2;
  for (let i = 0; i < 6; i++) {
    const x = wrap(i * P / 6 + rnd(i) * 300 - t * SPEED * 1.0, P) - 200;
    if (x > W + 200) continue;
    for (let k = -5; k <= 5; k++) {
      c.beginPath(); c.moveTo(x + k * 12 - 9, H + 10);
      c.quadraticCurveTo(x + k * 18, 1040, x + k * 27 - 22, 1000 + Math.abs(k) * 9 + rnd(i * 11 + k) * 25);
      c.quadraticCurveTo(x + k * 18 + 8, 1045, x + k * 12 + 9, H + 10);
      c.fillStyle = k % 2 ? '#2d3a4f' : '#3d5560'; c.fill();
    }
  }
}

// ---------- bicycle ----------
const REAR = [690, GROUND - R], FRONT = [1270, GROUND - R], BB = [920, 778];
const SEAT = [842, 565], HEAD_TOP = [1176, 548], HEAD_BOT = [1198, 622], GRIP = [1133, 472], BELL = [1168, 468];
const TEAL = '#1fae9f', TEAL_HI = '#8ce6d2';

function wheel(c, [x, y], t) {
  circle(c, x, y, R - 13, null);
  c.beginPath(); c.arc(x, y, R - 13, 0, TAU); c.lineWidth = 34; c.strokeStyle = INK; c.stroke();
  c.lineWidth = 12; c.strokeStyle = '#f3dfc4'; c.beginPath(); c.arc(x, y, R - 19, 0, TAU); c.stroke();
  c.lineWidth = 8; c.strokeStyle = '#c9ced8'; c.beginPath(); c.arc(x, y, R - 31, 0, TAU); c.stroke();
  const a = t * WHEEL_HZ * TAU;
  for (let i = 0; i < 18; i++) {
    const q = a + i * TAU / 18;
    line(c, [[x + Math.cos(q + 1.2) * 14, y + Math.sin(q + 1.2) * 14], [x + Math.cos(q) * (R - 34), y + Math.sin(q) * (R - 34)]], 'rgba(235,238,245,.85)', 2.5);
  }
  const rx = x + Math.cos(a) * (R - 58), ry = y + Math.sin(a) * (R - 58);   // reflector
  c.save(); c.translate(rx, ry); c.rotate(a); c.beginPath(); c.roundRect(-6, -17, 12, 34, 5); ink(c, '#ffb13d', 3); c.restore();
  circle(c, x, y, 17, '#c9ced8', 4);
}

function fender(c, [x, y], a0, a1) {
  c.lineCap = 'round';
  for (const [w, col] of [[30, INK], [21, TEAL], [5, TEAL_HI]]) {
    c.beginPath(); c.arc(x, y, R + (w === 5 ? 17 : 12), a0, a1); c.lineWidth = w; c.strokeStyle = col; c.stroke();
  }
}

const pedalPos = (t, far) => {
  const a = t * CRANK_HZ * TAU + (far ? Math.PI : 0) + .6;
  return [BB[0] + Math.cos(a) * 68, BB[1] + Math.sin(a) * 68];
};

function crank(c, t, far) {
  const p = pedalPos(t, far);
  line(c, [BB, p], far ? '#8f94a8' : '#d5d9e4', 14, 4);
  c.beginPath(); c.roundRect(p[0] - 30, p[1] - 9, 60, 18, 7); ink(c, far ? '#4a3f5e' : '#5d5175', 4);
}

function chain(c, t) {
  const d = -t * CRANK_HZ * TAU * 58;
  c.save(); c.setLineDash([9, 7]); c.lineDashOffset = d;
  c.beginPath(); c.moveTo(REAR[0], REAR[1] - 30); c.lineTo(BB[0], BB[1] - 58);
  c.arc(BB[0], BB[1], 58, -Math.PI / 2, Math.PI / 2);
  c.lineTo(REAR[0], REAR[1] + 30); c.arc(REAR[0], REAR[1], 30, Math.PI / 2, Math.PI * 1.5);
  c.lineWidth = 9; c.strokeStyle = INK; c.stroke(); c.restore();
}

function frame(c, t) {
  chain(c, t);
  circle(c, ...REAR, 27, '#b9bfce', 4);
  const tube = (a, b, w = 20) => { line(c, [a, b], TEAL, w, 5); line(c, [[a[0], a[1] - w * .22], [b[0], b[1] - w * .22]], TEAL_HI, 4); };
  tube(REAR, BB, 15); tube(REAR, SEAT, 15);
  tube(BB, SEAT); tube([856, 604], HEAD_TOP); tube(BB, HEAD_BOT, 24);
  tube(HEAD_TOP, HEAD_BOT, 30);
  c.beginPath(); c.moveTo(...HEAD_BOT); c.quadraticCurveTo(1232, 700, ...FRONT); c.lineCap = 'round';
  c.lineWidth = 26; c.strokeStyle = INK; c.stroke(); c.lineWidth = 16; c.strokeStyle = TEAL; c.stroke();
  // chainring
  const a = t * CRANK_HZ * TAU;
  circle(c, ...BB, 54, '#e4c36a', 5); circle(c, ...BB, 40, '#6b5878', 3);
  for (let i = 0; i < 5; i++) line(c, [BB, [BB[0] + Math.cos(a + i * TAU / 5) * 42, BB[1] + Math.sin(a + i * TAU / 5) * 42]], '#e4c36a', 9);
  circle(c, ...BB, 14, '#d5d9e4', 4);
  // saddle
  line(c, [SEAT, [836, 540]], '#c9ced8', 11, 4);
  c.beginPath(); c.moveTo(772, 522); c.quadraticCurveTo(830, 506, 906, 532); c.quadraticCurveTo(912, 544, 896, 546);
  c.quadraticCurveTo(850, 538, 800, 552); c.quadraticCurveTo(764, 548, 772, 522); c.closePath(); ink(c, '#8a4b35');
}

function handlebars(c) {
  line(c, [HEAD_TOP, [1164, 494], [1180, 470], [1158, 462], GRIP], '#d5d9e4', 12, 4);
  line(c, [GRIP, [1105, 478]], '#8a4b35', 20, 4);
}

function bell(c, t) {
  const ring = Math.max(pulse(t, 3.08, 3.1, 3.14, 3.28), pulse(t, 3.34, 3.36, 3.4, 3.54));
  const j = Math.sin(t * 190) * 4 * ring;
  c.beginPath(); c.arc(BELL[0] + j, BELL[1] - 4, 21, Math.PI, TAU); c.closePath(); ink(c, '#ffd45c', 4);
  circle(c, BELL[0] + j - 7, BELL[1] - 15, 5, '#fff3c0');
  for (const [t0, k] of [[3.1, 0], [3.36, 1]]) {
    const u = (t - t0) / .42;
    if (u < 0 || u > 1) continue;
    c.globalAlpha = 1 - u * u;
    for (let i = 0; i < 3; i++) {
      const q = -1.25 + i * .5 + k * .12, r0 = 38 + u * 46, r1 = r0 + 26;
      line(c, [[BELL[0] + Math.cos(q) * r0, BELL[1] + Math.sin(q) * r0], [BELL[0] + Math.cos(q) * r1, BELL[1] + Math.sin(q) * r1]], '#fff7d6', 7, 3);
    }
    c.globalAlpha = 1;
  }
}

function basket(c, t) {
  // stowaway fish tails; the second one pops up to replace the escapee
  const wig = Math.sin(TAU * t * 2) * .16;
  tail(c, 1346, 540, -1.25 + wig, '#79b7d9');
  const back = t < T_LAUNCH ? 1 : seg(t, 3.45, 3.8);
  const boing = 1 + Math.sin(clamp((t - 3.55) / .45) * Math.PI * 2) * .18;
  if (back > 0) tail(c, 1286, 542 + (1 - back) * 90, (-1.8 - wig) * boing, '#f6a15a');
  c.beginPath(); c.moveTo(1232, 558); c.lineTo(1390, 558); c.lineTo(1370, 650); c.quadraticCurveTo(1310, 664, 1250, 650); c.closePath();
  ink(c, '#c8894e');
  c.save(); c.clip();
  for (let y = 566; y < 665; y += 17) for (let x = 1224 + ((y / 17) % 2 | 0) * 12; x < 1400; x += 24) ellipse(c, x, y, 11, 6, 0, '#e3ab68', 2);
  c.restore();
  c.beginPath(); c.roundRect(1224, 548, 174, 20, 10); ink(c, '#a86b3a', 4);
  line(c, [[1250, 646], [1215, 640], [1190, 590]], '#c9ced8', 8, 3);
  // headlamp
  c.beginPath(); c.arc(1218, 672, 20, -Math.PI / 2, Math.PI / 2); c.closePath(); ink(c, '#fff0a8', 4);
  c.beginPath(); c.roundRect(1194, 654, 26, 36, 8); ink(c, '#d5d9e4', 4);
}

function tail(c, x, y, a, col) {
  c.save(); c.translate(x, y); c.rotate(a);
  c.beginPath(); c.moveTo(-30, -13); c.quadraticCurveTo(14, -10, 30, -8); c.lineTo(58, -30); c.quadraticCurveTo(46, 0, 58, 30); c.lineTo(30, 8); c.quadraticCurveTo(14, 10, -30, 13); c.closePath();
  ink(c, col, 4); c.restore();
}

// ---------- fish ----------
function fish(c, x, y, a, flap) {
  c.save(); c.translate(x, y); c.rotate(a);
  c.save(); c.translate(-42, 0); c.rotate(flap * .6);
  c.beginPath(); c.moveTo(4, 0); c.lineTo(-34, -28); c.quadraticCurveTo(-22, 0, -34, 28); c.closePath(); ink(c, '#f08a46', 4); c.restore();
  c.beginPath(); c.moveTo(-14, -26); c.quadraticCurveTo(4, -52, 20, -26); ink(c, '#f08a46', 4);
  c.beginPath(); c.moveTo(-46, 0); c.bezierCurveTo(-20, -42, 40, -38, 56, -2); c.bezierCurveTo(40, 34, -20, 38, -46, 0); c.closePath();
  ink(c, lg(c, 0, -30, 0, 30, [[0, '#ff9a4d'], [.6, '#ffc36b'], [1, '#ffeac0']]), 4);
  circle(c, 30, -9, 12, '#fff', 3); circle(c, 33, -9, 5.5, INK);
  ellipse(c, 50, 9, 6, 8, .3, '#8c2f45', 3);                     // panicked mouth
  line(c, [[10, -22], [4, 0], [10, 20]], '#e0763c', 3);
  c.restore();
}

// ---------- pelican ----------
function pose(t) {
  const bob = Math.sin(TAU * BOB_HZ * t) * 7 * (1 - pulse(t, 1.9, 2.1, 2.3, 2.6));
  const look = pulse(t, 1.12, 1.42, 2.3, 2.62);          // head up to track the fish
  const gulp = pulse(t, 2.3, 2.55, 2.72, 3.0);           // chin up to swallow
  const squash = pulse(t, 2.1, 2.16, 2.18, 2.34);
  const nod = pulse(t, 3.02, 3.12, 3.48, 3.72);
  const hx = 1108 + look * 8 - gulp * 30 + nod * 10;
  const hy = 262 + bob * 1.3 - look * 18 - gulp * 34 + squash * 26 + nod * 6;
  const ha = .09 + Math.sin(TAU * BOB_HZ * t - .9) * .025 - look * .44 - gulp * .46 + nod * .05 + pulse(t, 1.05, 1.2, 1.35, 1.5) * .22;
  const open = pulse(t, 1.55, 1.95, T_CATCH + .02, T_CATCH + .11);
  return { bob, hx, hy, ha, open, gulp, squash, look };
}
const mouth = t => { const p = pose(t), [dx, dy] = rot(128, 8, p.ha); return [p.hx + dx, p.hy + dy]; };

function fishFlight(t) {
  const start = [1296, 545], end = mouth(T_CATCH);
  const u = (t - T_LAUNCH) / (T_CATCH - T_LAUNCH);
  const x = lerp(start[0], end[0], u) + Math.sin(u * Math.PI) * 190;
  const y = lerp(start[1], end[1], u) - 4 * 250 * u * (1 - u);
  return [x, y];
}

function legs(c, t, far) {
  const p = pose(t), ped = pedalPos(t, far);
  const hip = [far ? 896 : 868, 505 + p.bob];
  const ankle = [ped[0] - 20, ped[1] - 30];
  const l1 = 168, l2 = 168;
  const dx = ankle[0] - hip[0], dy = ankle[1] - hip[1], d = Math.min(Math.hypot(dx, dy), l1 + l2 - 1);
  const a = Math.atan2(dy, dx) - Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1));
  const knee = [hip[0] + Math.cos(a) * l1, hip[1] + Math.sin(a) * l1];
  const col = far ? '#d9772f' : '#ff9c38';
  line(c, [knee, ankle], col, 21, 5);
  line(c, [hip, knee], col, 25, 5);
  ellipse(c, lerp(hip[0], knee[0], .14), lerp(hip[1], knee[1], .14), 40, 29, a, far ? '#d5cddd' : '#f6f0ee', 5);
  // webbed foot
  c.save(); c.translate(...ankle); c.rotate(Math.sin(t * CRANK_HZ * TAU + (far ? Math.PI : 0)) * .16);
  c.beginPath(); c.moveTo(-10, -10); c.quadraticCurveTo(28, -6, 66, 12); c.quadraticCurveTo(50, 17, 52, 28);
  c.quadraticCurveTo(34, 21, 26, 30); c.quadraticCurveTo(10, 22, -13, 24); c.quadraticCurveTo(-18, 4, -10, -10); c.closePath();
  ink(c, col, 5); line(c, [[2, 4], [50, 17]], far ? '#b65c24' : '#e07a22', 3); line(c, [[0, 8], [24, 23]], far ? '#b65c24' : '#e07a22', 3);
  c.restore();
}

function wing(c, t, far) {
  const p = pose(t);
  const sh = [far ? 1010 : 958, 415 + p.bob];
  const tap = Math.max(pulse(t, 3.0, 3.09, 3.11, 3.2), pulse(t, 3.26, 3.35, 3.37, 3.48));
  const hand = far ? [1138, 472] : [lerp(1112, 1152, tap), lerp(470, 462, tap) - Math.sin(tap * Math.PI) * 24];
  const elbow = [(sh[0] + hand[0]) / 2 - 34, (sh[1] + hand[1]) / 2 + 58];
  c.beginPath();
  c.moveTo(sh[0] - 40, sh[1] - 22);
  c.quadraticCurveTo(sh[0] + 50, sh[1] - 40, elbow[0] + 36, elbow[1] - 40);
  c.quadraticCurveTo(hand[0] - 30, hand[1] - 2, hand[0] + 6, hand[1] - 18);
  c.quadraticCurveTo(hand[0] + 30, hand[1] - 2, hand[0] + 14, hand[1] + 18);
  c.quadraticCurveTo(hand[0] - 24, hand[1] + 26, elbow[0] + 8, elbow[1] + 30);
  c.quadraticCurveTo(elbow[0] - 46, elbow[1] + 26, sh[0] - 92, sh[1] + 34);
  c.quadraticCurveTo(sh[0] - 90, sh[1] - 18, sh[0] - 40, sh[1] - 22);
  c.closePath();
  ink(c, far ? '#c4bbd2' : lg(c, sh[0], sh[1] - 30, elbow[0], elbow[1] + 30, [[0, '#fffaf2'], [1, '#e3d8e4']]));
  if (!far) {
    // dark flight feathers trailing from the elbow
    for (let i = 0; i < 3; i++) {
      const bx = elbow[0] + 6 - i * 25, by = elbow[1] + 25 - i * 13;
      const fl = Math.sin(TAU * (t * 5 - i * .2)) * 5;
      c.beginPath(); c.moveTo(bx + 18, by - 6); c.quadraticCurveTo(bx - 20, by + 30, bx - 72 + i * 2, by + 24 + fl);
      c.quadraticCurveTo(bx - 40, by - 6, bx - 6, by - 18); c.closePath(); ink(c, i % 2 ? '#4a4264' : '#39324f', 4);
    }
    line(c, [[sh[0] - 55, sh[1] + 8], [sh[0] - 14, sh[1] + 30], [elbow[0] + 6, elbow[1] + 4]], '#cfc2d4', 5);
  }
  for (let i = -1; i <= 1; i++) line(c, [[hand[0] - 10, hand[1] + i * 10], [hand[0] + 13, hand[1] + i * 11 + 3]], INK, 3);
}

function body(c, t) {
  const p = pose(t), s = p.squash * .07;
  c.save(); c.translate(905, 500 + p.bob); c.scale(1 + s, 1 - s); c.translate(-905, -500 - p.bob);
  c.translate(0, p.bob);
  // tail feathers
  for (let i = 0; i < 3; i++) {
    const f = Math.sin(TAU * (t * 4 + i * .23)) * 7;
    c.beginPath(); c.moveTo(790, 430 + i * 22); c.quadraticCurveTo(730, 420 + i * 24, 672 + i * 14, 392 + i * 42 + f);
    c.quadraticCurveTo(718, 470 + i * 20, 800, 484 + i * 8); c.closePath(); ink(c, i === 1 ? '#e8dfe8' : '#fbf5ef', 4);
  }
  c.beginPath();
  c.moveTo(760, 452);
  c.bezierCurveTo(770, 370, 880, 340, 960, 362);
  c.bezierCurveTo(1030, 378, 1070, 420, 1052, 470);
  c.bezierCurveTo(1030, 545, 930, 566, 860, 548);
  c.bezierCurveTo(800, 534, 764, 500, 760, 452);
  c.closePath();
  ink(c, lg(c, 940, 350, 860, 565, [[0, '#fffdf6'], [.6, '#f4ecea'], [1, '#c3b4d0']]), 6);
  c.restore();
}

function neckAndScarf(c, t) {
  const p = pose(t);
  const [bx, by] = rot(-38, 22, p.ha);
  const P0 = [995, 420 + p.bob], P3 = [p.hx + bx, p.hy + by];
  const P1 = [1110 - p.gulp * 20, 385 + p.bob], P2 = [P3[0] - 112 + p.look * 26, P3[1] + 74];
  const bulgeAt = 1 - clamp((t - 2.52) / .52), bulgeK = pulse(t, 2.5, 2.6, 2.95, 3.08);
  // a union of circles, so the outline never knots up on tight bends
  const beads = [];
  for (let i = 0; i <= 80; i++) {
    const u = i / 80, q = bez(P0, P1, P2, P3, u);
    beads.push([q, lerp(56, 33, smooth(u * 1.4)) + bulgeK * 21 * Math.exp(-(((u - bulgeAt) / .13) ** 2)), u]);
  }
  for (const [q, w, u] of beads) if (u > .1) circle(c, ...q, w + 3, INK);
  for (const [q, w] of beads) circle(c, ...q, w - 3, '#fbf4ee');

  // scarf, knotted round the neck, streaming behind
  const u = .44, q = bez(P0, P1, P2, P3, u), n = bez(P0, P1, P2, P3, u + .02);
  const ang = Math.atan2(n[1] - q[1], n[0] - q[0]) + Math.PI / 2;
  const kx = q[0] - 34, ky = q[1] - 8;
  for (const [len, dy, ph, col] of [[190, 22, .35, '#b83246'], [245, -18, 0, '#e54b55']]) {
    const top = [], bot = [];
    for (let i = 0; i <= 24; i++) {
      const s = i / 24, x = kx - s * len;
      const y = ky + s * dy + Math.sin(TAU * (t * 3.5 + ph) - s * 7) * 24 * s;
      const w = 11 + s * 11;
      top.push([x, y - w]); bot.push([x, y + w]);
    }
    c.beginPath(); top.forEach((v, i) => i ? c.lineTo(...v) : c.moveTo(...v));
    c.lineTo(top[24][0] + 24, (top[24][1] + bot[24][1]) / 2);
    bot.reverse().forEach(v => c.lineTo(...v)); c.closePath(); ink(c, col, 5);
  }
  c.save(); c.translate(q[0], q[1]); c.rotate(ang);
  c.beginPath(); c.roundRect(-43, -17, 86, 34, 17); ink(c, '#e54b55', 5);
  line(c, [[-30, -5], [26, 4]], '#ff8a86', 6);
  c.restore();
  circle(c, kx + 4, ky + 2, 19, '#e54b55', 5);
}

function head(c, t) {
  const p = pose(t);
  c.save(); c.translate(p.hx, p.hy); c.rotate(p.ha);
  // crest
  for (let i = 0; i < 4; i++) {
    const f = Math.sin(TAU * (t * 4.5 + i * .19)) * 8;
    c.beginPath(); c.moveTo(-28 + i * 5, -38 + i * 4);
    c.quadraticCurveTo(-72, -62 + i * 10, -110 + i * 9, -58 + i * 21 + f);
    c.quadraticCurveTo(-70, -36 + i * 9, -34, -14 + i * 3); c.closePath(); ink(c, '#fff6dc', 4);
  }
  const up = -p.open * .36, down = p.open * .6;
  const full = pulse(t, T_CATCH - .02, T_CATCH + .09, 2.48, 2.66);
  const jig = Math.sin(t * 46) * 7 * pulse(t, 2.16, 2.22, 2.38, 2.5);
  const jiggle = Math.sin(TAU * BOB_HZ * t - 1.6) * 6;
  // inside of the mouth
  if (p.open > .02) {
    const a = rot(230, 14, up), b = rot(214, 6, down);
    c.beginPath(); c.moveTo(14, 6); c.lineTo(20 + a[0] * .96, 6 + a[1]); c.quadraticCurveTo(90, 12, 20 + b[0] * .96, 12 + b[1]); c.closePath(); ink(c, '#8e3456', 0);
    ellipse(c, 20 + b[0] * .42, 12 + b[1] * .42 - 8, 46, 11, down * .8, '#d9607a');
  }
  // fish going in
  if (t > T_CATCH - .2 && t < T_CATCH + .08) {
    c.save(); c.rotate(-p.ha); c.translate(-p.hx, -p.hy);
    const [fx, fy] = fishFlight(Math.min(t, T_CATCH));
    fish(c, fx, fy, 1.9, Math.sin(t * 40));
    c.restore();
  }
  // head
  circle(c, 0, 0, 52, '#fdf8f0', 6);
  // lower mandible + pouch
  c.save(); c.translate(20, 14); c.rotate(down);
  const sag = 46 + full * 62 + p.open * 30 + jiggle;
  c.beginPath(); c.moveTo(-10, -4); c.lineTo(216, 8);
  c.bezierCurveTo(176, 30 + full * 20, 140 + jig, sag + 16, 76 + jig * .5, sag);
  c.bezierCurveTo(30, sag - 4, -4, 44, -24, 20); c.closePath();
  ink(c, lg(c, 0, 0, 40, sag + 10, [[0, '#ffc247'], [1, '#ff8a4c']]), 5);
  c.beginPath(); c.moveTo(6, 16); c.quadraticCurveTo(70, sag * .72, 166, 26); c.strokeStyle = 'rgba(190,80,50,.35)'; c.lineWidth = 4; c.stroke();
  line(c, [[-2, 4], [200, 11]], '#f07c34', 8);
  c.restore();
  // upper mandible with hooked tip
  c.save(); c.translate(20, 2); c.rotate(up);
  c.beginPath(); c.moveTo(-2, -30); c.bezierCurveTo(60, -22, 150, -8, 224, -2);
  c.quadraticCurveTo(252, 4, 240, 38); c.quadraticCurveTo(234, 20, 218, 18); c.lineTo(0, 14); c.closePath();
  ink(c, lg(c, 0, -30, 0, 24, [[0, '#ffd45c'], [1, '#ff9c38']]), 5);
  c.beginPath(); c.moveTo(224, -1); c.quadraticCurveTo(250, 5, 240, 36); c.quadraticCurveTo(232, 16, 216, 16); c.closePath(); ink(c, '#e54b55', 3);
  line(c, [[14, -15], [120, -4], [206, 2]], '#fff0b0', 5);
  ellipse(c, 54, -8, 9, 3, .15, '#b8622c');
  c.restore();
  // face patch and eye
  ellipse(c, 14, -10, 29, 25, -.2, '#ffd98a', 0);
  const happy = pulse(t, 2.5, 2.54, 3.0, 3.04), wink = pulse(t, 3.4, 3.45, 3.62, 3.68);
  const blink = pulse(t, .5, .54, .56, .61);
  if (happy > .5 || wink > .5) {
    c.beginPath(); c.arc(13, -5, 15, Math.PI * 1.12, Math.PI * 1.88); c.lineWidth = 6.5; c.strokeStyle = INK; c.lineCap = 'round'; c.stroke();
  } else {
    const ry = 18 * (1 - blink * .92);
    ellipse(c, 13, -11, 16, ry, 0, '#fff', 4);
    if (blink < .6) {
      let lx = 4, ly = 1;
      if (t > T_LAUNCH && t < T_CATCH) {
        const [fx, fy] = fishFlight(t), [ex, ey] = rot(fx - p.hx, fy - p.hy, -p.ha), d = Math.hypot(ex - 13, ey + 11) || 1;
        lx = (ex - 13) / d * 6; ly = (ey + 11) / d * 6;
      }
      circle(c, 13 + lx, -11 + ly, 8.5, INK); circle(c, 16 + lx, -14 + ly, 3, '#fff');
    }
  }
  const brow = pulse(t, 1.1, 1.22, 1.75, 1.95);
  line(c, [[-6, -34 - brow * 12], [12, -39 - brow * 15], [31, -32 - brow * 10]], INK, 5);
  ellipse(c, -8, 16, 13, 8, 0, 'rgba(255,120,130,.45)');
  // cycling cap
  c.save(); c.translate(-8, -42); c.rotate(-.2);
  c.translate(0, -pulse(t, T_CATCH, 2.22, 2.24, 2.42) * 34);       // cap hops on impact
  c.beginPath(); c.moveTo(-42, 8); c.bezierCurveTo(-40, -40, 34, -46, 44, 2); c.quadraticCurveTo(4, -6, -42, 8); c.closePath(); ink(c, '#2f6fb3', 5);
  c.beginPath(); c.moveTo(38, -4); c.quadraticCurveTo(70, -6, 82, 10); c.quadraticCurveTo(60, 10, 40, 6); c.closePath(); ink(c, '#f4f0e6', 4);
  line(c, [[-22, -18], [4, -28], [28, -18]], '#f4f0e6', 7);
  circle(c, 2, -33, 6, '#e54b55', 3);
  c.restore();
  c.restore();
}

// ---------- effects ----------
function effects(c, t) {
  // speed lines
  for (let i = 0; i < 12; i++) {
    const x = wrap(rnd(i) * 2600 - t * 2600 * (i % 2 ? 2 : 1), 2600) - 300;
    const y = 180 + rnd(i + 31) * 600;
    if (x > 380 && x < 1480) continue;
    line(c, [[x, y], [x + 90 + rnd(i + 2) * 120, y]], 'rgba(255,255,255,.35)', 4);
  }
  // dust puffs behind the rear wheel
  for (let i = 0; i < 9; i++) {
    const u = wrap(t * 2.25 + i / 9, 1);
    c.globalAlpha = (1 - u) * .55;
    circle(c, REAR[0] - 60 - u * 300, GROUND - 8 - u * 46 - rnd(i) * 14, 7 + u * 24, '#f4cfae');
    c.globalAlpha = 1;
  }
  // splash droplets as the fish escapes
  const s = (t - T_LAUNCH) / .5;
  if (s > 0 && s < 1) for (let i = 0; i < 12; i++) {
    const a = -Math.PI * (.12 + .76 * rnd(i)), v = 90 + rnd(i + 5) * 150;
    circle(c, 1310 + Math.cos(a) * v * s, 550 + Math.sin(a) * v * s + 170 * s * s, 9 * (1 - s), '#bfe9ff', 2);
  }
  // chomp burst
  const k = (t - T_CATCH - .08) / .28;
  if (k > 0 && k < 1) {
    const [mx, my] = mouth(T_CATCH);
    for (let i = 0; i < 9; i++) {
      const a = i / 9 * TAU + .2, r0 = 105 + k * 85, r1 = r0 + 48 * (1 - k);
      line(c, [[mx + Math.cos(a) * r0, my + Math.sin(a) * r0], [mx + Math.cos(a) * r1, my + Math.sin(a) * r1]], '#fff7d6', 9 * (1 - k) + 2, 3);
    }
  }
  // contented hearts
  for (let i = 0; i < 3; i++) {
    const u = (t - 2.72 - i * .14) / .7;
    if (u <= 0 || u >= 1) continue;
    c.save(); c.translate(1060 - i * 52 - u * 90 + Math.sin(u * 8 + i) * 14, 145 - u * 100 - i * 6);
    const sc = Math.min(1, u * 5) * (1 - i * .18); c.scale(sc, sc); c.globalAlpha = 1 - u * u;
    c.beginPath(); c.moveTo(0, 20); c.bezierCurveTo(-42, -6, -20, -38, 0, -14); c.bezierCurveTo(20, -38, 42, -6, 0, 20); ink(c, '#ff6b81', 5);
    c.restore(); c.globalAlpha = 1;
  }
}

function drawScene(c, t) {
  t = wrap(t, DUR);
  c.save();
  // gentle push-in on the catch
  const z = 1 + .065 * pulse(t, 1.2, 2.15, 2.9, 3.9);
  c.translate(1080, 520); c.scale(z, z); c.translate(-1080, -520);
  sky(c, t); seaAndFar(c, t); midground(c, t); road(c, t);

  // contact shadow
  ellipse(c, 960, GROUND + 8, 430, 22, 0, 'rgba(35,20,60,.35)');
  effects(c, t);

  legs(c, t, true); crank(c, t, true);
  wheel(c, REAR, t); wheel(c, FRONT, t);
  wing(c, t, true);
  fender(c, REAR, Math.PI * .98, Math.PI * 1.82); fender(c, FRONT, Math.PI * 1.22, Math.PI * 1.86);
  frame(c, t);
  crank(c, t, false); legs(c, t, false);
  body(c, t);
  handlebars(c);
  basket(c, t);
  neckAndScarf(c, t);
  wing(c, t, false);
  bell(c, t);
  head(c, t);
  if (t >= T_LAUNCH && t <= T_CATCH - .2) {
    const [x, y] = fishFlight(t), [nx, ny] = fishFlight(t + .02);
    fish(c, x, y, Math.atan2(ny - y, nx - x) + Math.sin(t * 34) * .25, Math.sin(t * 40));
  }
  foreground(c, t);
  c.restore();
  // vignette
  const v = c.createRadialGradient(W / 2, H / 2, 560, W / 2, H / 2, 1180);
  v.addColorStop(0, 'rgba(30,10,60,0)'); v.addColorStop(1, 'rgba(30,10,60,.38)');
  c.fillStyle = v; c.fillRect(0, 0, W, H);
}
