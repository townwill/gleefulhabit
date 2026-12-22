"""Renders the animation frames for the game (transparent PNGs in out/spr/<name>/), then pack3d.py makes the sheets.
  python3 sprites3d.py <samples> <name[,name...]|all> [test]
Baddies: s (toward viewer), e (right), n (away), 8 walk frames each (16 for the slow bosses); the game mirrors e for left.
Truck: 13 headings (0 = toward viewer, 6 = right, 12 = away), 2 wheel frames. Towers: <level>_<frame>.
[test] renders only a few poses of each."""
import sys, os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
from chars2 import *
import lib, contextlib
PX=120                         # pixels per tile (2.5x the 48 px stage tile)
LEAN=-.36
sin,cos,pi=math.sin,math.cos,math.pi
S=int(sys.argv[1]); WHICH=sys.argv[2]; TEST=len(sys.argv)>3

# ---------- rig helpers: the models are loose parts under one empty, so limbs are picked by position ----------
def ctr(o):
    if o.type=='CURVE':
        p=[V(q.co[:3]) for s in o.data.splines for q in s.points]; return sum(p,V((0,0,0)))/len(p)+o.location
    return o.location.copy()
def pick(e,f): return [o for o in e.children if f(*ctr(o),o)]
def pivot(e,objs,at):
    p=empty(at,e); at=V(at)
    for o in objs: o.parent=p; o.location=o.location-at
    return p
def tree_of(o):
    r=[o]
    for c in o.children: r+=tree_of(c)
    return r
def delete(o):
    for q in tree_of(o)[::-1]: bpy.data.objects.remove(q)
def stick_textures(e):
    """noise follows the character instead of swimming through world space"""
    for m in lib._m.values():
        nt=m.node_tree; tc=None
        for l in list(nt.links):
            if l.from_socket.name=='Position' and l.from_node.type=='NEW_GEOMETRY':
                if not tc: tc=nt.nodes.new('ShaderNodeTexCoord'); tc.object=e
                nt.links.new(tc.outputs['Object'],l.to_socket)
def begin(): lib._m.clear(); reset(); world((.16,.26,.62),.75)
def finish(w,h,cz):
    g=link(mkbm(lambda bm: bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=12)),'g',mat('gnd',(232,239,250),.8)); g.location.z=-.03; g.visible_camera=False   # snow bounce light only
    light('SUN',(0,0,5),2.7,(1,.9,.86),.07,rot=(math.radians(52),0,math.radians(-46)))
    r=light('AREA',(-9,8,9),700,(.42,.58,1),6); aim(r,(0,0,0))
    f=light('AREA',(1.5,-6,6),170,(1,.95,.9),4); aim(f,(0,0,.6))
    camera((0,0,cz),w); bpy.context.scene.camera.data.sensor_fit='HORIZONTAL'
    bpy.context.scene.render.use_persistent_data=True
    global FR; FR=(w,h,cz)
def shot(name,fr):
    w,h,cz=FR; d='out/spr/'+name; os.makedirs(d,exist_ok=True)
    fd=os.dup(1); nul=os.open(os.devnull,os.O_WRONLY); sys.stdout.flush(); os.dup2(nul,1)
    try: render(f'{d}/{fr}.png',round(w*PX),round(h*PX),S,True)
    finally: os.dup2(fd,1); os.close(nul); os.close(fd)
    open(d+'/frame.txt','w').write(f'{w} {h} {cz} {PX}')
def face(e,rot): e.rotation_mode='ZYX'; e.rotation_euler=(LEAN,0,rot)

# ---------- baddies ----------
DIRS=(('s',.12),('e',.95),('n',2.85))
def gait(e,legs,arms,extra,A,lift,bob,armA=.5,roll=.03,N=8):
    """legs/arms = {side: pivot}; everything else goes on one body pivot that bobs and rolls"""
    lp=set(legs.values()); body=pivot(e,[o for o in e.children if o not in lp],(0,0,.3)); z0={k:p.location.z for k,p in legs.items()}
    def pose(i):
        t=i/N*2*pi
        for s,p in legs.items(): p.rotation_euler.x=-A*sin(t)*s; p.location.z=z0[s]+lift*max(0,cos(t)*s)
        for s,p in arms.items(): p.rotation_euler.x=armA*sin(t)*s
        body.location.z=.3+bob*abs(cos(t)); body.rotation_euler=(.05,roll*cos(t),.06*sin(t))
        if extra: extra(t)
    pose.n=N; return pose
