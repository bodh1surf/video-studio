"""Original score and effects, synthesised from scratch. Times match film.js; each hit lands one frame after picture."""
import numpy as np, subprocess, re, wave
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; D=46; OFF=0; N=SR*D; F1=1/60; R=np.random.default_rng(7)
mus=np.zeros((N,2)); fx=np.zeros((N,2)); wet=np.zeros((N,2))
def T(d): return np.arange(int(d*SR))/SR
def flt(x,f,kind='low',o=2): return sosfilt(butter(o,np.array(f)/(SR/2),kind,output='sos'),x)
def put(bus,x,t,g=1,pan=0,send=0,sync=True):
    i=int((t+(OFF if bus is fx else 0)+(F1 if sync else 0))*SR); x=x[:max(0,N-i)]
    if i<0 or not len(x): return
    st=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*g*1.2; bus[i:i+len(x)]+=st
    if send: wet[i:i+len(x)]+=st*send
hz=lambda m:440*2**((m-69)/12)
def env(t,a,d): return np.minimum(t/a,1)*np.exp(-np.maximum(t-a,0)/d)
def pluck(m,d=.5,br=1.): t=T(d*4); f=hz(m); return (np.sin(2*np.pi*f*t)+.45*br*np.sin(4*np.pi*f*t)*np.exp(-t*9)+.2*br*np.sin(6.01*np.pi*f*t)*np.exp(-t*16))*env(t,.003,d*.55)
def bell(m,d=1.4): t=T(d*3); f=hz(m); return (np.sin(2*np.pi*f*t+1.6*np.exp(-t*5)*np.sin(2*np.pi*f*3.5*t))+.3*np.sin(2*np.pi*2.001*f*t))*env(t,.002,d*.5)
def sweep(f0,f1,d,shape=1.): t=T(d); k=(t/d)**shape; f=f0*(f1/f0)**k; return np.sin(2*np.pi*np.cumsum(f)/SR)
def noise(d): return R.standard_normal(int(d*SR))
def whoosh(d,peak=.6,lo=300,hi=5000,q=1.):
    n=noise(d); k=np.linspace(0,1,len(n)); o=np.zeros(len(n)); L=1024; w=np.hanning(L)
    for i in range(0,len(n)-L,L//2):
        c=k[i+L//2]; f=lo*(hi/lo)**(1-abs(c-peak)/max(peak,1-peak)); S=np.fft.rfft(n[i:i+L]*w); fr=np.fft.rfftfreq(L,1/SR); o[i:i+L]+=np.fft.irfft(S*np.exp(-(np.log2((fr+1)/f)/(.6*q))**2))
    e=np.where(k<peak,(k/peak)**2.2,((1-k)/(1-peak))**1.6); o*=e; return o/np.abs(o).max()
def click(f=2500,d=.012): t=T(.08); return (np.sin(2*np.pi*f*t)*np.exp(-t/d)+.5*flt(noise(.08),4000,'high')*np.exp(-t/.004))
def thud(f=48,d=.45,drop=3): t=T(d*3); return np.sin(2*np.pi*np.cumsum(f*(1+drop*np.exp(-t*32)))/SR)*np.exp(-t/d)
def wood(f): t=T(.35); return (np.sin(2*np.pi*f*t)*np.exp(-t/.05)+.6*np.sin(2*np.pi*f*2.71*t)*np.exp(-t/.02))+.3*flt(noise(.35),[800,4000],'band')*np.exp(-t/.012)
def metal(d=1.): t=T(d*2); return sum(np.sin(2*np.pi*f*t+i)*np.exp(-t/(d/(1+i*.5)))/(1+i*.6) for i,f in enumerate([171,263,412,587,911,1423]))
def string(m,d=2.,bend=.5):
    p=int(SR/hz(m)); b=flt(R.uniform(-1,1,p),5200); o=np.zeros(int(d*SR)); o[:p]=b
    for i in range(p,len(o),p-1):
        j=min(p-1,len(o)-i); o[i:i+j]=.498*(o[i-p:i-p+j]+o[i-p+1:i-p+1+j]) if i>p else .498*(o[i-p:i-p+j]+np.roll(o[i-p:i],-1)[:j])
    t=T(d); idx=np.clip(np.cumsum(1+bend*np.exp(-t*22)*np.cos(2*np.pi*8*t)*.35),0,len(o)-1); return np.interp(idx,np.arange(len(o)),o)
# ================= music
CH=[[50,57,60,64,65],[46,53,57,60,65],[53,57,60,64,67],[48,55,59,62,64]] # Dm9 Bbmaj7 Fmaj7 Cadd
BS=[38,34,41,36]; ch=lambda t:(int((t-4)//2) if t<13 else int((t-13)//2)+(0 if t<29 else 0))%4
def pad(ns,d,g,t0,cut=1400):
    t=T(d+1.2); x=np.zeros(len(t)); y=np.zeros(len(t))
    for n in ns:
        for det,b in((-.06,0),(.05,1),(0,2)):
            f=hz(n+12+det); s=sum(np.sin(2*np.pi*f*k*t+n*k)/k for k in range(1,7)); x+=s*(b!=1); y+=s*(b!=0)
    e=np.minimum(t/.35,1)*np.clip((d+1.2-t)/1.2,0,1); z=np.stack([flt(x,cut),flt(y,cut)],1)*e[:,None]*g; i=int(t0*SR); z=z[:N-i]; mus[i:i+len(z)]+=z; wet[i:i+len(z)]+=z*.25
drone=T(4); put(mus,(.5*np.sin(2*np.pi*hz(38)*drone)+.5*np.sin(2*np.pi*hz(50.12)*drone)+.4*np.sin(2*np.pi*hz(51)*drone)*drone/4+.15*np.sin(2*np.pi*hz(62.1)*drone))*np.minimum(drone/.3,1)*np.clip((3.95-drone)/.03,0,1),0,.12,sync=False)
for i in range(4,16): put(mus,click(1900 if i%2 else 1500,.006),i*.25,.055+.004*i,.3*(-1)**i,.1)
duck=np.ones(N)
def kick(t,g=1): put(mus,thud(46,.17,4)+.12*click(3000,.004)[0]*0,t,.5*g); i=int(t*SR); L=int(.28*SR); duck[i:i+L]=np.minimum(duck[i:i+L],1-.55*g*(1-np.linspace(0,1,len(duck[i:i+L])))**1.5)
def hat(t,g): t_=T(.09); put(mus,flt(noise(.09),8000,'high')*np.exp(-t_/.018),t,g,.25)
def clap(t,g): t_=T(.25); n=flt(noise(.25),[900,5200],'band'); put(mus,n*(np.exp(-t_/.05)+.6*(np.abs(t_-.012)<.004)),t,g,-.1,.35)
music=np.zeros_like(mus)
BARS=[(4,2),(6,2),(8,2),(10,2),(12,1)]+[(b,2) for b in range(13,41,2)]+[(41,1.2)]
for b,d in BARS:
    c=CH[ch(b)]; quiet=b in(33,35); big=b in(29,31); pad(c,d,.0135 if quiet else .0115 if big else .0075,b,2000 if quiet else 2300 if big else 1300)
for q in np.arange(4,39.5,.25):
    c=ch(q); i=int(round((q-(0 if q<13 else 1))*4)); tun=20<=q<22.25; big=29<=q<33; lift=.8 if q<19 else 1. if not big else 1.2
    if 33<=q<36.75 or 13<=q<14.5 or 28.4<=q<29: continue
    if q%.5==0 and not(7.5<=q<8) and not tun: kick(q,1. if big else .95)
    if tun and q%.5==0: put(mus,thud(52,.1,2),q,.3)
    if q%1==.5 and q>=8.5 and not tun: clap(q,.13*lift)
    if q%.5==.25: hat(q,.09*lift)
    elif q>=19: hat(q,.035)
    if tun or big: hat(q+.125,.04)
    if i%8 in(0,3,6) or(big and i%8==5): x=pluck(BS[c],.34,1.3); put(mus,np.tanh(flt(x,1500 if big else 900)*1.6),q,.24)
    ar=[0,2,4,1,3,2,4,3]; put(mus,pluck(CH[c][ar[i%8]]+12+(12 if i%8==6 else 0),.17),q,.085*lift,.55*np.sin(q*2.2),.45)
    if 25<=q<28.4 and i%2==0: put(mus,pluck(CH[c][ar[(i+3)%8]],.1,2),q+.125,.06,-.5*np.sin(q*2.2),.3)
# the lift: a proper tune for the big numbers, handed down to bells for Tim
for t,n in((29,81),(29.5,77),(29.75,79),(30.25,76),(30.5,74),(31,77),(31.5,74),(31.75,72),(32.25,69),(32.5,72)): put(mus,bell(n,.8)+.5*np.pad(pluck(n-12,.25),(0,max(0,len(bell(n,.8))-len(pluck(n-12,.25)))))[:len(bell(n,.8))],t,.085,.25*np.sin(t*3),.6)
for k,(t,n) in enumerate([(33.5,77),(34,76),(34.5,72),(35,69),(35.5,74),(36,72)]): put(mus,bell(n,1.2),t,.11,.3*(-1)**k,.8)
mus*=(.35+.65*duck)[:,None]
# the switch is wired to the music: off means muffled
a,b=int(15.52*SR),int(17.75*SR); m=mus[a:b+SR//4]; low=np.stack([flt(m[:,k],330) for k in(0,1)],1); w=np.ones(len(m)); w[-SR//4:]=np.linspace(1,0,SR//4); w[:400]=np.linspace(0,1,400); mus[a:b+SR//4]=m*(1-w[:,None])+low*w[:,None]*1.1
gap=int(3.93*SR),int(4*SR); mus[gap[0]:gap[1]]=0
# ================= effects
put(fx,thud(55,.5,2),0,.5,0,.3); put(fx,bell(74,.9),0,.16,0,.7)
# the dot's scribbling voice, more tangled each time
for k,(a,b_) in enumerate([(1.1,1.75),(1.85,2.5),(2.6,3.25)]):
    t=T(b_-a); u=t/t[-1]; f=hz(62+k*2+7*np.sin(u*np.pi*2*(k+1))+(k+1)*1.3*np.sin(u*np.pi*2*(k+2.5))); x=np.sin(2*np.pi*np.cumsum(f)/SR+.8*np.sin(2*np.pi*np.cumsum(f*1.5)/SR)); put(fx,x*np.sin(np.pi*u)**.6,a,.085+.02*k,.4*np.sin(k*2),.4)
put(fx,bell(81,.5),1,.13,-.2,.4); put(fx,bell(86,.5),1.09,.10,.2,.4)
for i in range(9): put(fx,click(1700+R.uniform(-350,350),.006)+.5*wood(420+R.uniform(-60,60))[:3840],1.75+i*.038+R.uniform(0,.01),.17,R.uniform(-.3,.3),.1)
for i in range(6): put(fx,pluck([74,75,79,80,81,85][i],.06),2.5+i*.052,.13,-.4+i*.16,.2)
t=T(.42); put(fx,np.tanh(3*(np.sin(2*np.pi*116*t)+np.sin(2*np.pi*123*t)))*np.exp(-t/.17)*(np.sin(2*np.pi*9*t)>-.3),3.25,.17,0,.2); put(fx,thud(60,.2),3.25,.4)
r=sweep(110,900,.66,1.6)*np.linspace(0,1,int(.66*SR))**2; put(fx,r*.5+whoosh(.66,.97,400,7000)*.7,3.29,.2,sync=False)
def impact(t,g=1,f=44): put(fx,thud(f,.5,3.5),t,.78*g,0,.12); n=T(.5); put(fx,flt(noise(.5),[200,3800],'band')*np.exp(-n/.07),t,.2*g,0,.6)
impact(4,1.1); put(fx,string(38,2.2,.8),4,.95,-.15,.5); put(fx,string(50,1.8,.9),4.01,.6,.25,.5)
for i in range(14): put(fx,click(R.uniform(3000,7000),.004),4.03+i*.022+R.uniform(0,.03),.08*(1-i/16),R.uniform(-.9,.9),.4)
for t0,n in((4.5,69),(5,72),(5.5,74),(5.64,77)): put(fx,whoosh(.26,.5,700,4500),t0-.06,.10,-.2,.2); put(fx,bell(n,.6),t0+.1,.10,0,.6)
for t0,t1,up in((4,4.5,1),(4.5,5,0),(5,5.5,1),(5.5,6,0),(6,6.5,1)): put(fx,sweep(*( (260,700) if up else (700,260)),t1-t0)*np.sin(np.linspace(0,np.pi,int((t1-t0)*SR)))**2,t0,.045,0,.5)
OFF=-1
put(fx,whoosh(.62,.93,300,6500),7.78,.26,0,.2,False); put(fx,click(900,.02),8.42,.25)
put(fx,whoosh(.9,.22,250,6000,1.4),8.42,.42,.1,.4); impact(8.5,.55); [put(fx,bell(n,1.3),8.55+i*.045,.085,-.3+i*.2,.8) for i,n in enumerate((62,69,74,77))]
def flip(t,p): # paper riffle
    [put(fx,flt(noise(.03),[1500+i*300,7000],'band')*np.hanning(1440),t+i*.021,.05+.012*i,p*(1-i/6),.2) for i in range(11)]; put(fx,whoosh(.5,.55,300,3800),t-.02,.24,-p,.3); put(fx,wood(260),t+.44,.13,p,.3)
flip(9.78,.7); flip(10.78,-.7); flip(11.85,.7); put(fx,whoosh(.85,.75,250,3000),12.4,.17,0,.3)
put(fx,whoosh(.62,.9,200,5000),13.4,.3,0,.3,False); impact(14,.85,41); put(fx,bell(50,2.),14,.16,0,.6)
def switch(t,on): put(fx,wood(900 if on else 620),t+.05,.4,.3 if on else -.3,.15); put(fx,click(3200 if on else 1800,.008),t+.05,.4,.3 if on else -.3,.1); put(fx,thud(62 if on else 48,.25),t+.06,.5)
switch(15.5,1); [put(fx,bell(n,.9),15.56+i*.05,.12,.3,.7) for i,n in enumerate((74,78,81,86))]; put(fx,whoosh(.5,.35,400,8000),15.52,.26,.2,.4)
switch(16.5,0); put(fx,sweep(620,70,.7,.6)*np.exp(-T(.7)/.3),16.55,.3,-.2,.4)
OFF=0
put(fx,sweep(180,620,.3)*np.hanning(int(.3*SR)),17.05,.10); put(fx,whoosh(.6,.6,300,3500),17.38,.2,.4,.3)
for i in range(19): put(fx,wood(R.uniform(500,1100)),17.95+i*.02,.12,.7-i*.05,.25)
for i in range(26): u=i/26; put(fx,wood(R.uniform(330,520)*(1+u*.5)),18.2+.78*u**.7,.05+.09*u,R.uniform(-.2,.3),.1)
put(fx,sweep(90,300,.8,2)*np.linspace(0,1,int(.8*SR))**2,18.18,.15,sync=False)
t=T(.3); put(fx,np.sin(2*np.pi*np.cumsum(170+900*(1-np.exp(-t*38)))/SR)*np.exp(-t/.05),19,.75,0,.4); impact(19,.8)
t=T(.8); put(fx,np.sin(2*np.pi*np.cumsum(130*(1+.35*np.exp(-t*5)*np.sin(2*np.pi*9*t)))/SR)*np.exp(-t/.2),19.02,.32,0,.2)
for i in range(30): u=i/30; put(fx,pluck([62,65,69,72,74,77,81][i%7]+(12 if u>.6 else 0),.05),19.1+u*1.05,.10,.5-u*1.2,.3)
put(fx,whoosh(1.1,.5,250,4200),19.1,.26,-.4,.3)
# through the tube: wind past the ears, a ring ticking by faster and faster, a rising note, then hush
w=np.stack([flt(noise(2.5),[180,1500],'band')*(1+.45*np.sin(2*np.pi*(1.1*T(2.5)+.5*T(2.5)**2)+k)) for k in(0,1.6)],1)*(np.sin(np.linspace(0,np.pi,int(2.5*SR)))**.8)[:,None]; i0=int(19.65*SR); fx[i0:i0+len(w)]+=w*.30; wet[i0:i0+len(w)]+=w*.1
put(fx,sweep(70,34,.6)*np.exp(-T(.6)/.25),19.85,.55,0,.2); put(fx,whoosh(.7,.55,200,6500),19.55,.34,0,.4)
for n in range(1,10):
    z=n*960; u=(-2300+(2300**2+4*1050*z)**.5)/2100
    if u<2.2: put(fx,whoosh(.26,.5,500,5200),19.8+u-.13,.20,.6*(-1)**n,.5); put(fx,wood(240+n*22),19.8+u,.22,.4*(-1)**n,.5)
r_=sweep(130,1050,2.1,1.5)*np.linspace(0,1,int(2.1*SR))**2.2; put(fx,r_+.5*sweep(195,1575,2.1,1.5)*np.linspace(0,1,int(2.1*SR))**2.2,19.95,.10,0,.5,False)
for t0,n in((20.35,69),(20.5,74)): put(fx,bell(n,.9),t0+.05,.15,0,.6)
cy_=T(.55); put(fx,sweep(1100,240,.55)*np.hanning(int(.55*SR)),21.6,.10,0,.5); put(fx,bell(86,.7),22.08,.13,0,.8)
for i in range(5): put(fx,whoosh(.42,.75,250,3500),22.08+i*.25,.15,[-.6,.1,.7,-.6,.2][i],.2)
OFF=2
for t0,n,p in((20.5,57,-.6),(20.75,60,.1),(21,64,.7),(21.25,65,-.6),(21.5,69,.2)): put(fx,wood(hz(n)),t0,.5,p,.25); put(fx,thud(70,.09),t0,.4,p*.4); put(fx,pluck(n+12,.25),t0,.15,p,.5)
def zap(t0,d,p): t=T(d); x=np.sin(2*np.pi*np.cumsum(hz(62+24*t/d))/SR+2.5*np.sin(2*np.pi*97*t)); put(fx,x*np.hanning(len(t))**.5*(.6+.4*(R.random(len(t)//480+1).repeat(480)[:len(t)]>.35)),t0,.055,p,.4)
for i in range(7): zap(20.8+i*.17,.45,.8*(-1)**i)
for i in range(6): put(fx,bell(86+[0,3,7,10,12,15][i],.35),21.75+i*.125,.05,-.7+i*.28,.7)
OFF=0
put(fx,whoosh(.5,.8,400,7000),24.6,.3,0,.2,False); impact(25,.6,52); put(fx,whoosh(.8,.15,300,4500),25,.2,0,.3)
for k in range(12): put(fx,wood(300+(k%4)*34),25.25+k*.25,.2,-.45,.12); put(fx,click(1300,.006),25.42+k*.25,.07,-.4)   # the line never stops
def crane(t0,d,up,g=.13): t=T(d); f=(95+130*(t/d if up else 1-t/d)); mo=np.tanh(2*np.sin(2*np.pi*np.cumsum(f)/SR))*(1+.4*np.sin(2*np.pi*31*t)); put(fx,flt(mo,1500)*np.sin(np.pi*t/d)**.5,t0,g,.1,.2)
put(fx,metal(.3),25.78,.11,.1,.5); crane(25.8,.8,1); crane(26.7,.85,0); put(fx,metal(.18),27.58,.08,.1,.4)
put(fx,whoosh(.3,.9,250,2500),27.47,.16,0,.1,False); impact(27.75,1.1,40); put(fx,metal(.7),27.75,.24,0,.5); put(fx,bell(86,.5),27.9,.10,.1,.6); put(fx,bell(93,.5),28.0,.07,.1,.6)
# falling into the light
dv=T(.72); put(fx,(sweep(1400,55,.72,.8)*.5+whoosh(.72,.96,250,8000))*np.linspace(.1,1,len(dv))**1.4,28.28,.36,0,.3,False)
impact(29,1.25,36); put(fx,flt(noise(1.2),[2500,9000],'band')*np.exp(-T(1.2)/.28),29,.16,0,.7)
OFF=3
def cascade(t0,d,n,lo,hi,g):
    sc=[0,3,5,7,10]
    for i in range(n): u=i/n; m=lo+(hi-lo)*u; o=int(m-62); put(fx,pluck(62+12*(o//12)+sc[int(o%12/12*5)],.035,2),t0+d*u+R.uniform(0,.02),g*(.6+.4*u),R.uniform(-.8,.8),.3)
put(fx,whoosh(1.,.55,250,4500),26.02,.28,-.3,.3); cascade(26.1,.8,48,62,98,.075); impact(27,.7); put(fx,bell(74,1.),27,.13,0,.6)
cascade(28.02,.5,34,98,74,.07); put(fx,whoosh(.6,.5,400,5500),28.02,.2,.2,.3); impact(28.6,.65); [put(fx,bell(n,.8),28.6+i*.03,.08,0,.6) for i,n in enumerate((77,81,84))]
cascade(29.6,1.,56,62,102,.07); put(fx,whoosh(1.1,.6,250,5000),29.6,.25,.2,.4)
for i in range(30): put(fx,flt(noise(.03),[1800,8000],'band')*np.hanning(1440),30.3+i*.025,.05,R.uniform(-.7,.7),.2)
for t0,n in((31.5,65),(32,69),(32.5,74)): put(fx,pluck(n,.5),t0+.05,.2,0,.5); put(fx,thud(58,.14),t0+.05,.28)
put(fx,sweep(700,170,.6,.7)*np.hanning(int(.6*SR)),33.15,.14,0,.4); put(fx,whoosh(.6,.85,300,4500),33.15,.22,-.2,.3,False)
for i,(t0,n) in enumerate(((33.75,62),(34.5,65),(35,69),(35.5,74))): put(fx,bell(n+12,.8),t0,.18,-.3,.6); put(fx,wood(hz(n)),t0,.3,-.3,.2); put(fx,thud(64,.12),t0,.4)
put(fx,sweep(700,300,.4)*np.hanning(int(.4*SR)),36.4,.08,-.3,.3); put(fx,whoosh(.55,.7,300,5500),36.45,.32,0,.3)
t=T(.6); put(fx,np.sin(2*np.pi*np.cumsum(210*(1+.5*np.exp(-t*7)*np.sin(2*np.pi*8*t)))/SR)*np.exp(-t/.15),37.2,.3,0,.3); put(fx,bell(69,1.),37.25,.13,0,.6)
put(fx,click(2400,.01),38.74,.5,0,.2); put(fx,thud(75,.1),38.74,.6); put(fx,pluck(86,.2),38.76,.16,0,.6)
put(fx,whoosh(.4,.92,400,8000),38.98,.24,0,.2,False); impact(39.35,.95,37)
for i,n in enumerate((50,57,62,66,69,74,78,81)): put(fx,bell(n,2.6),39.35+i*.03,.12 if i<3 else .085,-.5+i*.14,.9)
put(fx,whoosh(.6,.25,500,7000),39.35,.2,0,.5); put(fx,bell(86,1.4),39.8,.09,.2,.9); put(fx,bell(90,1.4),40,.07,-.2,.9)
OFF=0
for t_ in(43.5,44,44.5,45): put(fx,bell(86,.35),t_,.05,.1,.7)
put(fx,sweep(260,900,.5)*np.hanning(int(.5*SR)),45.02,.12,0,.5); put(fx,whoosh(.55,.7,300,5000),45.0,.22,0,.4)
for i,n in enumerate((81,78,74,69)): put(fx,pluck(n,.08),45.08+i*.07,.12,.4-i*.25,.4)
put(fx,sweep(55,147,.62,1.4)*np.linspace(0,1,int(.62*SR))**2+.3*whoosh(.62,.98,200,2500),45.37,.3,0,.1,False)  # breath that lands on the first frame
# ---- room, sum, loudness
L=int(1.9*SR); ir=np.stack([flt(noise(1.9),[250,6500],'band') for _ in(0,1)],1)*np.exp(-T(1.9)/.42)[:,None]; ir/=np.sqrt((ir**2).sum(0))
rv=np.stack([fftconvolve(wet[:,k],ir[:,k])[:N] for k in(0,1)],1); rv[int(3.93*SR):int(4*SR)]*=.25
fade=np.ones(N); fade[-int(.03*SR):]=np.linspace(1,0,int(.03*SR))
def out(n,x):
    with wave.open(n,'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes())
mix=(mus*.95+fx+rv*.32)*fade[:,None]
print('music rms',np.sqrt((mus**2).mean()).round(4),'fx rms',np.sqrt((fx**2).mean()).round(4),'peak',np.abs(mix).max().round(2))
mix=np.tanh(mix*1.25)/1.25; out('out/raw.wav',mix/np.abs(mix).max()*.8)
subprocess.run(['ffmpeg','-v','error','-y','-i','out/raw.wav','-af','highpass=f=34,lowshelf=f=110:g=-5.5,equalizer=f=1500:t=q:w=0.8:g=2,highshelf=f=5500:g=2.5','out/eq.wav'])
def lufs(f): e=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+)',e)[-1])
g=-14-lufs('out/eq.wav')[0]
for _ in range(3):
    subprocess.run(['ffmpeg','-v','error','-y','-i','out/eq.wav','-af',f'volume={g}dB,aresample=192000,alimiter=limit=0.82:attack=2:release=60:level=false,aresample=48000','out/mix.wav']); l=lufs('out/mix.wav'); g+=-14-l[0]
print('LUFS, true peak',l)
