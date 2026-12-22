"""Three ranks for the bad crew, put on over the finished characters of chars3.py.
0 Plain (waves 1-5), 1 Armored (6-10): raided the workshop kitchen, pots and cookie sheets, 2 Golden (11-15): stolen gold and a crown.
rank(e, kind, r) dresses the character e (kind: naughty coal robin santa copter) and returns it."""
from chars3 import *
def _tree(o):
    yield o
    for c in o.children: yield from _tree(c)
def _swap(e,to,keep=False):
    for o in _tree(e):
        for sl in getattr(o,'material_slots',()):
            n=sl.material and sl.material.name.split('.')[0]
            if n in to and not(n=='gold' and (o.name.startswith('box') and o.parent and o.parent.parent and o.dimensions.x<.05 or o.name.startswith('donut'))) and not(n=='gold' and keep): sl.link='OBJECT'; sl.material=to[n]
def _steel(): return mat('stl_pot',(176,186,200),.30,metal=1,bump=.18,bscale=9,var=.12),mat('stl_dk',(58,62,72),.45,metal=.8),mat('potred',(196,34,36),.3,coat=.8)
def pot(H,rx,ry,h,z=.0,handle=1,tilt=.06):
    """a saucepan worn upside down"""
    S,D,R=_steel(); q=empty((0,0,z),H); q.rotation_euler=(tilt,-tilt,0); sy=ry/rx
    lathe([(rx*.90,.03),(rx*1.02,.0),(rx*1.07,.004),(rx*1.07,.022),(rx*1.0,.032),(rx*.985,h*.5),(rx*.96,h*.86),(rx*.89,h*.97),(rx*.78,h),(.001,h)],S,q,sy=sy)
    donut((0,0,h),rx*.62,.006,D,q,ry=rx*.62*sy)
    if handle:
        a=empty((handle*rx*.98,0,h*.62),q); a.rotation_euler=(0,-.12*handle,.35*handle); tube([V((0,0,0)),V((handle*.10,0,.01)),V((handle*.17,0,.02))],[.026,.022,.022],S,a); tube([V((handle*.15,0,.02)),V((handle*.24,0,.028)),V((handle*.36,0,.03))],[.030,.036,.030],R,a)
        for d in(-.03,.03): ball((-handle*.005,d-.02,.03),.013,D,a,seg=10)
    return q
def tray(B,at,w,h,rot,kind):
    S,D,R=_steel(); q=empty(at,B); q.rotation_euler=rot; box((0,0,0),(w,.016,h),S,q,bev=.006); c=[V((x*w/2,-.012,z*h/2)) for x,z in((-1,-1),(1,-1),(1,1),(-1,1))]
    for a,b in zip(c,c[1:]+c[:1]): tube([a,a.lerp(b,.5),b],.014,S,q)
    if kind=='cookie':       # one gingerbread man is still stuck to it
        g=mat('ginger',(170,96,44),.85,bump=.5,bscale=40,var=.12); ic=mat('icing',(250,248,244),.4,coat=.4); k=h*.92
        for p,r in(((0,.24),.155),((0,.02),.15),((0,-.12),.13),((-.20,.07),.08),((.20,.07),.08),((-.12,-.30),.09),((.12,-.30),.09),((-.10,.05),.10),((.10,.05),.10),((-.08,-.2),.10),((.08,-.2),.10)): ball((p[0]*k,-.020,p[1]*k),(r*k,.018,r*k),g,q,seg=20)
        for x,z,r in((-.055,.28,.022),(.055,.28,.022),(0,.04,.024),(0,-.06,.024)): ball((x*k,-.040,z*k),(r*k,.006,r*k),ic,q,seg=10)
        tube([V((x*k,-.040,z*k)) for x,z in((-.07,.20),(0,.17),(.07,.20))],.008*k/.25,ic,q)
        for x in(-1,1): tube([V((x*.235*k,-.036,z*k)) for z in(.13,.07,.02)],.006,ic,q)
    if kind=='oven':         # an oven door, fire behind the bars
        em=mat('emb',(255,70,0),.5,emit=1.2); box((0,-.012,-.02*h),(w*.78,.012,h*.62),em,q,bev=.004); [box((w*.78*(i/5-.5),-.022,-.02*h),(.014,.014,h*.66),D,q,bev=.003) for i in range(6)]; tube([V((-w*.3,-.018,h*.40)),V((-w*.28,-.05,h*.40)),V((w*.28,-.05,h*.40)),V((w*.3,-.018,h*.40))],.011,D,q)
    if kind=='muffin':       # muffin tin
        for x in(-1,1):
            for z in(-1,0,1): donut((x*w*.24,-.012,z*h*.31),w*.165,.012,S,q,rot=(pi/2,0,0),n=28); ball((x*w*.24,-.004,z*h*.31),(w*.155,.010,w*.155),D,q,seg=20)
    return q
