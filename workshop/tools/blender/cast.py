import sys, os; os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('out',exist_ok=True)
from chars2 import *
import lib
S=int(sys.argv[1]); rows=sys.argv[2] if len(sys.argv)>2 else '123'
def stage(n,items,w,cz,h):
    lib._m.clear(); reset(); world((.35,.45,.7),.55)
    link(mkbm(lambda bm: bmesh.ops.create_grid(bm,x_segments=2,y_segments=2,size=30)),'g',mat('snowg',(200,212,234),.8,bump=.6,bscale=5))
    for f,x,s,r in items:
        o=f((x,0,.22 if f is ghost else 0),s,r)
    light('SUN',(0,0,5),3.0,(1,.9,.78),.15,rot=(math.radians(48),0,math.radians(-38))); r=light('AREA',(3,5,4),260,(.45,.6,1),3); aim(r,(0,0,.8))
    camera((0,0,cz),w,math.radians(24)); render('out/row%s.png'%n,1320,h,S)
if '1' in rows: stage('1',[(elf,-2.05,1.0,.15),(mortar,-.7,1.15,.2),(cocoa,.65,1.0,-.1),(reindeer,2.05,1.0,.3)],5.7,.84,500)
if '2' in rows: stage('2',[(naughty,-2.0,1.2,.2),(imp,-.72,1.25,.1),(bandit,.65,1.2,-.1),(ghost,2.05,.92,-.05)],5.7,.84,500)
if '3' in rows: stage('3',[(truck,-1.75,.95,.95),(yeti,1.05,1.08,.1),(krampus,2.75,1.02,-.1)],7.9,1.0,500)