def r_naughty():
    e=naughty((0,0,0),1.08); L={s:pivot(e,pick(e,lambda x,y,z,o:z<.3 and .05<x*s<.2),(s*.1,0,.3)) for s in(-1,1)}
    a={-1:pivot(e,pick(e,lambda x,y,z,o:x<-.18 and z>.38 and o.name[0]!='e'),(-.14,0,.58))}; k=pivot(e,pick(e,lambda x,y,z,o:x>.15 and z>.35),(.14,.05,.75))
    h=[o for o in e.children if o.type=='EMPTY' and abs(o.location.z-.8)<.01][0]
    def ex(t): k.rotation_euler=(.10*sin(t*2),.07*sin(t),0); h.rotation_euler=(.04*sin(2*t),.09*sin(t),0)
    return e,gait(e,L,a,ex,.75,.06,.05,.3),(2.1,2.3,.95)
def r_imp():
    e=imp((0,0,0),1.1); L={s:pivot(e,pick(e,lambda x,y,z,o:z<.15 and x*s>0),(s*.13,0,.24)) for s in(-1,1)}
    for p in L.values(): p.scale=(1.15,1.15,1.7); p.location.z=.31
    a={s:pivot(e,pick(e,lambda x,y,z,o:x*s>.3 and z>.3),(s*.26,0,.44)) for s in(-1,1)}; f=pivot(e,pick(e,lambda x,y,z,o:o.type=='CURVE' and z>.76),(0,.03,.68))
    def ex(t): f.scale=(1,1,1+.16*sin(2*t+1)); f.rotation_euler=(.10*sin(t),.16*cos(2*t),.5*sin(t))
    return e,gait(e,L,a,ex,.6,.07,.05,.55,.08),(1.8,2.1,.8)
def r_bandit():
    e=bandit((0,0,0),1.12); L={s:pivot(e,pick(e,lambda x,y,z,o:z<.12 and x*s>.1 and y<.1),(s*.14,0,.24)) for s in(-1,1)}
    a={s:pivot(e,pick(e,lambda x,y,z,o:abs(x*s-.24)<.012 and .4<z<.6),(s*.2,0,.62)) for s in(-1,1)}
    T=pivot(e,pick(e,lambda x,y,z,o:x<-.1 and y>.13),(-.12,.2,.2)); K_=pivot(e,pick(e,lambda x,y,z,o:x>.15 and y>.05 and z>.4),(.25,.12,.6))
    def ex(t): T.rotation_euler=(.08*sin(2*t),0,.28*sin(t)); K_.rotation_euler=(.07*sin(2*t),.08*sin(t),0)
    return e,gait(e,L,a,ex,.8,.07,.05,.7),(2.3,2.4,1.0)
def r_yeti():
    e=yeti((0,0,0),1.08); L={s:pivot(e,pick(e,lambda x,y,z,o:z<.36 and .13<x*s<.36),(s*.23,0,.55)) for s in(-1,1)}
    a={s:pivot(e,pick(e,lambda x,y,z,o:x*s>.48 and z<1.35),(s*.5,0,1.2)) for s in(-1,1)}
    return e,gait(e,L,a,None,.5,.09,.05,.42,.06,16),(2.6,2.9,1.2)
def r_krampus():
    e=krampus((0,0,0),1.18); L={s:pivot(e,pick(e,lambda x,y,z,o:z<.5 and .1<x*s<.3),(s*.2,0,.62)) for s in(-1,1)}
    a={s:pivot(e,pick(e,lambda x,y,z,o:x*s>.5 and z<1.4),(s*.45,0,1.1)) for s in(-1,1)}; h=[o for o in e.children if o.type=='EMPTY' and abs(o.location.z-1.42)<.01][0]
    def ex(t): h.rotation_euler=(.05*sin(2*t),.07*sin(t),0)
    return e,gait(e,L,a,ex,.6,.08,.05,.35,.05,16),(2.7,2.9,1.2)
def do_walk(name,fn):
    begin(); e,pose,fr=fn(); stick_textures(e); finish(*fr)
    for d,r in DIRS:
        face(e,r)
        for i in ((0,2) if TEST else range(pose.n)): pose(i); shot(name,f'{d}{i}')
