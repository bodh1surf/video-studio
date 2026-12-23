"""Close-up strips for scene inspectors: ten frames a second, twelve to a picture, time on each. Used by `studio.py strips`."""
import subprocess
from concurrent.futures import ThreadPoolExecutor
from studio import ROOT
import build
FONT='C\\:/Windows/Fonts/arialbd.ttf'
def run(v,src=None):
    f=src or v/'source/out/draft.mp4'; O=v/'source/out/strips'; O.mkdir(parents=True,exist_ok=True); J=[]; tl=build.timeline(v); end=sum(s['seconds'] for s in tl.scenes)
    for s in tl.scenes:
        x=max(0,s['start']-.3); e=min(end,s['start']+s['seconds']+.3); k=0
        while x<e-.05: J.append((s['id'],k,x)); k+=1; x+=1.2
        print(f"{s['id']}: {k} pictures")
    def go(j):
        n,k,x=j; t=f"drawtext=fontfile='{FONT}':text='%{{pts\\:flt\\:{x:.3f}}}':x=6:y=6:fontsize=22:fontcolor=cyan:box=1:boxcolor=black"
        subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{x:.3f}','-t','1.2','-i',str(f),'-vf',f'fps=10,scale=400:-1,{t},tile=6x2:padding=4','-frames:v','1','-q:v','3',str(O/f'{n}-{k:02d}.jpg')],check=True)
    with ThreadPoolExecutor(3) as p: list(p.map(go,J))
    print(f'Saved {len(J)} pictures in {O.relative_to(ROOT).as_posix()}')
