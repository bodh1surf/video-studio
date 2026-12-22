import * as THREE from 'three';
const W=1080,H=1920,OR='#FF5500',FG='#FAFAFA',BG='#0A0A0A',CARD='rgb(39,19,9)';
export const DUR=46;
const cv=document.getElementById('c'),out=cv.getContext('2d');
const fc=new OffscreenCanvas(W,H),g=fc.getContext('2d');
// ---------- maths
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,k)=>a+(b-a)*k,sg=(t,a,b)=>cl((t-a)/(b-a));
const E={out:k=>k>=1?1:1-Math.pow(2,-10*k),in:k=>k*k*k,io:k=>k<.5?8*k**4:1-8*(1-k)**4,quad:k=>k<.5?2*k*k:1-2*(1-k)**2,
 back:k=>{const c=1.7;return 1+(c+1)*(k-1)**3+c*(k-1)**2},o3:k=>1-(1-k)**3};
const rnd=i=>{const x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)};
const spring=(t,f=3,d=6)=>t<=0?0:1-Math.exp(-d*t)*Math.cos(f*2*Math.PI*t);
const mix=(a,b,k)=>`rgb(${[0,1,2].map(i=>Math.round(lerp(a[i],b[i],k))).join()})`;
const cOR=[255,85,0],cFG=[250,250,250],cBG=[10,10,10],cGR=[120,120,120];
// ---------- assets
const I={};const names=['tube','lines','b0','b1','b2','b3','b4','belt','frame1','frontlip','grab','old','machine','tim','p-home','p-services','p-how','p-about','p-contact'];
const meta=await(await fetch('assets/meta.json')).json();
for(const p of [...meta.quick,...meta.bricks]) names.push(p.n);
await Promise.all(names.map(n=>new Promise((r,j)=>{const i=new Image;i.onload=()=>{I[n]=i;r()};i.onerror=j;i.src=`assets/${n}.png`})));
await Promise.all([document.fonts.load('600 80px Geist'),document.fonts.load('500 40px GMono'),document.fonts.load('400 40px Geist')]);
// ---------- drawing helpers
const A=(a,f)=>{if(a<=0)return;g.save();g.globalAlpha*=cl(a);f();g.restore()};
const rr=(x,y,w,h,r)=>{g.beginPath();g.roundRect(x,y,w,h,Math.max(0,Math.min(r,w/2,h/2)))};
function font(sz,wt=600,mono){g.font=`${wt} ${sz}px ${mono?'GMono':'Geist'}`;g.letterSpacing=mono?`${sz*.06}px`:`${-sz*.042}px`;g.textBaseline='alphabetic'}
function glow(x,y,r,a=.5,c='255,85,0'){if(a<=0||r<=0)return;g.save();g.globalCompositeOperation='lighter';const q=g.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,`rgba(${c},${a})`);q.addColorStop(.4,`rgba(${c},${a*.28})`);q.addColorStop(1,`rgba(${c},0)`);g.fillStyle=q;g.fillRect(x-r,y-r,2*r,2*r);g.restore()}
function dot(x,y,r,sx=1,sy=1,a=1){glow(x,y,r*4.2,.42*a);g.save();g.translate(x,y);g.scale(sx,sy);g.fillStyle=OR;g.beginPath();g.arc(0,0,Math.max(0,r),0,7);g.fill();g.restore()}
// words rise out of a mask, one after another; leave faster than they came
function rise(txt,x,y,sz,t,t0,t1=99,o={}){
 font(sz,o.wt??600,o.mono);const gap=g.measureText(' ').width,ws=txt.split(' ');let tot=0;const w=ws.map(q=>{const m=g.measureText(q).width;tot+=m+gap;return m});tot-=gap;
 let cx=o.align==='c'?x-tot/2:x;const sq=o.squash??0;
 g.save();if(sq>0){g.translate(540,0);g.scale(1-sq,1);g.translate(-540,0)}
 ws.forEach((q,i)=>{const kin=E.out(sg(t,t0+i*.07,t0+i*.07+.6)),kout=E.in(sg(t,t1+i*.03,t1+i*.03+.28));
  if(kin>0&&kout<1){g.save();g.beginPath();g.rect(cx-20,y-sz*(o.top??1.02),w[i]+50,sz*(.34+(o.top??1.02)));g.clip();g.globalAlpha*=o.a??1;g.fillStyle=o.col??FG;
   font(sz,o.wt??600,o.mono);g.translate(cx,y+(1-kin)*sz*1.25-kout*sz*1.4);g.rotate((1-kin)*.07);g.fillText(q,0,0);g.restore()}
  cx+=w[i]+gap});g.restore()}
function lines(arr,x,y,sz,lh,t,t0,t1,o={}){arr.forEach((l,i)=>rise(l,x,y+i*lh,sz,t,t0+i*(o.st??.12),t1===undefined?99:t1+i*.03,o))}
// ---------- three
const R3=new THREE.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});R3.setSize(W,H,false);R3.setClearColor(0,0);
const CAMZ=2600,cam=new THREE.PerspectiveCamera(2*Math.atan(H/2/CAMZ)*180/Math.PI,W/H,10,9000);cam.position.z=CAMZ;
const S3=new THREE.Scene(),PW=720,PH=1240,PY=1090;
const mkPage=n=>{const tx=new THREE.Texture(I[n]);tx.anisotropy=16;tx.generateMipmaps=true;tx.minFilter=THREE.LinearMipmapLinearFilter;tx.needsUpdate=true;
 const m=new THREE.ShaderMaterial({transparent:true,side:THREE.DoubleSide,depthWrite:true,uniforms:{map:{value:tx},off:{value:0},span:{value:(PH/PW)*1170/I[n].height},edge:{value:0},dim:{value:1},al:{value:1}},
 vertexShader:'varying vec2 u;varying float z;void main(){u=uv;vec4 p=modelViewMatrix*vec4(position,1.);z=p.z;gl_Position=projectionMatrix*p;}',
 fragmentShader:`uniform sampler2D map;uniform float off,span,edge,dim,al;varying vec2 u;varying float z;
 void main(){vec2 sz=vec2(${PW}.,${PH}.);vec2 p=(gl_FrontFacing?u:vec2(1.-u.x,u.y));vec2 q=abs(p-.5)*sz-sz*.5+34.;float d=length(max(q,0.))-34.;float aa=fwidth(d);
 float a=1.-smoothstep(-aa,aa,d);if(a<.01)discard;vec3 c=texture2D(map,vec2(p.x,1.-(off+(1.-p.y)*span))).rgb;c=c*1.06+.012;
 float b=smoothstep(-3.-aa,-3.+aa,d);c=mix(c*dim,mix(vec3(.24)*dim,vec3(1.,.333,0.),edge),b);c+=vec3(1.,.333,0.)*edge*.35*exp(d/40.);gl_FragColor=vec4(c,1.)*a*al;}`});
 m.blending=THREE.CustomBlending;m.blendSrc=THREE.OneFactor;m.blendDst=THREE.OneMinusSrcAlphaFactor;
 const k=new THREE.Mesh(new THREE.PlaneGeometry(PW,PH),m);S3.add(k);return k};
