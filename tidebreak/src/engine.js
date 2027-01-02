// Render graph: reflection -> opaque G-buffer -> ink lines -> effects -> bloom -> lens/grade.
import { THREE, V } from './core.js';
import { U, COMMON } from './shaders.js';
import { FXU } from './fx.js';
const FSV = `out vec2 uv0; void main(){ uv0=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }`;
export class Engine {
  constructor(canvas, W, H) {
    this.r = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' }); this.r.outputColorSpace = THREE.LinearSRGBColorSpace; this.r.autoClear = false; this.r.setPixelRatio(1);
    this.cam = new THREE.PerspectiveCamera(40, W / H, .06, 1600); this.scene = new THREE.Scene(); this.fx = new THREE.Scene(); this.scene.matrixWorldAutoUpdate = true;
    this.fs = new THREE.Scene(); this.fsc = new THREE.Camera(); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); this.quad = new THREE.Mesh(g); this.quad.frustumCulled = false; this.fs.add(this.quad);
    const pass = (fs, u) => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: FSV, fragmentShader: 'precision highp float; precision highp sampler2D; in vec2 uv0; layout(location=0) out vec4 o;\n' + fs, uniforms: u, depthTest: false, depthWrite: false });
    const T = () => ({ value: null }), px = () => ({ value: new THREE.Vector2() });
    this.ink = pass(`uniform sampler2D uC,uGb; uniform vec2 uPx; void main(){ vec4 c=texture(uC,uv0), g=texture(uGb,uv0); float e=0.; float th=clamp(5.2/(g.z+.6),.75,2.1);
      vec2 D[4]=vec2[4](vec2(1.,0.),vec2(0.,1.),vec2(.7,.7),vec2(.7,-.7)); float mz=g.z; float id=g.w;
      for(int i=0;i<4;i++){ vec4 a=texture(uGb,uv0+D[i]*uPx*th), b=texture(uGb,uv0-D[i]*uPx*th); float m=max(max(a.w,b.w),g.w); if(m<1.5) continue; float lo=min(min(a.z,b.z),g.z);
        float dz=abs(a.z+b.z-2.*g.z)/(.022*lo+.012); float dn=length(a.xy-b.xy)*.62; float di=(abs(a.w-g.w)>.5||abs(b.w-g.w)>.5)?1.:0.; e=max(e,max(di,max(smoothstep(.9,1.8,dz),smoothstep(.62,.95,dn)*.75))); mz=min(mz,lo); }
      float far=smoothstep(95.,18.,mz); float lum=max(c.r,max(c.g,c.b)); o=vec4(mix(c.rgb,c.rgb*vec3(.055,.04,.075),e*far*(1.-smoothstep(1.1,2.2,lum))),1.); }`, { uC: T(), uGb: T(), uPx: px() });
    this.down = pass(`uniform sampler2D uC; uniform vec2 uPx; uniform float uTh; void main(){ vec3 s=texture(uC,uv0).rgb*.25; for(int i=0;i<4;i++){ vec2 d=vec2(i<2?-1.:1.,(i%2)==0?-1.:1.); s+=texture(uC,uv0+d*uPx).rgb*.1875; } if(uTh>0.){ s=min(s,vec3(5.)); float l=max(s.r,max(s.g,s.b)); s*=smoothstep(uTh,uTh*2.1,l); } o=vec4(s,1.); }`, { uC: T(), uPx: px(), uTh: { value: 0 } });
    this.up = pass(`uniform sampler2D uC,uB; uniform vec2 uPx; uniform float uK; void main(){ vec3 s=vec3(0.); for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++) s+=texture(uB,uv0+vec2(x,y)*uPx).rgb*(x==0?2.:1.)*(y==0?2.:1.)/16.; o=vec4(texture(uC,uv0).rgb+s*uK,1.); }`, { uC: T(), uB: T(), uPx: px(), uK: { value: 1 } });
    this.P = { uC: T(), uB: T(), uGb: T(), uHush: { value: 0 }, uNoise: U.uNoise, uTime: U.uTime, uPx: px(), uBlur: { value: new THREE.Vector4(.5, .5, 0, 0) }, uCA: { value: 0 }, uFlash: { value: new THREE.Vector4() }, uInk: { value: new THREE.Vector4() }, uLines: { value: new THREE.Vector4(.5, .5, 0, 0) }, uFade: { value: 0 }, uSat: { value: 1 }, uExp: { value: 1 }, uAsp: { value: W / H }, uTitle: T(), uTitleA: { value: new THREE.Vector4() } };
    this.final = pass(`uniform sampler2D uC,uB,uNoise,uTitle,uGb; uniform vec4 uBlur,uFlash,uInk,uLines,uTitleA; uniform vec2 uPx; uniform float uHush,uTime,uCA,uFade,uSat,uExp,uAsp;
      vec3 tone(vec3 x){ x=max(x*uExp,0.); float m=max(x.r,max(x.g,x.b))+1e-5; float k=1.-exp(-m*1.32); vec3 y=x/m; y=mix(y,vec3(1.),smoothstep(1.5,9.,m)*.9); return pow(y*k,vec3(1./2.2)); }
      vec3 fx(vec2 p){ vec3 m=texture(uC,p).rgb; vec3 n=texture(uC,p+vec2(0.,uPx.y)).rgb,s=texture(uC,p-vec2(0.,uPx.y)).rgb,e=texture(uC,p+vec2(uPx.x,0.)).rgb,w=texture(uC,p-vec2(uPx.x,0.)).rgb; const vec3 L=vec3(.3,.6,.1); float lm=dot(min(m,1.5),L),ln=dot(min(n,1.5),L),ls=dot(min(s,1.5),L),le=dot(min(e,1.5),L),lw=dot(min(w,1.5),L); float hi=max(lm,max(max(ln,ls),max(le,lw))),lo=min(lm,min(min(ln,ls),min(le,lw))); float k=smoothstep(.06,.28,(hi-lo)/(hi+.06)); return mix(m,(m*2.+n+s+e+w)/6.,k*.85); }
      void main(){ vec2 p=uv0; vec2 d=p-uBlur.xy; vec3 c=vec3(0.); float rad=length(d*vec2(uAsp,1.));
        if(uBlur.z>.0015){ float j=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584)))); for(int i=0;i<14;i++){ float k=(float(i)+j)/14.; c+=texture(uC,p-d*uBlur.z*k*smoothstep(.02,.5,rad)).rgb; } c/=14.; } else c=fx(p);
        vec2 ca=(p-.5)*(uCA+.0011); c.r=mix(c.r,texture(uC,p+ca).r,.9); c.b=mix(c.b,texture(uC,p-ca).b,.9);
        c+=min(texture(uB,p).rgb*.34,vec3(1.6)); vec3 y=tone(c);
        float lum=dot(y,vec3(.3,.59,.11)); y=mix(vec3(lum),y,uSat*1.10); y=mix(y,y*y*(3.-2.*y),.52); y+=vec3(.014,.004,.026)*(1.-lum);
        if(uLines.z>.003){ vec2 q=(p-uLines.xy)*vec2(uAsp,1.); float a=atan(q.y,q.x), r=length(q); float n=texture(uNoise,vec2(a*1.35,floor(uTime*24.)*.137)).a; float n2=texture(uNoise,vec2(a*4.1+.3,floor(uTime*24.)*.317)).a; float l=smoothstep(.66,.76,n*.6+n2*.45+smoothstep(.12,.95,r)*.16); y=mix(y,mix(vec3(1.),y*.2,step(.5,uLines.w)),l*uLines.z*smoothstep(.17,.48,r)); }
        float vg=1.-.42*pow(length((p-.5)*vec2(.95,1.12)),2.2); y*=vg;
        if(uHush>.001){ float hl=dot(y,vec3(.3,.59,.11)); vec3 hy=mix(vec3(hl)*vec3(.82,.92,1.05),y,.35); y=mix(y,hy*(1.-.75*smoothstep(.22,.62,length((p-.5)*vec2(.9,1.)))),uHush); }
        if(uInk.w>.5){ // impact frame: brush-ink silhouettes on bare paper
          vec4 G=texture(uGb,p); float fig=step(1.5,G.w)*step(G.w,3.5); float halo=0.; for(int i=0;i<12;i++){ float an=float(i)*.5236; float q=texture(uGb,p+vec2(cos(an),sin(an))*uPx*vec2(7.)*(1920.*uPx.y<1.5?1.:.5)).w; halo=max(halo,step(1.5,q)*step(q,3.5)); } vec2 q=(p-uBlur.xy)*vec2(uAsp,1.); float a=atan(q.y,q.x), r=length(q); float n=texture(uNoise,vec2(a*.9,.21)).a*.62+texture(uNoise,vec2(a*3.3,.63)).a*.42; float ray=smoothstep(.60,.63,n+smoothstep(.05,.9,r)*.20);
          float spk=pow(abs(cos(a*3.+.7)),9.)*.16+pow(abs(cos(a*5.+2.)),14.)*.09+texture(uNoise,vec2(a*2.1,.44)).a*.03; float st=step(r,spk+.012), st2=step(r,spk*.55+.004);
          vec3 paper=uInk.w>1.5?vec3(.03,.02,.05):uInk.rgb, inkc=uInk.w>1.5?uInk.rgb:vec3(.03,.018,.05), ac=uInk.w>1.5?vec3(.16,.85,.62):vec3(.95,.22,.12); vec3 k=mix(paper,inkc,ray); k=mix(k,ac,st); k=mix(k,paper,st2); k=mix(k,paper,halo); k=mix(k,inkc,fig); k=mix(k,paper,fig*step(.70,dot(G.xy,normalize(-q+1e-4)))*step(.02,r)); y=k; }
        y=mix(y,uFlash.rgb,uFlash.a); float gr=fract(sin(dot(floor(gl_FragCoord.xy/max(1.,1./(uPx.y*1920.))),vec2(12.9898,78.233))+fract(uTime*7.13)*91.7)*43758.5453)-.5; y+=gr*.022;
        vec4 tt=texture(uTitle,(p-vec2(.5,uTitleA.y))/vec2(1.,uTitleA.z)+.5); if(uTitleA.x>0.&&abs(p.y-uTitleA.y)<uTitleA.z*.5) y=mix(y,tt.rgb,tt.a*uTitleA.x);
        o=vec4(mix(y,vec3(.012,.008,.02),uFade),1.); }`, this.P);
    this.size(W, H);
  }
  size(W, H) {
    this.W = W; this.H = H; this.r.setSize(W, H, false); const rt = (w, h, o = {}) => new THREE.WebGLRenderTarget(Math.max(1, w | 0), Math.max(1, h | 0), { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false, ...o });
    for (const t of this.rts || []) t.dispose(); this.refl = rt(W / 2, H / 2, { depthBuffer: true }); this.gb = rt(W, H, { count: 2, depthBuffer: true }); this.gb.textures[1].minFilter = this.gb.textures[1].magFilter = THREE.NearestFilter; this.main = rt(W, H);
    this.bl = []; for (let i = 1; i <= 6; i++) this.bl.push(rt(W >> i, H >> i)); this.bu = this.bl.slice(0, 5).map((b, i) => rt(W >> (i + 1), H >> (i + 1))); this.rts = [this.refl, this.gb, this.main, ...this.bl, ...this.bu];
    this.cam.aspect = W / H; U.uRes.value.set(W, H); FXU.uFxRes.value.set(W, H); this.P.uPx.value.set(1 / W, 1 / H); this.ink.uniforms.uPx.value.set(1 / W, 1 / H).multiplyScalar(H / 1920);
    this.ink.uniforms.uPx.value.set(1 / W, 1 / H).multiplyScalar(Math.max(.6, H / 1920)); this.P.uAsp.value = W / H;
  }
  blit(m, t) { this.quad.material = m; this.r.setRenderTarget(t); this.r.render(this.fs, this.fsc); }
  render(water) {
    const r = this.r, c = this.cam; c.updateProjectionMatrix(); c.updateMatrixWorld(true); U.uCam.value.setFromMatrixPosition(c.matrixWorld);
    water.visible = false; U.uFlip.value = -1; FXU.uRef.value = 1; FXU.uG.value = null; U.uRefl.value = null; r.setRenderTarget(this.refl); r.clear(); r.render(this.scene, c); r.render(this.fx, c);
    water.visible = true; U.uFlip.value = 1; FXU.uRef.value = 0; U.uRefl.value = this.refl.texture; r.setRenderTarget(this.gb); r.clear(); r.render(this.scene, c);
    this.ink.uniforms.uC.value = this.gb.textures[0]; this.ink.uniforms.uGb.value = this.gb.textures[1]; this.blit(this.ink, this.main);
    FXU.uG.value = this.gb.textures[1]; r.setRenderTarget(this.main); r.render(this.fx, c);
    let s = this.main; this.bl.forEach((b, i) => { const u = this.down.uniforms; u.uC.value = s.texture; u.uPx.value.set(1 / s.width, 1 / s.height); u.uTh.value = i ? 0 : .9; this.blit(this.down, b); s = b; });
    for (let i = 4; i >= 0; i--) { const u = this.up.uniforms; u.uC.value = this.bl[i].texture; u.uB.value = s.texture; u.uPx.value.set(1 / s.width, 1 / s.height); u.uK.value = .74; this.blit(this.up, this.bu[i]); s = this.bu[i]; }
    this.P.uGb.value = this.gb.textures[1]; this.P.uC.value = this.main.texture; this.P.uB.value = s.texture; this.blit(this.final, null);
  }
}
