"""Fast version of the intro film: each background once, each character pose once (transparent, with its shadow), then film_cut.py moves the layers.
  python3 film_layers.py <shot> <samples>   -> out/film/L/<shot>/bg.png, <name>_<pose>.png, pos.json (1600x900)"""
import sys,os,json,math; os.chdir(os.path.dirname(os.path.abspath(__file__)))
s_=open('film3d.py').read(); W_,H_=(1600,900) if len(sys.argv)<4 else (1280,720)
s_=s_.replace("'6':(9,((7.5,10.6,.75),(7.5,5.2,1.05),30))","'6':(9,((7.5,10.9,.75),(7.5,5.2,1.08),26))").replace("'7':(1,","'8':(1,((10.6,9.9,1.7),(11.2,5.0,.98),32)),'7':(1,")
A_="""
ACTS=[]; POS={}
def act(name,fn,**poses): ACTS.append((name,fn,poses))
SW=dict(a=dict(sway=0),b=dict(sway=1.5708),c=dict(sway=-1.5708))
AC={f'p{i}':dict(act=i/4) for i in range(5)}
def strike(i):
    q=1.10*.66/5; z_=1.10/2-1.10*.30-q*i; e=empty(G(12.0,6.62,1.10)); e.rotation_euler=(-.12,0,0); L=.74; tube([V((-.37+L*t/8,-.035,z_+.010*math.sin(t*2.1+i))) for t in range(9)],q*.07,mat('inkr',(190,16,24),.4,coat=.6),e); WHO.append(e)
    M=e.matrix_basis; POS[f's{i}']=[M@V((x,-.035,z_)) for x in(-.37,.37)]; return e
def nice(p=(0,0,0),s=1,r=0,**k):
    e=elf3(p,s,r,0,ammo=False,**k); [bpy.data.objects.remove(o) for o in list(e.children) if o.type=='MESH']
    sw={'fgreen':mat('nfg',(112,72,176),.9,bump=.2,bscale=85,sheen=.7),'fgreen2':mat('nfg2',(74,46,124),.9,bump=.2,bscale=85,sheen=.7),'hair3':mat('nhr',(40,30,34),.5,bump=.3,bscale=26),'knit3':mat('nkn',(236,186,70),.9,bump=.6,bscale=60,sheen=.6)}
    for o in tree_of(e):
        for sl in getattr(o,'material_slots',[]):
            for k_,m in sw.items():
                if sl.material==lib._m.get(k_): sl.material=m
    return e
rog=lambda kind:(lambda p=(0,0,0),s=1,r=0,ph=None,sway=0:rogue(kind,p,s,r,ph=ph,sway=sway))
def play():
    global fl
    names=['Bowregard','Mouthy','Brrrnard','Badmouthy','Burnie']; wk={f'w{i}':dict(ph=i*pi/4) for i in range(8)}; w4={f'w{i}':dict(ph=i*pi/2) for i in range(4)}
    if SHOT=='1': night_(); clear(9,12.4,5.5,9.5); stand(12.55,6.6); aim(glow_(11.2,8.0,2.0,60),G(12.2,6,.9)); act('list',lambda:scroll(12.55,6.72,.78,.62,.80,names),a={}); act('kra',lambda **k:put(kra,11.35,6.0,(15,8.0),**k),**wk); act('krb',lambda **k:put(kra,11.35,6.0,(11.6,9.2),**k),a={}); act('krc',lambda **k:put(kra,11.35,6.0,(13.2,8.6),**k),a={})
    if SHOT=='2':
        clear(9,12.6,5.2,9.5); stand(12.0,6.45); scroll(12.0,6.62,1.10,1.0,1.10,['Robin','Burnie','Badmouthy','Mouthy','Bowregard']); POS['q']=[G(12.0,6.62,1.10)+V((.20,-.06,-.02))]
        def qu(): n0=set(bpy.data.objects); quill(POS['q'][0]); WHO.append([o for o in bpy.data.objects if o not in n0 and o.parent is None][0]); return WHO[-1]
        act('quill',qu,a={}); [act(f's{i}',lambda i=i:strike(i),a={}) for i in range(3)]
    if SHOT=='3':
        present(13.4,6.9,.5,1); present(13.9,6.2,.4,2); act('nice',lambda **k:put(nice,12.2,6.6,(13.0,8.2),**k),**{f'p{i}':dict(act=i/3,sway=i) for i in range(4)},f=dict(sway=1,mouth='o'))
        act('ng',lambda **k:put(rog('naughty'),12.2,6.6,(11.2,9.6),**k),a={},**w4); act('mou',lambda **k:put(mouthy,10.75,6.2,(12.2,7.1),ammo=False,**k),**SW,o=dict(mouth='o'),q=dict(mouth='o',sway=pi/2))
        def pf(): e=empty(G(11.4,6.9,.6)); [ball((.13*math.cos(i*2.4)*(i%3)/2,.05*math.sin(i),.13*math.sin(i*2.4)*(i%3)/2),(.11+.03*(i%2),)*3,mat('puf',(150,84,220),.9,emit=.35),e) for i in range(7)]; WHO.append(e); return e
        act('puf',pf,a={})
    if SHOT=='4':
        stand(12.3,6.0); [box(G(12.3,6.25,.05)+V((dx,-.1,0)),(.14,.10,.01),mat('pap',(246,232,198),.8),rot=(0,0,dx*7)) for dx in(-.3,.05,.35)]
        act('mou',lambda **k:put(mouthy,11.3,6.9,(12.6,6.9),ammo=False,**k),**SW); act('mof',lambda **k:put(mouthy,11.3,6.9,(11.9,9.6),ammo=False,**k),**SW,o=dict(mouth='o'),q=dict(mouth='o',sway=pi/2),r=dict(mouth='o',sway=-pi/2),x=dict(mouth='o',blink=True))
    if SHOT=='5a': act('r5',lambda **k:put(r5,12.3,6.5,(14,8.5),lv=3,**k),**AC); act('mou',lambda **k:put(mouthy,10.8,7.1,(13.5,8.3),lv=1,**k),**AC)
    if SHOT=='5b': act('bow',lambda **k:put(bow,12.9,6.7,(14.8,8.4),lv=2,**k),**AC); act('brr',lambda **k:put(brr,11.2,6.7,(13.8,8),lv=3,**k),**AC)
    if SHOT=='5c':
        act('fre',lambda **k:put(fre,8.8,6.8,(10.5,8.6),lv=3,**k),**AC); act('wat',lambda **k:put(wat,7.2,7.0,(9.4,8.4),lv=2,**k),**AC)
        def gm(): e=empty(G(8.0,7.2,0)); chars4.gman(e,(0,0,.9),2.0); WHO.append(e); return e
        act('gm',gm,a={})
    if SHOT=='6':
        T6=(7.5,10.9); act('kra',lambda **k:put(kra,7.5,4.2,T6,s=1.45,**k),**w4)
        act('yet',lambda **k:put(yet,10.75,4.9,T6,**k),**w4); act('san',lambda **k:put(san,5.35,5.1,T6,**k),**w4)
        act('cop',lambda **k:put(lambda p,s,r,spin=0:robot(p,s,r,bad=True,spin=spin),3.95,5.0,T6,z=.7,**k),**{f'w{i}':dict(spin=i*.8) for i in range(4)})
        act('rob',lambda **k:put(rob,9.35,5.5,T6,**k),**w4); act('cas',lambda **k:put(cas,4.85,6.4,T6,**k),**w4); act('she',lambda **k:put(she,10.15,6.4,T6,**k),**w4)
        act('ng',lambda **k:put(rog('naughty'),6.5,6.2,T6,**k),**w4); act('bur',lambda **k:put(rog('coal'),8.5,6.3,T6,**k),**w4)
        for o in bpy.data.objects:
            if o.type=='LIGHT': o.data.energy*=.45
        q=light('AREA',G(7.5,1.5,3.2),900,(1,.35,.25),4); aim(q,G(7.5,5.5,.8))
    if SHOT=='7':
        act('mou',lambda **k:put(mouthy,11.2,6.3,(10.7,8.7),**k),**AC,**SW)
        def bl(): p=G(10.7,8.7,.80).lerp(G(11.2,6.3,.70),.40); o=ball(p,(.17,)*3,mat('sb',(246,250,255),.8,bump=.9,bscale=9),lump=.03); WHO.append(o); return o
        act('ball',bl,a={})
    if SHOT=='8':
        for n_,f,x,y,k in(('brr',brr,13.0,5.75,{}),('bow',bow,11.4,5.5,dict(look=.3)),('wat',wat,9.75,5.7,{}),('r5',r5,12.05,6.4,dict(lv=3)),('mou',mouthy,10.75,6.7,{}),('fre',fre,9.55,6.9,{})): act(n_,(lambda f=f,x=x,y=y,k0=k:(lambda **k:put(f,x,y,(10.6,9.9),**k0,**k)))(),**SW)
    for n_,fn,ps in ACTS: fn(**next(iter(ps.values())))
"""
i=s_.index('def play():'); j=s_.index("src=open('stories3d.py')"); s_=s_[:i]+A_+s_[j:]
B_='''
import time,contextlib; from bpy_extras.object_utils import world_to_camera_view as wcv
out=f'out/film/L/{SHOT}'; os.makedirs(out,exist_ok=True); sc=bpy.context.scene; cam=sc.camera; t0=time.time()
def drop(e):
    for q in tree_of(e)[::-1]: bpy.data.objects.remove(q)
for e in [w for w in WHO]:
    if SHOT=='2' and e is WHO[0]: continue
    drop(e)
WHO.clear(); sc.render.use_persistent_data=True
px=lambda p:[wcv(sc,cam,p).x*W_,(1-wcv(sc,cam,p).y)*H_]; bpy.context.view_layer.update()
os.environ.get('ONLY') or render(out+'/bg.png',W_,H_,SMP+8); print('bg',round(time.time()-t0),flush=True)
if os.environ.get('BG'): sys.exit()
if os.environ.get('ONLY'): OLD=json.load(open(out+'/pos.json'))
def big(o): return o.type=='MESH' and max(o.dimensions.x,o.dimensions.y)>14 and o.dimensions.z<4
g_=[o for o in bpy.data.objects if big(o)]; print('ground',[(o.name,len(o.data.polygons)) for o in g_])
GN=[o.name for o in g_]
for o in list(bpy.data.objects):
    if o.type not in('LIGHT','CAMERA') and o.name not in GN: bpy.data.objects.remove(o)
T_=[]
for o in g_: o.is_holdout=True
if SHOT=='2': [setattr(o,'hide_render',True) for o in g_]
for name,fn,ps in ACTS:
    if os.environ.get('ONLY') and name!=os.environ['ONLY']: POS[name]=[]; continue
    for pn,k in ps.items():
        e=fn(**k); bpy.context.view_layer.update(); P=[]
        for o in tree_of(e):
            if o.type in('MESH','CURVE','FONT'): P+=[wcv(sc,cam,o.matrix_world@V(c)) for c in o.bound_box]
        xs=[p.x for p in P]; ys=[p.y for p in P]; w,h=max(xs)-min(xs),max(ys)-min(ys); r=sc.render; r.use_border=True; r.use_crop_to_border=False
        r.border_min_x=max(0,min(xs)-.05); r.border_max_x=min(1,max(xs)+.05); r.border_min_y=max(0,min(ys)-.01); r.border_max_y=min(1,max(ys)+.01)
        POS[name]=[e.matrix_world.translation.copy()] if name not in POS else POS[name]
        t1=time.time(); render(f'{out}/{name}_{pn}.png',W_,H_,SMP,True); T_.append(round(time.time()-t1,1)); drop(e); WHO.clear()
    bpy.data.orphans_purge(do_recursive=True) if False else None; print(name,round(time.time()-t0),T_,flush=True); T_.clear()
json.dump({**(OLD if os.environ.get('ONLY') else {}),**{k:[px(p) for p in v] for k,v in POS.items() if v}},open(out+'/pos.json','w'))
'''
s_=s_.replace("round(720*SC),SMP)\\n\"","round(720*SC),SMP)\\n\"",1)
i=s_.index("i=src.index('render(f"); j=s_.index("\n",i); s_=s_[:i]+"i=src.index('render(f\\'out/story/{\"s\"'); src=src[:i]+B_"+s_[j:]
s_=s_.replace("exec(compile(src","src=src.replace('if n not in(6,7,8): snowfall','if 0: snowfall')\nexec(compile(src")      # moving snow is added in film_cut.py
exec(compile(s_,'film3d.py','exec'))
