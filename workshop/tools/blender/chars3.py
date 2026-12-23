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
def candy(path,r,par,c1,c2,turns=3.2,bands=2,n=48,rings=0):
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
                    fc=bm.faces.new((pr[j],pr[(j+1)%n],rg[(j+1)%n],rg[j])); fc.material_index=int(D[i]/rings)%2 if rings else int(j/n*bands*2)%2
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
def grip(par,r_,glove,tips,k=1,z=0,back=0):
    """closed hand around a rod of radius r_ running along par's z axis: palm behind, four fingers wrapped over the front, thumb across"""
    h=empty((0,0,z),par,k); h.rotation_euler.z=back; R=r_/k
    ball((0,R+.030,0),(.062,.046,.070),glove,h)
    for i in range(4):
        zz=-.054+.036*i; P=[V((cos(a)*(R+.017),sin(a)*(R+.017),zz)) for a in [pi*(.36-.27*q) for q in range(6)]]
        tube(P[:4],[.024,.0235,.022,.021],glove,h); tube(P[3:],[.018,.0175,.015],tips,h); ball(P[-1],.0155,tips,h,seg=12)
    tube([V((-R-.02,R+.01,.045)),V((-R-.022,-R*.6,.070)),V((-.006,-R-.022,.080))],[.026,.024,.018],glove,h); return h
def pal():
    felt=lambda n,c:mat(n,c,.9,bump=.2,bscale=85,sheen=.7,var=.06)
    return dict(gr=felt('fgreen',(34,122,58)),gr2=felt('fgreen2',(20,80,42)),red=mat('knit3',(196,26,36),.9,bump=.6,bscale=60,sheen=.6),cream=mat('cream3',(248,240,226),.85,bump=.3,bscale=60,sheen=.4),
      hr=mat('hair3',(176,84,34),.5,bump=.3,bscale=26,var=.15),wool=mat('wool3',(247,248,252),.95,bump=1,bscale=34,sheen=.6),lea=mat('lea3',(70,40,26),.45,bump=.3,bscale=40),gold=mat('gold',(245,190,60),.22,metal=1),
      wood=mat('wd3',(150,92,48),.55,bump=.4,bscale=22,var=.25),snow=mat('sb3',(246,250,255),.8,bump=.4,bscale=22,sss=.2,emit=.05),cr=mat('cred',(214,24,34),.15,coat=1),cw=mat('cwhite',(248,244,240),.15,coat=1),
      wt=mat('ew3',(252,252,250),.12,coat=1),pu=mat('ep3',(14,16,18),.05,coat=1),hi=mat('eh3',(255,255,255),.2,emit=2.2),ln=mat('el3',(74,38,24),.6),lf=mat('holly',(26,104,50),.35,coat=.6),br=mat('berry',(214,20,32),.12,coat=1))
def elf3(p=(0,0,0),s=1,rot=0,lv=0,act=0,sway=0,ammo=True,blink=False,spin=0,hair=1,mouth=None):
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
    if mouth=='o':        # shocked: a big round open mouth
        c0,rx,rz=.0,.092,.082; cm=-.135; q=lambda x:max(0,1-((x-c0)/rx)**2)**.5*rz; patch(F,c0-rx,c0+rx,lambda x:cm-q(x),lambda x:cm+q(x),mat('mo3',(74,18,24),.6),h,off=.006); r2=.055; q2=lambda x:max(0,1-(x/r2)**2)**.5*.03; patch(F,-r2,r2,lambda x:cm-.045-q2(x),lambda x:cm-.045+q2(x),mat('tg3',(214,84,92),.45),h,off=.012); tube([V((c0+rx*cos(a),F.y(c0+rx*cos(a),cm+rz*sin(a))-.008,cm+rz*sin(a))) for a in [i*pi/12 for i in range(24)]],.010,mat('lp3',(206,110,92),.5),h,cyc=True)
    else:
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
    L=lambda a,c:tuple(V(a).lerp(V(c),act))      # arms travel all the way from ready to fired
    sbl=lambda q,r=.08:ball(q,r,snow,b,lump=.10,seg=28)
    if lv<2:
        for q in((-.42,.12,.055),(-.32,.2,.055),(-.44,.24,.05),(-.385,.175,.15)): ball(q,.074,snow,e,lump=.10,seg=24)
    if lv==0:
        arm(-1,L((-.31,-.05,.38),(-.31,.02,.39)),L((-.30,-.18,.36),(-.35,-.05,.33))); m=arm(1,L((.36,-.04,.43),(.28,-.2,.5)),L((.44,-.15,.56),(.14,-.38,.47)))
        if ammo and act<.5: sbl(m+V((.014,-.03,.125)),.108)
    if lv==1:
        m=arm(-1,(-.28,-.18,.42),(-.17,-.36,.42)); B=m+V((0,-.02,0)); tube([B+V((0,0,-.12)),B,B+V((0,0,.09))],[.031,.029,.034],wood,b); tips=[]
        for x in(-1,1): tube([B+V((0,0,.075)),B+V((x*.065,0,.12)),B+V((x*.098,0,.19)),B+V((x*.10,0,.245))],[.031,.029,.025,.024],wood,b); tips.append(B+V((x*.10,0,.228))); donut(B+V((x*.10,0,.222)),.025,.0085,cr,b,n=16)
        pq=V(L((.17,-.33,.53),B+V((0,-.07,.22)))); arm(1,(.34,-.06,.42),L((.30,-.25,.49),(.31,-.2,.42)))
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
def robot(p=(0,0,0),s=1,rot=0,lv=0,act=0,sway=0,blink=False,bad=False,spin=.4):
    """Elf Robot 5000: a tin robot the elves built in the workshop, crushes baddies with candy. lv 0 giant mint, 1 peppermint stick, 2 lollipop, 3 candy cane, each bigger. act 0 = wound up, 1 = slammed down.
    bad=True = Elf Robot 5001, the Elfcopter: a stolen copy. The bad elves crossed out the last 0 and wrote a 1 because they think that makes it better."""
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
    if bad:
        G,G2,R,WH=[mat(n,c,.55,bump=.35,bscale=11,var=v,coat=.25) for n,c,v in(('xg',(98,56,140),.25),('xg2',(44,34,58),.3),('xr',(70,66,76),.2),('xw',(168,160,160),.25))]
        SK=mat('xtin',(158,142,132),.5,metal=.8,bump=.5,bscale=12,var=.35); HR=mat('xbr',(160,92,48),.55,metal=.8,bump=.4,bscale=16,var=.3)
    st=mat('tin2',(120,128,144),.35,metal=.95); rub=mat('bel',(46,48,56),.55,coat=.2); led=mat('led',(20,190,255),.3,emit=1.5); amber=mat('amb',(255,140,10),.3,emit=1.3); redl=mat('redl',(255,16,12),.2,emit=.9,coat=1); led=mat('xled',(255,30,16),.3,emit=1.5) if bad else led; glass=mat('scr',(14,20,28),.12,coat=1)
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
    if bad:      # the last 0 crossed out, and a proud, wonky 1
        pt_=mat('xpaint',(255,40,30),.6,emit=.5); [tube([V((.060,-.036,-z_)),V((.086,-.040,0)),V((.114,-.036,z_))],[.007,.010,.007],pt_,pl) for z_ in(-.040,.040)]
        tube([V((.150,-.03,.050)),V((.176,-.036,.078)),V((.172,-.036,.02)),V((.176,-.036,-.066))],[.010,.013,.012,.011],pt_,pl); tube([V((.146,-.034,-.066)),V((.206,-.034,-.062))],.011,pt_,pl)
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
    H=empty((0,0,.40),h); w=.04*sin(sway+1); e['H']=H; e['B']=b; e['r']=(.28,.235)
    blk((0,0,-.03),(.55,.46),(.55,.46),.105,WH,H,bev=.026); blk((0,0,.06),(.47,.38),(.33,.28),.23,G,H,bev=.026)
    if bad:      # rotor bolted through the hat
        cone((0,0,.31),.075,.06,.06,HR,H,seg=6,smooth=False); cone((0,0,.42),.026,.026,.22,st,H,seg=16); rt=empty((0,0,.53),H); rt.rotation_euler=(.05,.04,spin); cone((0,0,0),.075,.075,.06,HR,rt,seg=20); ball((0,0,.035),(.06,.06,.045),redl,rt)
        for i in range(3):
            bl=empty((0,0,0),rt); bl.rotation_euler=(0,0,i*2.0944); q_=empty((0,0,0),bl); q_.rotation_euler=(.30,0,0); box((.36,0,0),(.60,.13,.018),WH,q_,bev=.008); [box((.24+.17*k,0,0),(.07,.134,.022),mat('xhaz',(214,64,40),.5,coat=.3,var=.2),q_,bev=.006) for k in(0,2)]
        for x,z_,a in((-.12,.16,.5),(.13,.12,-.4)): box((x,-.170+(z_-.06)*.21,z_),(.13,.012,.045),mat('tape',(150,154,160),.5,metal=.3),H,rot=(-.21,a,0),bev=.003)
    else:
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
    if bad:      # flying: arms out for balance, a lump of coal ready to drop
        arm(-1,(-.34,.02,.40),(-.44,-.10,.30)); m=arm(1,(.34,-.02,.44),(.44,-.12,.40)); k=ball(m+V((.01,-.06,.085)),.10,mat('coalk',(26,26,32),.32,bump=1,bscale=9,var=.5,coat=.3),b,lump=.6,seg=9)
        for q_ in k.data.polygons: q_.use_smooth=False
        return e
    arm(-1,(-.32,.0,.36),(-.25,-.13,.30))        # fist on hip
    pk=mat('cpink',(255,128,170),.15,coat=1); cg=mat('cgreen',(34,150,72),.15,coat=1)
    g_=(.135,.185,.135,.235)[lv]      # his mitten wraps whatever he's holding
    mx=lambda a,c:V(a).lerp(V(c),act)
    m=arm(1,mx((.36,-.02,.44),(.30,-.2,.40)),mx((.41,-.16,.55),(.22,-.37,.33)),g_); d=mx((.20,.04,1),(-.05,-1,-.26))+V((0,-.55,.35))*(1-abs(2*act-1))
    if lv==0:
        q=m+mx((.02,-.03,.215),(0,-.16,-.20)); disc(q,.19,.075,b,[cr,cw],.18,6,rot=mx((pi/2-.12,.1,.25),(.1,0,0)))
    if lv==1: w_=hold(m,d); candy([V((0,0,-.16+.80*i/90)) for i in range(91)],.075,w_,cr,cw,3.4)
    if lv==2:
        w_=hold(m,d); cone((0,0,.13),.024,.024,.62,cw,w_,seg=24); disc((0,0,.60),.27,.085,w_,[cr,cw,pk,cw],1.15,1,rot=(pi/2,0,.75)); 
        for x in(-1,1): tube([V((0,-.03,.33)),V((x*.07,-.045,.375)),V((x*.115,-.04,.33)),V((x*.06,-.045,.30)),V((0,-.03,.33))],[.012,.026,.03,.024,.012],cg,w_)
        ball((0,-.045,.33),.03,cg,w_)
    if lv==3:
        w_=hold(m,d); L=[V((0,0,-.36)),V((0,0,.1)),V((0,0,.5)),V((0,0,.72)),V((-.05,0,.90)),V((-.19,0,.99)),V((-.335,0,.91)),V((-.385,0,.74)),V((-.385,0,.66))]; candy(densify(L,150),.092,w_,cr,cw,3.6)
        for z in(.115,): donut((0,0,z),.10,.02,gold,w_,n=32)
    return e