def do_ghost():
    for i in ((0,3) if TEST else range(8)):          # the robe itself ripples, so rebuild each frame
        t=i/8*2*pi; begin(); e=ghost((0,0,0),.98,0,ph=t); b=pivot(e,list(e.children),(0,0,.9)); b.rotation_euler=(.06*sin(t),.07*sin(t),0); finish(1.9,2.6,1.05)
        for q in pick(b,lambda x,y,z,o:abs(x)>.4 and z>0): q.location.z+=.04*sin(t+(1 if q.location.x>0 else 2.5))
        for d,r in DIRS: face(e,r); shot('ghost',f'{d}{i}')
def do_truck():
    begin(); e=truck((0,0,0),.86); lug=mat('lug',(60,64,76),.4,metal=.6); W=[]
    for y in(-.45,.5,.86,1.72,2.08):
        for s in(-1,1):
            w=pivot(e,pick(e,lambda x,y2,z,o:abs(y2-y)<.01 and abs(z-.2)<.01 and x*s>.2),(s*.34,y,.2)); W.append(w)
            for k in range(5): box((s*.09,.065*cos(k*1.2566),.065*sin(k*1.2566)),(.03,.034,.034),lug,w,bev=0)
    b=pivot(e,[o for o in e.children if o not in W],(0,.8,.3)); r=pivot(e,list(e.children),(0,.78,0)); r.location=(0,0,0)
    stick_textures(e); finish(3.7,3.5,.35); e.rotation_mode='ZYX'
    for h in ((0,3,6,12) if TEST else range(13)):
        for i in ((0,) if TEST else range(2)):
            e.rotation_euler=(-.10,0,h/12*pi); b.location.z=.3+.022*i; b.rotation_euler=(.006*(1-2*i),.014*(1-2*i),0)
            for w in W: w.rotation_euler.x=i*.628
            shot('truck',f'h{h:02d}_{i}')

# ---------- towers: 4 looks each (level 0-3) ----------
BULB=[(255,60,50),(255,196,60),(70,220,110),(80,150,255)]
def trim(e,lv,r):
    """the stand gets richer: evergreen garland, then ice, then gold with lights"""
    pts=lambda n,q,z,o=0:[V((q*cos(i/n*2*pi+o),q*sin(i/n*2*pi+o),z)) for i in range(n)]
    if lv==1:
        tube(pts(20,r,.25),.045,mat('garl',(28,116,58),.8,bump=1,bscale=40),e,cyc=True)
        for p in pts(9,r+.035,.255): ball(p,.034,mat('berry2',(220,24,34),.2,coat=1),e,seg=10)
    if lv==2:
        ic=mat('icet',(120,205,255),.06,coat=1,emit=.5); tube(pts(20,r,.25),.045,ic,e,cyc=True)
        for i,p in enumerate(pts(15,r+.02,.15)): cone(p,.035,.002,.16+.06*(i%3),ic,e,rot=(pi,0,0),seg=7)
    if lv==3:
        gd=mat('gold',(245,190,60),.25,metal=1); tube(pts(24,r,.26),.05,gd,e,cyc=True); tube(pts(24,r+.03,.06),.04,gd,e,cyc=True)
        for i,p in enumerate(pts(12,r+.055,.17)): ball(p,.042,mat('bulb%d'%(i%4),BULB[i%4],.4,emit=4),e,seg=10)
def crystals(e,L):
    ic=mat('icet',(120,205,255),.06,coat=1,emit=.5)
    for x,y,h,a in L: cone((x,y,.34+h*.42),h*.26,.004,h,ic,e,rot=(a,x*1.0,0),seg=6,smooth=False)
