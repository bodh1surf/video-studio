// The dot asks the question, then stretches into a line. The next scene starts from exactly that line.
import {sg,E} from 'kit';
export default async S=>{const {U,g,video,block,shape,DOT,LINE,lerp,cx,cy,glow}=S;
 return(t,hit,dur)=>{const k=E.io(sg(t,hit.line-.25,dur)),p=lerp(1+.08*Math.exp(-((t*2)%1)*5),1,k);
  glow(cx,cy,900*U,.1);block(video.words.question,150*U,t,-.02,dur-.5);shape(lerp(DOT*p,LINE[0],k),lerp(DOT*p,LINE[1],k))}}
