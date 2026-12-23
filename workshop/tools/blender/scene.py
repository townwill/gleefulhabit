from chars2 import *
import sys, json, os
import numpy as np
W=int(sys.argv[1]); S=int(sys.argv[2]); OUT=sys.argv[3]; CH=len(sys.argv)<5; MASKS=not CH and sys.argv[4]=='masks'
reset(); world((.16,.26,.62),.62); random.seed(7)
PATH=[(-1.6,1),(5,1),(5,5),(9,5),(9,2),(12,2),(12,6),(13.6,6)]
def dpath(gx,gy):
    d=9
    for (a,b),(c,e) in zip(PATH,PATH[1:]):
        x=min(max(gx,min(a,c)),max(a,c)); y=min(max(gy,min(b,e)),max(b,e)); d=min(d,math.hypot(gx-x,gy-y))
    return d
POND=(2.2,4.9,1.45,1.35)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
def H(gx,gy):
    d=dpath(gx,gy)+.05*noise.noise(V((gx*2.3,gy*2.3,0)))
    z=.10*noise.noise(V((gx*.55,gy*.55,3)))+.035*noise.noise(V((gx*2.2,gy*2.2,5)))+.05
    z+=.13*math.exp(-((d-.55)/.13)**2)             # shovelled bank
    k=1-sm(.36,.52,d); z=z*(1-k)-.10*k
    q=math.hypot((gx-POND[0])/POND[2],(gy-POND[1])/POND[3])+.04*noise.noise(V((gx*1.5,gy*1.5,9)))
    z+=.10*math.exp(-((q-1.08)/.08)**2); k=1-sm(.93,1.05,q); z=z*(1-k)-.12*k
    return z
nx,ny=440,230
def f(bm):
    vs=[[None]*(nx+1) for _ in range(ny+1)]
    for j in range(ny+1):
        for i in range(nx+1):
            gx=-2+20*i/nx; gy=-2.4+12.2*j/ny; vs[j][i]=bm.verts.new(G(gx,gy,H(gx,gy)))
    for j in range(ny):
        for i in range(nx): bm.faces.new((vs[j+1][i],vs[j+1][i+1],vs[j][i+1],vs[j][i]))
sn=mat('snowg',(232,239,250),.75,bump=.55,bscale=7); link(mkbm(f),'ground',sn)
# path bed + cobbles
bed=mat('bed',(70,52,44),.95,bump=1,bscale=14,var=.3)
for (a,b),(c,e) in zip(PATH,PATH[1:]):
    p=G((a+c)/2,(b+e)/2,-.115); box(p,(abs(c-a)+.92,(abs(e-b)+.92)*K,.06),bed,bev=0)
cobs=[mat('cb%d'%i,c,.6,bump=.7,bscale=11,var=.18,snow=-.12) for i,c in enumerate([(150,112,86),(172,134,100),(128,98,82),(186,150,116),(140,122,116),(112,88,78)])]
meshes=[]
for i in range(18):
    def g(bm,i=i):
        bmesh.ops.create_cube(bm,size=1); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=3,use_grid_fill=True)
        for v in bm.verts:
            s=v.co.normalized()*.62; v.co=v.co.lerp(s,.45); v.co*=1+.12*noise.noise(v.co*2+V((i*5,0,0)))
    me=mkbm(g); me.materials.append(cobs[i%6]); [setattr(p,'use_smooth',True) for p in me.polygons]; meshes.append(me)
y=0; gy=.4
while gy<6.7:
    gx=-1.8+random.random()*.1
    while gx<14:
        w=random.uniform(.12,.22); cx=gx+w/2; cy=gy+random.uniform(-.012,.012)
        if dpath(cx,cy)<.43:
            o=bpy.data.objects.new('cobble',random.choice(meshes)); bpy.context.scene.collection.objects.link(o); o.location=G(cx,cy,-.075+random.uniform(-.012,.012)); o.scale=(w*.95,.135*K*.95,.11); o.rotation_euler=(random.uniform(-.06,.06),random.uniform(-.06,.06),random.uniform(-.08,.08))
        gx+=w+.012
    gy+=.142
# pond ice
ice=mat('pond',(120,186,226),.07,coat=1,bump=.12,bscale=5,var=.25); cone(G(POND[0],POND[1],-.09),1.55,1.55,.03,ice,seg=64).scale=(1,K*.95,1)
wl=mat('crk',(225,242,255),.5)
for i in range(6):
    a=random.uniform(0,6.28); q=[V((POND[0]+.1,POND[1],0))+V((math.cos(a)*t*.32+random.uniform(-.07,.07),math.sin(a)*t*.3+random.uniform(-.07,.07),0)) for t in range(4)]; tube([G(v.x,v.y,-.072) for v in q],[.012,.01,.007,.002],wl)
