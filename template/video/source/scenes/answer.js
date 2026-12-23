// The line opens into a button, then folds back into the opening dot so the film loops.
import {sg,E,spring} from 'kit';
export default async S=>{const {U,H,C,g,font,rise,brand,video,block,shape,DOT,LINE,BUTTON,lerp,cx,cy,max,glow}=S;
 return(t,hit,dur)=>{const o=spring(t-hit.button,2,8),back=E.io(sg(t,dur-.8,dur)),w=lerp(lerp(LINE[0],BUTTON[0],o),DOT*1.08,back),h=lerp(lerp(LINE[1],BUTTON[1],o),DOT*1.08,back);
  glow(cx,cy,900*U,.1);block(video.words.answer,130*U,t,0,dur-.85,C.accent);shape(w,Math.max(2,h));
  const a=sg(t,hit.button+.2,hit.button+.4)*(1-sg(t,dur-.85,dur-.7));if(a>0){g.globalAlpha=a;font(66*U);g.textAlign='center';g.fillStyle=C.background;g.fillText(video.words.button,cx,cy+23*U);g.globalAlpha=1}
  rise(brand.website,cx,cy+240*U,80*U,t,hit.button+.4,dur-.85,{align:'c',max})}}
