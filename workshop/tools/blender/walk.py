from chars2 import *
import sys, os; os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('out',exist_ok=True)
for i in range(8):
    import lib; lib._m.clear(); reset(); world((.35,.45,.7),.6); e=yeti((0,0,0),1,.45); t=i/8*2*math.pi
    for o in e.children:
        if o.type!='MESH': continue
        x,z=o.location.x,o.location.z; sd=1 if x>0 else -1; ph=math.sin(t)*sd
        if z<.3 and abs(x)<.4 : o.location.y-=.17*ph; o.location.z+=.11*max(0,math.cos(t)*sd)
        elif abs(x)>.5 and z<.95: k=(1.0-z); o.location.y+=.42*ph*k; o.location.z+=.12*abs(ph)*k
        else: o.location.z+=.035*abs(math.cos(t)); o.location.x+=.03*math.cos(t)
    light('SUN',(0,0,5),3.2,(1,.9,.78),.15,rot=(math.radians(48),0,math.radians(-38))); r=light('AREA',(3,5,4),260,(.45,.6,1),3); aim(r,(0,0,.8))
    camera((0,0,.78),2.1,math.radians(30)); render('out/w%d.png'%i,300,300,16,True)
