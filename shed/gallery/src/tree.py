import bpy,sys,math,json,numpy as np
from mathutils import Vector,Matrix,Euler
SM=int(sys.argv[1]);PC=int(sys.argv[2]);OUT=sys.argv[3]
R=np.random.default_rng(7);u=R.uniform
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;C=S.collection
def mat(n,col,rough=.5,metal=0,**k):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    for a,v in k.items():b.inputs[a.replace('_',' ')].default_value=v
    return m
def mesh(n,v,f,ms,mi=None,smooth=False):
    m=bpy.data.meshes.new(n);m.from_pydata(v,[],f)
    for x in ms:m.materials.append(x)
    if mi is not None:m.polygons.foreach_set('material_index',mi)
    if smooth:m.polygons.foreach_set('use_smooth',[True]*len(f))
    m.update();return m
def ob(m,M=None,n='o'):
    o=bpy.data.objects.new(n,m);C.objects.link(o)
    if M is not None:o.matrix_world=M
    return o
# needles: green that varies by branch and gets lighter at the young tips
nd=mat('needle',(.03,.1,.035),.42,Specular_IOR_Level=.35);t=nd.node_tree;N=t.nodes;b=N['Principled BSDF']
at=N.new('ShaderNodeAttribute');at.attribute_name='tip';rmp=N.new('ShaderNodeValToRGB');rmp.color_ramp.elements[0].color=(.022,.085,.03,1);rmp.color_ramp.elements[1].color=(.15,.36,.085,1)
oi=N.new('ShaderNodeObjectInfo');hs=N.new('ShaderNodeHueSaturation');mr=N.new('ShaderNodeMapRange');mr.inputs['To Min'].default_value=.65;mr.inputs['To Max'].default_value=1.35
L=t.links.new;L(at.outputs['Fac'],rmp.inputs[0]);L(rmp.outputs[0],hs.inputs['Color']);L(oi.outputs['Random'],mr.inputs['Value']);L(mr.outputs[0],hs.inputs['Value']);L(hs.outputs[0],b.inputs['Base Color'])
tr=N.new('ShaderNodeBsdfTranslucent');mx=N.new('ShaderNodeMixShader');mx.inputs[0].default_value=.22;L(hs.outputs[0],tr.inputs[0]);L(b.outputs[0],mx.inputs[1]);L(tr.outputs[0],mx.inputs[2]);L(mx.outputs[0],N['Material Output'].inputs[0])
bark=mat('bark',(.075,.04,.022),.9)
def tube(V,F,MI,T,P,r0,r1,ns=5,mi=1):
    P=np.array(P);n=len(P);o=len(V)
    for i in range(n):
        d=P[min(i+1,n-1)]-P[max(i-1,0)];d=d/np.linalg.norm(d);a=np.cross(d,(0,0,1) if abs(d[2])<.9 else (1,0,0));a/=np.linalg.norm(a);c=np.cross(d,a);r=r0+(r1-r0)*i/(n-1)
        for k in range(ns):q=2*math.pi*k/ns;V.append(P[i]+(a*math.cos(q)+c*math.sin(q))*r);T.append(0)
    for i in range(n-1):
        for k in range(ns):F.append((o+i*ns+k,o+i*ns+(k+1)%ns,o+(i+1)*ns+(k+1)%ns,o+(i+1)*ns+k));MI.append(mi)
def twig(V,F,MI,T,P,dens=950,nl=.021,tip0=0.):
    P=np.array(P);tube(V,F,MI,T,P,.0022,.0011,4);sg=np.linalg.norm(np.diff(P,axis=0),axis=1);cu=np.r_[0,np.cumsum(sg)];Ln=cu[-1]
    for s in np.sort(u(0,Ln,int(Ln*dens))):
        i=min(np.searchsorted(cu,s,'right')-1,len(sg)-1);p=P[i]+(P[i+1]-P[i])*(s-cu[i])/sg[i];d=(P[i+1]-P[i])/sg[i]
        sd=np.cross((0,0,1),d);sd/=np.linalg.norm(sd)+1e-9;up=np.cross(d,sd)
        q=R.normal(math.pi/2,1.15)  # mostly sides and top, few straight down
        o=sd*math.cos(q)+up*math.sin(q);an=u(.65,1.15)*(1-.45*(s/Ln)**4);l=nl*u(.75,1.15)*(1-.3*(s/Ln)**6);dr=d*math.cos(an)+o*math.sin(an);w=np.cross(dr,o+R.normal(0,.35,3));w=w/(np.linalg.norm(w)+1e-9)*.00105
        m=p+dr*l*.55;e=p+dr*l+d*l*.12;k=len(V);V.extend([p-w*.7,p+w*.7,m+w,m-w,e]);tt=min(1,max(0,tip0+.55*(s/Ln)**2+u(-.12,.18)));T.extend([tt*.6,tt*.6,tt,tt,min(1,tt+.12)]);F.append((k,k+1,k+2,k+3));F.append((k+3,k+2,k+4));MI.extend([0,0])