def flake(p,R,r,m,par,rot=(0,0,0),fancy=1):
    """six-armed snowflake standing in the x-z plane"""
    f=empty(p,par); f.rotation_euler=rot
    for i in range(6):
        a=i*pi/3; d=V((sin(a),0,cos(a))); tube([d*0,d*R*.5,d*R],[r,r*.95,r*.55],m,f)
        for u,l in ((.48,.34),(.74,.24))[:1+fancy]:
            for s in(-1,1): q=V((sin(a+s*pi/3),0,cos(a+s*pi/3))); tube([d*R*u,d*R*u+q*R*l*.5,d*R*u+q*R*l],[r*.8,r*.75,r*.35],m,f)
    ball((0,0,0),(r*2.1,r*1.5,r*2.1),m,f,seg=20); return f
def kin(kind,p=(0,0,0),s=1,rot=0,lv=0,act=0,sway=0,ammo=True,blink=False,look=0,bad=False,ph=None):
    """Mouthy's kin: same skin, ears, eyes, wool, belt and boots, different build. act 0 = ready, 1 = just fired.
    'tall'   Brrrnard, freezes: 0 icicle wand, 1 snowflake staff, 2 snow-globe staff, 3 great crystal staff.
    bad=True on 'tall' = Robin Presents, the burglar who runs off with a present; ph = his walk phase.
    'pointy' Bowregard, long-range archer: 0 wooden bow, 1 candy bow, 2 two arrows at once, 3 golden star bow."""
    T_=kind=='tall'; e=empty(p,None,s); e['ch']=1; c_=pal(); red,cream,wool,lea,gold,wood,cr,cw,wt,pu,hi,ln=[c_[k] for k in 'red cream wool lea gold wood cr cw wt pu hi ln'.split()]
    felt=lambda n,c:mat(n,c,.9,bump=.2,bscale=85,sheen=.7,var=.06)
    if T_: gr,gr2,sc=felt('tb',(48,116,186)),felt('tb2',(26,62,120)),mat('tsc',(236,242,250),.9,bump=.6,bscale=60,sheen=.6); hr=mat('hairT',(226,190,112),.5,bump=.3,bscale=26,var=.12); ic_=(60,150,220)
    else: gr,gr2,sc=felt('pb',(176,28,40)),felt('pb2',(98,16,28)),mat('psc',(40,120,62),.9,bump=.6,bscale=60,sheen=.6); hr=mat('hairP',(70,42,32),.5,bump=.3,bscale=26,var=.15); ic_=(48,150,84)
    if bad: gr,gr2,sc=felt('rb',(226,220,206)),felt('rb2',(34,34,42)),mat('rsc',(148,30,44),.9,bump=.6,bscale=60,sheen=.5); hr=mat('hairR',(46,40,44),.6); wool=mat('rwool',(92,90,100),.95,bump=1,bscale=30,var=.2); red=mat('rmit',(38,38,46),.7,bump=.3,bscale=50); ic_=(196,150,30); blk_=felt('rblk',(36,36,44))
    skin=mat('skin3',(244,188,152),.5,sss=.3); ir=mat('ir'+kind,ic_,.15,coat=1); ice=mat('iceK',(120,205,250),.05,coat=1,emit=.30); b=empty((0,0,0),e); b.rotation_euler.z=rot
    Z0,Z1,bw,hz=(.33,.86,.70,1.135) if T_ else (.27,.69,.80,.925)       # coat bottom / top, width, head height
    lx=.075 if T_ else .09; lr=.045 if T_ else .052; n_=round((Z0+.04-.11)/.036)
    root=b; st=0 if ph is None else sin(ph)
    for x in(-1,1):
        if ph is not None: b=empty((0,0,Z0),root); b.rotation_euler.x=-x*st*.6; b.location.z+=.07*max(0,cos(ph)*x); b=empty((0,0,-Z0),b)
        for i in range(n_): cone((x*lx,0,.115+.036*i),lr,lr,.037,(gr2 if bad else cr) if i%2 else cw,b,seg=28)
        Form([(0,.07,.12,2.6,-.045),(.03,.078,.135,2.6,-.05),(.07,.074,.12,2.5,-.04),(.105,.062,.08,2.3,-.01),(.13,.055,.058,2,0)]).mesh(gr2,b).location=(x*(lx+.006),0,0); donut((x*lx,0,.122),lr*.98,.02,wool,b,n=24)
        L=.04 if T_ else .10; tube([V((x*lx,-.15,.045)),V((x*(lx+.006),-.21-L*.5,.06)),V((x*(lx+.01),-.235-L,.12)),V((x*(lx+.01),-.20-L,.165))],[.042,.03,.018,.01],gr2,b); ball((x*(lx+.01),-.19-L,.17),.022,gold,b,seg=16)
    b=root
    if ph is not None: b=empty((0,0,.045*abs(cos(ph))),root); b.rotation_euler=(.10,.04*cos(ph),.08*st)
    z=lambda u:Z0+(Z1-Z0)*u
    ct=Form([(z(0),.255*bw,.225*bw,2.5,0),(z(.18),.24*bw,.21*bw,2.6,0),(z(.4),.215*bw,.19*bw,2.7,0),(z(.65),.21*bw,.185*bw,2.8,0),(z(.85),.185*bw,.16*bw,2.6,0),(z(1),.10,.095,2.2,0)]).mesh(gr,b,wave=.05 if T_ else .085,k=10 if T_ else 8)
    if bad:
        ct.data.materials.append(blk_)
        for q_ in ct.data.polygons: q_.material_index=int((q_.center.z+.02)/.062)%2      # burglar stripes
    Form([(z(0)-.018,.238*bw,.208*bw,2.5,0),(z(.25),.22*bw,.19*bw,2.6,0)]).mesh(cream,b,wave=.05 if T_ else .085,k=10 if T_ else 8)
    zb=z(.36); f=lambda d,k:(zb+d,.2255*bw*k,.199*bw*k,2.65,0); Form([f(-.032,1.01),f(-.022,1.055),f(.022,1.045),f(.032,.995)]).mesh(lea,b); fy=-.199*bw*1.05-.006; box((0,fy,zb),(.10,.026,.08),gold,b,bev=.011); box((0,fy-.008,zb),(.056,.026,.038),lea,b,bev=.005)
    q=.04*sin(sway); zs=Z1-.035
    if T_:      # long scarf, both ends hanging
        donut((0,-.005,zs),.115,.045,sc,b,ry=.11,rot=(.05,0,0)); 
        for x,l in((-.07,.30),(.0,.20)): tube([V((x,-.115,zs-.01)),V((x-.02,-.165,zs-.10)),V((x-.03+q,-.165,zs-l))],[.034,.04,.042],sc,b); tube([V((x-.028+q*.8,-.165,zs-l+.05)),V((x-.029+q*.9,-.165,zs-l+.03))],.045,gr,b)
    else:       # pointed collar
        for i in range(9): a=i/9*2*pi+.17; tube([V((cos(a)*.07,sin(a)*.065,zs+.03)),V((cos(a)*.15,sin(a)*.135,zs)),V((cos(a)*.225,sin(a)*.205,zs-.075))],[.05,.042,.004],sc,b); 
        donut((0,0,zs+.03),.085,.035,sc,b)
    h=empty((0,-.02,hz),b); h.rotation_euler=(-.02+.03*sin(sway)-.05*act,(-.05 if T_ else .05)+.03*sin(sway),look)
    F=Form([(-.31,.075,.07,2.6,-.035),(-.295,.10,.10,2.7,-.03),(-.25,.132,.13,2.7,-.025),(-.15,.15,.15,2.5,-.012),(0,.155,.16,2.5,0),(.15,.16,.165,2.4,0),(.33,.14,.145,2.2,0)]) if T_ else \
      Form([(-.265,.018,.024,2.2,-.075),(-.245,.045,.05,2.3,-.07),(-.18,.112,.105,2.5,-.05),(-.10,.19,.165,2.5,-.025),(-.02,.245,.2,2.4,-.005),(.04,.24,.205,2.4,0),(.12,.215,.2,2.4,0),(.24,.18,.18,2.2,0)])
    F.mesh(skin,h,M=72); ex0,ez,er=(.071,.058,(.052,.024,.060)) if T_ else (.104,.028,(.064,.024,.044)); tl=0 if T_ else .34
    for x in(-1,1):
        ex=x*ex0; y=F.y(ex,ez); R_=(0,-x*tl,x*.35); on=lambda dx,dz,o:V((ex+dx*cos(tl)-x*0,0,0)) 
        def L2(d,w,o):       # point on the lid line, tilted with the eye
            X=ex+d*cos(tl)+w*x*-sin(tl)*0; Z=ez+w+x*d*sin(tl); return V((X,F.y(X,Z)-o,Z))
        if blink: tube([L2(d,w,.006) for d,w in((-.05,0),(-.02,-.012),(.02,-.012),(.05,0))],[.005,.010,.010,.005],ln,h)
        else:
            ball((ex,y+.006,ez),er,wt,h,rot=R_); k=.036 if T_ else .031; ball((ex+.004,y-.0125,ez-.002),(k,.013,k*1.12),ir,h,rot=(0,0,x*.35)); ball((ex+.004,y-.018,ez),(k*.64,.011,k*.76),pu,h,rot=(0,0,x*.35)); ball((ex-.009,y-.0285,ez+.014),(.011,.005,.012),hi,h,seg=14); ball((ex+.015,y-.0255,ez-.015),(.0055,.003,.006),hi,h,seg=10)
            if T_: ball((ex,y+.003,ez+.030),(.0555,.027,.034),mat('mask',(26,26,32),.8,bump=.3,bscale=60) if bad else skin,h,rot=(-.15,0,x*.35)); tube([L2(d,w,.022) for d,w in((-.05,.008),(-.02,.004),(.02,.004),(.05,.008))],[.004,.007,.007,.004],ln,h)     # heavy, unbothered eyelids
            else: tube([L2(d,w,.018) for d,w in((-.062,.012),(-.025,.040),(.025,.040),(.066,.014))],[.005,.010,.010,.006],ln,h)
        up=(.026 if x>0 else 0) if T_ else 0
        B_=((-.05,.0),(0,.014),(.052,-.004)) if T_ else ((-.075,-.030),(.0,.0),(.075,.022)); zz=ez+(.088 if T_ else .078)
        if not bad: tube([V((x*(ex0+d),F.y(x*(ex0+d),zz+w+up)-.018,zz+w+up)) for d,w in B_],[.011,.0165,.007],hr,h)
        w0=.148 if T_ else .215; Q=[V((x*w0,.03,.0)),V((x*(w0+.09),.04,.015 if T_ else .045)),V((x*(w0+.19),.055,.03 if T_ else .11)),V((x*(w0+(.27 if T_ else .31)),.075,.0 if T_ else .22))]; tube(Q,[.048,.062,.043,.004],skin,h); tube([V((v.x,v.y-.040+.013*i,v.z)) for i,v in enumerate(Q[:3])],[.004,.029,.014],mat('er3',(226,140,112),.6,sss=.2),h)
        if T_: Form([(-.08,.010,.025,2.6,0),(.0,.024,.045,3,0),(.18,.03,.06,3,0)]).mesh(hr,h).location=(x*.152,-.055,.03)
        else: tube([V((x*.20,-.09,.13)),V((x*.232,-.10,.03)),V((x*.215,-.115,-.06)),V((x*.175,-.135,-.12))],[.04,.034,.022,.003],hr,h)
        for fx,fz in() if bad else(((.10,-.055),(.125,-.05),(.114,-.075)) if T_ else ((.15,-.045),(.178,-.04),(.163,-.062))): ball((x*fx,F.y(x*fx,fz)-.001,fz),(.007,.004,.007),mat('fr3',(206,126,90),.8),h,seg=8)
    if bad:      # the mask, tied at the back
        mk=mat('mask',(26,26,32),.8,bump=.3,bscale=60); o_=patch(F,-.154,.154,lambda x:-.012+.030*math.exp(-(x/.035)**2),lambda x:.138-.010*math.exp(-(x/.03)**2),mk,h,off=.0075,n=90,k=36)
        bm=bmesh.new(); bm.from_mesh(o_.data); bmesh.ops.delete(bm,geom=[f_ for f_ in bm.faces if ((abs(f_.calc_center_median().x)-ex0)/.050)**2+((f_.calc_center_median().z-ez)/.040)**2<1],context='FACES'); bm.to_mesh(o_.data); bm.free()
        for x,l in((.03,.16),(-.03,.13)): tube([V((x*.4,.155,.06)),V((x*2,.21,.03)),V((x*3,.235,-.02-l*.6))],[.018,.024,.010],mk,h)
        for x,z_ in((.09,-.12),(.105,-.14),(-.10,-.13),(-.085,-.15),(.07,-.215),(-.05,-.22)): ball((x,F.y(x,z_)+.001,z_),(.006,.003,.006),hr,h,seg=8)
    ns=mat('ns3',(236,148,118),.42,sss=.35)
    if T_: y=F.y(0,-.03); tube([V((0,y+.02,.03)),V((0,y-.035,-.0)),V((.01,y-.095,-.055)),V((.014,y-.10,-.098))],[.026,.036,.046,.036],ns,h)
    else: y=F.y(0,-.04); tube([V((0,y+.02,.015)),V((0,y-.03,-.035)),V((0,y-.085,-.052)),V((0,y-.118,-.032))],[.022,.036,.026,.006],ns,h)
    M=[(-.062,-.158),(-.03,-.176),(.01,-.180),(.05,-.166),(.078,-.138)] if T_ else [(-.075,-.118),(-.035,-.140),(.01,-.143),(.055,-.122),(.092,-.082)]
    g_=lambda x,z,o=.004:V((x,F.y(x,z)-o,z)); tube([g_(*m) for m in M],[.005,.0085,.0095,.0085,.005],ln,h); m=M[-1]; tube([g_(m[0]-.008,m[1]-.016),g_(m[0]+.006,m[1]),g_(m[0]+.004,m[1]+.02)],[.003,.006,.003],ln,h)
    if not T_: cone(g_(.045,-.143,.006),.013,.001,.036,mat('th3',(252,249,240),.2,coat=1),h,rot=(pi,0,0),seg=10)
    # hats cut from the same pattern as Mouthy's
    bz=.215 if T_ else .135; rx,ry,_,_o=F.at(bz); H=empty((0,.0,bz),h); H.rotation_euler=(-.08,-.03 if T_ else .04,0); e['H']=H; e['B']=b; e['r']=(rx+.03,ry+.03); w=.03*sin(sway+1); rx+=.03; ry+=.03
    Form([(-.048,rx-.02,ry-.02,2.4,0),(-.04,rx+.005,ry+.005,2.4,0),(0,rx+.024,ry+.024,2.4,0),(.04,rx+.005,ry+.005,2.4,0),(.048,rx-.02,ry-.02,2.4,0)]).mesh(wool,H,N=128); ball((0,.03,-.05),(rx-.02,ry-.03,.12),hr,H)
    if T_: tube([V((0,0,.02)),V((0,0,.15)),V((-.01,.01,.32)),V((.0,.02,.47)),V((.08+w,.02,.565)),V((.175+w,.0,.50)),V((.20+w,-.01,.40))],[rx,rx*.95,rx*.74,rx*.5,.065,.042,.026],blk_ if bad else gr,H); ball((.202+w,-.012,.355),.058,wool,H,lump=.1)
    else: tube([V((0,0,.02)),V((0,.0,.12)),V((-.03,.02,.24)),V((.03,.04,.34)),V((.14,.05,.33)),V((.25+w,.03,.40)),V((.36+w,.01,.36))],[rx,rx*.93,rx*.66,.105,.075,.045,.018],gr,H); ball((.385+w,.005,.335),.045,wool,H,lump=.1)
    hx=-.10 if T_ else -.13; hy=-ry*math.sqrt(1-(hx/(rx+.02))**2)-.024
    for a in(-.95,.75): c=V((hx,hy,.0)); tube([c,c+V((sin(a)*.05,-.008,cos(a)*.036)),c+V((sin(a)*.105,.006,cos(a)*.07))],[.012,.030,.003],c_['lf'],H)
    for d,zq in((-.015,-.006),(.017,-.003),(0,.023)): ball((hx+d,hy-.022,zq),.0185,c_['br'],H,seg=14)
    sx,sz=.15*bw/.8,Z1-.115; ar=.052 if T_ else .057
    def arm(x,el,hd,hand=True):
        P=[V((x*sx*.6,0,sz+.01)),V((x*sx,-.01,sz)),V(el),V(hd)]; tube([P[0],P[1],P[2],P[2].lerp(P[3],.55),P[3]],[ar,ar*1.08,ar*1.08,ar,ar*.95],gr,b)
        if bad: bpy.data.objects.remove(b.children[-1]); candy(densify(P,60),ar*1.04,b,gr,blk_,rings=.062)
        d=(P[3]-P[2]).normalized(); c=donut(P[3],ar*.85,.026,wool,b,n=24); c.rotation_mode='QUATERNION'; c.rotation_quaternion=d.to_track_quat('Z','Y')
        mt=red if T_ else sc; m=P[3]+d*.062
        if not hand: return P[3]+d*.04
        ball(m,.062,mt,b); ball(m+V((-x*.044,-.024,.03)),.027,mt,b,seg=14); return m
    if bad:      # sack over one shoulder, a present under the other arm
        sk=mat('sack3',(150,108,66),.95,bump=.8,bscale=45,var=.2); m=arm(1,(.26,-.10,.66),(.17,-.20,.80)); arm(-1,(-.25,-.03,.60),(-.20,-.20,.585))
        ball((.19,.28,.64),(.29,.25,.33),sk,b,lump=.22,seg=40); tube([V((.17,.22,.90)),V((.18,.08,.965)),V((.17,-.09,.90)),V((.165,-.20,.815))],[.12,.055,.045,.05],sk,b); donut((.18,.06,.955),.052,.016,mat('rope',(206,176,120),.9),b,rot=(pi/2-.2,0,0),n=22)
        def gift(q,w,m1,m2,rt):
            g=empty(q,b); g.rotation_euler=rt; a_=mat('g'+m1[0],m1[1],.35,coat=.6); b_=mat('g'+m2[0],m2[1],.3,coat=.6); box((0,0,0),(w,)*3,a_,g,bev=.012); box((0,0,0),(w*1.03,w*.22,w*1.03),b_,g,bev=.004); box((0,0,0),(w*.22,w*1.03,w*1.03),b_,g,bev=.004)
            for x in(-1,1): tube([V((0,0,w*.5)),V((x*w*.3,0,w*.95)),V((x*w*.5,0,w*.68)),V((0,0,w*.5))],w*.075,b_,g)
        gift((-.115,-.225,.665),.17,('r',(206,28,40)),('y',(250,210,80)),(.05,.12,.2)); gift((.30,.24,.99),.15,('b',(40,120,206)),('w',(246,246,250)),(.1,.35,.3)); gift((.44,.20,.90),.12,('g',(40,150,74)),('r',(206,28,40)),(-.1,.6,.2))
    elif T_:
        L=lambda a,c:tuple(V(a).lerp(V(c),act)); arm(-1,L((-.25,.0,.60),(-.24,-.08,.66)),L((-.165,-.13,.52),(-.23,-.24,.74)))
        m=arm(1,L((.27,-.03,.60),(.24,-.14,.64)),L((.335,-.17,.68),(.24,-.33,.74)),False); W_=empty(m+V((.01,-.03,0)),b); grip(W_,.028,red,red,1.05,z=-.02,back=.3); W_.rotation_euler=L((.04,.19,0),(.55,.04,0))
        ln_=(0,.62,.62,.62)[lv]; st=wood if lv<3 else mat('silv',(206,218,236),.2,metal=1)
        if lv: candy([V((0,0,-ln_+(ln_+(.36,.36,.40)[lv-1])*i/60)) for i in range(61)],.026,W_,mat('cblue',(60,140,220),.15,coat=1),cw,4) if lv<3 else tube([V((0,0,-ln_)),V((0,0,-.1)),V((0,0,.42))],.028,st,W_)
        if lv==0: cone((0,-.0,-.05),.034,.034,.14,wood,W_,seg=20); donut((0,0,.03),.038,.014,gold,W_,n=24); cone((0,0,.24),.052,.002,.42,ice,W_,seg=7,smooth=False); [cone((x*.035,-.01,.11),.026,.001,.17,ice,W_,rot=(0,x*.3,0),seg=6,smooth=False) for x in(-1,1)]
        if lv==1: donut((0,0,.35),.032,.013,gold,W_,n=24); flake((0,-.0,.52),.17,.019,ice,W_)
        if lv==2:
            donut((0,0,.35),.07,.024,gold,W_,n=32); g=mat('globe',(190,228,250),.02,coat=1); N_=next(n for n in g.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); N_.inputs['Alpha'].default_value=.26; ball((0,0,.53),.185,g,W_,seg=48)
            ball((0,0,.40),(.13,.13,.045),c_['snow'],W_); [cone((0,0,.45+.055*i),.085-.022*i,.012,.085,c_['lf'],W_,seg=20) for i in range(3)]; ball((0,0,.61),.018,gold,W_)
            random.seed(3); [ball((random.uniform(-.12,.12),random.uniform(-.12,.12),.53+random.uniform(-.06,.13)),.0105,hi,W_,seg=8) for i in range(22)]; flake((0,0,.765),.055,.009,ice,W_,fancy=0)
        if lv==3:
            donut((0,0,.41),.045,.018,gold,W_,n=28); cone((0,0,.66),.062,.001,.34,ice,W_,seg=6,smooth=False); cone((0,0,.455),.02,.062,.07,ice,W_,seg=6,smooth=False); flake((0,.02,.62),.285,.024,ice,W_)
            for i in range(5): a=i/5*2*pi+sway; cone((.36*cos(a),.10*sin(a),.62+.05*sin(a*2)),.026,.001,.11,ice,W_,rot=(0,.3*cos(a),0),seg=6,smooth=False)
    else:
        drawn=ammo and act<.5; m=arm(-1,(-.20,-.22,.545),(-.14,-.42,.585)); B0=empty(m+V((0,-.02,0)),b); B0.rotation_euler=(0,-.22,0)
        R_=(.36,.38,.40,.44)[lv]; pts=[V((0,.15,-R_)),V((0,.05,-R_*.72)),V((0,-.03,-R_*.3)),V((0,-.04,0)),V((0,-.03,R_*.3)),V((0,.05,R_*.72)),V((0,.15,R_))]; pts=[V((p.x,p.y+(.05 if drawn and abs(p.z)>R_*.9 else 0),p.z)) for p in pts]
        if lv==0: tube(pts,[.014,.022,.028,.03,.028,.022,.014],wood,B0)
        elif lv<3: candy(densify(pts,110),.030,B0,cr,cw,3.6)
        else: tube(pts,[.014,.026,.034,.036,.034,.026,.014],gold,B0); [ball(q,.026,mat('starg',(255,196,60),.2,emit=1.2),B0,seg=14) for q in(pts[0],pts[-1])]
        tube([V((0,-.04,-.05)),V((0,-.04,.05))],.040,lea,B0); nk=V((0,.235,0)) if drawn else V((0,.15-.02*act,0)); [tube([pts[k]+V((0,.0,0)),pts[k].lerp(nk,.5),nk],.006,cream,B0) for k in(0,-1)]
        bpy.context.view_layer.update(); hand=V(B0.location)+B0.rotation_euler.to_matrix()@V((0,.235,0)); arm(1,(.31,-.13,.565),tuple((hand+V((.068,-.002,-.004))).lerp(V((.25,-.24,.62)),act)))      # elbow out, forearm across the front of the chest
        def arrow(dx,dz):
            a=empty((0,0,0),B0); a.rotation_euler=(dz,0,dx); tube([V((0,.235,0)),V((0,0,0)),V((0,-.20,0))],.0125,cw if lv else wood,a)
            if lv<3: cone((0,-.235,0),.034,.001,.09,cr if lv else mat('stl3',(196,206,222),.18,metal=1),a,rot=(pi/2,0,0),seg=16)
            else:
                g=mat('starg',(255,196,60),.2,emit=1.2); [cone((.034*sin(k*1.2566),-.235,.034*cos(k*1.2566)),.026,.001,.085,g,a,rot=(0,k*1.2566,0),seg=6) for k in range(5)]
            for k in range(3): t=k*2.094; box((.02*sin(t),.195,.02*cos(t)),(.006,.07,.034),red if lv<3 else gold,a,rot=(0,t,0),bev=.002)
        if drawn: [arrow(*q) for q in(((0,0),) if lv<2 else ((0,.10),(0,-.10)))]
        Qv=empty((.13,.17,.60),b); Qv.rotation_euler=(-.15,.45,0); cone((0,0,-.02),.062,.075,.30,lea,Qv,seg=24); donut((0,0,.13),.075,.015,gold,Qv,n=28)
        for x,y in((-.03,-.01),(.03,.0),(.0,.03)): tube([V((x,y,.1)),V((x,y,.17)),V((x,y,.25))],.011,cw,Qv); box((x,y,.25),(.045,.008,.08),red if lv<3 else gold,Qv,bev=.003)
    return e
