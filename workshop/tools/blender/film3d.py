"""Shots for the short intro film: python3 film3d.py <shot> <samples> [scale]  -> out/film/<shot>.png (16:9, 1280x720 at scale 1)
Reuses the sets, characters and camera helpers of stories3d.py. First use: the storyboard (Dec 23, 2026)."""
import sys, os; os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('out/film',exist_ok=True)
SHOT=sys.argv[1]
# n = set (level), cam = (camera tile x, y, height), (look at), lens
SHOTS_={'1':(1,((10.4,9.6,1.25),(12.0,5.9,1.0),34)),'2':(1,((12.0,8.9,1.32),(12.0,6.6,1.12),42)),'3':(1,((10.6,9.9,1.5),(12.2,6.4,.70),40)),'4':(1,((10.9,9.9,1.35),(12.0,6.5,.80),38)),
   '5a':(1,((9.8,9.6,1.0),(11.3,6.4,.72),36)),'5b':(3,((9.9,9.9,1.2),(12.0,5.9,.85),36)),'5c':(5,((6.6,9.9,1.2),(8.0,6.4,.75),36)),'6':(9,((7.5,10.6,.75),(7.5,5.2,1.05),30)),'7':(1,((10.7,8.7,.80),(11.3,5.6,.80),30))}
KEEP=set()
def scroll(gx,gy,z,w,h,names,cross=0,ink=0,rot=0,title='NICE LIST'):
    e=empty(G(gx,gy,z)); e.rotation_euler=(-.12,0,rot); pp=mat('pap',(246,232,198),.8,bump=.15); wd=mat('rod',(120,70,34),.5); tx=mat('inkk',(52,34,28),.7); rd=mat('inkr',(190,16,24),.4,coat=.6)
    box((0,0,0),(w,.02,h),pp,e,bev=.008); [cone((0,-.01,s*h/2),.045,.045,w*1.08,wd,e,rot=(0,pi/2,0)) for s in(-1,1)]; [ball((x*w*.56,-.01,s*h/2),(.06,.06,.06),mat('gold',(245,190,60),.25,metal=1),e) for x in(-1,1) for s in(-1,1)]
    text(title,(0,-.012,h/2-h*.17),h*.12,rd,e,ext=.001).data.offset=.003; q=h*.66/len(names)
    for i,nm in enumerate(names):
        z_=h/2-h*.30-q*i; t_=text(nm,(0,-.012,z_),q*.62,tx,e,ext=.0005).data; t_.offset=.0008; t_.bevel_depth=.0004; u=1 if i<cross else ink if i==cross else 0
        if u: L=w*.74*u; tube([V((-w*.37+L*t/8,-.035,z_+.010*math.sin(t*2.1))) for t in range(9)],q*.07,rd,e)
    WHO.append(e); return e
def clear(x0,x1,y0,y1):      # take scenery off these tiles
    for o in [o for o in bpy.data.objects if o.parent is None and o.type=='EMPTY']:
        gx=o.location.x-.5+8; gy=-o.location.y/K-.5+4.02
        if x0<=gx<=x1 and y0<=gy<=y1 and o.location.length>.1:
            for q in tree_of(o)[::-1]: bpy.data.objects.remove(q)
def stand(gx,gy):
    e=empty(G(gx,gy,0)); KEEP.add(e.name); wd=mat('stw',(112,66,36),.6,bump=.3); box((0,.06,.52),(.09,.09,1.0),wd,e); box((0,.04,.06),(.62,.40,.10),wd,e); box((0,.03,.98),(.92,.08,.09),wd,e); box((0,.05,1.03),(.98,.16,.05),snowmat(),e,bev=.02); return e
def puff(gx,gy,c,n=70,R=.62):
    m=mat('puf',c,.9,emit=.5); random.seed(4)
    for i in range(n): a=i*2.4; r=R*(.55+.6*random.random()); ball(G(gx,gy,0)+V((r*math.cos(a),.25+.3*math.sin(a),.10+i/n*1.15)),(.05+.13*random.random()**2,)*3,m)
def quill(p):
    e=empty(p); e.rotation_euler=(.25,.62,0); w_=mat('qui',(238,238,246),.8); cone((0,0,.10),.012,.003,.0,mat('inkk',(52,34,28),.7),e) if 0 else None
    tube([V((0,0,0)),V((.01,0,.35)),V((.05,0,.95))],.012,w_,e); [box((.03+.02*i/12+s*.055*math.sin(.4+i/12*2.5),0,.38+i*.045),(.12*math.sin(.4+i/12*2.5),.008,.05),w_,e,rot=(0,-s*.6,0),bev=.004) for i in range(12) for s in(-1,1)]; ball((0,0,0),(.022,)*3,mat('inkr',(190,16,24),.4,coat=.6),e)
    f=mat('kf',(150,20,26),.85,bump=.6); hd=empty((.02,-.03,.20),e); ball((.10,.03,-.02),(.13,.10,.11),f,hd); [tube([V((.12,-.04,.05-.05*i)),V((.02,-.09,.04-.045*i)),V((-.03,-.03,.02-.04*i))],.032,f,hd) for i in range(3)]; [cone((-.045,0,.02-.04*i),.022,.002,.07,mat('claw',(40,34,38),.3),hd,rot=(0,-pi/2,0)) for i in range(3)]; tube([V((.14,.03,-.03)),V((.45,.0,-.22)),V((.95,-.05,-.6))],.10,mat('ksl2',(84,44,30),.9,bump=.5),hd); [ball((.24+.02*math.cos(i),.02+.10*math.cos(i*1.05),-.10+.09*math.sin(i*1.05)),(.065,)*3,mat('cuf',(238,228,205),.95,bump=.9),hd,lump=.01) for i in range(7)]
