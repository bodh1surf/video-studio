"""Pictures for films made of scenes: renders only what changed, using several browsers at once."""
import hashlib,json,subprocess,sys,base64,os,time
from pathlib import Path
class Turn:
    """One film renders at a time on this computer; the others wait. Windows lets go of the lock by itself if a render is stopped."""
    def __enter__(self):
        import tempfile
        self.f=open(Path(tempfile.gettempdir())/'video-studio-render.lock','a+b'); told=False
        try: import msvcrt
        except ImportError: return self
        while True:
            try: self.f.seek(0); msvcrt.locking(self.f.fileno(),msvcrt.LK_NBLCK,1); return self
            except OSError:
                if not told: print('  waiting: another film is rendering',flush=True); told=True
                time.sleep(3)
    def __exit__(self,*_): self.f.close()
CHUNK=2.5      # seconds of film per piece
def quality(m,draft): return dict(scale=.5,fps=30,blur=2) if draft else dict(scale=1,fps=m['fps'],blur=m['blur'])
def timeline(v): sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'kit')); from timeline import Timeline; return Timeline(v/'source/timeline.json')
def pieces(v,m,q,only=None):
    """[(scene, piece number, start, frames, file)] in film order. A piece's name is a fingerprint of everything that can change it."""
    from studio import ROOT
    S=v/'source'; h=lambda *fs:hashlib.sha256(b''.join(p.read_bytes() for p in fs)).hexdigest()
    shared=h(*sorted([*(ROOT/'kit').glob('*.js'),*S.glob('*.js'),S/'index.html',v.parent/'brand.json',*[p for p in S.rglob('*') if p.is_file() and 'assets' in p.parts]]))+json.dumps([q,{k:x for k,x in m.items() if k not in('version','duration','title','music','cover')}])
    out=[]; t=0; fps=q['fps']
    for s in timeline(v).scenes:
        a,b=round(t*fps),round((t+s['seconds'])*fps); t+=s['seconds']; s={k:x for k,x in s.items() if k!='start'}
        if only and s['id'] not in only: continue
        n=max(1,round((b-a)/fps/CHUNK)); key=shared+json.dumps(s,sort_keys=True)+(h(f) if (f:=S/'scenes'/f"{s['id']}.js").exists() else 'blank')
        for k in range(n):
            x,y=a+(b-a)*k//n,a+(b-a)*(k+1)//n; name=hashlib.sha256(f'{key}{x-a}{y-a}'.encode()).hexdigest()[:20]
            out.append((s['id'],k,x,y-x,S/'out/pieces'/f'{name}.mp4'))
    return out
def worker(v,spec):
    from playwright.sync_api import sync_playwright
    from studio import page
    J=json.loads(Path(spec).read_text()); q=J['q']
    with sync_playwright() as p:
        b,pg=page(p,v,None,f"?scale={q['scale']}")
        for a,n,f in J['jobs']:
            tmp=f.replace('.mp4','.tmp.mp4'); e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate',str(q['fps']),'-i','-','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',tmp],stdin=subprocess.PIPE)
            for i in range(a,a+n): e.stdin.write(base64.b64decode(pg.evaluate('([t,s])=>grab(t,s)',[i/q['fps'],q['blur']])))
            e.stdin.close()
            if e.wait(): sys.exit('ffmpeg failed')
            os.replace(tmp,f)
        b.close()
def build(v,m,draft=False,only=None,workers=4):
    q=quality(m,draft); P=pieces(v,m,q,only); O=v/'source/out'; (O/'pieces').mkdir(parents=True,exist_ok=True); todo=[x for x in P if not x[4].exists()]
    print(f'  picture: {len(todo)} of {len(P)} pieces need rendering'+(f" ({', '.join(dict.fromkeys(x[0] for x in todo))})" if todo else ''),flush=True)
    for attempt in range(2):
        todo=[x for x in todo if not x[4].exists()]
        if not todo: break
        W=min(workers,len(todo)); R=[]; turn=Turn().__enter__()
        for w in range(W):
            f=O/f'jobs{w}.json'; f.write_text(json.dumps(dict(q=q,jobs=[[a,n,str(o)] for _,_,a,n,o in todo[w::W]])))
            R.append(subprocess.Popen([sys.executable,str(Path(__file__).with_name('studio.py')),'part',str(v.relative_to(v.parents[2]).as_posix()),str(f)],stderr=subprocess.PIPE,text=True))
        err=[r.communicate()[1] for r in R]; turn.__exit__()
    if any(not x[4].exists() for x in P): sys.exit('Picture failed: '+''.join(err)[-900:])
    keep={x[4].name for x in P}     # clear out pieces nothing has used for a while; recent ones may belong to the other quality or an undo
    for f in (O/'pieces').glob('*.mp4'):
        if f.name in keep: os.utime(f)
        elif time.time()-f.stat().st_mtime>14*86400: f.unlink()
    L=O/'pieces.txt'; L.write_text(''.join(f"file 'pieces/{x[4].name}'\n" for x in P)); return L,q