def fire(p,s,par,n=7,lean=0,seed=0,sway=0):
    """a tuft of cartoon flame, hot in the middle. sway 0..2pi = one flicker loop: every tongue licks up and down in its own rhythm, a wave runs up it and sparks fly off"""
    f=empty(p,par,s); a_=mat('fl_o',(255,62,0),.5,emit=.95); b_=mat('fl_y',(255,150,0),.5,emit=1.15)
    for i in range(n):
        a=i/n*2*pi+seed; r=.055 if i else 0; q=sway*(1+i%2)+i*2.4; h=(.24+.10*((i*3+seed)%4)/3)*(.80+.34*sin(q)); w=lambda t:.075*t*sin(sway*2-t*3.2+i*.5)
        tube([V((r*cos(a),r*sin(a),0)),V((r*1.7*cos(a)+lean*.03+w(.35),r*1.7*sin(a),h*.35)),V((r*1.0*cos(a+.5)+lean*.09+w(.72),r*sin(a+.5),h*.72)),V((r*.5*cos(a+1)+lean*.17+w(1),r*.4*sin(a+1),h))],[.045,.058,.03,.002],a_ if i%2 else b_,f)
    for i in range(2):
        t=(sway/(2*pi)+i*.5+.2)%1; k=.020*sin(pi*min(1,t*1.15)); 
        if k>.004: ball((lean*(.08+.16*t)+.04*sin(t*7+i*3),.0,.22+.26*t),(k,k,k*1.4),b_,f,seg=10)
    ball((0,0,.05),(.075,.075,.08*(1+.10*sin(sway*2))),b_,f,seg=18); return f
