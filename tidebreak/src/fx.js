// Transparent effects: one instanced-quad batch, one ribbon mesh, nested beam tubes.
import { THREE, V, col, clamp, lerp, hash, noise1, smooth } from './core.js';
import { U, COMMON } from './shaders.js';
const MAX = 9000;
const blend = { transparent: true, depthWrite: false, depthTest: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendEquation: THREE.AddEquation };
const SOFT = /* glsl */`uniform sampler2D uG; uniform vec2 uFxRes; uniform float uRef; in vec3 vW;
float vis(float soft){ if(uRef>.5) return vW.y<0.?0.:1.; float d=texture(uG,gl_FragCoord.xy/uFxRes).z; return sat((d-length(vW-uCam))/soft+.5*step(soft,.02)); }`;
export const FXU = { uG: { value: null }, uFxRes: { value: new THREE.Vector2(1080, 1920) }, uRef: { value: 0 } };
// quad kinds
export const K = { GLOW: 0, SPARK: 1, PUFF: 2, RING: 3, FLARE: 4, DROP: 5, FIRE: 6, DISC: 7, RUNE: 8, SPEAR: 9 };
export class Quads {
  constructor() {
    this.n = 0; const g = this.g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    this.a = {}; for (const [k, s] of [['iC', 3], ['iU', 3], ['iV', 3], ['iCol', 4], ['iT', 4]]) { const b = new THREE.InstancedBufferAttribute(new Float32Array(MAX * s), s); b.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, b); this.a[k] = b.array; }
    this.mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.DoubleSide, ...blend, uniforms: { ...U, ...FXU },
      vertexShader: `in vec3 iC,iU,iV; in vec4 iCol,iT; out vec2 vP; out vec4 vC,vT; out vec3 vW; uniform float uFlip; void main(){ vP=position.xy; vC=iCol; vT=iT; vec3 w=iC+iU*position.x+iV*position.y; vW=w; w.y*=uFlip; gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); }`,
      fragmentShader: COMMON + SOFT + `in vec2 vP; in vec4 vC,vT; layout(location=0) out vec4 o;
void main(){ int k=int(vT.x+.5); float s=vT.y,pr=vT.z,add=1.; vec2 p=vP; float r=length(p); vec3 c=vC.rgb; float a=vC.a; if(a<=.001) discard; float soft=.35;
 if(k==0){ a*=pow(sat(1.-r),2.2); add=0.; soft=.6; }
 else if(k==1){ float w=(1.-p.y)*.5; float q=abs(p.x)/max(.02,w*(1.-pow(abs(p.y),6.))); a*=smoothstep(1.,.2,q); c=mix(c,vec3(1.3),smoothstep(.55,.0,q)*.8); add=0.; soft=.015; }
 else if(k==2){ float n=nz(p*.21+vec2(s,s*1.7)+uTime*.01).r*.65+nz(p*.5+s*3.1).g*.35; float e=1.-r*(.92+.35*pr)+ (n-.5)*1.15-pr*.45; if(e<.02) discard; a*=smoothstep(.02,.10,e); vec2 q=p+(n-.5)*.6; float l=dot(q,normalize(vec2(-.5,.85))); c*=mix(.46,1.,smoothstep(-.12,-.02,l)); c*=mix(.8,1.25,smoothstep(.42,.5,l)); soft=.5; }
 else if(k==3){ float w=mix(.085,.008,pr); float e=abs(r-.9+(nz(p*.35+s).r-.5)*.05); a*=smoothstep(w,w*.3,e)+.10*smoothstep(.5,.9,r)*step(r,.9); add=0.; soft=.3; }
 else if(k==4){ float t=atan(p.y,p.x); float ry=pow(abs(cos(t*3.+s)),22.)*.7+pow(abs(cos(t*2.+s*3.)),40.); float f=pow(sat(1.-r),2.)*ry*1.3+smoothstep(.17,.06,r)+pow(sat(1.-r),6.)*.8; a*=f; c=mix(c,vec3(1.5),smoothstep(.16,.04,r)*.9+ry*.25*sat(1.-r)); add=0.; soft=.02; }
 else if(k==5){ float w=max(.05,sqrt(max(0.,1.-p.y*p.y))*(.55+.45*(-p.y))); float q=abs(p.x)/w; if(q>1.) discard; c*=mix(.75,1.6,smoothstep(-.2,-.5,p.x/w)); soft=.02; }
 else if(k==6){ float n=nz(p*.23+vec2(s,s*2.3-uTime*.10)).r*.6+nz(p*.55+s-vec2(0.,uTime*.2)).g*.4; float e=1.-r+(n-.5)*1.3-pr*1.05; if(e<.0) discard; vec3 hot=mix(c,vec3(1.9),smoothstep(.34,.7,e)); c=mix(c*.28,hot,smoothstep(.04,.26,e)); a*=smoothstep(0.,.05,e); add=mix(.25,.9,pr); soft=.5; }
 else if(k==7){ a*=smoothstep(1.,.985,r)*(.15+.85*smoothstep(.75,1.,r)); add=0.; soft=.2; }
 else if(k==8){ float t=atan(p.y,p.x); float w=.034; float R=smoothstep(w,.0,abs(r-.93))+smoothstep(w*.7,.0,abs(r-.80))+.8*smoothstep(w*.6,.0,abs(r-.52)); float seg=fract(t/6.2832*36.+uTime*s*.9); float cell=floor(t/6.2832*36.+uTime*s*.9); float h=fract(sin(mod(cell,36.)*12.9898)*43758.5); float gl=step(.18,seg)*step(seg,.82)*smoothstep(.055,.045,abs(r-.865))*step(.3,h)*(step(.5,fract(r*26.+h*3.))*.6+.4);
   float pet=smoothstep(.02,.0,abs(r-.66-.11*cos(t*6.-uTime*s*2.2))); float draw=step(fract(t/6.2832+.25),pr); a*=(R+gl+pet*.8+exp(-abs(r-.93)*26.)*.5)*draw; c=mix(c,vec3(1.3),sat(R)*.5); add=0.; soft=.02; }
 else if(k==9){ float w=.62*smoothstep(1.,.35,p.y)*smoothstep(-1.,-.1,p.y)+.10*step(p.y,.2); float q=abs(p.x)/max(w,.001); if(q>1.||abs(p.y)>1.) discard; c=mix(c,vec3(1.5,1.3,1.1),smoothstep(.55,.1,q)); add=.25; soft=.02; }
 a*=vis(soft); o=vec4(c*a,a*add*(add>0.?1.:0.)); }` })); this.mesh.frustumCulled = false;
  }
  begin(cam) { this.n = 0; const e = cam.matrixWorld.elements; this.R = V(e[0], e[1], e[2]); this.Up = V(e[4], e[5], e[6]); this.P = V(e[12], e[13], e[14]); }
  raw(k, c, u, v, color, a, seed = 0, pr = 0) { if (k === 1 || k === 2 || k === 5 || k === 6) { const d = c.distanceTo(this.P), big = k === 2 || k === 6 ? u.length() * 1.3 : 0; a *= smooth(.55 + big * .5, 1.7 + big * 1.4, d); } if (this.n >= MAX || a <= .002) return; const i = this.n++, A = this.a; A.iC.set([c.x, c.y, c.z], i * 3); A.iU.set([u.x, u.y, u.z], i * 3); A.iV.set([v.x, v.y, v.z], i * 3); A.iCol.set([color.x, color.y, color.z, a], i * 4); A.iT.set([k, seed, pr, 0], i * 4); }
  bill(k, c, s, color, a, seed = 0, pr = 0, rot = 0) { const cs = Math.cos(rot) * s, sn = Math.sin(rot) * s, R = this.R, W = this.Up; this.raw(k, c, V(R.x * cs + W.x * sn, R.y * cs + W.y * sn, R.z * cs + W.z * sn), V(-R.x * sn + W.x * cs, -R.y * sn + W.y * cs, -R.z * sn + W.z * cs), color, a, seed, pr); }
  streak(k, a, b, w, color, al, seed = 0, pr = 0) { const c = a.clone().add(b).multiplyScalar(.5), d = b.clone().sub(a).multiplyScalar(.5), s = d.clone().cross(c.clone().sub(this.P)); if (s.lengthSq() < 1e-9) return; this.raw(k, c, s.setLength(w), d, color, al, seed, pr); }
  plane(k, c, n, s, color, a, seed = 0, pr = 0, roll = 0) { const r = Math.abs(n.y) > .95 ? V(1, 0, 0) : V(0, 1, 0), x = r.cross(n).normalize(), y = n.clone().cross(x).normalize(), cs = Math.cos(roll) * s, sn = Math.sin(roll) * s; this.raw(k, c, x.clone().multiplyScalar(cs).addScaledVector(y, sn), y.clone().multiplyScalar(cs).addScaledVector(x, -sn), color, a, seed, pr); }
  end() { const g = this.g; g.instanceCount = this.n; for (const k in this.a) { const b = g.attributes[k]; b.clearUpdateRanges(); b.addUpdateRange(0, this.n * b.itemSize); b.needsUpdate = true; } }
}
export class Ribbons { // camera-facing strips: trails, lightning, tethers
  constructor(nv = 16000) {
    this.nv = nv; this.p = new Float32Array(nv * 3); this.c = new Float32Array(nv * 4); this.u = new Float32Array(nv * 3); this.i = new Uint16Array(nv * 3); const g = this.g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(this.p, 3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('acol', new THREE.BufferAttribute(this.c, 4).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('uvk', new THREE.BufferAttribute(this.u, 3).setUsage(THREE.DynamicDrawUsage)); g.setIndex(new THREE.BufferAttribute(this.i, 1).setUsage(THREE.DynamicDrawUsage));
    this.mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.DoubleSide, ...blend, uniforms: { ...U, ...FXU },
      vertexShader: `in vec4 acol; in vec3 uvk; out vec4 vC; out vec3 vU,vW; uniform float uFlip; void main(){ vC=acol; vU=uvk; vec3 w=position; vW=w; w.y*=uFlip; gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); }`,
      fragmentShader: COMMON + SOFT + `in vec4 vC; in vec3 vU; layout(location=0) out vec4 o; void main(){ float q=abs(vU.y); vec3 c=vC.rgb; float a=vC.a; if(vU.z<.5){ float n=nz(vec2(vU.x*.5,vU.y*.12+.3)).g; a*=smoothstep(1.,.55,q+ (n-.5)*.9*vU.x); c=mix(c,vec3(1.25),smoothstep(.5,.0,q)*(1.-vU.x)*.7); } else { a*=exp(-q*q*9.)*.55+smoothstep(.24,.12,q)*1.1; c=mix(c,vec3(1.6),smoothstep(.24,.10,q)); } a*=vis(.015); o=vec4(c*a,0.); }` })); this.mesh.frustumCulled = false;
  }
  begin(cam) { this.v = this.k = 0; this.P = V().setFromMatrixPosition(cam.matrixWorld); }
  strip(pts, width, color, alpha, kind = 0) { const n = pts.length; if (n < 2 || this.v + n * 2 > this.nv) return; const s = this.v; for (let j = 0; j < n; j++) { const p = pts[j], t = (pts[j + 1] || p).clone().sub(pts[j - 1] || p), sd = t.cross(p.clone().sub(this.P)); const u = j / (n - 1); sd.lengthSq() > 1e-10 ? sd.setLength(typeof width === 'function' ? width(u) : width) : sd.set(0, 0, 0); const al = typeof alpha === 'function' ? alpha(u) : alpha; for (const q of [-1, 1]) { const v = this.v++; this.p.set([p.x + sd.x * q, p.y + sd.y * q, p.z + sd.z * q], v * 3); this.c.set([color.x, color.y, color.z, al], v * 4); this.u.set([u, q, kind], v * 3); } if (j < n - 1) { const a = s + j * 2; this.i.set([a, a + 1, a + 2, a + 1, a + 3, a + 2], this.k); this.k += 6; } } }
  bolt(a, b, seed, w, color, al, jag = .16, n = 12) { if (Math.min(a.distanceTo(this.P), b.distanceTo(this.P)) < 2.3) return; const d = b.clone().sub(a), L = d.length(), x = d.clone().cross(V(.31, .8, .5)).normalize(), y = d.clone().cross(x).normalize(), pts = []; for (let i = 0; i <= n; i++) { const u = i / n, e = Math.sin(u * Math.PI) ** .6 * L * jag; pts.push(a.clone().addScaledVector(d, u).addScaledVector(x, (hash(i + seed * 131, 1) - .5) * 2 * e).addScaledVector(y, (hash(i + seed * 131, 2) - .5) * 2 * e)); } this.strip(pts, u => w * (1 - .5 * u), color, al, 1); return pts; }
  end() { const g = this.g; for (const k in g.attributes) g.attributes[k].needsUpdate = true; g.index.needsUpdate = true; g.setDrawRange(0, this.k); }
}
export class Beam { // three nested tubes around a unit z-axis
  constructor(c, edge) {
    this.group = new THREE.Group(); const geo = new THREE.CylinderGeometry(1, 1, 1, 36, 60, true); geo.rotateX(Math.PI / 2); geo.translate(0, 0, .5); this.ms = [];
    for (let L = 0; L < 3; L++) { const m = new THREE.Mesh(geo, new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.FrontSide, ...blend, uniforms: { ...U, ...FXU, uC: { value: c }, uE: { value: edge }, uLay: { value: L }, uR: { value: 1 }, uLen: { value: 1 }, uA: { value: 1 }, uDirS: { value: 1 } },
        vertexShader: `uniform float uR,uLen,uTime,uFlip,uDirS; uniform int uLay; uniform sampler2D uNoise; out vec3 vW,vN; out vec2 vU; void main(){ vec3 p=position; float ang=atan(p.y,p.x); float z=p.z*uLen; vec2 q=vec2(ang/6.2832*2.,z*.05-uTime*1.9*uDirS); float n=textureLod(uNoise,q,0.).r-.5; float R=uR*(uLay==0?.52:uLay==1?1.+n*.55:1.9+n*.9); R*=smoothstep(-.02,.035,p.z+.006)*.72+.28; R*=1.+.05*sin(uTime*70.+z*.6); p.xy*=R; p.z=z; vec4 w=modelMatrix*vec4(p,1.); vW=w.xyz; vN=normalize(mat3(modelMatrix)*vec3(position.xy,0.)); vU=vec2(ang/6.2832,z); w.y*=uFlip; gl_Position=projectionMatrix*viewMatrix*w; }`,
        fragmentShader: COMMON + SOFT + `in vec3 vN; in vec2 vU; uniform vec3 uC,uE; uniform int uLay; uniform float uA,uDirS,uR; layout(location=0) out vec4 o; void main(){ vec3 vv=normalize(uCam-vW); vec3 N=normalize(vN); if(uFlip<0.) vv.y=-vv.y; float f=abs(dot(N,vv)); vec2 q=vec2(vU.x*3.,vU.y*.045-uTime*2.6*uDirS); float n=nz(q).r*.6+nz(q*vec2(2.,2.3)+.3).g*.4; vec3 c; float a,ad=0.;
          if(uLay==0){ c=mix(uC*1.5,uE*2.2,smoothstep(.25,.8,f)); a=smoothstep(.0,.35,f); ad=.95; } else if(uLay==1){ float st=smoothstep(.50,.56,n); c=mix(uC*.75,mix(uC,uE,.55)*1.25,st); a=smoothstep(.05,.45,f)*(.5+.5*st); ad=.62; } else { c=uC; a=pow(f,2.8)*.20*(.6+.8*n); }
          a*=uA*vis(.25); o=vec4(c*a,a*ad); }` })); m.frustumCulled = false; m.renderOrder = 3 - L; this.ms.push(m); this.group.add(m); }
  }
  set(a, b, r, al, dir = 1) { const d = b.clone().sub(a), L = d.length(); this.group.visible = al > .002 && L > .05; if (!this.group.visible) return; this.group.position.copy(a); this.group.quaternion.setFromUnitVectors(V(0, 0, 1), d.divideScalar(L)); this.group.updateMatrixWorld(true); for (const m of this.ms) { const u = m.material.uniforms; u.uR.value = r; u.uLen.value = L; u.uA.value = al; u.uDirS.value = dir; } }
}