def stem(p0,dirv,ln,droop,n=6,wob=.004):
    P=[];d=np.array(dirv,float);d/=np.linalg.norm(d)
    for t in np.linspace(0,1,n):P.append(np.array(p0)+d*ln*t+np.array((0,0,-droop*ln*t*t))+R.normal(0,wob*t*ln*3,3))
    return P
def bough(ln):
    V,F,MI,T=[],[],[],[];P=[np.array((x*ln,0,-.16*ln*x*x+.05*ln*x**5)) for x in np.linspace(0,1,14)];P=[p+R.normal(0,.0035,3)*(i>0) for i,p in enumerate(P)];tube(V,F,MI,T,P,.0045+.006*ln,.0018,5)
    twig(V,F,MI,T,P[4:],1000,tip0=.15)
    x=.16*ln;side=1
    while x<ln*.965:
        f=x/ln;i=f*13;a=int(i);p=P[a]+(P[min(a+1,13)]-P[a])*(i-a);l2=min(.24,.52*ln)*(1-f)**.62*u(.8,1.12)+.035;an=u(.72,1.0)
        Q=stem(p,(math.cos(an),side*math.sin(an),u(-.05,.22)),l2,u(.1,.32));twig(V,F,MI,T,Q,tip0=.1+.25*f);sd2=1
        for g in np.arange(.22,.9,.17 if l2>.12 else .3):
            if l2<.07:break
            j=g*5;c=int(j);q=Q[c]+(Q[c+1]-Q[c])*(j-c);l3=l2*.5*(1-g)**.6*u(.75,1.15)+.02;a3=an*side+sd2*u(.6,.95);twig(V,F,MI,T,stem(q,(math.cos(a3),math.sin(a3),u(-.12,.25)),l3,u(.05,.3),4),tip0=.18+.25*f);sd2=-sd2
        side=-side;x+=u(.017,.027)
    m=mesh('b',[tuple(v) for v in V],F,[nd,bark],MI);a=m.attributes.new('tip','FLOAT','POINT');a.data.foreach_set('value',np.array(T,np.float32));return m,P
H,R0,Z0=2.0,.62,.40
LEN=[.62,.52,.42,.33,.24,.16];BO={l:[bough(l) for _ in range(3)] for l in LEN}
tk=[];tf=[];tube(tk,tf,[],[],[(0,0,.02),(0,0,.8),(.004,0,1.5),(0,0,H-.03)],.036,.005,10);ob(mesh('trunk',[tuple(v) for v in tk],tf,[bark]))
tips=[];z=Z0;ph=0
prof=lambda h:R0*(1-h)**.92+.045
while z<H-.05:
    h=(z-Z0)/(H-Z0);n=int(round(13-6*h))
    for k in range(n):
        a=ph+2*math.pi*k/n+u(-.17,.17);zz=z+u(-.035,.035);l=prof(h)*u(.84,1.1);b0=min(LEN,key=lambda q:abs(q-l));m,P=BO[b0][R.integers(3)];sc=l/b0;el=math.radians(-6+52*h**1.5+u(-6,6))
        M=Matrix.Translation((0,0,zz))@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(-el,4,'Y')@Matrix.Rotation(u(-.25,.25),4,'X')@Matrix.Scale(sc,4);ob(m,M);tips.append((h,a,[M@Vector(p) for p in P]))
    ph+=2.4;z+=.074-.022*h
for k in range(5):
    m,P=BO[.16][k%3];ob(m,Matrix.Translation((0,0,H-.13+.015*k))@Matrix.Rotation(k*1.3,4,'Z')@Matrix.Rotation(-1.25,4,'Y')@Matrix.Scale(.85,4))
