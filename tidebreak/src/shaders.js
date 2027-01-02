// Shared uniforms + toon material used by every opaque surface.
import { THREE, V, col, noiseTexture } from './core.js';
export const JADE = col('#2dffb0'), JADE_HI = col('#d6fff0'), EMBER = col('#ff3d22'), EMBER_HI = col('#ffe2c4');
const v4 = n => Array.from({ length: n }, () => new THREE.Vector4());
export const U = {
  uTime: { value: 0 }, uFlip: { value: 1 }, uCam: { value: V() }, uNoise: { value: noiseTexture() },
  uKey: { value: V(-.45, .62, .5).normalize() }, uKeyC: { value: V(1, 1, 1) }, uAmb: { value: V(.2, .2, .3) },
  uLP: { value: v4(5) }, uLC: { value: v4(5) }, uRip: { value: v4(14) }, uRipA: { value: v4(14) },
  uHole: { value: 0 }, uMoonDir: { value: V(-.22, .34, 1).normalize() }, uSkyGlow: { value: new THREE.Vector4() }, uSkyDir: { value: V(0, 1, 0) },
  uRefl: { value: null }, uRes: { value: new THREE.Vector2(1080, 1920) }, uDawn: { value: 0 }, uCalm: { value: 0 },
};
export const COMMON = /* glsl */`
precision highp float; precision highp sampler2D;
uniform float uTime,uFlip,uHole,uDawn,uCalm; uniform vec3 uCam,uKey,uKeyC,uAmb,uMoonDir,uSkyDir; uniform vec4 uSkyGlow;
uniform vec4 uLP[5],uLC[5]; uniform sampler2D uNoise;
float sat(float x){return clamp(x,0.,1.);}
vec4 nz(vec2 p){return texture(uNoise,p);}
vec3 fogCol(vec3 d){ float h=sat(d.y*2.2+.06);
  vec3 a=mix(vec3(.36,.115,.135),vec3(.42,.27,.24),uDawn), b=mix(vec3(.034,.022,.085),vec3(.06,.06,.17),uDawn);
  return mix(a,b,pow(h,.55)); }
vec3 applyFog(vec3 c,vec3 w){ vec3 d=w-uCam; float L=length(d); return mix(c,fogCol(d/L*vec3(1.,.5,1.)),1.-exp(-L*.0085)); }
`;
export const toonVS = /* glsl */`
in vec4 acol; in vec4 uvt; out vec3 vW,vN; out vec4 vC,vT; out vec3 vL; uniform float uFlip;
void main(){ vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; vN=normalize(mat3(modelMatrix)*normal); vC=acol; vT=uvt; vL=position;
 w.y*=uFlip; gl_Position=projectionMatrix*viewMatrix*w; }`;
