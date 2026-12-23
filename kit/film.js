// Runs a film made of separate scene files. timeline.json is the only place times are written; audio.py reads the same file.
//   timeline.json: {"bpm":120,"unit":"beats","scenes":[{"id":"hook","length":16,"hits":{"drop":6}}]}   (unit: beats or seconds)
//   film.js:            import {film} from 'kit/film'; film(import.meta.url, async S=>({...things several scenes share}));
//   scenes/NAME.js:     export default async S => { load things once; return (t,hit,dur) => { draw this scene, t seconds into it } }
// S = everything from kit.js stage(), plus whatever film.js shares. hit.NAME = that moment's time inside the scene.
import {stage} from 'kit';
export async function film(url,share){
 const S=await stage(),q=S.query,tl=await(await fetch(new URL('timeline.json',url))).json(),u=tl.unit==='beats'?60/tl.bpm:1;S.beat=60/tl.bpm;
 Object.assign(S,share?await share(S):{});
 let at=0;const only=q.get('scenes')?.split(','),L=[];
 for(const s of tl.scenes){const x={...s,seconds:s.length*u,start:at,hits:Object.fromEntries(Object.entries(s.hits??{}).map(([k,v])=>[k,v*u]))};at+=x.seconds;L.push(x);
  const f=new URL(`scenes/${s.id}.js`,url),here=(!only||only.includes(s.id))&&(await fetch(f,{method:'HEAD'})).ok;if(!here&&!only)console.warn(`scenes/${s.id}.js is not made yet: left blank`);
  x.draw=here?await(await import(f)).default(S):()=>{}}
 if(Math.abs(at-S.video.duration)>1e-3)throw Error(`timeline.json adds up to ${at}s but video.json says ${S.video.duration}s`);
 window.scenes=L.map(({id,start,seconds,hits})=>({id,start,seconds,hits}));
 S.start((t,tc)=>{const s=L.findLast(s=>tc>=s.start-1e-6)??L[0];s.draw(Math.min(s.seconds,Math.max(0,t-s.start)),s.hits,s.seconds)});
}
