"""The automatic half of a review: pictures to look at, and measurements. Used by: studio.py review VIDEO [--final]"""
import json,subprocess,sys,shutil
from pathlib import Path
import numpy as np
SAFE=(70,220,960,1500)      # left, top, right, bottom of the area clear of TikTok's buttons, caption and top bar (1080x1920)
def frames(f,w,h,fps=None): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(f),'-vf',(f'fps={fps},' if fps else '')+f'scale={w}:{h}:flags=area','-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True,check=True).stdout,np.uint8).reshape(-1,h,w,3)
def flashing(v,fps):
    """Photosensitivity: more than 3 flashes within a second over a quarter of the screen. A flash is a pair of opposite brightness jumps of 10% or more where the darker side is below 80%; strong reds count the same way."""
    x=(v/255.); x=np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4); L=x@[.2126,.7152,.0722]; s=x.sum(3)+1e-6; red=np.where(x[...,0]/s>=.8,np.maximum(0,x[...,0]-x[...,1]-x[...,2]),0); found=[]
    for S,lim in((L,.8),(red*.5,9)):
        lo=hi=S[0].copy(); d=np.zeros(S[0].shape,int); turn=np.zeros(S.shape,bool)
        for i in range(1,len(S)):
            c=S[i]; up=(c-lo>=.1)&(lo<lim)&(d<=0); dn=(hi-c>=.1)&(c<lim)&(d>=0); turn[i]=up|dn; hi=np.where(up,c,np.maximum(hi,c)); lo=np.where(dn,c,np.minimum(lo,c)); lo=np.where(up,c,lo); hi=np.where(dn,c,hi); d=np.where(up,1,np.where(dn,-1,d))
        n=np.cumsum(np.concatenate([np.zeros((1,*S[0].shape)),turn]),0); w=min(fps,len(S)); area=((n[w:]-n[:-w])>=7).mean((1,2)); found.append(area)
    area=np.maximum(*found); k=int(area.argmax()); out=[(float(area[k]),k/fps)]; bad=area>.25     # the worst moment, then every other separate one over the limit
    while bad.any():
        a=max(0,k-fps); bad[a:k+fps]=False
        if not bad.any(): break
        k=int(np.where(bad,area,0).argmax()); out.append((float(area[k]),k/fps))
    return out
def sparse(fill,fps):
    """Stretches where, over any second and a half, the middle of the picture is mostly plain background. Something passing through doesn't reset it."""
    w=int(1.5*fps); n=np.cumsum(np.r_[0,fill<.13]); bad=(n[w:]-n[:-w])>=.65*w; out=[]
    for i in np.where(bad)[0]:
        if out and i/fps<=out[-1][1]: out[-1][1]=(i+w)/fps
        else: out.append([i/fps,(i+w)/fps])
    return out
