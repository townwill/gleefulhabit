"""Pictures for the story: python3 stories3d.py <what> <samples> [scale]   -> out/story/
  p_<name>   talking portrait (transparent)      <1..10>|end|title   scene behind the talking (1688 x 1284; a phone shows the middle 780)      train   the train sprite (out/spr/train)"""
import sys, os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
WHAT,SMP=sys.argv[1],int(sys.argv[2]); SC=float(sys.argv[3]) if len(sys.argv)>3 else 1
import maps3d as M3; from maps3d import *; import ranks3, chars3, chars4, lib
os.makedirs('out/story',exist_ok=True)
mouthy=lambda p=(0,0,0),s=1,r=0,lv=0,**k:elf3(p,s,r,lv,**k); r5=lambda p=(0,0,0),s=1,r=0,lv=0,**k:robot(p,s,r,lv,**k)
brr=lambda p=(0,0,0),s=1,r=0,lv=1,**k:kin('tall',p,s,r,lv,**k); bow=lambda p=(0,0,0),s=1,r=0,lv=1,**k:kin('pointy',p,s,r,lv,**k)
ng=lambda p=(0,0,0),s=1,r=0,k=0,ph=None:ranks3.rank(rogue('naughty',p,s,r,ph=ph,sway=ph or 0),'naughty',k); bur=lambda p=(0,0,0),s=1,r=0,k=0,ph=None:ranks3.rank(rogue('coal',p,s,r,ph=ph,sway=ph or 0),'coal',k)
rob=lambda p=(0,0,0),s=1,r=0,k=0,ph=None:ranks3.rank(kin('tall',p,s,r,bad=True,ph=ph),'robin',k); san=lambda p=(0,0,0),s=1,r=0,k=0,ph=None:ranks3.rank(notsanta(p,s,r,ph=ph),'santa',k)
cop=lambda p=(0,0,0),s=1,r=0,k=0:ranks3.rank(robot(p,s,r,bad=True),'copter',k); kra=lambda p=(0,0,0),s=1,r=0,ph=None:krampus3(p,s,r,ph=ph); wat=lambda p=(0,0,0),s=1,r=0,lv=0,**k:chars4.bulbhead(p,s,r,lv=lv,**k); fre=lambda p=(0,0,0),s=1,r=0,lv=0,**k:chars4.barrel(p,s,r,lv=lv,**k); cas=lambda p=(0,0,0),s=1,r=0,k=0,ph=None:chars4.rank4(chars4.bulbhead(p,s,r,True,ph=ph,sway=ph or 0),'cash',k); she=lambda p=(0,0,0),s=1,r=0,k=0,ph=None,shield=True:chars4.rank4(chars4.barrel(p,s,r,True,ph=ph,sway=ph or 0,door=k==1,shield=shield),'shel',k)
yet=lambda p=(0,0,0),s=1,r=0,ph=None:yeti3(p,s,r,ph=ph)
def train(par,cars=3):
    """engine and wagons heading right (+x); the front of the engine is at x=0"""
    R_=mat('trr',(188,30,38),.32,coat=.7); G_=mat('trg',(28,104,62),.35,coat=.6); GO=mat('gold',(245,190,60),.25,metal=1); K_=mat('trk',(40,40,50),.45,metal=.6); sn=snowmat(); gl=mat('win',(255,176,70),.5,emit=4)
    def wheels(xs,r,y=.36):
        for x in xs:
            for s in(-1,1): cone((x,s*y,r),r,r,.07,K_,e,rot=(pi/2,0,0),seg=28); donut((x,s*(y+.03),r),r*.80,r*.13,GO if r>.17 else R_,e,rot=(pi/2,0,0)); [box((x,s*(y+.03),r),(r*1.5,.03,.03),GO if r>.17 else R_,e,rot=(0,a,0),bev=0) for a in(0,1.05,2.1)]
    e=par; box((-.95,0,.30),(1.95,.62,.16),K_,e); cone((-.72,0,.70),.33,.33,1.15,G_,e,rot=(0,pi/2,0),seg=40); [donut((x,0,.70),.335,.022,GO,e,rot=(0,pi/2,0)) for x in(-.20,-.55,-.92)]; cone((-.12,0,.70),.33,.30,.06,K_,e,rot=(0,pi/2,0),seg=40); ball((-.02,0,.70),(.05,.12,.12),mat('lampg',(255,186,90),.4,emit=9),e); donut((-.06,0,.70),.13,.025,GO,e,rot=(0,pi/2,0))
    cone((-.32,0,1.16),.10,.17,.34,K_,e,seg=28); donut((-.32,0,1.33),.165,.022,GO,e); ball((-.72,0,1.06),(.12,.12,.12),GO,e)
    box((-1.62,0,.84),(.62,.70,.96),R_,e,bev=.04); box((-1.62,0,1.37),(.80,.84,.08),K_,e,bev=.03); box((-1.62,0,1.45),(.76,.80,.10),sn,e,bev=.045); [box((-1.62,y*.352,1.02),(.36,.02,.30),gl,e,bev=0) for y in(-1,1)]
    for y in(-1,1): [tube([V((.0,y*.30,.24)),V((.16,y*.18,.10)),V((.22,0,.05))],.03,R_,e)]
    [tube([V((.0,y,.28)),V((.13,y*.8,.14)),V((.20,y*.5,.05))],.022,GO,e) for y in(-.2,-.07,.07,.2)]
    wheels((-.42,-.82),.17); wheels((-1.30,-1.72),.22); [tube([V((-.42,y*.42,.17)),V((-1.0,y*.42,.20)),V((-1.72,y*.42,.22))],.022,GO,e) for y in(-1,1)]
    C=[(R_,G_),(G_,R_),(R_,G_)]; random.seed(5)
    for i in range(cars):
        x=-3.02-1.62*i; box((x+.83,0,.28),(.30,.08,.06),K_,e); box((x,0,.42),(1.36,.70,.34),C[i%3][0],e,bev=.03); box((x,0,.60),(1.42,.76,.05),GO,e,bev=.015); [box((x+q*.45,y*.36,.42),(.06,.03,.30),GO,e,bev=.005) for q in(-1,0,1) for y in(-1,1)]; wheels((x-.42,x+.42),.16)
        for j,(a,b,z,s) in enumerate(((-.42,-.05,.60,.40),(.02,.08,.60,.46),(.44,-.06,.60,.38),(-.18,.0,1.00,.30),(.26,.02,1.02,.28))): present(0,0,s,i+j,par=e,at=(x+a,b,z))
