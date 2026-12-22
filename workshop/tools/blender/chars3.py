"""Second-round designs, redone one by one with Will (Dec 2026). Each builder takes the pose, so frames are rebuilt rather than rigged."""
from chars2 import *
sin,cos,pi=math.sin,math.cos,math.pi
def donut(p,R,r,m,par,ry=None,rot=(0,0,0),n=48):
    ry=ry or R
    def f(bm):
        rows=[[bm.verts.new(((R+r*cos(b))*cos(a),(ry+r*cos(b))*sin(a),r*sin(b))) for b in [j/14*2*pi for j in range(14)]] for a in [i/n*2*pi for i in range(n)]]
        for i in range(n):
            for j in range(14): bm.faces.new((rows[i][j],rows[(i+1)%n][j],rows[(i+1)%n][(j+1)%14],rows[i][(j+1)%14]))
    o=link(mkbm(f),'donut',m,par); o.location=p; o.rotation_euler=rot; return o
def lathe(prof,m,par,sy=.88,wave=0,k=8,n=96):
    """prof = [(radius,z)...] bottom to top; wave = depth of the pointed hem"""
    def f(bm):
        pr=None
        for q,(r,z) in enumerate(prof):
            rg=[]
            for i in range(n):
                a=i/n*2*pi; w=wave*(1-q/(len(prof)-1))**4*abs(((i/n*k)%1)*2-1); rg.append(bm.verts.new((r*cos(a),r*sy*sin(a),z+w)))
            if pr: [bm.faces.new((pr[i],pr[(i+1)%n],rg[(i+1)%n],rg[i])) for i in range(n)]
            pr=rg
    return link(mkbm(f),'lathe',m,par)
from scipy.interpolate import PchipInterpolator as _pc
class Form:
    """stack of squircle slices: rows of (z, half width, half depth, squareness 2=round..8=box, y shift). .y(x,z) = front surface, for sticking features on"""
    def __init__(s,rows):
        a=list(zip(*rows)); s.z=a[0]; s.f=[_pc(a[0],c) for c in a[1:]]
    def at(s,z): z=min(max(z,s.z[0]),s.z[-1]); return [float(f(z)) for f in s.f]
    def y(s,x,z): rx,ry,n,o=s.at(z); return o-ry*max(0,1-abs(x/rx)**n)**(1/n)
    def mesh(s,m,par,N=96,M=48,wave=0,k=8):
        def f(bm):
            pr=None; Z=[s.z[0]+(s.z[-1]-s.z[0])*j/M for j in range(M+1)]
            for z in Z:
                rx,ry,n,o=s.at(z); rg=[]
                for i in range(N):
                    a=i/N*2*pi; c,q=cos(a),sin(a); u=(z-s.z[0])/(s.z[-1]-s.z[0]); w=wave*(1-u)**5*abs(((i/N*k)%1)*2-1)
                    rg.append(bm.verts.new((rx*math.copysign(abs(c)**(2/n),c),o+ry*math.copysign(abs(q)**(2/n),q),z+w)))
                if pr: [bm.faces.new((pr[i],pr[(i+1)%N],rg[(i+1)%N],rg[i])) for i in range(N)]
                elif not wave: bm.faces.new(rg[::-1])
                pr=rg
            bm.faces.new(pr)
        return link(mkbm(f),'form',m,par)
def patch(F,x0,x1,lo,hi,m,par,off=.006,n=40,k=8):
    """a painted-on shape between two curves, hugging the front of a Form"""
    def f(bm):
        g=[[None]*(k+1) for _ in range(n+1)]
        for i in range(n+1):
            x=x0+(x1-x0)*i/n
            for j in range(k+1): z=lo(x)+(hi(x)-lo(x))*j/k; g[i][j]=bm.verts.new((x,F.y(x,z)-off,z))
        for i in range(n):
            for j in range(k): bm.faces.new((g[i][j],g[i+1][j],g[i+1][j+1],g[i][j+1]))
    return link(mkbm(f),'patch',m,par)