def run(v,m,f):
    from PIL import Image,ImageDraw; from playwright.sync_api import sync_playwright; from studio import page,ROOT; import build
    if not f.exists(): sys.exit(f'{f.name} does not exist yet: run draft or render first.')
    src=[p for p in (v/'source').rglob('*') if p.is_file() and 'out' not in p.relative_to(v/'source').parts]+([] if 'finals' in f.parts else [*(ROOT/'kit').glob('*.js'),*(ROOT/'kit').glob('*.py')])
    if max(p.stat().st_mtime for p in src)>f.stat().st_mtime: sys.exit(f'{f.name} is older than the source: run draft or render again first.')
    O=v/'source/out/review'; shutil.rmtree(O,ignore_errors=True); O.mkdir(parents=True); tl=build.timeline(v); must=[]; look=[]; info=[]
    W,H=m['width'],m['height']; sx,sy=W/1080,H/1920; S=(SAFE[0]*sx,SAFE[1]*sy,SAFE[2]*sx,SAFE[3]*sy) if H>W else (W*.05,H*.05,W*.95,H*.95)
    fps=30; w=64; h=round(w*H/W); V=frames(f,w,h,fps); D=len(V)/fps
    if abs(D-m['duration'])>.06: must.append((0,f"length is {D:.2f}s, not {m['duration']}s"))
    # flashing, empty and still moments
    for area,t in flashing(V,fps): (must if area>.25 else info).append((t,f'flashing: {area:.0%} of the screen flashes more than 3 times in a second (limit 25%)'))
    G=V.astype(float).mean(3); mv=np.abs(np.diff(G,axis=0)).mean((1,2)); sm=np.convolve(mv,np.ones(fps)/fps,'valid'); det=np.array([np.abs(np.diff(x,axis=0)).mean()+np.abs(np.diff(x,axis=1)).mean() for x in G])
    def runs(ok,least):
        out=[];s=None
        for i,b in enumerate([*ok,False]):
            if b and s is None: s=i
            if not b and s is not None:
                if (i-s)/fps>=least: out.append((s/fps,i/fps))
                s=None
        return out
    ch=(np.abs(G[10:]-G[:-10])>3).mean((1,2))     # share of the picture that is different a third of a second later; film grain stays under 3
    for a,b in runs(ch<.002,1.2): must.append((a,f'nothing moves from {a:.1f}s to {b+.33:.1f}s'))
    for a,b in runs(det<.9,.45): must.append((a,f'almost empty screen from {a:.1f}s to {b:.1f}s'))
    mid=V[:,round(h*.26):round(h*.81)].astype(float); bg=np.median(mid.reshape(len(mid),-1,3),1)[:,None,None]; fill=(np.abs(mid-bg).max(3)>16).mean((1,2))     # share of the middle of the picture that isn't plain background
    for a,t in sparse(fill,fps): look.append((a,f'nearly empty picture for most of {a:.1f}s to {t:.1f}s: unless the emptiness is the point, make the main thing bigger or cut the shot short'))
    P=np.pad(mv,2,constant_values=1e9); big=(mv>14)&(mv>3.5*P[1:-3])&(mv>2.2*P[3:-1])     # a hard cut, or an object that jumps for a frame or for good
    small=(mv>2)&(mv>1.8*P[1:-3])&(mv>1.8*np.minimum(P[3:-1],P[4:])); last=-9
    for k in np.where(big|small)[0]:
        t=float((k+1)/fps)
        if t-last>.2: look.append((t,'sudden jump in the picture: a glitch, or meant?'))
        last=t
    # words
    step=.1; T=np.arange(0,m['duration'],step); say={}; prev={}; small_off={}; spot={}
    with sync_playwright() as p:
        b,pg=page(p,v,m,'?scale=.25'); A=[]
        for i in range(0,len(T),40): A+=pg.evaluate('ts=>ts.map(t=>{renderAt(t,1);return window.texts})',[float(x) for x in T[i:i+40]])
        b.close()
    for t,L in zip(T,A):
        N=[x for x in L if not x.get('raw')]; L=N+[x for x in L if x.get('raw') and len(x['s'].strip())>2 and not any(min(x['r'],n['r'])>max(x['x'],n['x']) and min(x['b'],n['b'])>max(x['y'],n['y']) for n in N)]     # raw: drawn straight with g.fillText
        L=[x for x in L if x['a']>.75]
        now={}
        for x in L:
            say.setdefault(x['s'],[]).append(float(t)); spot.setdefault(x['s'],(x['x'],x['y'])); now[x['s']]=(x['x'],x['y'])
            q=prev.get(x['s']); still=q is not None and abs(q[0]-x['x'])+abs(q[1]-x['y'])<12*sx     # text on its way in or out isn't being read yet
            if not still or x['y']>=H: continue
            if x['a']>.9 and not x.get('ui') and (x['x']<S[0]-2 or x['r']>S[2]+2 or x['y']<S[1]-2 or x['b']>S[3]+2) and x['r']>0 and x['x']<W: (small_off if x['b']-x['y']<45*sx else say).setdefault(('off',x['s']),[]).append((float(t),[round(x[k]) for k in('x','y','r','b')]))
        prev=now
        for i,x in enumerate(L):
            for y in L[i+1:]:
                ox=min(x['r'],y['r'])-max(x['x'],y['x']); oy=min(x['b'],y['b'])-max(x['y'],y['y'])
                if ox>8 and oy>.25*min(x['b']-x['y'],y['b']-y['y']) and x['s']!=y['s'] and not x.get('ui') and not y.get('ui'): say.setdefault(('over',x['s'],y['s']),[]).append(float(t))
    small_off={k:v for k,v in small_off.items() if len(v)>=4}
    if small_off: look.append((min(v[0][0] for v in small_off.values()),'small text under TikTok\'s buttons, fine inside a phone screen if nobody needs to read it: '+', '.join(f'"{k[1]}"' for k in small_off)))
    bare=lambda s:''.join('#' if c.isdigit() else c for c in s)
    words=[]
    for s,ts in say.items():
        if isinstance(s,tuple):
            if s[0]=='off' and len(ts)>=4: must.append((ts[0][0],f'"{s[1]}" sits outside the area clear of TikTok\'s buttons for {len(ts)*step:.1f}s (box {ts[len(ts)//2][1]}, allowed {[round(x) for x in S]})'))
            if s[0]=='over' and len(ts)>=2: must.append((ts[0],f'"{s[1]}" overlaps "{s[2]}" for {len(ts)*step:.1f}s'))
            continue
        need=max(.8,.4+.28*len(s.split())); on=len(ts)*step; words.append((ts[0],s,on))
        typing=any(isinstance(o,str) and o!=s and o.startswith(s) and -.05<=min(q)-ts[-1]<=.3 for o,q in say.items())     # a line being typed out letter by letter
        counting=any(isinstance(o,str) and o!=s and any(c.isdigit() for c in s) and bare(o).replace('#','')==bare(s).replace('#','') and abs(spot[o][1]-spot[s][1])<20 and (abs(min(q)-ts[-1])<=.3 or abs(ts[0]-max(q))<=.3) for o,q in say.items())     # a number counting up
        if on<need and not typing and not counting: must.append((ts[0],f'"{s}" is readable for only {on:.1f}s; needs about {need:.1f}s'))
    # sound: every named moment should have a sound starting on it
    wav=v/'source/out/no-music.wav'; final=subprocess.run(['ffmpeg','-v','error','-i',str(f),'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout; x=np.frombuffer(final,np.float32); hop=80
    def onset(x): # brightness-weighted rise in level, 5ms steps
        n=(len(x)-512)//hop; F=np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x,512)[::hop][:n]*np.hanning(512))); L=np.log1p(200*F); return np.concatenate([[0]*3,np.maximum(0,L[3:]-L[:-3]).mean(1)])
    from studio import subprocess as _; fx=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(wav),'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32); ox,of=onset(x),onset(fx)
    for n,t in tl.hits().items():
        if t<.05 and np.abs(fx[:1600]).max()>.05: continue     # a sound on the very first frame has no quiet before it to rise from
        c=int((t+1/60)*200-256/80); a=max(0,c-60); seg=of[a:c+61]
        if not len(seg): continue
        k=int(seg.argmax()); near=of[max(0,c-9):c+13].max(); typical=np.median(of[max(0,c-300):c+300])
        if near<max(typical*2,.35*seg.max()): must.append((t,f'no clear sound on "{n}"; the nearest strong one is {((a+k-c)/200):+.2f}s away'))
    n=min(len(ox),len(of)); q=[]   # does the finished file's sound line up with the sound that was built?
    a,bb=ox[:n]-ox[:n].mean(),of[:n]-of[:n].mean(); c=np.fft.irfft(np.fft.rfft(a,2*n)*np.conj(np.fft.rfft(bb,2*n))); k=int(np.r_[c[:200],c[-200:]].argmax()); lag=(k if k<200 else k-400)/200
    if abs(lag)>.04: must.append((0,f'the finished sound is {lag:+.2f}s out of step with the picture'))
    # pictures to look at
    tw=230; th=round(tw*H/W)
    def sheet(ts,name,cols=8):
        im=Image.new('RGB',(cols*tw,-(-len(ts)//cols)*th),(60,60,60)); d=ImageDraw.Draw(im)
        for i,t in enumerate(ts):
            k=min(len(B)-1,max(0,round(t*bf))); im.paste(Image.fromarray(B[k]),(i%cols*tw,i//cols*th)); d.text((i%cols*tw+5,i//cols*th+4),f'{t:.2f}',fill=(255,0,255))
        im.save(O/name)
    bf=30; B=frames(f,tw-4,(th-4)//2*2,bf)
    N=24
    for i in range(0,int(np.ceil(D*2)),N): sheet([x/2 for x in range(i,min(i+N,int(D*2)))],f'watch-{i//N+1:02d}.jpg')
    for i,s in enumerate(tl.scenes): sheet([(s['start']-.75+k*.1)%D for k in range(16)],f"join-{i:02d}-{(tl.scenes[i-1]['id'])}-to-{s['id']}.jpg")
    H2=[(n,t) for n,t in tl.hits().items()]
    for n,t in H2: sheet([t-.2+k/15 for k in range(8)],f"hit-{n.replace('.','-')}.jpg")
    for t,_ in look[:12]: sheet([t-.133+k/30 for k in range(8)],f'jump-{t:06.2f}.jpg')
    R=[f'# Automatic review of {f.name}\n',f'## Must fix ({len(must)})',*[f'- {t:.1f}s: {s}' for t,s in sorted(must)],f'\n## Look at these ({len(look)})',*[f'- {t:.2f}s: {s}' for t,s in look],'\n## Measured',*[f'- {s}' for _,s in info],'\n## Every line of text, when it appears, how long it is readable',*[f'- {t:.1f}s, {o:.1f}s: {s}' for t,s,o in sorted(words)],'\n## Pictures',*[f'- {p.name}' for p in sorted(O.glob("*.jpg"))]]
    (O/'report.md').write_text('\n'.join(R)+'\n',encoding='utf8'); print('\n'.join(R[:4+len(must)+len(look)+4])); print('Full report and pictures:',O.relative_to(ROOT).as_posix()); return not must
