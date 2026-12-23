"""Story levels 3-10 as 3D scenes (levels 1 and 2 are scene.py).
  python3 maps3d.py <level> <width px> <samples> <out.png>    background only
  python3 maps3d.py <level> 1688 1 x masks                    one white silhouette per thing characters can walk behind -> out/masks<level>
Every run writes out/map<level>.json: road waypoints, road width, tiles that are taken. The game reads the same file (through pack3d.py), so the
road you see is the road they walk. Waypoints are tile coordinates; wide 1 / 1.5 / 2 = road width in tiles (2 uses half-tile waypoints)."""
import sys, json, os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
import chars2; from chars3 import *; import chars3
chars2.base=lambda *a,**k:None                       # characters used as decoration need no stand
TALL='tall' in sys.argv      # taller picture for tablets and computers; the middle 390 of 642 is exactly the phone's view
LEVELS={
 3:dict(wide=1.5,paths=[[(-1.6,1),(6,1),(6,4),(9,4),(9,1),(12,1),(12,5),(13.6,5)],[(-1.6,6),(6,6),(6,4),(9,4),(9,1),(12,1),(12,5),(13.6,5)]]),
 4:dict(wide=2,paths=[[(-2.4,1.5),(2.5,1.5),(2.5,5.5),(7.5,5.5),(7.5,2.5),(12.9,2.5)]]),
 5:dict(wide=1.5,paths=[[(-1.6,1),(3,1),(3,6),(7,6),(7,1),(11,1),(11,6),(13.5,6)]],rail=4),
 6:dict(wide=1.5,paths=[[(-1.6,5),(3,5),(3,2),(13,2),(13,6),(8.3,6)]],tunnel=(6.1,9.9,2)),
 7:dict(wide=2,paths=[[(-2.4,5.5),(4.5,5.5),(4.5,1.5),(9.5,1.5),(9.5,5.5),(12.9,5.5)]]),
 8:dict(wide=1.5,paths=[[(-1.6,1),(4,1),(4,4),(9,4),(9,6),(12,6),(12,2),(13.5,2)],[(-1.6,6),(4,6),(4,4),(9,4),(9,6),(12,6),(12,2),(13.5,2)],[(9,-1.6),(9,4),(9,6),(12,6),(12,2),(13.5,2)]]),
 9:dict(wide=1.5,paths=[[(-1.6,1),(5,1),(5,3),(2,3),(2,6),(6.3,6)],[(16.6,1),(10,1),(10,3),(13,3),(13,6),(8.7,6)]]),
 10:dict(wide=2,paths=[[(1.5,1.0),(1.5,5.5),(5.5,5.5),(5.5,1.5),(9.5,1.5),(9.5,5.5),(12.9,5.5)]]),
}
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
def build(n):
    """builds the scene of level n (no camera), returns the ground height function"""
    global LV,WX,PONDS,BLK,INDOOR,H,dpath,SNOW
    LV=LEVELS[n]; WX=(LV['wide']-1)/2; PONDS=[]; BLK=set(); INDOOR=n in(7,8); random.seed(7*n)
    def dpath(gx,gy):
        d=99
        for P in LV['paths']:
            for (a,b),(c,e) in zip(P,P[1:]):
                x=min(max(gx,min(a,c)),max(a,c)); y=min(max(gy,min(b,e)),max(b,e)); d=min(d,math.hypot(gx-x,gy-y))
        return max(0,d-WX)
    bank=.13 if n not in(4,6,10) else .05
    def H(gx,gy):
        if INDOOR: return 0
        d=dpath(gx,gy)+.05*noise.noise(V((gx*2.3,gy*2.3,0)))
        z=.10*noise.noise(V((gx*.55,gy*.55,3+n)))+.035*noise.noise(V((gx*2.2,gy*2.2,5)))+.05
        if n==9: z+=.10*max(0,noise.noise(V((gx*.9,gy*1.5,2))))*sm(.6,1.2,d)
        z+=bank*math.exp(-((d-.55)/.13)**2); k=1-sm(.36,.52,d); z=z*(1-k)-(.10 if n not in(4,6) else .05)*k
        if LV.get('rail') is not None: k=1-sm(.42,.70,abs(gy-LV['rail'])); z=z*(1-k)-.10*k
        return z
    THEME[n](n)
    # tiles under the road and the rails are the game's business (it works them out from the waypoints); decoration is listed here
    json.dump(dict(paths=LV['paths'],wide=LV['wide'],blocked=sorted(map(list,BLK)),**{k:LV[k] for k in('rail','tunnel','belts') if k in LV}),open(f'out/map{n}.json','w'))
    return H
def root(gx,gy,s=1,rot=0,blk=(.5,.5,.5),z=None,by=None,flat=False,name=None):
    """an empty on the ground; blk=(half width, up, down) in tiles nobody can build on"""
    e=empty(G(gx,gy,H(gx,gy)-.02 if z is None else z),None,s,rot); e['by']=float(gy if by is None else by); e['prop']=0 if flat else 1
    if blk:
        for x in range(16):
            for y in range(8):
                if abs(x-gx)<blk[0] and gy-blk[1]<y<gy+blk[2]: BLK.add((x,y))
    return e
# ---------- ground and roads ----------
def ground(m,nx=440,ny=230):
    a,b=(round(ny*2/12.2),round(ny*2.6/12.2)) if TALL else (0,0)      # tablets and computers see farther up and down
    def f(bm):
        vs=[[bm.verts.new(G(-2+20*i/nx,-2.4+12.2*j/ny,H(-2+20*i/nx,-2.4+12.2*j/ny))) for i in range(nx+1)] for j in range(-a,ny+b+1)]
        for j in range(ny+a+b):
            for i in range(nx): bm.faces.new((vs[j+1][i],vs[j+1][i+1],vs[j][i+1],vs[j][i]))
    return link(mkbm(f),'ground',m)
def bed(m,z=-.115):
    for P in LV['paths']:
        for (a,b),(c,e) in zip(P,P[1:]): box(G((a+c)/2,(b+e)/2,z),(abs(c-a)+.92+2*WX,(abs(e-b)+.92+2*WX)*K,.06),m,bev=0)
def cobbles(cols,w=(.12,.22),h=.142,rough=.6,coat=0,snow=-.12,z=-.075,bump=.7,th=.11,skip=None):
    cs=[mat('cb%d'%i,c,rough,bump=bump,bscale=11,var=.18,snow=snow,coat=coat) for i,c in enumerate(cols)]; ms=[]
    for i in range(18):
        def g(bm,i=i):
            bmesh.ops.create_cube(bm,size=1); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=3,use_grid_fill=True)
            for v in bm.verts: s=v.co.normalized()*.62; v.co=v.co.lerp(s,.45); v.co*=1+.12*noise.noise(v.co*2+V((i*5,0,0)))
        me=mkbm(g); me.materials.append(cs[i%len(cs)]); [setattr(p,'use_smooth',True) for p in me.polygons]; ms.append(me)
    gy=-1.8
    while gy<8.4:
        gx=-2+random.random()*.1
        while gx<17.6:
            q=random.uniform(*w); cx=gx+q/2; cy=gy+random.uniform(-.012,.012)
            if dpath(cx,cy)<.43 and not(skip and skip(cx,cy)):
                o=bpy.data.objects.new('cobble',random.choice(ms)); bpy.context.scene.collection.objects.link(o); o.location=G(cx,cy,z+random.uniform(-.012,.012)); o.scale=(q*.95,h*.95*K*.95,th); o.rotation_euler=(random.uniform(-.06,.06),random.uniform(-.06,.06),random.uniform(-.08,.08))
            gx+=q+.012
        gy+=h