def lid(par,at,r,rot):       # pot lid as a shoulder plate
    S,D,R=_steel(); q=empty(at,par); q.rotation_euler=rot; lathe([(r*.97,-.012),(r*1.04,-.006),(r*1.04,.010),(r*.96,.018),(r*.80,.05),(r*.45,.082),(.001,.092)],S,q,sy=1); cone((0,0,.10),.014,.014,.035,D,q); ball((0,0,.13),(.040,.040,.026),R,q); return q
def straps(B,x,y,z0,z1,back):
    L=mat('strap',(92,58,34),.7,bump=.3,bscale=40)
    for s_ in(-1,1): tube([V((s_*x,y,z0)),V((s_*x*.95,y*.55,z1)),V((s_*x*.9,0,z1+.012)),V((s_*x*.9,back,z1-.10))],.014,L,B)
def crown(H,rx,ry,z,h=.13,n=8,k=1.10):
    G=mat('crg',(255,212,80),.22,metal=.9); ru=mat('ruby',(214,10,40),.06,coat=1,emit=.12); em=mat('emer',(10,150,80),.06,coat=1,emit=.12); q=empty((0,0,z),H); q.rotation_euler=(.03,.05,0); a_,b_=rx*k,ry*k
    lathe([(a_*.97,0),(a_*1.03,.002),(a_*1.03,.05),(a_*.97,.052)],G,q,sy=b_/a_); [donut((0,0,zz),a_*1.03,.011,G,q,ry=b_*1.03) for zz in(.004,.050)]
    for i in range(n):
        t=-pi/2+i/n*2*pi; c,s_=cos(t),sin(t); hh=h*(1.25 if i==0 else 1); tube([V((a_*c,b_*s_,.03)),V((a_*c*1.03,b_*s_*1.03,.05+hh*.5)),V((a_*c*1.10,b_*s_*1.10,.05+hh))],[a_*.27,a_*.17,.010],G,q); ball((a_*c*1.10,b_*s_*1.10,.055+hh),.024,G,q,seg=14)
        t2=t; ball((a_*1.06*cos(t2),b_*1.06*sin(t2),.028),.022,ru if i%2==0 else em,q,seg=14)
def medal(B,at,r,rot=(0,0,0)):      # chocolate coin on a ribbon
    G=mat('crg',(255,212,80),.22,metal=.9); R=mat('ribb',(190,20,34),.6,sheen=.4); q=empty(at,B); q.rotation_euler=rot
    for s_ in(-1,1): tube([V((s_*r*1.7,.05,r*3.0)),V((s_*r*.9,.0,r*1.9)),V((0,0,r*.9))],[r*.20]*3,R,q)
    cone((0,-.01,0),r,r,.028,G,q,rot=(pi/2,0,0),seg=40); donut((0,-.024,0),r*.93,r*.10,G,q,rot=(pi/2,0,0),n=36); [cone((r*.26*sin(i*1.2566),-.026,r*.26*cos(i*1.2566)),r*.24,.001,r*.62,mat('crg2',(196,120,20),.3,metal=1),q,rot=(0,i*1.2566,0),seg=6) for i in range(5)]