def rogue(kind,p=(0,0,0),s=1,rot=0,ph=None,sway=0,ride=False):
    """Elves gone bad: Mouthy's species, scruffy. ph = walk phase in radians (None = standing).
    'naughty' Badmouthy, the Naughty-List Elf (Mouthy's shape): torn purple coat, crooked teeth, sharpened candy cane.  'coal' Burnie (Bowregard's shape): turned to living coal, ember eyes, hat on fire."""
    N_=kind=='naughty'; e=empty(p,None,s); e['ch']=1; c_=pal(); lea,gold,cr,cw,wt,pu,hi,ln=[c_[k] for k in 'lea gold cr cw wt pu hi ln'.split()]
    felt=lambda n,c,v=.14:mat(n,c,.95,bump=.35,bscale=70,sheen=.35,var=v)
    if N_: gr,gr2,wool=felt('nb',(92,52,134)),felt('nb2',(46,36,58)),mat('nwool',(150,146,152),.95,bump=1,bscale=30,sheen=.4,var=.25); skin=mat('nskin3',(218,176,138),.6,sss=.2,var=.10,bscale=14); hr=mat('hairN',(40,36,42),.6,bump=.4,bscale=26); under=mat('nund',(120,112,96),.9,bump=.4,bscale=50,var=.2); s1,s2=mat('ns1',(196,186,70),.7),mat('ns2',(62,54,72),.7); mit=mat('nmit',(120,116,64),.9,bump=.6,bscale=60,var=.2)
    else: gr,gr2,wool=felt('cb',(46,46,54),.3),felt('cb2',(24,24,30),.3),mat('cwool',(74,72,78),.95,bump=1,bscale=30,var=.4); skin=mat('cskin',(128,136,152),.7,var=.22,bscale=9,bump=.75); hr=mat('hairC',(24,22,26),.7); under=mat('cund',(30,28,32),.9); s1,s2=mat('cs1',(168,60,34),.7,var=.3,bscale=18),mat('cs2',(38,36,42),.7); mit=mat('cmit',(40,38,44),.9,bump=.6,bscale=60,var=.3)
    em=mat('emb',(255,70,0),.5,emit=1.2); coal=mat('coalk',(26,26,32),.32,bump=1,bscale=9,var=.5,coat=.3)
    b=empty((0,0,0),e); b.rotation_euler.z=rot; Z0,Z1,bw,hz=(.22,.61,1.0,.81) if N_ else (.21,.53,.76,.70); lx,lr=(.112,.066) if N_ else (.082,.046)
    st=0 if ph is None else sin(ph); up=0 if ph is None else abs(cos(ph))*(.045 if N_ else .07); n_=round((Z0+.04-.11)/.036)
    for x in(-1,1):
        L=empty((x*lx,0,Z0+.05),b); hz_=Z0+.05
        if ride: L.rotation_euler=(-1.15,-x*.55,0)
        elif ph is not None: L.rotation_euler.x=-x*st*(.62 if N_ else .85); L.location.z+=.06*max(0,cos(ph)*x)
        for i in range(n_): cone((0,0,.115+.036*i-hz_),lr*(1.18 if N_ and x>0 and i==0 else 1),lr,.037,s1 if i%2 else s2,L,seg=24)     # one sock falling down
        Form([(0,.076,.125,2.6,-.05),(.03,.086,.14,2.6,-.055),(.07,.08,.125,2.5,-.045),(.105,.068,.085,2.3,-.01),(.13,.06,.062,2,0)]).mesh(gr2,L).location=(x*.006,0,-hz_)
        if N_ and x<0: [ball((-.036+.034*i-.006,-.185+.006*abs(i-1),.04-hz_),(.021,.026,.021),skin,L,seg=12) for i in range(3)]       # toes through the boot
        else: tube([V((0,-.16,.05-hz_)),V((x*.006,-.225,.07-hz_)),V((x*.02,-.235,.12-hz_)),V((x*.045,-.215,.10-hz_))],[.045,.032,.02,.012],gr2,L)
    B=empty((0,0,up),b); B.rotation_euler=(.10 if N_ else .16,(.04 if ph is not None else 0)*(0 if ph is None else cos(ph)),.10*st); z=lambda u:Z0+(Z1-Z0)*u
    C=Form([(z(0),.262*bw,.23*bw,2.6,0),(z(.18),.245*bw,.215*bw,2.7,0),(z(.4),.222*bw,.195*bw,2.8,0),(z(.65),.215*bw,.188*bw,2.8,0),(z(.85),.19*bw,.165*bw,2.6,0),(z(1),.11,.10,2.2,0)]); C.mesh(gr,B,wave=.115,k=7)
    Form([(z(0)-.02,.235*bw,.205*bw,2.5,0),(z(.3),.22*bw,.19*bw,2.6,0)]).mesh(under,B,wave=.06,k=11)
    zb=z(.36); f=lambda d,k:(zb+d,.232*bw*k,.205*bw*k,2.75,0); Form([f(-.028,1.01),f(-.02,1.05),f(.02,1.045),f(.028,1.0)]).mesh(gr2 if N_ else lea,B); y=-.205*bw*1.05-.006
    if N_: tube([V((-.05,y-.004,zb+.01)),V((0,y-.02,zb-.01)),V((.05,y-.004,zb+.012))],.022,gr2,B); tube([V((.01,y-.015,zb)),V((.035,y-.025,zb-.07)),V((.03,y-.02,zb-.13))],[.02,.019,.013],gr2,B)      # rope belt, knotted
    else: box((0,y,zb),(.095,.026,.075),coal,B,bev=.012); box((0,y-.008,zb),(.055,.026,.036),em,B,bev=.006)
    def patch_(x,z_,w,m,r):       # sewn-on patch with stitches
        q=empty((x,C.y(x,z_)-.004,z_),B); q.rotation_euler=(-.1,r,x*1.4); box((0,0,0),(w,.012,w*.9),m,q,bev=.006)
        for i in range(8): a=i/8*2*pi+.39; box((w*.52*max(-1,min(1,1.35*cos(a))),-.008,w*.47*max(-1,min(1,1.35*sin(a)))),(.006,.006,.028),ln if N_ else em,q,rot=(0,-a+pi/2,0),bev=0)
    if N_: patch_(.105,z(.70),.085,mat('pt1',(176,104,44),.95,bump=.6,bscale=60),.2); patch_(-.12,z(.13),.075,mat('pt2',(84,116,70),.95,bump=.6,bscale=60),-.3)
    else:         # glowing cracks burnt into the coat
        for P in (((-.10,.80),(-.06,.70),(-.09,.60),(-.04,.50)),((.11,.22),(.07,.14),(.10,.06)),((.05,.86),(.09,.76),(.07,.66)),((-.13,.25),(-.10,.12))): tube([V((x*bw/.76,C.y(x,z(u))-.001,z(u))) for x,u in P],[.003]+[.0075]*(len(P)-2)+[.002],em,B)
    h=empty((0,-.055 if N_ else -.05,hz),B); h.rotation_euler=(-.10+.03*sin(sway)-(0 if N_ else .06),.07+.04*st,.0)
    if N_: tube([V((.12*cos(a),.105*sin(a)+.02,Z1-.035+.012*sin(3*a))) for a in [i*pi/6 for i in range(12)]],.042,under,B,cyc=True)
    else: donut((0,.0,Z1-.03),.10,.04,wool,B,ry=.09)
    F=Form([(-.235,.17,.13,3,-.01),(-.222,.225,.175,3,-.015),(-.19,.275,.212,3,-.02),(-.14,.302,.23,3,-.02),(-.08,.292,.228,2.8,-.015),(-.01,.245,.212,2.6,-.005),(.06,.215,.205,2.5,0),(.14,.208,.202,2.4,0),(.24,.18,.18,2.2,0)]) if N_ else \
      Form([(-.20,.045,.05,2.3,-.05),(-.17,.11,.105,2.4,-.04),(-.10,.19,.165,2.5,-.02),(-.02,.226,.19,2.5,-.005),(.06,.212,.19,2.4,0),(.15,.19,.185,2.4,0),(.23,.16,.16,2.2,0)])
    F.mesh(skin,h,M=72); ex0,ez=(.092,.052) if N_ else (.092,.018); g_=lambda x,z_,o=.004:V((x,F.y(x,z_)-o,z_))
    eyeb=mat('neye',(248,240,196),.15,coat=1) if N_ else mat('ceye',(255,120,0),.3,emit=1.25); irN=mat('niris',(222,158,20),.15,coat=1); bag=mat('nbag',(150,100,110),.7) 
    for x in(-1,1):
        ex=x*ex0; y=F.y(ex,ez); R_=(0,-x*.20,x*.32)
        if N_:
            ball((ex,y+.008,ez-.030),(.062,.022,.030),bag,h,rot=(0,x*.15,x*.32)); ball((ex,y+.004,ez),(.060,.024,.047 if x<0 else .040),eyeb,h,rot=R_); ball((ex-x*.006,y-.0145,ez-.004),(.029,.012,.031),irN,h,rot=(0,0,x*.3)); ball((ex-x*.006,y-.020,ez-.004),(.014,.0095,.018),pu,h,rot=(0,0,x*.3)); ball((ex-.012,y-.027,ez+.010),(.0075,.004,.008),hi,h,seg=12)
        else: ball((ex,y+.006,ez),(.064,.020,.056),pu,h,rot=R_); ball((ex,y-.004,ez),(.054,.022,.045),eyeb,h,rot=R_); ball((ex-x*.008,y-.022,ez-.002),(.012,.008,.026),pu,h)
        lid=[(-x*.062,-.004),(-x*.02,.034),(x*.02,.050),(x*.064,.046)]; tube([g_(ex+d,ez+w,.018) for d,w in lid],[.006,.011,.011,.006],ln if N_ else pu,h)
        bz=.10 if N_ else .072; tube([g_(x*(ex0-.088),ez+bz-.052,.018),g_(x*(ex0-.01),ez+bz-.008,.022),g_(x*(ex0+.075),ez+bz+.022,.012)],[.022,.024,.008] if N_ else [.016,.018,.005],hr,h)     # scowl
        w0=.215 if N_ else .195; T_=x>0; Q=[V((x*w0,.03,-.01)),V((x*(w0+.10),.04,.02 if N_ else .05)),V((x*(w0+.20),.055,.03 if N_ else .11)),V((x*(w0+.285),.075,(-.02 if T_ else .075) if N_ else .20))]; tube(Q,[.05,.066,.044,.004],skin,h); tube([V((v.x,v.y-.042+.013*i,v.z)) for i,v in enumerate(Q[:3])],[.004,.031,.014],mat('nearin',(186,112,104),.7) if N_ else pu,h) if not(N_ and T_) else None
        if N_ and x<0: donut((x*(w0+.17),.03,.0),.030,.0075,gold,h,rot=(pi/2,.2,.3),n=24)
        for i,(d,l) in enumerate(((.0,.10),(.05,.14),(.10,.09))): tube([V((x*(w0-.02),-.10+d,.13)),V((x*(w0+.025+.01*i),-.11+d,.05)),V((x*(w0+.045-.02*i),-.13+d,.09-l))],[.034,.026,.003],hr,h)      # greasy hair
    ns=mat('nnose',(206,120,96),.5,sss=.3) if N_ else mat('cnose',(92,98,114),.7,var=.25,bump=.6,bscale=12)
    if N_: y=F.y(0,-.03); tube([V((0,y+.02,.03)),V((.012,y-.04,.012)),V((-.008,y-.09,-.03)),V((.0,y-.115,-.072))],[.028,.04,.042,.022],ns,h); ball((.026,y-.095,-.018),.012,ns,h,seg=10)      # crooked, with a wart
    else: y=F.y(0,-.045); tube([V((0,y+.02,-.0)),V((0,y-.045,-.03)),V((0,y-.10,-.036)),V((0,y-.125,-.01))],[.022,.034,.022,.005],ns,h)
    if N_:       # underbite sneer: gappy teeth, one gold
        lo=lambda x:-.186+1.15*(x-.01)**2+.05*x; hi_=lambda x:-.098+.50*(x-.01)**2+.10*x; X0,X1=-.165,.180; end=lambda f,g:lambda x:(f(x)+g(x))/2+(f(x)-g(x))/2*min(1,min(x-X0,X1-x)/.05)**.6 if X0<x<X1 else (f(x)+g(x))/2; A,D=end(lo,hi_),end(hi_,lo)
        patch(F,X0,X1,A,D,mat('nmouth',(44,16,26),.7),h,off=.004); xs=[X0+(X1-X0)*i/30 for i in range(31)]; [tube([g_(x,q(x),.006) for x in xs],.009,ln,h) for q in(A,D)]; tY=mat('nteeth3',(236,222,160),.35,coat=.4); tB=mat('nteeth4',(206,184,112),.4,coat=.3)
        for x,t_,H_,W_,a_,m in((-.122,1,.030,.030,.20,tY),(-.084,1,.044,.034,-.16,tY),(-.045,1,.034,.033,.12,tB),(-.006,1,.050,.036,-.08,tY),(.034,1,.036,.033,.18,gold),(.074,1,.047,.034,-.14,tY),(.114,1,.034,.031,.10,tY),(.146,1,.024,.024,-.2,tB),(-.102,0,.026,.029,-.2,tB),(-.064,0,.034,.031,.16,tY),(-.026,0,.026,.032,-.12,tY),(.014,0,.036,.032,.14,tB),(.054,0,.028,.031,-.18,tY),(.094,0,.032,.030,.1,tY)):
            zt=(D(x)-H_/2+.002) if t_ else (A(x)+H_/2-.002); box(g_(x,zt,.013 if t_ else .009),(W_,.015,H_),m,h,rot=(0,a_,x*1.3),bev=.007)      # crooked, crowded, one gold
        for x,z_ in((.225,-.10),(.24,-.125),(-.22,-.11),(-.235,-.135),(.21,-.14)): ball(g_(x,z_,-.001),(.006,.003,.006),hr,h,seg=8)      # stubble
    else:         # jack-o'-lantern grin with fire behind it
        lo=lambda x:-.128+1.9*x*x; hi_=lambda x:-.080+1.2*x*x; X0,X1=-.12,.12; end=lambda f,g:lambda x:(f(x)+g(x))/2+(f(x)-g(x))/2*min(1,min(x-X0,X1-x)/.05)**.6 if X0<x<X1 else (f(x)+g(x))/2; A,D=end(lo,hi_),end(hi_,lo)
        patch(F,X0,X1,A,D,em,h,off=.004); xs=[X0+(X1-X0)*i/24 for i in range(25)]; [tube([g_(x,q(x),.006) for x in xs],.0075,pu,h) for q in(A,D)]
        for i,x in enumerate((-.075,-.038,0,.038,.075)): top=i%2; H_=.034; zt=(D(x)-H_/2+.004) if top else (A(x)+H_/2-.004); cone(g_(x,zt,.009),.017,.001,H_,pu,h,rot=(pi if top else 0,0,0),seg=8)
        for P in (((-.205,-.01),(-.165,-.045),(-.175,-.085),(-.14,-.12)),((.20,.02),(.165,-.03),(.185,-.07)),((.03,.115),(.012,.085),(.028,.062))): tube([g_(x,z_,.0) for x,z_ in P],[.002]+[.0065]*(len(P)-2)+[.002],em,h)      # he's living coal: the fire shows through the cracks
    bz=.135 if N_ else .125; rx,ry,_,_o=F.at(bz); rx+=.03; ry+=.03; H=empty((0,0,bz),h); H.rotation_euler=(-.10,.12 if N_ else -.05,0); e['H']=H; e['B']=B; e['r']=(rx,ry); e['sw']=float(sway); w=.04*sin(sway+1)-.05*st
    Form([(-.045,rx-.02,ry-.02,2.4,0),(-.037,rx+.005,ry+.005,2.4,0),(0,rx+.022,ry+.022,2.4,0),(.037,rx+.005,ry+.005,2.4,0),(.045,rx-.02,ry-.02,2.4,0)]).mesh(wool,H,N=128); ball((0,.03,-.05),(rx-.02,ry-.03,.12),hr,H)
    if N_:        # crumpled hat flopped to one side, patched
        tube([V((0,0,.02)),V((0,0,.10)),V((-.02,.01,.20)),V((-.13,.02,.255)),V((-.25+w,.0,.20)),V((-.315+w,-.02,.09)),V((-.33+w,-.02,.0))],[rx,rx*.95,rx*.68,.105,.07,.045,.024],gr,H); ball((-.332+w,-.022,-.045),.048,wool,H,lump=.25)
        q=empty((.075,-.185,.135),H); q.rotation_euler=(-.45,.25,.35); box((0,0,0),(.09,.014,.08),mat('pt1',(176,104,44),.95,bump=.6,bscale=60),q,bev=.006); [box((sx*.045,-.009,sz),(.028,.006,.006),ln,q,bev=0) for sx in(-1,1) for sz in(-.022,.012)]
    else:         # hat burnt off at the tip and still burning
        tube([V((0,0,.02)),V((0,0,.11)),V((.0,.02,.21)),V((.04,.04,.29)),V((.10,.05,.335))],[rx,rx*.94,rx*.68,.105,.07],gr,H); fire((.095,.05,.285),.66,H,lean=1.0+(.6 if ph is not None else 0),sway=sway); 
        for x,z_,l in((-.07,.13,.06),(.05,.19,.05),(.11,.10,.05)): ya=-math.sqrt(max(.001,(rx*.93-(z_-.02)*.35)**2-x*x)); tube([V((x,ya-.004,z_)),V((x+.02,ya+.006,z_+l*.5)),V((x-.004,ya+.022,z_+l))],[.002,.008,.002],em,H)
    sx_,sz_=.19*bw,Z1-.11; ar=.062 if N_ else .05
    def arm(x,el,hd,hand=True):
        P=[V((x*sx_*.6,0,sz_+.01)),V((x*sx_,-.01,sz_)),V(el),V(hd)]; tube([P[0],P[1],P[2],P[2].lerp(P[3],.55),P[3]],[ar,ar*1.08,ar*1.08,ar,ar*.98],gr,B)
        d=(P[3]-P[2]).normalized(); c=donut(P[3],ar*.85,.022,wool,B,n=20); c.rotation_mode='QUATERNION'; c.rotation_quaternion=d.to_track_quat('Z','Y'); m=P[3]+d*.065
        if not hand: return P[3]+d*.045
        ball(m,.064,mit,B); ball(m+V((-x*.045,-.024,.03)),.027,mit,B,seg=14)
        if N_: [ball(m+V((.022*(i-1),-.052,-.026)),(.014,.02,.014),skin,B,seg=10) for i in range(3)]      # fingerless gloves
        return m
    q=.10*st
    if N_:
        if ride:      # up on the yeti: both fists on the reins
            for x in(-1,1): m=arm(x,(x*.31,-.10,.40),(x*.20,-.27,.47),False); W_=empty(m,B); W_.rotation_euler=(1.2,0,x*.25); grip(W_,.018,mit,skin,.95)
        else:
            arm(-1,(-.33,-.02+q,.42),(-.32,-.17+q,.36)); m=arm(1,(.33,-.03-q,.44),(.36,-.17-q,.52),False); W_=empty(m+V((.012,-.035,.012)),B); W_.rotation_euler=(.30,.20,0); grip(W_,.034,mit,skin,1.12,back=.35)
            candy(densify([V((.12,0,-.16)),V((.11,0,-.23)),V((.055,0,-.265)),V((.005,0,-.22)),V((0,0,-.11)),V((0,0,.10)),V((0,0,.27))],110),.034,W_,cr,cw,3.4); cone((0,0,.32),.0325,.001,.17,cw,W_,seg=9,smooth=False)      # licked to a point
    else:
        arm(-1,(-.26,-.03+q,.34),(-.29,-.16+q,.30)); m=arm(1,(.27,-.02-q,.37),(.32,-.14-q,.47)); k=ball(m+V((.01,-.02,.115)),.095,coal,B,lump=.6,seg=9)
        for p_ in k.data.polygons: p_.use_smooth=False
        fire(m+V((.01,-.01,.135)),.52,B,n=6,seed=1,sway=sway+2)
        S_=empty((0,.21,.36),B); S_.rotation_euler=(-.2,0,0); cone((0,0,0),.12,.15,.24,mat('buck',(108,112,124),.4,metal=.9,bump=.3,bscale=14,var=.2),S_,seg=20); donut((0,0,.12),.15,.014,lea,S_,n=32); random.seed(2)      # coal scuttle on his back
        for i in range(9): r=ball((random.uniform(-.09,.09),random.uniform(-.09,.09),.13+random.uniform(0,.06)),random.uniform(.05,.07),em if i%4==0 else coal,S_,lump=.6,seg=8); [setattr(p_,'use_smooth',False) for p_ in r.data.polygons]
    return e