# ---- camera, a little above the tree like the room picture
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));C.objects.link(cam);S.camera=cam;cam.location=(0,-6.4,1.95);cam.rotation_euler=Euler((math.radians(90-8.75),0,0));cam.data.lens=78;cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=30
S.render.resolution_x=840;S.render.resolution_y=1080;S.render.resolution_percentage=PC
def ico(r,sub=3):
    import bmesh;bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=r);m=bpy.data.meshes.new('i');bm.to_mesh(m);bm.free();m.polygons.foreach_set('use_smooth',[True]*len(m.polygons));return m
def withm(m,mt):m=m.copy();m.materials.clear();m.materials.append(mt);return m
gold=mat('gold',(.83,.55,.2),.22,1);ball=ico(1,4)
fin=[mat('red',(.5,.012,.018),.13,.75,Coat_Weight=1.),mat('champ',(.86,.62,.36),.2,1),mat('blue',(.015,.06,.33),.14,.75,Coat_Weight=1.),mat('redm',(.36,.012,.016),.48,.3),mat('gold2',(.85,.5,.1),.12,1),mat('silver',(.75,.77,.8),.1,1),mat('green',(.01,.17,.07),.14,.7,Coat_Weight=1.)]
BM=[withm(ball,f) for f in fin];capm=mesh('cap',[(math.cos(k*math.pi/6)*.32,math.sin(k*math.pi/6)*.32,z) for z in(.93,1.17) for k in range(12)],[(k,(k+1)%12,12+(k+1)%12,12+k) for k in range(12)]+[tuple(range(12,24))],[gold]);hook=mesh('hk',*(lambda V,F:(tube(V,F,[],[],[(0,0,1.15),(.05,0,1.5),(0,0,1.9)],.03,.03,4),([tuple(v) for v in V],F))[1])([],[]),[gold])
used=[]
def pick(n,gap,f0,f1,hm=.95):
    out=[]
    for i in R.permutation(len(tips)*2):
        h,a,P=tips[i%len(tips)]
        if h>hm or math.sin(a)>.35:continue
        p=P[-1].lerp(P[8],u(1-f1,1-f0));q=np.array(p)
        if any(np.linalg.norm(q-w)<max(gap*(1-.45*h),g*.6) for w,g in used):continue
        used.append((q,gap));out.append((p,h))
        if len(out)==n:break
    return out
for i,(p,h) in enumerate(pick(62,.16,.78,.97)):
    r=(.036 if i%3 else .043)*(1-.28*h);M=Matrix.Translation(p-Vector((0,0,r*1.85)))@Matrix.Rotation(u(0,6),4,'Z')@Matrix.Scale(r,4);ob(BM[[0,1,2,3,4,0,5,1,6][i%9]],M);ob(capm,M);ob(hook,M)
# cranberry bead string, winding down the tree and sagging between boughs
bead=withm(ico(.0085,2),mat('bead',(.42,.012,.02),.25,0,Coat_Weight=.8));g=0;lx=None
for s in np.arange(0,1,.00022):
    h=.93*(1-s)**1.0;a=s*2*math.pi*7.2-1;rr=(prof(h)*(.9+.045*math.cos(a*6.5)))*math.cos(math.radians(-6+52*h**1.5));q=Vector((math.cos(a)*rr,math.sin(a)*rr,Z0+h*(H-Z0)+prof(h)*.02+.028*math.cos(a*6.5)))
    if lx is None or (q-lx).length>.0185:
        lx=q
        if q.y<.12:ob(bead,Matrix.Translation(q))
# warm bulbs, real light sources
em=mat('bulb',(1,.8,.5),.3,Emission_Strength=95.);em.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,.56,.2,1);bm_=withm(ico(1,2),em);sock=mat('sock',(.02,.05,.025),.5);sm=withm(ico(1,1),sock);BU=[]
for p,h in pick(300,.066,.3,1.05):
    p=p+Vector((0,-.004,.02));M=Matrix.Translation(p)@Euler((u(-.6,.6),u(-.6,.6),0)).to_matrix().to_4x4();ob(bm_,M@Matrix.Diagonal((.0048,.0048,.0095,1)));ob(sm,M@Matrix.Translation((0,0,-.012))@Matrix.Diagonal((.0045,.0045,.006,1)));BU.append(p)