const pages=['p-home','p-services','p-how','p-about','p-contact'].map(mkPage);
// ---------- scene 1 + 2: the tangle that pulls straight
const BY=[835,1045,1255,1465],BX=[500,585,490,560],NPT=520,TA=[],TB=[];
for(let i=0;i<=NPT;i++){const s=i/NPT*3,k=Math.min(2,Math.floor(s)),f=s-k,A1=[150,250,330][k],n=[1,2,3][k],env=Math.sin(Math.PI*f);
 TA.push([lerp(BX[k],BX[k+1],f)+env*A1*Math.sin(f*Math.PI*2*n+k*2.1)*(.75+.25*Math.sin(f*9+k)),lerp(BY[k],BY[k+1],f)+env*[70,120,150][k]*Math.cos(f*Math.PI*2*(n+1)+k)]);
 TB.push([540,lerp(BY[0],BY[3],i/NPT)])}
const hitT=[1.0,1.75,2.5,3.25];
const headS=t=>{for(let k=0;k<3;k++)if(t<hitT[k+1])return k+E.quad(sg(t,hitT[k]+.1,hitT[k+1]));return 3};
const L1=['EMAIL','RETYPING','SPREADSHEET','ERRORS'],L2=['ORDERS','SYSTEM','SYSTEM','DESPATCH'],GL='<>/:#=+*';
function scramble(a,b,k,i){const n=Math.round(lerp(a.length,b.length,k));let s='';for(let j=0;j<n;j++)s+=j<k*b.length*1.15-.4?(b[j]??''):GL[Math.floor(rnd(j*7+i*31+Math.floor(k*14))*GL.length)];return s}
function sceneTangle(t){
 const snap=t<4?0:spring(t-4,2.6,9),sq=E.in(sg(t,7.75,8.3)),gone=sg(t,8.3,8.45);
 const ten=sg(t,3.3,4),jx=(rnd(Math.floor(t*60))-.5)*14*ten*(t<4),jy=(rnd(Math.floor(t*60)+99)-.5)*14*ten*(t<4);
 // headline
 lines(["What's",'slowing','you down?'],90,370,150,146,t,-.02,3.72,{st:.1});
 lines(['Less admin,'],90,350,112,114,t,4.5,99,{squash:sq});rise('fewer mistakes,',90,464,112,t,5,99,{squash:sq});rise('systems that',90,578,112,t,5.5,99,{squash:sq,col:OR});rise('work together',90,692,112,t,5.64,99,{squash:sq,col:OR});
 g.save();g.translate(jx,jy);if(t<4){g.translate(540,1090);g.scale(1+.0*ten,1-.05*E.in(ten));g.translate(-540,-1090)}
 const shift=E.io(sg(t,4.2,4.9))*30; // make room for the headline
 // path
 const hs=t<1?0:headS(t),upto=t<3.25?Math.floor(hs/3*NPT):NPT,ext=E.io(sg(t,8,8.5));
 const pt=i=>{const a=TA[i],b=TB[i],w=t>4?Math.sin(i/NPT*Math.PI)*Math.sin(i/NPT*Math.PI*5)*46*Math.exp(-(t-4)*5)*Math.cos((t-4)*52):0;
  let y=lerp(a[1],b[1],snap)+shift;y=lerp(y,960+(PY-960+(i/NPT-.5)*PH)*1.86,ext);return[lerp(a[0],b[0],snap)+w,y]};
 if(upto>1&&gone<1){g.beginPath();for(let i=0;i<=upto;i+=2){const p=pt(i);i?g.lineTo(...p):g.moveTo(...p)}
  const c=sg(t,4,4.12);if(c>0){g.save();g.globalCompositeOperation='lighter';g.strokeStyle='rgba(255,85,0,.16)';g.lineWidth=26;g.stroke();g.lineWidth=12;g.stroke();g.restore()}
  g.lineJoin=g.lineCap='round';g.lineWidth=lerp(5,7,c);g.strokeStyle=mix([150,150,150],cOR,c);if(t<4)g.setLineDash([15,13]);g.stroke();g.setLineDash([])}
 if(t<8.42)headDot(t);
 // boxes
 for(let i=0;i<4;i++){const pop=E.back(sg(t,hitT[i]-.04,hitT[i]+.26));if(t<hitT[i]-.04)continue;
  const k2=sg(t,4.02+i*.05,4.42+i*.05),ty=[835,1150,1150,1465][i],x=lerp(BX[i],540,snap),y=lerp(BY[i],ty,snap)+shift;if(i===2&&t>4.35)continue;
  const lab=t<4?L1[i].slice(0,Math.ceil(sg(t,hitT[i],hitT[i]+.32)*L1[i].length)):scramble(L1[i],L2[i],k2,i);
  const near=t<4?.6*Math.exp(-Math.max(0,t-hitT[i])*(i===3?1.2:5)):t>4.5?Math.exp(-(((dotAt(t).y-y)/70)**2)):0,w=lerp(390,430,snap)*pop*(1-sq),h=lerp(112,126,snap)*pop*(1-E.in(sg(t,8,8.3)));if(w<3||h<3)continue;
  const wob=t<4&&t>hitT[i]?Math.sin((t-hitT[i])*40)*.05*Math.exp(-(t-hitT[i])*7)+(i-1.5)*.018:0;
  g.save();g.translate(x,y);g.rotate(wob*(1-snap));rr(-w/2,-h/2,w,h,20);g.fillStyle=near>.02?mix(cBG,[62,24,4],near):BG;g.fill();
  const err=i===3&&t<4;g.lineWidth=err||t>4?4:3;g.strokeStyle=err||t>4?OR:'rgba(255,255,255,.34)';if(err)g.setLineDash([14,12]);g.stroke();g.setLineDash([]);
  g.clip();font(42,500,1);g.fillStyle=err?OR:FG;g.textAlign='center';g.scale(1-sq,1);g.fillText(lab,2,15);g.restore()}
 g.restore();
 // shock ring on the snap
 const r=sg(t,4,4.7);if(r>0&&r<1){g.strokeStyle=`rgba(255,85,0,${.7*(1-r)})`;g.lineWidth=14*(1-r)+1;g.beginPath();g.arc(540,1150,E.o3(r)*1050,0,7);g.stroke()}
 // sparks
 if(t>4&&t<5.1)for(let i=0;i<70;i++){const a=rnd(i)*6.28,v=300+rnd(i+50)*900,k=t-4,e=1-Math.exp(-k*3.2);const x=540+Math.cos(a)*v*e*.9,y=850+rnd(i+9)*620+Math.sin(a)*v*e*.6;A(1-k/1.1,()=>{g.fillStyle=i%4?OR:FG;const s=9*(1-k/1.2);g.fillRect(x-s/2,y-s/2,s,s)})}
}
function headDot(t){const d=dotAt(t),p=dotAt(Math.max(0,t-.02)),v=Math.min(1,Math.hypot(d.x-p.x,d.y-p.y)/60);glow(d.x,d.y,d.r*4.2,.42);g.save();g.translate(d.x,d.y);g.rotate(Math.atan2(d.y-p.y,d.x-p.x));g.scale(1+v*.7,1-v*.3);g.fillStyle=OR;g.beginPath();g.arc(0,0,d.r*(1-sg(t,8.2,8.42)*.6),0,7);g.fill();g.restore()}
// ---------- the dot's journey
function dotAt(t){
 if(t<1){const k=spring(t+.12,1.6,7),h=E.io(sg(t,.62,1));return{x:lerp(540,BX[0],h),y:lerp(1130+ (1-cl(k,0,1.2))*-60,BY[0],h)-Math.sin(Math.PI*h)*60,r:lerp(74*lerp(.72,1,k),19,h)}}
 if(t<4){const i=Math.floor(headS(t)/3*NPT),p=TA[i];return{x:p[0],y:p[1],r:19}}
 const sh=E.io(sg(t,4.2,4.9))*30;
 if(t<8.4){const ks=[[4,3],[4.5,0],[5,3],[5.5,0],[6,3],[6.5,1.5],[8.4,1.5]];let v=1.5;for(let j=0;j<6;j++)if(t>=ks[j][0]&&t<ks[j+1][0])v=lerp(ks[j][1],ks[j+1][1],E.quad(sg(t,ks[j][0],ks[j+1][0])));return{x:lerp(560,540,spring(t-4,2.6,9)),y:lerp(835,1465,v/3)+sh,r:19}}
 if(t<13.45){const a=(t-8.4)*2.25,z=Math.cos(a),q=E.o3(sg(t,8.4,9.2)),b=E.io(sg(t,12.9,13.45));return{x:lerp(540+Math.sin(a)*500*q,540,b),y:lerp(PY+Math.sin(a*1.3)*320*q,1490,b),r:lerp(19*(1+.45*z*q),24,b),z}}
 if(t<17.3){const on=spring(t-15.5,2.2,9)*(t>=15.5),of=spring(t-16.5,2.2,9)*(t>=16.5),k=E.back(sg(t,14.85,15.3));return{x:540+lerp(0,-105,k)+210*(on-of),y:lerp(1490,1240,k),r:lerp(24,86,k)}}
 if(t<18){const k=E.io(sg(t,17.35,17.95));return{x:lerp(435,TQ(925,282)[0],k),y:lerp(1240,TQ(925,282)[1],k)-Math.sin(k*Math.PI)*170,r:lerp(86,40,k)}}
 return{x:540,y:960,r:0}}
