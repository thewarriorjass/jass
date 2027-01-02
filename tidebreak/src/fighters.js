// Procedural bodies: swept tubes for limbs, follow-the-leader chains for cloth and hair.
import { THREE, V, col, clamp, lerp, hash, wob, smooth } from './core.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { toon, JADE, EMBER } from './shaders.js';
const TAU = Math.PI * 2;
class Dyn { // growable per-frame mesh
  constructor(mat, nv = 9000, ni = 42000) {
    this.p = new Float32Array(nv * 3); this.n = new Float32Array(nv * 3); this.c = new Float32Array(nv * 4); this.t = new Float32Array(nv * 4); this.i = new Uint16Array(ni);
    const g = this.g = new THREE.BufferGeometry(), at = (n, a, s) => { const b = new THREE.BufferAttribute(a, s); b.setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, b); };
    at('position', this.p, 3); at('normal', this.n, 3); at('acol', this.c, 4); at('uvt', this.t, 4); g.setIndex(new THREE.BufferAttribute(this.i, 1));
    this.mesh = new THREE.Mesh(g, mat); this.mesh.frustumCulled = false; this.v = this.k = 0;
  }
  begin() { this.v = this.k = 0; this.n.fill(0); }
  vert(x, y, z, c, e, u, v, ty, w) {
    const i = this.v++; this.p.set([x, y, z], i * 3); this.c.set([c.x, c.y, c.z, e], i * 4); this.t.set([u, v, ty, w], i * 4); return i;
  }
  grid(s, nu, nv) { for (let j = 0; j < nv - 1; j++) for (let i = 0; i < nu - 1; i++) { const a = s + j * nu + i, b = a + 1, c = a + nu, d = c + 1; this.i.set([a, c, b, b, c, d], this.k); this.k += 6; } }
  smoothN(s, nu, nv, closed) {
    const p = this.p, n = this.n, at = (i, j) => (s + j * nu + i) * 3;
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) {
      const l = at(closed ? (i - 1 + nu - 1) % (nu - 1) : Math.max(i - 1, 0), j), r = at(closed ? (i + 1) % (nu - 1) : Math.min(i + 1, nu - 1), j), d = at(i, Math.max(j - 1, 0)), u = at(i, Math.min(j + 1, nv - 1)), k = at(i, j);
      const ax = p[r] - p[l], ay = p[r + 1] - p[l + 1], az = p[r + 2] - p[l + 2], bx = p[u] - p[d], by = p[u + 1] - p[d + 1], bz = p[u + 2] - p[d + 2];
      let x = ay * bz - az * by, y = az * bx - ax * bz, z = ax * by - ay * bx; const L = Math.hypot(x, y, z) || 1; n[k] = x / L; n[k + 1] = y / L; n[k + 2] = z / L;
    }
  }
  // rings: {c,x,z,rx,rz,col,e,v,ty,w}
  tube(rings, seg = 18) {
    const s = this.v, nu = seg + 1;
    for (const r of rings) for (let i = 0; i < nu; i++) {
      const a = i / seg * TAU, cs = Math.cos(a) * r.rx, sn = Math.sin(a) * r.rz;
      this.vert(r.c.x + r.x.x * cs + r.z.x * sn, r.c.y + r.x.y * cs + r.z.y * sn, r.c.z + r.x.z * cs + r.z.z * sn, r.col, r.e || 0, i / seg, r.v || 0, r.ty || 0, r.w || 0);
    }
    this.smoothN(s, nu, rings.length, true); this.grid(s, nu, rings.length);
  }
  sheet(rows, color, ty, w = 0) { // rows[j][i] = Vector3
    const s = this.v, nu = rows[0].length, nv = rows.length;
    rows.forEach((r, j) => r.forEach((p, i) => this.vert(p.x, p.y, p.z, color, 0, i / (nu - 1), j / (nv - 1), ty, w)));
    this.smoothN(s, nu, nv, false); this.grid(s, nu, nv);
  }
  end() { const g = this.g; for (const k in g.attributes) { g.attributes[k].needsUpdate = true; } g.index.needsUpdate = true; g.setDrawRange(0, this.k); }
}
// Limb rings along A-B-C with a rounded joint. prof: [s, rx, rz, colour, type]
function limb(L, prof, S, K = .2) {
  const ab = L.B.clone().sub(L.A), bc = L.C.clone().sub(L.B), P = s => s < 1 ? L.A.clone().addScaledVector(ab, s) : L.B.clone().addScaledVector(bc, s - 1);
  const p0 = P(1 - K), p1 = P(1 + K), out = [];
  for (const [s, rx, rz, c, ty = 0, e = 0] of prof) {
    let p, t;
    if (s > 1 - K && s < 1 + K) {
      const u = (s - 1 + K) / (2 * K), q = L.B; p = p0.clone().multiplyScalar((1 - u) ** 2).addScaledVector(q, 2 * u * (1 - u)).addScaledVector(p1, u * u);
      t = q.clone().sub(p0).multiplyScalar(1 - u).addScaledVector(p1.clone().sub(q), u).normalize();
    } else { p = P(s); t = (s < 1 ? ab : bc).clone().normalize(); }
    out.push({ c: p, x: L.n, z: t.clone().cross(L.n).normalize(), rx: rx * S, rz: rz * S, col: c, ty, e, v: s - (ty === 1 ? .8 : 0) });
  }
  return out;
}
const qx = q => V(1, 0, 0).applyQuaternion(q), qz = q => V(0, 0, 1).applyQuaternion(q), qy = q => V(0, 1, 0).applyQuaternion(q);
// Follow-the-leader chain: each node trails where the anchor was a moment ago.
function chain(hist, anchor, rest, n, len, o = {}) {
  const p = [anchor(hist[0])], seg = len / n, t = hist.t;
  for (let k = 1; k <= n; k++) {
    const h = hist[Math.min(k, hist.length - 1)], w = anchor(h).addScaledVector(rest(h), k * seg * (o.stiff ?? 1));
    const g = (o.wind ?? .12) * k / n * len; w.x += wob(t - k * .09, o.s | 0, 1.3) * g; w.z += wob(t - k * .09, (o.s | 0) + 50, 1.1) * g; w.y += wob(t - k * .07, (o.s | 0) + 90, 1.7) * g * .7 + (o.lift || 0) * k * seg;
    const d = w.sub(p[k - 1]); if (d.lengthSq() < 1e-8) d.set(0, -1, 0); d.setLength(seg);
    const q = p[k - 1].clone().add(d); if (q.y < .03) q.y = .03; p.push(q);
  }
  return p;
}
const tubeAlong = (pts, rad, color, ty = 0, ref = V(1, 0, 0), vscale = 1, flat = 1) => pts.map((c, i) => {
  const t = (pts[i + 1] || c).clone().sub(pts[i - 1] || c).normalize(), x = ref.clone().addScaledVector(t, -ref.dot(t)).normalize();
  const r = rad(i / (pts.length - 1), i); return { c, x, z: t.clone().cross(x), rx: r, rz: r * flat, col: typeof color === 'function' ? color(i / (pts.length - 1)) : color, ty, v: i / (pts.length - 1) * vscale };
});
// ---- rigid parts ---------------------------------------------------------
function paint(g, color, ty = 0, e = 0) {
  g = g.index ? g.toNonIndexed() : g; const n = g.attributes.position.count, c = new Float32Array(n * 4), t = new Float32Array(n * 4), uv = g.attributes.uv;
  for (let i = 0; i < n; i++) { c.set([color.x, color.y, color.z, e], i * 4); t.set([uv ? uv.getX(i) : 0, uv ? uv.getY(i) : 0, ty, 0], i * 4); }
  for (const k of Object.keys(g.attributes)) if (!['position', 'normal'].includes(k)) g.deleteAttribute(k);
  g.setAttribute('acol', new THREE.BufferAttribute(c, 4)); g.setAttribute('uvt', new THREE.BufferAttribute(t, 4)); return g;
}
const ball = (rx, ry, rz, x, y, z, c, ty = 0, seg = 20, warp) => {
  const g = new THREE.SphereGeometry(1, seg, Math.round(seg * .7)), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const v = V(p.getX(i), p.getY(i), p.getZ(i)); v.set(v.x * rx, v.y * ry, v.z * rz); if (warp) warp(v); p.setXYZ(i, v.x + x, v.y + y, v.z + z); }
  g.computeVertexNormals();
  if (!warp) { const n = g.attributes.normal; for (let i = 0; i < n.count; i++) { const q = V((p.getX(i) - x) / rx ** 2, (p.getY(i) - y) / ry ** 2, (p.getZ(i) - z) / rz ** 2).normalize(); n.setXYZ(i, q.x, q.y, q.z); } }
  return paint(g, c, ty);
};
const capsule = (a, b, r0, r1, c, ty = 0) => {
  const d = b.clone().sub(a), L = d.length(), pts = []; for (let i = 0; i <= 5; i++) { const q = -Math.PI / 2 + i / 5 * Math.PI / 2; pts.push(new THREE.Vector2(Math.cos(q) * r0 + 1e-5, Math.sin(q) * r0)); }
  for (let i = 0; i <= 5; i++) { const q = i / 5 * Math.PI / 2; pts.push(new THREE.Vector2(Math.cos(q) * r1 + 1e-5, L + Math.sin(q) * r1)); }
  const g = new THREE.LatheGeometry(pts, 10); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), d.normalize())); g.translate(a.x, a.y, a.z); return paint(g, c, ty);
};
const join = a => mergeGeometries(a);
function hands(skin, s, side) { // local: +z along forearm, +y back of hand
  const fist = [ball(.043 * s, .036 * s, .046 * s, 0, 0, .045 * s, skin, 0, 14)], open = [ball(.042 * s, .02 * s, .05 * s, 0, 0, .045 * s, skin, 0, 14)];
  for (let i = 0; i < 4; i++) {
    const x = (i - 1.5) * .0205 * s;
    fist.push(capsule(V(x, .02 * s, .07 * s), V(x, -.006 * s, .092 * s), .0135 * s, .0135 * s, skin), capsule(V(x, -.006 * s, .092 * s), V(x, -.03 * s, .06 * s), .0135 * s, .012 * s, skin));
    const l = [.07, .083, .08, .062][i] * s; open.push(capsule(V(x, 0, .085 * s), V(x * 1.45, .012 * s, .085 * s + l), .0125 * s, .0085 * s, skin));
  }
  fist.push(capsule(V(side * -.04 * s, -.012 * s, .035 * s), V(side * -.008 * s, -.036 * s, .082 * s), .0145 * s, .0125 * s, skin));
  open.push(capsule(V(side * -.036 * s, -.004 * s, .03 * s), V(side * -.085 * s, .0, .085 * s), .0145 * s, .01 * s, skin));
  return [join(fist), join(open)];
}
// Painted expressions: 0 calm, 1 fierce, 2 shout, 3 closed, 4 hurt
function faceAtlas() {
  const S = 512, c = document.createElement('canvas'); c.width = S * 5; c.height = S; const g = c.getContext('2d'); g.lineCap = g.lineJoin = 'round';
  for (let e = 0; e < 5; e++) for (const s of [-1, 1]) {
    g.save(); g.translate(e * S + S / 2, 0); g.beginPath(); g.rect(-S / 2, 0, S, S); g.clip(); g.scale(s, 1);
    const ink = '#170c12', open = [.8, .66, .95, 0, .34][e], ey = 262, ex = 98;
    if (open > 0) {
      const h = 40 * open; g.beginPath(); g.moveTo(ex - 50, ey + 10); g.quadraticCurveTo(ex - 14, ey - h * 1.2, ex + 56, ey - h * .62 - 6); g.quadraticCurveTo(ex + 40, ey + h * .7, ex - 6, ey + h * .62 + 6); g.quadraticCurveTo(ex - 36, ey + h * .5, ex - 50, ey + 10); g.closePath();
      g.fillStyle = '#f4efe6'; g.fill(); g.save(); g.clip(); g.fillStyle = '#0c5a45'; g.beginPath(); g.ellipse(ex - 1, ey - 2, 23, 30, 0, 0, TAU); g.fill();
      g.fillStyle = '#3cf0b4'; g.beginPath(); g.ellipse(ex - 1, ey + 5, 17, 19, 0, 0, TAU); g.fill(); g.fillStyle = '#05140f'; g.beginPath(); g.ellipse(ex - 1, ey - 1, 8, 12, 0, 0, TAU); g.fill();
      g.fillStyle = '#fff'; g.beginPath(); g.ellipse(ex - 9 * s, ey - 12, 6, 7, 0, 0, TAU); g.fill(); g.fillStyle = 'rgba(25,10,24,.45)'; g.fillRect(ex - 60, ey - h * 1.3, 130, h * .62); g.restore();
      g.strokeStyle = ink; g.lineWidth = 11; g.beginPath(); g.moveTo(ex - 50, ey + 8); g.quadraticCurveTo(ex - 14, ey - h * 1.2, ex + 60, ey - h * .62 - 8); g.stroke();
      g.lineWidth = 5; g.beginPath(); g.moveTo(ex - 4, ey + h * .62 + 7); g.quadraticCurveTo(ex + 32, ey + h * .6, ex + 52, ey - h * .3); g.stroke();
    } else { g.strokeStyle = ink; g.lineWidth = 11; g.beginPath(); g.moveTo(ex - 48, ey + 4); g.quadraticCurveTo(ex, ey + 30, ex + 56, ey - 2); g.stroke(); }
    const b = [[-62, -62], [-30, -74], [-26, -84], [-52, -56], [-74, -46]][e]; // brow inner/outer
    g.fillStyle = '#d9d6e4'; g.beginPath(); g.moveTo(ex - 62, ey + b[0] + 12); g.quadraticCurveTo(ex, ey + b[1] - 14, ex + 74, ey + b[1] + 16); g.quadraticCurveTo(ex, ey + b[1] + 8, ex - 58, ey + b[0] + 30); g.closePath(); g.fill();
    g.strokeStyle = 'rgba(40,14,16,.75)'; g.lineWidth = 6; if (s === 1) { g.beginPath(); g.moveTo(8, 320); g.lineTo(17, 352); g.lineTo(-4, 360); g.stroke(); }
    g.strokeStyle = 'rgba(40,255,180,.85)'; g.lineWidth = 8; g.beginPath(); g.moveTo(ex - 6, 322); g.lineTo(ex + 14, 366); g.stroke(); // tide mark under each eye
    g.fillStyle = '#3a0f14'; g.strokeStyle = '#2a0c10'; g.lineWidth = 8;
    if (e === 2) { g.beginPath(); g.moveTo(0, 392); g.quadraticCurveTo(46, 388, 50, 408); g.quadraticCurveTo(40, 456, 0, 460); g.fill(); g.fillStyle = '#f4efe6'; g.fillRect(0, 395, 40, 11); }
    else if (e === 4) { g.beginPath(); g.moveTo(0, 412); g.lineTo(42, 408); g.lineTo(40, 424); g.lineTo(0, 428); g.closePath(); g.fillStyle = '#f4efe6'; g.fill(); g.stroke(); }
    else if (e === 1) { g.lineWidth = 9; g.beginPath(); g.moveTo(0, 414); g.quadraticCurveTo(24, 412, 45, 422); g.stroke(); g.lineWidth = 5; g.beginPath(); g.moveTo(0, 438); g.lineTo(13, 437); g.stroke(); }
    else { g.beginPath(); g.moveTo(0, 416); g.quadraticCurveTo(26, 414, 42, e === 3 ? 408 : 412); g.stroke(); }
    g.restore();
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.NoColorSpace; t.premultiplyAlpha = true; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 4; return t;
}
const place = (m, p, q, s = 1) => { m.matrix.compose(p, q, V(s, s, s)); m.matrixWorld.copy(m.matrix); };
const basis = (z, y) => { z = z.clone().normalize(); const x = y.clone().cross(z); if (x.lengthSq() < 1e-5) x.set(1, 0, 0); x.normalize(); return new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, z.clone().cross(x), z)); };
const jaw = v => { const k = smooth(.02, -.12, v.y); v.x *= 1 - .44 * k; v.z = v.z * (1 - .12 * k) + .012 * k; if (v.z > 0) v.z *= .93; };

