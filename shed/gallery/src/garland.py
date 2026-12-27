# garland.py w|t samples out : the room's garland and bows, from the same branches, glass and light as tree.py
import sys,os
W_=sys.argv[1]=='w';SM_=sys.argv[2];OUT_=sys.argv[3];src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'tree.py')).read();sys.argv=['x',SM_,'100',OUT_]
cut=lambda a,b:src[src.index(a):src.index(b)]
exec(src[:src.index('H,R0,Z0=')]);R=np.random.default_rng(21);u=R.uniform
BO=[bough(.16) for _ in range(5)]
exec(cut('def ico(','used=[]'));exec(cut('bead=withm','g=0;lx=None'));exec(cut('em=mat(','BU=[]'));exec(cut('def area(','area((-2.4'));exec(cut("W=bpy.data.worlds",'bpy.context.view_layer'))
# room picture px -> metres
PM=330.;X0,Y0,WW,HH,Q=(196,104,1608,140,1.8) if W_ else (104,300,892,176,1.6)
A=[(236,701,2),(701,1300,3),(1300,1764,2)] if W_ else [(153,938,3)];AY,SAG=(150,27) if W_ else (354,38);BOW=[236,701,1300,1764] if W_ else [153,938];BS=1. if W_ else 1.3;GR=1. if W_ else 1.18
P3=lambda x,y,d=0:Vector(((x-X0)/PM,d,(Y0+HH-y)/PM))
BU=[]
for a,b,n in A:
    for i in range(n):
        x0,x1=a+(b-a)*i/n,a+(b-a)*(i+1)/n;f=lambda t:P3(x0+(x1-x0)*t,AY+SAG*4*t*(1-t));L_=(x1-x0)/PM*1.04;m=int(L_/.0052)
        for k in range(m):
            t=(k+u(0,1))/m;p=f(t);d=(f(min(1,t+.02))-f(max(0,t-.02))).normalized();q=u(0,2*math.pi);o=Vector((0,-math.cos(q),0))+Vector((-d.z,0,d.x))*math.sin(q);s=1 if x0+x1<2*(X0+WW/2) else -1
            v=(d*s*u(.35,1.)+o*u(.55,1.)+Vector((0,0,-.12))).normalized();M=Matrix.Translation(p+o*.008)@v.to_track_quat('X','Z').to_matrix().to_4x4()@Matrix.Rotation(u(0,6.3),4,'X')@Matrix.Scale(u(.36,.52)*GR,4);ob(BO[R.integers(5)][0],M)
        # glass balls, beads and bulbs on the near side
        nb=max(3,int(L_/.105))
        for k in range(nb):
            t=(k+.5+u(-.18,.18))/nb;r=(.0185 if k%2 else .0235)*GR*u(.94,1.08);p=f(t)+Vector((0,-.052*GR,-.030+u(-.016,.02)));M=Matrix.Translation(p)@Matrix.Rotation(u(-.3,.3),4,'Y')@Matrix.Rotation(u(0,6),4,'Z')@Matrix.Scale(r,4);ob(BM[[0,1,2,4,3,0,5,6,1][(k+i*4+int(a))%9]],M);ob(capm,M)
        lx=None
        for t in np.linspace(.03,.97,2600):
            z=t*L_/.21;p=f(t)+Vector((0,-.066*GR-.004*math.sin(z*5),.034*GR*math.cos(z*2*math.pi)*.8))
            if lx is None or (p-lx).length>.0125:
                lx=p;ob(bead,Matrix.Translation(p)@Matrix.Scale(.68,4))
        nl=int(L_/.062)
        for k in range(nl):
            t=(k+.5+u(-.3,.3))/nl;p=f(t)+Vector((0,-u(.066,.078)*GR,(.034 if k%2 else -.026)*GR+u(-.012,.012)));M=Matrix.Translation(p)@Euler((u(-.6,.6),u(-.6,.6),0)).to_matrix().to_4x4();ob(bm_,M@Matrix.Diagonal((.0043,.0043,.0085,1)));ob(sm,M@Matrix.Translation((0,0,-.011))@Matrix.Diagonal((.004,.004,.0055,1)));BU.append(p)
