import cv2, numpy as np, json
A='assets/'
def load(k): return cv2.imread(A+f'ill-{k}.png').astype(np.float32)
def orange(im,lo=45):
    b,g,r=im[...,0],im[...,1],im[...,2]; return ((r-b)>lo)&(r>g*1.25)&(r>90)
def poly(pts,sh=(864,1152)):
    m=np.zeros(sh,np.uint8); cv2.fillPoly(m,[np.array(pts,np.int32)],255); return m
def level(im,bg): return np.clip((im-bg)*1.12+10,0,255)   # image background becomes #0A0A0A
def save(n,im,a): cv2.imwrite(A+n+'.png',np.dstack([np.clip(im,0,255),np.clip(a,0,255)]).astype(np.uint8))
def soft(m,s=.8): return cv2.GaussianBlur(m.astype(np.float32),(0,0),s)
def grab(im,rough,it=4):
    m=np.where(rough>0,cv2.GC_PR_FGD,cv2.GC_BGD).astype(np.uint8)
    m[cv2.erode(rough,np.ones((25,25)))>0]=cv2.GC_FGD
    cv2.grabCut(im.astype(np.uint8),m,None,np.zeros((1,65)),np.zeros((1,65)),it,cv2.GC_INIT_WITH_MASK)
    f=((m==1)|(m==3)).astype(np.uint8)*255
    cs,_=cv2.findContours(cv2.morphologyEx(f,cv2.MORPH_CLOSE,np.ones((5,5))),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    o=np.zeros_like(f); cv2.drawContours(o,[c for c in cs if cv2.contourArea(c)>400],-1,255,-1); return o
def pieces(im,mask,tag,minA):
    n,l,s,c=cv2.connectedComponentsWithStats(mask.astype(np.uint8)); out=[]
    for i in range(1,n):
        x,y,w,h,a=s[i]
        if a<minA: continue
        p=4;x0,y0=max(x-p,0),max(y-p,0);x1,y1=x+w+p,y+h+p
        k=cv2.morphologyEx((l[y0:y1,x0:x1]==i).astype(np.uint8)*255,cv2.MORPH_CLOSE,np.ones((9,9)))
        k=cv2.dilate(k,np.ones((3,3)))
        nme=f'{tag}{len(out)}'; save(nme,im[y0:y1,x0:x1],soft(k,.7)); out.append(dict(n=nme,x=int(x0),y=int(y0),w=int(x1-x0),h=int(y1-y0),cx=float(c[i][0]),cy=float(c[i][1])))
    return out
meta={}
# ---- quick wins: tube line art + loose pieces
im=load('quick'); bg=np.median(im.reshape(-1,3),0); o=orange(im)
meta['quick']=pieces(im,cv2.morphologyEx(o.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,3))),'q',120)
m=cv2.dilate(o.astype(np.uint8)*255,np.ones((11,11)))
cl=cv2.inpaint(im.astype(np.uint8),m,5,cv2.INPAINT_TELEA).astype(np.float32)
d=cl-bg-24; d[m>0]-=14; line=np.clip(d*1.75,0,255); save('tube',np.full_like(im,250),line.max(2))
# ---- choose: five blocks + light lines
im=load('choose'); bg=np.median(im.reshape(-1,3),0)
blocks={'b0':[(155,250),(292,168),(428,250),(428,322),(290,405),(212,388),(172,362),(155,320)],
'b1':[(462,165),(590,90),(716,165),(716,285),(676,308),(640,335),(588,364),(462,290)],
'b2':[(727,385),(865,296),(1004,383),(1004,440),(996,505),(945,533),(865,547),(808,528),(760,500),(760,470),(727,448)],
'b3':[(162,535),(280,458),(300,480),(335,468),(374,497),(374,520),(400,545),(400,605),(384,640),(340,678),(272,688),(196,678),(162,655)],
'b4':[(483,562),(617,472),(750,560),(750,628),(692,666),(662,690),(615,722),(483,632)]}
icon=np.zeros((864,1152),np.uint8)
for p in [(230,212,120,85),(525,125,115,75),(800,345,130,90),(212,495,125,85),(560,522,100,75)]: icon[p[1]:p[1]+p[3],p[0]:p[0]+p[2]]=255
glow=((im[...,2]-im[...,0])>14)&(icon==0)
gm=cv2.dilate(glow.astype(np.uint8)*255,np.ones((9,9)))
cl=cv2.inpaint(im.astype(np.uint8),gm,7,cv2.INPAINT_TELEA).astype(np.float32)
li=np.clip(im-cl,0,255); li[icon>0]=0; li*=np.clip(soft(gm,4)/255,0,1)[...,None]
li[...,0]=li[...,0]*.6; li[...,1]=np.minimum(li[...,1],li[...,2]*.62)
save('lines',li,np.full((864,1152),255.))
from concurrent.futures import ThreadPoolExecutor as TP
gs=list(TP(5).map(lambda p:grab(im,poly(p)),blocks.values()))
for k,g in zip(blocks,gs):
    save(k,level(cl,bg)*1.15,soft(g))
