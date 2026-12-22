"""Renders the animation frames for the game (transparent PNGs in out/spr/<name>/), then pack3d.py makes the sheets.
  python3 sprites3d.py <samples> <name[,name...]|all> [test]
Baddies: s (toward viewer), e (right), n (away), 8 walk frames each (16 for the slow bosses); the game mirrors e for left.
Truck: 13 headings (0 = toward viewer, 6 = right, 12 = away), 2 wheel frames. Towers: see CREW.
[test] renders only a few poses of each."""
import sys, os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
from chars2 import *
import chars3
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

# ---------- towers ----------
# <level>_<heading>_<frame>: heading 0 toward viewer, 2 right, 4 away (the game mirrors for left); frames 0-2 idle, 4 attack, 5 recovering / mid-swing, 6 blink (front headings only)
CREW={ # name: (builder, scale, frame size w h centre)
 'elf':   (lambda lv,h,**k:chars3.elf3((0,0,0),1.12,0,lv,**k),2.1,2.3,.80),
 'robot': (lambda lv,h,act=0,sway=0,ammo=True,blink=False,spin=0:chars3.robot((0,0,0),1.02,0,lv,act,sway,blink),3.4,3.2,.80),
 'frost': (lambda lv,h,act=0,sway=0,ammo=True,blink=False,spin=0:chars3.kin('tall',(0,0,0),.95,0,lv,act,sway,ammo,blink),2.6,2.7,1.0),
 'archer':(lambda lv,h,act=0,sway=0,ammo=True,blink=False,spin=0:chars3.kin('pointy',(0,0,0),1.1,0,lv,act,sway,ammo,blink,look=(0,-.15,-.35,-.3,0)[h]),2.6,2.5,.85)}
def do_crew(n,lv):
    f,*fr=CREW[n]
    for k in ((0,4) if TEST else (0,1,2,4,5,6)):
        if n=='frost' and k==5: continue
        kw=dict(act={4:1,5:.5 if n=='robot' else .35}.get(k,0),sway=k/3*2*pi if k<3 else 0,ammo=k not in(4,5),blink=k==6,spin={4:.5,5:.25}.get(k,0))
        for h in ((0,2,3) if TEST else range(5)):
            if k==6 and h>2: continue
            if h==0 or n=='archer': begin(); e=f(lv,h,**kw); b=[o for o in e.children if o.type=='EMPTY'][0]; stick_textures(e); finish(*fr); face(e,0)
            b.rotation_euler.z=(-.35 if n=='archer' and h==0 else .22,.72,1.18,2.25,2.95)[h]; shot(   # turned a little toward the camera so faces stay visible
                n,f'{lv}_{h}_{k}')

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
    begin(); e=empty((0,0,.5)); ball((0,0,0),.4,mat('fluff',(245,248,255),.9,bump=.7,bscale=8,emit=.12),e,lump=.12); finish(.95,.95,.5); shot('snowball','0')

JOBS={'naughty':lambda:do_walk('naughty',r_naughty),'imp':lambda:do_walk('imp',r_imp),'bandit':lambda:do_walk('bandit',r_bandit),'yeti':lambda:do_walk('yeti',r_yeti),'krampus':lambda:do_walk('krampus',r_krampus),'ghost':do_ghost,'truck':do_truck,'props':do_props}
for n in CREW:
    for lv in range(4): JOBS[f'{n}{lv}']=lambda n=n,lv=lv:do_crew(n,lv)
import time
for j in (JOBS if WHICH=='all' else WHICH.split(',')):
    t=time.time(); JOBS[j](); print(j,round(time.time()-t),'s',flush=True)
