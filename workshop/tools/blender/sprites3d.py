"""Renders the animation frames for the game (transparent PNGs in out/spr/<name>/), then pack3d.py makes the sheets.
  python3 sprites3d.py <samples> <name[,name...]|all> [test]
Baddies (naughty0..2 coal0..2 robin0..2 santa0..2 copter0..2, the digit is the rank; yeti, krampus): s (toward viewer), e (right), n (away),
8 walk frames each (16 for the slow bosses); the game mirrors e for left. Towers: see CREW.
[test] renders only a few poses of each."""
import sys, os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
from chars2 import *
import math, chars3, chars4, ranks3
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
BAD={ # name: (builder(walk phase), scale, frame size w h centre). Every rank gets its own folder, <name><rank>: 0 plain, 1 armored, 2 golden
 'naughty':(lambda s,t:chars3.rogue('naughty',(0,0,0),s,0,ph=t,sway=t),1.02,2.6,2.5,.8),
 'coal':   (lambda s,t:chars3.rogue('coal',(0,0,0),s,0,ph=t,sway=t),1.05,2.5,2.6,.85),
 'robin':  (lambda s,t:chars3.kin('tall',(0,0,0),s,0,sway=t,bad=True,ph=t),.92,2.7,2.8,1.05),
 'santa':  (lambda s,t:chars3.notsanta((0,0,0),s,0,ph=t,sway=t),.88,2.9,3.3,1.25),
 'copter': (lambda s,t:chars3.robot((0,0,0),s,0,sway=t,bad=True,spin=.4+t*3/8*2*pi/3/(2*pi/8)),.95,2.8,2.9,.9)}
BAD['cash']=(lambda s,t,rk:chars4.rank4(chars4.bulbhead((0,0,0),s,0,True,sway=t,ph=t),'cash',rk),.94,2.7,3.0,1.05)
BAD['shel']=(lambda s,t,rk,sh=True:chars4.rank4(chars4.barrel((0,0,0),s,0,True,sway=t,ph=t,shield=sh,door=rk==1),'shel',rk),1.04,3.0,2.7,.85)
def do_new(name,rk):      # cash, shel; shel also gets a second set without his cookie sheet: sb0.. eb0.. nb0..
    f,sc,*fr=BAD[name]
    for sh in ((True,False) if name=='shel' else (True,)):
        for i in ((0,2) if TEST else range(8)):
            t=i/8*2*pi; begin(); e=f(sc,t,rk,sh) if name=='shel' else f(sc,t,rk); stick_textures(e); finish(*fr)
            for d,r in DIRS: face(e,.80 if d=='e' else r); shot(f'{name}{rk}',f'{d}{"" if sh else "b"}{i}')
def do_gman():      # the little men who block the road: a0-a3 bouncing on the spot, p0-p1 shoving, b0-b1 bitten
    for k in('a0','a1','a2','a3','p0','p1','b0','b1'):
        i=int(k[1]); begin(); e=empty((0,0,0)); t=i/4*2*pi; z=.16+(.045*abs(sin(t)) if k[0]=='a' else .02); o=empty((0,-.0,z*2.0),e,2.0); c_=chars3.pal(); chars4.gman(o,(0,0,0),1,(0,(.16*sin(t) if k[0]=='a' else (.22 if i else -.15)),0) if k[0]!='p' else ((.35 if i else -.12),.0,.10))
        if k[0]=='b': ball((.105 if i==0 else -.05,-.0,.06),(.050,.06,.05),mat('ging',(168,96,44)),o) if 0 else None
        stick_textures(e); finish(1.7,1.6,.42); face(e,0); shot('gman',k)
def do_bad(name,rk):
    f,sc,*fr=BAD[name]
    for i in ((0,2) if TEST else range(8)):
        t=i/8*2*pi; begin(); e=ranks3.rank(f(sc,t),name,rk)
        if name=='copter': b=[o for o in e.children if o.type=='EMPTY'][0]; b.rotation_euler=(.12+.04*sin(t),.05*cos(t),0)
        stick_textures(e); finish(*fr)
        for d,r in DIRS: face(e,(.62 if name=='santa' else .85) if d=='e' else r); shot(f'{name}{rk}',f'{d}{i}')
