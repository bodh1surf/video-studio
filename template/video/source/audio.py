"""Sound for the starter film. Times come from timeline.json by name, so sound follows the picture when a scene gets longer."""
from sound import Score
s=Score(); tl=s.tl; END=tl.duration
s.fx(s.impact(),'question.start',.6); s.fx(s.whoosh(.5,.7),tl.at('question.line')-.35,.3); s.fx(s.click(1200),'question.line',.4)
s.fx(s.impact(),'answer.land',.7); s.fx(s.thud(70,.2),'answer.button',.6); s.fx(s.click(2400),'answer.button',.3); s.fx(s.pluck(81,.3),'answer.button',.2,0,.6)
s.fx(s.whoosh(.8,.9),END-.85,.25); s.fx(s.sweep(700,150,.6),END-.8,.12)
root=(50,53)[s.style=='b']          # the two music choices: change more than the key in a real film
for k in range(int(END/2)): s.music(s.pad([[root,root+7,root+10,root+15],[root-4,root+3,root+7,root+12]][k%2],2),k*2,.10)
for k in range(1,int((END-1)/tl.beat)): s.music(s.pluck(root+12+(0,7,10,15)[k%4],.25),k*tl.beat,.08,.3*(-1)**k)
s.save()