def t_elf(lv):
    if lv==2: mat('elfg',(52,140,214),.8,bump=.5,bscale=60,sheen=.4); mat('elfd',(28,78,140),.8); mat('red',(236,242,250),.7,bump=.4,bscale=70,sheen=.4)
    if lv==3: mat('elfg',(206,34,40),.8,bump=.5,bscale=60,sheen=.4); mat('elfd',(120,18,26),.8); mat('red',(40,140,64),.7,bump=.4,bscale=70,sheen=.4)
    e=elf((0,0,0),1); trim(e,lv,.46); b=[o for o in e.children if o.type=='EMPTY'][0]; h=[o for o in b.children if o.type=='EMPTY' and o.location.z>.7][0]; a=[o for o in b.children if o.type=='EMPTY' and o.location.z<.7][0]
    wh=mat('fluff',(245,246,250),.95,bump=1,bscale=30,sheen=.6); gold=mat('gold',(245,190,60),.25,metal=1); spin=None
    if lv==1:
        for q in((-.3,-.2,.41,.085),(-.33,-.04,.4,.075),(-.19,-.31,.4,.075),(-.27,-.13,.52,.075)): ball(q[:3],q[3],wh,e,lump=.1)
        a.scale=(1.2,)*3
    if lv==2:
        crystals(e,[(-.33,-.12,.34,.1),(-.24,-.28,.22,.3),(.34,.05,.38,-.1),(.3,.24,.26,-.2),(-.3,.18,.3,-.2)])
        a.scale=(1.22,)*3; ic=mat('icet',(120,205,255),.06,coat=1,emit=.5)
        for o in a.children:
            if o.data.materials[0].name.startswith(('cop','fluff')): o.data.materials[0]=ic
    if lv==3:
        for o in list(a.children): delete(o)
        a.location=(.03,-.32,.52); a.scale=(1.25,)*3; ax=empty((0,0,0),a); ax.rotation_euler=(1.42,0,0); spin=empty((0,0,0),ax); st=mat('gsteel',(170,182,204),.25,metal=1)
        for i in range(6): q=i/6*2*pi; cone((.075*cos(q),.075*sin(q),.1),.036,.036,.44,st,spin,seg=14); ball((.075*cos(q),.075*sin(q),.315),.03,wh,spin,seg=10)
        for z in(.0,.24): ring((0,0,z),.115,.115,.022,gold,spin)
        cone((0,0,-.16),.14,.14,.16,gold,ax); ball((0,.17,-.14),(.11,.11,.11),mat('glass',(170,220,250),.05,coat=1),ax)
        for i in range(5): ball((-.13-.05*i,-.02+.01*i*i,.42-.012*i*i),.04,wh,b,seg=12)
    ball0=[o for o in a.children if o.type=='MESH' and o.location.y<-.29]; ay=a.location.copy()
    def pose(k):
        t=k/4*2*pi; b.scale=(1,1,1); h.rotation_euler=(0,0,0); b.rotation_euler=(0,0,0); a.location=ay
        for o in ball0: o.hide_render=False
        if k<4: b.scale=(1,1,1+.02*sin(t)); h.rotation_euler=(.03*cos(t),.07*sin(t),.05*sin(t))
        else:
            j=k-4; q=(1,.55,.2)[j]; b.rotation_euler=(-.16*q,0,0); a.location=ay+V((0,.12*q,.02*q)); h.rotation_euler=(-.1*q,0,0)
            for o in ball0: o.hide_render=j<2
            if spin: spin.rotation_euler.z=j*.35
    return e,pose,7,.3,(1.8,2.2,.95)
def t_mortar(lv):
    e=mortar((0,0,0),1); trim(e,lv,.46); gold=mat('gold',(245,190,60),.25,metal=1); b=[o for o in e.children if o.type=='EMPTY' and o.location.z>.6][0]
    B=[b]; pk=mat('taffy',(255,120,180),.12,coat=1,sss=.2)
    if lv==1:
        b.scale=(1.16,)*3; b.location.z=.7
        for z in(-.02,.25): ring((0,0,z),.262,.262,.03,gold,b)
    if lv>=2:
        b.scale=(1.16,)*3; b.location.z=.7
        if lv==2:
            for m in(mat('irond',(0,0,0)),): next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(.35,.05,.16,1)
            for i in range(11):
                q=i/11*2*pi+.2; l=.12+.1*((i*7)%3); c,s=cos(q),sin(q); tube([V((c*.27,s*.27,.42)),V((c*.315,s*.315,.38)),V((c*.3,s*.3,.38-l)),V((c*.29,s*.29,.36-l))],[.05,.055,.04,.05],pk,b)
            for q in((-.3,-.3,.17,.05),(.12,-.4,.13,.04),(.36,-.22,.13,.045),(-.4,0,.1,.04)): ball((q[0],q[1],.36),(q[2],q[2],q[3]),pk,e)
            for o in e.children:
                if o.name.startswith('mint'): o.data.materials[1]=pk
            for o in b.children:
                if o.name.startswith('mint'): o.data.materials[1]=pk
        if lv==3:
            gr=mat('cgreen',(28,150,70),.25,coat=1); ir=mat('irond',(58,62,78),.35)
            for s in(-1,1):
                c=empty((s*.36,.1,.62),e,.68); c.rotation_euler=(.55,s*.34,0); ball((0,0,-.02),(.25,)*3,ir,c); cone((0,0,.18),.24,.27,.4,gold,c,seg=32); ring((0,0,.38),.27,.27,.05,ir,c); m=mint((0,0,.46),.245,c,rot=(.3,.2,0)); m.data.materials[1]=gr; B.append(c)
            b.location=(0,-.02,.78)
            for o in e.children:
                if o.type=='MESH' and o.name.startswith('box'): o.hide_render=True
    M=[[o for o in c.children if o.name.startswith('mint')][0] for c in B]; L0=[c.location.copy() for c in B]; ms=[(m.location.copy(),m.scale.x) for m in M]
    def pose(k):
        q=(0,1,.6,.25,.05)[k]; g=(1,0,0,.55,.9)[k]
        for c,l in zip(B,L0): ax=c.rotation_euler.to_matrix()@V((0,0,1)); c.location=l-ax*.13*q
        for m,(l,s) in zip(M,ms): m.hide_render=g==0; m.scale=(s*max(g,.01),)*3; m.location=l-V((0,0,.2*(1-g)))
    return e,pose,5,.22,(1.9,2.2,.9)