def do_boss(name):
    f,sc,*fr={'yeti':(chars3.yeti3,.98,3.0,3.5,1.35),'krampus':(chars3.krampus3,1.06,3.2,3.2,1.2)}[name]
    for i in ((0,4) if TEST else range(16)):
        t=i/16*2*pi; begin(); e=f((0,0,0),sc,0,ph=t,sway=t); stick_textures(e); finish(*fr)
        for d,r in DIRS: face(e,.8 if d=='e' else r); shot(name,f'{d}{i}')

# ---------- towers ----------
# <level>_<heading>_<frame>: heading 0 toward viewer, 2 right, 4 away (the game mirrors for left); frames 0-2 idle, 4 attack, 5 recovering / mid-swing, 6 blink (front headings only)
CREW={ # name: (builder, scale, frame size w h centre)
 'elf':   (lambda lv,h,**k:chars3.elf3((0,0,0),1.12,0,lv,**k),2.1,2.3,.80),
 'robot': (lambda lv,h,act=0,sway=0,ammo=True,blink=False,spin=0:chars3.robot((0,0,0),1.02,0,lv,act,sway,blink),3.4,3.2,.80),
 'frost': (lambda lv,h,act=0,sway=0,ammo=True,blink=False,spin=0:chars3.kin('tall',(0,0,0),.95,0,lv,act,sway,ammo,blink),2.6,2.7,1.0),
 'watt':  (lambda lv,h,act=0,sway=0,ammo=True,blink=False,spin=0:chars4.bulbhead((0,0,0),.95,0,False,sway,act,lv,blink,ammo),3.0,3.2,1.1),
 'fred':  (lambda lv,h,act=0,sway=0,ammo=True,blink=False,spin=0:chars4.barrel((0,0,0),1.06,0,False,sway,act,lv,blink,ammo),3.1,2.7,.85),
 'archer':(lambda lv,h,act=0,sway=0,ammo=True,blink=False,spin=0:chars3.kin('pointy',(0,0,0),1.1,0,lv,act,sway,ammo,blink,look=(0,-.15,-.35,-.3,0)[h]),2.6,2.5,.85)}
def do_crew(n,lv):
    f,*fr=CREW[n]
    # a0-a3: the idle sway from one end to the other (the game goes back and forth, blending between them); p1-p4: 25-100% of the attack pose; b: blink
    for k in (('a0','a3','p2','p4') if TEST else ('a0','a1','a2','a3','p1','p2','p3','p4','b')):
        i_=int(k[1:] or 0); A=i_/4 if k[0]=='p' else 0; kw=dict(act=A,sway=math.asin(i_/1.5-1) if k[0]=='a' else 0,ammo=k[0]!='p',blink=k=='b',spin=A/2)
        for h in ((0,2,3) if TEST else range(5)):
            if k=='b' and h>2: continue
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
    begin(); e=empty((0,0,.35)); ranks3.pot(e,.30,.30,.30); finish(1.7,1.4,.5); shot('pot','0')      # knocked off at half health

JOBS={'yeti':lambda:do_boss('yeti'),'krampus':lambda:do_boss('krampus'),'props':do_props,'gman':do_gman}
for n in BAD:
    for rk in range(3): JOBS[f'{n}{rk}']=lambda n=n,rk=rk:(do_new if n in('cash','shel') else do_bad)(n,rk)
for n in CREW:
    for lv in range(4): JOBS[f'{n}{lv}']=lambda n=n,lv=lv:do_crew(n,lv)
import time
for j in (JOBS if WHICH=='all' else WHICH.split(',')):
    t=time.time(); JOBS[j](); print(j,round(time.time()-t),'s',flush=True)
