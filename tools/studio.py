"""Video studio.   python tools/studio.py COMMAND [VIDEO] [options]     (VIDEO can be part of a name)

  list                                      every category, video and finished file
  new CATEGORY "TITLE" [--format vertical|square|wide] [--seconds 8]
  research VIDEO "NAME or LINK" [--pick N]   gather facts, screens, colours and fonts
  preview VIDEO                             watch and scrub it in your browser
  sheet VIDEO [seconds ...]                 one picture of many frames, for checking
  audio VIDEO                               rebuild the sound
  draft VIDEO                               quick half-size version of the whole film, saved in source/out/
  sample VIDEO --scenes a,b                 full-quality sample of those scenes, once with each music choice (--quick: half size, to check it first)
  review VIDEO [--final]                    frames to look at and automatic checks, saved in source/out/review/
  strips VIDEO [--final]                    ten frames a second of every scene, for close inspection, saved in source/out/strips/
  library                                   download the free sound effects (once)
  render VIDEO                              sound, picture, checks and phone copy, saved in finals/
  check VIDEO                               re-run the checks on the finished file
"""
import sys,os,re,json,shutil,argparse,subprocess,threading,functools,http.server,base64,io,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parent.parent; VIDS=ROOT/'videos'; PARTS=8; WORKERS=4
FORMATS={'vertical':(1080,1920),'square':(1080,1080),'wide':(1920,1080)}
slug=lambda s:re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')
load=lambda p:json.loads(p.read_text(encoding='utf8'))
def videos(): return sorted(p.parent for p in VIDS.glob('*/*/video.json'))
def find(q):
    if not q: sys.exit('Which video? Run "list" to see them.')
    q=q.replace('\\','/').strip('/'); m=[v for v in videos() if v.relative_to(ROOT).as_posix()==q or v.relative_to(VIDS).as_posix()==q] or [v for v in videos() if q.lower() in v.relative_to(VIDS).as_posix()]
    if len(m)!=1: sys.exit(('No video matches' if not m else 'More than one video matches')+f' "{q}":\n'+'\n'.join('  '+v.relative_to(VIDS).as_posix() for v in (m or videos())))
    return m[0]
def final(v,m,tag=''): return v/'finals'/f"{slug(m['title'])}-v{m['version']}{tag}.mp4"
def ff(*a): subprocess.run(['ffmpeg','-v','error','-y',*map(str,a)],check=True)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
    def end_headers(s): s.send_header('Cache-Control','no-store'); super().end_headers()
def serve():
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT))); threading.Thread(target=s.serve_forever,daemon=True).start(); return s.server_port
def page(p,v,m,query=''):
    b=p.chromium.launch(channel='chrome',args=(['--use-angle=d3d11'] if os.name=='nt' else [])+['--enable-gpu','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':540,'height':960}); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.goto(f'http://127.0.0.1:{serve()}/{v.relative_to(ROOT).as_posix()}/source/index.html{query}')
    for _ in range(3):
        try: pg.wait_for_function('window.ready',timeout=20000); return b,pg
        except Exception: pg.reload()
    b.close(); sys.exit('The film did not load: '+'; '.join(errs[-2:] or ['no error given']))
def cmd_list(a):
    for c in sorted(p for p in VIDS.iterdir() if p.is_dir()):
        print(c.name)
        for v in videos():
            if v.parent==c:
                m=load(v/'video.json'); print(f"  {v.name}   {m['duration']}s {m['width']}x{m['height']}")
                for f in sorted((v/'finals').glob('*.mp4')): print(f'      {f.name}  {f.stat().st_size/1e6:.0f} MB')