def cam_p(pos,look,lens=35):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.clip_end=200; o=bpy.data.objects.new('c',c); bpy.context.scene.collection.objects.link(o); o.location=pos; aim(o,look); bpy.context.scene.camera=o
def place(e,r=0): e.rotation_euler=(0,0,r); return e
def snowfall(cam,look,n=160,k=1):      # flakes between camera and scene
    m=mat('flk',(255,255,255),.8,emit=.6); d=(V(look)-V(cam)); L=d.length; f=d.normalized(); r=f.cross(V((0,0,1))).normalized(); u=r.cross(f)
    for i in range(n): t=random.uniform(1.6,L*1.3); p=V(cam)+f*t+r*random.uniform(-.55,.55)*t+u*random.uniform(-.32,.32)*t; ball(p,random.uniform(.004,.010)*k*(t/3),m,seg=6)
if WHAT.startswith('p_'):
    P={'wattson':(wat,2.5,.98,.2),'fred':(fre,2.2,.72,.2),'cash':(cas,2.4,.92,-.2),'sheldon':(she,2.2,.70,-.2),'mouthy':(mouthy,2.0,.62,.25),'robot':(lambda:r5(lv=1),2.2,.74,.15),'brrrnard':(brr,2.35,.92,.2),'bowregard':(bow,2.15,.72,-.15),'badmouthy':(ng,2.0,.62,-.25),'burnie':(bur,2.05,.70,-.15),'robin':(rob,2.45,.92,-.2),'notsanta':(san,2.95,1.22,-.12),'robot5001':(cop,2.5,.82,-.15),'yeti':(yet,2.9,1.12,-.25),'krampus':(kra,2.9,1.02,-.25)}
    f,w,cz,r=P[WHAT[2:]]; lib._m.clear(); reset(); world((.35,.45,.7),.6); f().rotation_euler=(0,0,r); g=link(mkbm(lambda bm: bmesh.ops.create_grid(bm,x_segments=2,y_segments=2,size=30)),'g',mat('snowg',(200,212,234),.8)); g.visible_camera=False
    light('SUN',(0,0,5),2.9,(1,.9,.78),.15,rot=(math.radians(48),0,math.radians(-38))); q=light('AREA',(3,5,4),260,(.45,.6,1),3); aim(q,(0,0,.8)); q=light('AREA',(-1,-5,2.5),100,(1,.95,.9),3); aim(q,(0,0,.8)); camera((0,0,cz),w,math.radians(10)); H_=1.0 if w<2.6 else 1.05
    render(f'out/story/{WHAT}.png',round(600*SC),round(640*SC),SMP,True); sys.exit()