def candy(path,r,par,c1,c2,turns=3.2,bands=2,n=48):
    """barber-pole sweep along a path (list of points); the mesh edges follow the stripes, so they stay crisp"""
    P=[V(p) for p in path]; D=[0]
    for a,b in zip(P,P[1:]): D.append(D[-1]+(b-a).length)
    T=[((P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized()) for i in range(len(P))]; nx=T[0].orthogonal().normalized(); fr=[]
    for t in T: nx=(nx-t*nx.dot(t)).normalized(); fr.append((nx.copy(),t.cross(nx)))
    def f(bm):
        pr=None
        for i,p in enumerate(P):
            q=min(1,min(D[i],D[-1]-D[i])/r); rr=r*math.sqrt(max(0,1-(1-q)**2))*.999+.0005; rg=[bm.verts.new(p+(fr[i][0]*cos(a)+fr[i][1]*sin(a))*rr) for a in [(j/n-D[i]/(2*pi*r)*turns/3)*2*pi for j in range(n)]]
            if pr:
                for j in range(n):
                    fc=bm.faces.new((pr[j],pr[(j+1)%n],rg[(j+1)%n],rg[j])); fc.material_index=int(j/n*bands*2)%2
            pr=rg
    me=mkbm(f); me.materials.append(c1); me.materials.append(c2)
    for q in me.polygons: q.use_smooth=True
    o=bpy.data.objects.new('candy',me); bpy.context.scene.collection.objects.link(o); o.parent=par; return o
def densify(P,n=90):
    """smooth path through a few points"""
    from scipy.interpolate import CubicSpline
    d=[0]
    for a,b in zip(P,P[1:]): d.append(d[-1]+(V(b)-V(a)).length)
    c=CubicSpline(d,[tuple(p) for p in P]); return [V(c(d[-1]*i/n)) for i in range(n+1)]
def disc(p,r,th,par,mats,twist,arms,rot=(0,0,0)):
    """boiled-sweet disc with a swirl; mats alternate around it"""
    N=arms*len(mats)*(60 if arms==1 else 14); M=56
    def f(bm):
        def ring_(k):
            u=k/M; w=1-abs(2*u-1); q=sin(w*pi/2); z=math.copysign(max(0,1-q*q)**.3,.5-u) if 0<k<M else (1 if k==0 else -1)
            return [bm.verts.new((max(q,.004)*cos(a),max(q,.004)*sin(a),z)) for a in [(i/N-twist*q)*2*pi for i in range(N)]]
        R_=[ring_(k) for k in range(M+1)]
        for A,B in zip(R_,R_[1:]):
            for i in range(N): bm.faces.new((A[i],B[i],B[(i+1)%N],A[(i+1)%N])).material_index=int(i/N*arms*len(mats))%len(mats)
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=mkbm(f)
    for m in mats: me.materials.append(m)
    for q in me.polygons: q.use_smooth=True
    o=bpy.data.objects.new('disc',me); bpy.context.scene.collection.objects.link(o); o.parent=par; o.location=p; o.scale=(r,r,th); o.rotation_euler=rot; return o
def pal():
    felt=lambda n,c:mat(n,c,.9,bump=.2,bscale=85,sheen=.7,var=.06)
    return dict(gr=felt('fgreen',(34,122,58)),gr2=felt('fgreen2',(20,80,42)),red=mat('knit3',(196,26,36),.9,bump=.6,bscale=60,sheen=.6),cream=mat('cream3',(248,240,226),.85,bump=.3,bscale=60,sheen=.4),
      hr=mat('hair3',(176,84,34),.5,bump=.3,bscale=26,var=.15),wool=mat('wool3',(247,248,252),.95,bump=1,bscale=34,sheen=.6),lea=mat('lea3',(70,40,26),.45,bump=.3,bscale=40),gold=mat('gold',(245,190,60),.22,metal=1),
      wood=mat('wd3',(150,92,48),.55,bump=.4,bscale=22,var=.25),snow=mat('sb3',(246,250,255),.8,bump=.4,bscale=22,sss=.2,emit=.05),cr=mat('cred',(214,24,34),.15,coat=1),cw=mat('cwhite',(248,244,240),.15,coat=1),
      wt=mat('ew3',(252,252,250),.12,coat=1),pu=mat('ep3',(14,16,18),.05,coat=1),hi=mat('eh3',(255,255,255),.2,emit=2.2),ln=mat('el3',(74,38,24),.6),lf=mat('holly',(26,104,50),.35,coat=.6),br=mat('berry',(214,20,32),.12,coat=1))
def elf3(p=(0,0,0),s=1,rot=0,lv=0,act=0,sway=0,ammo=True,blink=False,spin=0,hair=1):
    """Mouthy, the snowball elf: wide jaw, hat pulled low, cocky grin. lv 0 throws by hand, 1 slingshot, 2 launcher, 3 gatling. act 0 = ready, 1 = just fired. No stand: he stands right on the snow (Will)."""
    e=empty(p,None,s); e['ch']=1; c_=pal(); gr,gr2,red,cream,hr,wool,lea,gold,wood,snow,cr,cw,wt,pu,hi,ln=[c_[k] for k in 'gr gr2 red cream hr wool lea gold wood snow cr cw wt pu hi ln'.split()]
    skin=mat('skin3',(244,188,152),.5,sss=.3); b=empty((0,0,0),e); b.rotation_euler.z=rot
    for x in(-1,1):       # stumpy striped legs, big boots
        for i in range(4): cone((x*.112,0,.115+.034*i),.07,.07,.035,cr if i%2 else cw,b,seg=32)
        Form([(0,.088,.135,2.6,-.05),(.03,.098,.15,2.6,-.055),(.07,.092,.135,2.5,-.045),(.105,.078,.09,2.3,-.01),(.13,.07,.07,2,0)]).mesh(gr2,b).location=(x*.118,0,0); donut((x*.112,0,.122),.066,.021,wool,b,n=24)
        tube([V((x*.12,-.17,.05)),V((x*.125,-.225,.075)),V((x*.125,-.225,.13))],[.05,.034,.014],gr2,b); ball((x*.125,-.222,.145),.026,gold,b,seg=16)
    coat=Form([(.2,.255,.215,2.6,0),(.27,.245,.205,2.7,0),(.36,.225,.19,2.8,0),(.46,.215,.18,3,0),(.54,.19,.16,2.8,0),(.6,.12,.11,2.2,0)]); coat.mesh(gr,b,wave=.05,k=10)
    Form([(.185,.238,.2,2.6,0),(.3,.225,.185,2.7,0)]).mesh(cream,b,wave=.05,k=10)
    Form([(.325,.236,.2,2.75,0),(.335,.243,.206,2.75,0),(.375,.239,.203,2.75,0),(.385,.23,.196,2.75,0)]).mesh(lea,b); box((0,-.208,.355),(.12,.026,.092),gold,b,bev=.012); box((0,-.216,.355),(.07,.026,.046),lea,b,bev=.005)
    donut((0,-.01,.555),.16,.05,red,b,ry=.145,rot=(.05,0,0)); q=.04*sin(sway)      # scarf, one tail flying
    tube([V((-.13,-.12,.54)),V((-.21,-.12,.47)),V((-.29,-.07+q,.42)),V((-.385,-.02+q*2,.43))],[.045,.05,.05,.052],red,b); tube([V((-.345,-.04+q*1.5,.424)),V((-.365,-.03+q*1.7,.427))],.0555,cream,b)
    # the head: narrow brow, enormous jaw
    h=empty((0,-.02,.80),b); h.rotation_euler=(-.02+.03*sin(sway)-.07*act,.04+.03*sin(sway),0)
    F=Form([(-.235,.17,.13,3,-.01),(-.222,.225,.175,3,-.015),(-.19,.275,.212,3,-.02),(-.14,.302,.23,3,-.02),(-.08,.292,.228,2.8,-.015),(-.01,.245,.212,2.6,-.005),(.06,.215,.205,2.5,0),(.14,.208,.202,2.4,0),(.24,.18,.18,2.2,0)]); F.mesh(skin,h)
    ir=mat('ei3',(48,150,84),.15,coat=1)
    for x in(-1,1):
        ex,ez=x*.093,.052; y=F.y(ex,ez)
        if blink: tube([V((ex+d,F.y(ex+d,ez-.01+z)-.005,ez-.01+z)) for d,z in((-.052,-.008),(-.02,-.02),(.02,-.02),(.052,-.008))],[.006,.011,.011,.006],ln,h)
        else:
            ball((ex,y+.006,ez),(.063,.026,.058),wt,h,rot=(0,0,x*.3)); ball((ex+.004,y-.014,ez-.002),(.037,.013,.042),ir,h,rot=(0,0,x*.3)); ball((ex+.004,y-.0195,ez),(.0245,.011,.031),pu,h,rot=(0,0,x*.3)); ball((ex-.011,y-.03,ez+.016),(.012,.005,.013),hi,h,seg=14); ball((ex+.017,y-.027,ez-.018),(.006,.003,.007),hi,h,seg=10)
        up=.010 if x>0 else -.006
        tube([V((x*(.093+d),F.y(x*(.093+d),.112+z+up)-.02,.112+z+up)) for d,z in((-.066,-.016 if x<0 else 0),(-.01,.006),(.066,.006))],[.016,.021,.011],hr,h)
        Q=[V((x*.205,.03,.0)),V((x*.30,.04,.03)),V((x*.40,.055,.075)),V((x*.50,.075,.15))]; ea=tube(Q,[.055,.072,.05,.004],skin,h); tube([V((v.x,v.y-.045+.014*i,v.z)) for i,v in enumerate(Q[:3])],[.004,.034,.016],mat('er3',(226,140,112),.6,sss=.2),h)
        Form([(-.06,.012,.03,2.6,0),(.0,.03,.055,3,0),(.13,.034,.065,3,0)]).mesh(hr,h).location=(x*.222,-.075,.0)     # sideburns
        for fx,fz in((.175,-.045),(.205,-.052),(.187,-.068)): ball((x*fx,F.y(x*fx,fz)-.001,fz),(.0075,.004,.0075),mat('fr3',(206,126,90),.8),h,seg=8)
    ball((.004,F.y(0,-.015)-.025,-.018),(.074,.062,.056),mat('ns3',(236,148,118),.42,sss=.35),h)
    # lopsided toothy grin
    lo=lambda x:-.160+1.9*(x-.02)**2+.10*x*(x>0); hi_=lambda x:-.096+.9*(x-.02)**2+.14*x; X0,X1=-.112,.150
    end=lambda f,g:lambda x:(f(x)+g(x))/2+(f(x)-g(x))/2*min(1,(min(x-X0,X1-x)/.05+.0))**.6 if X0<x<X1 else (f(x)+g(x))/2
    A,B=end(lo,hi_),end(hi_,lo); patch(F,X0,X1,A,B,mat('th3',(252,249,240),.2,coat=1),h,off=.007)
    xs=[X0+(X1-X0)*i/24 for i in range(25)]; tube([V((x,F.y(x,B(x))-.007,B(x))) for x in xs],.008,ln,h); tube([V((x,F.y(x,A(x))-.007,A(x))) for x in xs],.008,ln,h)
    for x in(-.052,-.004,.046,.095): tube([V((x,F.y(x,A(x))-.0085,A(x))),V((x,F.y(x,B(x))-.0085,B(x)))],.0042,ln,h)
    tube([V((X1-.004,F.y(X1-.004,B(X1)+.02)-.003,B(X1)-.02)),V((X1+.012,F.y(X1+.012,B(X1))-.003,B(X1)+.004)),V((X1+.01,F.y(X1+.01,B(X1)+.03)-.003,B(X1)+.03))],[.004,.008,.004],ln,h)
    Form([(-.12,.17,.10,2.4,0),(.06,.21,.13,2.4,0),(.15,.2,.13,2.3,0)]).mesh(hr,h).location=(0,.10,0)
    # hat pulled down to the brows
    H=empty((0,.0,.155),h); H.rotation_euler=(-.10,.04,0); w=.03*sin(sway+1)
    Form([(-.055,.226,.222,2.5,0),(-.045,.25,.245,2.5,0),(0,.268,.262,2.5,0),(.045,.25,.245,2.5,0),(.055,.226,.222,2.5,0)]).mesh(wool,H,N=128)
    tube([V((0,0,.02)),V((0,.0,.13)),V((-.005,.01,.24)),V((.05,.02,.345)),V((.17+w,.01,.36)),V((.275+w,-.01,.25)),V((.29+w,-.015,.17))],[.235,.232,.19,.13,.085,.05,.03],gr,H); ball((.292+w,-.018,.125),.068,wool,H,lump=.1)
    for a in(-.95,.75): c=V((-.14,-.262,.0)); tube([c,c+V((sin(a)*.055,-.008,cos(a)*.04)),c+V((sin(a)*.12,.006,cos(a)*.08))],[.013,.034,.003],c_['lf'],H)
    for d,z in((-.017,-.007),(.019,-.003),(0,.026)): ball((-.14+d,-.285,z),.021,c_['br'],H,seg=14)
    if lv>=2:
        gl=mat('lens',(96,190,236),.04,coat=1,emit=.25)
        for x in(-1,1): g=empty((x*.075+.015,-.225,.125),H); g.rotation_euler=(pi/2-.2,0,x*.28); donut((0,0,0),.06,.018,gold,g,n=28); cone((0,0,-.004),.058,.054,.018,gl,g,seg=28)
        box((.015,-.24,.125),(.03,.02,.02),gold,H,bev=.006); donut((0,.0,.115),.23,.015,lea,H,ry=.225)
    def arm(x,el,hd):
        P=[V((x*.13,0,.48)),V((x*.19,-.01,.47)),V(el),V(hd)]; tube([P[0],P[1],P[2],P[2].lerp(P[3],.55),P[3]],[.07,.078,.078,.074,.07],gr,b)
        d=(P[3]-P[2]).normalized(); c=donut(P[3],.06,.032,wool,b,n=24); c.rotation_mode='QUATERNION'; c.rotation_quaternion=d.to_track_quat('Z','Y')
        m=P[3]+d*.075; ball(m,.078,red,b); ball(m+V((-x*.055,-.03,.038)),.033,red,b,seg=14); return m
    sbl=lambda q,r=.08:ball(q,r,snow,b,lump=.10,seg=28)
    if lv<2:
        for q in((-.42,.12,.055),(-.32,.2,.055),(-.44,.24,.05),(-.385,.175,.15)): ball(q,.074,snow,e,lump=.10,seg=24)
    if lv==0:
        if act<.5: arm(-1,(-.31,-.05,.38),(-.30,-.18,.36)); m=arm(1,(.36,-.04,.43),(.44,-.15,.56))
        else: arm(-1,(-.31,.02,.39),(-.35,-.05,.33)); m=arm(1,(.28,-.2,.5),(.14,-.38,.47))
        if ammo and act<.5: sbl(m+V((.014,-.03,.125)),.108)
    if lv==1:
        m=arm(-1,(-.28,-.18,.42),(-.17,-.36,.42)); B=m+V((0,-.02,0)); tube([B+V((0,0,-.12)),B,B+V((0,0,.09))],[.031,.029,.034],wood,b); tips=[]
        for x in(-1,1): tube([B+V((0,0,.075)),B+V((x*.065,0,.12)),B+V((x*.098,0,.19)),B+V((x*.10,0,.245))],[.031,.029,.025,.024],wood,b); tips.append(B+V((x*.10,0,.228))); donut(B+V((x*.10,0,.222)),.025,.0085,cr,b,n=16)
        pq=V((.17,-.33,.53)) if act<.5 else B+V((0,-.07,.22)); arm(1,(.34,-.06,.42),(.30,-.25,.49) if act<.5 else (.31,-.2,.42))
        for t in tips: tube([t,t.lerp(pq,.5),pq],[.013,.011,.013],mat('rub',(150,40,34),.5),b)
        box(pq,(.10,.035,.07),lea,b,bev=.014)
        if ammo and act<.5: sbl(pq+V((0,-.055,.01)),.085)
    if lv>=2:
        k=.10*act; g=empty((.09,-.28+k,.365),b); g.scale=(1.18,)*3; g.rotation_euler=(-.08-.08*act,0,.10); A=lambda q:V(g.location)+g.rotation_euler.to_matrix()@(V(q)*1.18)
        arm(-1,(-.28,-.14,.36),A((-.10,-.08,-.02))); arm(1,(.34,.0,.37),A((.105,.05,-.03)))
        Y=lambda q,r1,r2,l,m,n=32:cone(q,r1,r2,l,m,g,rot=(pi/2,0,0),seg=n)
        box((0,.1,-.02),(.07,.16,.09),wood,g,bev=.025); Y((0,.03,0),.085,.085,.12,gold)
        if lv==2:
            for i in range(6): Y((0,-.05-.045*i,0),.074,.074,.046,cr if i%2==0 else cw)
            Y((0,-.335,0),.074,.115,.07,gold); donut((0,-.37,0),.108,.018,gold,g,rot=(pi/2,0,0)); Y((0,-.374,0),.095,.095,.004,mat('bore',(20,22,30),.8))
            if ammo and act<.5: ball((0,-.365,0),.088,snow,g,lump=.08)
        else:
            sp=empty((0,-.05,0),g); sp.rotation_euler=(pi/2,0,0); r=empty((0,0,0),sp); r.rotation_euler.z=spin
            for i in range(6): a=i/6*2*pi; cone((.078*cos(a),.078*sin(a),.15),.036,.036,.36,cr if i%2 else cw,r,seg=20); donut((.078*cos(a),.078*sin(a),.33),.032,.009,gold,r,n=18); ball((.078*cos(a),.078*sin(a),.325),.027,snow,r,seg=12)
            for z in(.02,.26): donut((0,0,z),.118,.017,gold,r)
        hy,hz=-.07,.09; cone((0,hy,hz),.045,.10,.07,gold,g,seg=32); donut((0,hy,hz+.035),.098,.012,gold,g)
        for q in((-.045,hy-.02,.122),(.045,hy-.02,.122),(0,hy+.045,.122),(0,hy-.005,.155)): ball(q,.044,snow,g,lump=.1,seg=18)
    return e
def robot(p=(0,0,0),s=1,rot=0,lv=0,act=0,sway=0,blink=False):
    """Elf Robot 5000: a tin robot the elves built in the workshop, crushes baddies with candy. lv 0 giant mint, 1 peppermint stick, 2 lollipop, 3 candy cane, each bigger. act 0 = wound up, 1 = slammed down."""
    e=empty(p,None,s); e['ch']=1; c_=pal(); gold,lea,cr,cw,hi,pu=[c_[k] for k in 'gold lea cr cw hi pu'.split()]; b=empty((0,0,0),e); b.rotation_euler.z=rot
    pt=lambda n,c,v=.05:mat(n,c,.32,bump=.05,bscale=9,var=v,coat=.7)      # glossy tin-toy enamel
    G,G2,R,SK,HR,WH,DK,CR_=pt('pg',(28,120,56)),pt('pg2',(18,74,40)),pt('pr',(202,30,38)),mat('tin',(196,204,216),.3,metal=.92,bump=.06,bscale=30,var=.06),mat('brs',(214,150,62),.3,metal=1,bump=.05,bscale=20),pt('pw',(248,244,234),.03),pt('pdk',(40,28,24)),pt('pck',(232,112,92))
    def blk(q,bot,top,h,m,par,rot=(0,0,0),bev=.022):
        """tapered block, q = centre of its base"""
        def f(bm):
            B=[bm.verts.new((x*bot[0]/2,y*bot[1]/2,0)) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]; T=[bm.verts.new((x*top[0]/2,y*top[1]/2,h)) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]
            bm.faces.new(B[::-1]); bm.faces.new(T); [bm.faces.new((B[i],B[(i+1)%4],T[(i+1)%4],T[i])) for i in range(4)]
        o=link(mkbm(f),'blk',m,par,smooth=True); o.location=q; o.rotation_euler=rot; k=o.modifiers.new('b','BEVEL'); k.width=bev; k.segments=3; o.modifiers.new('w','WEIGHTED_NORMAL'); return o
    def bar(a,c,w,m,bev=.02):
        a,c=V(a),V(c); o=blk(a,(w,w),(w*.94,w*.94),(c-a).length,m,b,bev=bev); o.rotation_mode='QUATERNION'; o.rotation_quaternion=(c-a).to_track_quat('Z','Y'); return o
    def prism(pts,d,m,par,y):
        def f(bm):
            A=[bm.verts.new((x,y-d/2,z)) for x,z in pts]; C=[bm.verts.new((x,y+d/2,z)) for x,z in pts]; n=len(pts); bm.faces.new(A); bm.faces.new(C[::-1]); [bm.faces.new((A[i],C[i],C[(i+1)%n],A[(i+1)%n])) for i in range(n)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        o=link(mkbm(f),'prism',m,par,smooth=True); k=o.modifiers.new('b','BEVEL'); k.width=.014; k.segments=3; o.modifiers.new('w','WEIGHTED_NORMAL'); return o
    st=mat('tin2',(120,128,144),.35,metal=.95); rub=mat('bel',(46,48,56),.55,coat=.2); led=mat('led',(20,190,255),.3,emit=1.5); amber=mat('amb',(255,140,10),.3,emit=1.3); redl=mat('redl',(255,16,12),.2,emit=.9,coat=1); glass=mat('scr',(14,20,28),.12,coat=1)
    def rivet(q,par,r=.0125): ball(q,(r,r*.7,r),HR,par,seg=12)
    for x in(-1,1):
        for i in range(4): blk((x*.11,0,.09+.035*i),(.13,.13),(.13,.13),.036,R if i%2 else WH,b,bev=.005)
        blk((x*.118,-.045,0),(.19,.29),(.17,.25),.105,G2,b); blk((x*.118,-.187,.004),(.15,.03),(.15,.03),.04,SK,b,bev=.008)
        for d in(-.055,.055): rivet((x*.118+d,-.183,.072),b,.011)
    sq=1-.05*act
    blk((0,0,.20),(.48,.34),(.36,.27),.36*sq,G,b,bev=.028); blk((0,0,.195),(.50,.36),(.49,.35),.045,WH,b,bev=.012); blk((0,0,.315),(.462,.336),(.446,.326),.062,lea,b,bev=.01); blk((0,-.168,.30),(.12,.03),(.12,.03),.092,gold,b,bev=.01); blk((0,-.178,.323),(.068,.03),(.068,.03),.046,lea,b,bev=.004)
    # chest: brass name plate, rivets, row of lamps; big wind-up key on the back
    pl=empty((0,-.158,.455*sq),b); pl.rotation_euler=(-.095,0,0); blk((0,-.004,-.052),(.262,.024),(.262,.024),.104,HR,pl,bev=.012); blk((0,-.012,-.042),(.238,.02),(.238,.02),.084,glass,pl,bev=.008)
    cu=bpy.data.curves.new('t','FONT'); cu.body='5000'; cu.size=.098; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=.004; cu.offset=.0022; tx=bpy.data.objects.new('t',cu); bpy.context.scene.collection.objects.link(tx); cu.materials.append(amber); tx.parent=pl; tx.location=(0,-.026,0); tx.rotation_euler=(pi/2,0,0)
    for x in(-1,1):
        for z,d in((.255,.215),(.40,.185),(.52,.165)): rivet((x*d,-.168+(z-.25)*.10,z*sq),b)
    for x,m in((-.15,redl),(.15,led)): ball((x,-.172,.268),(.021,.014,.021),m,b,seg=16); donut((x,-.168,.268),.024,.006,HR,b,rot=(pi/2,0,0),n=20)
    ky=empty((0,.17,.44),b); ky.rotation_euler=(0,.5+sway*.5,0); cone((0,.05,0),.022,.022,.12,HR,ky,rot=(pi/2,0,0)); [donut((x*.075,.115,0),.058,.018,HR,ky,rot=(pi/2,0,0),n=28) for x in(-1,1)]
    h=empty((0,-.01,.555*sq+.01),b); h.rotation_euler=(-.02+.02*sin(sway)+.10*act,.03*sin(sway),0)
    blk((0,0,0),(.47,.38),(.455,.37),.44,SK,h,bev=.03); fy=-.19
    # nutcracker jaw: a separate block that drops open on the hit
    j=.045*act; blk((0,fy-.004,-.012-j),(.23,.05),(.23,.05),.10,SK,h,bev=.012)
    blk((0,fy-.012,.088-j*.0),(.25,.03),(.25,.03),.056,DK,h,bev=.008)
    for i in range(5): blk((-.0925+.04625*i,fy-.024,.094),(.042,.02),(.042,.02),.044,WH,h,bev=.006)
    for x in(-1,1):
        blk((x*.137,fy-.002,-.012),(.014,.03),(.014,.03),.10,DK,h,bev=.002)
        blk((x*.108,fy-.002,.200),(.150,.03),(.150,.03),.128,HR,h,bev=.014); blk((x*.108,fy-.010,.210),(.126,.03),(.126,.03),.108,glass,h,bev=.01)
        if blink: blk((x*.108,fy-.02,.255),(.085,.016),(.085,.016),.016,led,h,bev=.004)
        else: blk((x*.108+.004,fy-.02,.226),(.066,.016),(.066,.016),.076,led,h,bev=.012); blk((x*.108-.010,fy-.030,.270),(.024,.008),(.024,.008),.024,hi,h,bev=.004)
        blk((x*.11,fy-.022,.325),(.145,.034),(.145,.034),.036,G2,h,rot=(0,x*(-.20) if x>0 else .20,0),bev=.008)
        ball((x*.180,fy-.004,.148),(.034,.02,.034),redl,h,seg=20); donut((x*.180,fy-.002,.148),.037,.009,HR,h,rot=(pi/2,0,0),n=24)
        for z in(.035,.375): rivet((x*.205,fy-.002,z),h)
        cone((x*.137,fy-.012,.045-j*.5),.02,.02,.03,HR,h,rot=(pi/2,0,0),seg=6,smooth=False)
        cone((x*.25,.045,.225),.075,.062,.06,HR,h,rot=(0,x*pi/2,0),seg=6,smooth=False)
        prism([(x*.23,.165),(x*.34,.20),(x*.47,.335),(x*.36,.31),(x*.23,.275)],.07,SK,h,.045); prism([(x*.255,.19),(x*.335,.215),(x*.405,.285),(x*.34,.275),(x*.255,.25)],.03,CR_,h,.018)
    cone((0,fy-.03,.195),.038,.034,.05,HR,h,rot=(pi/2,0,0),seg=6,smooth=False); blk((0,.186,.10),(.30,.03),(.30,.03),.24,st,h,bev=.01)     # hex-bolt nose, back panel
    for i in range(4): blk((0,.20,.13+.05*i),(.24,.02),(.24,.02),.018,rub,h,bev=.004)
    H=empty((0,0,.40),h); w=.04*sin(sway+1)
    blk((0,0,-.03),(.55,.46),(.55,.46),.105,WH,H,bev=.026); blk((0,0,.06),(.47,.38),(.33,.28),.23,G,H,bev=.026)
    a1=empty((.02,0,.275),H); a1.rotation_euler=(0,.62+w,0); blk((0,0,-.05),(.31,.265),(.215,.19),.23,G,a1,bev=.024); a2=empty((.0,0,.17),a1); a2.rotation_euler=(0,1.05+w,0); blk((0,0,-.05),(.20,.18),(.12,.11),.22,G,a2,bev=.02); cone((0,0,.18),.05,.05,.05,HR,a2,seg=24); ball((0,0,.245),(.062,.062,.068),redl,a2)
    prism([(-.225,.0),(-.185,.05),(-.115,.045),(-.13,.005),(-.18,-.02)],.03,c_['lf'],H,-.235); prism([(-.055,.055),(-.095,.05),(-.115,.012),(-.075,-.005),(-.045,.02)],.03,c_['lf'],H,-.235)
    for d,z in((-.018,.0),(.02,.004),(.0,.034)): blk((-.115+d,-.25,z-.01),(.032,.03),(.032,.03),.03,cr,H,bev=.009)
    def arm(x,el,hd,g=.135):
        A0=V((x*.17,0,.47*sq)); ball(A0+V((x*.045,0,.0)),.085,SK,b); L_=densify([A0+V((x*.05,0,0)),A0.lerp(V(el),.6)+V((x*.03,0,-.01)),V(el)],7)      # ball shoulder, bellows
        tube(L_,.042,rub,b)
        for i,p0 in enumerate(L_[1:-1]):
            q_=donut(p0,.048,.015,rub if i%2 else st,b,n=22); q_.rotation_mode='QUATERNION'; q_.rotation_quaternion=(L_[i+2]-L_[i]).to_track_quat('Z','Y')
        d=(V(hd)-V(el)).normalized(); bar(V(el)-d*.045,hd,.118,G); bar(V(hd)-d*.02,V(hd)+d*.035,.15,WH,.012); m=V(hd)+d*.09; o=bar(m-d*.062,m+d*.07,g,R,.024); return m
    def hold(m,d):   # the weapon's own axis: z runs up the handle
        w_=empty(m,b); w_.rotation_mode='QUATERNION'; w_.rotation_quaternion=V(d).to_track_quat('Z','Y'); return w_
    arm(-1,(-.32,.0,.36),(-.25,-.13,.30))        # fist on hip
    pk=mat('cpink',(255,128,170),.15,coat=1); cg=mat('cgreen',(34,150,72),.15,coat=1)
    g_=(.135,.185,.135,.235)[lv]      # his mitten wraps whatever he's holding
    if act<.5: m=arm(1,(.36,-.02,.44),(.41,-.16,.55),g_); d=V((.20,.04,1))
    else: m=arm(1,(.30,-.2,.44),(.24,-.36,.36),g_); d=V((-.05,-1,-.10))
    if lv==0:
        q=m+(V((.02,-.03,.215)) if act<.5 else V((0,-.1,.0))); disc(q,.19,.075,b,[cr,cw],.18,6,rot=(pi/2-.12,.1,.25) if act<.5 else (.1,0,0))
    if lv==1: w_=hold(m,d); candy([V((0,0,-.16+.80*i/90)) for i in range(91)],.075,w_,cr,cw,3.4)
    if lv==2:
        w_=hold(m,d); cone((0,0,.13),.024,.024,.62,cw,w_,seg=24); disc((0,0,.60),.27,.085,w_,[cr,cw,pk,cw],1.15,1,rot=(pi/2,0,.75)); 
        for x in(-1,1): tube([V((0,-.03,.33)),V((x*.07,-.045,.375)),V((x*.115,-.04,.33)),V((x*.06,-.045,.30)),V((0,-.03,.33))],[.012,.026,.03,.024,.012],cg,w_)
        ball((0,-.045,.33),.03,cg,w_)
    if lv==3:
        w_=hold(m,d); L=[V((0,0,-.36)),V((0,0,.1)),V((0,0,.5)),V((0,0,.72)),V((-.05,0,.90)),V((-.19,0,.99)),V((-.335,0,.91)),V((-.385,0,.74)),V((-.385,0,.66))]; candy(densify(L,150),.092,w_,cr,cw,3.6)
        for z in(.115,): donut((0,0,z),.10,.02,gold,w_,n=32)
    return e
