// Starts the film. Put things several scenes share here (3D objects, the main object's shape), so joins match exactly.
import {film} from 'kit/film';
import {lerp} from 'kit';
film(import.meta.url,async S=>{
 const {W,H,U,C,g,glow,rr,wrap,rise}=S,cx=W/2,cy=H*.56,max=W*.8;
 return{cx,cy,max,
  block:(txt,sz,t,a,b,col)=>{const L=wrap(txt,sz,max);L.forEach((l,i)=>rise(l,cx,H*.3+(i-(L.length-1)/2)*sz,sz,t,a+i*.12,b,{align:'c',col,max}))},
  // the one shape that runs through the whole film: w and h say what it is right now (dot, line or button)
  shape:(w,h)=>{glow(cx,cy,420*U,.35);rr(cx-w/2,cy-h/2,w,h,h/2);g.fillStyle=C.accent;g.fill()},
  DOT:120*U,LINE:[820*U,10*U],BUTTON:[720*U,170*U],lerp}});