if WHAT=='train':
    lib._m.clear(); reset(); world((.16,.26,.62),.75); e=empty((3.55,0,0)); train(e); w,h,cz=7.6,2.6,.75; g=link(mkbm(lambda bm: bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=12)),'g',mat('gnd',(150,150,165),.8)); g.location.z=-.03; g.visible_camera=False
    light('SUN',(0,0,5),2.7,(1,.9,.86),.07,rot=(math.radians(52),0,math.radians(-46))); r=light('AREA',(-9,8,9),700,(.42,.58,1),6); aim(r,(0,0,0)); f=light('AREA',(1.5,-6,6),170,(1,.95,.9),4); aim(f,(0,0,.6)); camera((0,0,cz),w); bpy.context.scene.camera.data.sensor_fit='HORIZONTAL'
    os.makedirs('out/spr/train',exist_ok=True); render('out/spr/train/0.png',round(w*120),round(h*120),SMP,True); open('out/spr/train/frame.txt','w').write(f'{w} {h} {cz} 120'); sys.exit()
# ---------- scenes ----------
n={'end':1,'title':1}.get(WHAT) or int(WHAT)
if n<3:
    os.environ['LEVEL']=str(n); sys.argv=['scene.py','1688','8','x','tall']; src=open('scene.py').read().split("\nif CH:\n")[0].replace("from chars2 import *","").replace("random.seed(7)\n","random.seed(7); BLK=set()\n",1)
    keep={k:globals()[k] for k in('present','tree','cane','rock')}; ns=globals(); exec(src,ns); M3.H=H; M3.BLK=set(); globals().update(keep); mood(*NIGHT)
    LV0=PATH
else: reset(); M3.TALL=True; H=build(n)
T=lambda gx,gy,z=0:G(gx,gy,H(gx,gy)+z-.01)
M3._tm.clear() if n<3 else None
for x in range(-3,20):      # a wood behind the map, so the camera can look up from the ground
    if n in(1,2,3,4,5,9): M3.H=H if n<3 else M3.H; e=empty(G(x+random.uniform(-.3,.3),-1.6-random.random()*2.2,0),None,random.uniform(1.1,1.7),random.random()*6)
    else: continue
    if n>=3 or True:
        if not M3._tm: M3.BLK=set(); t_=M3.tree(-9,-9,1,snow=.42 if n!=9 else .7,blk=None); 
        o=bpy.data.objects.new('tr',random.choice(list(M3._tm.values())[0])); bpy.context.scene.collection.objects.link(o); o.parent=e
