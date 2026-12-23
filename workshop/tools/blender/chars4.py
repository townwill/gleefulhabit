"""Third round of the cast (Dec 23, 2026), same species and materials as chars3: Wattson + Cash Kringle (light-bulb head on a skinny body), Ginger Fred + Sheldon (barrel body, big beard).
Names and looks are Claude's proposals until Will says yes. Will approved them Dec 23.
act 0 = ready .. 1 = just attacked (arms travel all the way), lv = upgrade level, ph = walk phase of the bad ones, shield=False = Sheldon without his cookie sheet."""
from chars3 import *
from scipy.interpolate import PchipInterpolator as _pc
felt=lambda n,c,v=.06:mat(n,c,.92,bump=.25,bscale=80,sheen=.6,var=v)
def legs(root,lx,lr,top,s1,s2,boot,wool,gold,k=1,ph=None):
    n_=max(1,round((top-.11)/.036)); b=root; st=0 if ph is None else sin(ph)
    for x in(-1,1):
        if ph is not None: b=empty((0,0,top),root); b.rotation_euler.x=-x*st*.62; b.location.z+=.065*max(0,cos(ph)*x); b=empty((0,0,-top),b)
        for i in range(n_): cone((x*lx,0,.115+.036*i),lr,lr,.037,s1 if i%2 else s2,b,seg=28)
        Form([(0,.07*k,.12*k,2.6,-.045),(.03,.078*k,.135*k,2.6,-.05),(.07,.074*k,.12*k,2.5,-.04),(.105,.062*k,.08*k,2.3,-.01),(.13,.055*k,.058*k,2,0)]).mesh(boot,b).location=(x*(lx+.006),0,0); donut((x*lx,0,.122),lr*.98,.02,wool,b,n=24)
        L=.05; tube([V((x*lx,-.15*k,.045)),V((x*(lx+.006),-.21*k-L*.5,.06)),V((x*(lx+.01),-.235*k-L,.12)),V((x*(lx+.01),-.20*k-L,.165))],[.045*k,.032*k,.018,.01],boot,b); ball((x*(lx+.01),-.19*k-L,.17),.022,gold,b,seg=16)
def torso(root,ph,sway,act):      # everything above the hips: bobs and rolls with the steps, breathes when standing
    b=empty((0,0,0 if ph is None else .040*abs(cos(ph))),root); b.rotation_euler=(-.05*act,.022*sin(sway),0) if ph is None else (.09,.045*cos(ph),.08*sin(ph)); return b
L_=lambda a,c,t:tuple(V(a).lerp(V(c),t))
def ears(h,skin,w0,z0=0,up=.16,inner=None,k=1):
    for x in(-1,1):
        Q=[V((x*w0,.03,z0)),V((x*(w0+.095*k),.04,z0+up*.2)),V((x*(w0+.195*k),.055,z0+up*.5)),V((x*(w0+.30*k),.075,z0+up))]; tube(Q,[.052*k,.068*k,.046*k,.004],skin,h); tube([V((v.x,v.y-.043+.013*i,v.z)) for i,v in enumerate(Q[:3])],[.004,.032,.015],inner or mat('er3',(226,140,112),.6,sss=.2),h)
def eye(F,h,ex,ez,r,ir,k=.035,look=0,wt=None,lid=None,lidm=None,c_=None,blink=False):
    x=1 if ex>0 else -1
    if blink: tube([V((ex+d*r[0]/.056,F.y(ex+d*r[0]/.056,ez+w)-.007,ez+w)) for d,w in((-.05,.004),(-.02,-.012),(.02,-.012),(.05,.004))],[.006,.011,.011,.006],c_['ln'],h); return
    y=F.y(ex,ez); wt=wt or c_['wt']; pu,hi,ln=c_['pu'],c_['hi'],c_['ln']; R_=(0,0,x*.32)
    ball((ex,y+.006,ez),r,wt,h,rot=R_); ball((ex+.004+look,y-.0125,ez-.002),(k,.013,k*1.1),ir,h,rot=R_); ball((ex+.004+look,y-.018,ez),(k*.64,.011,k*.76),pu,h,rot=R_); ball((ex-.010+look,y-.0285,ez+.014),(.011,.005,.012),hi,h,seg=14); ball((ex+.014+look,y-.0255,ez-.015),(.0055,.003,.006),hi,h,seg=10)
    if lid: ball((ex,y+.003,ez+r[2]*lid),(r[0]*1.06,r[1]*1.12,r[2]*.60),lidm,h,rot=(-.15,0,x*.32))
def hat(F,h,bz,m,wool,sway,shape,badge,c_,sit=(-.08,.03),drop=.045):
    """same pattern as everyone's: thick fur brim, floppy cone, pom-pom"""
    rx,ry,_,_o=F.at(bz); rx+=.03; ry+=.03; H=empty((0,0,bz),h); H.rotation_euler=(sit[0],sit[1],0)
    Form([(-.052,rx-.02,ry-.02,2.4,0),(-.043,rx+.005,ry+.005,2.4,0),(0,rx+.024,ry+.024,2.4,0),(.043,rx+.005,ry+.005,2.4,0),(.052,rx-.02,ry-.02,2.4,0)]).mesh(wool,H,N=128)
    P,R=shape(rx,.03*sin(sway+1)); tube([V(p) for p in P],R,m,H); H['rx'],H['ry']=rx,ry
    if badge:
        hx=-.13; hy=-ry*math.sqrt(1-(hx/(rx+.02))**2)-.024
        for a in(-.95,.75): c=V((hx,hy,.0)); tube([c,c+V((sin(a)*.05,-.008,cos(a)*.036)),c+V((sin(a)*.112,.006,cos(a)*.075))],[.012,.032,.003],c_['lf'],H)
        for d,zq in((-.016,-.006),(.018,-.003),(0,.024)): ball((hx+d,hy-.022,zq),.0195,c_['br'],H,seg=14)
    return H,V(P[-1])
def arm4(b,x,sh,el,hd,ar,sleeve,wool,mt,hand=True,bare=None):
    P=[V((sh[0]*.6,sh[1],sh[2]+.01)),V(sh),V(el),V(hd)]
    if bare: q=P[2].lerp(P[3],.18); tube([P[0],P[1],P[2],q],[ar,ar*1.08,ar*1.10,ar*1.06],sleeve,b); tube([P[2].lerp(P[3],.1),P[2].lerp(P[3],.6),P[3]],[ar*.86,ar*.82,ar*.74],bare,b); d0=(P[3]-P[2]).normalized(); c=donut(q,ar*1.0,.026,wool,b,n=24); c.rotation_mode='QUATERNION'; c.rotation_quaternion=d0.to_track_quat('Z','Y')
    else: tube([P[0],P[1],P[2],P[2].lerp(P[3],.55),P[3]],[ar,ar*1.08,ar*1.08,ar,ar*.95],sleeve,b)
    d=(P[3]-P[2]).normalized()
    if not bare: c=donut(P[3],ar*.85,.027,wool,b,n=24); c.rotation_mode='QUATERNION'; c.rotation_quaternion=d.to_track_quat('Z','Y')
    m=P[3]+d*.062
    if hand: ball(m,.064*ar/.057,mt,b); ball(m+V((-x*.046,-.024,.03)),.028*ar/.057,mt,b,seg=14)
    return m