def delete_tree(o):
    k=[o]
    for q in k: k+=list(q.children)
    for q in k[::-1]: bpy.data.objects.remove(q)
def notsanta(p=(0,0,0),s=1,rot=0,ph=None,sway=0):
    """Not Santa: three naughty elves stacked in a stolen Santa suit. When he's beaten the suit falls apart and they tumble out."""
    e=empty(p,None,s); e['ch']=1; b=empty((0,0,0),e); b.rotation_euler.z=rot; st=0 if ph is None else sin(ph); ct=1 if ph is None else cos(ph)
    big=lambda o:max((q for q in o.children if q.type=='EMPTY'),key=lambda q:len(q.children))
    def grab(sc,at,look):      # borrow a real naughty elf's head, without his hat
        n=rogue('naughty',sway=sway); h=big(big(n.children[0])); h.parent=B; h.location=at; h.scale=(sc,)*3; h.rotation_euler=look; delete_tree(n); delete_tree(big(h)); return h
    RD=mat('sred',(188,22,32),.9,bump=.25,bscale=70,sheen=.8,var=.08); FR=mat('swool',(246,246,250),.95,bump=1,bscale=26,sheen=.6); LE=mat('sbelt',(24,22,26),.35,bump=.2,bscale=40,coat=.4); GD=mat('gold',(245,190,60),.22,metal=1); DK=mat('sdark',(16,8,14),.95); BD=mat('beard',(238,236,232),.95,bump=1,bscale=18,sheen=.5); GL=mat('nmit',(120,116,64),.9,bump=.6,bscale=60,var=.2)
    for x in(-1,1):      # the bottom elf's own little legs
        L=empty((x*.13,0,.26),b); L.rotation_euler.x=-x*st*.45; L.location.z+=0 if ph is None else .05*max(0,ct*x)
        for i in range(4): cone((0,0,-.145+.036*i),.062,.062,.037,mat('ns1',(196,186,70),.7) if i%2 else mat('ns2',(62,54,72),.7),L,seg=24)
        Form([(0,.105,.17,2.8,-.05),(.04,.115,.18,2.8,-.055),(.10,.10,.15,2.6,-.04),(.16,.09,.10,2.3,0),(.20,.092,.095,2.2,0)]).mesh(LE,L).location=(x*.01,0,-.26); donut((x*.01,0,-.06),.088,.028,FR,L,n=28)
    B=empty((0,0,0 if ph is None else .03*abs(ct)),b); B.rotation_euler=(.02,.035*ct,.05*st)
    C=Form([(.20,.44,.37,2.4,0),(.28,.455,.385,2.4,0),(.55,.475,.41,2.4,-.005),(.85,.485,.42,2.4,-.01),(1.15,.485,.42,2.4,-.012),(1.45,.455,.39,2.4,-.008),(1.68,.38,.32,2.4,0),(1.83,.27,.23,2.3,0),(1.90,.15,.14,2.2,0)])
    # the coat hangs half open, collar to hem, only the belt holds it: all three elves show, standing on each other's heads. Same size, three of them.
    gap=_pc([.15,.30,.55,.80,.955,1.10,1.30,1.50,1.70,1.83,1.90],[.325,.325,.315,.265,.235,.27,.30,.265,.17,.08,.04]); LN=mat('sline',(84,14,24),.9,bump=.2,bscale=60)
    def shell(F,m,z0,z1,M,N=120,pad=0,th=.03):
        def f(bm):
            pr=None
            for j in range(M+1):
                z=z0+(z1-z0)*j/M; rx,ry,n,o=F.at(z); al=math.acos(min(.98,(float(gap(z))+pad)/rx)**(n/2)); rg=[]
                for i in range(N+1):
                    t=-al+(pi+2*al)*i/N; c,q=cos(t),sin(t); x=rx*math.copysign(abs(c)**(2/n),c); y_=o+ry*math.copysign(abs(q)**(2/n),q); k=max(0,1-min(i,N-i)/14)**2; rg.append(bm.verts.new((x*(1+.03*k),y_-.035*k,z)))      # edges flare outward
                if pr: [bm.faces.new((pr[i],pr[i+1],rg[i+1],rg[i])) for i in range(N)]
                pr=rg
        o=link(mkbm(f),'shell',m,B); o.data.materials.append(LN); q=o.modifiers.new('t','SOLIDIFY'); q.thickness=th; q.offset=-1; q.material_offset=1 if m is RD else 0; return o
    shell(C,RD,.20,1.90,110)
    shell(Form([(.155,.44,.37,2.4,0),(.17,.485,.415,2.4,0),(.225,.50,.43,2.4,0),(.28,.485,.415,2.4,0),(.295,.44,.38,2.4,0)]),FR,.155,.295,20,130,.0)
    ed=lambda x,z,o=.035:V((x*float(gap(z))*1.03,C.y(float(gap(z)),z)-o,z))
    for x in(-1,1):
        tube([ed(x,.20+(1.80-.20)*i/30) for i in range(31)],.040,FR,B)      # fur edging
        for z_ in(.46,.70,1.20,1.42):      # buttons one side, empty loops the other
            xx=x*(float(gap(z_))+.085); y=C.y(xx,z_)
            if x>0: ball((xx,y-.012,z_),(.030,.018,.030),GD,B,seg=20)
            else: tube([V((xx+.02,y-.012,z_+.016)),V((xx-.03,y-.016,z_+.018)),V((xx-.045,y-.012,z_)),V((xx-.03,y-.016,z_-.018)),V((xx+.02,y-.012,z_-.016))],.007,GD,B)
    bz=.955; Form([(bz-.05,.487,.467,2.4,-.04),(bz-.04,.503,.488,2.4,-.04),(bz+.04,.503,.488,2.4,-.04),(bz+.05,.487,.467,2.4,-.04)]).mesh(LE,B); y=-.530; box((-.03,y-.027,bz),(.20,.037,.145),GD,B,rot=(0,.10,0),bev=.017); box((-.03,y-.038,bz),(.125,.037,.08),LE,B,rot=(0,.10,0),bev=.006)
    pu_=mat('nb',(92,52,134),.95,bump=.35,bscale=70,sheen=.35); sk_=mat('nskin3',(218,176,138),.6,sss=.2,var=.10,bscale=14); hr_=mat('hairN',(40,36,42),.6,bump=.4,bscale=26); gr2_=mat('nb2',(46,36,58),.95,bump=.35,bscale=70,sheen=.35,var=.14)
    for zb_,zt_ in((.20,.42),(.93,1.18),(1.62,1.85)): Form([(zb_,.27,.20,2.6,-.06),((zb_+zt_)/2,.255,.19,2.7,-.06),(zt_,.17,.14,2.4,-.06)]).mesh(pu_,B)
    for hz_,sc,look in((.545,(.88,.88,.80),(-.10,.09,.12)),(1.305,(.86,)*3,(-.04,-.09,-.06))):
        hm=grab(1,(0,-.185,hz_),look); hm.scale=sc
        for o in list(hm.children):
            if o.name.startswith('donut') or (o.type=='CURVE' and max(abs(q.co.x) for q in o.data.splines[0].points)>.36): o.scale.x=.80; o.location.x*=.80      # ears folded in to fit
        ball((0,.03,.185),(.215,.20,.085),hr_,hm); [tube([V((x,-.12,.215)),V((x*1.12+.01,-.195,.185)),V((x*1.25+q_,-.222,zq))],[.058,.044,.004],hr_,hm) for x,q_,zq in((-.15,-.01,.105),(-.055,.03,.125),(.05,-.02,.135),(.145,.02,.10))]
    for z_ in(.775,1.525):      # boots on heads
        for x in(-1,1):
            q=empty((x*.105,-.17,z_),B); q.rotation_euler=(.05,0,x*.22); Form([(0,.070,.115,2.6,-.05),(.03,.080,.13,2.6,-.055),(.065,.074,.115,2.5,-.045),(.095,.06,.08,2.3,-.01),(.115,.055,.06,2,0)]).mesh(mat('nboot',(96,62,40),.75,bump=.5,bscale=30,var=.2),q); [cone((0,0,.115+.034*i),.056,.056,.035,mat('ns1',(196,186,70),.7) if i%2 else mat('ns2',(62,54,72),.7),q,seg=24) for i in range(4)]
    for x,z_ in((-1,1.15),(1,1.15),(1,.40)):      # fists clutching the coat's edges
        m=ed(x,z_,.060)+V((-x*.030,0,0)); ball(m,(.058,.050,.066),GL,B); [tube([m+V((-x*.01,-.030,-.042+.028*i)),m+V((x*.040,-.044,-.042+.028*i)),m+V((x*.074,-.022,-.042+.028*i))],[.016,.0165,.012],sk_,B) for i in range(4)]
    for x in(-1,1):      # sleeves far too long
        q=.10*st*x; P=[V((x*.24,0,1.72)),V((x*.38,-.01,1.67)),V((x*.60,-.05-q,1.40)),V((x*.645,-.14-q,1.12)),V((x*.635,-.18-q,.97))]; tube(P,[.12,.145,.145,.135,.12],RD,B); donut(P[-1],.112,.048,FR,B,n=32).rotation_euler=(-.26,0,0); c_=P[-1]+V((x*.005,-.02,-.075)); ball(c_,(.075,.07,.07),GL,B); [ball(c_+V((-.036+.024*i,-.045,-.05)),(.015,.022,.024),sk_,B,seg=12) for i in range(4)]
    donut((0,-.01,1.855),.215,.065,FR,B,ry=.185,rot=(.05,0,0))
    h=grab(.98,(0,-.04,2.08),(-.04,.06,.0)); H=empty((0,.0,.135),h); H.rotation_euler=(-.10,-.10,0); e['H']=H; e['B']=B; e['r']=(.255,.25); w=.03*sin(sway)      # top elf: Santa hat, fake beard on elastic
    Form([(-.055,.215,.21,2.4,0),(-.045,.245,.24,2.4,0),(0,.265,.26,2.4,0),(.045,.245,.24,2.4,0),(.055,.215,.21,2.4,0)]).mesh(FR,H,N=128); tube([V((0,0,.02)),V((0,0,.12)),V((.02,.01,.22)),V((.12,.02,.27)),V((.24+w,.01,.20)),V((.30+w,-.01,.08))],[.232,.222,.17,.11,.065,.035],RD,H); ball((.305+w,-.015,.03),.068,FR,H,lump=.1)
    bd=empty((.012,-.235,-.262),h,1.22); bd.rotation_euler=(-.05,.13,0)
    for x,z_,r_ in((0,-.03,.11),(-.10,.0,.090),(.10,.0,.090),(-.175,.045,.062),(.175,.045,.062),(-.055,-.11,.092),(.055,-.11,.092),(0,-.175,.082),(0,-.235,.058)): ball((x,.02+abs(x)*.45,z_),(r_,r_*.72,r_),BD,bd,lump=.22,seg=26)
    for x in(-1,1): tube([V((x*.195,-.09,-.18)),V((x*.315,-.03,-.13)),V((x*.268,.02,-.02))],.007,LE,h)
    return e