def t_cocoa(lv):
    if lv==1: mat('knit',(34,128,62),.9,bump=1,bscale=60,sheen=.5)
    if lv==2: mat('knit',(60,120,200),.9,bump=1,bscale=60,sheen=.5)
    if lv==3: mat('cer',(214,130,72),.2,metal=1); mat('knit',(120,20,24),.9,bump=1,bscale=60,sheen=.5); mat('knitw',(245,190,60),.3,metal=1)
    e=cocoa((0,0,0),.98); co=mat('cocoa',(140,78,44)); cer=mat('cer',(0,0,0)); mm=mat('marsh',(255,248,240)); base_=[o for o in e.children if o.location.z<.36 and o.type=='MESH']; trim(e,lv,.46)
    D9=pivot(e,pick(e,lambda x,y,z,o:o.type=='CURVE' and .15<math.hypot(x,y)<.26 and 1.05<z<1.25),(0,0,.98)); D6=pivot(e,pick(e,lambda x,y,z,o:o.type=='CURVE' and .06<math.hypot(x,y)<.15 and z>1.3),(0,0,1.2))
    F=pivot(e,[D9,D6]+pick(e,lambda x,y,z,o:o.type=='MESH' and math.hypot(x,y)<.05 and z>1.05),(0,0,.98)); MM=pick(e,lambda x,y,z,o:o.type=='MESH' and abs(math.hypot(x,y)-.325)<.01 and z>.95)
    fl=None
    if lv>=1: 
        for x,y,rx in((-.2,.22,-.25),(-.3,.08,-.35)):
            c=empty((x,y,.98),e); c.rotation_euler=(-.1,rx,0); r1=mat('cred',(214,24,34),.25,coat=1); w1=mat('cwhite',(248,244,240),.25,coat=1); P=[V((0,0,.055*i)) for i in range(7)]+[V((-.08+.08*cos(q),0,.33+.08*sin(q))) for q in(.6,1.2,1.8,2.4,3.1)]
            for i in range(len(P)-1): tube([P[i],P[i+1]],.03,r1 if i%2 else w1,c)
    if lv==2:
        for i in range(16): q=i/16*2*pi; ball((.36*cos(q),.36*sin(q),1.02+.03*(i%2)),.1+.02*(i%3),mm,e,lump=.15,seg=16)
        for i in range(7): q=i/7*2*pi; ball((.12*cos(q),.12*sin(q),.5),.085,mm,F,seg=16)
        ball((0,0,.56),.11,mm,F)
        for q,l in((-1.9,.3),(-1.2,.2),(-2.5,.18)): tube([V((.42*cos(q),.42*sin(q),1.02)),V((.47*cos(q),.47*sin(q),.95)),V((.45*cos(q),.45*sin(q),.95-l))],[.07,.065,.055],mm,e)
    if lv==3:
        f1=mat('flame',(255,140,0),.5,emit=.8); f2=mat('ember',(255,60,0),.5,emit=.9); fl=empty((0,0,.36),e)
        for i in range(14):
            q=i/14*2*pi; r=.39; h=.2+.09*(i%3); tube([V((r*cos(q),r*sin(q),0)),V(((r+.05)*cos(q+.1),(r+.05)*sin(q+.1),h*.5)),V((r*cos(q+.15),r*sin(q+.15),h))],[.06,.05,.004],f1 if i%2 else f2,fl)
        next(n for n in co.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Color'].default_value=(.8,.08,.0,1); next(n for n in co.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength'].default_value=.16
    mug=pivot(e,[o for o in e.children if o.location.z>.36 or o.type=='EMPTY' or (o.type=='CURVE' and ctr(o).z>.4)],(0,0,.35)); mug.scale=((1,1.1,1.1,1.14)[lv],)*3
    mz=[o.location.z for o in MM]; spl=empty((0,0,1.0),e)
    for i in range(8): q=i/8*2*pi; ball((.42*cos(q),.42*sin(q),.24+.08*(i%2)),.045,co,spl,seg=10)
    def pose(k):
        t=k/4*2*pi; D9.rotation_euler.z=k*.1745; D6.rotation_euler.z=-k*.2618
        for i,(o,z) in enumerate(zip(MM,mz)): o.location.z=z+.02*sin(t+i*2)
        for o in spl.children: o.hide_render=k<4
        q=(0,0,0,0,1,.5)[k]; F.scale=(1+.12*q,1+.12*q,1+.35*q); mug.rotation_euler=(0,0,0); spl.scale=(1-.15*(k==5),)*3; spl.location.z=1.0-.1*(k==5)
        if fl: fl.scale=(1,1,1+.2*sin(t*1+.5)); fl.rotation_euler.z=k*.449
    return e,pose,6,-.1,(2.0,2.3,1.0)
