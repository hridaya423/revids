from lib import *
from kit import Scene
def fit_all():
    sc=[1.93,1.25,1,.8,.7,.61,.585]
    pool([("youre",range(1,10),"youre","dark",dict(init=[81.4,620,1.93],scales=[1.93])),
      ("youre",range(10,25),"youre","dark",dict(avoid="green",scales=sc)),("youre",range(25,41),"youre","dark",dict(avoid="green",init=[295,450,.585],scales=sc)),
      ("scaling",range(25,41),"scaling","dark",dict(init=[964.2,471.2,.873],scales=[.87,.92,1,1.1,1.25]))],"s01")
def build():
    T=load("s01"); s=Scene("s01",0,40,CR,"You're scaling, with a drawn arrow")
    s.word("youre","youre",T["youre"],IK)
    s.word("scaling","scaling",T["scaling"],IK)
    s.cels("arrow",cels("arrow",range(10,41)),GR)
    s.el("black","rect",dict(width=1920,height=1080,fill="#020203"),show=[0])
    s.write()
if __name__=="__main__": build()