// ---------- scene 3: the real pages, in 3D
const caps=[[8.9,10,['Practical technology','for growing businesses']],[10.05,11,['From a quick fix to','a full system change']],[11.05,12,['Clear steps, clear costs,','and no surprises']]];
const PSC=PW/390,CARDY=1212,cardOff=(CARDY*PSC-430)/PSC; // css px scrolled when the card is in place
function ringA(t){return lerp(0,1,E.io(sg(t,9.75,10.25)))+E.io(sg(t,10.75,11.25))+3*E.io(sg(t,11.75,12.45))}
function scenePages(t){
 const open=E.out(sg(t,8.45,9.6)),D=dotAt(t),ra=ringA(t),back=(D.z??1)<0&&t<12.9;
 if(back)dotTrail(t);
 const flat=E.io(sg(t,12.2,12.9)),spread=E.io(sg(t,9.1,9.75))*(1-E.io(sg(t,12.35,12.8)));
 pages.forEach((p,i)=>{let th=(i-ra)*Math.PI*2/5;th=Math.atan2(Math.sin(th),Math.cos(th));const Rr=620*spread,home=i===0;p.visible=home||spread>.01;
  p.position.set(Math.sin(th)*Rr*1.25,960-PY+Math.sin(t*1.5+i)*10*spread,Math.cos(th)*Rr-Rr-spread*140-(home?0:(1-spread)*(50+40*i)));
  p.rotation.y=th*E.quad(cl(spread*1.15))+(1-open)*Math.PI/2*(home?1:0)-Math.sin((t-8.5)*1.1)*.2*open*(1-flat);p.rotation.x=.07*open*(1-flat);p.rotation.z=-.025*open*(1-flat);
  
  const u=p.material.uniforms,css=844*3/I[['p-home','p-services','p-how','p-about','p-contact'][i]].height;
  const scr=home?lerp(0,cardOff,E.io(sg(t,11.8,12.9)))+E.quad(sg(t,9,9.8))*0:[0,150,190,60,0][i]*E.quad(sg(t,9.6+i*.6,11.2+i*.4));
  u.off.value=scr*3/I[['p-home','p-services','p-how','p-about','p-contact'][i]].height;u.edge.value=home?1-sg(t,8.7,9.7):0;
  const face=Math.cos(th);u.dim.value=lerp(1,cl(.35+.65*Math.max(0,face)),spread);u.al.value=home?1:1-sg(t,12.2,12.5);if(!home&&t>12.5)p.visible=false});
 cam.position.z=CAMZ*(lerp(1/1.86,1,E.io(sg(t,8.5,9.35)))-.1*Math.sin(Math.PI*sg(t,9.75,10.25))-.1*Math.sin(Math.PI*sg(t,10.75,11.25))-.2*Math.sin(Math.PI*sg(t,11.75,12.45)));cam.rotation.z=.07*Math.sin(Math.PI*sg(t,11.75,12.45))-.035*Math.sin(Math.PI*sg(t,9.75,10.25))+.035*Math.sin(Math.PI*sg(t,10.75,11.25));
 R3.render(S3,cam);g.drawImage(R3.domElement,0,0);
 for(const[a,b,l]of caps)lines(l,540,300,70,82,t,a,b-.28,{align:'c',st:.09});
 if(!back&&t<13.45)dotTrail(t)}
function dotTrail(t){for(let i=22;i>0;i--){const p=dotAt(t-i*.012),k=1-i/22;if(t-i*.012<8.45)continue;g.fillStyle=`rgba(255,85,0,${.3*k*k})`;g.beginPath();g.arc(p.x,p.y,p.r*k,0,7);g.fill()}const d=dotAt(t);dot(d.x,d.y,d.r)}
// ---------- scene 4: the page's own card lifts off and fills the frame
function sceneCard(t){
 const k=E.io(sg(t,13.4,14)),x0=540-PW/2+16*PSC,y0=PY-PH/2+(CARDY-cardOff)*PSC,w0=358*PSC,h0=356*PSC;
 const w=lerp(w0,W+8,k),x=lerp(x0,-4,k),sc=w/358,h=lerp(h0,H+8,k),y=lerp(y0,-4,k),iy=lerp(y0,430,k);
 rr(x,y,w,h,lerp(18,0,k));g.fillStyle=CARD;g.fill();if(k<1){g.strokeStyle='rgba(255,85,0,.4)';g.lineWidth=3;g.stroke()}
 // knock-on floods from the switch
 const on=E.io(sg(t,15.5,15.95)),off=E.io(sg(t,16.5,16.95)),D=dotAt(t),Rm=1900;
 const ex=E.in(sg(t,14.75,15.1));
 if(ex<1){g.save();g.beginPath();g.rect(x,y,w,h);g.clip();g.translate(0,-ex*700);A(1-ex,()=>{const m=16;g.drawImage(I['p-home'],(16+m)*3,(CARDY+m)*3,(358-2*m)*3,(356-2*m)*3,x+m*sc,iy+m*sc,w-2*m*sc,(356-2*m)*sc)});g.restore()}
 if(on>0){g.fillStyle=OR;g.beginPath();g.arc(645,1240,on*Rm,0,7);g.fill()}
 if(off>0){g.fillStyle=BG;g.beginPath();g.arc(435,1240,off*Rm,0,7);g.fill()}
 const oe=E.in(sg(t,17.2,17.5));
 rise('Sometimes',90,560,164,t,14.95,17.15,{col:t>15.62&&t<16.72?BG:FG});
 rise("that's AI.",90,716,164,t,15.42,16.4,{top:.77,col:t>15.62?BG:FG});
 rise("it's not.",90,716,164,t,16.66,17.2,{col:FG});
 // switch
 const s=E.back(sg(t,14.9,15.35)),cw=lerp(1,0,E.io(sg(t,17.05,17.4)));
 if(s>0&&cw>0){const lit=on-off,sw=lerp(60,430,s)*cw+0,sh=lerp(60,220,s)*lerp(.8,1,cw),cx=lerp(435,540,cw);rr(cx-sw/2,1240-sh/2,sw,sh,200);g.fillStyle=lit>.5?BG:'rgba(255,255,255,.10)';g.fill();g.lineWidth=4;g.strokeStyle=lit>.5?BG:'rgba(255,255,255,.3)';g.stroke()}
 if(t<17.3)dot(D.x,D.y,D.r,1+.25*Math.abs(Math.sin(Math.PI*cl(sg(t,15.5,15.7))))+.25*Math.sin(Math.PI*sg(t,16.5,16.7)),1)}