def t_reindeer(lv,happy):
    if lv==1: mat('scarfr',(40,110,210),.9,bump=1,bscale=55,sheen=.5); mat('hoof',(245,190,60),.25,metal=1)
    if lv==3: mat('ant2',(255,200,70),.25,metal=.9,emit=.35); mat('hoof',(245,190,60),.25,metal=1); mat('scarfr',(110,40,160),.9,bump=1,bscale=55,sheen=.5)
    e=reindeer((0,0,0),1,happy=happy); trim(e,lv,.52); gold=mat('gold',(245,190,60),.25,metal=1); B=[[o for o in e.children if o.type=='EMPTY'][0]]
    if lv==1:
        wg=mat('wing',(240,246,255),.6,sheen=.4,emit=.12)
        for s in(-1,1):
            for i in range(4): ball((s*(.27+.055*i),.16+.02*i,.44+.075*i-.01*i*i),(.05,.02,.17-.015*i),wg,B[0],rot=(-.2,s*(.95-.18*i),0),seg=16)
    if lv==2:
        e2=reindeer((0,0,0),1,happy=happy); b2=[o for o in e2.children if o.type=='EMPTY'][0]; b2.parent=e
        for o in list(e2.children): delete(o)
        bpy.data.objects.remove(e2); B[0].scale=b2.scale=(.86,)*3; B[0].location=(-.2,-.1,.34); b2.location=(.22,.2,.36); B[0].rotation_euler.z=-.1; b2.rotation_euler.z=.12; B.append(b2)
        for q in tree_of(b2):
            if q.type=='CURVE' and q.data.materials[0].name.startswith('scarfr'): q.data.materials[0]=mat('scarfb',(36,140,72),.9,bump=1,bscale=55,sheen=.5)
    if lv==3:
        B[0].scale=(1.2,)*3; rb=mat('robe3',(110,40,160),.8,bump=.4,bscale=50,sheen=.5); ball((0,.14,.37),(.225,.17,.185),rb,B[0]); ring((0,.0,.36),.0,.0,.001,gold,B[0],8)
        for i in range(9): q=pi*i/8; ball((.235*cos(q),-.02,.36+.19*sin(q)),.03,gold,B[0],seg=10)
        st=mat('star3',(255,220,110),.3,emit=5); H=[o for o in B[0].children if o.type=='EMPTY'][0]
        for i,(x,z) in enumerate(((-.165,.44),(.165,.44),(-.245,.385),(.245,.385))): ball((x,.0,z),.042,st,H,seg=12)
        S5=empty((0,-.02,.5),H)
        for k in range(5): cone((.06*sin(k*1.2566),0,.06*cos(k*1.2566)),.04,.002,.14,st,S5,rot=(0,k*1.2566,0),seg=6)
    HH=[[o for o in b.children if o.type=='EMPTY'][0] for b in B]; h0=[h.rotation_euler.copy() for h in HH]; b0=[b.location.copy() for b in B]
    def pose(k):
        for i,(h,r,b,l) in enumerate(zip(HH,h0,B,b0)):
            h.rotation_euler=r; b.location=l; b.rotation_euler.x=0
            if k==1: h.rotation_euler=(r.x+.04,r.y+(.16 if i==0 else -.14),r.z+.1)
            if k==2: h.rotation_euler=(r.x-.05,r.y-.05,r.z); b.location=l+V((0,0,.05))
            if k==3: h.rotation_euler=(r.x+.42,r.y,r.z)
            if k==4: h.rotation_euler=(r.x-.28,r.y,r.z); b.rotation_euler.x=-.12; b.location=l+V((0,0,.07))
    return e,pose,(2,) if happy else (0,1,3,4),.25,(1.9,2.8,1.15)
