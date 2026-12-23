// Renders one moment of the 2D scene in several drawing styles by swapping its drawing primitives.
//   node styles2d.js outdir [style,style]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const T = 1.86;
const base = fs.readFileSync(path.join(__dirname, '../scene.js'), 'utf8').replace("const INK = '#2b2440'", 'var INK = \'#2b2440\'');
const sub = (s, a, b) => { if (!s.includes(a)) throw Error('missing: ' + a); return s.replace(a, b); };
const noBeads = s => sub(s, 'for (const [q, w, u] of beads) if (u > .1) circle(c, ...q, w + 3, INK);', '');

// outline-only drawing, shared by neon and blueprint: shapes are filled dark so hidden lines stay hidden
const wire = (dark, glow, pick) => `
  const DARK='${dark}', GLOW=${glow}, pick=${pick};
  const lg0=lg; lg=(c,a,b,d,e,s)=>{const g=lg0(c,a,b,d,e,s); g._c=s[Math.floor(s.length/2)][1]; return g;};
  const on=(c,col)=>{c.strokeStyle=col;c.shadowColor=col;c.shadowBlur=GLOW;};
  const off=c=>{c.shadowBlur=0;};
  ink=(c,f,lw=5)=>{const col=pick(f&&f._c||f||'#fff'); if(lw||f){c.fillStyle=DARK;c.fill();} c.lineJoin=c.lineCap='round';
    if(lw){c.lineWidth=GLOW?4.5:2.6;on(c,col);c.stroke();if(GLOW)c.stroke();off(c);} };
  line=(c,p,col,w,o=0)=>{c.lineCap=c.lineJoin='round';const d=()=>{c.beginPath();p.forEach((q,i)=>i?c.lineTo(...q):c.moveTo(...q));};
    d(); if(o){on(c,pick(col));c.lineWidth=w+o*2;c.stroke();off(c);d();c.strokeStyle=DARK;c.lineWidth=w+o*2-(GLOW?8:5);c.stroke();}
    else{on(c,pick(col));c.lineWidth=Math.min(w,GLOW?4:2);c.stroke();off(c);} };
  wheel=(c,[x,y],t)=>{const col=pick('#ff4fd8');for(const r of [R,R-30]){c.beginPath();c.arc(x,y,r,0,TAU);on(c,col);c.lineWidth=GLOW?5:2.6;c.stroke();if(GLOW)c.stroke();off(c);}
    for(let i=0;i<18;i++){const q=t*WHEEL_HZ*TAU+i*TAU/18;line(c,[[x+Math.cos(q+1.2)*14,y+Math.sin(q+1.2)*14],[x+Math.cos(q)*(R-34),y+Math.sin(q)*(R-34)]],pick('#7a5cff'),2);} };
  fender=(c,[x,y],a,b)=>{c.beginPath();c.arc(x,y,R+24,a,b);c.arc(x,y,R+8,b,a,true);c.closePath();ink(c,TEAL,5);};
`;
const wireNeck = (s, dark, col, blur) => sub(sub(s, 'circle(c, ...q, w + 3, INK);', `{c.shadowColor='${col}';c.shadowBlur=${blur};c.fillStyle='${col}';c.beginPath();c.arc(...q,w+2.5,0,TAU);c.fill();c.shadowBlur=0;}`),
  "circle(c, ...q, w - 3, '#fbf4ee')", `{c.fillStyle='${dark}';c.beginPath();c.arc(...q,w-2,0,TAU);c.fill();}`);
const fork = (s, dark) => sub(s, 'c.lineWidth = 16; c.strokeStyle = TEAL', `c.lineWidth = 19; c.strokeStyle = '${dark}'`);
const character = `
  legs(c,t,true);crank(c,t,true);wheel(c,REAR,t);wheel(c,FRONT,t);wing(c,t,true);
  fender(c,REAR,Math.PI*.98,Math.PI*1.82);fender(c,FRONT,Math.PI*1.22,Math.PI*1.86);frame(c,t);crank(c,t,false);legs(c,t,false);body(c,t);
  handlebars(c);basket(c,t);neckAndScarf(c,t);wing(c,t,false);bell(c,t);head(c,t);
  const f0=fishFlight(t),f1=fishFlight(t+.02);fish(c,...f0,Math.atan2(f1[1]-f0[1],f1[0]-f0[0]),.3);`;