# trees (needle fronds) 
LC=[(255,60,50),(255,196,60),(70,220,110),(80,150,255)]; bulbs=[mat('bulb%d'%i,c,.4,emit=5) for i,c in enumerate(LC)]
nd=[mat('nd%d'%i,c,.8,snow=.42,bump=.4,bscale=40) for i,c in enumerate([(26,84,58),(32,98,62),(22,72,56)])]; bark=mat('bark',(84,56,40),.9)
def tree_mesh(sd):
    random.seed(sd)
    def f(bm):
        T=11
        for t in range(T):
            u=t/(T-1); z=.28+1.42*u; r=.62*(1-u)**.85+.05; n=int(7+13*(1-u))
            for k in range(n):
                a=(k+random.random()*.6+t*.5)/n*6.283; L=r*random.uniform(.85,1.12); dr=.30*L+.05
                pr=None
                for s in range(5):
                    q=s/4; wd=(.115*(1-u*.55))*math.sin(math.pi*min(1,.2+q*.8))**.8*(1 if s<4 else 0)+.004; rr=L*q; zz=z+.05-dr*q*q+.03*q
                    ca,sa=math.cos(a),math.sin(a); c0=V((ca*rr,sa*rr,zz)); si=V((-sa,ca,0))*wd
                    ring=[bm.verts.new(c0+si-V((0,0,wd*.55))),bm.verts.new(c0+V((0,0,.028))),bm.verts.new(c0-si-V((0,0,wd*.55)))]
                    if pr: 
                        bm.faces.new((pr[0],ring[0],ring[1],pr[1])); bm.faces.new((pr[1],ring[1],ring[2],pr[2]))
                    pr=ring
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        for q in bm.faces:
            if q.normal.z<0: q.normal_flip()
    return mkbm(f)
tms=[]
for i in range(4):
    me=tree_mesh(i+3); me.materials.append(nd[i%3]); tms.append(me)
random.seed(11)
def tree(gx,gy,s=1,lights=False):
    e=empty(G(gx,gy,H(gx,gy)-.02),None,s*random.uniform(.93,1.07),random.random()*6); o=bpy.data.objects.new('tr',random.choice(tms)); bpy.context.scene.collection.objects.link(o); o.parent=e; cone((0,0,.15),.085,.07,.4,bark,e)
    if lights:
        for i in range(46):
            u=i/46; a=u*6.283*5; r=(.62*(1-u)**.85+.05)*.93; ball((r*math.cos(a),r*math.sin(a),.32+1.38*u-.2*r),.028,bulbs[i%4],e,seg=8)
        st=mat('star',(255,214,90),.3,emit=6); 
        for k in range(5): cone((.06*math.sin(k*1.2566),0,1.82+.06*math.cos(k*1.2566)),.035,.002,.13,st,e,rot=(0,k*1.2566,0),seg=6)
TREES=[(1.6,0),(3.6,0),(7.6,0),(8.6,0),(14.6,0),(15.7,0),(16.3,1.2),(15.2,1.9),(-.4,2.1),(.65,2.9),(-.4,4.4),(-.4,6.6),(.8,7.2),(1.6,6.9),(10.6,7.2),(11.5,7),(16.3,6.9),(16.4,4),(-.6,-.1),(12.6,-.4),(5.9,-.6)]
for i,t in enumerate(TREES): tree(*t,1.0,lights=t in[(.65,2.9),(8.6,0),(15.2,1.9),(11.5,7)])
# candy lamps along the path
red=mat('red',(200,30,38),.7,bump=.4,bscale=70,sheen=.4); cw=mat('cwhite',(248,244,240),.25,coat=1); cr=mat('cred',(214,24,34),.25,coat=1); lamp=mat('lampg',(255,186,90),.4,emit=9); iron=mat('iron2',(36,38,48),.5,metal=.6)
def cane(gx,gy,s=1,fl=1):
    e=empty(G(gx,gy,H(gx,gy)-.03),None,s); P=[V((0,0,0)),V((0,0,.35)),V((0,0,.7)),V((0,0,.95)),V((fl*.06,0,1.1)),V((fl*.2,0,1.14)),V((fl*.32,0,1.05)),V((fl*.34,0,.92))]
    L=[P[0].lerp(P[3],i/14) for i in range(14)]+[V((fl*.17-fl*.17*math.cos(a),0,.95+.17*math.sin(a))) for a in [i*math.pi/9 for i in range(10)]]
    for i in range(len(L)-1): tube([L[i],L[i+1]],.052,cr if i%2 else cw,e)
    t=V((fl*.34,-.0,.78)); cone(t+V((0,0,.1)),.1,.03,.08,iron,e,seg=8); ball(t,(.07,.07,.09),lamp,e); cone(t-V((0,0,.1)),.06,.07,.03,iron,e,seg=8)
    light('POINT',G(gx+fl*.34*s,gy,.7*s)+V((0,-.12,0)),16,(1,.62,.28),.08)
