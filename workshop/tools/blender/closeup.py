"""One character, big, for design review:  python3 closeup.py <name> <samples> [rot] [width] [centre height]  ->  out/closeup_<name>.png"""
import sys, os; os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('out',exist_ok=True)
from chars2 import *
a=sys.argv; n=a[1]; f=globals()[n]; rot=float(a[3]) if len(a)>3 else .2; w=float(a[4]) if len(a)>4 else 1.6; cz=float(a[5]) if len(a)>5 else .82
reset(); world((.35,.45,.7),.55)
link(mkbm(lambda bm: bmesh.ops.create_grid(bm,x_segments=2,y_segments=2,size=30)),'g',mat('snowg',(200,212,234),.8,bump=.6,bscale=5))
f((0,0,.22 if n=='ghost' else 0),1,rot)
light('SUN',(0,0,5),3.0,(1,.9,.78),.15,rot=(math.radians(48),0,math.radians(-38))); r=light('AREA',(3,5,4),260,(.45,.6,1),3); aim(r,(0,0,.8))
camera((0,0,cz),w,math.radians(20)); bpy.context.scene.camera.data.sensor_fit='HORIZONTAL'
render('out/closeup_%s.png'%n,1200,1400,int(a[2]))
