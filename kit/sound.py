"""Shared sound kit. Effects and music are kept apart, so every film can also be saved without its music.
from sound import Score; s=Score(); s.fx(s.impact(),'hook.drop',.8); s.music(s.pluck(60),0,.2); s.save()
Times are seconds, or names from timeline.json. s.sample('whoosh') loads a recorded effect (see: studio.py library)."""
import numpy as np, subprocess, re, wave, os, json
from pathlib import Path
from timeline import Timeline
LIB=Path(__file__).resolve().parent.parent/'library'
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000
hz=lambda m:440*2**((m-69)/12)          # musical note number to pitch (60 = middle C)
T=lambda d:np.arange(int(d*SR))/SR
def flt(x,f,kind='low',o=2): return sosfilt(butter(o,np.array(f)/(SR/2),kind,output='sos'),x)
def loudness(f):
    e=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+)',e)[-1])
class Score:
    def __init__(s,duration=None,seed=7):
        s.tl=Timeline() if os.path.exists('timeline.json') else None; s.d=duration=duration or s.tl.duration; s.style=os.environ.get('MUSIC','a'); s.n=int(SR*duration); s.R=np.random.default_rng(seed); s.bus={k:np.zeros((2,s.n,2)) for k in('fx','music')}
    def noise(s,d): return s.R.standard_normal(int(d*SR))
    def music(s,x,t,gain=.2,pan=0,room=.2): s.fx(x,t,gain,pan,room,'music')
    def fx(s,x,t,gain=.3,pan=0,room=.2,bus='fx'):
        """place sound x at t seconds; pan -1 left to 1 right; room = echo amount"""
        if isinstance(t,str): t=s.tl.at(t)
        i=int((t+1/60)*SR); x=x[:max(0,s.n-i)]
        if i<0 or not len(x): return
        st=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*gain; s.bus[bus][0][i:i+len(x)]+=st; s.bus[bus][1][i:i+len(x)]+=st*room
    def sample(s,name,gain_to=.8):
        """a recorded effect from library/ as raw sound"""
        f=next(iter(sorted(LIB.rglob(name+'.*'))),None)
        if not f: raise SystemExit(f'No sound called {name}. Run: python tools/studio.py library')
        x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(f),'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float); return x/max(np.abs(x).max(),1e-9)*gain_to
    def play(s,name,t,gain=.3,pan=0,room=.1,bus='fx',rate=1):
        """a recorded effect placed so its sync point (the hit, or the middle of a whoosh) lands exactly on t"""
        x=s.sample(name); d=next((q for q in s._kit() if q['id']==name),None); a=d['sync']['at'] if d else int(np.abs(x).argmax())/SR
        if rate!=1: x=np.interp(np.arange(0,len(x)-1,rate),np.arange(len(x)),x); a/=rate
        t=(s.tl.at(t) if isinstance(t,str) else t)-a
        if t<-1/60: x=x[int(-t*SR):]; t=-1/60
        s.fx(x,t,gain,pan,room,bus)
    def _kit(s):
        if not hasattr(s,'_k'): s._k=json.loads((LIB/'sfx-kit/sounds.json').read_text(encoding='utf8'))['sounds']
        return s._k
    def duck(s,t,depth=.6,hold=.25):
        """dip the music for a moment so a big hit has room"""
        t=s.tl.at(t) if isinstance(t,str) else t; n=np.arange(s.n)/SR; s.bus['music']*=(1-depth*np.where(n<t,np.exp(np.minimum(n-t,0)/.02),np.exp(-np.maximum(n-t-hold,0)/.25)))[None,:,None]
    # --- instruments
    def pluck(s,m,d=.5): t=T(d*4); f=hz(m); return (np.sin(2*np.pi*f*t)+.45*np.sin(4*np.pi*f*t)*np.exp(-t*9))*np.minimum(t/.003,1)*np.exp(-t/(d*.55))
    def bell(s,m,d=1.4): t=T(d*3); f=hz(m); return np.sin(2*np.pi*f*t+1.6*np.exp(-t*5)*np.sin(2*np.pi*f*3.5*t))*np.minimum(t/.002,1)*np.exp(-t/(d*.5))
    def pad(s,notes,d): t=T(d+1); x=sum(np.sin(2*np.pi*hz(m+e)*k*t+m*k)/k for m in notes for e in(-.05,.05) for k in range(1,6)); return flt(x,1400)*np.minimum(t/.35,1)*np.clip(d+1-t,0,1)/len(notes)
    # --- effects
    def thud(s,f=48,d=.45): t=T(d*3); return np.sin(2*np.pi*np.cumsum(f*(1+3*np.exp(-t*32)))/SR)*np.exp(-t/d)
    def impact(s): x=s.thud(44,.5); n=flt(s.noise(.5),[200,3800],'band')*np.exp(-T(.5)/.07)*.25; x[:len(n)]+=n; return x
    def click(s,f=2500): t=T(.08); return np.sin(2*np.pi*f*t)*np.exp(-t/.012)
    def wood(s,f=500): t=T(.3); return np.sin(2*np.pi*f*t)*np.exp(-t/.05)+.6*np.sin(2*np.pi*f*2.71*t)*np.exp(-t/.02)
    def sweep(s,f0,f1,d): t=T(d); return np.sin(2*np.pi*np.cumsum(f0*(f1/f0)**(t/d))/SR)*np.sin(np.pi*t/d)
    def whoosh(s,d,peak=.6,lo=300,hi=5000):
        n=s.noise(d); k=np.linspace(0,1,len(n)); o=np.zeros(len(n)); L=1024; w=np.hanning(L); fr=np.fft.rfftfreq(L,1/SR)
        for i in range(0,len(n)-L,L//2):
            f=lo*(hi/lo)**(1-abs(k[i+L//2]-peak)/max(peak,1-peak)); o[i:i+L]+=np.fft.irfft(np.fft.rfft(n[i:i+L]*w)*np.exp(-(np.log2((fr+1)/f)/.6)**2))
        o*=np.where(k<peak,(k/peak)**2.2,((1-k)/(1-peak))**1.6); return o/np.abs(o).max()
    def save(s,target=-14):
        """writes out/mix.wav (everything) and out/no-music.wav (effects only), both at the usual social-media loudness"""
        s._write(s.bus['fx']+s.bus['music'],'out/mix.wav',target); s._write(s.bus['fx'],'out/no-music.wav',target-2)
    def _write(s,b,name,target):
        """room echo, gentle limiting, loudness"""
        R=np.random.default_rng(3); ir=np.stack([flt(R.standard_normal(int(1.9*SR)),[250,6500],'band') for _ in(0,1)],1)*np.exp(-T(1.9)/.42)[:,None]; ir/=np.sqrt((ir**2).sum(0))
        x=b[0]+.35*np.stack([fftconvolve(b[1][:,k],ir[:,k])[:s.n] for k in(0,1)],1); f=int(.05*SR); x[-f:]*=np.linspace(1,0,f)[:,None]
        x/=max(np.abs(x).max(),1e-9); x=np.tanh(x*1.6)*.8/np.tanh(1.6); os.makedirs('out',exist_ok=True); raw=name.replace('.wav','-raw.wav')
        with wave.open(raw,'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes())
        g=target-loudness(raw)[0]
        for _ in range(3):
            subprocess.run(['ffmpeg','-v','error','-y','-i',raw,'-af',f'highpass=f=34,volume={g}dB,aresample=192000,alimiter=limit=0.82:attack=2:release=60:level=false,aresample=48000',name],check=True); l=loudness(name); g+=target-l[0]
        print(f'{name}: {l[0]} LUFS, peak {l[1]}')