def yeti3(p=(0,0,0),s=1,rot=0,ph=None,sway=0,hair=1,rider=True):
    """The yeti, with a bad elf up on his shoulders steering by the horns."""
    e=empty(p,None,s); e['ch']=1; b=empty((0,0,0),e); b.rotation_euler.z=rot; st=0 if ph is None else sin(ph); ct=1 if ph is None else cos(ph)
    f=mat('yf3',(214,230,246),.85,sheen=.5); hm=mat('yh3',(236,245,255),.6); sk=mat('ysk',(104,156,206),.55,sss=.2,bump=.25,bscale=26,var=.10); ice=mat('iceY',(140,212,250),.06,coat=1,emit=.22); cl=mat('claw',(40,48,66),.3,coat=1); th=mat('yth',(250,246,226),.3,coat=.4); c_=pal(); ln,pu,hi=c_['ln'],c_['pu'],c_['hi']; FU=[]
    def F(o,n,l=.10): FU.append((o,n,l)); return o
    for x in(-1,1):      # short legs, big blue feet
        L=empty((x*.24,0,.50),b); L.rotation_euler.x=-x*st*.42; L.location.z+=0 if ph is None else .08*max(0,ct*x)
        F(ball((0,0,-.18),(.20,.21,.25),f,L),420); Form([(0,.17,.24,2.7,-.08),(.05,.185,.255,2.7,-.085),(.11,.15,.19,2.5,-.06),(.15,.10,.10,2.2,0)]).mesh(sk,L).location=(0,0,-.50)
        for i in(-1,0,1): ball((i*.095,-.315,-.445),(.055,.07,.052),sk,L,seg=18); cone((i*.095,-.385,-.45),.026,.003,.075,cl,L,rot=(1.6,0,0),seg=12)
    B=empty((0,0,0 if ph is None else .05*abs(ct)),b); B.rotation_euler=(.06,.05*(0 if ph is None else ct),.07*st)
    F(Form([(.30,.30,.27,2.3,0),(.42,.41,.35,2.3,0),(.70,.46,.39,2.3,-.02),(1.0,.52,.40,2.4,-.02),(1.25,.50,.37,2.4,0),(1.42,.36,.28,2.3,.02),(1.50,.18,.15,2.1,.02)]).mesh(f,B,N=64,M=30),1500,.11)
    for x in(-1,1):      # gorilla arms
        A=empty((x*.50,.0,1.24),B); A.rotation_euler.x=x*st*.38+(-.05); F(ball((x*.06,0,-.04),(.23,.23,.25),f,A),480); F(ball((x*.15,-.05,-.34),(.18,.19,.27),f,A,rot=(.1,-x*.12,0)),420); F(ball((x*.16,-.14,-.62),(.165,.17,.20),f,A),320)
        Form([(-.11,.10,.09,2.6,0),(-.06,.135,.12,2.6,0),(.04,.13,.115,2.6,0),(.10,.09,.08,2.4,0)]).mesh(sk,A).location=(x*.16,-.20,-.82)
        for i in range(3): tube([V((x*.16+(i-1)*.085,-.27,-.84)),V((x*.16+(i-1)*.095,-.31,-.93)),V((x*.16+(i-1)*.085,-.27,-1.00))],[.045,.043,.034],sk,A); cone((x*.16+(i-1)*.085,-.255,-1.045),.026,.002,.09,cl,A,rot=(pi+.2,0,0),seg=12)
        [cone((x*(.02+.10*i),.10,.17-.05*i),.055,.003,.24-.04*i,ice,A,rot=(-.35,x*(.35+.3*i),0),seg=6,smooth=False) for i in range(3)]      # icicles on the shoulders
    h=empty((0,-.20,1.43),B); h.rotation_euler=(-.05+.03*sin(sway),.03*sin(sway),0); HF=F(Form([(-.27,.20,.15,2.4,0),(-.20,.30,.22,2.5,0),(-.05,.33,.25,2.5,0),(.10,.30,.24,2.4,0),(.22,.22,.19,2.2,0),(.29,.08,.08,2.0,0)]).mesh(f,h,N=60,M=24),900,.10)
    K=Form([(-.255,.13,.07,2.6,-.19),(-.235,.19,.10,2.8,-.19),(-.17,.245,.125,2.8,-.185),(-.05,.25,.13,2.6,-.175),(.05,.225,.12,2.5,-.165),(.13,.15,.09,2.3,-.15),(.17,.05,.04,2.0,-.14)]); K.mesh(sk,h,N=72); g=lambda x,z,o=.004:V((x,K.y(x,z)-o,z))
    wt=mat('neye',(248,240,196),.15,coat=1); ir=mat('yiris',(255,176,20),.2,emit=.5,coat=1)
    for x in(-1,1):
        ex,ez=x*.102,.035; ball(g(ex,ez,-.006),(.066,.026,.056),wt,h,rot=(0,-x*.22,x*.25)); ball(g(ex-x*.008,ez-.004,.016),(.034,.013,.036),ir,h); ball(g(ex-x*.008,ez-.004,.023),(.016,.010,.021),pu,h); ball(g(ex-.014,ez+.012,.031),(.009,.004,.010),hi,h,seg=12)
        tube([g(ex+d,ez+w,.020) for d,w in((-x*.068,.0),(-x*.02,.036),(x*.03,.056),(x*.072,.052))],[.007,.012,.012,.006],ln,h); bw=tube([g(x*.012,ez+.050,.03),g(x*.09,ez+.098,.035),g(x*.185,ez+.125,.02)],[.030,.034,.012],hm,h)
        tube([V((x*.17,.0,.20)),V((x*.30,-.01,.27)),V((x*.40,-.03,.42)),V((x*.37,-.06,.60))],[.085,.075,.05,.006],ice,h); ball((x*.17,0,.20),(.10,.09,.06),hm,h,lump=.2)
    ball(g(0,-.045,.012),(.062,.035,.042),mat('ynose3',(44,74,116),.3,coat=1),h); [ball(g(x*.022,-.052,.048),(.010,.006,.012),pu,h,seg=10) for x in(-1,1)]
    X=.195; A_=lambda x:-.205+1.0*x*x if abs(x)<X else -.167; D_=lambda x:-.115+.9*x*x-(.0 if abs(x)<X*.96 else .05); patch(K,-X,X,A_,lambda x:max(A_(x),-.112+1.05*x*x if abs(x)<.17 else A_(x)+.045*(X-abs(x))/.025),mat('nmouth',(44,16,26),.7),h,off=.005); xs=[-X+2*X*i/28 for i in range(29)]; up=lambda x:max(A_(x),-.112+1.05*x*x if abs(x)<.17 else A_(x)+.045*(X-abs(x))/.025)
    [tube([g(x,q(x),.008) for x in xs],.010,ln,h) for q in(A_,up)]
    for x,H,W,a in((-.12,.026,.034,.2),(-.08,.032,.036,-.12),(-.035,.028,.038,.08),(.01,.034,.038,-.1),(.055,.026,.036,.15),(.10,.030,.034,-.15)): box(g(x,up(x)-H/2,.015),(W,.018,H),th,h,rot=(0,a,x),bev=.007)
    for x in(-1,1): cone(g(x*.135,A_(.135)+.055,.022),.026,.002,.115,th,h,rot=(0,x*.12,0),seg=14)      # tusks
    if hair:
        for o,n,l in FU:
            fur(o,hm,n,l,kids=44,r=.0052,clump=.6,rough=.015,down=.014)
            if o is HF:      # no fur where the face is
                vg=o.vertex_groups.new(name='hair'); vg.add([v.index for v in o.data.vertices if not(v.co.y<-.03 and abs(v.co.x)<.285 and v.co.z<.155)],1,'REPLACE'); o.particle_systems[0].vertex_group_density='hair'
    if rider:
        R_=rogue('naughty',(0,.15,1.45),.78,0,sway=sway,ride=True); R_.parent=B; R_['ch']=0
        for x in(-1,1): candy(densify([V((x*.17,-.10,1.83)),V((x*.22,-.16,1.79)),V((x*.30,-.21,1.76))],40),.014,B,c_['cr'],c_['cw'],3)      # candy-cane reins
    return e