// ---------- service titles
function title(a,b,sub,t,t0,t1){lines(a,90,320,112,112,t,t0,t1);const y=320+a.length*112-18;sub.forEach((s,i)=>rise(s,92,y+8+i*64,53,t,t0+.3+i*.1,t1,{wt:400,col:'rgba(255,255,255,.72)'}))}
// ---------- scene 5: bottleneck
const QS=1.06,TQ=(x,y)=>[540+(x-575)*QS,1180+(y-418)*QS],AX=[-.9349,.3549],LM=[205,556],NX=[-.3549,-.9349];
const ang=Math.atan2(-.3549,.9349);let rot;{rot=new OffscreenCanvas(1100,500);const q=rot.getContext('2d');q.translate(100,250);q.rotate(-ang);q.translate(-LM[0],-LM[1]);q.drawImage(I.tube,0,0)}
const ab=(x,y)=>{const dx=x-LM[0],dy=y-LM[1];return[-(dx*AX[0]+dy*AX[1]),-(dx*NX[0]+dy*NX[1])]};
const NA=402,NW=118,bulge=a=>{const d=Math.abs(a-NA)/NW;return d<1?Math.cos(d*Math.PI/2)**2:0};
function sceneTube(t){
 const pop=t<19?-.12*E.in(sg(t,18.6,19)):spring(t-19,2.4,6),draw=E.io(sg(t,17.45,18.05)),un=0;
 const zk=E.in(sg(t,19.35,20)),Z=Math.exp(zk*2.9),fk=E.io(sg(t,19.25,19.9)),[mxx,myy]=TQ(...LM);g.save();g.translate(lerp(mxx,540,fk),lerp(myy,960,fk));g.rotate(-zk*.35);g.scale(Z,Z);g.translate(-mxx,-myy);g.globalAlpha=1-sg(t,19.86,20);const pan=0;g.save();const[ox,oy]=TQ(...LM);g.translate(ox+pan*430,oy-pan*163);g.scale(QS,QS);g.rotate(ang);
 const tr=t<19&&t>18?(rnd(Math.floor(t*60))-.5)*5*sg(t,18.1,19):0;
 g.globalCompositeOperation='lighter';const x1=1100-draw*1100,x2=1100-un*1100;
 for(let x=0;x<1100;x+=3){if(x<x1||x>x2)continue;const s=1+.82*pop*bulge(x-100);g.drawImage(rot,x,0,3,500,x-100,-250*s+tr*bulge(x-100),3.4,500*s)}
 if(draw>0&&draw<1)glowAx(x1-100);if(un>0&&un<1)glowAx(x2-100);g.restore();
 const core=LQ(555,436);
 meta.quick.forEach((p,i)=>{const im=I[p.n];let[a,b]=ab(p.cx,p.cy);const st=17.92+rnd(i)*.16,[sx,sy]=TQ(925,282),bn=E.out(sg(t,st,st+.55));if(t<st)return;
  // queueing: everything presses towards the neck, nothing gets out
  const jam=sg(t,18.2,19),press=a>NA?(NA+40-a)*.3*jam:0;let aa=a+press+Math.sin(t*22+i*2)*3*jam,bb=b+Math.cos(t*26+i*3)*4*jam;
  const go=Math.max(0,t-19-(aa/900)*.32),ru=go*go*1500+go*260;aa-=ru;
  let x=LM[0]-AX[0]*aa-NX[0]*bb,y=LM[1]-AX[1]*aa-NX[1]*bb,[px,py]=TQ(x,y);px+=pan*430;py-=pan*163;
  px=lerp(sx,px,bn);py=lerp(sy,py,bn);
  const c=0;let sc=QS*lerp(.2,1,bn)*(1+cl(go*1.1,0,.7)*(1-c));
  if(c>0){const sx2=Math.max(px,-260),sy2=Math.min(py,1500),cx=540+Math.sin(i*2.4)*420,cy=1560;px=(1-c)**2*sx2+2*c*(1-c)*cx+c*c*core[0];py=(1-c)**2*sy2+2*c*(1-c)*cy+c*c*core[1];sc*=lerp(1,.22,c)}
  if(c>=1)return;g.save();g.translate(px,py);g.rotate((1-bn)*4+go*3*(rnd(i)-.5)+c*5);g.scale(sc,sc);g.drawImage(im,-p.w/2,-p.h/2);g.restore()});
 g.restore();title(['Quick wins'],0,['Remove the jobs that eat','your team’s week'],t,17.75,19.5);
 if(t<18){const d=dotAt(t);dot(d.x,d.y,d.r)}}
function glowAx(x){glow(x,0,150,.55,'255,120,40');return;const q=g.createLinearGradient(x-50,0,x+50,0);q.addColorStop(0,'rgba(255,85,0,0)');q.addColorStop(.5,'rgba(255,120,30,.8)');q.addColorStop(1,'rgba(255,85,0,0)');g.fillStyle=q;g.fillRect(x-50,-120,100,240)}
// ---------- scene 6: pieces of the puzzle connect
const LS=1.13,LQ=(x,y)=>[540+(x-583)*LS,1200+(y-405)*LS];
const wires=[[[555,436],[480,436],[353,349]],[[555,436],[677,360],[677,343],[628,312]],[[555,436],[740,436]],[[555,436],[555,517]]],
 wires2=[[[522,544],[442,492],[378,532]],[[494,629],[418,678],[363,640]],[[720,549],[796,497]]];