class Fighter {
  constructor(def, mat, gid) { this.def = def; this.mat = mat; this.group = new THREE.Group(); this.dyn = new Dyn(mat); this.group.add(this.dyn.mesh); this.parts = {}; }
  part(n, g) { const m = new THREE.Mesh(g, this.mat); m.matrixAutoUpdate = false; m.matrixWorldAutoUpdate = false; m.frustumCulled = false; this.parts[n] = m; this.group.add(m); }
  extremities(j) {
    const P = this.parts, S = j.S;
    for (const s of ['L', 'R']) {
      const a = j[s + 'A'], f = a.C.clone().sub(a.B).normalize(), q = basis(f, a.n.clone().cross(f).multiplyScalar(-1)), o = j.pose[s === 'L' ? 'lo' : 'ro'][0] > .5;
      P[s + 'f'].visible = !o; P[s + 'o'].visible = o; place(P[o ? s + 'o' : s + 'f'], a.C, q, S);
      const l = j[s + 'L'], sh = l.C.clone().sub(l.B).normalize(), fw = j.fwd.clone().applyAxisAngle(j.side, -j.pose[s === 'L' ? 'lfp' : 'rfp'][0] * -Math.PI / 180), up = fw.clone().cross(j.side);
      place(P[s + 't'], l.C, basis(fw, up.y * 0 + 1 ? up : j.up), S);
    }
  }
}
export const HERO = { scale: 1, dim: { sh: .172, hp: .088 } }, FOE = { scale: 1.2, dim: { sh: .225, hp: .105 } };
export class Iren extends Fighter {
  constructor() {
    const mat = toon({ id: 2, glow: JADE, rim: V(.55, .75, 1.0), face: faceAtlas() }); super(HERO, mat);
    const C = this.C = { skin: col('#8a5236'), coat: col('#323c8e'), pant: col('#1d1f45'), wrap: col('#e6d6b8'), hair: col('#eef0fb'), sash: col('#c8643a'), copper: col('#e08a4c'), sole: col('#4a2c22'), under: col('#8b8aa6') };
    const [lf, lo] = hands(C.skin, 1, 1), [rf, ro] = hands(C.skin, 1, -1); this.part('Lf', lf); this.part('Lo', lo); this.part('Rf', rf); this.part('Ro', ro);
    const foot = () => join([ball(.045, .038, .118, 0, -.045, .062, C.skin, 0, 16, v => { if (v.y < -.02) v.y = -.02; v.y *= 1 - .5 * smooth(0, .11, v.z); }), ball(.047, .02, .12, 0, -.068, .062, C.sole, 0, 14), ball(.049, .05, .055, 0, -.02, .0, C.wrap, 0, 14)]);
    this.part('Lt', foot()); this.part('Rt', foot());
    const head = [ball(.092, .121, .106, 0, 0, 0, C.skin, 4, 40, jaw)];
    for (const s of [-1, 1]) head.push(ball(.014, .03, .02, s * .09, -.008, -.008, C.skin, 0, 10), ball(.008, .008, .008, s * .096, -.042, -.004, C.copper, 9, 8));
    const cap = new THREE.SphereGeometry(1, 30, 14, 0, TAU, 0, 1.62); cap.rotateX(-.62); cap.scale(.0985, .124, .114); cap.translate(0, .008, -.004); cap.computeVertexNormals(); { const g = paint(cap, C.under), p = g.attributes.position, c = g.attributes.acol; for (let i = 0; i < p.count; i++) if (Math.abs(p.getX(i)) < .078 || p.getY(i) > .07) c.setXYZ(i, C.hair.x * .8, C.hair.y * .8, C.hair.z * .86); head.push(g); }
    for (let i = 0; i < 9; i++) { // swept-back ridges, no upright spikes
      const u = (i - 4) / 4, a = u * .92, pts = []; for (let k = 0; k <= 12; k++) { const v = k / 12, th = lerp(.9 - .3 * u * u, -1.36, v); const r = .99 + .085 * Math.sin(v * 2.9) * (1 - .4 * Math.abs(u)); const sx = Math.sin(a) * Math.cos(th * .55) * (1 - .62 * v * v); pts.push(V(sx * .1 * r, (Math.cos(th) * .125 * (1 - .28 * u * u)) * r + .004, Math.sin(th) * .112 * r)); }
      const d = new Dyn(mat, 400, 2000); d.begin(); d.tube(tubeAlong(pts, v => .027 * Math.sin(Math.min(1, v * .98 + .02) * 3.05) ** .95 + .001, C.hair, 0, V(1, 0, 0), 1, .8), 10); const g = new THREE.BufferGeometry();
      for (const k of ['position', 'normal', 'acol', 'uvt']) { const at = d.g.attributes[k]; g.setAttribute(k, new THREE.BufferAttribute(at.array.slice(0, d.v * at.itemSize), at.itemSize)); } g.setIndex(Array.from(d.i.slice(0, d.k))); head.push(g.toNonIndexed());
    }
    const lock = (pts, r) => { const cv = new THREE.CatmullRomCurve3(pts.map(p => V(...p))), f = []; for (let k = 0; k <= 14; k++) f.push(cv.getPoint(k / 14)); const d = new Dyn(mat, 400, 2000); d.begin(); d.tube(tubeAlong(f, v => r * Math.sin(Math.min(1, v * .97 + .03) * 3.05) ** .6 * (1 - .35 * v) + .0006, C.hair, 0, V(0, 0, 1), 1, .55), 10); const g = new THREE.BufferGeometry(); for (const k of ['position', 'normal', 'acol', 'uvt']) { const at = d.g.attributes[k]; g.setAttribute(k, new THREE.BufferAttribute(at.array.slice(0, d.v * at.itemSize), at.itemSize)); } g.setIndex(Array.from(d.i.slice(0, d.k))); head.push(g.toNonIndexed()); };
    // curtain fringe, heavier on her left
    lock([[.012, .128, .052], [.05, .118, .094], [.09, .066, .088], [.108, -.004, .062], [.104, -.072, .05]], .027); lock([[.006, .131, .04], [.03, .127, .092], [.066, .082, .104], [.092, .02, .085], [.097, -.03, .074]], .021); lock([[.03, .13, .02], [.082, .108, .05], [.112, .05, .034], [.116, -.03, .008]], .024);
    lock([[-.012, .128, .052], [-.048, .116, .092], [-.088, .066, .082], [-.106, .008, .056], [-.108, -.04, .044]], .024); lock([[-.03, .13, .02], [-.08, .108, .05], [-.11, .052, .03], [-.113, -.016, .004]], .022);
    this.part('head', join(head));
  }
  update(hist, o) {
    const j = hist[0], S = j.S, D = this.dyn, C = this.C; D.begin(); this.mat.uniforms.uPower.value = o.power; this.mat.uniforms.uExpr.value = o.expr;
    const arm = [[-.2, .012, .012, C.coat], [-.14, .042, .042, C.coat], [-.04, .06, .06, C.coat], [.1, .063, .061, C.coat], [.22, .06, .057, C.coat], [.225, .062, .059, C.wrap], [.255, .062, .059, C.wrap], [.26, .052, .05, C.skin], [.45, .051, .048, C.skin], [.65, .046, .046, C.skin], [.85, .04, .04, C.skin, 1], [1, .041, .04, C.skin, 1], [1.15, .046, .046, C.skin, 1], [1.35, .045, .044, C.skin, 1], [1.56, .04, .038, C.skin, 1], [1.57, .044, .042, C.wrap], [1.78, .038, .036, C.wrap], [1.96, .034, .031, C.wrap], [2.03, .028, .026, C.skin]];
    D.tube(limb(j.LA, arm, S)); D.tube(limb(j.RA, arm, S));
    const leg = [[-.16, .03, .03, C.pant], [-.08, .085, .085, C.pant], [.08, .1, .102, C.pant], [.35, .1, .1, C.pant], [.65, .096, .095, C.pant], [.85, .092, .092, C.pant], [1, .092, .094, C.pant], [1.15, .096, .096, C.pant], [1.34, .1, .1, C.pant], [1.42, .09, .09, C.pant], [1.46, .056, .058, C.pant], [1.47, .053, .056, C.wrap], [1.62, .047, .049, C.wrap], [1.8, .04, .041, C.wrap], [1.95, .038, .038, C.wrap]];
    D.tube(limb(j.LL, leg, S)); D.tube(limb(j.RL, leg, S));
    const R = (c, Q, rx, rz, co, v, ty = 0) => ({ c, x: qx(Q), z: qz(Q), rx: rx * S, rz: rz * S, col: co, v, ty }), at = (p, Q, y, z = 0) => p.clone().addScaledVector(qy(Q), y * S).addScaledVector(qz(Q), z * S);
    const b = o.breath * .004;
    D.tube([R(at(j.hip, j.Qh, -.12), j.Qh, .05, .05, C.pant, 0), R(at(j.hip, j.Qh, -.08), j.Qh, .135, .1, C.pant, 0), R(j.hip, j.Qh, .152, .114, C.coat, 0), R(at(j.hip, j.Qh, .055), j.Qh, .134, .104, C.coat, .1)], 20);
    D.tube([R(at(j.hip, j.Qh, .045), j.Qh, .139, .109, C.sash, 0), R(at(j.hip, j.Qh, .08), j.Qh, .134, .107, C.sash, 0), R(at(j.waist, j.Qm, .012), j.Qm, .124, .101, C.sash, 0)], 20);
    D.tube([R(j.waist, j.Qm, .116, .092, C.coat, .1, 5), R(at(j.waist, j.Qm, .05), j.Qm, .122, .096, C.coat, .25, 5), R(at(j.chest, j.Qc, -.05, .006), j.Qc, .142 + b, .11 + b, C.coat, .42, 5), R(at(j.chest, j.Qc, .03, .01), j.Qc, .163 + b, .122 + b, C.coat, .58, 5), R(at(j.chest, j.Qc, .09, .006), j.Qc, .168, .113, C.coat, .72, 5), R(at(j.chest, j.Qc, .135), j.Qc, .15, .09, C.coat, .82, 5), R(at(j.chest, j.Qc, .165), j.Qc, .098, .07, C.coat, .9, 5), R(at(j.chest, j.Qc, .18), j.Qc, .062, .058, C.coat, .95, 5)], 28);
    D.tube([R(at(j.neck, j.Qc, -.03), j.Qc, .05, .05, C.skin), R(at(j.neck, j.Qn, .03), j.Qn, .044, .046, C.skin), R(at(j.neck, j.Qn, .1, .004), j.Qn, .046, .05, C.skin)], 14);
    D.tube([R(at(j.neck, j.Qc, -.035), j.Qc, .088, .08, C.wrap), R(at(j.neck, j.Qc, .012), j.Qc, .074, .07, C.wrap), R(at(j.neck, j.Qn, .035), j.Qn, .07, .068, C.wrap), R(at(j.neck, j.Qn, .036), j.Qn, .058, .056, C.wrap), R(at(j.neck, j.Qn, 0), j.Qn, .05, .05, C.wrap)], 18); // stand collar
    // coat tails: [angle from, angle to, length]
    const lift = o.lift || 0;
    [[1.72, 2.55, .74, 11], [2.62, 3.1, .84, 12], [3.18, 3.66, .84, 13], [3.73, 4.56, .74, 14]].forEach(([a0, a1, len, sd]) => {
      const ch = [0, 1, 2, 3].map(i => { const a = lerp(a0, a1, i / 3), dx = Math.sin(a), dz = Math.cos(a), sp = .32 + .1 * (i % 2);
        return chain(hist, h => h.hip.clone().addScaledVector(qx(h.Qh), dx * .15 * S).addScaledVector(qz(h.Qh), dz * .116 * S).addScaledVector(qy(h.Qh), .05 * S), h => V(0, -1, 0).addScaledVector(qx(h.Qh), dx * sp).addScaledVector(qz(h.Qh), dz * sp).addScaledVector(qy(h.Qh), -.35).normalize(), 9, len * S, { s: sd, lift, wind: .2 }); });
      D.sheet(Array.from({ length: 10 }, (_, k) => ch.map(c => c[k])), C.coat, 7);
    });
    // sash ends
    for (const s of [0, 1]) { const c = chain(hist, h => h.hip.clone().addScaledVector(qx(h.Qh), (.12 + s * .03) * S).addScaledVector(qz(h.Qh), .07 * S).addScaledVector(qy(h.Qh), .06 * S), h => V(0, -1, 0).addScaledVector(qx(h.Qh), .2 + s * .2).addScaledVector(qz(h.Qh), .16), 8, (.46 + .12 * s) * S, { s: 31 + s, lift, wind: .4 }), w = qz(j.Qh).multiplyScalar(.024); D.sheet(c.map(p => [p.clone().sub(w), p.clone().add(w)]), C.sash, 0); }
    // the long braid
    const br = chain(hist, h => h.head.clone().addScaledVector(qz(h.Qd), -.108 * S).addScaledVector(qy(h.Qd), -.01), h => V(0, -1, 0).addScaledVector(qz(h.Qd), -.42), 14, .98 * S, { s: 5, lift: lift * 1.1, wind: .16 }), fine = [], cv = new THREE.CatmullRomCurve3(br);
    for (let i = 0; i <= 40; i++) fine.push(cv.getPoint(i / 40));
    D.tube(tubeAlong(fine, u => S * (u > .86 ? .03 * (1 - ((u - .9) / .1) ** 2 * .9) * (u > .9 ? 1 : .8) : (.034 - .012 * u) * (1 + .1 * Math.sin(u * 82))), C.hair, 3, qx(j.Qd)), 12);
    const rg = fine.slice(33, 37); D.tube(tubeAlong(rg, () => .031 * S, C.copper, 9, qx(j.Qd)), 12);
    for (const s of [-1, 1]) { // loose temple strands
      const c = chain(hist, h => h.head.clone().addScaledVector(qx(h.Qd), s * .078 * S).addScaledVector(qy(h.Qd), .066 * S).addScaledVector(qz(h.Qd), .066 * S), h => V(0, -1, 0).addScaledVector(qx(h.Qd), s * .28).addScaledVector(qz(h.Qd), .3), 7, .17 * S, { s: 40 + s, lift, wind: .2 }); D.tube(tubeAlong(c, u => S * .007 * (1 - u * .85), C.hair, 0, qz(j.Qd)), 7);
    }
    place(this.parts.head, j.head, j.Qd, S); this.extremities(j); D.end();
  }
}
export class Karrow extends Fighter {
  constructor() {
    const mat = toon({ id: 3, glow: EMBER, rim: V(1.0, .55, .5) }); super(FOE, mat);
    const C = this.C = { plate: col('#3b3541'), dark: col('#1a161d'), bone: col('#e9dcc6'), rust: col('#8e2c1d'), iron: col('#6d6670'), cloth: col('#241c26'), horn: col('#4a3a38') };
    const [lf, lo] = hands(C.iron, 1.28, 1), [rf, ro] = hands(C.iron, 1.28, -1); this.part('Lf', lf); this.part('Lo', lo); this.part('Rf', rf); this.part('Ro', ro);
    const foot = () => join([ball(.055, .052, .135, 0, -.036, .06, C.plate, 2, 16, v => { if (v.y < -.05) v.y = -.05; v.y *= 1 - .45 * smooth(0, .13, v.z); }), ball(.056, .07, .062, 0, 0, -.005, C.plate, 2, 14), capsule(V(0, -.03, .17), V(0, -.045, .225), .026, .004, C.iron)]);
    this.part('Lt', foot()); this.part('Rt', foot());
    const head = [ball(.094, .124, .11, 0, 0, -.008, C.dark, 0, 26, jaw), ball(.099, .136, .104, 0, -.004, .012, C.bone, 8, 44, v => { jaw(v); if (v.z < .0) v.multiplyScalar(.93); })];
    const horn = (pts, r, c) => { const d = new Dyn(mat, 600, 3000); d.begin(); const cv = new THREE.CatmullRomCurve3(pts), f = []; for (let i = 0; i <= 18; i++) f.push(cv.getPoint(i / 18)); d.tube(tubeAlong(f, u => r * (1 - u * .93) * (1 + .05 * Math.sin(u * 60)), c, 0, V(0, 0, 1)), 12); const g = new THREE.BufferGeometry(); for (const k of ['position', 'normal', 'acol', 'uvt']) { const at = d.g.attributes[k]; g.setAttribute(k, new THREE.BufferAttribute(at.array.slice(0, d.v * at.itemSize), at.itemSize)); } g.setIndex(Array.from(d.i.slice(0, d.k))); return g.toNonIndexed(); };
    head.push(horn([V(.07, .08, .02), V(.15, .15, -.01), V(.2, .27, -.05), V(.165, .4, -.07), V(.1, .47, -.04)], .036, C.horn), capsule(V(-.07, .08, .02), V(-.125, .13, .0), .035, .027, C.horn), capsule(V(-.125, .13, 0), V(-.135, .137, 0), .02, .016, C.bone));
    this.part('head', join(head));
    const pad = s => { const a = []; for (let i = 0; i < 3; i++) a.push(ball(.125 - i * .016, .058, .12 - i * .012, s * (.012 + i * .036), .042 - i * .047, 0, i === 0 ? C.iron : C.plate, 2, 20, v => { if (v.y < -.012) v.y = -.012; })); a.push(capsule(V(s * .06, .07, 0), V(s * .13, .17, -.02), .026, .003, C.bone)); return join(a); };
    this.part('Lp', pad(1)); this.part('Rp', pad(-1));
  }
  update(hist, o) {
    const j = hist[0], S = j.S, D = this.dyn, C = this.C; D.begin(); this.mat.uniforms.uPower.value = o.power;
    const arm = [[-.2, .012, .012, C.dark], [-.13, .06, .06, C.dark], [0, .084, .08, C.dark], [.15, .086, .08, C.dark], [.4, .074, .07, C.dark], [.65, .066, .064, C.dark], [.9, .06, .06, C.dark], [1.04, .064, .062, C.dark], [1.14, .074, .072, C.dark], [1.15, .09, .086, C.iron, 2], [1.2, .094, .09, C.iron, 2], [1.24, .086, .082, C.plate, 2], [1.5, .08, .076, C.plate, 2], [1.78, .068, .064, C.plate, 2], [1.94, .068, .064, C.iron, 2], [2.0, .05, .048, C.iron, 2], [2.05, .04, .038, C.iron]];
    D.tube(limb(j.LA, arm, S, .16)); D.tube(limb(j.RA, arm, S, .16));
    const leg = [[-.16, .03, .03, C.cloth], [-.08, .098, .098, C.cloth], [.1, .115, .115, C.cloth], [.4, .106, .106, C.cloth], [.7, .09, .09, C.cloth], [.86, .08, .08, C.cloth], [.88, .088, .094, C.iron, 2], [1, .086, .1, C.iron, 2], [1.12, .084, .092, C.iron, 2], [1.13, .072, .074, C.plate, 2], [1.35, .08, .084, C.plate, 2], [1.6, .068, .07, C.plate, 2], [1.85, .056, .058, C.plate, 2], [1.96, .058, .06, C.iron, 2]];
    D.tube(limb(j.LL, leg, S, .13)); D.tube(limb(j.RL, leg, S, .13));
    const R = (c, Q, rx, rz, co, v, ty = 0) => ({ c, x: qx(Q), z: qz(Q), rx: rx * S, rz: rz * S, col: co, v, ty, w: 1.3 }), at = (p, Q, y, z = 0) => p.clone().addScaledVector(qy(Q), y * S).addScaledVector(qz(Q), z * S);
    D.tube([R(at(j.hip, j.Qh, -.12), j.Qh, .06, .06, C.cloth, 0), R(at(j.hip, j.Qh, -.07), j.Qh, .15, .115, C.cloth, 0), R(at(j.hip, j.Qh, .02), j.Qh, .165, .128, C.iron, .1, 2), R(at(j.hip, j.Qh, .075), j.Qh, .158, .122, C.iron, .2, 2), R(at(j.hip, j.Qh, .08), j.Qh, .145, .112, C.cloth, .2)], 20);
    D.tube([R(at(j.hip, j.Qh, .07), j.Qh, .142, .11, C.cloth, .1), R(j.waist, j.Qm, .142, .11, C.cloth, .2), R(at(j.waist, j.Qm, .05), j.Qm, .155, .118, C.cloth, .3), R(at(j.waist, j.Qm, .055), j.Qm, .168, .13, C.plate, .3, 2), R(at(j.chest, j.Qc, -.04, .01), j.Qc, .19, .146, C.plate, .45, 2), R(at(j.chest, j.Qc, .04, .014), j.Qc, .215, .16, C.plate, .6, 2), R(at(j.chest, j.Qc, .1, .006), j.Qc, .21, .146, C.plate, .74, 2), R(at(j.chest, j.Qc, .15), j.Qc, .165, .11, C.plate, .86, 2), R(at(j.chest, j.Qc, .175), j.Qc, .09, .078, C.iron, .95, 2)], 28);
    D.tube([R(at(j.neck, j.Qc, -.03), j.Qc, .068, .066, C.dark), R(at(j.neck, j.Qn, .04), j.Qn, .06, .06, C.dark), R(at(j.neck, j.Qn, .1), j.Qn, .058, .06, C.dark)], 14);
    for (let i = 0; i < 17; i++) { // feathered mantle
      const a = (i / 16 - .5) * 4.7 + Math.PI, dx = Math.sin(a), dz = Math.cos(a), r = hash(i, 3), p0 = j.neck.clone().addScaledVector(qx(j.Qc), dx * .1 * S).addScaledVector(qz(j.Qc), dz * .075 * S).addScaledVector(qy(j.Qc), -.02 * S);
      const p1 = p0.clone().addScaledVector(qx(j.Qc), dx * .11 * S).addScaledVector(qz(j.Qc), dz * .1 * S).addScaledVector(qy(j.Qc), (.05 + .04 * r) * S), p2 = p1.clone().addScaledVector(qx(j.Qc), dx * .1 * S).addScaledVector(qz(j.Qc), dz * .1 * S).addScaledVector(qy(j.Qc), (-.05 - .05 * r + (o.lift || 0) * .1) * S);
      D.tube(tubeAlong([p0, p0.clone().lerp(p1, .6), p1, p1.clone().lerp(p2, .6), p2], u => S * .036 * (1 - u * .92), C.cloth, 0, qx(j.Qc), 1, .5), 7);
    }
    const n = 7, ch = Array.from({ length: n }, (_, i) => { const u = (i / (n - 1) - .5) * 2, a = Math.PI + u * 1.25, dx = Math.sin(a), dz = Math.cos(a);
      return chain(hist, h => h.chest.clone().addScaledVector(qx(h.Qc), dx * .2 * S).addScaledVector(qz(h.Qc), dz * .15 * S).addScaledVector(qy(h.Qc), .13 * S), h => V(0, -1, 0).addScaledVector(qx(h.Qc), dx * .3).addScaledVector(qz(h.Qc), dz * (.34 + .1 * (i % 2))), 12, 1.28 * S, { s: 60 + i, lift: o.lift || 0, wind: .2 }); });
    D.sheet(Array.from({ length: 13 }, (_, k) => ch.map(c => c[k])), C.rust, 6);
    for (const [a0, a1, len, sd] of [[-.5, .5, .5, 81], [1.0, 1.9, .44, 82], [-1.9, -1.0, .44, 83]]) { const cc = [0, 1, 2].map(i => { const a = lerp(a0, a1, i / 2), dx = Math.sin(a), dz = Math.cos(a); return chain(hist, h => h.hip.clone().addScaledVector(qx(h.Qh), dx * .166 * S).addScaledVector(qz(h.Qh), dz * .13 * S), h => V(0, -1, 0).addScaledVector(qx(h.Qh), dx * .3).addScaledVector(qz(h.Qh), dz * .3), 6, len * S, { s: sd, lift: o.lift || 0, wind: .12 }); }); D.sheet(Array.from({ length: 7 }, (_, k) => cc.map(c => c[k])), C.rust, 6); }
    for (const s of ['L', 'R']) { const a = j[s + 'A']; place(this.parts[s + 'p'], a.A.clone().addScaledVector(qy(j.Qc), .02 * S), j.Qc.clone().slerp(basis(qz(j.Qc), a.A.clone().sub(a.B)), .35), S); }
    place(this.parts.head, j.head, j.Qd, S); this.extremities(j); D.end();
  }
}