# ---- replace: base, crane + old machine, new machine, frame, bricks
im=load('repl'); bg=np.median(im[60:400,100:420].reshape(-1,3),0)
crane=[(520,0),(626,0),(634,100),(690,118),(698,172),(686,240),(712,300),(714,410),(690,425),(640,446),(590,446),(450,412),(450,310),(468,275),(460,140),(520,120)]
gc=grab(im,poly(crane)); gc[poly([(504,180),(650,180),(650,236),(600,234),(540,240),(504,262)])>0]=0
new=[(800,205),(880,185),(910,176),(980,195),(1026,240),(1024,335),(965,352),(938,372),(900,362),(790,315),(790,290),(800,285)]
gn=grab(im,poly(new))
bo=orange(im); n,l,s,c=cv2.connectedComponentsWithStats(cv2.morphologyEx(bo.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3))))
br=np.zeros((864,1152),bool)
for i in range(1,n):
    if s[i][4]>1400 and s[i][1]>380: br|=l==i
meta['bricks']=pieces(im,br,'k',800)
base=im.copy()
M=np.float32([[1,0,331],[0,1,-144]]); sh=cv2.warpAffine(im,M,(1152,864))
nm=cv2.dilate(gn,np.ones((7,7))); frame2=poly([(790,392),(925,300),(1062,385),(935,458)]); 
base[(nm>0)&(frame2>0)]=sh[(nm>0)&(frame2>0)]
rest=((nm>0)&(frame2==0)).astype(np.uint8)*255
base=cv2.inpaint(base.astype(np.uint8),cv2.dilate(gc,np.ones((9,9))),4,cv2.INPAINT_TELEA)
base=cv2.inpaint(base,rest,4,cv2.INPAINT_TELEA)
base=cv2.inpaint(base,cv2.dilate(br.astype(np.uint8)*255,np.ones((13,13))),5,cv2.INPAINT_TELEA).astype(np.float32)
yy,xx=np.mgrid[:864,:1152]; above=yy<(755-(xx-40)*0.4586)-3
fr2=poly([(800,365),(925,303),(1052,372),(1060,392),(935,458),(792,395)])
wipe=above&(fr2==0)&(poly([(436,545),(470,498),(597,446),(725,498),(750,540),(592,640)])==0)
base[cv2.GaussianBlur(wipe.astype(np.float32),(0,0),1)>.5]=bg
fe=np.ones((864,1152),np.float32); r=np.linspace(0,1,70); fe[-70:]*=r[::-1][:,None]; fe[:40]*=np.linspace(0,1,40)[:,None]
save('belt',level(base,bg),fe*255)
fr=poly([(436,545),(480,498),(597,450),(720,498),(750,540),(745,552),(592,632),(436,556)]); save('frame1',level(base,bg),soft(fr,.6))
front=poly([(505,520),(593,563),(697,512),(720,506),(720,545),(593,600),(470,548),(470,505)]); save('frontlip',level(base,bg),soft(front,.6))
save('crane',level(im,bg),soft(gc)); save('machine',level(im,bg),soft(gn))
json.dump(meta,open(A+'meta.json','w'))
print({k:[(p['n'],round(p['cx']),round(p['cy']),p['w'],p['h']) for p in v] for k,v in meta.items()})
def view(n,c=(60,20,60)):
    x=cv2.imread(A+n+'.png',-1).astype(np.float32); a=x[...,3:]/255; return (x[...,:3]*a+np.array(c)*(1-a))
row=lambda *n:np.hstack([cv2.resize(view(k),(640,480)) for k in n])
bl=np.full((864,1152,3),(60,20,60),np.float32)
for i in range(5):
    x=cv2.imread(A+f'b{i}.png',-1).astype(np.float32); a=x[...,3:]/255; bl=bl*(1-a)+x[...,:3]*a
bl=cv2.resize(bl,(640,480))
cv2.imwrite('out/layers.png',np.vstack([np.hstack([row('tube','lines'),bl]),row('belt','crane','machine'),np.hstack([row('frame1','frontlip'),np.zeros((480,640,3))])]))
# ---- version 2: separate the crane from the old machine, so the crane can lift it out
im=cv2.imread(A+'crane.png',-1); m=np.zeros(im.shape[:2],np.uint8)
for p in ([(440,0),(710,0),(710,232),(440,232)],[(466,225),(508,225),(508,262),(503,292),(468,292)],[(648,225),(690,225),(688,274),(650,274)]): cv2.fillPoly(m,[np.array(p,np.int32)],255)
a=im.copy(); a[...,3]=np.minimum(a[...,3],m); cv2.imwrite(A+'grab.png',a)
b=im.copy(); b[...,3]=np.where(m>0,0,b[...,3]); cv2.imwrite(A+'old.png',b)