const plen=p=>p.slice(1).reduce((s,q,i)=>s+Math.hypot(q[0]-p[i][0],q[1]-p[i][1]),0);
function along(p,k){let d=plen(p)*k;for(let i=1;i<p.length;i++){const l=Math.hypot(p[i][0]-p[i-1][0],p[i][1]-p[i-1][1]);if(d<=l)return[lerp(p[i-1][0],p[i][0],d/l),lerp(p[i-1][1],p[i][1],d/l)];d-=l}return p.at(-1)}
const mk=new OffscreenCanvas(1152,864),mg=mk.getContext('2d');
const bIn=[[20.5,-900,-500],[20.75,500,-900],[21,900,300],[21.25,-900,600],[21.5,200,1000]],order=[0,1,2,3,4],bc=[[291,287],[589,227],[865,421],[281,573],[616,596]];
function sceneBlocks(t){
 const col=E.in(sg(t,22.6,22.98));
 const[ox,oy]=LQ(0,0),[cx,cy]=LQ(555,436);
 g.save();g.translate(cx,cy);g.scale(1-col*.94,1-col*.94);g.rotate(col*1.1);g.translate(-cx,-cy);
 g.save();g.translate(ox,oy);g.scale(LS,LS);
 [1,0,2,3,4].forEach(i=>{const[t0,dx,dy]=bIn[i],k=E.out(sg(t,t0-.42,t0+.2));if(t<t0-.42)return;const hit=t>t0?Math.sin((t-t0)*34)*7*Math.exp(-(t-t0)*9):0;
  g.save();const q=1-k;g.globalAlpha*=cl(k*2.2);g.translate(555+(bc[i][0]-555)*(1+q*6),436+(bc[i][1]-436)*(1+q*6)+hit);g.rotate(q*(i%2?1:-1)*1.1);g.scale(1+q*6,1+q*6);g.drawImage(I['b'+i],-bc[i][0],-bc[i][1]);g.restore()});
 // light runs outwards along the picture's own wires
 mg.clearRect(0,0,1152,864);mg.globalCompositeOperation='source-over';mg.strokeStyle='#fff';mg.lineWidth=40;mg.lineCap='round';mg.lineJoin='round';
 const run=(p,k)=>{if(k<=0)return;mg.beginPath();mg.moveTo(...p[0]);for(let i=1;i<=24;i++)mg.lineTo(...along(p,k*i/24));mg.stroke()};
 wires.forEach((p,i)=>run(p,E.quad(sg(t,20.75+i*.1,21.45+i*.1))));wires2.forEach((p,i)=>run(p,E.quad(sg(t,21.55+i*.08,22+i*.08))));
 mg.globalCompositeOperation='source-in';mg.drawImage(I.lines,0,0);g.globalCompositeOperation='lighter';g.drawImage(mk,0,0);g.globalAlpha=.5;g.drawImage(mk,0,0);g.globalAlpha=1;
 if(t>21.4)[...wires,...wires2].forEach((p,i)=>{const k=((t-21.4)*1.6+i*.13)%1,q=along(p,k);if(i>3&&t<22.1)return;glow(q[0],q[1],46,.8,'255,140,60');g.fillStyle='#fff';g.beginPath();g.arc(q[0],q[1],5,0,7);g.fill()});
 g.restore();g.restore();
 const b=E.back(sg(t,20.15,20.6));dot(cx,cy,20*(1+.35*Math.exp(-((t*2)%1)*5))+col*130);
 title(['Choose the','right system'],0,['Independently, with no','commission from any vendor'],t,20.12,22.45)}
// ---------- tunnel: inside the tube, chasing the pieces to the light
const tcx=z=>300*Math.sin(z/1450),tcy=z=>230*Math.cos(z/1130),ZE=9500;
function sceneTunnel(T){
 const u=T-19.8,zc=2300*u+1050*u*u,al=sg(T,19.8,20.05),f=900,RAD=430,lx=(tcx(zc+800)-tcx(zc))/800,ly=(tcy(zc+800)-tcy(zc))/800,roll=.55*Math.sin(u*1.5)*(1-sg(T,21.5,22.1)),cr=Math.cos(roll),sr=Math.sin(roll);
 const P=(x,y,z)=>{const d=z-zc;if(d<30)return null;const a=(tcx(z)-tcx(zc)-lx*d+x)*f/d,b=(tcy(z)-tcy(zc)-ly*d+y)*f/d;return[540+a*cr-b*sr,960+a*sr+b*cr,f/d,d]};
 const vis=d=>al*cl(1-d/5600)**1.6*cl((d-30)/160),tgt=LQ(555,436),join=E.io(sg(T,21.55,22.1));
 const far=P(0,0,ZE+700),cp=far?[lerp(far[0],tgt[0],join),lerp(far[1],tgt[1],join)]:tgt;
 glow(cp[0],cp[1],lerp(200,640,u/2.3)*(1-join*.75),.55*al);
 g.lineCap='round';
 for(let k=0;k<14;k++){const a=k/14*Math.PI*2;let prev=null;for(let z=Math.max(Math.ceil(zc/90)*90,0);z<Math.min(ZE,zc+5400);z+=90){const p=P(Math.cos(a)*RAD,Math.sin(a)*RAD,z);if(p&&prev){g.strokeStyle=`rgba(250,250,250,${.5*vis(p[3])})`;g.lineWidth=Math.min(5,1+p[2]*1.4);g.beginPath();g.moveTo(prev[0],prev[1]);g.lineTo(p[0],p[1]);g.stroke()}prev=p}}
 for(let n=Math.ceil(zc/240);n*240<=ZE;n++){const z=n*240,p=P(0,0,z);if(!p||p[3]>5500)continue;const big=n%4===0,v=vis(p[3]);
  for(const q of big?[1,.9]:[1]){g.strokeStyle=big?`rgba(255,${q<1?85:250},${q<1?0:250},${v*(q<1?.95:.9)})`:`rgba(250,250,250,${v*.42})`;g.lineWidth=Math.min(12,(big?3:1.4)+p[2]*(big?3:1.2));g.beginPath();g.arc(p[0],p[1],RAD*q*p[2],0,7);g.stroke()}
  if(big)for(let k=0;k<12;k++){const a=k/12*6.283+roll;g.fillStyle=`rgba(250,250,250,${v})`;g.beginPath();g.arc(p[0]+Math.cos(a)*RAD*.95*p[2],p[1]+Math.sin(a)*RAD*.95*p[2],9*p[2]+1,0,7);g.fill()}}
 const Q=meta.quick;for(let i=79;i>=0;i--){const a=rnd(i+20)*6.283+u*(rnd(i+4)-.5)*2,rd=70+rnd(i+60)*270,z=150+i*128+650*u,p=P(Math.cos(a)*rd,Math.sin(a)*rd,z);if(!p||p[3]>5500)continue;
  const c=E.in(sg(T,21.55+rnd(i)*.15,22.05)),x=lerp(p[0],cp[0],c),y=lerp(p[1],cp[1],c),sc=Math.min(p[2]*2.1,9)*(1-c*.9),im=I[Q[i%Q.length].n];if(c>=1)continue;
  g.save();g.globalAlpha=al*cl((p[3]-30)/120)*cl(1.25-p[3]/5500);g.translate(x,y);g.rotate(rnd(i+2)*6+u*(rnd(i+3)-.5)*7);g.scale(sc,sc);g.drawImage(im,-im.width/2,-im.height/2);g.restore()}
 dot(cp[0],cp[1],lerp(3,20,E.in(cl(u/2.3))),1,1,al);
 {const v=sg(T,20.3,20.5)*(1-sg(T,21.6,21.8));const q=g.createRadialGradient(540,945,0,540,945,620);q.addColorStop(0,`rgba(10,10,10,${.82*v})`);q.addColorStop(1,'rgba(10,10,10,0)');g.fillStyle=q;g.fillRect(0,300,W,1300)}
 rise('Usually',540,900,150,T,20.35,21.5,{align:'c'});rise('2–6 weeks',540,1050,170,T,20.5,21.5,{align:'c',col:OR})}
