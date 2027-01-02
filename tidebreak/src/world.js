// Setting: a flooded plain of ruined ring-gates under a shattered moon.
import { THREE, V, col, hash, lerp, clamp, EASE } from './core.js';
import { U, COMMON, toon, JADE } from './shaders.js';
const mat = (vs, fs, o = {}) => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.DoubleSide, vertexShader: vs, fragmentShader: COMMON + fs, uniforms: { ...U, ...(o.u || {}) }, ...(o.m || {}) });
export const SKY = /* glsl */`
float disc(vec2 p,float r,float e){ return smoothstep(r+e,r-e,length(p)); }
vec3 sky(vec3 d){
  vec3 c=fogCol(d); float az=atan(d.x,d.z), y=d.y;
  // stars
  vec2 sp=vec2(az*9.,asin(clamp(y,-1.,1.))*11.); vec2 sc=sp*5.5, si=floor(sc); vec3 sh=fract(sin(vec3(dot(si,vec2(127.1,311.7)),dot(si,vec2(269.5,183.3)),dot(si,vec2(419.2,371.9))))*43758.5453); float st=step(.86,sh.z)*smoothstep(.075+.07*sh.x,.0,length(fract(sc)-.2-.6*sh.xy))*(.5+sh.y)*(.8+.2*sin(uTime*3.+sh.x*40.))*1.5; c+=vec3(.8,.85,1.)*st*sat(y*2.2)*(.9+uDawn*.6);
  // aurora curtains
  float cur=nz(vec2(az*.42+uTime*.004,.13)).r; float band=smoothstep(.0,.09,y-.24-cur*.34)*smoothstep(.55,.12,y-.24-cur*.34); float ray=.45+.55*nz(vec2(az*3.1+cur*2.,uTime*.011)).g;
  c+=mix(vec3(.03,.30,.23),vec3(.22,.08,.34),sat((y-.3)*1.7))*band*ray*(.16+.55*uDawn);
  // shattered moon
  vec3 m=uMoonDir, mx=normalize(cross(vec3(0.,1.,0.),m)), my=cross(m,mx); float fw=dot(d,m);
  if(fw>0.){ vec2 q=vec2(dot(d,mx),dot(d,my))/fw; float R=.135; float ang=atan(q.y,q.x), L=length(q);
    float cut=smoothstep(.004,-.004,q.x*.72+q.y*.55-.062-.035*(nz(q*3.1).r-.5)); float body=disc(q,R,.0022)*cut;
    vec2 q2=q-vec2(.032,.026); float cut2=smoothstep(-.004,.004,q.x*.72+q.y*.55-.066-.035*(nz(q*3.1).r-.5)); body=max(body,disc(q2,R,.0022)*cut2*smoothstep(.46,.5,nz(q*2.7+.3).g+.13));
    float cr=nz(q*2.3+.1).r*.6+nz(q*6.).g*.4; vec3 mc=mix(vec3(.40,.29,.33),vec3(.98,.84,.74),smoothstep(.36,.64,cr)); mc*=.78+.35*sat(1.-length(q-vec2(-.03,.05))/.2); c=mix(c,mc,body);
    float ring=smoothstep(.02,.0,abs(length(q*mat2(.94,.34,-.34,.94)*vec2(1.,4.6))-.255)-.012); float bits=step(.60,nz(vec2(ang*2.2,L*6.)).a*.6+nz(vec2(ang*7.,.3)).a*.5); c+=vec3(.75,.62,.60)*ring*bits*(1.-body)*.75;
    c+=vec3(.42,.25,.26)*exp(-L*7.)*.42; }
  // cloud deck, torn open by uHole
  if(y>.015){ vec2 p=d.xz/(y+.12); float n=nz(p*.052+vec2(uTime*.0012,0.)).r*.62+nz(p*.17-vec2(uTime*.002,0.)).g*.38; float cov=smoothstep(.47,.72,n+.05)*smoothstep(.02,.16,y);
    vec2 hp=uSkyDir.xz/(max(uSkyDir.y,.05)+.12); float hd=length(p-hp); float hole=smoothstep(uHole*1.0,uHole*1.32+.001,hd+.35*(nz(p*.11).b-.5)*min(uHole,1.)); cov*=mix(1.,hole,step(.001,uHole));
    float lit=smoothstep(.0,.25,n-nz(p*.052+vec2(uTime*.0012,0.)+uMoonDir.xz*.025).r*.62-.19); vec3 cc=mix(vec3(.055,.03,.085),vec3(.44,.21,.235),lit*.8); cc+=uSkyGlow.rgb*uSkyGlow.a*exp(-hd*hd*.16)*1.6;
    float rim=uHole>.001?exp(-abs(hd-uHole*1.22)*3.2)*uSkyGlow.a:0.; c=mix(c,cc+uSkyGlow.rgb*rim,cov*.9); }
  // far ridges
  float r1=.028+.05*nz(vec2(az*.19,.37)).r+.018*nz(vec2(az*1.3,.7)).g, r2=.008+.035*nz(vec2(az*.31+.4,.81)).b;
  c=mix(c,fogCol(vec3(0.,.05,1.))*.50,smoothstep(.0022,-.0022,abs(y)-r1)); c=mix(c,fogCol(vec3(0.,.02,1.))*.72,smoothstep(.0022,-.0022,abs(y)-r2));
  c+=uSkyGlow.rgb*uSkyGlow.a*pow(sat(dot(d,uSkyDir)),6.)*.35;
  return c; }
`;
const VS = /* glsl */`out vec3 vW; uniform float uFlip; void main(){ vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; w.y*=uFlip; gl_Position=projectionMatrix*viewMatrix*w; }`;
export function buildWorld() {
  const g = new THREE.Group();
  const sky = new THREE.Mesh(new THREE.SphereGeometry(900, 24, 16), mat(VS, SKY + `in vec3 vW; layout(location=0) out vec4 oC; layout(location=1) out vec4 oG; void main(){ vec3 d=normalize(vW); oC=vec4(sky(d),1.); oG=vec4(0.,0.,800.,0.); }`, { m: { depthWrite: false } }));
  sky.renderOrder = -10; sky.frustumCulled = false; g.add(sky);
  const water = new THREE.Mesh(new THREE.PlaneGeometry(1700, 1700), mat(VS, `
in vec3 vW; uniform sampler2D uRefl; uniform vec2 uRes; uniform vec4 uRip[14],uRipA[14]; layout(location=0) out vec4 oC; layout(location=1) out vec4 oG;
void main(){ vec3 D=vW-uCam; float L=length(D); vec3 d=D/L; vec2 p=vW.xz; float calm=mix(1.,.28,uCalm);
  float fade=1./(1.+L*.045); vec2 g1=nz(p*.045+vec2(uTime*.010,uTime*.006)).rg-.5, g2=nz(p*.19-vec2(uTime*.021,uTime*.013)).gb-.5; vec2 n=(g1*.10+g2*.085)*fade*calm; float foam=0.;
  for(int i=0;i<14;i++){ float A=uRip[i].w; if(A<=0.) continue; vec2 q=p-uRip[i].xy; float r=length(q)+1e-4, age=uRip[i].z, sp=uRipA[i].x, w=uRipA[i].y; float fr=age*sp; float e=exp(-age*uRipA[i].z);
    float x=(r-fr)/w; float wv=sin(x*3.1416)*exp(-x*x*.5)*e*A; float tail=sin(r/w*3.1416*.9-age*9.)*exp(-r/(fr*.45+.1))*smoothstep(fr,fr*.6,r)*e*A*.35; n+=q/r*(wv+tail)*.34; foam+=smoothstep(.25,.9,abs(wv)*(.6+.9*mix(nz(p*.35).a,.5,smoothstep(25.,70.,L))))*min(A,1.); }
  vec2 uv=gl_FragCoord.xy/uRes; vec2 off=n*vec2(.55,1.15)*(.35+.65*smoothstep(0.,6.,L)); vec3 rf=texture(uRefl,clamp(uv+off,.002,.998)).rgb;
  vec3 N=normalize(vec3(n.x*2.2,1.,n.y*2.2)); float f=.05+.95*pow(1.-max(0.,dot(-d,N)),4.2); f=max(f,.30);
  vec3 deep=mix(vec3(.012,.020,.055),vec3(.02,.05,.10),uDawn); vec3 c=mix(deep,rf*vec3(.86,.90,1.),f);
  for(int i=0;i<5;i++){ vec3 l=uLP[i].xyz-vW; float d2=dot(l,l); float at=uLC[i].a/(1.+d2*uLP[i].w*.8); vec3 H=normalize(l/sqrt(d2)-d); float s=smoothstep(.90,.985,dot(H,normalize(vec3(n.x*5.,1.,n.y*5.)))); c+=uLC[i].rgb*at*(.035+s*.32); }
  c=mix(c,vec3(.80,.82,.95)*(.5+.5*uKeyC),sat(foam)*.55); c=mix(c,rf,smoothstep(120.,420.,L)*.85);
  oC=vec4(c,1.); oG=vec4(N.xz,L,1.); }`));
  water.rotation.x = -Math.PI / 2; water.frustumCulled = false; g.add(water);
  // ring gates
  const stoneM = toon({ id: 4, glow: JADE, rim: V(.5, .35, .5) }); const stones = [];
  const block = (R, a0, a1, w, d, seed) => { // one voussoir of a ring, chipped edges
    const n = Math.max(2, Math.round((a1 - a0) / .09)), pos = [], uvt = [], P = (i, k) => { const a = lerp(a0, a1, i / n), c = [[-1, -1], [1, -1], [1, 1], [-1, 1]][k]; const j = (s) => (hash(seed * 97 + i * 7 + k, s) - .5) * w * .13; const r = R + c[0] * w * .5 + j(1); return V(Math.cos(a) * r, Math.sin(a) * r, c[1] * d * .5 + j(2)); };
    const tri = (a, b, c, ua, ub, uc) => { for (const [p, u] of [[a, ua], [b, ub], [c, uc]]) { pos.push(p.x, p.y, p.z); uvt.push(u[0], u[1], 11, u[2]); } };
    for (let i = 0; i < n; i++) for (let k = 0; k < 4; k++) { const a = P(i, k), b = P(i + 1, k), c = P(i + 1, (k + 1) % 4), e = P(i, (k + 1) % 4), u0 = lerp(a0, a1, i / n), u1 = lerp(a0, a1, (i + 1) / n), f = k % 2 === 0 ? 1 : 0; tri(a, b, c, [u0, 0, f], [u1, 0, f], [u1, 1, f]); tri(a, c, e, [u0, 0, f], [u1, 1, f], [u0, 1, f]); }
    for (const i of [0, n]) { const a = P(i, 0), b = P(i, 1), c = P(i, 2), e = P(i, 3); tri(a, b, c, [0, 0, 0], [0, 0, 0], [0, 0, 0]); tri(a, c, e, [0, 0, 0], [0, 0, 0], [0, 0, 0]); }
    const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); G.setAttribute('uvt', new THREE.Float32BufferAttribute(uvt, 4)); const cc = new Float32Array(pos.length / 3 * 4); const s = col('#6d5a72'); for (let i = 0; i < cc.length; i += 4) cc.set([s.x, s.y, s.z, 0], i); G.setAttribute('acol', new THREE.BufferAttribute(cc, 4)); G.computeVertexNormals(); return G; };
  const gate = (x, z, R, yaw, sink, gaps, seed, tilt = 0) => { const n = Math.round(R * 2.2) + 7; for (let i = 0; i < n; i++) { if (gaps(i / n, i)) continue; const a0 = i / n * Math.PI * 2 + .012, a1 = (i + 1) / n * Math.PI * 2 - .012; const m = new THREE.Mesh(block(R, a0, a1, R * .2 * (.9 + .2 * hash(i, seed)), R * .17, seed * 50 + i), stoneM); m.rotation.set(tilt, yaw, 0, 'YXZ'); m.position.set(x, R * sink, z); m.updateMatrixWorld(); g.add(m); stones.push(m); } };
  gate(3, 74, 27, .1, .42, u => (u > .09 && u < .19), 1);
  gate(-27, 30, 10, .8, .55, u => (u > .28 && u < .36), 2, .08); gate(30, 24, 12, -.7, .35, u => u > .1 && u < .28, 3, -.1); gate(-36, -18, 14, 1.5, .5, u => u > .16 && u < .2, 4);
  gate(33, -26, 11, -1.1, .6, u => u > .3 && u < .42, 5, .12); gate(-8, -62, 20, .2, .45, u => u > .2 && u < .31, 6); gate(15, 46, 6, .5, .2, u => u > .05 && u < .2, 7, .3); gate(-16, 52, 7, -.3, .3, u => u > .31 && u < .46, 8, -.2);
  // the gate Iren is thrown through: its blocks are animated individually
  const brk = [], bR = 4.6, bn = 18, BP = V(-15, 1.9, -4.6); for (let i = 0; i < bn; i++) { const a0 = i / bn * Math.PI * 2 + .012, a1 = (i + 1) / bn * Math.PI * 2 - .012, am = (a0 + a1) / 2, c = V(Math.cos(am) * bR, Math.sin(am) * bR, 0), G = block(bR, a0, a1, .95, .85, 900 + i); G.translate(-c.x, -c.y, 0); const m = new THREE.Mesh(G, stoneM); m.frustumCulled = false; g.add(m); brk.push({ m, c, am }); }
  const BY = Math.PI / 2;
  const breakGate = (t, T) => { for (const [i, b] of brk.entries()) { const a = Math.max(0, t - T - .02 * hash(i, 4)), h = s => hash(i, s) - .5, home = b.c.clone().applyAxisAngle(V(0, 1, 0), BY).add(BP); const near = Math.exp(-home.distanceToSquared(V(-15, 1.3, 0)) * .035);
      if (a <= 0) { b.m.position.copy(home); b.m.rotation.set(0, BY, 0); } else { const k = lerp(.25, 1, near), dr = (1 - Math.exp(-a * .9)) / .9, v = V(-9 * k - 5 * hash(i, 5) * k, 3.5 + 6 * hash(i, 6) * k, -(.15 + hash(i, 7)) * 8 * k); const y = home.y + v.y * dr - 5.2 * a * a, rest = -.35 - .35 * hash(i, 8); const st = y < rest ? 1 : 0; let tt = a; if (st) { let lo = 0, hi = a; for (let q = 0; q < 14; q++) { const md = (lo + hi) / 2; (home.y + v.y * (1 - Math.exp(-md * .9)) / .9 - 5.2 * md * md < rest && md > .05) ? hi = md : lo = md; } tt = hi; }
        const d2 = (1 - Math.exp(-tt * .9)) / .9; b.m.position.set(home.x + v.x * d2, Math.max(y, rest), home.z + v.z * d2); b.m.rotation.set(h(9) * tt * 7, BY + h(10) * tt * 7, h(11) * tt * 8); } b.m.updateMatrixWorld(); } };
  // flying rubble, instanced
  const rg = new THREE.IcosahedronGeometry(1, 0).toNonIndexed(); { const p = rg.attributes.position; for (let i = 0; i < p.count; i++) { const k = Math.round(p.getX(i) * 50) * 7 + Math.round(p.getY(i) * 50) * 13 + Math.round(p.getZ(i) * 50) * 29, s = .7 + .6 * hash(k, 1); p.setXYZ(i, p.getX(i) * s, p.getY(i) * s * .8, p.getZ(i) * s); } rg.computeVertexNormals(); const c = new Float32Array(p.count * 4), u = new Float32Array(p.count * 4), s = col('#5d4c62'); for (let i = 0; i < p.count; i++) c.set([s.x, s.y, s.z, 0], i * 4); rg.setAttribute('acol', new THREE.BufferAttribute(c, 4)); rg.setAttribute('uvt', new THREE.BufferAttribute(u, 4)); }
  const rocks = Array.from({ length: 90 }, () => { const m = new THREE.Mesh(rg, stoneM); m.visible = false; m.frustumCulled = false; g.add(m); return m; });
  return { group: g, water, sky, stoneM, breakGate, rocks, BP };
}