CAM={ # camera (tile x, tile y, height), look at (tile x, tile y, height), lens
 1:((9.6,10.3,2.6),(12.6,5.4,.75),34),2:((6.6,10.6,2.4),(7.3,5.2,.65),32),3:((9.9,9.9,2.3),(12.9,4.6,.85),32),4:((9.6,7.9,2.2),(12.7,2.4,.8),32),5:((6.8,9.8,2.4),(9.2,4.2,.65),30),
 6:((2.0,8.2,2.4),(5.4,2.4,.7),32),7:((9.6,10.3,2.4),(12.0,4.9,.85),32),8:((4.9,8.9,2.5),(7.2,2.6,.85),32),9:((7.5,10.6,2.0),(7.5,5.3,.75),32),10:((3.9,8.6,1.9),(2.2,1.4,1.15),30),'end':((11.0,11.2,2.6),(12.2,5.6,.72),30),'title':((10.6,9.9,1.7),(11.2,5.0,.98),32)}
def tree_of(o): return [o]+[q for c in o.children for q in tree_of(c)]
P=lambda gx,gy:G(gx,gy,-.02)
F=lambda *a:None
def face_to(p,q): return math.atan2(q[0]-p[0],(q[1]-p[1])*K)      # turn at tile p toward tile q (0 = toward the viewer, +y)
WHO=[]; CREW=(mouthy,r5,brr,bow,wat,fre)
def put(f,gx,gy,to=None,s=1,z=None,**k):
    e=f(T(gx,gy) if z is None else G(gx,gy,z),s,0,**k)
    r=face_to((gx,gy),to) if to else 0
    if f in CREW: q=face_to((gx,gy),cp_); d=(r-q+pi)%(2*pi)-pi; r=q+max(-.95,min(.95,d))      # never show the back of a friend's head
    e.rotation_euler=(0,0,r); WHO.append(e); return e
def root(o):
    while o.parent: o=o.parent
    return o
def clear_view(cam):
    "take away trees, canes and lamps standing between the camera and a character"
    mine={}
    for e in WHO:
        for o in tree_of(e): mine[o.name]=e
    gone=0
    for _ in range(60):
        bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); hit=None
        for e in WHO:
            for dz in(.25,.6,.95,1.3):
                for dx in(-.42,0,.42):
                    t=e.matrix_world.translation+V((dx,0,dz)); d=t-cam; ok,loc,nn,ix,o,mm=bpy.context.scene.ray_cast(dg,cam,d.normalized(),distance=d.length-.45)
                    if ok and o.name not in mine:
                        r=root(o); n_=len(tree_of(r)); big=max((o.matrix_world@V(v)).z for v in o.bound_box)
                        if n_<80 and max(o.dimensions)<6 and big>.15 and (r.type=='EMPTY' or o.parent is None): hit=r; break
                if hit: break
            if hit: break
        if not hit: break
        for q in tree_of(hit)[::-1]: bpy.data.objects.remove(q)
        gone+=1
    print('cleared',gone)