// ---------- scene 7: swap the old machine while the line keeps running (own clock, 23 to 27)
const RS=1.42,RQ=(x,y)=>[540+(x-575)*RS,1230+(y-560)*RS],LIT=[568,466];
function sceneBelt(t){
 const[ox,oy]=RQ(0,0),po=E.out(sg(t,23,23.95)),z0=Math.exp((1-po)*1.35),[bx,by]=RQ(344,662),core=LQ(555,436);
 const dk=sg(t,26.3,27),dz=Math.exp(dk**2.3*5.75),[qx,qy]=RQ(...LIT),pk=E.io(sg(t,26.25,26.85));
 g.save();
 if(dk>0){g.translate(lerp(qx,540,pk),lerp(qy,960,pk));g.rotate(-.5*dk*dk);g.scale(dz,dz);g.translate(-qx,-qy)}
 else{g.translate(lerp(core[0],bx,po),lerp(core[1],by,po));g.rotate((1-po)*-.22);g.scale(z0,z0);g.translate(-bx,-by)}
 g.translate(ox,oy);g.scale(RS,RS);
 g.globalAlpha=sg(t,22.98,23.12);g.drawImage(I.belt,0,0);g.globalAlpha=1;
 const P=[[528,577],[435,620],[344,662],[252,706],[158,753],[62,800],[-40,905]],n=Math.max(0,(t-23.25)/.25),step=Math.floor(n),fr=E.quad(cl((n-step)*1.5));
 const drawB=j=>{if(j<0||j>5.99)return;const i=Math.floor(j),q=j-i,a=P[i],b=P[i+1],x=lerp(a[0],b[0],q),y=lerp(a[1],b[1],q)-Math.sin(q*Math.PI)*26;g.save();g.translate(x,y);g.rotate(j>4?(j-4)*-.5:0);g.drawImage(I.k3,-40,-32);g.restore()};
 for(let i=4;i>=-step-1;i--)drawB(i+step+fr);
 g.drawImage(I.frame1,0,0);
 // crane: lifts the old one out, comes back down with the new one, lets go
 const up=E.io(sg(t,23.8,24.6)),dn=E.io(sg(t,24.7,25.55)),dr=E.in(sg(t,25.6,25.75)),aw=E.in(sg(t,25.95,26.4)),TOP=-900;
 const sw=Math.sin((t-23.8)*6)*.04*sg(t,23.8,24.1)*(1-sg(t,25.2,25.6));
 const pole=()=>g.drawImage(I.grab,520,0,112,70,520,-1190,112,1200);
 if(t<24.66){const y=lerp(114,TOP,up)+(t>23.7&&t<23.86?Math.sin(t*120)*2:0);g.save();g.translate(584,y);g.rotate(sw);g.translate(-584,0);g.drawImage(I.old,0,0);pole();g.drawImage(I.grab,0,0);g.restore()}
 if(t>=24.66){const sq=t>25.75?Math.exp(-(t-25.75)*9)*Math.cos((t-25.75)*30):0,my=lerp(TOP,128,dn)+dr*62,cy=lerp(TOP,128,dn)+(dr>0?dr*0:0)+aw*TOP*1.1;
  g.save();g.translate(580,my+366);g.rotate(sw);g.scale(1+.09*sq,1-.11*sq);g.translate(-911,-366);g.drawImage(I.machine,0,0);g.restore();
  g.save();g.translate(584-6,cy+22);g.rotate(sw);g.translate(-584,0);pole();g.drawImage(I.grab,0,0);g.restore()}
 g.drawImage(I.frontlip,0,0);
 if(t>25.75&&t<26.6){const r=(t-25.75)/.85;glow(590,540,380,.55*(1-r));for(let i=0;i<34;i++){const a=rnd(i)*6.28,v=E.o3(r)*(150+rnd(i+3)*210);A(1-r,()=>{g.fillStyle=OR;const s=8*(1-r)+2;g.fillRect(590+Math.cos(a)*v,550+Math.sin(a)*v*.45-Math.sin(r*3)*50,s,s)})}}
 // the machine's own little light: this is what we fall into
 if(t>25.75){const a=sg(t,25.75,25.95),w=9;glow(LIT[0],LIT[1],26+18*Math.sin(t*12)**2,.8*a*(1-dk));g.fillStyle=`rgba(255,85,0,${a})`;g.fillRect(LIT[0]-w/2,LIT[1]-w/2,w,w)}
 g.restore();
 if(t<23.2){const q=E.o3(sg(t,22.98,23.2));dot(core[0],core[1],150*(1-q))}
 A(1-sg(t,26.3,26.55),()=>{const q=g.createLinearGradient(0,470,0,820);q.addColorStop(0,'rgba(10,10,10,.84)');q.addColorStop(1,'rgba(10,10,10,0)');g.globalAlpha*=po;g.fillStyle=q;g.fillRect(-60,-60,W+120,900)});
 title(['Replace what’s','holding you back'],0,['Change the system without','stopping the business'],t,23.35,26.15)}
// ---------- scene 8 + 9: bricks become numbers, numbers become Tim
const GX=26,GY=36,NP=GX*GY,TW=804,TH=TW*1426/1024,TX=540-TW/2,TY=430;
function sample(txt,cellsW,pitch,cy,wt){const c=new OffscreenCanvas(cellsW*4,200),q=c.getContext('2d');const adv=ch=>ch===','?.52:1,tot=[...txt].reduce((n,ch)=>n+adv(ch),0);let s=170;q.font=`${wt} ${s}px GMono`;s*=(cellsW*4)/(q.measureText('0').width*tot);q.font=`${wt} ${s}px GMono`;q.textBaseline='middle';q.fillStyle='#fff';const cw=q.measureText('0').width;let px=0;for(const ch of txt){q.fillText(ch,px-(ch===','?cw*.24:0),100);px+=cw*adv(ch)}
 const d=q.getImageData(0,0,cellsW*4,200).data,r=[];for(let y=0;y<50;y++)for(let x=0;x<cellsW;x++){let a=0;for(let j=0;j<4;j++)for(let i=0;i<4;i++)a+=d[((y*4+j)*cellsW*4+x*4+i)*4+3];if(a/16>118)r.push([540+(x-cellsW/2+.5)*pitch,cy+(y-24.5)*pitch])}return r}
const N1=sample('~30',34,27,930,700),N2=sample('40,000+',66,13.4,930,700);
const perm=[...Array(NP).keys()].sort((a,b)=>rnd(a+.5)-rnd(b+.5));
function brick(x,y,s,rotz){g.save();g.translate(x,y);if(rotz)g.rotate(rotz);const e=s*.2;g.fillStyle='#8f2f00';g.fillRect(-s/2+e,-s/2+e,s,s);g.fillStyle=OR;g.fillRect(-s/2,-s/2,s,s);g.fillStyle='rgba(255,170,110,.55)';g.fillRect(-s/2,-s/2,s,s*.14);g.restore()}
function sceneNums(t){
 for(let n=0;n<NP;n++){const i=perm[n],r=rnd(i+3),a=N1[i%N1.length],b=N2[i%N2.length],gx=i%GX,gy=Math.floor(i/GX),tw=TW/GX,th=TH/GY,c=[TX+(gx+.5)*tw,TY+(gy+.5)*th];
  const fx=((n%GX)+.5)*W/GX,fy=(Math.floor(n/GX)+.5)*H/GY,dd=Math.hypot(fx-540,fy-960)/1100,t0=26.03+dd*.22+r*.12,k1=E.io(sg(t,t0,t0+.62)),t2=28.0+r*.3,k2=E.io(sg(t,t2,t2+.5)),t3=29.6+(gy/GY)*.3+r*.2,k3=E.io(sg(t,t3,t3+.6));
  const m1=Math.sin(k1*Math.PI),nr=rnd(i+40)**4*5;let x=lerp(fx,a[0],k1)+(fx-540)*m1*(.35+nr*.35),y=lerp(fy,a[1],k1)+(fy-960)*m1*(.35+nr*.35),s=lerp(58,24,k1)*(1+m1*nr),ro=m1*4*(r-.5);
  if(k2>0){const m=Math.sin(k2*Math.PI);x=lerp(a[0],b[0],k2)+m*(rnd(i+5)-.5)*560;y=lerp(a[1],b[1],k2)+m*(rnd(i+6)-.5)*560;s=lerp(24,11.6,k2)*(1+m*nr*1.4);ro=m*4*(r-.5)}
  if(k3>0){const m=Math.sin(k3*Math.PI);x=lerp(b[0],c[0],k3)+m*(rnd(i+8)-.5)*700;y=lerp(b[1],c[1],k3)+m*(rnd(i+9)-.5)*420;s=lerp(11.6,tw-4,k3)*(1+m*nr*1.6);ro=m*3*(r-.5)}
  const fl=sg(t,t3+.55,t3+.9);
  if(fl<=0){const h=sg(t,t0-.03,t0+.2);if(h<1){g.save();g.translate(x,y);g.rotate(ro);g.fillStyle=OR;const z=s+3*(1-h);g.fillRect(-z/2,-z/2,z,z);g.restore()}if(h>0)A(h,()=>brick(x,y,s,ro))}
  else if(t<31.2){const w=Math.abs(Math.cos(fl*Math.PI));g.save();g.translate(c[0],c[1]);g.scale(w,1);if(fl<.5){g.fillStyle=OR;g.fillRect(-tw/2,-th/2,tw,th)}else g.drawImage(I.tim,gx*1024/GX,gy*1426/GY,1024/GX,1426/GY,-tw/2-.4,-th/2-.4,tw+.8,th+.8);g.restore()}}
 rise('years building systems',540,1290,72,t,26.75,27.95,{align:'c'});rise('where failure wasn’t an option',540,1372,50,t,26.95,28,{align:'c',wt:400,col:'rgba(255,255,255,.72)'});
 rise('concurrent users',540,1150,88,t,28.4,29.6,{align:'c'});rise('on a CRM across 50+ branded websites',540,1228,48,t,28.55,29.62,{align:'c',wt:400,col:'rgba(255,255,255,.72)'})}