def rank(e,kind,r):
    if not r: return e
    bpy.context.view_layer.update(); H,B=e['H'],e['B']; rx,ry=e['r']; ch=sorted([c for c in H.children],key=lambda o:o.name)
    if r==1:
        if kind=='copter':
            S,D,R=_steel(); box((0,0,.185),(.51,.42,.24),S,H,bev=.05); [donut((x*.27,0,.19),.055,.014,D,H,rot=(0,pi/2,0),n=24) for x in(-1,1)]; [ball((x,-.212,z),.014,D,H,seg=10) for x in(-.2,-.07,.07,.2) for z in(.095,.275)]
            [lid(B,(x*.245,-.01,.545),.125,(0,x*.95,0)) for x in(-1,1)]; tray(B,(0,-.215,.285),.36,.15,(-.05,0,0),'plain'); return e
        keep=0
        for c in list(H.children):      # off with the hat, keep the wool brim and hair
            if c.name.startswith('form') or (c.type=='MESH' and c.active_material and c.active_material.name.startswith('hair')): continue
            delete_tree(c)
        q=pot(H,rx*1.02,ry*1.05,{'naughty':.24,'coal':.17,'robin':.25,'santa':.27}[kind],.035,handle=1 if kind!='robin' else -1)
        if kind=='naughty': tray(B,(0,-.262,.435),.30,.25,(-.12,.07,0),'cookie'); straps(B,.12,-.235,.54,.625,.20)
        if kind=='coal':
            S,D,R=_steel(); cone((.02,0,.22),.075,.07,.14,D,q,seg=28); donut((.02,0,.285),.078,.012,S,q,n=28); fire((.02,.0,.265),.66,q,lean=1.2,sway=e['sw']); tray(B,(0,-.200,.375),.235,.20,(-.12,-.05,0),'oven'); straps(B,.09,-.18,.46,.545,.16)
        if kind=='robin': tray(B,(0,-.185,.475),.235,.25,(-.10,-.05,0),'muffin')
        if kind=='santa':
            [lid(B,(x*.43,-.06,1.70),.215,(.18,x*.80,0)) for x in(-1,1)]
        return e
    F_=mat('foil',(255,212,84),.36,metal=.82,bump=.22,bscale=13,var=.05); F2=mat('foil2',(232,164,44),.38,metal=.82,bump=.22,bscale=13); W=mat('ermine',(250,248,242),.95,bump=1,bscale=26,sheen=.6); V_=mat('velv',(170,14,34),.85,bump=.2,bscale=70,sheen=.25); RU=mat('ruby',(214,10,40),.06,coat=1,emit=.12)
    _swap(e,{'nb':F_,'nb2':F2,'nwool':W,'nund':V_,'cb':F_,'cb2':F2,'cwool':W,'cund':V_,'rb':F_,'rb2':F2,'rwool':W,'rsc':V_,'sred':F_,'sbelt':V_,'xg':F_,'xg2':F2,'xtin':mat('foil3',(255,206,96),.24,metal=1,bump=.12,bscale=12),'xr':V_,'xw':W if kind!='copter' else mat('xgw',(250,240,214),.35,coat=.6),'gold':RU} if kind!='santa' else {'sred':F_,'sbelt':V_,'nb':F2,'nboot':V_},keep=kind=='naughty')
    if kind=='santa': [setattr(sl,'link','OBJECT') or setattr(sl,'material',RU) for o in B.children for sl in getattr(o,'material_slots',()) if sl.material and sl.material.name.startswith('gold')]
    for c in H.children:
        for sl in getattr(c,'material_slots',()):
            if sl.material.name.startswith(('foil','rblk')) and kind!='copter': sl.link='OBJECT'; sl.material=V_      # velvet hat inside the crown
    crown(H,rx,ry,.045 if kind!='copter' else .06,h={'naughty':.12,'coal':.11,'robin':.11,'santa':.15,'copter':.15}[kind],k=1.10 if kind!='copter' else 1.02)
    if kind=='naughty': medal(B,(-.02,-.235,.445),.062,(-.1,.05,0))
    if kind=='coal': medal(B,(0,-.175,.375),.048,(-.1,0,0))
    if kind=='robin': medal(B,(.0,-.165,.50),.048,(-.05,0,0))
    return e