def roadmesh(bands,st=.04):
    """a flat road surface in bands: (from distance, to distance, height, material)"""
    for d0,d1,z,m in bands:
        def f(bm):
            V_={}
            def v(i,j):
                if (i,j) not in V_: V_[i,j]=bm.verts.new(G(i*st,j*st,z))
                return V_[i,j]
            for i in range(int(-2.4/st),int(17.6/st)):
                for j in range(int(-2.4/st),int(9.4/st)):
                    if d0<=dpath((i+.5)*st,(j+.5)*st)<d1: bm.faces.new((v(i,j+1),v(i+1,j+1),v(i+1,j),v(i,j)))
            for (i,j),w in V_.items():      # pull the stair-stepped rim onto the true curve
                if not w.is_boundary: continue
                x,y=i*st,j*st
                for _ in range(3):
                    d=dpath(x,y); t=d0 if d0>0 and abs(d-d0)<abs(d-d1) else d1; e_=st*.25; gx,gy=(dpath(x+e_,y)-dpath(x-e_,y))/(2*e_),(dpath(x,y+e_)-dpath(x,y-e_))/(2*e_); n=gx*gx+gy*gy
                    if n>.2 and abs(t-d)<st*1.6: x+=gx/n*(t-d); y+=gy/n*(t-d)
                w.co=G(x,y,z)
            r=bmesh.ops.extrude_face_region(bm,geom=bm.faces[:]); [setattr(q.co,'z',q.co.z-.05) for q in r['geom'] if isinstance(q,bmesh.types.BMVert)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        link(mkbm(f),'road',m,smooth=False)
def tiles(name,c1,c2,mortar,scale=1,bw=.5,rh=.25,off=.5,ms=.02,rough=.6,rotz=0,coat=0,bump=.3,axis='z'):
    """brick / plank / floor-tile material in world space"""
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=next(q for q in N if q.type=='BSDF_PRINCIPLED'); t=N.new('ShaderNodeTexBrick'); g=N.new('ShaderNodeNewGeometry' if axis=='z' else 'ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,rotz) if axis=='z' else (pi/2,0,0)
    L.new(g.outputs['Position' if axis=='z' else 'Object'],mp.inputs[0]); L.new(mp.outputs[0],t.inputs['Vector']); co=lambda c:tuple((v/255)**2.2 for v in c)+(1,)
    t.inputs['Color1'].default_value=co(c1); t.inputs['Color2'].default_value=co(c2); t.inputs['Mortar'].default_value=co(mortar); t.inputs['Scale'].default_value=scale; t.inputs['Mortar Size'].default_value=ms; t.inputs['Brick Width'].default_value=bw; t.inputs['Row Height'].default_value=rh; t.offset=off
    L.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; b.inputs['Coat Weight'].default_value=coat; u=N.new('ShaderNodeBump'); u.invert=True; u.inputs['Strength'].default_value=bump; u.inputs['Distance'].default_value=.02; L.new(t.outputs[1],u.inputs['Height']); L.new(u.outputs[0],b.inputs['Normal']); return m
def text(s,p,size,m,par,rot=(pi/2,0,0),ext=.012):
    c=bpy.data.curves.new('txt','FONT'); c.body=s; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=ext; c.bevel_depth=.004; c.offset=.006; o=bpy.data.objects.new('txt',c); bpy.context.scene.collection.objects.link(o); c.materials.append(m); o.parent=par; o.location=p; o.rotation_euler=rot; return o
# ---------- shared props ----------
LC=[(255,60,50),(255,196,60),(70,220,110),(80,150,255)]
def bulbs(): return [mat('bulb%d'%i,c,.4,emit=5) for i,c in enumerate(LC)]
_tm={}
def tree(gx,gy,s=1,lights=False,snow=.42,dead=False,blk=(.72,1.0,.42)):
    key=(snow,)
    if key not in _tm:
        st=random.getstate(); _tm[key]=[]
        for sd in range(4):
            random.seed(sd+3)
            def f(bm):
                T=11
                for t in range(T):
                    u=t/(T-1); z=.28+1.42*u; r=.62*(1-u)**.85+.05; n=int(7+13*(1-u))
                    for k in range(n):
                        a=(k+random.random()*.6+t*.5)/n*6.283; L=r*random.uniform(.85,1.12); dr=.30*L+.05; pr=None
                        for q_ in range(5):
                            q=q_/4; wd=(.115*(1-u*.55))*sin(pi*min(1,.2+q*.8))**.8*(1 if q_<4 else 0)+.004; rr=L*q; zz=z+.05-dr*q*q+.03*q; ca,sa=cos(a),sin(a); c0=V((ca*rr,sa*rr,zz)); si=V((-sa,ca,0))*wd
                            rg=[bm.verts.new(c0+si-V((0,0,wd*.55))),bm.verts.new(c0+V((0,0,.028))),bm.verts.new(c0-si-V((0,0,wd*.55)))]
                            if pr: bm.faces.new((pr[0],rg[0],rg[1],pr[1])); bm.faces.new((pr[1],rg[1],rg[2],pr[2]))
                            pr=rg
                bmesh.ops.recalc_face_normals(bm,faces=bm.faces); [q.normal_flip() for q in bm.faces if q.normal.z<0]
            me=mkbm(f); me.materials.append(mat('nd%d%s'%(sd%3,snow),[(26,84,58),(32,98,62),(22,72,56)][sd%3],.8,snow=snow,bump=.4,bscale=40)); _tm[key].append(me)
        random.setstate(st)
    e=root(gx,gy,s*random.uniform(.93,1.07),random.random()*6,blk=blk and (blk[0]*s,blk[1]*s,blk[2])); o=bpy.data.objects.new('tr',random.choice(_tm[key])); bpy.context.scene.collection.objects.link(o); o.parent=e; cone((0,0,.15),.085,.07,.4,mat('bark',(84,56,40),.9),e)
    if lights:
        B=bulbs(); n=int(46*s)
        for i in range(n): u=i/n; a=u*6.283*5; r=(.62*(1-u)**.85+.05)*.93; ball((r*cos(a),r*sin(a),.32+1.38*u-.2*r),.028/s**.5,B[i%4],e,seg=8)
        st=mat('star',(255,214,90),.3,emit=6); [cone((.06*sin(k*1.2566),0,1.82+.06*cos(k*1.2566)),.035,.002,.13,st,e,rot=(0,k*1.2566,0),seg=6) for k in range(5)]
    return e
def cane(gx,gy,s=.92,fl=1,lamp=True,th=.052,blk=(.5,.5,.5),c1=(214,24,34),c2=(248,244,240)):
    e=root(gx,gy,s,blk=blk); a_=mat('cr%d%d'%c1[:2],c1,.25,coat=1); b_=mat('cw%d%d'%c2[:2],c2,.25,coat=1); L=[V((0,0,.95*i/14)) for i in range(14)]+[V((fl*.17-fl*.17*cos(a),0,.95+.17*sin(a))) for a in [i*pi/9 for i in range(10)]]
    for i in range(len(L)-1): tube([L[i],L[i+1]],th,a_ if i%2 else b_,e)
    if lamp:
        ir=mat('iron2',(36,38,48),.5,metal=.6); t=V((fl*.34,0,.78)); cone(t+V((0,0,.1)),.1,.03,.08,ir,e,seg=8); ball(t,(.07,.07,.09),mat('lampg',(255,186,90),.4,emit=9),e); cone(t-V((0,0,.1)),.06,.07,.03,ir,e,seg=8); light('POINT',G(gx+fl*.34*s,gy,.7*s)+V((0,-.12,0)),16,(1,.62,.28),.08)
    return e
def lantern(gx,gy,s=1,post=(84,58,40),e_=22,col=(1,.60,.24)):
    e=root(gx,gy,s); w=mat('post',post,.8,bump=.5,bscale=14); ir=mat('iron2',(36,38,48),.5,metal=.6); box((0,0,.5),(.09,.09,1.0),w,e,bev=.015); box((.13,0,.96),(.36,.07,.07),w,e,bev=.012); cone((.24,0,.82),.085,.03,.07,ir,e,seg=8); ball((.24,0,.73),(.06,.06,.08),mat('lampg',(255,186,90),.4,emit=9),e); cone((.24,0,.65),.06,.065,.03,ir,e,seg=8); light('POINT',G(gx+.24*s,gy,.72*s)+V((0,-.14,0)),e_,col,.08); return e
def present(gx,gy,s,i,blk=(.5,.5,.5),par=None,at=(0,0,0),rot=None):
    a,b=[((198,34,44),(250,214,90)),((40,120,200),(245,245,250)),((36,140,72),(214,36,44)),((140,70,180),(250,214,90))][i%4]; ro=random.uniform(-.4,.4) if rot is None else rot
    e=empty(at,par,1,ro) if par else root(gx,gy,1,ro,blk=blk); m1=mat('p%d'%(i%4),a,.4,coat=.5); m2=mat('q%d'%(i%4),b,.3,coat=.5)
    box((0,0,s/2),(s,s,s),m1,e,bev=.015); box((0,0,s/2),(s*1.02,s*.2,s*1.03),m2,e,bev=.004); box((0,0,s/2),(s*.2,s*1.02,s*1.03),m2,e,bev=.004)
    for x in(-1,1): tube([V((0,0,s)),V((x*s*.3,0,s*1.5)),V((x*s*.55,0,s*1.2)),V((0,0,s))],s*.075,m2,e)
def rock(gx,gy,s,m=None,blk=(.5,.5,.5),snow=.5):
    e=root(gx,gy,1,blk=blk); ball((0,0,s*.2),(s,s*.85,s*.75),m or mat('rock',(104,110,130),.85,bump=1,bscale=8,snow=snow),e,lump=.5,rot=(0,0,gx),seg=18); return e
def crate(gx,gy,s,rot=0,at=None,par=None,blk=(.5,.5,.5)):
    e=empty(at,par,1,rot) if par else root(gx,gy,1,rot,blk=blk); w=mat('crate',(168,122,74),.8,bump=.6,bscale=12,var=.2); d=mat('crated',(120,82,48),.8,bump=.6,bscale=12)
    box((0,0,s/2),(s*.94,s*.94,s*.94),w,e,bev=.01)
    for x in(-1,1):
        for y in(-1,1): box((x*s*.46,y*s*.46,s/2),(s*.12,s*.12,s*1.0),d,e,bev=.008)
        for z in(.06,.94): box((0,x*s*.46,s*z),(s,s*.11,s*.11),d,e,bev=.008); box((x*s*.46,0,s*z),(s*.11,s,s*.11),d,e,bev=.008)
    box((0,-s*.475,s/2),(s*1.1,s*.04,s*.10),d,e,rot=(0,.78,0),bev=.005); return e
def gable(e,bw,bd,bh,gh,wall,timb,snow,over=.17,sth=.17):
    """house body, gable ends and a snowy roof whose ridge runs front to back"""
    box((0,0,bh/2),(bw,bd,bh),wall,e,bev=.01)
    def g(bm):
        P=[(-bw/2,bh),(bw/2,bh),(0,bh+gh)]; a=[bm.verts.new((x,-bd/2,z)) for x,z in P]; c=[bm.verts.new((x,bd/2,z)) for x,z in P]; bm.faces.new(a); bm.faces.new(c[::-1])
    link(mkbm(g),'gab',wall,e,smooth=False); an=math.atan2(gh,bw/2); sl=math.hypot(gh,bw/2)+.28
    for x in(-1,1):
        m=V((x*(bw/4+.09),0,bh+gh/2-.02)); box(m,(sl,bd+2*over,.07),timb,e,rot=(0,x*an,0),bev=.02); box(m+V((x*sin(an)*.1,0,cos(an)*.1)),(sl+.05,bd+2*over+.07,sth),snow,e,rot=(0,x*an,0),bev=.08,seg=5)
    tube([V((0,-bd/2-over-.03,bh+gh+.11)),V((0,0,bh+gh+.13)),V((0,bd/2+over+.03,bh+gh+.11))],.12,snow,e)
def window(e,x,z,w,h,F,frame,glow=None,snow=None):
    box((x,F-.02,z),(w,.06,h),glow or mat('win',(255,176,70),.5,emit=6),e,bev=0)
    for q,s in(((x,z+h/2),(w+.1,.06)),((x,z-h/2),(w+.14,.07)),((x-w/2,z),(.06,h)),((x+w/2,z),(.06,h)),((x,z),(.03,h)),((x,z),(w,.03))): box((q[0],F-.06,q[1]),(s[0],.06,s[1]),frame,e,bev=.008)
    if snow: box((x,F-.1,z-h/2+.05),(w+.1,.12,.05),snow,e,bev=.02)
def snowmat(): return mat('snowr',(240,245,253),.7,bump=.6,bscale=5,sss=.1)
def sleigh(gx,gy,s=1.12,blk=(1.8,1.2,.7)):
    src=open('scene.py').read(); a=src.index("    SR=mat('slr'"); b=src.index("    light('POINT',G(14.4,2.9,.9)"); import textwrap
    code=textwrap.dedent(src[a:b]).replace("hs=empty(G(14.75,1.62,.0),None,1.12,.0)","hs=HS_"); exec(code,{**globals(),'HS_':root(gx,gy,s,blk=blk,z=0)})
def mood(wc,ws,sun,se,fill=(.42,.58,1),fe=700,gloss=True):
    world(wc,ws); light('SUN',(0,0,5),se,sun,.07,rot=(math.radians(52),0,math.radians(-46))); r=light('AREA',(-9,8,9),fe,fill,6); aim(r,(0,0,0)); r.visible_glossy=gloss
NIGHT=((.16,.26,.62),.62,(.98,.86,.86),2.3)
# ---------- 3 Candy Cane Forest ----------
def lolly(gx,gy,s,c1,c2,blk=(.5,.6,.45),tilt=.1):
    e=root(gx,gy,s,random.uniform(-.2,.2),blk=blk); e2=empty((0,0,0),e); e2.rotation_euler=(0,tilt,0); tube([V((0,0,0)),V((0,0,.5)),V((0,0,.95))],.035,mat('lst',(248,244,238),.4,coat=.5),e2)
    cone((0,0,1.18),.34,.34,.09,mat('l%d%d'%c1[:2],c1,.18,coat=1),e2,rot=(pi/2,0,0),seg=48); donut((0,0,1.18),.34,.045,mat('l%d%d'%c1[:2],c1,.18,coat=1),e2,rot=(pi/2,0,0))
    w=mat('l%d%d'%c2[:2],c2,.18,coat=1); [tube([V((r*sin(a+t*1.9)*.32,-.05,1.18+r*cos(a+t*1.9)*.32)) for t,r in[(q/8,q/8) for q in range(9)]],[.006+.03*q/8 for q in range(9)],w,e2) for a in [i*2*pi/6 for i in range(6)]]
def gumdrop(gx,gy,s,c,blk=(.5,.5,.5),par=None,at=None):
    e=empty(at,par) if par else root(gx,gy,1,blk=blk); m=mat('gd%d%d'%c[:2],c,.45,bump=.8,bscale=90,sss=.35,sheen=.4); lathe([(s*.5,0),(s*.52,s*.08),(s*.46,s*.4),(s*.32,s*.68),(s*.12,s*.80),(.001,s*.82)],m,e,sy=1)
def theme3(n):
    mood(*NIGHT); ground(mat('snowg',(244,234,244),.75,bump=.55,bscale=7)); bed(mat('bed',(150,92,92),.95,bump=1,bscale=14,var=.3))
    cobbles([(228,176,176),(236,212,198),(216,152,158),(240,224,214),(220,190,200),(208,140,150)],rough=.45,coat=.2)
    for x,y,s,f in((1.8,3.0,1.5,1),(3.9,3.6,1.7,-1),(7.6,2.2,1.55,1),(14.4,1.7,1.7,-1),(10.5,6.6,1.6,1),(8.1,6.6,1.35,-1),(.3,4.1,1.55,1)): cane(x,y,s,f,lamp=False,th=.075,blk=(.62,.8,.45))
    for a in((4.6,2.1,-1),(7.7,5.4,1),(10.5,2.6,1),(2.2,4.9,-1)): cane(*a[:2],.92,a[2])
    for x,y,s,a,b in((2.9,4.3,.95,(226,70,130),(250,244,240)),(13.6,3.2,1.0,(60,170,200),(250,244,240)),(15.4,2.7,1.15,(240,170,40),(250,244,240)),(10.6,4.6,.8,(120,190,70),(250,244,240)),(7.4,-.35,1.1,(226,70,130),(250,244,240)),(15.6,.6,1.05,(120,90,200),(250,244,240))): lolly(x,y,s,a,b)
    for x,y,s,c in((1.0,2.6,.34,(220,40,60)),(3.2,2.7,.28,(60,170,80)),(8.0,3.0,.26,(240,170,40)),(14.2,2.5,.34,(150,70,190)),(9.8,7.1,.36,(60,150,210)),(11.3,7.3,.30,(220,40,60)),(7.2,7.2,.30,(240,170,40))): gumdrop(x,y,s,c)
    for i,(x,y) in enumerate([(.4,-.5),(2.3,-.6),(4.4,-.5),(10.6,-.55),(12.6,-.6),(14.3,-.5),(16.3,1.6),(16.2,3.4),(-.5,2.6),(-.4,7.5),(16.2,7.2),(12.4,7.5),(1.9,7.6)]): tree(x,y,1,lights=i in(3,6,8,11),snow=.5)
    # gingerbread house
    e=root(14.6,4.4,1.10,blk=(1.6,1.6,1.4),by=5.0); gb=mat('ging',(176,104,50),.85,bump=.7,bscale=30,var=.12); ic=mat('icing',(250,247,250),.35,coat=.6,sss=.2); ch=mat('choc',(84,46,30),.5,coat=.3); bw,bd,bh,gh=2.0,1.4,1.0,.95; gable(e,bw,bd,bh,gh,gb,ch,ic,sth=.15); F=-bd/2; C=[(220,40,60),(60,170,80),(240,170,40),(150,70,190),(60,150,210)]
    an=math.atan2(gh,bw/2)
    for x in(-1,1):
        for i in range(9): t=(i+.5)/9; q=V((x*(bw/2+.2)*(1-t),F-.2,bh-.15+1.12*t)); ball(q,.062,mat('gd%d%d'%C[(i+(x>0))%5][:2],C[(i+(x>0))%5],.45,sss=.3),e,seg=14)
        for i in range(4):
            for j in range(3): t=(i+.6)/4.4; p=V((x*(bw/2+.12)*(1-t),-.45+.45*j,bh+gh*t-.02))+V((x*sin(an)*.2,0,cos(an)*.2)); ball(p,.07,mat('gd%d%d'%C[(i+j)%5][:2],C[(i+j)%5],.45,sss=.3),e,seg=14)
        P=[(x*bw/2,F-.02,z) for z in [i*.05 for i in range(21)]]; candy(P,.075,e,mat('cr21424',(214,24,34),.25,coat=1),mat('cw248244',(248,244,240),.25,coat=1),turns=3)
    box((-.36,F-.04,.34),(.44,.08,.68),ch,e,bev=.04); ball((-.24,F-.10,.33),.03,mat('gold',(245,190,60),.25,metal=1),e); tube([V((-.60,F-.05,0)),V((-.60,F-.05,.55)),V((-.36,F-.05,.80)),V((-.12,F-.05,.55)),V((-.12,F-.05,0))],.035,ic,e)
    window(e,.42,.50,.46,.42,F,ic); window(e,0,1.32,.30,.28,F,ic); tube([V((-bw/2,F-.03,.03)),V((0,F-.05,.05)),V((bw/2,F-.03,.03))],.05,ic,e); light('POINT',G(14.4,5.9,.6),40,(1,.6,.25),.2)
    for i,(x,y,s) in enumerate(((13.7,6.6,.34),(14.3,6.8,.28),(15.4,6.4,.36))): present(x,y,s,i)
# ---------- 4 Reindeer Stables ----------
def fence(x0,y0,x1,y1):
    w=mat('rail_',(150,106,70),.85,bump=.6,bscale=12,var=.2,snow=.25); L=math.hypot(x1-x0,y1-y0); n=max(1,round(L/.95))
    for i in range(n+1):
        t=i/n; x,y=x0+(x1-x0)*t,y0+(y1-y0)*t; e=root(x,y,1,blk=(.42,.42,.42) if i<n or 1 else None); box((0,0,.24),(.10,.10,.56),w,e,bev=.02); ball((0,0,.54),(.085,.085,.05),snowmat(),e,seg=12)
        if i<n:
            d=V(((x1-x0)/n,-(y1-y0)/n*K,0)); a=math.atan2(d.y,d.x)
            for z in(.18,.38): q=box(d/2+V((0,0,z)),(d.length,.05,.085),w,e,rot=(0,0,a),bev=.015)
def hay(gx,gy,s=1,rot=0,rnd=False,blk=(.6,.6,.5)):
    e=root(gx,gy,s,rot,blk=blk); h=mat('hay',(214,176,88),.95,bump=1,bscale=40,var=.3); r=mat('rope',(150,60,40),.8)
    if rnd: cone((0,0,.30),.30,.30,.46,h,e,rot=(0,pi/2,0),seg=40); [donut((x,0,.30),.302,.014,r,e,rot=(0,pi/2,0)) for x in(-.12,.12)]
    else: box((0,0,.17),(.62,.36,.34),h,e,bev=.05); [box((x,0,.17),(.03,.375,.352),r,e,bev=.01) for x in(-.16,.16)]
    return e
def theme4(n):
    mood(*NIGHT); ground(mat('snowg',(232,239,250),.75,bump=.55,bscale=7)); d=mat('dirt',(122,88,64),.95,bump=1.6,bscale=9,var=.28); roadmesh([(0,.49,-.028,d)],.05); s_=mat('straw',(222,190,104),.9); hp=mat('hoofp',(88,60,44),.95)
    for i in range(420):
        x,y=random.uniform(-1.5,13.4),random.uniform(-.2,7.4)
        if dpath(x,y)<.40: a=random.random()*3; q=V((cos(a),sin(a),0))*random.uniform(.04,.09); p=G(x,y,-.022); tube([p-q,p,p+q],.0075,s_)
    for i in range(130):
        x,y=random.uniform(-1.5,13.2),random.uniform(-.2,7.4)
        if dpath(x,y)<.34:
            for k in(-1,1): ball(G(x+k*.035,y,-.028),(.026,.045,.007),hp,seg=10)
    fence(10.0,4.3,15.6,4.3); fence(9.9,4.3,9.9,6.6)
    for x,y,s,r,h in((11.6,5.6,.95,.7,0),(13.3,5.15,.9,-.5,1),(14.6,6.0,.95,-.9,0)):
        e=chars2.reindeer(G(x,y,H(x,y)-.34*s),s,r,happy=h); [bpy.data.objects.remove(q) for q in list(e.children) if q.type=='MESH' and q.data.materials and q.data.materials[0].name in('wood','fluff')]; e['prop']=1; e['by']=y; e['lean']=1; e.rotation_mode='ZYX'; e.rotation_euler=(-.30,0,r)
        for a in range(16):
            for b in range(8):
                if abs(a-x)<.7 and abs(b-y)<.7: BLK.add((a,b))
    hay(10.7,6.3,1.0,.3); hay(12.6,6.5,1.05,0,True); hay(4.6,.2,1.0,.2); hay(5.3,.35,1.0,-.2); hay(.4,4.3,1.1,.4); hay(.6,6.9,1.05,0,True); hay(9.4,.3,1.0,-.1)
    for a in((3.95,3.2,1),(6.1,1.5,-1),(.9,3.2,-1),(9.2,3.95,1),(5.6,7.2,1)): cane(*a[:2],.92,a[2])
    for i,(x,y) in enumerate([(.2,-.55),(2.2,-.6),(7.3,-.6),(11.4,-.5),(-.4,3.5),(-.5,5.7),(-.3,7.5),(2.4,7.5),(16.3,4.6),(16.2,6.8),(8.9,7.6)]): tree(x,y,1,lights=i in(1,3,4,8))
    # the stable
    e=root(14.35,1.75,1.18,blk=(1.8,2.2,1.1),by=2.3); wd=tiles('barn',(158,40,36),(186,54,46),(96,24,24),1,.9,.14,.5,.012,.75,axis='o'); tr=mat('btrim',(240,234,226),.6,bump=.3); tb=mat('timb',(96,58,36),.7,bump=.6,bscale=12,var=.25); sn=snowmat(); bw,bd,bh,gh=2.1,1.4,1.05,.85; gable(e,bw,bd,bh,gh,wd,tb,sn); F=-bd/2
    dk=mat('dark',(30,18,16),.9); gl=mat('wing',(255,170,80),.5,emit=1.6)
    for x in(-.52,.52):
        box((x,F-.01,.42),(.78,.05,.80),dk,e,bev=0); box((x,F+.0,.70),(.70,.06,.22),gl,e,bev=0); box((x,F-.07,.20),(.80,.07,.40),wd,e,bev=.01)
        for q,s in(((x,.40),(.84,.06)),((x,.02),(.84,.06)),((x,.84),(.88,.07)),((x-.42,.42),(.07,.86)),((x+.42,.42),(.07,.86))): box((q[0],F-.11,q[1]),(s[0],.05,s[1]),tr,e,bev=.01)
        for k in(-1,1): box((x,F-.105,.21),(.80,.035,.05),tr,e,rot=(0,k*.44,0),bev=.006)
    window(e,0,1.30,.34,.34,F,tr,snow=sn); tube([V((.13*cos(a),F-.14,1.02+.13*sin(a))) for a in [i*pi/8 for i in range(16)]],.04,mat('elfg2',(30,110,56),.6),e,cyc=True); ball((0,F-.18,.90),.04,mat('red',(200,30,38),.5),e)
    text('REINDEER',(0,F-.235,1.62),.17,tr,e) if False else None
    for i,(x,y,s) in enumerate(((13.3,3.65,.26),(15.4,3.55,.32))): present(x,y,s,i+1)
    light('POINT',G(14.2,3.4,.7),40,(1,.6,.25),.2)
# ---------- 5 Train Yard ----------
def theme5(n):
    mood(*NIGHT); ground(mat('snowg',(228,236,249),.75,bump=.55,bscale=7)); bed(mat('bed',(66,62,68),.95,bump=1,bscale=14,var=.3)); R=LV['rail']; onr=lambda x,y:abs(y-R)<.34
    cobbles([(128,126,134),(150,146,150),(106,106,118),(168,160,156),(118,112,122)],skip=onr)
    gv=mat('ballast',(88,84,92),.95,bump=2,bscale=22,var=.4); w=mat('tie',(98,66,46),.9,bump=.8,bscale=10,var=.25,snow=.05); st=mat('steel',(170,176,190),.25,metal=.95); box(G(7.5,R,-.10),(20,.95*K,.07),gv,bev=0)
    for i in range(200):
        x,y=random.uniform(-1.8,17),R+random.uniform(-.45,.45); ball(G(x,y,-.06),random.uniform(.02,.04),gv,seg=7)
    for i in range(52): box(G(-1.8+i*.36,R,-.05),(.15,.74*K,.06),w,bev=.012)
    for y in(-1,1): box(G(7.5,R+y*.25,.0),(20,.045,.06),st,bev=.008)
    pk=mat('plank',(140,98,64),.85,bump=.7,bscale=10,var=.2)
    for x in(3,7,11):
        for y in(-.40,-.10,.0,.10,.40): box(G(x,R+y,-.018),(1.55,.085*K,.05),pk,bev=.01)
        for sx,yy in((x-1.0,R-.62),(x+1.0,R+.62)):      # crossing posts
            e=root(sx,yy,.95,blk=(.4,.4,.4)); ww=mat('cw248244',(248,244,240),.25,coat=1); rr=mat('cr21424',(214,24,34),.25,coat=1); [box((0,0,.10+.2*i),(.07,.07,.2),rr if i%2 else ww,e,bev=.006) for i in range(5)]; [box((0,-.05,1.02),(.56,.035,.10),ww,e,rot=(0,a,0),bev=.008) for a in(.7,-.7)]; [box((a*.17,-.072,1.02+b*.143),(.10,.02,.10),rr,e,rot=(0,-a*b*.7 if a*b>0 else .7,0),bev=.004) for a in(-1,1) for b in(-1,1)]
            [ball((k*.12,-.05,.76),.045,mat('sig',(255,40,30),.3,emit=3),e,seg=12) for k in(-1,1)]
    # station
    e=root(14.75,5.15,1.10,blk=(1.45,1.5,1.7),by=5.95); br=tiles('sbrk',(150,66,52),(176,84,64),(200,180,170),7,.5,.25,.5,.018,.85,axis='o'); tb=mat('timb',(52,84,70),.6,bump=.3); sn=snowmat(); bw,bd,bh,gh=2.0,1.3,1.02,.72; gable(e,bw,bd,bh,gh,br,tb,sn); F=-bd/2; cw=mat('btrim',(240,234,226),.6)
    box((-.55,F-.04,.36),(.42,.08,.72),tb,e); window(e,.35,.50,.70,.40,F,tb,snow=sn); cone((0,F-.06,1.28),.21,.21,.06,cw,e,rot=(pi/2,0,0),seg=40); donut((0,F-.08,1.28),.21,.03,mat('gold',(245,190,60),.25,metal=1),e,rot=(pi/2,0,0)); [box((q[0],F-.11,1.28+q[1]),q[2],mat('iron2',(36,38,48),.5),e,rot=(0,q[3],0),bev=.003) for q in((0,.06,(.022,.02,.13),0),(.045,0,(.022,.02,.10),1.5))]
    box((0,F-.10,.90),(1.5,.06,.20),tb,e,bev=.02); text('NORTH POLE',(0,F-.15,.90),.15,cw,e); light('POINT',G(14.5,6.7,.6),36,(1,.6,.25),.2)
    for x,y,s,r in((.6,2.6,.52,.2),(1.25,2.75,.42,-.3),(5.2,2.5,.5,.1),(9.4,6.9,.5,.25),(.4,6.4,.5,-.1),(13.4,2.4,.55,.15),(14.2,2.55,.45,-.25)): crate(x,y,s,r)
    crate(0,0,.36,.4,(.02,0,.52),crate(.7,3.1,.52,.05)); crate(0,0,.38,-.2,(.05,0,.55),crate(13.9,1.9,.55,-.1))
    # water tower
    e=root(9.0,2.3,1.05,blk=(.7,1.3,.5)); wd=mat('tank',(136,84,56),.8,bump=.6,bscale=10,var=.2); ir=mat('iron2',(36,38,48),.5,metal=.6); [tube([V((x*.30,y*.26,0)),V((x*.26,y*.22,.5)),V((x*.22,y*.2,.9))],.035,ir,e) for x in(-1,1) for y in(-1,1)]; cone((0,0,1.18),.36,.36,.56,wd,e,seg=24); [donut((0,0,z),.365,.014,ir,e) for z in(.98,1.38)]; cone((0,0,1.60),.42,.03,.30,mat('trf',(70,110,90),.6,snow=.5),e,seg=24); tube([V((0,-.34,1.05)),V((0,-.52,1.02)),V((0,-.60,.80))],.04,ir,e)
    for a in((1.9,2.1,-1),(5.1,5.2,1),(8.9,5.2,-1),(12.2,2.2,1),(5.0,.2,1)): cane(*a[:2],.92,a[2])
    for i,(x,y) in enumerate([(.4,-.5),(2.3,-.6),(9.0,-.55),(12.6,-.5),(14.2,-.45),(16.1,.4),(-.5,2.5),(-.5,7.4),(1.3,7.4),(4.9,7.6),(9.3,7.8),(16.3,2.6),(12.6,7.6)]): tree(x,y,1,lights=i in(2,5,8,11))
    for i,(x,y,s) in enumerate(((13.6,7.1,.32),(15.6,6.9,.36))): present(x,y,s,i)
    rock(5.5,3.0,.2); rock(1.4,5.3,.24)
# ---------- 6 Coal Mine ----------
def theme6(n):
    mood((.16,.18,.32),1.15,(1,.84,.68),2.5,(.55,.5,1),520); gm=mat('cave',(92,84,96),.95,bump=1.8,bscale=6,var=.30,snow=0); ground(gm); d=mat('gravel',(176,146,116),.95,bump=2,bscale=16,var=.3); roadmesh([(0,.49,-.028,d)],.05)
    rk=mat('crock',(84,78,94),.92,bump=1.4,bscale=7,var=.25); ck=mat('coalk',(30,30,38),.35,bump=1,bscale=14,coat=.4); em=mat('ember',(255,90,14),.5,emit=3.2); tb=mat('timb',(122,80,50),.8,bump=.7,bscale=12,var=.25)
    for i in range(150):
        x,y=random.uniform(-1.6,16.6),random.uniform(-.3,7.8); q=dpath(x,y)
        if q<.42 or .62<q<1.0: ball(G(x,y,-.03 if q<.42 else H(x,y)),random.uniform(.02,.055),ck if i%3 else rk,lump=.6,seg=9)
    for x,y,a,l in((1.0,1.2,.4,.9),(5.2,4.3,-.3,1.0),(8.6,4.1,.5,.9),(10.8,4.4,-.5,.8),(14.7,4.4,1.1,.8),(1.2,7.0,.2,.8)):      # glowing cracks
        P=[]; 
        for t in range(6): xx=x+cos(a)*l*(t/5-.5)+random.uniform(-.06,.06); yy=y+sin(a)*l*(t/5-.5)+random.uniform(-.06,.06); P.append(G(xx,yy,H(xx,yy)+.004))
        tube(P,[.004,.016,.022,.02,.014,.003],em); light('POINT',G(x,y,.25),7,(1,.35,.08),.15)
    # the ridge with a tunnel through it
    x0,x1,ry=LV['tunnel']; e=root((x0+x1)/2,ry,1,blk=((x1-x0)/2+.35,1.6,1.2),by=ry+.55,z=0); L=(x1-x0)
    for i in range(26):
        t=(i+.5)/26; x=(t-.5)*(L-1.35); ball((x,(.30 if i%2 else -.28)+random.uniform(-.1,.1),.62+random.uniform(-.1,.12)),(.52+random.random()*.12,.62,.80+random.random()*.28),rk,e,lump=.42,seg=26)
    for i in range(12): ball((random.uniform(-L/2+.4,L/2-.4),-.80+random.uniform(-.06,.06),.12),random.uniform(.13,.26),rk if i%3 else ck,e,lump=.6,seg=16)
    for sx in(-1,1):
        X=sx*(L/2-.12); box((X-sx*.30,.0,.56),(.46,1.06,1.16),mat('dark',(14,10,14),.95),e,bev=0)
        for y in(-.60,.60): box((X,y,.60),(.20,.17,1.30),tb,e,bev=.02)
        box((X,0,1.28),(.24,1.56,.20),tb,e,bev=.02); ball((X+sx*.10,-.60,1.02),(.05,.05,.07),mat('lampg',(255,186,90),.4,emit=9),e); light('POINT',G((x0+x1)/2+X+sx*.3,ry+.65,1.0),18,(1,.6,.25),.1)
    # lift at the end of the line, loaded with presents
    e=root(7.0,5.55,1.05,blk=(1.15,1.3,1.4),by=6.05); ir=mat('iron2',(52,54,66),.45,metal=.7); [box((x*.62,y*.42,.95),(.11,.11,1.9),tb,e,bev=.015) for x in(-1,1) for y in(-1,1)]; box((0,0,1.92),(1.5,1.1,.12),tb,e); box((0,0,.08),(1.30,.95,.12),tb,e); cone((0,-.40,2.10),.24,.24,.09,ir,e,rot=(pi/2,0,0),seg=32); donut((0,-.40,2.10),.24,.035,ir,e,rot=(pi/2,0,0)); [box((0,-.42,2.10),(.44,.05,.035),ir,e,rot=(0,a,0),bev=0) for a in(0,1.05,2.1)]; tube([V((.24,-.40,2.1)),V((.24,-.35,1.2)),V((.24,-.2,.5))],.014,ir,e); [box((0,.44,z),(1.2,.05,.07),tb,e,rot=(0,a,0)) for z,a in((1.0,.7),(1.0,-.7))]
    for i,(x,y,z,s) in enumerate(((-.28,-.12,.14,.40),(.22,-.05,.14,.46),(-.02,-.30,.14,.30),(-.05,.0,.56,.34))): present(0,0,s,i,par=e,at=(x,y,z))
    light('POINT',G(7.0,6.6,.7),44,(1,.62,.28),.2)
    # coal carts, piles, lanterns, props along the edge
    for x,y,r in((10.2,5.0,.25),(.9,3.0,-.2)):
        e=root(x,y,1,r,blk=(.7,.6,.5)); box((0,0,.38),(.74,.50,.36),ir,e,bev=.05); [cone((a*.24,b*.27,.13),.12,.12,.06,ir,e,rot=(pi/2,0,0),seg=20) for a in(-1,1) for b in(-1,1)]; [ball((random.uniform(-.27,.27),random.uniform(-.15,.15),.56+random.random()*.08),random.uniform(.07,.11),ck,e,lump=.5,seg=10) for i in range(18)]; ball((.08,-.06,.63),.05,em,e,lump=.5,seg=10)
    for x,y,s in((14.9,3.0,.55),(5.0,3.7,.4),(.3,7.0,.55),(11.6,7.4,.5),(15.3,6.6,.5),(1.3,.2,.5),(5.0,.4,.45)):
        e=root(x,y,1,blk=(.6,.6,.5)); [ball((random.gauss(0,.18)*s*2,random.gauss(0,.12)*s*2,.10*s+max(0,.38*s-random.random()*.35)),random.uniform(.10,.20)*s*1.5,ck,e,lump=.55,seg=12) for i in range(22)]
    for x,y in((1.9,3.9),(4.2,1.0),(11.6,3.2),(14.3,1.0),(4.4,6.2),(11.4,4.7)): lantern(x,y,1)
    for x,y,s in((-.3,.3,.9),(2.6,-.3,.7),(8.0,-.5,.8),(11.5,-.4,.8),(13.5,-.4,.7),(15.8,.5,1.0),(16.3,4.8,.9),(16.0,7.4,.9),(-.6,2.5,.7),(-.5,7.2,.8),(3.0,7.7,.7),(9.5,7.9,.7),(13.2,7.8,.7)): rock(x,y,s,rk,blk=(.6*s+.2,.8*s,.4))
# ---------- 7 Toy Factory ----------
def gear(par,p,r,m,rot=(pi/2,0,0),n=10,th=.08):
    e=empty(p,par); e.rotation_euler=rot; cone((0,0,0),r*.82,r*.82,th,m,e,seg=40); [box((r*.88*cos(i/n*2*pi),r*.88*sin(i/n*2*pi),0),(r*.24,r*.24,th),m,e,rot=(0,0,i/n*2*pi),bev=.01) for i in range(n)]; cone((0,0,0),r*.25,r*.25,th*1.5,mat('hub',(60,60,72),.4,metal=.7),e,seg=20)
def block(gx,gy,s,ch,c,rot=0,par=None,at=None,blk=(.5,.5,.5)):
    e=empty(at,par,1,rot) if par else root(gx,gy,1,rot,blk=blk); w=mat('blkw',(238,214,170),.6,bump=.2); m=mat('bl%d%d'%c[:2],c,.45,coat=.4); box((0,0,s/2),(s,s,s),w,e,bev=.03)
    for p,r in(((0,-s*.505,s/2),(0,0,0)),((s*.505,0,s/2),(0,0,pi/2)),((0,0,s*1.005),(pi/2,0,0))):
        q=empty(p,e); q.rotation_euler=r; [box((0,0,z*s*.42),(s*.92,.012,s*.07),m,q,bev=0) for z in(-1,1)]; [box((x*s*.42,0,0),(s*.07,.012,s*.92),m,q,bev=0) for x in(-1,1)]; text(ch,(0,-.008,0),s*.72,m,q,ext=.004)
    return e
def theme7(n):
    mood((.42,.36,.36),.62,(1,.90,.78),2.5,(1,.8,.6),380); ground(tiles('wfl',(176,124,82),(196,142,96),(118,78,50),1,1.9,.24,.37,.008,.45,coat=.25,bump=.25),40,24)
    rb=mat('rubber',(58,58,68),.75,bump=.4,bscale=60); st=mat('steelr',(150,160,176),.35,metal=.85); yl=mat('haz',(240,186,40),.5); roadmesh([(0,.40,.02,rb),(.40,.47,.06,st),(.47,.52,.035,yl)],.03)
    LV['belts']=[[-1.5,5.5,3.4,5.5,1],[4.5,4.4,4.5,2.6,-1],[5.6,1.5,8.4,1.5,1],[9.5,2.6,9.5,4.4,-1]]
    # wrapping machine
    e=root(14.45,5.2,1.12,blk=(1.8,1.9,1.5),by=5.6); R_=mat('mred',(196,36,40),.35,coat=.6); C_=mat('mcream',(244,232,208),.4,coat=.4); GN=mat('mgrn',(34,122,70),.4,coat=.5); ir=mat('iron2',(52,54,66),.45,metal=.7); GO=mat('gold',(245,190,60),.25,metal=1); F=-.62
    box((.05,0,.62),(1.9,1.24,1.24),R_,e,bev=.10,seg=5); box((.05,0,1.30),(1.7,1.05,.20),C_,e,bev=.07); box((-.52,F-.02,.42),(.62,.08,.62),mat('dark',(22,16,20),.9),e,bev=.03); [box((-.72+.13*i,F-.05,.42),(.10,.03,.60),GN if i%2 else C_,e,bev=.01) for i in range(4)]
    gear(e,(.30,F-.05,.78),.30,GO); gear(e,(.70,F-.05,.45),.22,ir,n=8); cone((.72,F-.04,.98),.14,.14,.05,C_,e,rot=(pi/2,0,0),seg=30); donut((.72,F-.06,.98),.14,.025,GO,e,rot=(pi/2,0,0)); box((.75,F-.08,1.01),(.02,.02,.12),R_,e,rot=(0,.6,0),bev=0)
    for x in(-1,1): q=donut((.05+x*.27,0,1.56),.20,.07,GO,e,ry=.13,rot=(pi/2,0,0)); q.rotation_euler=(pi/2,-x*.35,0); tube([V((.05,-.05,1.44)),V((.05+x*.18,-.25,1.42)),V((.05+x*.30,-.50,1.41))],[.06,.07,.05],GO,e)
    ball((.05,0,1.46),.13,GO,e); [cone((x,.28,1.60),.09,.09,.55,ir,e,seg=20) for x in(-.55,.68)]; light('POINT',G(14.0,6.6,.8),30,(1,.7,.4),.2)
    for i,(x,y,s) in enumerate(((13.0,7.1,.30),(12.4,6.9,.34),(15.8,3.6,.4),(15.2,3.4,.32))): present(x,y,s,i)
    C=[(206,44,50),(40,120,200),(36,140,72),(236,170,40),(140,70,180)]
    e=block(.7,2.9,.52,'A',C[0],.2); block(1.3,3.2,.46,'B',C[1],-.25); block(0,0,.40,'C',C[2],.3,e,(.10,.05,.53)); block(6.6,4.9,.48,'E',C[3],.15); block(7.4,4.6,.44,'L',C[4],-.2); block(6.9,4.3,.42,'F',C[0],.35); block(12.0,1.3,.50,'X',C[2],-.1); block(12.6,1.6,.42,'M',C[1],.3)
    # drum, rocking tower of rings, toy car, ball
    e=root(2.0,.9,1.05,blk=(.6,.6,.5)); cone((0,0,.24),.32,.32,.44,mat('mblue',(40,96,180),.4,coat=.5),e,seg=40); [donut((0,0,z),.325,.03,GO,e) for z in(.03,.46)]; cone((0,0,.47),.31,.31,.02,C_,e,seg=40); [tube([V((.33*cos(a),.33*sin(a),.05)),V((.33*cos(a+.2),.33*sin(a+.2),.25)),V((.33*cos(a+.4),.33*sin(a+.4),.45))],.010,C_,e) for a in [i*pi/5 for i in range(10)]]
    e=root(7.4,3.2,1.0,blk=(.5,.6,.5)); [donut((0,0,.08+.12*i),.27-.045*i,.065,mat('bl%d%d'%C[i][:2],C[i],.4,coat=.5),e) for i in range(5)]; ball((0,0,.72),.09,R_,e)
    e=root(11.7,3.6,1.0,blk=(.6,.6,.5)); ball((0,0,.26),.27,R_,e); donut((0,0,.26),.272,.018,C_,e); donut((0,0,.26),.272,.018,C_,e,rot=(pi/2,0,.6))
    # shelves along the back wall
    wd=mat('shelf',(134,88,56),.7,bump=.5,bscale=12,var=.2)
    for sx in(1.0,7.0,12.4,15.0):
        e=root(sx,-.12,1,blk=(1.0,.6,.4)); [box((x,0,.7),(.07,.42,1.4),wd,e,bev=.01) for x in(-.82,.82)]; [box((0,0,z),(1.7,.42,.06),wd,e,bev=.01) for z in(.10,.62,1.14)]
        for z in(.13,.65,1.17):
            for k in range(5):
                x=-.66+.33*k; c=C[(k+int(z*7)+int(sx))%5]; m=mat('bl%d%d'%c[:2],c,.45,coat=.4); q=(k+int(z*10))%3
                if q==0: box((x,-.02,z+.12),(.22,.22,.24),m,e,bev=.03)
                elif q==1: ball((x,-.02,z+.12),.12,m,e,seg=18)
                else: cone((x,-.02,z+.14),.11,.02,.28,m,e,seg=18)
    for x,y in((2.9,3.9),(6.0,3.1),(11.0,3.2),(2.4,7.2),(8.0,3.9),(11.0,.4)): lantern(x,y,1,(196,36,40),20)
    for x,y,s,r in((.5,4.0,.5,.1),(14.6,1.4,.55,.2),(15.4,1.7,.45,-.2),(6.4,7.2,.5,.1),(7.3,7.3,.42,-.3)): crate(x,y,s,r)
# ---------- 8 North Pole Mall ----------
def shopfront(gx,name,awn,by=.30):
    e=root(gx,by,1,blk=(1.4,.6,.5)); w=mat('shopw',(236,226,214),.6); tb=mat('sh%d%d'%awn[:2],awn,.5,coat=.3); cw=mat('cw248244',(248,244,240),.35,coat=.6); GO=mat('gold',(245,190,60),.25,metal=1); F=-.35
    box((0,0,.8),(2.3,.6,1.6),w,e,bev=.02); box((0,F-.02,.42),(1.3,.05,.62),mat('wins',(255,206,130),.4,emit=2.6),e,bev=0); box((.88,F-.02,.38),(.38,.05,.76),mat('wins',(255,206,130),.4,emit=2.6),e,bev=0); [box((x,F-.04,.42),(.05,.06,.68),tb,e,bev=.005) for x in(-.66,-.22,.22,.66,1.08)]
    for i in range(10): box((-1.0+.222*i,F-.22,.93),(.222,.46,.035),tb if i%2 else cw,e,rot=(.55,0,0),bev=.004)
    box((0,F-.04,1.30),(2.0,.07,.30),tb,e,bev=.03); text(name,(0,F-.09,1.30),.23,cw,e)
def theme8(n):
    mood((.46,.44,.52),.66,(1,.94,.86),2.3,(.8,.8,1),380); ground(tiles('mfl',(226,220,216),(208,204,208),(168,160,164),1,.96,.96*K/1.0,0,.012,.22,coat=.6,bump=.12),40,24)
    cp=mat('carpet',(168,26,38),.95,bump=.6,bscale=90,sheen=.5); GO=mat('gold',(245,190,60),.25,metal=1); roadmesh([(0,.40,.022,cp),(.40,.46,.028,mat('goldc',(226,170,60),.5)),(.46,.50,.022,cp)],.03)
    shopfront(1.2,'COCOA',(120,70,44)); shopfront(6.0,'TOYS',(36,120,72)); shopfront(12.2,'SOCKS',(44,96,170)); shopfront(14.9,'BELLS',(150,60,150))
    # fountain
    e=root(6.6,2.35,1.15,blk=(.85,.85,.65)); mb=mat('marb',(232,228,232),.3,coat=.4); wt=mat('water',(110,190,230),.06,coat=1,bump=.6,bscale=10); lathe([(.62,0),(.64,.05),(.60,.24),(.66,.30),(.58,.31),(.54,.24)],mb,e,sy=1); cone((0,0,.24),.55,.55,.02,wt,e,seg=48); lathe([(.12,0),(.08,.3),(.07,.5),(.30,.62),(.31,.66),(.26,.65)],mb,e,sy=1); cone((0,0,.635),.26,.26,.02,wt,e,seg=40); [tube([V((.05*cos(a),.05*sin(a),.68)),V((.16*cos(a),.16*sin(a),.95)),V((.33*cos(a),.33*sin(a),.80)),V((.42*cos(a),.42*sin(a),.28))],[.018,.016,.014,.012],wt,e) for a in [i*pi/4 for i in range(8)]]
    # the big mall tree
    tree(6.6,6.95,1.45,True,snow=-.3,blk=(.95,1.1,.45)); [present(x,y,s,i) for i,(x,y,s) in enumerate(((5.6,7.2,.30),(7.7,7.25,.34)))]
    # Santa's grotto: a red tent front with a throne
    e=root(14.75,1.75,1.12,blk=(1.45,1.6,1.3),by=2.1); R_=mat('mred',(196,36,40),.5,sheen=.4); cw=mat('cw248244',(248,244,240),.35,coat=.6); sn=snowmat(); [box((x,.1,.72),(.16,.16,1.44),cw,e,bev=.02) for x in(-.95,.95)]
    for i in range(8): t=i/7; box((-.92+1.84*t,.42,.70),(.27,.08,1.4),R_ if i%2 else cw,e,bev=.02)
    lathe([(1.08,1.40),(1.10,1.46),(.70,1.72),(.28,2.06),(.04,2.36),(.001,2.38)],R_,e,sy=.62); [ball((1.06*cos(a),.66*sin(a),1.42),(.13,.10,.12),cw,e,seg=14) for a in [i*2*pi/22 for i in range(22)]]; ball((0,0,2.42),.10,GO,e)
    box((0,.10,.30),(.62,.46,.20),R_,e,bev=.05); box((0,.32,.72),(.66,.14,.96),R_,e,bev=.06); [box((x*.35,.08,.40),(.09,.50,.40),GO,e,bev=.03) for x in(-1,1)]; [ball((x*.33,.30,1.22),.07,GO,e) for x in(-1,1)]; tube([V((-.33,.27,1.18)),V((0,.27,1.36)),V((.33,.27,1.18))],.04,GO,e)
    for i,(x,y,z,s) in enumerate(((-.62,-.18,0,.36),(.66,-.15,0,.40),(.60,-.2,.41,.26))): present(0,0,s,i,par=e,at=(x,y,z))
    light('POINT',G(14.4,3.2,.9),36,(1,.66,.36),.2)
    # planters, benches, lamps
    for x,y in((2.0,2.5),(2.0,4.9),(7.4,.95),(10.5,3.6),(14.8,4.6),(10.6,1.0),(.3,3.6)):
        e=root(x,y,1,blk=(.5,.6,.5)); lathe([(.22,0),(.28,.26),(.30,.30),(.26,.30)],mat('pot_',(176,84,60),.6,bump=.3),e,sy=1); ball((0,0,.52),(.29,.29,.31),mat('topi',(36,104,58),.8,bump=1.5,bscale=16,var=.3),e,lump=.12); B=bulbs(); [ball((.29*cos(a)*cos(b),.29*sin(a)*cos(b),.52+.31*sin(b)),.026,B[i%4],e,seg=8) for i,(a,b) in enumerate([(i*2.4,-.5+i*.1) for i in range(16)])]
    wd=mat('shelf',(134,88,56),.7,bump=.5,bscale=12,var=.2); ir=mat('iron2',(36,38,48),.5,metal=.6)
    for x,y in((.9,4.1),(6.3,5.35),(14.3,5.6)): e=root(x,y,1,blk=(.7,.5,.5)); [box((0,-.12+.1*i,.28),(.92,.08,.04),wd,e,bev=.01) for i in range(3)]; [box((0,.16,.42+.12*i),(.92,.04,.09),wd,e,bev=.01) for i in range(2)]; [box((a*.38,.02,.15),(.05,.34,.30),ir,e,bev=.01) for a in(-1,1)]
    for a in((2.9,2.4,1),(5.3,5.0,1),(10.4,5.0,-1),(13.2,3.6,1),(7.7,2.9,1),(2.9,7.2,-1)): cane(*a[:2],.92,a[2])
# ---------- 9 The Blizzard ----------
def theme9(n):
    mood((.24,.34,.62),.95,(.80,.86,1),1.35,(.5,.62,1),500); ground(mat('snowg',(224,234,250),.8,bump=.7,bscale=5)); bed(mat('bed',(84,92,116),.95,bump=1,bscale=14,var=.3)); cobbles([(138,150,178),(156,166,190),(122,134,164),(170,180,204)],snow=-.02,bump=.4)
    ic=mat('icespk',(150,210,245),.08,coat=1,bump=.3,bscale=5,sss=.2)
    for x,y,s in((3.6,2.0,1.0),(11.4,2.0,1.0),(.5,4.4,1.1),(14.6,4.5,1.1),(7.5,.6,1.15),(5.2,4.6,.8),(9.9,4.6,.8),(.6,7.2,1.0)):
        e=root(x,y,s,random.random()*6,blk=(.55,.7,.45)); [cone((q[0],q[1],q[2]/2-.03),q[3],.004,q[2],ic,e,rot=(q[1]*1.2,-q[0]*1.2,0),seg=6,smooth=False) for q in((0,0,1.0,.17),(.20,.06,.66,.13),(-.19,.04,.74,.13),(.06,-.16,.48,.11),(-.10,-.15,.36,.09))]
    # camp: fire, two tents, sacks
    e=root(7.5,6.0,1.05,blk=(.7,.6,.6)); [box((.17*cos(a),.17*sin(a),.07),(.50,.10,.10),mat('bark',(84,56,40),.9,bump=.6),e,rot=(0,.12,a),bev=.03) for a in(0,1.05,2.1)]; chars3.fire((0,0,.10),1.55,e,n=9,sway=1); [ball((.40*cos(a),.40*sin(a),.03),(.09,.08,.07),mat('rock',(104,110,130),.85,bump=1,bscale=8,snow=.3),e,lump=.4,seg=12) for a in [i*2*pi/9 for i in range(9)]]; light('POINT',G(7.5,6.25,.55),95,(1,.52,.18),.25)
    for x,c,r in((6.55,(196,40,44),.35),(8.45,(36,124,74),-.35)):
        e=root(x,4.85,1.05,r,blk=(.85,.8,.5)); m=mat('tent%d'%c[0],c,.8,bump=.4,bscale=30,snow=.12); dk=mat('dark',(40,26,24),.9)
        def f(bm):
            a=[bm.verts.new(q) for q in((-.62,-.55,0),(.62,-.55,0),(0,-.55,1.02))]; b=[bm.verts.new(q) for q in((-.62,.6,0),(.62,.6,0),(0,.6,1.02))]; bm.faces.new(a); bm.faces.new(b[::-1]); bm.faces.new((a[0],a[2],b[2],b[0])); bm.faces.new((a[1],b[1],b[2],a[2]))
        o=link(mkbm(f),'tent',m,e,smooth=False); o.modifiers.new('b','BEVEL').width=.03
        def g(bm): bm.faces.new([bm.verts.new(q) for q in((-.26,-.565,0),(.26,-.565,0),(0,-.565,.74))])
        link(mkbm(g),'door',dk,e,smooth=False); tube([V((0,-.62,1.03)),V((0,0,1.05)),V((0,.66,1.03))],.035,snowmat(),e)
    for i,(x,y,s) in enumerate(((7.2,7.05,.34),(7.8,7.15,.28),(7.5,5.15,.32))): present(x,y,s,i,blk=(.6,.5,.5))
    for x,y in((3.9,4.6),(11.1,4.6),(6.1,2.1),(8.9,2.1),(.7,2.2),(14.3,2.2),(3.4,7.0),(11.6,7.0)): lantern(x,y,1)
    for i,(x,y) in enumerate([(.2,-.4),(2.6,-.5),(4.6,-.55),(10.6,-.5),(12.6,-.45),(15.0,-.4),(-.5,3.1),(-.4,5.4),(16.1,3.1),(16.2,5.5),(-.4,7.6),(4.9,7.7),(10.2,7.7),(14.7,7.5),(16.2,7.4),(6.4,-.6),(8.8,-.6)]): tree(x,y,random.uniform(.95,1.15),snow=.70)
    rock(6.6,3.2,.28); rock(12.0,4.4,.26); rock(3.4,4.1,.22)
# ---------- 10 Krampus's Castle ----------
def brazier(gx,gy,s=1):
    e=root(gx,gy,s); ir=mat('iron3',(40,36,48),.5,metal=.6); [tube([V((.20*cos(a),.20*sin(a),0)),V((.08*cos(a),.08*sin(a),.3)),V((.18*cos(a),.18*sin(a),.56))],.022,ir,e) for a in(0.5,2.6,4.7)]; lathe([(.05,.42),(.20,.50),(.25,.62),(.22,.62),(.16,.54)],ir,e,sy=1); chars3.fire((0,0,.54),1.05,e,n=8,seed=int(gx),sway=gx); light('POINT',G(gx,gy+.12,.95*s),30,(1,.40,.12),.12)
def deadtree(gx,gy,s=1):
    e=root(gx,gy,s,random.random()*6,blk=(.5,.8,.45)); b=mat('dbark',(58,46,56),.9,bump=1,bscale=14,snow=.18); tube([V((0,0,0)),V((.03,0,.4)),V((-.03,.02,.8)),V((.05,0,1.25))],[.10,.075,.055,.015],b,e)
    for z,a,l in((.45,.3,.5),(.6,2.3,.55),(.75,4.2,.45),(.9,1.2,.4),(1.0,3.2,.35)): d=V((cos(a),sin(a),0)); tube([V((0,0,z)),d*l*.5+V((0,0,z+.14)),d*l+V((0,0,z+.42))],[.045,.028,.006],b,e); tube([d*l*.5+V((0,0,z+.14)),d*l*.75+V((-d.y*.12,d.x*.12,z+.16)),d*l*.9+V((-d.y*.22,d.x*.22,z+.30))],[.022,.014,.004],b,e)
def theme10(n):
    mood((.20,.14,.34),.80,(1,.72,.70),1.9,(.70,.40,1),520); ground(mat('snowg',(196,196,222),.8,bump=.8,bscale=6,var=.10)); bed(mat('lavab',(214,40,16),.8,emit=.9),-.108)
    cobbles([(84,76,96),(100,90,112),(70,64,84),(116,104,122)],w=(.24,.42),h=.235,snow=-.3,bump=.9,th=.13)
    st=tiles('cst',(92,84,108),(110,100,124),(58,50,70),4,.5,.25,.5,.02,.9,axis='o'); sd=mat('cstd',(74,66,90),.9,bump=1,bscale=9,var=.2,snow=.35); rf=mat('croof',(92,28,44),.6,bump=.4,snow=.30); ir=mat('iron3',(40,36,48),.5,metal=.6); gw=mat('cwin',(255,70,30),.5,emit=5)
    e=root(1.5,.92,1.0,blk=(2.7,2.2,.75),by=.95,z=0)      # castle front: the road starts in its gate
    for sx in(-1,1):
        box((sx*1.22,.1,.95),(1.35,.7,1.9),st,e,bev=.02); [box((sx*(.70+.34*i),-.18,1.98),(.20,.20,.22),sd,e,bev=.03) for i in range(4)]
        cone((sx*2.0,-.10,1.15),.46,.42,2.3,st,e,seg=28); cone((sx*2.0,-.10,2.62),.60,.02,.85,rf,e,seg=28); [box((sx*2.0+q,-.545,z),(.12,.05,.26),gw,e,bev=.02) for q,z in((-.12*sx,1.55),(.13*sx,1.05))]
        box((sx*1.02,-.30,1.15),(.34,.03,.72),mat('bann',(150,20,34),.8,sheen=.4),e,bev=.01); ball((sx*1.02,-.325,1.22),(.09,.02,.10),mat('gold',(245,190,60),.25,metal=1),e,seg=14); [tube([V((sx*1.02+a*.05,-.33,1.29)),V((sx*1.02+a*.12,-.335,1.36)),V((sx*1.02+a*.10,-.335,1.45))],[.022,.016,.004],mat('gold',(245,190,60),.25,metal=1),e) for a in(-1,1)]
    box((0,.1,1.62),(1.15,.7,.62),st,e,bev=.02); box((0,.34,.62),(1.12,.12,1.28),mat('dark',(20,8,12),.9),e,bev=0); [tube([V((-.55+.05,-.27,1.28)),V((-.3,-.27,1.42)),V((0,-.27,1.47)),V((.3,-.27,1.42)),V((.5,-.27,1.28))],.06,sd,e)]; [cone((-.42+.168*i,-.12,1.16),.022,.002,.34,ir,e,rot=(pi,0,0),seg=8) for i in range(6)]
    lathe([(.46,1.9),(.42,2.5),(.50,2.6)],st,e,sy=1); cone((0,0,3.05),.62,.02,1.0,rf,e,seg=28); light('POINT',G(1.5,1.35,.6),40,(1,.25,.10),.2)
    sleigh(14.5,5.45,1.08,blk=(1.8,1.3,.9)); light('POINT',G(14.2,6.9,.9),34,(1,.6,.25),.2)
    for x,y in((3.2,3.3),(7.4,3.2),(3.3,7.05),(11.2,3.2),(11.4,7.0),(7.5,.3),(.1,3.4)): brazier(x,y)
    for x,y,s in((4.0,.2,1.0),(12.6,1.0,1.15),(15.0,2.6,1.1),(.1,6.7,1.05),(6.6,7.3,.95),(14.3,.3,1.0),(8.3,7.2,1.0),(15.8,7.2,1.0)): deadtree(x,y,s)
    rk=mat('drock',(70,62,84),.9,bump=1.2,bscale=8,var=.2,snow=.3)
    for x,y,s in((13.4,2.3,.34),(6.6,4.2,.28),(12.2,3.6,.24),(5.2,.0,.5),(9.6,-.4,.6),(11.6,-.4,.5),(16.2,1.0,.8),(16.3,3.8,.7),(-.5,5.2,.6),(4.6,7.6,.5),(10.2,7.7,.5),(12.6,7.6,.5)): rock(x,y,s,rk)
    for x,y in((7.0,1.2),(12.4,4.0),(8.3,3.9),(3.9,1.4)):      # iron spikes
        e=root(x,y,1,blk=(.5,.5,.5)); [cone((a,b,.26+c),.045,.002,.55+c*2,ir,e,seg=8,rot=(b*.8,-a*.8,0)) for a,b,c in((0,0,.06),(.16,.04,0),(-.15,.05,.02),(.05,-.14,-.03),(-.07,-.12,0))]
THEME={3:theme3,4:theme4,5:theme5,6:theme6,7:theme7,8:theme8,9:theme9,10:theme10}
def outskirts(n):
    """scenery above and below the phone's view, only seen on tablets and computers. Nothing between rows -1.4 and 9.8, so the playable part is untouched."""
    R=random.Random(n*7); U=R.uniform; top=[(x+U(-.35,.35),U(-2.75,-1.75)) for x in(.9,2.4,4.0,5.5,7.0,8.6,10.1,11.6,13.2,14.7,16.0)]; low=[(x+U(-.35,.35),U(9.95,10.9)) for x in(-.1,1.5,3.0,4.6,6.1,7.7,9.2,10.8,12.3,13.9,15.5)]
    if n in(3,4,5,9):
        for i,(x,y) in enumerate(top+low):
            if n==3 and i%5==2: lolly(x,y,1.1,*[((222,60,120),(255,240,246)),((90,180,70),(246,255,240)),((120,90,200),(246,240,255))][i%3]); continue
            if n==3 and i%5==4: cane(x,y,1.5,1 if i%2 else -1,False); continue
            tree(x,y,U(.95,1.2),lights=n!=9 and i%4==1,snow=.70 if n==9 else .45)
        if n==4: hay(3.8,9.1,1,.3); hay(4.4,9.35,1,-.2); hay(11.8,9.2,1,.5)
        if n==5: crate(2.2,9.2,.55,.2); crate(2.9,9.35,.45,-.3); crate(12.9,9.15,.55,.1)
        if n==3: [gumdrop(x,y,.8,c) for x,y,c in((1.0,9.0,(214,60,60)),(6.9,9.2,(90,180,70)),(12.4,9.1,(60,130,220)))]
    if n==6: [rock(x,y,U(.75,1.15),mat('crock',(84,78,94))) for x,y in top[::2]+low[::2]]; [lantern(x,y,1) for x,y in((3.2,9.2),(9.8,9.3))]
    if n==10:
        for i,(x,y) in enumerate(top[4:]+low): deadtree(x,y,U(.95,1.2)) if i%3==0 else rock(x,y,U(.55,.85),mat('drock',(70,62,84))) if i%3==1 else None
        [brazier(x,9.3) for x in(3.6,11.6)]
    if n==7:
        for i,(x,y) in enumerate(((1.4,9.3),(2.0,9.8),(9.4,9.4),(10.1,9.9),(14.6,9.5))): crate(x,y,.55,U(-.4,.4))
        C=[(206,44,50),(40,120,200),(36,140,72),(236,170,40)]
        for i,(x,y) in enumerate(((5.2,9.4),(5.9,9.8),(6.4,9.3),(12.0,9.5),(12.6,10.0))): block(x,y,.5,'SANTA'[i],C[i%4],U(-.4,.4))
        for i,(x,y) in enumerate(((3.2,-1.7),(4.0,-1.9),(9.4,-1.8),(10.2,-1.6),(10.0,-2.3))): present(x,y,U(.45,.6),i)
        for x in(.6,6.6,13.4): crate(x,-1.9,.6,U(-.3,.3)); crate(x+.7,-1.75,.5,U(-.4,.4))
        for i,x in enumerate((-.2,3.4,7.8,11.2,15.8)): present(x,10.4,.6,i)
    if n==8:
        shopfront(3.4,'GAMES',(196,120,30),-2.0); shopfront(14.0,'BOOKS',(40,120,130),-2.0); shopfront(.4,'HATS',(150,40,60),-2.0)
        e=root(9,-1.95,1,blk=None); GO=mat('gold',(245,190,60),.25,metal=1); w=mat('shopw',(236,226,214),.6)      # the third way in: a proper front door
        [box((x*1.15,0,.95),(.5,.6,1.9),w,e,bev=.03) for x in(-1,1)]; box((0,0,2.05),(2.8,.62,.42),mat('mred',(196,36,40),.5,sheen=.4),e,bev=.05); text('NORTH POLE MALL',(0,-.34,2.05),.21,mat('cw248244',(248,244,240),.35,coat=.6),e); box((0,.26,.92),(1.8,.06,1.84),mat('doorn',(40,56,104),.3,coat=.6),e,bev=0); [box((x,-.02,1.84),(1.8,.05,.05),GO,e,bev=.01) for x in(0,)]
        for i,x in enumerate((1.6,5.6,12.6,15.2)): tree(x,10.3,1.15,True,snow=-.3)
        wd=mat('shelf',(134,88,56),.7,bump=.5,bscale=12,var=.2); ir=mat('iron2',(36,38,48),.5,metal=.6)
        for x,y in((3.6,9.4),(8.8,9.6),(14.0,9.3)): e=root(x,y,1,blk=None); [box((0,-.12+.1*i,.28),(.92,.08,.04),wd,e,bev=.01) for i in range(3)]; [box((0,.16,.42+.12*i),(.92,.04,.09),wd,e,bev=.01) for i in range(2)]; [box((a*.38,.02,.15),(.05,.34,.30),ir,e,bev=.01) for a in(-1,1)]
        for i,x in enumerate((7.2,10.6)): present(x,10.0,.5,i)
def grid(n):
    J=json.load(open(f'out/map{n}.json')); w=(J['wide']-1)/2+.01; B={tuple(b) for b in J['blocked']}; HUD={(0,0),(1,0),(2,0),(3,0),(4,0),(12,0),(13,0),(14,0),(15,0),(0,7),(1,7),(2,7),(3,7),(4,7),(5,7),(13,7),(14,7),(15,7)}
    def road(x,y):
        for P in J['paths']:
            for (a,b),(c,e) in zip(P,P[1:]):
                if max(max(0,min(a,c)-x,x-max(a,c)),max(0,min(b,e)-y,y-max(b,e)))<=w: return True
        return J.get('rail')==y
    G_=[''.join('=' if road(x,y) else 'h' if (x,y) in HUD else '#' if (x,y) in B else '.' for x in range(16)) for y in range(8)]; print('\n'.join(G_),sum(r.count('.') for r in G_))
def fam(o): return [o]+[q for c in o.children for q in fam(c)]
def masks(n,W=1688):
    MD=f'out/masks{n}'; os.makedirs(MD,exist_ok=True); bpy.context.view_layer.update(); R=[o for o in bpy.data.objects if o.parent is None and o.get('prop')]; M=[(o,[q for q in fam(o) if q.type in('MESH','CURVE','FONT')]) for o in R]; mine={q for o,fs in M for q in fam(o)}
    for o in list(bpy.data.objects):
        if o not in mine: bpy.data.objects.remove(o)      # ground, stones and lamps only slow this down
    flat=mat('flatmask',(255,255,255),emit=1); camera((0,0,0),844/48); world((0,0,0),0); keep=[]
    for o,fs in M:
        for q in fs:
            q.hide_render=True
            if q.type=='MESH': q.data.materials.clear(); q.data.materials.append(flat)
            for sl in q.material_slots: sl.material=flat
    for i,(o,fs) in enumerate(M):
        for q in fs: q.hide_render=False
        render(f'{MD}/{i}.png',W,round(W*390/844),8,True); keep.append([i,o.matrix_world.translation.x+7.5,o['by'],'EMPTY'])
        for q in fs: q.hide_render=True
    json.dump(keep,open(MD+'/list.json','w'))
if __name__=='__main__':
    n,W,S_,OUT=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; reset(); build(n); grid(n); TALL and outskirts(n)
    if 'masks' in sys.argv: masks(n)
    else: camera((0,0,0),844/48); render(OUT,W,round(W*(642 if TALL else 390)/844),S_)