function sceneTim(t){
 const c=E.io(sg(t,33.15,33.75)),z=1+.05*E.quad(sg(t,30.6,33.4));if(t<31.15&&c<=0){timText(t,c);return}
 g.save();const cx=540,cy=lerp(TY+TH/2,S9Y(0),c),px=lerp(540,170,c);
 const w=lerp(TW,44,c),h=lerp(TH,44,c),r=lerp(26,22,E.out(c))+c*0;rr(px-w/2,cy-h/2,w,h,lerp(20,400,c));g.save();g.clip();
 const iw=lerp(TW*z,Math.max(w,h)*1.3,c),ih=iw*1426/1024;g.drawImage(I.tim,px-iw/2,cy-ih/2+c*ih*.18,iw,ih);const q=g.createLinearGradient(0,TY+TH*.55,0,TY+TH);q.addColorStop(0,'rgba(10,10,10,0)');q.addColorStop(1,'rgba(10,10,10,.92)');if(t>31.15){g.globalAlpha=sg(t,31.2,31.6)*(1-c);g.fillStyle=q;g.fillRect(0,TY,W,TH);g.globalAlpha=1}
 A(E.in(sg(t,33.4,33.72)),()=>{g.fillStyle=OR;g.fillRect(0,0,W,H)});g.restore();g.lineWidth=3;g.strokeStyle=`rgba(255,255,255,${.16*(1-c)})`;g.stroke();g.restore();
 timText(t,c)}
function timText(t){rise('Hi, I’m Tim.',540,350,150,t,30.5,33,{align:'c'});
 [['Independent.',31.5],['Hands-on.',32],['Plain English.',32.5]].forEach(([s,a],i)=>rise(s,TX+50,1300+i*98,88,t,a,33.02,{col:i===2?OR:FG}))}
// ---------- scene 10: the same line, now four clear steps
const S9Y=i=>640+i*230,stp=[['01','Free 30-minute call'],['02','Process review'],['03','Fix'],['04','Hand over']],stT=[33.75,34.5,35,35.5];
function stepDot(t){let y=S9Y(0);for(let i=0;i<3;i++)y=lerp(y,S9Y(i+1),E.io(sg(t,stT[i+1]-.32,stT[i+1])));return y}
function sceneSteps(t){
 const wh=E.in(sg(t,36.42,36.85))*2100;g.save();g.translate(0,-wh);
 rise('How it works',90,400,124,t,33.6,99);rise('Fair, fixed prices agreed up front',250,S9Y(3)+165,46,t,35.75,99,{wt:400,col:'rgba(255,255,255,.72)'});
 const y=stepDot(t),col=0,top=lerp(S9Y(0),S9Y(3),col);
 if(t<36.8){g.strokeStyle='rgba(255,255,255,.12)';g.lineWidth=5;g.beginPath();g.moveTo(170,lerp(S9Y(0),S9Y(3),Math.max(col,0)));g.lineTo(170,lerp(S9Y(0),S9Y(3),E.o3(sg(t,33.8,34.3))));g.stroke();
  g.strokeStyle=OR;g.lineWidth=7;g.lineCap='round';g.beginPath();g.moveTo(170,top);g.lineTo(170,y);g.stroke()}
 stp.forEach(([n,s],i)=>{const t0=stT[i];rise(n,250,S9Y(i)-38,40,t,t0,99,{mono:1,wt:500,col:OR});rise(s,250,S9Y(i)+46,78,t,t0+.04,99);
  const p=sg(t,t0,t0+.5);if(p>0&&p<1&&i){g.strokeStyle=`rgba(255,85,0,${.8*(1-p)})`;g.lineWidth=5*(1-p)+1;g.beginPath();g.arc(170,S9Y(i),22+E.o3(p)*90,0,7);g.stroke()}
  if(col<=0&&t>t0){g.fillStyle=OR;g.beginPath();g.arc(170,S9Y(i),13,0,7);g.fill()}});
 g.restore();if(t<36.75)dot(170,y,22)}