def cmd_new(a):
    if not slug(a.video or '') or not slug(a.rest[0] if a.rest else ''): sys.exit('Use: new CATEGORY "TITLE"')
    title=a.rest[0]; c=VIDS/slug(a.video); v=c/f"{time.strftime('%Y-%m')}-{slug(title)}"
    if v.exists(): sys.exit(f'{v.relative_to(ROOT)} already exists.')
    if a.seconds<8: sys.exit('The starter film needs at least 8 seconds.')
    first=not (c/'brand.json').exists(); shutil.copytree(ROOT/'template/video',v)
    if first: b=load(ROOT/'template/brand.json'); b['name']=a.video; (c/'brand.json').write_text(json.dumps(b,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    w,h=FORMATS[a.format]; m=dict(title=title,version=1,width=w,height=h,fps=60,duration=a.seconds,blur=8,words=dict(question='What is the question?',answer='Here is the answer',button='Get in touch'))
    (v/'video.json').write_text(json.dumps(m,indent=2,ensure_ascii=False)+'\n',encoding='utf8'); print('Created',v.relative_to(ROOT).as_posix())
    if first: print('New category: set its colours and website in',(c/'brand.json').relative_to(ROOT).as_posix())
def cmd_preview(a):
    import webbrowser
    v=find(a.video); u=f'http://127.0.0.1:{serve()}/tools/preview.html?v={v.relative_to(ROOT).as_posix()}'; print(u,'\nPress Ctrl+C to stop.'); webbrowser.open(u)
    try:
        while True: time.sleep(1)
    except KeyboardInterrupt: pass
def cmd_research(a):
    import research; v=find(a.video)
    if not a.rest: sys.exit('Add the app name or website link.')
    research.run(v/'research',a.rest[0],a.pick,a.country)
def cmd_sheet(a):
    from playwright.sync_api import sync_playwright
    from PIL import Image,ImageDraw
    v=find(a.video); m=load(v/'video.json'); ts=[float(x) for x in a.rest] or [m['duration']*(i+.5)/24 for i in range(24)]
    w,c=(300,6) if len(ts)>8 else (460,4); h=round(w*m['height']/m['width']); im=Image.new('RGB',(c*w,-(-len(ts)//c)*h),(60,60,60)); d=ImageDraw.Draw(im)
    with sync_playwright() as p:
        b,pg=page(p,v,m)
        for i,t in enumerate(ts): im.paste(Image.open(io.BytesIO(base64.b64decode(pg.evaluate('([t])=>grab(t,3)',[t])))).resize((w-4,h-4)),(i%c*w,i//c*h)); d.text((i%c*w+6,i//c*h+4),f'{t:.2f}',fill=(0,255,255))
        b.close()
    o=v/'source/out'; o.mkdir(exist_ok=True); im.save(o/'sheet.png'); print('Saved',(o/'sheet.png').relative_to(ROOT).as_posix())
def cmd_audio(a,style='a'):
    v=find(a.video); (v/'source/out').mkdir(exist_ok=True); subprocess.run([sys.executable,'audio.py'],cwd=v/'source',env={**os.environ,'PYTHONPATH':str(ROOT/'kit'),'MUSIC':style},check=True)
def cmd_part(a):   # one slice of the picture, run in its own process
    from playwright.sync_api import sync_playwright
    v=find(a.video)
    if a.rest[0].endswith('.json'): import build; return build.worker(v,a.rest[0])
    m=load(v/'video.json'); k=int(a.rest[0]); n=round(m['fps']*m['duration']); s,z=n*k//PARTS,n*(k+1)//PARTS; o=v/f'source/out/part{k}.mp4'
    with sync_playwright() as p:
        b,pg=page(p,v,m)
        e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate',str(m['fps']),'-i','-','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',str(o)],stdin=subprocess.PIPE)
        for f in range(s,z): e.stdin.write(base64.b64decode(pg.evaluate('([t,s])=>grab(t,s)',[f/m['fps'],m['blur']])))
        e.stdin.close(); b.close()
        if e.wait(): sys.exit('ffmpeg failed')
def scenes(v): return (v/'source/timeline.json').exists()
def join(v,m,q,L,wav,out,crf=19):
    ff('-f','concat','-safe','0','-r',q['fps'],'-i',L,'-i',wav,'-map','0:v','-map','1:a','-c:v','libx264','-preset','fast','-crf',crf,'-maxrate','28M','-bufsize','40M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-r',q['fps'],'-c:a','aac','-b:a','256k','-movflags','+faststart',out)
def cmd_draft(a):
    import build; v=find(a.video); m=load(v/'video.json'); cmd_audio(a,m.get('music','a')); L,q=build.build(v,m,draft=True); O=v/'source/out'
    join(v,m,q,L,O/'mix.wav',O/'draft.mp4',23); print('Saved',(O/'draft.mp4').relative_to(ROOT).as_posix())
def cmd_sample(a):
    import build,numpy as np; from scipy.io import wavfile
    v=find(a.video); m=load(v/'video.json'); O=v/'source/out'; want=(a.scenes or '').split(','); tl=build.timeline(v)
    if not a.scenes or any(s not in tl.by for s in want): sys.exit('Use --scenes with names from timeline.json: '+', '.join(tl.by))
    L,q=build.build(v,m,only=want,draft=a.quick)
    from sound import loudness
    for style in 'ab':
        cmd_audio(a,style); sr,x=wavfile.read(O/'mix.wav'); f=int(.03*sr); cut=[]
        N=[s['id'] for s in tl.scenes]
        for i,s in enumerate(tl.scenes):
            if s['id'] not in want: continue
            y=x[round(s['start']*sr):round((s['start']+s['seconds'])*sr)].astype(float)
            if i==0 or N[i-1] not in want: y[:f]*=np.linspace(0,1,f)[:,None]          # fade only where the film was cut
            if i==len(N)-1 or N[i+1] not in want: y[-f:]*=np.linspace(1,0,f)[:,None]
            cut.append(y)
        y=np.concatenate(cut); top=np.iinfo(x.dtype).max if np.issubdtype(x.dtype,np.integer) else 1.; wavfile.write(O/'sample.wav',sr,y.astype(x.dtype))
        g=min(10**((-14-loudness(O/'sample.wav')[0])/20),.85*top/np.abs(y).max()); wavfile.write(O/'sample.wav',sr,(y*g).astype(x.dtype))     # both choices equally loud, so neither wins on volume
        join(v,m,q,L,O/'sample.wav',O/f'sample-{style}.mp4'); print('Saved',(O/f'sample-{style}.mp4').relative_to(ROOT).as_posix())
def cmd_strips(a): import scene_strips; v=find(a.video); m=load(v/'video.json'); scene_strips.run(v,final(v,m) if a.final else None)
def cmd_review(a): import review; v=find(a.video); m=load(v/'video.json'); sys.exit(0 if review.run(v,m,final(v,m) if a.final else v/'source/out/draft.mp4') else 1)
def cmd_library(a):
    d=ROOT/'library/sfx-kit'
    if d.exists(): print('Already downloaded.'); return
    subprocess.run(['git','clone','-q','--depth','1','https://github.com/wyzowl/sfx-kit.git',str(d)],check=True); print('Saved in library/sfx-kit (free for any use, CC0). Browse library/sfx-kit/catalogue.md')
def phone(v,m,src,F):
    kb=min(12000,int(24e6*8/1000/m['duration'])-200); P=v/'source/out/phone.mp4'   # phone copy stays under about 25 MB
    ff('-i',src,'-c:v','libx264','-preset','medium','-b:v',f'{kb}k','-maxrate',f'{kb*2}k','-bufsize',f'{kb*3}k','-vf','hqdn3d=1.5:1.5:3:3','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',P); os.replace(P,F)
def render_scenes(a,v,m,F):
    import build; O=v/'source/out'; cmd_audio(a,m.get('music','a')); L,q=build.build(v,m); F.parent.mkdir(exist_ok=True); tmp=O/'joined.mp4'; join(v,m,q,L,O/'mix.wav',tmp)
    if not check(tmp,m): sys.exit('Not saved to finals: a check failed.')
    N=O/'nomusic.mp4'; ff('-i',tmp,'-i',O/'no-music.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',N)
    phone(v,m,tmp,final(v,m,'-phone')); os.replace(tmp,F); os.replace(N,final(v,m,'-no-music')); t=m.get('cover')
    if t is not None: ff('-ss',t,'-i',F,'-frames:v','1','-q:v','2',final(v,m,'-cover').with_suffix('.jpg'))
    print('Saved',F.relative_to(ROOT).as_posix(),'with a no-music version, a phone copy'+(' and a cover' if t is not None else ' (set "cover" to a time in video.json for a cover picture)'))
def cmd_render(a):
    v=find(a.video); m=load(v/'video.json'); F=final(v,m); O=v/'source/out'
    if F.exists() and not a.replace: sys.exit(f'{F.name} already exists. Raise "version" in video.json to make a new one, or add --replace.')
    if scenes(v): return render_scenes(a,v,m,F)
    for p in O.glob('part*.mp4'): p.unlink()
    def part(k):
        for _ in range(2):
            r=subprocess.run([sys.executable,__file__,'part',v.relative_to(ROOT).as_posix(),str(k)],capture_output=True,text=True)
            if r.returncode==0: print(f'  picture {k+1}/{PARTS} done',flush=True); return
        raise SystemExit(f'Part {k+1} failed: '+(r.stderr or r.stdout)[-600:])
    cmd_audio(a)
    with ThreadPoolExecutor(WORKERS) as x: list(x.map(part,range(PARTS)))
    (O/'parts.txt').write_text(''.join(f"file 'part{k}.mp4'\n" for k in range(PARTS))); F.parent.mkdir(exist_ok=True); tmp=O/'joined.mp4'
    ff('-f','concat','-safe','0','-i',O/'parts.txt','-i',O/'mix.wav','-map','0:v','-map','1:a','-c:v','libx264','-preset','fast','-crf','19','-maxrate','28M','-bufsize','40M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-t',m['duration'],tmp)
    if not check(tmp,m): sys.exit('Not saved to finals: a check failed.')
    phone(v,m,tmp,final(v,m,'-phone')); os.replace(tmp,F); print('Saved',F.relative_to(ROOT).as_posix(),'and a phone copy')
def check(f,m):
    import numpy as np; sys.path.insert(0,str(ROOT/'kit')); from sound import loudness
    s=json.loads(subprocess.run(['ffprobe','-v','error','-show_streams','-of','json',str(f)],capture_output=True,text=True).stdout)['streams']; vs=next(x for x in s if x['codec_type']=='video')
    v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(f),'-vf','scale=96:96','-pix_fmt','gray','-f','rawvideo','-'],capture_output=True).stdout,np.uint8).reshape(-1,96,96).astype(np.float32)
    d=np.abs(np.diff(v,axis=0)).mean((1,2)); still=np.convolve(d,np.ones(m['fps']),'valid')/m['fps']<.02; l,pk=loudness(str(f)); fps=m['fps']
    R=[('size',(vs['width'],vs['height'])==(m['width'],m['height']),f"{vs['width']}x{vs['height']}"),('frames',len(v)==round(fps*m['duration']),len(v)),('sound present',any(x['codec_type']=='audio' for x in s),''),
       ('loudness',abs(l+14)<1.5,f'{l} LUFS'),('no distortion',pk<=-.9,f'peak {pk}'),('no blank frames',v.std((1,2)).min()>.15 or v.mean((1,2)).min()>40,''),('never frozen for 1s',not still.any(),'')]
    for n,ok,x in R: print('  PASS' if ok else '  FAIL',n,x)
    j=[round(float(k+1)/fps,2) for k in np.where((d>9)&(d>4*np.median(d))&(d>1.6*np.concatenate([[1e9],d[:-1]])))[0]]
    if j: print('  Look at these fast changes, in case one is a glitch:',j[:20])
    return all(ok for _,ok,_ in R)
def cmd_check(a):
    v=find(a.video); m=load(v/'video.json'); f=final(v,m)
    if not f.exists(): sys.exit(f'{f.name} has not been rendered yet.')
    sys.exit(0 if check(f,m) else 1)
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf8'); p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('command',choices=['list','new','research','preview','sheet','audio','draft','sample','review','strips','library','render','check','part'],metavar='COMMAND'); p.add_argument('video',nargs='?'); p.add_argument('rest',nargs='*')
    p.add_argument('--format',choices=FORMATS,default='vertical'); p.add_argument('--seconds',type=float,default=8); p.add_argument('--pick',type=int); p.add_argument('--scenes'); p.add_argument('--final',action='store_true'); p.add_argument('--quick',action='store_true'); p.add_argument('--country',default='gb'); p.add_argument('--replace',action='store_true'); a=p.parse_args(); globals()['cmd_'+a.command](a)