c=CAM[int(WHAT) if WHAT.isdigit() else WHAT]; cp_=c[0][:2]
if WHAT=='1': put(ng,13.0,6.6,(10.8,8.2)); put(ng,14.1,6.9,(11,8.6),k=0,ph=1); put(ng,12.2,5.6,(10.5,8)); put(mouthy,10.2,7.1,(12.8,6.4)); put(r5,9.0,6.3,(12.8,6.6),lv=1)
if WHAT=='2': put(brr,7.3,5.4,(6.6,9.6),z=-.07); put(mouthy,5.6,4.2,(7.2,5.4)); put(r5,9.4,4.3,(7.4,6.0)); put(ng,3.9,2.4,(7,5)); put(ng,4.6,1.7,(7,5)); put(bur,5.0,2.9,(7,5))
if WHAT=='3': put(bow,12.9,6.6,(10.2,9.2)); put(mouthy,10.9,6.9,(12.6,7.0)); put(r5,9.9,6.2,(12.8,7)); put(brr,9.1,5.5,(12.6,7))
if WHAT=='4': put(rob,11.6,2.9,(9.8,6.4)); put(rob,12.7,2.4,(10.4,6),ph=1); put(rob,10.7,2.0,(9.7,6),ph=2.5); put(mouthy,9.6,5.2,(11.3,3.4)); put(bow,8.4,4.6,(11.3,3))
if WHAT=='5': e=empty(G(10.6,4,.03)); train(e); put(yet,10.3,6.1,(7.4,9)); put(mouthy,6.3,6.1,(9.8,6.0)); put(r5,5.3,5.6,(9.6,6)); put(brr,7.2,7.0,(9.8,6.3)); put(wat,8.25,6.0,(9.6,6.4)); put(cas,8.75,7.05,(7.1,9.7),ph=1.0)
if WHAT=='6': put(bur,5.0,3.4,(2.6,7)); put(bur,4.1,2.2,(2.8,7),ph=1); put(bur,6.0,2.2,(3.4,7),ph=3); put(bow,2.9,5.2,(4.9,3.4)); put(mouthy,1.7,4.6,(4.6,3.2)); put(fre,3.75,5.2,(5.6,4.2)); put(she,5.75,4.9,(3.2,7))
if WHAT=='7': put(r5,10.6,6.2,(12.6,6.0),lv=1); e=put(cop,12.5,5.7,(10.4,7.0),z=.45); put(mouthy,9.2,6.6,(12.4,6)); put(cop,13.4,3.6,(10.6,7),z=.95); put(cop,11.0,3.4,(10.4,7),z=1.05)
if WHAT=='8': put(san,7.9,4.3,(5.2,8)); put(san,9.4,3.0,(6.2,8),ph=1); put(mouthy,5.6,5.3,(7.6,4.5)); put(brr,4.4,4.6,(7.6,4.3))
if WHAT=='9': put(mouthy,6.3,6.4,(7.5,6.2)); put(brr,8.6,6.1,(7.4,6.4)); put(bow,5.1,5.7,(7.5,6.6)); put(r5,10.4,6.2,(7.5,6.8)); put(wat,9.4,7.0,(7.5,6.9)); put(fre,5.4,7.05,(7.5,6.8))
if WHAT=='10': put(kra,1.7,2.7,(3.6,7),s=1.12); put(ng,.7,3.0,(3.4,7),k=2); put(bur,2.7,2.6,(3.6,7),k=2); put(san,.2,2.2,(3,7),k=1); put(rob,3.5,2.2,(3.8,7),k=2); put(cas,4.35,2.9,(3.8,7),k=2); put(she,3.35,3.5,(3.7,7),k=2)
if WHAT=='end':
    for f,x,y in((brr,9.0,6.6),(bow,10.0,7.2),(mouthy,11.15,7.6),(r5,12.3,7.3),(rob,8.0,6.2),(bur,9.75,8.1),(ng,11.75,8.45),(kra,13.6,6.9),(cop,14.6,7.8),(san,7.3,7.2),(fre,10.45,6.2),(wat,11.75,6.2),(cas,13.75,7.5),(she,12.95,8.45)): put(f,x,y,(11,11.2))
if WHAT=='title':
    for f,x,y,k in((mouthy,10.75,6.7,{}),(r5,12.05,6.4,dict(lv=3)),(brr,13.0,5.75,{}),(bow,11.4,5.5,dict(look=.3)),(wat,9.75,5.7,{}),(fre,9.55,6.9,{})): put(f,x,y,(10.6,9.9),**k)
a=G(c[0][0],c[0][1],c[0][2]); b=G(c[1][0],c[1][1],c[1][2]); cam_p(a,b,c[2]); clear_view(a); f=light('AREA',a+V((-1.5,-.5,1.5)),150 if n not in(7,8) else 80,(1,.94,.88),3); aim(f,b)
if n not in(6,7,8): snowfall(a,b,420 if n==9 else 150,1.5 if n==9 else 1)
render(f'out/story/{"s"+WHAT if WHAT.isdigit() else WHAT}.png',round(1688*SC),round(1284*SC),SMP)