def rag(b,C,x,z_,w,m,r,ln):
    q=empty((x,C.y(x,z_)-.004,z_),b); q.rotation_euler=(-.1,r,x*1.4); box((0,0,0),(w,.012,w*.9),m,q,bev=.006)
    for i in range(8): a=i/8*2*pi+.39; box((w*.52*max(-1,min(1,1.35*cos(a))),-.008,w*.47*max(-1,min(1,1.35*sin(a)))),(.006,.006,.028),ln,q,rot=(0,-a+pi/2,0),bev=0)
def minibulb(par,p,d,c,i,k=1):       # one fat Christmas light: green socket, glowing glass
    d=V(d).normalized(); o=empty(p,par); o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); cone((0,0,.010*k),.018*k,.018*k,.026*k,mat('sock',(20,84,46),.5),o,seg=16); m=mat('xl%d'%i,c,.25,emit=2.6,coat=1)
    tube([V((0,0,.018*k)),V((0,0,.040*k)),V((0,0,.064*k)),V((0,0,.088*k))],[.015*k,.026*k,.020*k,.003],m,o)
XM=[(255,60,50),(70,160,255),(255,200,60),(70,220,110),(235,90,220)]
def zap(par,a,b_,seed=0,r=.011,j=.055):
    R=random.Random(seed); a,b_=V(a),V(b_); n=7; P=[a.lerp(b_,i/n)+(V((R.uniform(-j,j),R.uniform(-j*.5,j*.5),R.uniform(-j,j))) if 0<i<n else V((0,0,0))) for i in range(n+1)]
    m=mat('zapc',(70,190,255),.3,emit=2.6); 
    for p,q in zip(P,P[1:]): tube([p,p.lerp(q,.5),q],[r*.8,r,r*.8],m,par)
