// Starter film: a dot asks the question, stretches into a line, opens into a button, then folds back so it loops.
// Change the words in ../video.json and the colours in ../../brand.json. Change the scenes here.
import {stage,lerp,sg,E,spring} from 'kit';
const {W,H,U,C,g,video,brand,rise,wrap,dot,glow,rr,font,start}=await stage();
const {question,answer,button}=video.words,END=video.duration,cx=W/2,cy=H*.56,max=W*.84;
const block=(txt,sz,t,a,b,col)=>{const L=wrap(txt,sz,max);L.forEach((l,i)=>rise(l,cx,H*.3+(i-(L.length-1)/2)*sz,sz,t,a+i*.12,b,{align:'c',col,max}))};
start(t=>{
 const back=E.io(sg(t,END-.8,END-.1)),line=E.io(sg(t,2.6,3)),open=t<4.9?0:spring(t-4.9,2,8),pulse=1+.08*Math.exp(-((t*2)%1)*5);
 glow(cx,cy,900*U,.1);
 block(question,150*U,t,-.02,2.5);
 block(answer,130*U,t,3,END-.85,C.accent);
 // one shape all the way through: dot, line, button, dot
 const w=lerp(lerp(lerp(120,820,line),720,Math.min(1,open)),120,back)*U,h=lerp(lerp(lerp(120,10,line),170*Math.max(open,.06),sg(t,4.88,4.9)),120,back)*U*(line>0&&back<1?1:pulse);
 glow(cx,cy,420*U,.35);rr(cx-w/2,cy-h/2,w*(line>0?1:pulse),h,h/2);g.fillStyle=C.accent;g.fill();
 const a=sg(t,5.1,5.3)*(1-sg(t,END-.85,END-.7));if(a>0){g.globalAlpha=a;font(66*U);g.textAlign='center';g.fillStyle=C.background;g.fillText(button,cx,cy+23*U);g.globalAlpha=1}
 rise(brand.website,cx,cy+240*U,80*U,t,5.4,END-.85,{align:'c',max});
});
