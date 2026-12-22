// Shared animation kit. Every frame is a pure function of time, so a render is always repeatable.
//   const {W,H,g,rise,dot,start,...} = await stage();   start(t => { draw the frame at t seconds });
export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,k)=>a+(b-a)*k,sg=(t,a,b)=>cl((t-a)/(b-a)); // sg: progress 0..1 from a to b
export const E={out:k=>k>=1?1:1-Math.pow(2,-10*k),in:k=>k*k*k,io:k=>k<.5?8*k**4:1-8*(1-k)**4,quad:k=>k<.5?2*k*k:1-2*(1-k)**2,o3:k=>1-(1-k)**3,
 back:k=>{const c=1.7;return 1+(c+1)*(k-1)**3+c*(k-1)**2}};
export const rnd=i=>{const x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)};           // repeatable "random"
export const spring=(t,f=3,d=6)=>t<=0?0:1-Math.exp(-d*t)*Math.cos(f*2*Math.PI*t);
export async function stage(){
 const [video,brand]=await Promise.all(['../video.json','../../brand.json'].map(async u=>{const r=await fetch(u);if(!r.ok)throw Error('missing '+u);return r.json()}));
 const {width:W,height:H}=video,C=brand.colours,U=Math.min(W,H)/1080;                              // U scales sizes between formats
 for(const[n,f]of Object.entries(brand.fonts)){const ff=new FontFace(n==='mono'?'KitMono':'KitText',`url(${f})`,{weight:'100 900'});document.fonts.add(await ff.load())}
 const cv=document.getElementById('c');cv.width=W;cv.height=H;const out=cv.getContext('2d'),fc=new OffscreenCanvas(W,H),g=fc.getContext('2d');
 const rgb=[1,3,5].map(i=>parseInt(C.accent.slice(i,i+2),16)).join();
 const font=(sz,wt=600,mono)=>{g.font=`${wt} ${sz}px ${mono?'KitMono':'KitText'}`;g.letterSpacing=mono?`${sz*.06}px`:`${-sz*.04}px`;g.textBaseline='alphabetic'};
 const rr=(x,y,w,h,r)=>{g.beginPath();g.roundRect(x,y,w,h,Math.max(0,Math.min(r,w/2,h/2)))};
 const glow=(x,y,r,a=.5)=>{if(a<=0||r<=0)return;g.save();g.globalCompositeOperation='lighter';const q=g.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,`rgba(${rgb},${a})`);q.addColorStop(.4,`rgba(${rgb},${a*.28})`);q.addColorStop(1,`rgba(${rgb},0)`);g.fillStyle=q;g.fillRect(x-r,y-r,2*r,2*r);g.restore()};
 const dot=(x,y,r)=>{glow(x,y,r*4.2,.42);g.fillStyle=C.accent;g.beginPath();g.arc(x,y,Math.max(0,r),0,7);g.fill()};
 // words rise out of a mask at t0 and leave at t1. o: align 'c', col, wt, mono, max (shrinks to fit that width)
 const rise=(txt,x,y,sz,t,t0,t1=1e9,o={})=>{
  const M=()=>{font(sz,o.wt,o.mono);const gap=g.measureText(' ').width,ws=txt.split(' '),w=ws.map(q=>g.measureText(q).width);return{gap,ws,w,tot:w.reduce((a,b)=>a+b,0)+gap*(ws.length-1)}};
  let m=M();if(o.max&&m.tot>o.max){sz*=o.max/m.tot;m=M()}let cx=o.align==='c'?x-m.tot/2:x;
  m.ws.forEach((q,i)=>{const a=E.out(sg(t,t0+i*.07,t0+i*.07+.6)),b=E.in(sg(t,t1+i*.03,t1+i*.03+.28));
   if(a>0&&b<1){g.save();g.beginPath();g.rect(cx-sz*.12,y-sz*1.02,m.w[i]+sz*.3,sz*1.36);g.clip();g.textAlign='left';g.fillStyle=o.col??C.text;g.translate(cx,y+(1-a)*sz*1.25-b*sz*1.4);g.rotate((1-a)*.07);g.fillText(q,0,0);g.restore()}
   cx+=m.w[i]+m.gap})};
 // splits text into lines that fit a width
 const wrap=(txt,sz,max,wt=600)=>{font(sz,wt);const L=[];let l='';for(const w of txt.split(' ')){const n=l?l+' '+w:w;if(l&&g.measureText(n).width>max){L.push(l);l=w}else l=n}return[...L,l]};
 const images=async list=>Object.fromEntries(await Promise.all(list.map(n=>new Promise((r,j)=>{const i=new Image;i.onload=()=>r([n.replace(/\.\w+$/,''),i]);i.onerror=()=>j(Error('missing assets/'+n));i.src='assets/'+n}))));
 const gw=W>>2,gh=H>>2,grain=[...Array(6)].map((_,k)=>{const c=new OffscreenCanvas(gw,gh),q=c.getContext('2d'),d=q.createImageData(gw,gh);for(let i=0;i<gw*gh;i++){d.data.fill(rnd(i+k*7919)*255,i*4,i*4+3);d.data[i*4+3]=9}q.putImageData(d,0,0);return c});
 const start=draw=>{
  const frame=(t,tc)=>{g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.globalCompositeOperation='source-over';g.textAlign='left';g.fillStyle=C.background;g.fillRect(0,0,W,H);g.save();draw(t,tc);g.restore()};
  window.renderAt=(t,sub=1)=>{for(let i=0;i<sub;i++){frame(Math.max(0,t+(sub>1?(i/sub-.5)*.5/video.fps:0)),t);out.globalAlpha=1/(i+1);out.drawImage(fc,0,0)}out.globalAlpha=1;out.drawImage(grain[Math.floor(t*30)%6],0,0,W,H)};
  window.grab=async(t,sub,q=.95)=>{renderAt(t,sub);const b=await new Promise(r=>cv.toBlob(r,'image/jpeg',q)),a=new Uint8Array(await b.arrayBuffer());let s='';for(let i=0;i<a.length;i+=32768)s+=String.fromCharCode(...a.subarray(i,i+32768));return btoa(s)};
  renderAt(0);window.ready=1};
 return{W,H,U,C,g,video,brand,font,rr,glow,dot,rise,wrap,images,start}}