for a in[(3.9,1.95,-1),(6.1,3.6,-1),(7.9,3.95,1),(10.2,1.05,1),(10.95,4.2,1),(1.2,1.95,1)]: cane(a[0],a[1],.92,a[2])
# workshop
hs=empty(G(14.55,5.35,.02),None,1.14); 
bm_=bpy.data.materials.new('brick'); bm_.use_nodes=True; N=bm_.node_tree.nodes; Lk=bm_.node_tree.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED'); br=N.new('ShaderNodeTexBrick'); tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(math.pi/2,0,0); Lk.new(tc.outputs['Object'],mp.inputs[0]); Lk.new(mp.outputs[0],br.inputs['Vector'])
br.inputs['Color1'].default_value=(.30,.065,.045,1); br.inputs['Color2'].default_value=(.42,.11,.07,1); br.inputs['Mortar'].default_value=(.45,.38,.36,1); br.inputs['Scale'].default_value=7; br.inputs['Mortar Size'].default_value=.018; Lk.new(br.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.85
bu=N.new('ShaderNodeBump'); bu.inputs['Distance'].default_value=.02; bu.invert=True; Lk.new(br.outputs['Fac' if 'Fac' in br.outputs else 1],bu.inputs['Height']); Lk.new(bu.outputs[0],b.inputs['Normal'])
timb=mat('timb',(96,58,36),.7,bump=.6,bscale=12,var=.25); glow=mat('win',(255,176,70),.5,emit=6); snowr=mat('snowr',(240,245,253),.7,bump=.6,bscale=5,sss=.1); grn=mat('elfg2',(30,110,56),.6)
bw,bd,bh=2.1,1.5,1.05
box((0,0,bh/2),(bw,bd,bh),bm_,hs,bev=.01); 
for x in(-1,1): box((x*bw/2,-bd/2,bh/2),(.12,.12,bh),timb,hs)
def gab(bm):
    pts=[(-bw/2,bh),(bw/2,bh),(0,bh+.95)]; a=[bm.verts.new((x,-bd/2,z)) for x,z in pts]; c=[bm.verts.new((x,bd/2,z)) for x,z in pts]; bm.faces.new(a); bm.faces.new(c[::-1])
link(mkbm(gab),'gab',bm_,hs,smooth=False)
ang=math.atan2(.95,bw/2); sl=math.hypot(.95,bw/2)+.28
for x in(-1,1):
    m=V((x*(bw/4+.09),0,bh+.95/2-.02)); box(m,(sl,bd+.35,.07),timb,hs,rot=(0,x*ang,0),bev=.02)
    s=box(m+V((x*math.sin(ang)*.1,-.0,math.cos(ang)*.1)),(sl+.05,bd+.42,.17),snowr,hs,rot=(0,x*ang,0),bev=.08,seg=5)
tube([V((0,-bd/2-.2,bh+1.06)),V((0,0,bh+1.08)),V((0,bd/2+.2,bh+1.06))],.12,snowr,hs)
# eave lights + icicles on the gable
for x in(-1,1):
    for i in range(12):
        t=(i+.5)/12; q=V((x*(bw/2+.2)*(1-t),-bd/2-.2,bh-.17+1.14*t)); ball(q,.035,bulbs[i%4],hs,seg=10)
        if i%2: cone(q+V((x*.03,-.01,-.09)),.022,.001,.14,mat('ice',(150,215,250),.08,coat=1,emit=.25),hs,rot=(math.pi,0,0),seg=8)
F=-bd/2
box((-.38,F-.03,.36),(.46,.08,.72),timb,hs); box((-.38,F-.07,.36),(.36,.05,.64),mat('door',(150,30,34),.5,coat=.4),hs); ball((-.25,F-.11,.34),.025,mat('gold',(245,190,60),.25,metal=1),hs)
tube([V((-.38+.1*math.cos(a),F-.11,.5+.1*math.sin(a))) for a in [i*math.pi/6 for i in range(12)]],.03,grn,hs,cyc=True); ball((-.38,F-.14,.41),.03,red,hs)
def window(x,z,w,h):
    box((x,F-.02,z),(w,.06,h),glow,hs,bev=0)
    for q,s in[((x,z+h/2),(w+.1,.06)),((x,z-h/2),(w+.14,.07)),((x-w/2,z),(.06,h)),((x+w/2,z),(.06,h)),((x,z),(.03,h)),((x,z),(w,.03))]: box((q[0],F-.06,q[1]),(s[0],.06,s[1]),timb,hs,bev=.008)
    box((x,F-.1,z-h/2+.05),(w+.1,.12,.05),snowr,hs,bev=.02)
window(.42,.52,.56,.46); window(0,1.36,.34,.32)
ch=box((.6,.25,1.95),(.34,.34,.9),bm_,hs,bev=.01); box((.6,.25,2.4),(.44,.44,.1),timb,hs); box((.6,.25,2.48),(.42,.42,.12),snowr,hs,bev=.05)
light('POINT',G(14.5,6.6,.6),40,(1,.6,.25),.2)
# presents
PC=[((198,34,44),(250,214,90)),((40,120,200),(245,245,250)),((36,140,72),(214,36,44)),((140,70,180),(250,214,90))]
for i,(gx,gy,s) in enumerate([(12.95,7.05,.34),(13.5,7.25,.28),(15.6,6.9,.36),(15.15,7.25,.27),(14.2,7.35,.3)]):
    a,b2=PC[i%4]; e=empty(G(gx,gy,H(gx,gy)),None,1,random.uniform(-.4,.4)); m1=mat('p%d'%i,a,.4,coat=.5); m2=mat('q%d'%i,b2,.3,coat=.5)
    box((0,0,s/2),(s,s,s),m1,e,bev=.015); box((0,0,s/2),(s*1.02,s*.2,s*1.03),m2,e,bev=.004); box((0,0,s/2),(s*.2,s*1.02,s*1.03),m2,e,bev=.004)
    for x in(-1,1): tube([V((0,0,s)),V((x*s*.3,0,s*1.5)),V((x*s*.55,0,s*1.2)),V((0,0,s))],s*.075,m2,e)
# rocks/stump
rk=mat('rock',(104,110,130),.85,bump=1,bscale=8,snow=.5)
for gx,gy,s in[(6.6,2.4,.26),(3.5,3.6,.2),(9.9,6.4,.24),(13.6,3.6,.3),(7.2,7,.2),(3.3,6.7,.22)]:
    ball(G(gx,gy,H(gx,gy)+s*.2),(s,s*.85,s*.75),rk,lump=.5,rot=(0,0,gx),seg=14)
if CH:
    T=lambda gx,gy:G(gx,gy,H(gx,gy))
    elf(T(6,2.95),.98,.3); elf(T(10.45,3.9),.98,-.35); elf(T(3.95,3),.98,.25)
    P=lambda gx,gy:G(gx,gy,-.02)
    imp(P(2.4,1.08),1,.35); imp(P(3.4,.95),1,.35); yeti(P(5.05,3.3),.95,.1); krampus(P(8.0,5.1),1.05,.3); imp(P(9.0,3.3),1,0)
    truck=None
for o in list(bpy.data.objects):
    if o.get('ch'): o.rotation_mode='ZYX'; o.rotation_euler=(-.36,0,o.rotation_euler.z)
if MASKS:   # one flat white silhouette per tree, lamp, rock, present and the workshop; pack3d.py cuts them out of the background so characters can walk behind them
    import json, contextlib
    os.makedirs('out/masks',exist_ok=True); flat=mat('flatmask',(255,255,255),emit=1); M=[]
    def fam(o): return [o]+[q for c in o.children for q in fam(c)]
    for o in list(bpy.data.objects):
        if o.parent is None and (o.type=='EMPTY' or (o.type=='MESH' and o.data.materials and o.data.materials[0].name=='rock')): M.append((o,[q for q in fam(o) if q.type in('MESH','CURVE')]))
    keep=[]; bpy.context.view_layer.update()
    for o in bpy.data.objects: o.hide_render=True
    camera((0,0,0),844/48); world((0,0,0),0)
    for i,(o,fs) in enumerate(M):
        for q in fs: q.hide_render=False
        for q in fs:
            for sl in q.material_slots: sl.material=flat
        render('out/masks/%d.png'%i,W,round(W*390/844),16,True)
        for q in fs: q.hide_render=True
        p=o.matrix_world.translation; keep.append([i,p.x+8-.5,-p.y/K+4.02-.5,o.type])
    json.dump(keep,open('out/masks/list.json','w')); sys.exit()
light('SUN',(0,0,5),2.3,(.98,.86,.86),.07,rot=(math.radians(52),0,math.radians(-46)))
r=light('AREA',(-9,8,9),700,(.42,.58,1),6); aim(r,(0,0,0))
camera((0,0,0),844/48); render(OUT,W,round(W*390/844),S)