# velvet bows with a thin gold edge
vel=mat('velvet',(.25,.006,.011),.62,Sheen_Weight=.4,Sheen_Roughness=.35)
def strip_(P,Wd,wr=0):
    V,F,MI=[],[],[];n=len(P);c=13
    for i,(p,w) in enumerate(zip(P,Wd)):
        for j in range(c):
            s=j/(c-1)-.5;V.append(tuple(Vector(p)+Vector(w)*s+Vector((0,-1,0))*wr*math.sin(j*1.9)*max(0,1-2.2*min(i,n-1-i)/n)))
    for i in range(n-1):
        for j in range(c-1):F.append((i*c+j,i*c+j+1,(i+1)*c+j+1,(i+1)*c+j));MI.append(1 if j in(0,c-2) else 0)
    return mesh('rib',V,F,[vel,gold],MI,True)
def bow(p,s):
    B=Matrix.Translation(p+Vector((0,-.105*GR,0)))@Matrix.Scale(s,4);
    def put(m,M):
        o=ob(m,M);mo=o.modifiers.new('s','SOLIDIFY');mo.thickness=.0016
    for k in(-1,1):
        P,Wd=[],[]
        for t in np.linspace(0,1,34):
            q=t*2*math.pi;x=.098*(1-math.cos(q))/2;y=-.034*math.sin(q)*(.5+.5*math.sin(q/2));w=.026+.046*math.sin(q/2)**.8;up=.030*(1-math.cos(q))/2+(.007 if t>.5 else -.004)*math.sin(q/2);P.append((k*x,y,up));Wd.append((k*-.016*math.sin(q/2),0,w))
        put(strip_(P,Wd,.0045),B)
        P,Wd=[],[]
        for t in np.linspace(0,1,26):P.append((k*(.008+.058*t+.006*math.sin(t*5)),-.006-.013*math.sin(t*6.5+k)*t+.01*t,-.006-.118*t));w=.018+.026*t**.7;Wd.append((w,.006*math.sin(t*7),k*-.012*t-.0))
        m=strip_(P,Wd,.004);n=len(P);v=m.vertices  # swallowtail end
        for j in range(13):
            c=1-abs(j/6-1);v[(n-1)*13+j].co.z+=.022*c;v[(n-2)*13+j].co.z+=.012*c
        put(m,B)
    K=withm(ico(1,4),vel)
    for q in K.vertices:q.co.y*=1+.10*math.sin(q.co.x*9)
    ob(K,B@Matrix.Translation((0,-.022,0))@Matrix.Diagonal((.0165,.016,.0215,1)))
for x in BOW:bow(P3(x,AY-2),BS)
# the wall behind only catches shadow
w=ob(mesh('wall',[(-1,.085,-1),(7,.085,-1),(7,.085,2),(-1,.085,2)],[(0,3,2,1)],[mat('fl',(.06,.04,.03),.8)]));w.is_shadow_catcher=True
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));C.objects.link(cam);S.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=WW/PM;cam.location=(WW/PM/2,-4,HH/PM/2);cam.rotation_euler=Euler((math.pi/2,0,0))
S.render.resolution_x=round(WW*Q);S.render.resolution_y=round(HH*Q);cx=WW/PM/2
for q in np.arange(.4,WW/PM,.9):area((q-.5,-2.2,1.9),(q,0,.2),.8,24,(1,.78,.52))
area((cx,-4,.1),(cx,0,.2),1.2,17,(1,.86,.7))
json.dump([[round(X0+p.x*PM),round(Y0+HH-p.z*PM),'w'] for p in BU],open(OUT_+'.json','w'))
exec(src[src.index("S.render.engine='CYCLES'"):])