def night_(k=.22):
    for o in bpy.data.objects:
        if o.type=='LIGHT': o.data.energy*=k; o.data.color=(.45,.6,1)
    world((.05,.09,.26),.55)
def glow_(gx,gy,z,e_,col=(1,.72,.36),r=.5): return light('AREA',G(gx,gy,z),e_,col,r)
def play():
    names=['Bowregard','Mouthy','Brrrnard','Badmouthy','Burnie']
    if SHOT=='1': night_(); clear(9,12.4,5.5,9.5); stand(12.55,6.6); scroll(12.55,6.72,.78,.62,.80,names); put(kra,11.35,6.0,(11.4,9.2),s=1.0); aim(glow_(11.2,8.0,2.0,60),G(12.2,6,.9))
    if SHOT=='2': clear(9,12.6,5.2,9.5); stand(12.0,6.45); scroll(12.0,6.62,1.10,1.0,1.10,names,cross=3,ink=0) if 0 else scroll(12.0,6.62,1.10,1.0,1.10,['Robin','Burnie','Badmouthy','Mouthy','Bowregard'],cross=2,ink=.7); quill(G(12.0,6.62,1.10)+V((.20,-.06,-.02)))
    if SHOT=='3': put(ng,12.2,6.6,(11.2,9.6)); puff(12.2,6.6,(150,84,220)); put(mouthy,10.6,6.0,(12.2,6.9)); present(13.4,6.9,.5,1); present(13.9,6.2,.4,2)
    if SHOT=='4': stand(12.3,6.0); put(mouthy,11.3,6.9,(12.3,6.6),ammo=False,sway=1); [box(G(12.3,6.25,.05)+V((dx,-.1,0)),(.14,.10,.01),mat('pap',(246,232,198),.8),rot=(0,0,dx*7)) for dx in(-.3,.05,.35)]
    if SHOT=='5a': put(mouthy,10.8,7.1,(13.5,8.3),act=1,lv=1); put(r5,12.3,6.5,(14,8.5),lv=3,act=.7); put(ng,14.2,6.9,(11,8))
    if SHOT=='5b': put(brr,11.2,6.7,(13.8,8),lv=3,act=.8); put(bow,12.9,6.7,(14.8,8.4),lv=2,act=1)
    if SHOT=='5c': put(wat,7.2,7.0,(9.4,8.4),lv=2,act=1); put(fre,8.8,6.8,(10.5,8.6),lv=3,act=.9); g_=empty(G(10.05,7.4,0)); chars4.gman(g_,(0,0,.30),2.0)
    if SHOT=='6':
        put(kra,7.5,4.2,(7.5,11),s=1.45)
        for f,x,y,k in((ng,6.5,6.2,{}),(bur,8.5,6.3,{}),(san,5.3,5.3,{}),(rob,9.6,5.5,{}),(cas,4.5,6.4,{}),(she,10.5,6.4,{}),(yet,11.6,5.0,{}),(cop,3.5,5.2,dict(z=.7))): put(f,x,y,(7.5,10.6),**k)
        for o in bpy.data.objects:
            if o.type=='LIGHT': o.data.energy*=.45
        q=light('AREA',G(7.5,1.5,3.2),900,(1,.35,.25),4); aim(q,G(7.5,5.5,.8))
    if SHOT=='7': put(mouthy,11.2,6.3,(10.7,8.7),act=1); p=G(10.7,8.7,.80).lerp(G(11.2,6.3,.70),.40); KEEP.add(ball(p+V((.36,0,.10)),(.17,)*3,mat('sb',(246,250,255),.8,bump=.9,bscale=9),lump=.02).name); random.seed(2); [ball(p+V((.30+random.uniform(-.35,.35),random.uniform(0,.8),random.uniform(-.25,.3))),(random.uniform(.008,.025),)*3,mat('sb',(246,250,255),.8,bump=.9,bscale=9)) for i in range(40)]
src=open('stories3d.py').read()
def cut(a,b,new):
    global src; i=src.index(a); j=src.index(b,i); src=src[:i]+new+src[j:]
cut("n={'end':1","if n<3:","n=SHOTS_[SHOT][0]\n"); cut("c=CAM[","a=G(c[0]","c=SHOTS_[SHOT][1]; cp_=c[0][:2]\nplay()\n")
i=src.index('render(f\'out/story/{"s"'); src=src[:i]+"render(f'out/film/{SHOT}.png',round(1280*SC),round(720*SC),SMP)\n"
src=src.replace('if ok and o.name not in mine:','if ok and o.name not in mine and root(o).name not in KEEP:')
exec(compile(src,'stories3d.py','exec'))
