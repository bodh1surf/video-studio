"""Sound for the starter film. Times match film.js, so move them together."""
import json; from sound import Score
END=json.load(open('../video.json',encoding='utf8'))['duration']; s=Score(END)
s.fx(s.impact(),0,.6); s.fx(s.bell(74),0,.16,0,.7)
for k in range(int(END/2)): s.fx(s.pad([[50,57,60,65],[46,53,57,62]][k%2],2),k*2,.10)
for k in range(1,int((END-1)*2)): s.fx(s.click(1700),k*.5,.05,.3*(-1)**k)
s.fx(s.whoosh(.6,.7),2.45,.25); s.fx(s.impact(),3,.7); [s.fx(s.bell(n),3+i*.05,.09,-.3+i*.2,.8) for i,n in enumerate((62,69,74,77))]
s.fx(s.thud(70,.2),4.9,.6); s.fx(s.pluck(81,.3),4.92,.2,0,.6); s.fx(s.bell(86),5.4,.10,.2,.8)
s.fx(s.whoosh(.8,.9),END-.85,.25); s.fx(s.sweep(700,150,.6),END-.8,.12)
s.save()
