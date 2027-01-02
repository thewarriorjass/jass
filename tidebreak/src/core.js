// Small maths kit shared by every module. Everything in the film is a pure
// function of time, so randomness is always seeded.
import * as THREE from 'three';
export { THREE };
export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const RAD = Math.PI / 180;
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, u) => a + (b - a) * u;
export const smooth = (a, b, x) => { const u = clamp((x - a) / (b - a)); return u * u * (3 - 2 * u); };
export const win = (t, a, b, f = .15) => smooth(a, a + f, t) * (1 - smooth(b - f, b, t));
export const EASE = {
  lin: u => u,
  io: u => u * u * (3 - 2 * u),
  in: u => u * u * u,
  out: u => 1 - (1 - u) ** 3,
  snap: u => 1 - (1 - u) ** 6,
  back: u => { const c = 1.9, v = u - 1; return 1 + (c + 1) * v ** 3 + c * v * v; },
  cut: u => (u < 1 ? 0 : 1),
};
// Integer hash -> [0,1)
export const hash = (n, s = 0) => {
  let h = Math.imul((n | 0) ^ 0x9E3779B9, 0x85EBCA6B) ^ Math.imul((s | 0) + 0x7F4A7C15, 0xC2B2AE35);
  h ^= h >>> 15; h = Math.imul(h, 0x2C1B3C6D); h ^= h >>> 12; h = Math.imul(h, 0x297A2D39); h ^= h >>> 15;
  return (h >>> 0) / 4294967296;
};
export const noise1 = (x, s = 0) => {
  const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f);
  return lerp(hash(i, s), hash(i + 1, s), u) * 2 - 1;
};
export const wob = (t, s, f = 1) => noise1(t * f, s) * .65 + noise1(t * f * 2.13 + 9, s + 7) * .35;
// sRGB hex -> linear colour
export const col = (str, k = 1) => {
  const hex = parseInt(str.slice(1), 16);
  const f = s => ((hex >> s & 255) / 255) ** 2.2 * k;
  return V(f(16), f(8), f(0));
};
// Tileable RGBA value-noise texture, four independent fbm channels.
export function noiseTexture(N = 256) {
  const d = new Uint8Array(N * N * 4);
  for (let c = 0; c < 4; c++) for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    let v = 0, a = .5, p = 8 << (c === 3 ? 1 : 0);
    for (let o = 0; o < 4; o++) {
      const fx = x / N * p, fy = y / N * p, ix = Math.floor(fx), iy = Math.floor(fy);
      const ux = EASE.io(fx - ix), uy = EASE.io(fy - iy), S = c * 31 + o * 7;
      const g = (i, j) => hash(((i % p) + p) % p + (((j % p) + p) % p) * 613, S);
      v += a * lerp(lerp(g(ix, iy), g(ix + 1, iy), ux), lerp(g(ix, iy + 1), g(ix + 1, iy + 1), ux), uy);
      a *= .5; p *= 2;
    }
    d[(y * N + x) * 4 + c] = clamp((v - .47) * 1.75 + .5) * 255;
  }
  const t = new THREE.DataTexture(d, N, N, THREE.RGBAFormat);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter;
  t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true;
  return t;
}
