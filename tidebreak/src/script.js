// Choreography: who is where, doing what, and every hit. Times in seconds (120 BPM grid).
import { V, lerp, clamp, EASE, wob, smooth, THREE, RAD } from './core.js';
import { rootAt, poseAt, solve, mid } from './rig.js';
import { POSES, mixPose } from './poses.js';
import { HERO, FOE } from './fighters.js';
export const DUR = 58;
// mid-air exchange points and headings
const AIR = [[9.5, 3, 4.5, 1, 60], [10, -3, 8, -1, -40], [10.5, 2.5, 12, 2, 130], [11, 0, 16, 0, 0]];
const side = (a, s, d) => { const r = a[4] * RAD; return [a[1] + Math.sin(r) * d * s, a[2], a[3] + Math.cos(r) * d * s]; };
const hr = [[0, 0, 0, -9, 0], [5, 0, 0, -9, 0], [5.94, 0, 0, -1.25, 0, 0, 0, 'in'], [6, 0, 0, -1, 0, 0, 0, 'lin'], [6.5, 0, 0, -1.06, 0], [6.68, 0, 0, -.62, 0, 0, 0, 'out'], [7.42, 0, 0, -.62, 0], [7.5, 0, 0, -.42, 0, 0, 0, 'out'], [7.7, 0, 0, -.5, 0], [7.95, 0, 0, -.86, 0, 0, 0, 'out'], [8.02, 0, 0, -.66, 0], [8.5, 0, 0, -.66, 0], [8.56, 0, .05, -.8, 0], [8.9, 0, 1.5, -2.6, 0, -170, 0, 'lin'], [9.18, 0, 0, -4, 0, -360, 0, 'in'], [9.181, 0, 0, -4, 0, 0, 0, 'cut'], [9.34, 0, 0, -4.4, 0, 0, 0, 'out']];
const fr = [[0, 0, 0, 9, 180], [5, 0, 0, 9, 180], [5.94, 0, 0, 1.4, 180, 0, 0, 'in'], [6, 0, 0, 1.1, 180, 0, 0, 'lin'], [6.5, 0, 0, 1.18, 180], [6.68, 0, 0, .56, 180, 0, 0, 'out'], [7.02, 0, 0, .66, 180], [7.27, 0, 0, .5, 180], [7.48, 0, 0, .5, 180], [7.6, 0, .1, .74, 180, 0, 0, 'out'], [7.76, 0, 0, .46, 180], [8.02, 0, 0, .5, 180], [8.5, 0, 0, .34, 180, 0, 0, 'out'], [9.2, 0, 0, .6, 180]];
for (const a of AIR) {
  const h = side(a, -1, 1.02), f = side(a, 1, a[0] === 11 ? .86 : 1.08), dn = a[0] === 11 ? -.34 : 0;
  hr.push([a[0], ...h, a[4], 0, 0, 'snap'], [a[0] + .22, ...side(a, -1, 1.12), a[4], 0, 0, 'out']); fr.push([a[0], f[0], f[1] - .15 + dn, f[2], a[4] + 180, 0, 0, 'snap'], [a[0] + .22, ...side(a, 1, a[0] === 11 ? .86 : 1.2).map((v, i) => i === 1 ? v - .15 + dn : v), a[4] + 180, 0, 0, 'out']);
}
hr.push([12.48, 0, 16, -1.02, 0], [12.62, 0, 15.95, -1.2, 0, -12, 0, 'out'], [12.98, 0, 15.9, -1.05, 0, -20], [13.02, 0, 15.6, -1.1, 20, -30], [13.46, -3, .2, 0, 90, -50, 0, 'lin'], [13.62, -4.6, .9, 0, 90, -120, 20, 'lin'], [13.85, -7.4, .15, 0, 90, -250, 30, 'lin'], [14.02, -9.6, .8, 0, 90, -330, 10, 'lin'], [14.2, -11.8, .2, 0, 90, -420, -10, 'lin'], [14.5, -15, .55, 0, 90, -400, 0, 'lin'], [14.95, -18.8, 0, 0, 90, -365, 0, 'out'], [15, -18.9, 0, 0, 90, -360, 0], [15.001, -18.9, 0, 0, 90, 0, 0, 'cut'], [15.5, -19.6, 0, 0, 90, 0, 0, 'out'], [17.05, -19.6, 0, 0, 90]);
fr.push([12.4, 0, 15.51, .86, 180], [12.5, 0, 15.5, .2, 180, 0, 0, 'snap'], [12.85, 0, 16.1, .1, 180], [13.02, 0, 15.9, -.2, 180, 10, 0, 'snap'], [13.6, 0, 15.6, 0, 200, 0, 0, 'out'], [14.2, 0, 15.6, 0, 240], [15.4, -10, 5.6, 0, 270, 8, 0, 'io'], [17, -10, 5.7, 0, 270, 8], [20.5, -4, 8, 1, 270, 8]);
// Iren's run across the lake
const run = new THREE.CatmullRomCurve3([V(-19.6, 0, 0), V(-20.5, 0, 6), V(-17, 0, 13), V(-9, 0, 17), V(0, 0, 15.5), V(5.5, 0, 10), V(4.6, 0, 5)], false, 'centripetal');
run.arcLengthDivisions = 400; export const RUN = [17.05, 20.42];
const runU = t => { const u = clamp((t - RUN[0]) / (RUN[1] - RUN[0])); return u * .9 + .1 * u * u - .06 * Math.sin(u * 3.1416) ** 2; };
const FHIT = V(-4, 8, 1), HPRE = V(4.6, 0, 5), dirL = FHIT.clone().sub(HPRE).setY(0).normalize(), yawL = Math.atan2(dirL.x, dirL.z) / RAD, HH = FHIT.clone().addScaledVector(dirL, -.62);
hr.push([20.42, 4.6, 0, 5, yawL, 0, 0, 'cut'], [20.56, 4.5, 0, 4.9, yawL], [20.98, HH.x, HH.y - .5, HH.z, yawL, 12, 0, 'out'], [21.05, HH.x, HH.y, HH.z, yawL, -6, 0, 'lin'], [21.3, HH.x, HH.y + .9, HH.z, yawL, -12, 0, 'out'], [22.1, 0, 0, -6, 0, 0, 0, 'in'], [35.2, 0, 0, -6, 0], [37, 0, 0, -7, 0, 0, 0, 'io'], [39.3, 0, 0, -7.1, 0], [39.5, 0, 0, -6.9, 0, 0, 0, 'snap'], [48.8, 0, 0, -6.9, 0], [48.801, 0, 0, .9, 0, 0, 0, 'cut'], [51.0, 0, 0, 3.84, 0, 0, 0, 'lin'], [53.1, 0, 0, 3.84, 0], [53.101, .58, 0, 4.4, -90, 0, 0, 'cut'], [58, .58, 0, 4.4, -90]);
export const FP = V(0, 27, 15);
fr.push([20.9, -4, 8, 1, yawL + 180, 0, 0, 'io'], [21, -4, 8, 1, yawL + 180], [21.08, -4, 8.3, 1, yawL + 180, -14, 0, 'lin'], [22.2, 0, 28.5, 15, 200, -30, 0, 'out'], [22.5, 0, 27, 15, 180, 0, 0, 'snap'], [27.4, 0, 27, 15, 180, 4], [28.2, 0, 27, 15, 180, 34, 0, 'io'], [39.5, 0, 27, 15, 180, 34], [41.1, 0, 27.6, 15.6, 180, 20], [42.2, 0, 30, 18, 180, -40, 0, 'out'], [45.2, 0, 34, 12, 180, -60], [46.5, 0, 0, 5, 180, -90, 0, 'in'], [46.9, 0, 0, 5, 180, 0, 0, 'cut'], [53.1, 0, 0, 5, 180], [53.101, -.58, 0, 4.4, 90, 0, 0, 'cut'], [58, -.58, 0, 4.4, 90]);
const seq = s => s.trim().split(/\s*;\s*/).map(x => { const [t, n, e] = x.split(/\s+/); return [+t, n, e]; });
const runCycle = Array.from({ length: 24 }, (_, i) => `${(RUN[0] + .12 + i * .137).toFixed(3)} ${i % 2 ? 'dash2' : 'dash'}`).join(';');
const hp = seq(`0 calm;4.25 calm;4.62 crouch;4.95 crouch;5.08 dash snap;5.25 dash2;5.42 dash;5.58 dash2;5.76 cockR;5.92 cockR;6 crossR in;6.5 crossR;6.62 guard out;6.7 guard;6.77 jabL snap;6.87 jabL;6.94 cockR;7.02 crossR snap;7.12 crossR;7.24 duck out;7.42 duck;7.5 gutR snap;7.66 gutR;7.76 blockX out;7.92 blockX;8.02 kickR snap;8.2 kickR;8.4 guard out;8.48 guard;8.54 hitHead snap;8.68 hitHead;8.82 tuck;9.04 tuck;9.18 land out;9.34 land;9.4 cockR;9.44 cockR;9.5 airCross snap;9.72 airCross;9.9 tuck;9.95 tuck;10 kickL snap;10.22 kickL;10.4 cockR;10.44 cockR;10.5 airJab snap;10.72 airJab;10.9 cockR;10.94 cockR;11 airCross snap;12.46 airCross;12.53 hitHead snap;12.97 hitHead;13.04 flung snap;13.5 flung;13.62 arch;13.85 tuck;14.02 arch;14.2 flung;14.5 arch;14.9 tuck;15.1 land out;15.9 land;16.3 kneel;16.7 crouch;17 crouch;${runCycle};20.4 dash;20.48 crouch out;20.56 crouch;20.7 cockR out;20.93 cockR;21 upperR snap;21.35 upperR;21.7 hover;21.98 tuck;22.12 land snap;22.7 land;23.3 calm;23.6 calm;24.2 power;25.8 power;26 roar snap;26.9 roar;27.3 ringSet;29.1 ringSet;29.5 ringCock;30.93 ringCock;31 ringPunch snap;32.6 ringPunch;33.4 strain;36 strain;36.9 oneKnee;39.3 oneKnee;39.5 surge snap;43.4 surge;44.6 surge;46.6 calm;48.8 calm;48.801 walk1 cut;49.4 walk2;49.95 walk1;50.5 walk2;51 calm;51.3 calm;51.9 offer;58 offer`);
const fp = seq(`0 calm;4.5 calm;4.8 crouch;4.95 crouch;5.08 dash snap;5.3 dash2;5.5 dash;5.72 cockR;5.92 cockR;6 crossR in;6.5 crossR;6.62 guard out;6.72 guard;6.77 blockL snap;6.92 blockL;7.02 leanBack snap;7.14 leanBack;7.27 hookR snap;7.42 hookR;7.5 hitGut snap;7.64 hitGut;7.76 kneeR snap;7.88 kneeR;8.02 blockL snap;8.22 blockL;8.38 cockR;8.42 cockR;8.5 hookR snap;8.72 hookR;8.95 guard out;9.3 guard;9.4 cockR;9.44 cockR;9.5 airCross snap;9.72 airCross;9.9 blockX;9.95 blockX;10.22 blockX;10.4 cockR;10.44 cockR;10.5 airCross snap;10.72 airCross;10.92 hover;11 caught snap;12.41 caught;12.5 headbutt snap;12.62 headbutt;12.85 hammerUp;12.95 hammerUp;13.03 hammerDn snap;13.5 hammerDn;14.1 hover;15.3 hover;15.6 command;16.9 command;17.04 commandDn snap;20.4 commandDn;20.8 hover;20.98 hover;21.03 arch snap;22.1 arch;22.35 tuck;22.5 roarAir snap;23.4 roarAir;24 hover;24.6 hover;25 tuck;25.2 roarAir snap;27 roarAir;27.5 bowOpen;28 bowOpen;30.2 bowDraw;30.95 bowDraw;31 bowLoose snap;40.8 bowLoose;41.15 blockX;41.5 arch;46.5 arch;46.9 kneel cut;51.8 kneel;52.6 kneelUp;58 kneelUp`);
const HIDE = [[9.37, 9.46], [9.73, 9.94], [10.23, 10.44], [10.73, 10.94]];
export const visible = (w, t) => !HIDE.some(h => t > h[0] && t < h[1]) && !(w === 'F' && t > 41.75 && t < 46.9);
const shakeBy = (pose, k, t, s) => { const o = { ...pose }; for (const [i, n] of ['LH', 'RH', 'hip', 'chestR', 'headR'].entries()) { const g = n.endsWith('R') && i > 2 ? 70 : 1; o[n] = o[n].map((v, q) => v + wob(t, s + i * 9 + q, 26) * k * g); } return o; };
export function joints(w, t) {
  const H = w === 'H', def = H ? HERO : FOE; let root = rootAt(H ? hr : fr, t), pose = poseAt(H ? hp : fp, t);
  if (H) {
    if (t > RUN[0] && t < RUN[1]) { const u = runU(t), p = run.getPointAt(u), d = run.getTangentAt(u), d2 = run.getTangentAt(Math.min(1, u + .03)); root = { p: p.setY(.02 + .1 * Math.abs(Math.sin((t - RUN[0] - .12) / .137 * Math.PI))), yaw: Math.atan2(d.x, d.z) / RAD, pitch: 0, roll: clamp((d.x * d2.z - d.z * d2.x) * 90, -24, 24) }; }
    const k = smooth(27.25, 27.5, t) * (1 - smooth(29.05, 29.3, t)); // hands trace the ring
    if (k > 0) { const a = lerp(-90, 270, EASE.io(clamp((t - 27.5) / 1.5))) * RAD; const c = (q) => [Math.cos(q) * .44, 1.42 + Math.sin(q) * .44, .52]; pose = mixPose(pose, { ...pose, RH: c(a), LH: [.34, 1.02, .2] }, k); }
    const s = .012 * smooth(31, 31.2, t) * (1 - smooth(42.5, 43.2, t)) * (1 + 1.6 * smooth(35, 37, t)) + .008 * win2(t, 11, 12.45) + .01 * win2(t, 24.6, 26.8);
    if (s > .0005) pose = shakeBy(pose, s, t, 3);
  } else {
    if (t > 15 && t < 20.9 || t > 22.5 && t < 41) root.p.y += Math.sin(t * 2.1) * .07;
    const s = .014 * win2(t, 31, 41.5) + .007 * win2(t, 11, 12.3) + .016 * win2(t, 24.6, 26.8); if (s > .0005) pose = shakeBy(pose, s, t, 40);
  }
  return solve(def, root, pose);
}
function win2(t, a, b) { return smooth(a, a + .1, t) * (1 - smooth(b - .1, b, t)); }
export const key = (ks, t, e = 'io') => { let i = 0; while (i < ks.length - 1 && ks[i + 1][0] <= t) i++; const a = ks[i], b = ks[Math.min(i + 1, ks.length - 1)]; return a === b ? a[1] : lerp(a[1], b[1], EASE[b[2] || e](clamp((t - a[0]) / (b[0] - a[0])))); };
export const powerH = t => key([[0, .0], [2.5, .0], [2.62, .5], [4.6, .25], [5.05, .8], [6.4, .5], [8.5, .5], [9.4, .8], [12.4, .6], [13, .1], [16.6, .1], [17.05, .9], [21, 1], [22.2, .5], [23.2, .2], [25.6, .7], [26, 1.5], [27, 1.0], [30.8, 1.1], [31, 1.5], [36, 1.0], [37.4, .55], [37.95, .6], [38.05, 1.2], [39.3, 1.5], [39.5, 2.2], [42, 2.0], [44, .7], [48, .25], [58, .2]], t);
export const powerF = t => key([[0, .05], [3.6, .05], [3.75, .8], [4.6, .4], [5.05, .8], [9, .5], [12.5, .8], [14, .35], [15.6, .6], [17, .95], [20.8, .6], [21, .2], [22.4, .2], [22.5, 1], [24.6, .6], [25.2, 1.5], [27, 1], [31, 1.5], [40.5, 1.5], [41.4, .6], [46, .0], [58, .0]], t);
export const exprH = t => { let e = 3; for (const [a, b] of [[2.55, 1], [6.5, 1], [7.45, 2], [7.7, 1], [7.97, 2], [8.25, 1], [8.52, 4], [9.2, 1], [9.98, 2], [10.3, 1], [12.5, 4], [16.2, 1], [20.9, 2], [21.5, 1], [22.9, 3], [24.1, 1], [25.95, 2], [27, 1], [30.95, 2], [32.5, 1], [33.1, 2], [35.8, 4], [37.4, 3], [37.82, 1], [39.35, 2], [43.5, 1], [47, 0], [48.5, 0]]) if (t >= a) e = b; return e; };
// Beam duel: axis from ring to bow, and where along it the two fronts meet
export const BEAM = [31, 43.6];
export const beamEnds = (jh, jf) => { const a = jh.RA.C.clone(), b = jf.LA.C.clone(); const d = b.clone().sub(a).normalize(); return { a: a.addScaledVector(d, .25), b, d, L: b.distanceTo(a) }; };
export const clashU = t => key([[31, 0], [31.42, .5, 'lin'], [32.2, .47], [33, .53], [34, .45], [34.8, .49], [35.5, .40], [36.9, .15], [38.9, .13], [39.45, .12], [39.7, .24, 'out'], [40.3, .42], [41.25, .985, 'in'], [60, 1]], t) + (t > 31.5 && t < 41 ? wob(t, 77, 9) * .006 : 0);
export const SKYB = V(0, 33, 19);
// Hit list
const at = (w, f) => t => f(joints(w, t)), mix = (a, b, u) => a.clone().lerp(b, u);
const E = [];
const ev = (t, type, pos, s = 1, c = 'W', o = {}) => E.push({ t, type, pos: typeof pos === 'function' ? pos(t) : V(...pos), s, c, ...o });
ev(1.0, 'ripple', [.5, 0, -11.4], .35); ev(5.02, 'launch', [0, 0, -9], 1.1, 'J', { dir: V(0, .55, -1) }); ev(5.02, 'launch', [0, 0, 9], 1.3, 'E', { dir: V(0, .55, 1) });
ev(6, 'shock', at('H', j => j.RA.C.clone().add(V(0, 0, .08))), 1.5, 'M', { ink: 1 });
ev(6.77, 'hit', at('H', j => j.LA.C), .7, 'J'); ev(7.27, 'whiff', at('F', j => j.RA.C), .6, 'E'); ev(7.5, 'hit', at('H', j => j.RA.C), 1.5, 'J'); ev(7.76, 'hit', at('F', j => j.RL.B), .9, 'E'); ev(8.02, 'hit', at('H', j => j.RL.C), 1.25, 'J'); ev(8.52, 'hit', at('H', j => j.head), 1.4, 'E'); ev(9.18, 'splash', [0, 0, -4], .5);
for (const [i, a] of AIR.entries()) ev(a[0], i === 3 ? 'shock' : 'shock', [a[1], a[2] + 1.42, a[3]], i === 3 ? 1.7 : 1.35, 'M', { air: 1 });
ev(12.5, 'hit', at('H', j => j.head), 1.3, 'E'); ev(13.03, 'shock', at('H', j => j.chest), 1.5, 'E', { air: 1 });
ev(13.46, 'splash', [-3, 0, 0], 2.3); ev(13.85, 'splash', [-7.4, 0, 0], 1.3); ev(14.2, 'splash', [-11.8, 0, 0], 1.1); ev(14.5, 'crash', [-15, 1.4, 0], 1.6, 'W', { rocks: 44 }); ev(14.96, 'splash', [-18.8, 0, 0], .9);
for (let i = 0; i < 9; i++) ev(14.95 + i * .11, 'splash', [-17 - (i * 2.7) % 7, 0, ((i * 3.7) % 7) - 3.5], .35);
// ember spears: [launch, land, slot]
export const SPEARS = Array.from({ length: 12 }, (_, i) => { const t0 = 17.06 + i * .262, t1 = t0 + .42; const p = joints('H', Math.max(17.05, t1 - .2)).root.clone(); p.x += ((i * 7) % 5 - 2) * .32; p.z += ((i * 5) % 5 - 2) * .32; p.y = 0; return { i, t0, t1, p }; });
for (const s of SPEARS) ev(s.t1, 'blast', [s.p.x, .2, s.p.z], .95, 'E');
ev(20.56, 'launch', [4.5, 0, 4.9], 1.3, 'J', { dir: V(0, 1.2, 0) }); ev(21, 'shock', at('F', j => j.head.clone().addScaledVector(j.up, -.1)), 1.9, 'J', { air: 1, ink: 1 });
ev(22.1, 'splash', [0, 0, -6], .8); ev(22.5, 'shock', [0, 28.2, 15], 2.2, 'E', { air: 1 }); ev(25.2, 'shock', [0, 28.2, 15], 2.4, 'E', { air: 1 }); ev(26, 'shock', [0, 1, -6], 2.1, 'J'); ev(26.0, 'launch', [0, 0, -7.2], 1.1, 'J', { dir: V(0, .6, -1) });
ev(31, 'hit', at('H', j => j.RA.C), 1.1, 'J'); ev(31, 'launch', [0, 0, -6.8], .9, 'J', { dir: V(-.3, .25, -.2) }); ev(31, 'hit', at('F', j => j.LA.C), 2.2, 'E');
ev(31.43, 'shock', t => { const b = beamEnds(joints('H', t), joints('F', t)); return mix(b.a, b.b, .5); }, 4, 'M', { air: 1, ink: 2 });
ev(38.0, 'ring', at('H', j => j.RA.C), 1.5, 'J'); ev(38.5, 'ring', at('H', j => j.RA.C), 2.4, 'J'); ev(39.5, 'shock', at('H', j => j.RA.C), 1.4, 'J'); ev(39.5, 'launch', [0, 0, -7.2], 1.3, 'J', { dir: V(0, .3, 0) });
ev(41.28, 'shock', at('F', j => j.chest), 4, 'J', { air: 1 }); ev(42.3, 'nova', [SKYB.x, SKYB.y, SKYB.z], 1); ev(46.5, 'splash', [0, 0, 5], 2.0);
E.sort((a, b) => a.t - b.t);
export const EVENTS = E;
// Smear trails: who, limb, start, end
export const SWIPES = [['H', 'RA', 5.95, 6.1], ['F', 'RA', 5.95, 6.1], ['H', 'LA', 6.72, 6.84], ['H', 'RA', 6.96, 7.12], ['F', 'RA', 7.18, 7.38], ['H', 'RA', 7.44, 7.58], ['F', 'RL', 7.68, 7.82], ['H', 'RL', 7.94, 8.14], ['F', 'RA', 8.43, 8.62], ['H', 'RA', 9.45, 9.6], ['H', 'LL', 9.95, 10.12], ['F', 'RA', 10.45, 10.6], ['H', 'RA', 10.95, 11.1], ['F', 'LA', 12.95, 13.15], ['F', 'RA', 12.95, 13.15], ['H', 'RA', 20.94, 21.2], ['F', 'RA', 16.95, 17.15], ['H', 'RA', 30.95, 31.1], ['H', 'RA', 39.35, 39.6]];