const styles = {
  cartoon: { src: base },
  plain: { src: noBeads(base), js: `const i0=ink;ink=(c,f,lw)=>f&&i0(c,f,0);const l0=line;line=(c,p,col,w)=>l0(c,p,col,w,0);` },
  mask: { src: base, draw: `const t=T;c.translate(1080,520);const z=1+.065*pulse(t,1.2,2.15,2.9,3.9);c.scale(z,z);c.translate(-1080,-520);${character}` },
  flat: { src: noBeads(base), js: `const i0=ink;ink=(c,f,lw)=>f&&i0(c,f,0);const l0=line;line=(c,p,col,w)=>l0(c,p,col,w,0);INK='#23395b';`,
    draw: `const t=T;c.fillStyle='#ffb5a0';c.fillRect(0,0,W,H);circle(c,1010,520,470,'#ff8c7a');circle(c,1010,520,350,'#ff7a6b');
      for(const [x,y,s] of [[250,250,1],[1640,330,1.25],[330,560,.7]]){c.fillStyle='#ffd9cc';c.beginPath();c.roundRect(x-120*s,y,240*s,44*s,22*s);c.roundRect(x-60*s,y-34*s,130*s,60*s,30*s);c.fill();}
      c.fillStyle='#23395b';c.fillRect(0,GROUND,W,H);c.fillStyle='#ffb5a0';for(let x=90;x<W;x+=300)c.fillRect(x,1000,150,12);${character}` },
  paper: { src: sub(noBeads(base), "[9, 'rgba(226,130,150,.55)'], ", ''), js: `
      const sh=(c,b,y,a=.42)=>{c.shadowColor='rgba(40,15,45,'+a+')';c.shadowBlur=b;c.shadowOffsetX=y*.6;c.shadowOffsetY=y;}, no=c=>{c.shadowColor='transparent';c.shadowBlur=c.shadowOffsetX=c.shadowOffsetY=0;};
      ink=(c,f,lw=5)=>{if(!f)return;c.fillStyle=f;if(lw)sh(c,9,6);c.fill();no(c);if(lw){c.lineWidth=2;c.strokeStyle='rgba(255,255,255,.55)';c.stroke();}};
      line=(c,p,col,w,o=0)=>{const d=()=>{c.beginPath();p.forEach((q,i)=>i?c.lineTo(...q):c.moveTo(...q));c.lineCap=c.lineJoin='round';c.lineWidth=w+o;c.strokeStyle=col;};d();if(o)sh(c,8,5);c.stroke();no(c);};
      const layer=(n,b,y,a)=>{const f=globalThis[n];globalThis[n]=(c,...r)=>{const k=document.createElement('canvas');k.width=W;k.height=H;const x=k.getContext('2d');x.setTransform(c.getTransform());f(x,...r);c.save();c.resetTransform();sh(c,b,y,a);c.drawImage(k,0,0);c.restore();};};
      layer('seaAndFar',22,-10);layer('midground',22,-12);layer('road',22,-10);layer('foreground',18,-8);layer('wheel',12,8);layer('neckAndScarf',13,7,.3);layer('head',14,9);layer('body',14,9);effects=()=>{};
      const cloud=(c,x,y,s)=>{c.beginPath();c.roundRect(x-120*s,y-12*s,250*s,46*s,23*s);c.fillStyle='#fff3ea';const u=new Path2D();u.roundRect(x-120*s,y-12*s,250*s,46*s,23*s);const a=(X,Y,r)=>{const p=new Path2D();p.arc(x+X*s,y+Y*s,r*s,0,TAU);u.addPath(p);};a(-45,-8,40);a(20,-26,58);a(75,-4,34);sh(c,16,10);c.fill(u);no(c);};
      sky=(c)=>{c.fillStyle='#3f5fa8';c.fillRect(0,0,W,700);[['#5b6fb8',1180],['#8482c6',960],['#b58cc0',760],['#e59aa8',570],['#f9b795',400],['#ffd59a',250]].forEach(([k,r])=>{sh(c,24,0,.5);circle(c,1500,430,r,k);no(c);});sh(c,16,4);circle(c,1500,430,105,'#fff3c4');no(c);cloud(c,300,170,1.15);cloud(c,900,330,.7);cloud(c,1720,190,1);};` },
  vintage: { src: sub(base, 'circle(c, 13 + lx, -11 + ly, 8.5, INK); circle(c, 16 + lx, -14 + ly, 3, \'#fff\');',
      `c.beginPath();c.moveTo(13+lx,-11+ly);c.arc(13+lx,-11+ly,12,-.1,TAU-.9);c.closePath();c.fillStyle=INK;c.fill();`), js: `INK='#0a0a0a';` },
  neon: { src: fork(wireNeck(base, '#0b0620', '#ffffff', 22), '#0b0620'), js: `INK='#19ffe0';` + wire('#0b0620', 26, `f=>({'#2b2440':'#7a5cff','#4a4264':'#7a5cff','#39324f':'#7a5cff','#1fae9f':'#19ffe0','#8ce6d2':'#19ffe0','#e54b55':'#ff2e63','#b83246':'#ff2e63','#5d5175':'#7a5cff','#4a3f5e':'#7a5cff','#8a4b35':'#ff8a3c','#c8894e':'#ffb13d','#a86b3a':'#ffb13d','#2f6fb3':'#2e9bff','#6b5878':'#7a5cff'}[f]||f)`),
    draw: `const t=T;c.fillStyle='#0b0620';c.fillRect(0,0,W,H);
      const g=c.createLinearGradient(0,150,0,700);g.addColorStop(0,'#ffd23f');g.addColorStop(1,'#ff2e88');c.save();c.beginPath();c.arc(1480,470,250,0,TAU);c.clip();c.globalAlpha=.8;c.fillStyle=g;
      for(let i=0;i<14;i++)c.fillRect(1200,210+i*38,600,38-i*2.3);c.restore();
      c.strokeStyle='#8a2be2';c.shadowColor='#c04cff';c.shadowBlur=14;c.lineWidth=2.5;c.fillStyle='#0b0620';c.fillRect(0,690,W,400);
      for(let i=-24;i<=24;i++){c.beginPath();c.moveTo(960+i*60,690);c.lineTo(960+i*330,H);c.stroke();}for(let i=0;i<11;i++){const y=690+390*(i/10)**2;c.beginPath();c.moveTo(0,y);c.lineTo(W,y);c.stroke();}c.shadowBlur=0;${character}` },
  blueprint: { src: fork(wireNeck(base, '#123f7c', '#e8f2ff', 0), '#123f7c'), js: `INK='#e8f2ff';` + wire('#123f7c', 0, `f=>'#e8f2ff'`),
    draw: `const t=T;c.fillStyle='#123f7c';c.fillRect(0,0,W,H);for(let i=0;i<W;i+=30){c.fillStyle=i%150?'rgba(255,255,255,.06)':'rgba(255,255,255,.17)';c.fillRect(i,0,1.5,H);c.fillRect(0,i,W,1.5);}
      c.strokeStyle='#e8f2ff';c.lineWidth=3;c.strokeRect(36,36,W-72,H-72);${character}
      c.fillStyle=c.strokeStyle='#cfe3ff';c.lineWidth=2;c.font='24px "DejaVu Sans Mono",monospace';
      const dim=(x0,y0,x1,y1,s,tx,ty)=>{c.beginPath();c.moveTo(x0,y0);c.lineTo(x1,y1);const a=Math.atan2(y1-y0,x1-x0);for(const [x,y,k] of [[x0,y0,0],[x1,y1,Math.PI]])for(const q of [.4,-.4]){c.moveTo(x,y);c.lineTo(x+Math.cos(a+k+q)*18,y+Math.sin(a+k+q)*18);}c.stroke();c.fillText(s,tx,ty);};
      dim(690,975,1270,975,'WHEELBASE 1120 mm',850,1008);dim(480,610,480,930,'660 mm',362,780);
      const note=(x,y,a,b,s)=>{c.beginPath();c.arc(x,y,5,0,TAU);c.moveTo(x,y);c.lineTo(a,b);c.lineTo(a+(a>x?40:-40),b);c.stroke();c.textAlign=a>x?'left':'right';c.fillText(s,a+(a>x?50:-50),b+8);c.textAlign='left';};
      note(1230,330,1480,420,'POUCH, 11 L');note(1345,610,1500,610,'SNACK STORAGE');note(800,470,500,300,'PELICAN, QTY 1');
      c.beginPath();c.moveTo(0,930);c.lineTo(W,930);c.setLineDash([18,10]);c.stroke();c.setLineDash([]);
      c.fillStyle='#123f7c';c.fillRect(1420,880,464,164);c.strokeRect(1420,880,464,164);c.fillStyle='#e8f2ff';c.fillText('SNACK RUN',1445,925);c.fillText('SCALE 1:8   SHEET 1/1',1445,968);c.fillText('DRG No. PB-004',1445,1010);` },
};
(async () => {
  const out = process.argv[2], only = process.argv[3] && process.argv[3].split(',');
  const b = await chromium.launch();
  for (const [name, s] of Object.entries(styles)) {
    if (only && !only.includes(name)) continue;
    const p = await b.newPage();
    p.on('pageerror', e => console.error(name, e.message));
    await p.setContent('<canvas id=c width=1920 height=1080></canvas>');
    await p.addScriptTag({ content: s.src });
    const d = await p.evaluate(`(()=>{const T=${T};${s.js || ''};const c=document.getElementById('c').getContext('2d');${s.draw || 'drawScene(c,T);'};return c.canvas.toDataURL()})()`);
    fs.writeFileSync(path.join(out, name + '.png'), Buffer.from(d.split(',')[1], 'base64'));
    await p.close(); console.log(name);
  }
  await b.close();
})();
