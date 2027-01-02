// Skeleton solver: pose + root transform -> world-space joints via two-bone IK.
import { THREE, V, RAD, clamp } from './core.js';
import { POSES, mixPose } from './poses.js';
import { EASE } from './core.js';
const Y = V(0, 1, 0);
const E = new THREE.Euler(), M = new THREE.Matrix4();
export const rotOf = (r, k = 1) => new THREE.Quaternion().setFromEuler(E.set(r[0] * RAD * k, r[1] * RAD * k, r[2] * RAD * k, 'YXZ'));
export function ik(A, T, a, b, pole) {
  const d = T.clone().sub(A); let L = d.length() || 1e-4; d.multiplyScalar(1 / L);
  const end = A.clone().addScaledVector(d, Math.min(L, (a + b) * .999)); L = Math.min(L, (a + b) * .999);
  const c = clamp((a * a + L * L - b * b) / (2 * a * L), -1, 1);
  const n = pole.clone().addScaledVector(d, -pole.dot(d)); if (n.lengthSq() < 1e-6) n.set(0, 0, 1).addScaledVector(d, -d.z); n.normalize();
  const mid = A.clone().addScaledVector(d, a * c).addScaledVector(n, a * Math.sqrt(1 - c * c));
  return { A, B: mid, C: end, n: d.clone().cross(n).normalize() };
}
// Keyed tracks. root: [t, x,y,z, yaw,pitch,roll, ease]; pose: [t, name, ease]
const find = (k, t) => { let i = 0; while (i < k.length - 1 && k[i + 1][0] <= t) i++; return i; };
export function rootAt(keys, t) {
  const i = find(keys, t), a = keys[i], b = keys[Math.min(i + 1, keys.length - 1)];
  const u = a === b ? 0 : (EASE[b[7] || 'io'])(clamp((t - a[0]) / (b[0] - a[0])));
  const o = []; for (let j = 1; j < 7; j++) o.push((a[j] || 0) + ((b[j] || 0) - (a[j] || 0)) * u);
  return { p: V(o[0], o[1], o[2]), yaw: o[3], pitch: o[4], roll: o[5] };
}
export function poseAt(keys, t) {
  const i = find(keys, t), a = keys[i], b = keys[Math.min(i + 1, keys.length - 1)];
  if (a === b) return POSES[a[1]];
  const u = (EASE[b[2] || 'io'])(clamp((t - a[0]) / (b[0] - a[0])));
  return u <= 0 ? POSES[a[1]] : mixPose(POSES[a[1]], POSES[b[1]], u);
}
export function solve(def, root, pose) {
  const S = def.scale, D = def.dim, q = rotOf([0, root.yaw, 0]).multiply(rotOf([root.pitch, 0, root.roll]));
  const C = V(0, .97, 0), W = a => V(a[0], a[1], a[2]).sub(C).applyQuaternion(q).add(C).multiplyScalar(S).add(root.p);
  const dir = a => V(a[0], a[1], a[2]).applyQuaternion(q).normalize();
  const Qh = q.clone().multiply(rotOf(pose.hipR)), Qc = q.clone().multiply(rotOf(pose.chestR)), Qd = q.clone().multiply(rotOf(pose.headR));
  const up = (Q, l) => V(0, l * S, 0).applyQuaternion(Q), off = (Q, x, y, z) => V(x * S, y * S, z * S).applyQuaternion(Q);
  const hip = W(pose.hip), Qm = Qh.clone().slerp(Qc, .5);
  const waist = hip.clone().add(up(Qh, .13)), chest = waist.clone().add(up(Qm, .08)).add(up(Qc, .13));
  const neck = chest.clone().add(up(Qc, .175)), Qn = Qc.clone().slerp(Qd, .6), head = neck.clone().add(up(Qn, .085)).add(off(Qd, 0, .1, .012));
  const sh = D.sh, j = { S, q, Qh, Qc, Qm, Qd, Qn, hip, waist, chest, neck, head, root: root.p.clone(), pose };
  const arm = (s, H, pole) => ik(chest.clone().add(off(Qc, s * sh, .115, -.005)), W(H), .29 * S, .275 * S, dir(pole));
  const leg = (s, F, pole) => ik(hip.clone().add(off(Qh, s * D.hp, -.05, 0)), W(F), .455 * S, .45 * S, dir(pole));
  j.LA = arm(1, pose.LH, pose.le); j.RA = arm(-1, pose.RH, pose.re);
  j.LL = leg(1, pose.LF, pose.lk); j.RL = leg(-1, pose.RF, pose.rk);
  j.fwd = V(0, 0, 1).applyQuaternion(q); j.up = V(0, 1, 0).applyQuaternion(q); j.side = V(1, 0, 0).applyQuaternion(q);
  return j;
}
export const mid = j => j.chest.clone().lerp(j.hip, .4);