// ---------- scene 11: button, tap, name, and back to where it began
function sceneEnd(t){
 const mv=E.io(sg(t,36.75,37.2)),x=lerp(170,540,mv),y=lerp(S9Y(3),1130,mv)-Math.sin(mv*Math.PI)*190,op=t<37.2?0:spring(t-37.2,2,8),press=Math.sin(Math.PI*sg(t,38.7,38.92))*.07,cc=E.io(sg(t,39,39.35)),YL=880,YU=1070;
 g.save();g.translate(0,1500*(1-E.out(sg(t,36.7,37.4))));
 lines(['Not sure','where to start?'],540,570,132,132,t,36.2,38.9,{align:'c'});rise('That’s what the first call is for.',540,815,64,t,36.3,38.9,{align:'c',wt:400,col:'rgba(255,255,255,.78)'});g.restore();
 const w=lerp(lerp(44,760,op),150,cc),h=lerp(lerp(44,176,op),12,cc),yy=lerp(y,YL,cc);
 if(t<39.37){glow(x,yy,lerp(120,480,op)*(1-cc*.5),.34);g.save();g.translate(x,yy);g.scale(1-press,1-press);rr(-w/2,-h/2,w,h,h/2);g.fillStyle=OR;g.fill();g.clip();
  const rp=sg(t,38.75,39.2);if(rp>0){g.fillStyle=`rgba(255,220,190,${.55*(1-rp)})`;g.beginPath();g.arc(70,10,E.o3(rp)*480,0,7);g.fill()}
  const ta=sg(t,37.35,37.55)*(1-sg(t,38.95,39.08));if(ta>0){font(68,600);g.textAlign='center';g.globalAlpha=ta;g.fillStyle=BG;g.fillText('Arrange a free call',0,23)}g.restore()}
 for(const dl of[0,.14]){const rg=sg(t,38.75+dl,39.5+dl);if(rg>0&&rg<1){g.strokeStyle=`rgba(255,85,0,${.7*(1-rg)})`;g.lineWidth=8*(1-rg)+1;const q=E.o3(rg)*420;rr(540-380-q,1130-88-q,760+q*2,176+q*2,900);g.stroke()}}
 if(t<39.35)return;
 const fold=E.io(sg(t,42.05,42.6)),q=E.out(sg(t,39.35,39.6))*(1-fold),sp=E.out(sg(t,39.35,40))*(1-fold);
 font(70,600,1);g.letterSpacing='5px';const word='BLACK : ORANGE',ww=g.measureText(word).width,o=lerp(8,ww/2+36,sp);
 glow(540,YL,620,.16*sp);
 g.save();g.beginPath();g.rect(540-o+8,YL-110,Math.max(0,2*o-16),200);g.clip();g.textAlign='center';g.fillStyle=FG;g.fillText(word,543,YL+25);g.restore();
 if(q>.02){g.save();g.strokeStyle=OR;g.lineWidth=10;g.lineCap=g.lineJoin='round';const v=q*27,z=lerp(60,24,E.out(sg(t,39.35,39.6)))*(1-fold),s=540+o;
  g.beginPath();g.moveTo(540-o,YL-v);g.lineTo(540-o-z,YL);g.lineTo(540-o,YL+v);g.moveTo(s+2,YL+v*1.25);g.lineTo(s+2+q*30,YL-v*1.25);g.moveTo(s+44*q,YL-v);g.lineTo(s+44*q+z,YL);g.lineTo(s+44*q,YL+v);g.stroke();g.restore()}
 // the dot becomes the full stop in the address, then the first frame again
 font(100,600);const l='blackorange',rgt='ltd',lw=g.measureText(l).width,rw=g.measureText(rgt).width,gp=34,x0=540-(lw+gp+rw)/2,dx=x0+lw+gp/2-3,D0=dotAt(0);
 const drop=E.io(sg(t,39.4,39.8)),home=E.io(sg(t,42.2,42.85));
 [[l,x0,0],[rgt,x0+lw+gp,.1]].forEach(([a,xx,d])=>{const k=E.out(sg(t,39.72+d,40.3+d));if(k<=0||fold>=1)return;g.save();g.beginPath();g.rect(0,YU-100,W,128);g.clip();g.translate(dx,YU+(1-k)*125);g.scale(1-fold,1);g.translate(-dx,0);g.globalAlpha=(1-fold)**1.5;g.fillStyle=FG;font(100,600);g.fillText(a,xx,0);g.restore()});
 g.save();g.globalAlpha=1-fold;rise('Free 30-minute call',540,YU+118,60,t,40.05,99,{align:'c',col:OR});rise('South Devon, and anywhere in the UK',540,YU+186,46,t,40.2,99,{align:'c',wt:400,col:'rgba(255,255,255,.75)'});g.restore();
 const pulse=t>40.3&&t<42.1?Math.exp(-((t*2)%1)*5):0;
 dot(lerp(lerp(540,dx,drop),D0.x,home),lerp(lerp(YL,YU-11,drop)-Math.sin(drop*Math.PI)*60,D0.y,home),lerp(lerp(6,11,drop)*(1+pulse*.55),D0.r,home));
 if(pulse>0){const u=(t*2)%1;g.strokeStyle=`rgba(255,85,0,${.5*(1-u)**2})`;g.lineWidth=3;g.beginPath();g.arc(dx,YU-11,12+E.o3(u)*46,0,7);g.stroke()}}
// ---------- camera knocks, backdrop, frame
const kicks=[[1,7],[1.75,8],[2.5,10],[3.25,14],[4,40],[7.5,10],[13,14],[14.5,16],[15.5,16],[19,34],[22.5,10],[22.75,10],[23,10],[23.25,10],[23.5,14],[27.75,40],[30,20],[31.6,14],[36.75,10],[41.75,14],[42.35,16]];
function shake(t){let x=0,y=0;for(const[a,m]of kicks){const d=t-a;if(d>0&&d<.6){const e=m*Math.exp(-d*9);x+=e*Math.sin(d*75+a);y+=e*Math.cos(d*68+a*3)}}return[x,y]}
function back(T,t){g.fillStyle=BG;g.fillRect(0,0,W,H);
 const a=dotAt(Math.min(t,17.95)),w={x:540+Math.sin(T*.7)*260,y:1050+Math.cos(T*.5)*320},D0=dotAt(0),k=E.io(sg(T,17.5,19)),e=E.io(sg(T,44.6,45.9));glow(lerp(lerp(a.x,w.x,k),D0.x,e),lerp(lerp(a.y,w.y,k),D0.y,e),900,.10);
 g.fillStyle='rgba(255,255,255,.055)';const o=(T*600/46)%60;for(let y=-60+o;y<H+60;y+=60)for(let x=30;x<W;x+=60)g.fillRect(x,y,2.5,2.5)}
// film time -> scene time
const clock=T=>T<6.5?T:T<15.9?T+1:T<17.1?16.9+(T-15.9)/6:T<20.05?T:T<25?T-2:T<29?T-2:T-3;
const punch=[[4,.16],[13,.05],[14.5,.05],[15.5,.05],[19,.09],[22.5,.03],[22.75,.03],[23,.03],[23.25,.03],[23.5,.04],[27.75,.09],[30,.08],[31.6,.06],[36.75,.04],[41.75,.05],[42.35,.09]];
function scene(T,tc=T){const t=clock(T);
 g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.globalCompositeOperation='source-over';g.textAlign='left';back(T,t);const[sx,sy]=shake(tc);let z=1;for(const[a,m]of punch){const d=tc-a;if(d>0&&d<1)z+=m*Math.exp(-d*6)}g.translate(540+sx,960+sy);g.scale(z,z);g.translate(-540,-960);
 if(t<8.5)sceneTangle(t);
 if(t>=8.4&&t<14)scenePages(t);
 if(t>=13.4&&t<17.5&&!(t>17.45)){sceneCard(t)}
 if(t>=17.3&&T<20.02)sceneTube(T);
 if(T>=19.8&&T<22.16)sceneTunnel(T);
 if(T>=22.1&&T<24.99)sceneBlocks(t);
 if(T>=24.98&&T<29)sceneBelt(T-2);
 if(T>=29&&t<31.3)sceneNums(t);
 if(T>=29&&t>=30.4&&t<33.75)sceneTim(t);
 if(T>=29&&t>=33.6&&t<36.9)sceneSteps(t);
 if(T>=29&&t>=36.7)sceneEnd(t);
}
// grain hides banding in the blacks
const gr=[...Array(6)].map((_,k)=>{const c=new OffscreenCanvas(270,480),q=c.getContext('2d'),d=q.createImageData(270,480);for(let i=0;i<270*480;i++){const v=rnd(i+k*7919)*255;d.data[i*4]=d.data[i*4+1]=d.data[i*4+2]=v;d.data[i*4+3]=9}q.putImageData(d,0,0);return c});
window.renderAt=(t,sub=1)=>{out.globalAlpha=1;for(let i=0;i<sub;i++){scene(Math.max(0,t+(i/sub-.5)*.5/60*(sub>1)),t);out.globalAlpha=1/(i+1);out.drawImage(fc,0,0)}out.globalAlpha=1;out.drawImage(gr[Math.floor(t*30)%6],0,0,W,H)};
window.grab=async(t,sub,q=.95)=>{renderAt(t,sub);const b=await new Promise(r=>cv.toBlob(r,'image/jpeg',q)),a=new Uint8Array(await b.arrayBuffer());let s='';for(let i=0;i<a.length;i+=32768)s+=String.fromCharCode(...a.subarray(i,i+32768));return btoa(s)};
window.ready=1;renderAt(+(new URLSearchParams(location.search).get('t')??0));