def do_tower(n,lv):
    for hp in ((0,1) if n=='reindeer' and not TEST else (0,)):
        begin(); e,pose,K_,rot,fr=(t_reindeer(lv,hp) if n=='reindeer' else {'elf':t_elf,'mortar':t_mortar,'cocoa':t_cocoa}[n](lv)); stick_textures(e); finish(*fr); face(e,rot)
        ks=K_ if hasattr(K_,'__len__') else range(K_)
        for k in ((0,4) if TEST and n!='mortar' else (0,1) if TEST else ks): pose(k); shot(n,f'{lv}_{k}')

# ---------- small things ----------
def do_props():
    begin(); e=empty((0,0,.5)); g=mat('gold',(255,196,50),.22,metal=1); g2=mat('gold2',(226,150,20),.3,metal=1); d=empty((0,0,0),e); d.rotation_euler=(pi/2-E+.05,0,0)
    cone((0,0,0),.42,.42,.1,g2,d,seg=48); ring((0,0,.05),.38,.38,.05,g,d,32)
    ball((0,0,.05),(.3,.3,.03),g,d)
    for k in range(5): cone((.11*sin(k*1.2566),.11*cos(k*1.2566),.085),.075,.004,.2,g,d,rot=(-pi/2,0,-k*1.2566),seg=4)
    finish(1.1,1.1,.5); shot('coin','0')
    begin(); e=empty((0,0,0),None,1,.35); s=.62; m1=mat('p',(206,30,42),.4,coat=.5); m2=mat('q',(250,214,90),.3,coat=.5)
    box((0,0,s/2),(s,s,s),m1,e,bev=.03); box((0,0,s/2),(s*1.02,s*.2,s*1.03),m2,e,bev=.01); box((0,0,s/2),(s*.2,s*1.02,s*1.03),m2,e,bev=.01)
    for x in(-1,1): tube([V((0,0,s)),V((x*s*.3,0,s*1.5)),V((x*s*.55,0,s*1.2)),V((0,0,s))],s*.075,m2,e)
    finish(1.3,1.5,.4); shot('present','0')
    begin(); e=empty((0,0,.5)); mint((0,0,0),.4,e,n=5,rot=(.75,.2,0)); finish(.95,.95,.5); shot('mintball','0')
    begin(); e=empty((0,0,.5)); ball((0,0,0),.4,mat('fluff',(245,248,255),.9,bump=.7,bscale=8,emit=.12),e,lump=.12); finish(.95,.95,.5); shot('snowball','0')

JOBS={'naughty':lambda:do_walk('naughty',r_naughty),'imp':lambda:do_walk('imp',r_imp),'bandit':lambda:do_walk('bandit',r_bandit),'yeti':lambda:do_walk('yeti',r_yeti),'krampus':lambda:do_walk('krampus',r_krampus),'ghost':do_ghost,'truck':do_truck,'props':do_props}
for n in('elf','mortar','cocoa','reindeer'):
    for lv in range(4): JOBS[f'{n}{lv}']=lambda n=n,lv=lv:do_tower(n,lv)
import time
for j in (JOBS if WHICH=='all' else WHICH.split(',')):
    t=time.time(); JOBS[j](); print(j,round(time.time()-t),'s',flush=True)