# star: faceted gold, two sided
sv=[(0,-.026,0),(0,.026,0)]+[(math.sin(i*math.pi/5)*(.098 if i%2==0 else .042),0,math.cos(i*math.pi/5)*(.098 if i%2==0 else .042)) for i in range(10)]
sg=mat('star',(.9,.4,.05),.38,1,Emission_Strength=.22);sg.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,.6,.2,1)
SP=Vector((0,-.01,H+.075));ob(mesh('star',sv,[(0,2+(i+1)%10,2+i) for i in range(10)]+[(1,2+i,2+(i+1)%10) for i in range(10)],[sg]),Matrix.Translation(SP)@Matrix.Rotation(.16,4,'Z'))
# velvet skirt with a fluffy trim
sk,sf=[],[];na,nr=220,26
for j in range(nr):
    f=j/(nr-1)
    for i in range(na):
        a=2*math.pi*i/na;w=math.sin(a*9+1.5*math.sin(a*2))*.6+math.sin(a*17+1)*.25;r=.05+.47*f*(1+.035*w*f);sk.append((math.cos(a)*r,math.sin(a)*r,.012+.13*(1-f)**2.2+.02*(w+.8)*f*(1-.35*f)))
for j in range(nr-1):
    for i in range(na):sf.append((j*na+i,j*na+(i+1)%na,(j+1)*na+(i+1)%na,(j+1)*na+i))
vel=mat('velvet',(.27,.008,.014),.75,Sheen_Weight=1.,Sheen_Roughness=.35);ob(mesh('skirt',sk,sf,[vel],smooth=True))
fur=mat('fur',(.8,.76,.7),.95,Sheen_Weight=.6);fv,ff=[],[]
for i in range(9000):
    a=u(0,2*math.pi);k=int(a/2/math.pi*na)%na;c=np.array(sk[(nr-1)*na+k]);q=u(0,math.pi*2);d=np.array((math.cos(a)*math.cos(q),math.sin(a)*math.cos(q),abs(math.sin(q))))*.022+R.normal(0,.009,3);c=c+(-d*.15);w=R.normal(0,1,3);w=w/np.linalg.norm(w)*.0016;o=len(fv);e=c+d*u(.8,1.35);e[2]=max(e[2],.002);fv.extend([tuple(c-w),tuple(c+w),tuple(e)]);ff.append((o,o+1,o+2))
ob(mesh('fur',fv,ff,[fur]))
# presents
def paper(n,c1,c2,kind,sc):
    m=mat(n,c1,.38,Coat_Weight=.25);t=m.node_tree;N=t.nodes;tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(sc,)*3;t.links.new(tc.outputs['Object'],mp.inputs[0]);mix=N.new('ShaderNodeMix');mix.data_type='RGBA';mix.inputs[6].default_value=(*c1,1);mix.inputs[7].default_value=(*c2,1)
    if kind=='dot':
        x=N.new('ShaderNodeTexVoronoi');x.inputs['Randomness'].default_value=.25;t.links.new(mp.outputs[0],x.inputs['Vector']);g=N.new('ShaderNodeMath');g.operation='LESS_THAN';g.inputs[1].default_value=.2;t.links.new(x.outputs['Distance'],g.inputs[0]);t.links.new(g.outputs[0],mix.inputs[0])
    else:
        x=N.new('ShaderNodeTexWave');x.bands_direction='DIAGONAL' if kind=='dia' else 'X';x.wave_profile='SIN';t.links.new(mp.outputs[0],x.inputs['Vector']);g=N.new('ShaderNodeMath');g.operation='GREATER_THAN';g.inputs[1].default_value=.72;t.links.new(x.outputs['Fac'],g.inputs[0]);t.links.new(g.outputs[0],mix.inputs[0])
    t.links.new(mix.outputs[2],N['Principled BSDF'].inputs['Base Color']);return m
def box(w,d,h,mt,e=.004):
    import bmesh;bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);[setattr(v,'co',Vector((v.co.x*w,v.co.y*d,(v.co.z+.5)*h))) for v in bm.verts];bmesh.ops.bevel(bm,geom=bm.edges[:],offset=e,segments=3,affect='EDGES');m=bpy.data.meshes.new('bx');bm.to_mesh(m);bm.free();m.materials.append(mt);return m