export const toonFS = /* glsl */`${COMMON}
in vec3 vW,vN; in vec4 vC,vT; in vec3 vL; uniform float uId,uPower; uniform vec3 uGlow,uRimC; uniform sampler2D uFace; uniform float uExpr;
layout(location=0) out vec4 oC; layout(location=1) out vec4 oG;
void main(){
  if(uFlip<0.&&vW.y<0.) discard;
  vec3 N=normalize(vN), D=uCam-vW; float dist=length(D); vec3 Vv=D/dist; if(dot(N,Vv)<0.) N=-N;
  vec3 a=vC.rgb; float em=vC.a; vec3 emis=vec3(0.); float spec=0.; int ty=int(vT.z+.5); float u=vT.x,v=vT.y;
  if(ty==1){ // forearm tide-marks
    float l=abs(fract(v*3.+.16*sin(u*6.2832*2.+v*6.))-.5); float m=smoothstep(.085,.05,l)*smoothstep(.12,.2,v)*smoothstep(1.28,1.2,v);
    a=mix(a,vec3(.03,.3,.22),m*.85); emis+=uGlow*m*uPower*2.2;
  } else if(ty==2){ // cracked plate
    vec2 q=vec2(u*3.,v*1.7)+vT.w; float n=nz(q*.23).r+.5*nz(q*.61).g; float c=smoothstep(.055,.0,abs(n-.78));
    a*=.82+.36*step(.5,nz(q*.4).b); a=mix(a,vec3(.01),c*.8); emis+=uGlow*c*(.1+uPower*2.6); spec=.55;
  } else if(ty==3){ // braid plait
    float s=abs(fract(u*2.)-.5)*2.; float w=fract(v*13.+s*.55); a*=mix(.42,1.,smoothstep(.0,.2,w)*smoothstep(1.,.86,w));
  } else if(ty==4){ // painted face, planar projected
    vec2 f=vec2(vL.x/.215+.5,(vL.y+.118)/.236); if(vL.z>.012&&f.x>0.&&f.x<1.&&f.y>0.&&f.y<1.){ vec4 t=texture(uFace,vec2((f.x+uExpr)/5.,f.y)); vec3 tl=pow(min(t.rgb/max(t.a,.02),1.),vec3(2.2));
      a=mix(a,tl,t.a); float eye=smoothstep(.25,.6,tl.g-tl.r)*t.a; emis+=uGlow*eye*(.35+uPower*3.); }
  } else if(ty==5){ // coat torso: open collar over wrap
    float f=abs(u-.25)*6.2832; float open=.06+max(0.,v-.36)*1.15; float trim=smoothstep(open+.13,open+.11,f);
    if(f<open){ a=vec3(.60,.52,.41); a*=.72+.28*smoothstep(.1,.25,abs(fract(v*17.+u*9.)-.5)); } else a=mix(a,vec3(.72,.60,.42),trim);
  } else if(ty==6){ // torn cape
    float n=nz(vec2(u*1.9,v*.35+.2)).r*.75+nz(vec2(u*6.,v*1.2)).g*.25; if(v>1.-n*.62+.07) discard; float e=smoothstep(.07,.0,1.-n*.62+.07-v);
    a*=.68+.5*nz(vec2(u*2.,v*.5)).b; a=mix(a,a*.25,e*.7); emis+=uGlow*e*uPower*1.5;
  } else if(ty==7){ // coat-tail with hem line and tide motif
    float h=smoothstep(.055,.045,min(u,1.-u))+smoothstep(.93,.945,v); a=mix(a,vec3(.72,.60,.42),sat(h));
    float w=abs(v-.74-.045*sin(u*18.85)); a=mix(a,vec3(.05,.42,.34),smoothstep(.022,.014,w)); emis+=uGlow*smoothstep(.022,.014,w)*uPower*1.6;
  } else if(ty==8){ // blank bone mask, one vertical slit, hairline cracks with power
    float s=smoothstep(.0105,.007,abs(vL.x+.004*sin(vL.y*60.)))*smoothstep(-.085,-.06,vL.y)*smoothstep(.09,.07,vL.y)*step(.02,vL.z);
    float n=nz(vL.xy*3.3+.37).r+.5*nz(vL.xy*9.).g; float c=smoothstep(.03,.0,abs(n-.74))*smoothstep(.25,1.,uPower);
    a*=.9+.1*nz(vL.xy*5.).r; a=mix(a,vec3(.02),max(s,c)); emis+=uGlow*(s*(.9+2.6*uPower)+c*2.2*uPower); spec=.25;
  } else if(ty==9){ spec=1.; } else if(ty==10){ emis+=a*em*uPower; }
  else if(ty==11){ // standing stone with carved band
    float n=nz(vW.xz*.11+vW.y*.13).r*.6+nz(vW.xy*.31).g*.4; a*=.55+.9*n; float b=smoothstep(.06,.04,abs(vT.y-.5)-.17)*vT.w;
    float g=smoothstep(.1,.06,abs(fract(u*40.)-.5)-.12*step(.4,fract(u*13.)))*b; a*=1.-.45*g; emis+=uGlow*g*uPower; a=mix(a,a*.35,smoothstep(.9,.1,vW.y)); spec=.2;
  }
  float nl=dot(N,uKey); float b1=smoothstep(-.02,.03,nl), b2=smoothstep(.5,.55,nl);
  vec3 c=a*(uAmb*(.75+.35*N.y)+uKeyC*(b1*.62+b2*.38));
  float fr=1.-max(0.,dot(N,Vv));
  c+=uRimC*smoothstep(.60,.68,fr)*(.25+.75*sat(dot(N,vec3(0.,.5,0.))+dot(N,-uKey)*.5+.35))*(.10+a);
  vec3 H=normalize(uKey+Vv); c+=spec*uKeyC*smoothstep(.93,.95,dot(N,H))*.55;
  for(int i=0;i<5;i++){ vec3 L=uLP[i].xyz-vW; float d2=dot(L,L); float at=uLC[i].a/(1.+d2*uLP[i].w); if(at<.004) continue;
    float k=dot(N,L/sqrt(d2)); c+=uLC[i].rgb*at*(a+.03)*(smoothstep(-.05,.02,k)*.55+smoothstep(.42,.48,k)*.6);
    c+=uLC[i].rgb*min(at,1.5)*.25*smoothstep(.62,.72,fr)*smoothstep(-.3,.3,k); }
  c=applyFog(c,vW)+emis;
  oC=vec4(c,1.); oG=vec4(N.xy,dist,uId);
}`;
export const toon = (o = {}) => new THREE.ShaderMaterial({
  glslVersion: THREE.GLSL3, side: THREE.DoubleSide, vertexShader: toonVS, fragmentShader: toonFS,
  uniforms: { ...U, uId: { value: o.id || 1 }, uPower: { value: 0 }, uGlow: { value: o.glow || V() }, uRimC: { value: o.rim || V(.5, .5, .8) }, uFace: { value: o.face || null }, uExpr: { value: 0 } },
});