def krampus3(p=(0,0,0),s=1,rot=0,ph=None,sway=0,hair=1):
    """Krampus, final boss: he stole the naughty list and is adding names to it."""
    e=empty(p,None,s); e['ch']=1; b=empty((0,0,0),e); b.rotation_euler.z=rot; st=0 if ph is None else sin(ph); ct=1 if ph is None else cos(ph); c_=pal(); ln,pu,hi,gold,lea=[c_[k] for k in 'ln pu hi gold lea'.split()]; FU=[]
    f=mat('kf3',(46,30,32),.85); hm=mat('kh3',(70,44,40),.55); sk=mat('ksk3',(166,40,38),.55,sss=.15,bump=.3,bscale=22,var=.14); hoof=mat('khoof',(30,28,36),.3,coat=.8); horn=mat('khorn',(204,178,134),.5,bump=.7,bscale=18,var=.3); rb=mat('krobe',(70,14,26),.9,bump=.3,bscale=60,sheen=.6,var=.12); wl=mat('kwool',(196,188,182),.95,bump=1,bscale=24,var=.2,sheen=.4); ir=mat('iron',(120,124,136),.35,metal=1); th=mat('yth',(250,246,226),.3,coat=.4)
    def F(o,n,l=.07): FU.append((o,n,l)); return o
    for x in(-1,1):      # goat legs
        L=empty((x*.19,0,.68),b); L.rotation_euler.x=-x*st*.42; L.location.z+=0 if ph is None else .07*max(0,ct*x)
        F(ball((0,-.03,-.10),(.17,.19,.23),f,L),380); F(ball((0,.05,-.34),(.105,.12,.17),f,L),240); F(ball((0,.02,-.50),(.09,.10,.10),f,L),150)
        for q in(-1,1): Form([(0,.050,.105,2.5,-.02),(.06,.047,.085,2.4,-.01),(.13,.040,.06,2.2,0)]).mesh(hoof,L).location=(q*.045,-.02,-.68)
    B=empty((0,0,0 if ph is None else .04*abs(ct)),b); B.rotation_euler=(.10,.04*(0 if ph is None else ct),.07*st)
    C=Form([(.50,.36,.31,2.3,0),(.60,.37,.32,2.4,0),(.85,.33,.28,2.4,0),(1.10,.38,.29,2.5,0),(1.30,.42,.29,2.5,.01),(1.45,.33,.24,2.3,.02),(1.53,.15,.13,2.1,.02)]); C.mesh(rb,B,wave=.16,k=8); Form([(.47,.33,.28,2.3,0),(.9,.31,.26,2.4,0)]).mesh(f,B,wave=.10,k=13); g=lambda x,z,o=.004:V((x,C.y(x,z)-o,z))
    F(patch(C,-.135,.135,lambda x:.93+2.2*abs(x),lambda x:1.42-.5*abs(x),f,B,off=.004),260,.05)      # hairy chest in the open robe
    for x in(-1,1): tube([g(x*.15,1.42,.02),g(x*.145,1.22,.02),g(x*.03,.95,.02)],[.042,.044,.036],wl,B)
    zb=.84; Form([(zb-.05,.34,.29,2.4,0),(zb-.04,.352,.302,2.4,0),(zb+.04,.352,.302,2.4,0),(zb+.05,.34,.29,2.4,0)]).mesh(lea,B); y=C.y(0,zb); box((0,y-.03,zb),(.15,.035,.13),gold,B,bev=.016); box((0,y-.042,zb),(.085,.035,.07),lea,B,bev=.006); [ball(g(x,.70,.014),.030,gold,B,seg=16) for x in(-.22,.22)]
    # ragged collar
    for i in range(16): a=i/16*2*pi; ball((.25*cos(a),.19*sin(a)+.01,1.455+.02*sin(a*3)),(.085,.08,.062),wl,B,lump=.3,seg=16)
    h=empty((0,-.13,1.70),B); h.rotation_euler=(-.06+.03*sin(sway),.05+.03*sin(sway),0)
    K=Form([(-.27,.045,.05,2.3,-.11),(-.24,.095,.09,2.5,-.10),(-.17,.17,.155,2.6,-.06),(-.08,.225,.195,2.6,-.02),(.02,.235,.21,2.5,0),(.12,.21,.20,2.4,0),(.21,.15,.15,2.2,0),(.25,.05,.05,2.0,0)]); K.mesh(sk,h,N=80); g=lambda x,z,o=.004:V((x,K.y(x,z)-o,z)); ey=mat('keye',(255,206,40),.2,emit=.75,coat=1)
    F(ball((0,.07,.06),(.232,.19,.215),f,h),420,.08)
    for x in(-1,1):
        ex,ez=x*.098,.03; ball(g(ex,ez,-.004),(.062,.024,.046),mat('ksock',(70,14,18),.7),h,rot=(0,-x*.35,x*.3)); ball(g(ex,ez,.004),(.052,.024,.036),ey,h,rot=(0,-x*.35,x*.3)); box(g(ex-x*.006,ez,.029),(.054,.011,.021),pu,h,rot=(0,-x*.2,0),bev=.008); ball(g(ex-.012,ez+.014,.034),(.008,.004,.008),hi,h,seg=10)      # goat pupils
        tube([g(x*.015,ez+.022,.03),g(x*.075,ez+.062,.034),g(x*.165,ez+.098,.02)],[.026,.028,.008],hm,h)
        Q=[V((x*.20,.02,.02)),V((x*.30,.03,.0)),V((x*.40,.05,-.03)),V((x*.47,.06,-.09))]; tube(Q,[.045,.058,.040,.004],sk,h); tube([V((v.x,v.y-.040+.012*i,v.z)) for i,v in enumerate(Q[:3])],[.004,.027,.012],mat('kear',(96,20,26),.7),h)
        candyh=densify([V((x*.12,.0,.19)),V((x*.22,.01,.38)),V((x*.42,.06,.46)),V((x*.58,.09,.32)),V((x*.55,.03,.12)),V((x*.43,-.05,.10)),V((x*.40,-.07,.20))],60); tube(candyh,[.095-.085*(i/60)**1.1 for i in range(61)],horn,h); [donut(candyh[i],.093-.085*(i/60)**1.1,.008,mat('khorn2',(150,118,78),.7),h,n=20) for i in ()]
        ball((x*.12,.0,.19),(.10,.09,.05),hm,h,lump=.3)
    y=K.y(0,-.03); tube([V((0,y+.02,.03)),V((0,y-.05,.01)),V((.0,y-.115,-.045)),V((0,y-.135,-.10))],[.03,.045,.046,.022],sk,h)      # hooked nose
    X0,X1=-.150,.165; lo=lambda x:-.178+1.7*(x-.005)**2+.06*x; up=lambda x:-.125+1.3*(x-.005)**2+.06*x; en=lambda p_,q_:lambda x:(p_(x)+q_(x))/2+(p_(x)-q_(x))/2*min(1,min(x-X0,X1-x)/.05)**.6 if X0<x<X1 else (p_(x)+q_(x))/2; A_,D_=en(lo,up),en(up,lo)
    patch(K,X0,X1,A_,D_,mat('nmouth',(44,16,26),.7),h,off=.004); xs=[X0+(X1-X0)*i/28 for i in range(29)]; [tube([g(x,q(x),.006) for x in xs],.009,ln,h) for q in(A_,D_)]
    for i,x in enumerate((-.11,-.075,-.04,.045,.08,.115)): cone(g(x,D_(x)-.018,.012),.0165,.001,.042,th,h,rot=(pi,0,0),seg=10)
    tg=mat('tong',(236,84,104),.25,coat=1,sss=.3); tube([g(.0,-.150,-.01),g(.0,-.165,.05),V((.008,y-.10,-.215)),V((.022,y-.13,-.262))],[.035,.040,.036,.008],tg,h)
    [tube([V((q*.03,K.y(q*.03,-.25)+.02,-.24)),V((q*.05,-.20,-.34)),V((q*.02,-.21,-.45+.04*abs(q)))],[.045,.035,.003],hm,h) for q in(-1,0,1)]      # goatee
    def arm(x,el,hd):
        P=[V((x*.27,.01,1.34)),V((x*.40,.0,1.30)),V(el),V(hd)]; tube([P[0],P[1],P[2]],[.14,.155,.145],rb,B); c=donut(P[2].lerp(P[3],.02),.135,.04,wl,B,n=26); d=(P[3]-P[2]).normalized(); c.rotation_mode='QUATERNION'; c.rotation_quaternion=d.to_track_quat('Z','Y'); tube([P[2],P[2].lerp(P[3],.5),P[3]],[.085,.075,.062],sk,B); return P[3]+d*.05
    q=.12*st
    def claw(m,D):      # open hand with long nails
        ball(m,(.075,.065,.075),sk,B)
        for dx,dy,dz in D: a=m+V((dx,dy,dz))*.55; t=m+V((dx,dy,dz)); tube([m,a,t],[.034,.030,.022],sk,B); cone(t+V((dx,dy,dz))*.30,.018,.001,.085,hoof,B,seg=10).rotation_euler=V((dx,dy,dz)).to_track_quat('Z','Y').to_euler()
    # left hand: the stolen naughty list, unrolling to the ground
    m=arm(-1,(-.55,-.06+q,1.10),(-.56,-.30+q,1.12)); pp=mat('paper',(240,226,190),.85,bump=.2,bscale=20,var=.06); W_=empty(m+V((-.02,-.05,.02)),B); W_.rotation_euler=(.04,.06,.22)
    for z_,rr in((.0,.034),): tube([V((-.20,0,z_)),V((.20,0,z_))],rr,pp,W_); [ball((x*.215,0,z_),.030,gold,W_,seg=16) for x in(-1,1)]
    PT=[(0,-.034),(-.10,-.045),(-.30,-.03),(-.52,-.06),(-.72,-.035),(-.86,-.09),(-.93,-.17)]
    def sheet(bm):
        R=[[bm.verts.new((-.175+.35*j/8,y_+.012*sin(j*1.3+k),z_)) for j in range(9)] for k,(z_,y_) in enumerate(PT)]
        for a_,b_ in zip(R,R[1:]): [bm.faces.new((a_[j],a_[j+1],b_[j+1],b_[j])) for j in range(8)]
    o=link(mkbm(sheet),'sheet',pp,W_); o.modifiers.new('s','SUBSURF').levels=2; o.modifiers['s'].render_levels=2; o.modifiers.new('t','SOLIDIFY').thickness=.006; tube([V((-.18,-.17,-.945)),V((.18,-.17,-.945))],.035,pp,W_)
    def word(t,z_,y_,sz,m_):
        cu=bpy.data.curves.new('t','FONT'); cu.body=t; cu.size=sz; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=.003; cu.offset=.0016; tx=bpy.data.objects.new('t',cu); bpy.context.scene.collection.objects.link(tx); cu.materials.append(m_); tx.parent=W_; tx.location=(0,y_-.028,z_); tx.rotation_euler=(pi/2,0,0)
    ink=mat('ink',(60,24,20),.8); inkr=mat('inkr',(196,24,28),.7); word('NAUGHTY',-.115,-.045,.064,inkr); [word(t,-.215-.085*i,-.036-.012*(i==2),.062,ink) for i,t in enumerate(('Mouthy','Brrrnard','Bowregard','Robot 5000'))]; [tube([V((-.15,-.074,-.217-.085*i)),V((.15,-.074,-.213-.085*i))],.0045,inkr,W_) for i in ()]
    ball(m,(.075,.065,.07),sk,B); [tube([m+V((-.05+.036*i,-.02,.05)),m+V((-.05+.036*i,-.09,.045)),m+V((-.05+.036*i,-.105,-.01))],[.026,.025,.018],sk,B) for i in range(4)]
    # right hand: chain with a big rusty bell
    m=arm(1,(.57,-.04-q,1.16),(.60,-.22-q,1.30)); k_=empty(m+V((0,-.02,0)),B); ball(m,(.075,.065,.075),sk,B); [tube([m+V((.05,-.05+.0*i,-.045+.032*i)),m+V((.0,-.095,-.048+.032*i)),m+V((-.05,-.06,-.045+.032*i))],[.024,.025,.018],sk,B) for i in range(4)]
    def chain(P):
        for i,(u,v) in enumerate(zip(P,P[1:])): o_=donut((u+v)/2,.034,.0125,ir,B,ry=.050,n=20); o_.rotation_mode='QUATERNION'; d_=(v-u).normalized(); o_.rotation_quaternion=d_.to_track_quat('Y','Z' if i%2 else 'X')
    c0=m+V((0,-.03,-.07)); L_=[c0+V((.03*sin(i*.5+sway),0,-.068*i)) for i in range(7)]; chain(L_); bq=L_[-1]+V((0,0,-.10)); rust=mat('rust',(176,104,52),.5,metal=.75,bump=.4,bscale=14,var=.35)
    Form([(-.11,.115,.115,2,0),(-.09,.118,.118,2,0),(-.05,.092,.092,2,0),(.03,.078,.078,2,0),(.07,.05,.05,2,0),(.09,.01,.01,2,0)]).mesh(rust,B).location=bq; ball(bq+V((0,0,-.12)),.034,ir,B,seg=16)
    if hair:
        for o,n,l in FU: fur(o,hm,n,l,kids=26,r=.006,down=.010)
    return e