def gift(x,y,w,d,h,a,mt,rb,z=0):
    M=Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,'Z');ob(box(w,d,h,mt),M);k=.024
    ob(box(k,d+.003,h+.003,rb,.001),M@Matrix.Translation((0,0,-.0008)));ob(box(w+.003,k,h+.003,rb,.001),M@Matrix.Translation((0,0,-.0006)))
    v,f=[],[]
    for i in range(9):
        q=i*2*math.pi/8+u(-.15,.15) if i<8 else 0;l=(.062 if i%2 else .05)*u(.9,1.1);up=.45 if i%2 else .95
        if i==8:l,up=.03,2.2
        o=len(v);n=13
        for j in range(n):
            t=j/(n-1);b=math.sin(math.pi*t);rx=l*b**.8;rz=l*(up*(t if t<1 else 1)*.75+.12*math.sin(2*math.pi*t));hw=.011*(.45+.55*b)
            for s_ in(-1,1):v.append((math.cos(q)*rx-math.sin(q)*hw*s_,math.sin(q)*rx+math.cos(q)*hw*s_,h+.003+rz*(1 if t<.5 else 1)))
        for j in range(n-1):f.append((o+2*j,o+2*j+1,o+2*j+3,o+2*j+2))
    ob(mesh('bow',v,f,[rb],smooth=True),M)
sat=lambda n,c:mat(n,c,.3,.15,Sheen_Weight=.5);rR,rG,rW,rB=sat('rr',(.45,.01,.018)),sat('rg',(.75,.46,.13)),sat('rw',(.8,.77,.7)),sat('rb',(.015,.05,.25))
gift(-.33,-.47,.27,.22,.17,.22,paper('p1',(.012,.04,.2),(.75,.52,.18),'dot',26),rG)
gift(.33,-.47,.25,.25,.21,-.3,paper('p2',(.7,.62,.5),(.42,.012,.02),'dia',9),rR)
gift(.0,-.62,.24,.17,.095,.08,paper('p3',(.36,.01,.016),(.8,.7,.55),'dot',34),rW)
gift(-.35,-.46,.15,.13,.085,-.25,paper('p4',(.03,.16,.07),(.75,.5,.2),'x',12),rR,.173)
gift(.57,-.34,.17,.17,.12,.35,paper('p5',(.72,.47,.16),(.82,.6,.28),'x',16),rB)
# floor only catches shadow
fl=ob(mesh('floor',[(-4,-3,0),(4,-3,0),(4,3,0),(-4,3,0)],[(0,1,2,3)],[mat('fl',(.12,.05,.025),.5)]));fl.is_shadow_catcher=True
def area(p,to,sz,pw,col):
    l=bpy.data.lights.new('a','AREA');l.size=sz;l.energy=pw;l.color=col;o=bpy.data.objects.new('a',l);C.objects.link(o);o.location=p;o.rotation_euler=(Vector(to)-Vector(p)).to_track_quat('-Z','Y').to_euler()
area((-2.4,-3.0,3.6),(0,0,1),1.4,150,(1,.78,.52));area((3.0,-.6,2.3),(0,0,1),1.6,60,(.5,.68,1));area((-.5,-5.5,1.6),(0,0,.8),2.5,46,(1,.86,.7));area((-1.6,2.2,3.2),(0,0,1.5),1,34,(1,.8,.55))
W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(.34,.27,.2,1);W.node_tree.nodes['Background'].inputs[1].default_value=.16
bpy.context.view_layer.update();from bpy_extras.object_utils import world_to_camera_view as wc
dg=bpy.context.evaluated_depsgraph_get();o=cam.matrix_world.translation;out=[]
for p in BU:
    d=(p-o);hit,loc,*_=S.ray_cast(dg,o,d.normalized(),distance=d.length-.014)
    c=wc(S,cam,p)
    out.append([round(c.x*840),round((1-c.y)*1080),'w'])
c=wc(S,cam,SP);out.append([round(c.x*840),round((1-c.y)*1080),'s']);bs=[wc(S,cam,Vector(q)) for q in((0,0,0),(-.66,0,.4),(.66,0,.4))];json.dump({'b':out,'k':[(q.x*840,(1-q.y)*1080) for q in bs]},open(OUT+'.json','w'));print(len(out),'visible bulbs',json.load(open(OUT+'.json'))['k'])
S.render.engine='CYCLES';cy=S.cycles;cy.device='CPU';cy.samples=SM;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.02;cy.use_denoising=True;cy.max_bounces=6;cy.sample_clamp_indirect=4;S.render.film_transparent=True;S.render.threads_mode='AUTO'
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.15
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.filepath=OUT+'.png';bpy.ops.render.render(write_still=True)