def bulbhead(p=(0,0,0),s=1,rot=0,bad=False,sway=0,act=0,lv=0,blink=False,ammo=True,ph=None):
    """Wattson, and Cash Kringle when bad: brainy light-bulb head, skinny body"""
    e=empty(p,None,s); e['ch']=1; c_=pal(); lea,gold,cr,cw,ln,cream=[c_[k] for k in 'lea gold cr cw ln cream'.split()]; b=empty((0,0,0),e); b.rotation_euler.z=rot
    if not bad: gr,gr2,wool,sc,mit,skin,hr=felt('wy',(236,168,28)),felt('wy2',(120,70,26)),c_['wool'],mat('wsc',(30,112,150),.9,bump=.6,bscale=60,sheen=.6),mat('wmit',(30,112,150),.9,bump=.5,bscale=55,sheen=.5),mat('skin3',(244,188,152),.5,sss=.3),mat('hairW',(236,234,226),.5,bump=.3,bscale=26,var=.08); s1,s2=cr,cw
    else: gr,gr2,wool,sc,mit,skin,hr=felt('ky',(28,78,58),.10),felt('ky2',(22,24,30)),mat('kwool',(176,160,112),.95,bump=1,bscale=30,var=.2),mat('ksc',(130,26,48),.6,bump=.3,bscale=60,sheen=.6),mat('kmit',(34,32,38),.7,bump=.3,bscale=50),mat('nskin3',(218,176,138),.6,sss=.2,var=.10,bscale=14),mat('hairK',(30,26,30),.32,coat=.4); s1,s2=mat('ks1',(206,168,60),.6),mat('ks2',(26,46,40),.7)
    Z0,Z1,bw,hz=.29,.72,.70,.985; legs(b,.078,.046,Z0+.04,s1,s2,gr2,wool,gold,ph=ph); b=torso(b,ph,sway,act)
    z=lambda u:Z0+(Z1-Z0)*u; C=Form([(z(0),.262*bw,.232*bw,2.5,0),(z(.18),.243*bw,.213*bw,2.6,0),(z(.4),.215*bw,.19*bw,2.7,0),(z(.65),.21*bw,.185*bw,2.8,0),(z(.85),.185*bw,.16*bw,2.6,0),(z(1),.10,.095,2.2,0)]); ct=C.mesh(gr,b,wave=.06,k=9)
    Form([(z(0)-.018,.24*bw,.21*bw,2.5,0),(z(.25),.222*bw,.192*bw,2.6,0)]).mesh(cream if not bad else mat('ksh',(196,186,160),.9),b,wave=.06,k=9)
    if bad: [tube([V((x,C.y(x,z(u))-.002,z(u))) for u in(.46,.58,.70,.82,.92)],.0045,gold,b) for x in(-.125,-.085,-.045,.045,.085,.125)]; [tube([V((x,C.y(x,z(u))-.002,z(u))) for u in(.10,.18,.28)],.0045,gold,b) for x in(-.13,-.085,-.04,.04,.085,.13)]      # banker's pinstripes
    zb=z(.37); f=lambda d,k:(zb+d,.2255*bw*k,.199*bw*k,2.65,0); Form([f(-.032,1.01),f(-.022,1.055),f(.022,1.045),f(.032,.995)]).mesh(lea,b); fy=-.199*bw*1.05-.006
    if bad: cone((0,fy-.004,zb),.055,.055,.03,gold,b,rot=(pi/2,0,0),seg=36); donut((0,fy-.018,zb),.044,.007,gold,b,rot=(pi/2,0,0)); [box((0,fy-.024,zb),(.010,.008,.062),gold,b,bev=.002)]
    else: box((0,fy,zb),(.10,.026,.08),gold,b,bev=.011); box((0,fy-.008,zb),(.056,.026,.038),lea,b,bev=.005)
    zs=Z1-.035
    if bad:  # shirt front and bow tie
        for x in(-1,1): tube([V((x*.012,-.13,zs)),V((x*.055,-.142,zs+.022)),V((x*.085,-.125,zs-.004)),V((x*.055,-.142,zs-.030)),V((x*.012,-.13,zs))],[.014,.030,.036,.030,.014],sc,b)
        ball((0,-.142,zs-.002),.024,sc,b); donut((0,0,zs+.01),.10,.034,mat('ksh',(196,186,160),.9),b,ry=.095)
    else: donut((0,-.005,zs),.115,.046,sc,b,ry=.11,rot=(.05,0,0)); [tube([V((x0,-.115,zs-.01)),V((x0-.015,-.165,zs-.08)),V((x0-.02,-.17,zs-l))],[.034,.04,.040],sc,b) for x0,l in((.05,.15),(.105,.11))]
    h=empty((0,-.02,hz),b); h.rotation_euler=(-.03-.08*act,(.06 if not bad else -.07)+.035*sin(sway),0)
    F=Form([(-.255,.055,.055,2.4,-.035),(-.24,.085,.085,2.6,-.032),(-.19,.112,.115,2.6,-.026),(-.12,.135,.145,2.5,-.018),(-.05,.180,.175,2.4,-.008),(.02,.232,.205,2.35,0),(.09,.262,.224,2.35,0),(.17,.270,.230,2.3,0),(.26,.245,.215,2.2,0),(.33,.19,.18,2.1,0)]); F.mesh(skin,h,M=72); g_=lambda x,z_,o=.004:V((x,F.y(x,z_)-o,z_))
    ears(h,skin,.238,.03,.15 if not bad else .10,k=.92)
    ns=mat('ns3',(236,148,118),.42,sss=.35) if not bad else mat('nnose',(206,120,96),.5,sss=.3); y=F.y(0,-.02)
    if bad: tube([V((0,y+.02,.03)),V((0,y-.045,.012)),V((0,y-.10,-.020)),V((0,y-.128,-.062))],[.022,.034,.030,.010],ns,h)      # beak of a nose
    else: tube([V((0,y+.02,.01)),V((0,y-.03,-.012)),V((0,y-.072,-.018)),V((0,y-.098,.004))],[.024,.036,.040,.030],ns,h)       # turned-up
    ln=c_['ln']; ex0,ez=.098,.062
    if not bad:
        ir=mat('irw',(38,130,176),.15,coat=1)
        for x in(-1,1): eye(F,h,x*ex0,ez,(.066,.026,.070),ir,.036,c_=c_,blink=blink)
        gl=mat('gold',(245,190,60),.22,metal=1)       # round spectacles
        for x in(-1,1): o=empty((x*(ex0+.004),F.y(x*ex0,ez)-.034,ez),h); o.rotation_euler=(pi/2,0,x*.30); donut((0,0,0),.090,.0115,gl,o,n=44)
        tube([V((-.022,F.y(0,ez)-.052,ez+.018)),V((0,F.y(0,ez)-.058,ez+.030)),V((.022,F.y(0,ez)-.052,ez+.018))],.009,gl,h); [tube([V((x*.186,F.y(x*.17,ez)-.010,ez+.01)),V((x*.236,-.06,ez+.015)),V((x*.262,.02,ez+.01))],.008,gl,h) for x in(-1,1)]
        for x in(-1,1): up=.018 if x>0 else 0; tube([g_(x*(ex0+d),ez+.108+w+up,.026) for d,w in((-.055,.0),(0,.018),(.058,.0))],[.012,.018,.007],hr,h)
        # huge delighted grin
        X0,X1=-.092,.092; lo=lambda x:-.182+5.2*x*x; hi_=lambda x:-.098+1.3*x*x; end=lambda f,g:lambda x:(f(x)+g(x))/2+(f(x)-g(x))/2*min(1,max(0,min(x-X0,X1-x)/.04))**.5
        A,B=end(lo,hi_),end(hi_,lo); mm=mat('mth',(96,26,30),.7); patch(F,X0,X1,A,B,mm,h,off=.005); t0=lambda x:max(A(x),B(x)-.040); patch(F,X0+.008,X1-.008,t0,B,mat('th3',(252,249,240),.2,coat=1),h,off=.0085)
        xs=[X0+(X1-X0)*i/24 for i in range(25)]; tube([g_(x,B(x),.008) for x in xs],.0075,ln,h); tube([g_(x,A(x),.008) for x in xs],.0075,ln,h); [tube([g_(x,t0(x),.0105),g_(x,B(x),.0105)],.0038 if x else .0075,ln,h) for x in(-.045,0,.045)]
    else:
        ir=mat('niris',(222,158,20),.15,coat=1); yl=mat('neye',(248,240,196),.15,coat=1); sk2=mat('kbag',(176,132,112),.65)
        for x in(-1,1): eye(F,h,x*ex0,ez,(.058,.025,.050),ir,.028,look=.010,wt=yl,lid=.62,lidm=skin,c_=c_); tube([g_(x*(ex0+d),ez+w,.030) for d,w in((-.056,.004),(-.02,.010),(.025,.014),(.062,.012))],[.004,.009,.009,.005],ln,h); tube([g_(x*(ex0+d),ez+w,.018) for d,w in((-.070,.052),(-.01,.066),(.072,.098))],[.016,.019,.005],hr,h)
        o=empty((ex0+.004,F.y(ex0,ez)-.040,ez-.004),h); o.rotation_euler=(pi/2,0,.30); donut((0,0,0),.080,.0115,gold,o,n=44); tube([V((.168,F.y(.16,ez)-.03,ez-.05)),V((.205,-.17,-.08)),V((.175,-.175,-.19)),V((.10,-.16,-.27))],.0055,gold,h)      # monocle on a chain
        for x in(-1,1): tube([g_(x*.006,-.088,.018),g_(x*.045,-.098,.022),g_(x*.085,-.092,.020),g_(x*.122,-.062,.022),g_(x*.128,-.034,.026)],[.010,.017,.012,.007,.002],hr,h)      # waxed moustache
        X0,X1=-.045,.088; lo=lambda x:-.166+2.2*(x-.02)**2+.16*x; hi_=lambda x:-.132+1.4*(x-.02)**2+.22*x; end=lambda f,g:lambda x:(f(x)+g(x))/2+(f(x)-g(x))/2*min(1,max(0,min(x-X0,X1-x)/.03))**.5; A,B=end(lo,hi_),end(hi_,lo)
        patch(F,X0,X1,A,B,mat('th5',(236,226,190),.25,coat=1),h,off=.006); xs=[X0+(X1-X0)*i/20 for i in range(21)]; tube([g_(x,B(x),.007) for x in xs],.0065,ln,h); tube([g_(x,A(x),.007) for x in xs],.0065,ln,h); [tube([g_(x,A(x),.0075),g_(x,B(x),.0075)],.0036,ln,h) for x in(-.015,.014,.043,.066)]; patch(F,.016,.041,A,B,gold,h,off=.0085,n=8)       # gold tooth
    # hair
    if not bad:
        R=random.Random(4)
        for x in(-1,1):
            for i in range(9): a=i/8; q=V((x*(.236-.05*(a>.8)),-.09+.025*(i%3),.135-.20*a)); d=V((x*R.uniform(.09,.16),-.05,R.uniform(-.03,.10))); tube([q,q+d*.5+V((0,0,.01)),q+d],[.034,.022,.002],hr,h)      # static-shocked tufts
    else: [Form([(-.075,.010,.028,2.6,0),(.0,.026,.05,3,0),(.13,.032,.065,3,0)]).mesh(hr,h).__setattr__('location',(x*.236,-.055,.055)) for x in(-1,1)]
    ball((0,.055,.05),(.235,.19,.20),hr,h)
    if not bad:
        H,tip=hat(F,h,.205,gr,wool,sway,lambda r,w:([(0,0,.02),(0,0,.11),(-.02,.01,.22),(.0,.02,.33),(.06,.02,.42),(.12+w,.01,.485)],[r,r*.93,r*.70,.115,.070,.040]),True,c_,sit=(-.10,-.05))
        o=empty(tip,H); o.rotation_euler=(0,.35,0); cone((0,0,.025),.045,.045,.06,gold,o,seg=28); [donut((0,0,.008+.018*i),.045,.006,gold,o,n=24) for i in range(3)]; tube([V((0,0,.05)),V((0,0,.09)),V((0,0,.15)),V((0,0,.205)),V((0,0,.225))],[.034,.052,.082,.060,.010],mat('bigb',(255,226,130),.2,emit=3.4,coat=1),o)       # the pom-pom is a light bulb
        wr=mat('wire',(24,92,52),.5); rx,ry=H['rx'],H['ry']; W_=[]
        for i in range(64):
            t=i/63; a=-pi*.10+t*2*pi*2.0; zz=.065+.235*t; rr=float(_pc([0,.11,.22,.33],[1,.93,.70,.44])(min(zz,.33))); W_.append(V((-.012*zz/.2+cos(a)*(rx*rr+.010),sin(a)*(rx*rr+.010)*.98+.01,zz)))
        tube(W_,.0075,wr,H)
        for i in range(3,62,5): q=W_[i]; d=V((q.x,q.y,.03)).normalized(); minibulb(H,q,d,XM[(i//5)%5],(i//5)%5,.95)
    else:
        H,tip=hat(F,h,.205,gr,wool,sway,lambda r,w:([(0,0,.02),(0,0,.12),(-.02,.01,.25),(-.01,.02,.38),(-.09,.02,.47),(-.19-w,.0,.44),(-.225-w,-.01,.35)],[r,r*.94,r*.72,.125,.080,.050,.028]),False,c_,sit=(-.08,.06))
        ball(tip+V((-.003,0,-.05)),.058,gold,H); rx,ry=H['rx'],H['ry']; hx=.0; o=empty((hx,-ry-.034,.004),H); cone((0,0,0),.060,.060,.022,gold,o,rot=(pi/2,0,0),seg=40); donut((0,-.011,0),.050,.007,gold,o,rot=(pi/2,0,0)); text4('$',(0,-.014,0),.085,mat('gold2',(170,112,20),.35,metal=1),o)
    e['H']=H; e['B']=b; e['r']=(H['rx'],H['ry']); e['sw']=float(sway)
    sx,sz=.15*bw/.8,Z1-.115
    if not bad:      # a string of lights in both fists, current jumping across the gap
        J=lambda a,c:L_(a,c,act); wr=mat('wire',(24,92,52),.5); pg=mat('plug',(40,42,50),.4,coat=.4); sd=round(act*4)+round((sin(sway)+1)*4)*7
        m1=arm4(b,-1,(-sx,-.01,sz),J((-.29,-.03,.50),(-.28,-.12,.52)),J((-.33,-.21,.50),(-.21,-.36,.60)),.052,gr,wool,mit); m2=arm4(b,1,(sx,-.01,sz),J((.30,-.04,.51),(.29,-.12,.53)),J((.34,-.20,.54),(.21,-.36,.62)),.052,gr,wool,mit); tips=[]
        for m,x in((m1,-1),(m2,1)):
            o=empty(m+V((0,-.02,.045)),b); o.rotation_euler=(.35+.55*act,-x*(.75-.35*act),0)
            if lv==0: cone((0,0,.05),.034,.042,.085,pg,o,seg=24); [box((k*.018,0,.115),(.008,.022,.05),gold,o,bev=.002) for k in(-1,1)]; tl=.15
            else:      # candy-striped prods with a bulb (1), a copper ball (2), a gold star ball (3)
                candy([V((0,0,-.10+.32*i/24)) for i in range(25)],.024,o,mat('cye',(240,176,30),.15,coat=1),cw,3); donut((0,0,.225),.030,.012,gold,o,n=22); tl=.30
                if lv==1: tube([V((0,0,.22)),V((0,0,.26)),V((0,0,.31)),V((0,0,.36))],[.026,.050,.040,.004],mat('bigb',(255,226,130),.2,emit=3.4,coat=1),o)
                else: ball((0,0,.285),.058 if lv==2 else .068,mat('copp',(214,120,70),.25,metal=1) if lv==2 else gold,o); donut((0,0,.285),.070 if lv==2 else .084,.010,gold,o,n=28)
            rt=o.rotation_euler.to_matrix(); tips.append(V(o.location)+rt@V((0,0,tl)))
            pts=densify([m+V((0,.0,-.05)),m+V((x*.03,-.02,-.15)),V((x*.40,-.12,.17)),V((x*.46,-.16,.035)),V((x*.28,-.34,.022)),V((x*.10,-.40,.022))],50); tube(pts,.0085,wr,b)
            for i in range(5,49,8): q=pts[i]; minibulb(b,q,V((x*(.5 if i%16>7 else -.5),-.7,.35)),XM[(i//8+(x>0)*2)%5],(i//8+(x>0)*2)%5,1.0)
        T1,T2=tips; mid=T1.lerp(T2,.5)+V((0,-.05-.10*act,-.02+.05*act)); w_=.010+.006*act; zap(b,T1,mid,2+sd,w_,.035); zap(b,mid,T2,4+sd,w_,.035); zap(b,T1,mid,9+sd,.0045,.06); zap(b,mid,T2,12+sd,.0045,.06)
        k_=1+2.2*act; [zap(b,mid,mid+V(q)*k_,i+sd,.0045+.005*act,.02+.02*act) for i,q in enumerate(((-.07,-.02,-.10),(.08,-.02,-.08),(.02,-.03,-.13),(-.05,-.06,.07),(.07,-.05,.06))[:3+2*(act>.3)])]
        if act>.2: ball(mid,.05*act+.02,mat('zcore',(190,235,255),.3,emit=4),b)
        if lv>=1:      # battery on his back, then coils
            bt=mat('batt',(190,34,44),.4,coat=.6); box((0,.215,.545),(.46,.15,.30),bt,b,bev=.025); box((0,.215,.545),(.468,.156,.07),cw,b,bev=.01); [tube([V((x*.13,-.135,.44)),V((x*.135,-.12,.60)),V((x*.13,.02,.69)),V((x*.13,.13,.66))],.017,lea,b) for x in(-1,1)]
            for x in(-1,1):
                if lv==1: cone((x*.175,.215,.715),.024,.024,.05,gold,b,seg=20); minibulb(b,(x*.175,.215,.73),(x*.3,0,1),XM[0 if x<0 else 3],0 if x<0 else 3,1.7); continue
                h_=.40 if lv==2 else .56; cm=mat('copp',(214,120,70),.25,metal=1) if lv==2 else gold; o=empty((x*.27,.215,.66),b); o.rotation_euler=(0,x*.20,0); cone((0,0,h_/2),.052,.030,h_,pg,o,seg=24); [donut((0,0,.03+(h_-.05)*i/(7 if lv==2 else 10)),.056-.022*i/(7 if lv==2 else 10),.0115,cm,o,n=22) for i in range(8 if lv==2 else 11)]
                ball((0,0,h_+.05),.064 if lv==2 else .078,cm,o); donut((0,0,h_+.05),.078 if lv==2 else .098,.014,cm,o,n=30); tp=V((0,0,h_+.10)); [zap(o,tp,tp+V((x*q,-.03,z_))*(1+.6*act),sd+i*5+(x>0)*3,.005+.003*act,.018) for i,(q,z_) in enumerate(((.10,.09),(-.06,.13),(.16,-.01)) if lv==3 else ((.08,.09),(-.04,.10)))]
    else:            # sack of other people's coins, flipping one
        sk=mat('sack3',(150,108,66),.95,bump=.8,bscale=45,var=.2); sw_=0 if ph is None else .05*sin(ph); up_=0 if ph is None else .075; arm4(b,-1,(-sx,-.01,sz),(-.27,-.02,.50),(-.23,-.16+sw_,.44+up_*.6),.052,gr,wool,mit); b0=b; b=empty((-.01,.03+sw_,up_),b0); b.rotation_euler=(sw_*1.6,.03,0)
        ball((-.24,-.27,.215),(.165,.14,.165),sk,b,lump=.16,seg=36); tube([V((-.235,-.26,.34)),V((-.225,-.25,.395)),V((-.22,-.25,.435))],[.085,.042,.066],sk,b); donut((-.226,-.25,.392),.044,.013,mat('rope',(206,176,120),.9),b,n=22); o=empty((-.245,-.405,.21),b); o.rotation_euler=(-.05,0,-.05); text4('$',(0,0,0),.19,mat('dol',(40,60,44),.8),o)
        R=random.Random(2)
        def coin(q,rt,r=.052): o=empty(q,b); o.rotation_euler=rt; cone((0,0,0),r,r,.016,gold,o,seg=32); [donut((0,0,s_*.008),r*.82,.0045,gold,o,n=28) for s_ in(-1,1)]
        for q in () if ph is not None else ((-.40,-.40,.012),(-.33,-.47,.012),(-.36,-.42,.030),(-.05,-.42,.012),(-.44,-.32,.012)): coin(q,(R.uniform(-.1,.1),R.uniform(-.1,.1),0),.05)
        for q,rt in(((-.19,-.31,.455),(1.1,.3,.2)),((-.245,-.29,.462),(.9,-.4,.0))): coin(q,rt,.042)
        b=b0; m=arm4(b,1,(sx,-.01,sz),(.29,-.06,.54),(.30,-.22,.66),.052,gr,wool,mit); t_=0 if ph is None else ph; coin(m+V((-.01,-.02,.20 if ph is None else .10+.20*abs(sin(t_)))),(1.25+t_*2,.35,0),.066)      # always flipping a coin
    return e
def text4(t,p,size,m,par,rot=(pi/2,0,0),ext=.006):
    c=bpy.data.curves.new('t','FONT'); c.body=t; c.size=size; c.extrude=ext; c.align_x='CENTER'; c.align_y='CENTER'; c.offset=.002; o=bpy.data.objects.new('t',c); bpy.context.scene.collection.objects.link(o); o.data.materials.append(m); o.parent=par; o.location=p; o.rotation_euler=rot; return o
def gman(par,p,k,rot=(0,0,0),icing=True):      # a gingerbread man lying in his own xz plane, facing -y
    o=empty(p,par,k); o.rotation_euler=rot; g=mat('ging',(168,96,44),.85,bump=.5,bscale=40,var=.12); w=mat('icing',(252,248,242),.5,coat=.3); c_=pal()
    ball((0,0,.125),(.060,.020,.058),g,o); tube([V((0,0,.07)),V((0,0,.0)),V((0,0,-.03))],[.034,.050,.046],g,o); [tube([V((0,0,.045)),V((x*.05,0,.045)),V((x*.105,0,.055))],[.026,.026,.028],g,o) for x in(-1,1)]; [tube([V((x*.012,0,-.01)),V((x*.04,0,-.07)),V((x*.058,0,-.12))],[.032,.030,.031],g,o) for x in(-1,1)]
    if icing:
        [ball((x*.021,-.021,.135),.0085,w,o,seg=10) for x in(-1,1)]; tube([V((x,-.021,.108-.004+1.4*x*x*4)) for x in(-.024,-.01,.01,.024)],.0045,w,o); [ball((0,-.052,zz),.011,mat('gb%d'%i,XM[i*3],.3,coat=.5),o,seg=10) for i,zz in enumerate((.035,-.005))]
        for x in(-1,1): tube([V((x*.092,-.028,.030)),V((x*.097,-.031,.055)),V((x*.092,-.028,.080))],.005,w,o); tube([V((x*.028,-.032,-.098)),V((x*.053,-.034,-.092)),V((x*.078,-.028,-.090))],.005,w,o)
def barrel(p=(0,0,0),s=1,rot=0,bad=False,sway=0,act=0,lv=0,blink=False,ammo=True,ph=None,shield=True,door=False):
    """Ginger Fred, and Sheldon when bad: barrel chest, no neck, big beard"""
    e=empty(p,None,s); e['ch']=1; c_=pal(); lea,gold,cr,cw,ln,cream=[c_[k] for k in 'lea gold cr cw ln cream'.split()]; b=empty((0,0,0),e); b.rotation_euler.z=rot
    if not bad: gr,gr2,wool,mit,skin,hr=felt('fg',(112,64,38)),felt('fg2',(72,40,26)),c_['wool'],c_['red'],mat('skin3',(244,188,152),.5,sss=.3),mat('hairF',(176,48,20),.5,bump=.5,bscale=24,var=.16); s1,s2=cr,cw
    else: gr,gr2,wool,mit,skin,hr=felt('sg',(66,92,104),.14),felt('sg2',(40,42,50)),mat('nwool',(150,146,152),.95,bump=1,bscale=30,sheen=.4,var=.25),mat('smit',(120,74,52),.9,bump=.6,bscale=60,var=.2),mat('nskin3',(218,176,138),.6,sss=.2,var=.10,bscale=14),mat('hairS',(48,42,46),.6,bump=.6,bscale=24,var=.2); s1,s2=mat('ss1',(150,150,140),.7),mat('ss2',(60,64,76),.7)
    legs(b,.125,.070,.27,s1,s2,gr2,wool,gold,k=1.16,ph=ph); b=torso(b,ph,sway,act)
    C=Form([(.20,.285,.245,2.5,0),(.27,.315,.275,2.5,-.005),(.38,.335,.295,2.5,-.012),(.48,.325,.285,2.5,-.010),(.58,.295,.25,2.6,-.004),(.66,.245,.205,2.6,0),(.72,.15,.13,2.3,0)]); C.mesh(gr,b,wave=.055 if not bad else .10,k=11 if not bad else 8); Form([(.18,.265,.225,2.5,0),(.28,.29,.25,2.5,0)]).mesh(cream if not bad else mat('nund',(120,112,96),.9,bump=.4,bscale=50,var=.2),b,wave=.055,k=11)
    icg=mat('icing',(252,248,242),.5,coat=.3); srf=lambda a,z,o:(lambda rx,ry,n,oy:V((rx*math.copysign(abs(cos(a))**(2/n),cos(a))*(1+o/rx),oy+ry*math.copysign(abs(sin(a))**(2/n),sin(a))*(1+o/ry),z)))(*C.at(z))
    zb=.375; ring=[srf(i/72*2*pi,zb,.012) for i in range(72)]; bx,by,_n,_oy=C.at(zb); bf=lambda d,k:(zb+d,bx*k,by*k,2.5,_oy); Form([bf(-.040,1.0),bf(-.030,1.03),bf(.030,1.025),bf(.040,.995)]).mesh(lea,b); y=C.y(0,zb)
    if not bad:
        tube([srf(i/96*2*pi,.300+.017*(1 if i%8<4 else -1)*(1-abs((i%4)-2)/2.2),.004) for i in range(96)],.0085,icg,b,cyc=True)      # piped icing round the hem
        ap=mat('apron',(250,244,232),.85,bump=.3,bscale=60); aw=lambda z_:.205 if z_<.42 else .205-.075*min(1,(z_-.42)/.18)
        def f(bm):
            g=[[bm.verts.new((aw(zz)*(i/20-1),C.y(aw(zz)*(i/20-1),zz)-(.020 if abs(zz-zb)>.04 else .034),zz)) for i in range(41)] for zz in [.215+.40*j/40 for j in range(41)]]
            for j in range(40):
                for i in range(40): bm.faces.new((g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i]))
        o=link(mkbm(f),'apron',ap,b); md=o.modifiers.new('s','SOLIDIFY'); md.thickness=.012; md.offset=0
        gman(b,(0,C.y(0,.475)-.040,.455),.86,(-.06,0,0)); [tube([V((x*.205,C.y(.205,zb)-.030,zb-.01)),V((x*.28,C.y(.28,zb)-.02,zb)),V((x*.345,-.02,zb+.005))],.016,ap,b) for x in(-1,1)]
    else:
        box((0,y-.030,zb),(.12,.030,.095),mat('stl3',(150,156,168),.35,metal=1),b,bev=.012); box((0,y-.038,zb),(.068,.030,.048),lea,b,bev=.005); rag(b,C,.15,.545,.095,mat('pt1',(176,104,44),.95,bump=.6,bscale=60),.2,ln); rag(b,C,.12,.27,.085,mat('pt3',(140,60,70),.95,bump=.6,bscale=60),-.25,ln)
    h=empty((0,-.055,.845),b); h.rotation_euler=((-.02 if not bad else -.08)-.06*act,(.04 if not bad else -.05)+.03*sin(sway),0)
    F=Form([(-.21,.15,.13,2.6,-.015),(-.19,.19,.165,2.7,-.015),(-.12,.222,.195,2.7,-.012),(-.03,.228,.205,2.6,-.004),(.05,.222,.205,2.5,0),(.13,.212,.20,2.4,0),(.23,.18,.175,2.2,0)]); F.mesh(skin,h,M=64); g_=lambda x,z_,o=.004:V((x,F.y(x,z_)-o,z_)); ears(h,skin,.205,.02,.11 if not bad else .04,k=.95)
    ex0,ez=.086,.058
    for x in(-1,1):
        if not bad: eye(F,h,x*ex0,ez,(.056,.025,.056),mat('irf',(60,130,86),.15,coat=1),.034,c_=c_,blink=blink); tube([g_(x*(ex0+d),ez+w,.020) for d,w in((-.062,.062),(-.02,.090),(.03,.090),(.082,.060))],[.018,.029,.027,.008],hr,h); ball((x*.158,F.y(x*.158,-.028)+.008,-.028),(.042,.018,.034),mat('chk',(244,150,126),.6,sss=.3),h)
        else: ball((x*ex0,F.y(ex0,ez)+.006,ez-.030),(.056,.022,.028),mat('nbag',(150,100,110),.7),h,rot=(0,0,x*.32)); eye(F,h,x*ex0,ez,(.052,.024,.042),mat('niris',(222,158,20),.15,coat=1),.025,wt=mat('neye',(248,240,196),.15,coat=1),lid=.75,lidm=skin,c_=c_); tube([g_(x*.004,ez+.030,.020),g_(x*.075,ez+.052,.026),g_(x*.165,ez+.078,.010)],[.026,.031,.010],hr,h)      # one long scowling brow
    ns=mat('ns3',(236,148,118),.42,sss=.35) if not bad else mat('nnose',(206,120,96),.5,sss=.3); y=F.y(0,-.02)
    ball((0,y-.030,-.022),(.070,.062,.058) if not bad else (.080,.060,.052),ns,h)
    # beard: a big form hung on the jaw, then locks laid over it
    Bd=Form([(-.40,.05,.05,2.2,-.10),(-.36,.13,.10,2.3,-.095),(-.28,.215,.15,2.4,-.085),(-.19,.255,.185,2.5,-.065),(-.11,.250,.20,2.6,-.035),(-.05,.236,.202,2.6,-.012),(.0,.226,.198,2.6,.004)]) if not bad else Form([(-.31,.10,.08,2.6,-.09),(-.28,.18,.13,2.8,-.085),(-.21,.245,.175,2.8,-.065),(-.12,.255,.20,2.7,-.035),(-.05,.238,.202,2.6,-.012),(.0,.226,.198,2.6,.004)])
    # the face shows through a scoop in the front
    o=Bd.mesh(hr,h,N=128,M=64); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[q for q in bm.faces if q.calc_center_median().y<-.03 and q.calc_center_median().z>-.085+2.4*q.calc_center_median().x**2],context='FACES'); bm.to_mesh(o.data); bm.free()
    R=random.Random(6)
    for row,(z0,n,l) in enumerate(((-.10,9,.13),(-.18,8,.14),(-.26,6,.13)) if not bad else ((-.10,8,.11),(-.19,7,.13))):
        for i in range(n):
            t=(i+.5)/n*2-1; x=t*(.235-.03*row); zz=z0+.09*abs(t)**2*(row==0)-.0*row; cu=.05*(1 if t>=0 else -1) if not bad else .02*R.uniform(-1,1)
            q0=V((x,Bd.y(x*.96,zz)+.006,zz)); z1=max(zz-l,-.395); q1=V((x*.93+cu*.3,Bd.y(max(-.2,min(.2,x*.85)),(zz+z1)/2)-.018,(zz+z1)/2)); q2=V((x*.82+cu*(.9 if not bad else .5),Bd.y(x*.55,z1)-.012,z1+(.02 if not bad else -.02)))
            tube([q0,q1,q2],[.030,.040,.006],hr,h)
    for x in(-1,1):       # moustache
        P=[(x*.008,-.072,.030),(x*.055,-.086,.044),(x*.115,-.090,.040),(x*.165,-.066,.036),(x*.185,-.030,.040)] if not bad else [(x*.008,-.070,.028),(x*.06,-.088,.040),(x*.12,-.120,.034),(x*.155,-.165,.034)]
        tube([g_(max(-.2,min(.2,a)),z_,o_) for a,z_,o_ in P],[.020,.040,.034,.020,.003] if not bad else [.020,.038,.032,.004],hr,h)
    if not bad:           # open smile under the moustache
        X0,X1=-.075,.075; lo=lambda x:-.176+7*x*x; hi_=lambda x:-.112+2.2*x*x; end=lambda f_,g__:lambda x:(f_(x)+g__(x))/2+(f_(x)-g__(x))/2*min(1,max(0,min(x-X0,X1-x)/.03))**.5; A,B=end(lo,hi_),end(hi_,lo); patch(Bd,X0,X1,A,B,mat('mth',(96,26,30),.7),h,off=.068); patch(Bd,X0+.010,X1-.010,lambda x:max(A(x),B(x)-.026),B,mat('th3',(252,249,240),.2,coat=1),h,off=.071); xs=[X0+(X1-X0)*i/20 for i in range(21)]; tube([V((x,Bd.y(x,A(x))-.066,A(x))) for x in xs],.008,hr,h)
    else: [cone((x,Bd.y(x,-.125)-.052,-.118),.018,.010,.040,mat('th5',(236,226,190),.25,coat=1),h,rot=(.1,0,0),seg=12) for x in(-.034,.030)]; tube([V((x,Bd.y(x,-.14)-.044,-.142+1.5*x*x)) for x in(-.07,-.03,.03,.07)],[.006,.011,.011,.006],ln,h)
    for x in(-1,1): Form([(-.10,.030,.05,2.6,0),(.0,.040,.06,3,0),(.13,.034,.065,3,0)]).mesh(hr,h).location=(x*.206,-.055,.01)
    ball((0,.05,.03),(.215,.19,.20),hr,h)
    H,tip=hat(F,h,.150,gr,wool,sway,(lambda r,w:([(0,0,.02),(0,0,.11),(.01,.01,.20),(.075,.02,.275),(.18+w,.01,.27),(.265+w,-.01,.165)],[r,r*.96,r*.78,.125,.080,.040])) if not bad else (lambda r,w:([(0,0,.02),(0,0,.10),(-.02,.01,.185),(-.10,.02,.245),(-.205-w,.01,.205),(-.27-w,-.01,.09)],[r,r*.96,r*.80,.125,.080,.040])),not bad,c_,sit=(-.10,-.04 if not bad else .05))
    ball(tip+V((.008 if not bad else -.008,-.004,-.045)),.066,wool,H,lump=.1)
    if not bad: rr=lambda zz:float(_pc([.02,.11,.20],[1,.96,.78])(zz))*H['rx']+.004; tube([V((.004+cos(a)*rr(z_),sin(a)*rr(z_)*.99+.005,z_)) for a,z_ in [(i/80*2*pi,.112+.018*(1 if i%8<4 else -1)*(1-abs((i%4)-2)/2.2)) for i in range(80)]],.0085,icg,H,cyc=True)
    else: q=empty((.10,-H['ry']*.93-.004,.105),H); q.rotation_euler=(-.12,.25,.35); box((0,0,0),(.085,.014,.075),mat('pt2',(84,116,70),.95,bump=.6,bscale=60),q,bev=.006); [box((.045*max(-1,min(1,1.35*cos(a))),-.009,.040*max(-1,min(1,1.35*sin(a)))),(.006,.006,.026),ln,q,rot=(0,-a+pi/2,0),bev=0) for a in [i/8*2*pi+.39 for i in range(8)]]
    e['H']=H; e['B']=b; e['r']=(H['rx'],H['ry']); e['sw']=float(sway)
    stl=mat('tray',(176,182,194),.32,metal=1,bump=.15,bscale=14)
    def tray(o,w,d,rim=.022): box((0,0,0),(w,.016,d),stl,o,bev=.007); tube([V((x*(w/2-.02)+.0,-.004,z_*(d/2-.02))) for x,z_ in((-1,-1),(0,-1),(1,-1),(1,0),(1,1),(0,1),(-1,1),(-1,0))] and [V((sx_*(w/2)-sx_*.03*(k in(0,)),-.010,0)) for sx_,k in()] or [V((w/2*max(-1,min(1,1.42*cos(a))),-.012,d/2*max(-1,min(1,1.42*sin(a))))) for a in [i/64*2*pi for i in range(64)]],rim*.62,stl,o,cyc=True)
    if not bad:
        J=lambda a,c:L_(a,c,act); m=arm4(b,-1,(-.255,-.01,.585),J((-.40,-.12,.47),(-.42,-.18,.48)),J((-.37,-.30,.52),(-.47,-.40,.52)),.070,gr,wool,mit,bare=skin); two=lv>=1; tw,td=(.46,.34) if not two else (.54,.42)
        o=empty(J((-.355,-.385,.60),(-.46,-.50,.605)),b); o.rotation_euler=(-pi/2+.52-.40*act,.0,.12); tray(o,tw,td)
        if two: q_=empty((0,.060,-.0),o); tray(q_,tw*.98,td*.98); [tube([V((x*tw*.46,.0,0)),V((x*tw*.46,.055,0))],.014,stl,o) for x in(-1,1)]
        if ammo:
            for i,(x,z_) in enumerate(((-.145,-.01),(0,-.01),(.145,-.01)) if not two else ((-.17,.10),(0,.10),(.17,.10),(-.09,-.105),(.09,-.105))): gman(o,(x,-.026,z_),.80 if not two else .74,(0,.08*(i-1),0))
        elif act<.95: gman(b,V(J((-.38,-.56,.70),(-.30,-.80,.86))),.86,(-.4-act,.5*act,.1))       # one leaps off the tray
        m=arm4(b,1,(.255,-.01,.585),J((.42,-.06,.50),(.42,-.02,.58)),J((.43,-.24,.62),(.46,-.14,.78)),.070,gr,wool,mit,bare=skin); o=empty(m+V((.0,-.015,.02)),b); o.rotation_euler=(.20-.25*act,.32+.15*act,0); wd=c_['wood'] if lv<3 else gold
        if lv<2 or lv==3: cone((0,0,.20),.066,.066,.30,wd,o,seg=36); [ball((0,0,z_),(.066,.066,.020),wd,o) for z_ in(.05,.35)]; tube([V((0,0,-.10)),V((0,0,.0)),V((0,0,.05))],[.030,.022,.022],cr,o); tube([V((0,0,.35)),V((0,0,.40)),V((0,0,.46))],[.022,.022,.030],cr,o); ball((0,0,-.11),.032,cr,o); ball((0,0,.47),.032,cr,o)       # rolling pin
        else:       # a fat piping bag of icing
            pk=mat('pipe',(244,120,150),.6,sheen=.3); candy([V((0,0,.02+.02*i)) for i in range(3)],.03,o,pk,cw); lathe([(.030,-.02),(.060,.06),(.105,.20),(.120,.30),(.100,.36),(.040,.40),(.055,.45),(.001,.46)],pk,o,sy=1); [donut((0,0,z_),r__,.008,cw,o,n=28) for z_,r__ in((.10,.073),(.20,.106),(.30,.121))]; q_=empty((0,0,-.10),o); cone((0,0,.02),.012,.032,.10,gold,q_,seg=18); [ball((.0,0,-.05-.022*i),.030-.008*i,icg,q_,seg=14) for i in range(3)]
        if lv>=3:      # portable oven on his back, two chimneys
            ir=mat('ovn',(62,66,78),.45,metal=.7); bk=mat('brick',(168,72,52),.85,bump=.6,bscale=30,var=.2); box((0,.36,.57),(.62,.24,.46),bk,b,bev=.03); box((0,.36,.80),(.66,.27,.05),ir,b,bev=.015); em=mat('emb',(255,110,20),.5,emit=1.6); box((0,.485,.56),(.34,.02,.24),em,b,bev=.02); [box((x*.315,.36,.56),(.02,.14,.18),em,b,bev=.02) for x in(-1,1)]
            for x in(-1,1): cone((x*.27,.36,.98),.052,.052,.34,ir,b,seg=24); donut((x*.27,.36,1.14),.058,.014,gold,b,n=24); [ball((x*(.27+.03*i)+.02*sin(sway+i),.36,1.21+.075*i),.052+.012*i,c_['wool'],b,lump=.15,seg=16) for i in range(2)]
    elif shield:
        o=empty((-.24,-.46+(0 if ph is None else .02*sin(ph)),.385),b); o.rotation_euler=(.06,.10,-.14); tray(o,.56,.64); R=random.Random(9); [box((x,-.016,z_),(.10,.010,.055),mat('dent',(120,126,140),.5,metal=1),o,rot=(0,r,0),bev=.004) for x,z_,r in()]
        ck=mat('ging',(168,96,44),.85,bump=.5,bscale=40,var=.12); burnt=mat('burnt',(74,44,30),.9,bump=.8,bscale=30,var=.3)
        for x,z_,k in () if door else ((-.15,.19,0),(.13,.20,1),(-.14,-.17,1)): cone((x,-.022,z_),.066,.060,.022,burnt if k else ck,o,rot=(pi/2,0,0),seg=28); [ball((x+R.uniform(-.036,.036),-.036,z_+R.uniform(-.036,.036)),.010,mat('choc',(50,28,20),.6),o,seg=8) for _ in range(5)]
        if not door: gman(o,(.03,-.024,.0),1.05,(0,.35,0),False)
        for x,z_ in((-.235,0),(.235,.06)): tube([V((x,-.012,z_-.07)),V((x*1.03,-.05,z_)),V((x,-.012,z_+.07))],.013,stl,o) if 0 else None
        if door:      # armored: the oven door off its hinges
            em=mat('emb',(255,70,0),.5,emit=1.2); dk=mat('stl_dk',(58,62,72),.45,metal=.8); box((0,-.022,-.03),(.44,.016,.36),em,o,bev=.006); [box((.44*(i/6-.5),-.034,-.03),(.018,.018,.38),dk,o,bev=.003) for i in range(7)]; tube([V((-.18,-.02,.25)),V((-.17,-.07,.25)),V((.17,-.07,.25)),V((.18,-.02,.25))],.016,dk,o); [ball((x*.24,-.018,z_*.28),.018,dk,o,seg=12) for x in(-1,1) for z_ in(-1,1)]
        arm4(b,-1,(-.255,-.01,.585),(-.41,-.08,.48),(-.36,-.30,.43),.072,gr,wool,mit)
    if bad:
        if not shield: sw_=0 if ph is None else sin(ph); arm4(b,-1,(-.255,-.01,.585),(-.42,-.04+.08*sw_,.47),(-.40,-.18+.14*sw_,.36),.072,gr,wool,mit)
        m=arm4(b,1,(.255,-.01,.585),(.42,-.04,.46),(.42,-.22,.50),.072,gr,wool,mit); o=empty(m+V((0,-.015,.02)),b); o.rotation_euler=(.25,.30,0); tube([V((0,0,-.12)),V((0,0,.1)),V((0,0,.24))],[.026,.022,.018],c_['wood'],o); box((0,0,.33),(.15,.018,.18),stl,o,bev=.008); [box((x,-.002,.33),(.012,.022,.11),mat('bore',(20,22,30),.8),o,bev=.002) for x in(-.04,0,.04)]       # greasy spatula
    return e
def rank4(e,kind,r):
    "0 plain, 1 armored (kitchen gear), 2 golden, like ranks3.rank"
    import ranks3 as R
    if not r: return e
    bpy.context.view_layer.update(); H,B=e['H'],e['B']; rx,ry=e['r']; cash=kind=='cash'
    if r==1:
        for c in list(H.children):
            if c.name.startswith('form') or (c.type=='MESH' and c.active_material and c.active_material.name.startswith('hair')): continue
            delete_tree(c)
        R.pot(H,rx*1.02,ry*1.05,.26 if cash else .22,.035,handle=1 if cash else -1); w,z=(.175,.645) if cash else (.275,.640); [R.lid(B,(x*w,-.01,z),.105 if cash else .155,(0,x*.95,0)) for x in(-1,1)]
        return e
    F_=mat('foil',(255,212,84),.36,metal=.82,bump=.22,bscale=13,var=.05); F2=mat('foil2',(232,164,44),.38,metal=.82,bump=.22,bscale=13); W=mat('ermine',(250,248,242),.95,bump=1,bscale=26,sheen=.6); V_=mat('velv',(170,14,34),.85,bump=.2,bscale=70,sheen=.25)
    R._swap(e,{'ky':F_,'ky2':F2,'kwool':W,'ksc':V_,'ks1':V_,'sg':F_,'sg2':F2,'nwool':W,'nund':V_,'smit':V_,'tray':mat('gtray',(255,206,84),.24,metal=1,bump=.10,bscale=12)})
    for c in H.children:
        for sl in getattr(c,'material_slots',()):
            if sl.material.name.startswith('foil'): sl.link='OBJECT'; sl.material=V_
    R.crown(H,rx,ry,.045,h=.13,k=1.10)
    if not cash: R.medal(B,(.17,-.315,.50),.062,(-.05,0,.35))
    return e
WHO4={'wattson':(lambda **k:bulbhead(**k)),'cash':(lambda **k:bulbhead(bad=True,**k)),'fred':(lambda **k:barrel(**k)),'sheldon':(lambda **k:barrel(bad=True,**k))}
if __name__=='__main__':       # python3 chars4.py <name|line:name,name..> <samples> <scale> <out.png>
    import sys, lib
    w,smp,sc,out=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),sys.argv[4]; lib._m.clear(); reset(); world((.35,.45,.7),.6); names=w.split(','); n=len(names); gap=1.45
    for i,k in enumerate(names):
        f=WHO4.get(k) or {'cash1':lambda **k:rank4(bulbhead(bad=True,**k),'cash',1),'cash2':lambda **k:rank4(bulbhead(bad=True,**k),'cash',2),'shel1':lambda **k:rank4(barrel(bad=True,door=True,**k),'shel',1),'shel2':lambda **k:rank4(barrel(bad=True,**k),'shel',2),'shelx':lambda **k:barrel(bad=True,shield=False,ph=1.2,**k),'cashw':lambda **k:bulbhead(bad=True,ph=1.2,**k),**{f'{n}{l}{a}':(lambda n=n,l=l,a=a,**k:(bulbhead if n=='w' else barrel)(lv=l,act=1. if a else 0,ammo=not a,**k)) for n in 'wf' for l in range(4) for a in('','x')},'mouthy':lambda **k:elf3(**k),'robot':lambda **k:robot(lv=1,**k),'brrrnard':lambda **k:kin('tall',lv=1,**k),'bowregard':lambda **k:kin('pointy',lv=1,**k),'badmouthy':lambda **k:rogue('naughty',**k),'burnie':lambda **k:rogue('coal',**k),'robin':lambda **k:kin('tall',bad=True,**k)}[k]
        f().location=((i-(n-1)/2)*gap,0,0)
    g=link(mkbm(lambda bm: bmesh.ops.create_grid(bm,x_segments=2,y_segments=2,size=60)),'g',mat('snowg',(208,218,238),.85,bump=.3,bscale=6)); W=gap*n+.15; H_=2.14
    light('SUN',(0,0,5),2.9,(1,.9,.78),.15,rot=(math.radians(48),0,math.radians(-38))); q=light('AREA',(3,5,4),260,(.45,.6,1),3); aim(q,(0,0,.8)); q=light('AREA',(-1,-5,2.5),100+30*n,(1,.95,.9),3+n); aim(q,(0,0,.8)); camera((0,0,.93),max(W,H_),math.radians(12)); render(out,round(900*W/1.6*sc),round(900*H_/1.6*sc),smp)
