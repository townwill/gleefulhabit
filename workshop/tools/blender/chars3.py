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
def elf3(p=(0,0,0),s=1,rot=0,lv=0,act=0,sway=0,ammo=True,blink=False,spin=0,hair=1):
    """lv 0 throws by hand, 1 slingshot, 2 launcher, 3 gatling. act 0 = ready, 1 = just fired. No stand: he stands right on the snow (Will)."""
    e=empty(p,None,s); e['ch']=1
    felt=lambda n,c:mat(n,c,.9,bump=.22,bscale=85,sheen=.7,var=.06)
    gr=felt('fgreen',(34,122,58)); gr2=felt('fgreen2',(22,88,44)); skin=mat('skin3',(246,196,164),.5,sss=.3); red=mat('knit3',(196,26,36),.9,bump=.7,bscale=60,sheen=.6); cream=mat('cream3',(248,240,226),.85,bump=.3,bscale=60,sheen=.4)
    hr=mat('hair3',(176,84,34),.45,bump=.25,bscale=30,var=.15); fl=mat('fl3',(246,248,252),.95,sheen=.5); flh=mat('flh3',(252,253,255),.7); lea=mat('lea3',(70,40,26),.45,bump=.3,bscale=40); gold=mat('gold',(245,190,60),.22,metal=1); wood=mat('wd3',(150,92,48),.55,bump=.4,bscale=22,var=.25); snow=mat('sb3',(246,250,255),.8,bump=.4,bscale=22,sss=.2,emit=.05); cr=mat('cred',(214,24,34),.2,coat=1); cw=mat('cwhite',(248,244,240),.2,coat=1)
    F=[]
    def fluff(o,n=900,l=.032): F.append((o,n,l)); return o
    b=empty((0,0,0),e); b.rotation_euler.z=rot
    # legs: striped stockings, curled shoes with bells
    for x in(-1,1):
        for i in range(5): cone((x*.088,0,.09+.036*i),.05,.05,.037,cr if i%2==0 else cw,b)
        ball((x*.095,-.035,.05),(.075,.115,.06),gr2,b); tube([V((x*.095,-.12,.05)),V((x*.1,-.2,.07)),V((x*.1,-.215,.14)),V((x*.1,-.165,.155))],[.045,.034,.022,.012],gr2,b); ball((x*.1,-.155,.16),.027,gold,b,seg=16); donut((x*.09,.0,.092),.056,.017,cream,b,n=20)
    # coat with a pointed hem, belt, brass buttons
    lathe([(.232,.185),(.222,.24),(.196,.31),(.176,.37),(.166,.44),(.14,.52),(.09,.575)],gr,b,.86,wave=.05,k=9); lathe([(.215,.17),(.20,.25),(.17,.33)],cream,b,.86,wave=.05,k=9)
    donut((0,0,.352),.176,.024,lea,b,ry=.152); box((0,-.182,.352),(.092,.022,.076),gold,b,bev=.01); box((0,-.19,.352),(.05,.022,.036),lea,b,bev=.004)
    for z in(.425,): ball((0,-.147,z),.018,gold,b,seg=14)
    # scarf with one tail blowing back
    donut((0,-.005,.56),.125,.05,red,b,ry=.115,rot=(.06,0,0)); q=.05*sin(sway)
    T=[V((-.1,-.1,.55)),V((-.17,-.12,.47)),V((-.235,-.08+q,.405)),V((-.31,-.04+q*2,.39))]
    for i,(u,v) in enumerate(zip(T,T[1:])): tube([u,u.lerp(v,.5),v],[.042,.045,.045],red,b)
    d=T[3]-T[2]; tube([T[2].lerp(T[3],.55),T[2].lerp(T[3],.8)],.048,cream,b)
    # head
    h=empty((0,-.02,.815),b); h.rotation_euler=(-.03+.03*sin(sway)-.08*act,.05+.04*sin(sway),0); hc,hr_=(0,0,0),(.268,.24,.236); ball(hc,hr_,skin,h,seg=48)
    S=lambda x,z:surf(hc,hr_,x,z)
    wt=mat('ew3',(252,252,250),.12,coat=1); ir=mat('ei3',(52,150,84),.15,coat=1); ir2=mat('ei4',(22,82,48),.15,coat=1); pu=mat('ep3',(14,16,18),.05,coat=1); hi=mat('eh3',(255,255,255),.2,emit=2.2); ln=mat('el3',(74,38,24),.6); bl=mat('bl3',(244,150,132),.75); 
    for x in(-1,1):
        ex,ez=x*.108,-.012; y=S(ex,ez); tz=x*.42
        if blink: tube([V((ex+dx,S(ex+dx,ez+dz)-.006,ez+dz)) for dx,dz in((-.055,-.01),(-.03,.02),(0,.032),(.03,.02),(.055,-.01))],[.006,.011,.012,.011,.006],ln,h)
        else:
            ball((ex,y+.004,ez),(.062,.024,.078),wt,h,rot=(0,0,tz)); ball((ex-x*.006,y-.012,ez-.004),(.047,.015,.062),ir2,h,rot=(0,0,tz)); ball((ex-x*.006,y-.0165,ez-.014),(.04,.013,.046),ir,h,rot=(0,0,tz)); ball((ex-x*.007,y-.022,ez-.002),(.027,.0105,.038),pu,h,rot=(0,0,tz))
            ball((ex-.02,y-.031,ez+.027),(.0155,.006,.018),hi,h,seg=14); ball((ex+.016,y-.029,ez-.03),(.008,.004,.009),hi,h,seg=10)
            tube([V((ex+dx,S(ex+dx,ez+dz)-.022,ez+dz)) for dx,dz in((-x*.05,.046),(-x*.02,.076),(x*.02,.078),(x*.054,.052),(x*.072,.05))],[.005,.010,.011,.009,.003],ln,h)
        up=.016 if x>0 else 0     # one raised brow = a bit of swagger
        tube([V((x*(.108+dx),S(x*(.108+dx),.10+dz+up)-.008,.10+dz+up)) for dx,dz in((-.05,-.004 if x<0 else .004),(0,.012),(.052,-.004))],[.009,.0135,.006],hr,h)
        ball((x*.178,S(x*.178,-.088)+.007,-.088),(.044,.014,.03),bl,h,rot=(0,0,x*.75))
        for fx,fz in((.148,-.062),(.172,-.058),(.16,-.076)): ball((x*fx,S(x*fx,fz),fz),.0052,mat('fr3',(204,128,92),.8),h,seg=8)
        # ears
        Q=[V((x*.235,.02,-.01)),V((x*.31,.03,.03)),V((x*.40,.045,.085)),V((x*.47,.06,.14))]; tube(Q,[.05,.062,.036,.004],skin,h); tube([V((v.x,v.y-.034+.012*i,v.z)) for i,v in enumerate(Q[:3])],[.004,.030,.010],mat('er3',(236,150,126),.6,sss=.2),h)
        for i,(a0,a1,z1) in enumerate(((.225,.262,-.05),(.205,.25,-.015))): tube([V((x*.215,-.07-.03*i,.10)),V((x*(a1+.004),-.075-.035*i,.045)),V((x*a0*1.09,-.085-.03*i,z1))],[.034,.03,.004],hr,h)
    ball((0,S(0,-.052)-.012,-.052),(.03,.027,.026),mat('ns3',(240,164,138),.45,sss=.3),h)
    M=[(-.058,-.112),(-.03,-.130),(0,-.134),(.034,-.124),(.066,-.098)]; tube([V((x,S(x,z)-.003,z)) for x,z in M],[.004,.0075,.008,.0075,.004],ln,h); tube([V((x,S(x,z)-.002,z)) for x,z in((.062,-.107),(.072,-.096),(.076,-.082))],[.003,.005,.003],ln,h)
    # swept fringe, back of the hair
    for x0,x1,z1,r in((-.10,-.165,.095,.034),(-.03,-.10,.098,.036),(.04,-.02,.108,.036),(.11,.07,.115,.034)): tube([V((x0+.03,-.15,.185)),V(((x0+x1)/2+.02,S((x0+x1)/2,.135)-.018,.135)),V((x1,S(x1,z1)-.01,z1))],[r,r*.9,.004],hr,h)
    ball((0,.035,.0),(.262,.225,.2),hr,h,lump=.05)
    # hat: floppy felt cone, fur brim, pom-pom, holly
    H=empty((0,.015,.135),h); H.rotation_euler=(-.13,.05,0); fluff(donut((0,0,.01),.232,.05,fl,H,ry=.208),1500,.024); w=.03*sin(sway+1)
    tube([V((0,0,-.02)),V((0,.0,.10)),V((.01,.01,.22)),V((.08,.02,.325)),V((.19+w,.01,.325)),V((.262+w,-.01,.22))],[.235,.21,.155,.10,.062,.03],gr,H); fluff(ball((.272+w,-.015,.18),.058,fl,H),600,.022)
    lf=mat('holly',(26,104,50),.35,coat=.6); br=mat('berry',(214,20,32),.12,coat=1)
    for a in(-.95,.75): 
        c=V((-.13,-.245,.03)); tube([c,c+V((sin(a)*.045,-.006,cos(a)*.035)),c+V((sin(a)*.10,.004,cos(a)*.07))],[.012,.028,.003],lf,H)
    for dx,dz in((-.014,-.006),(.016,-.002),(0,.022)): ball((-.13+dx,-.262,.03+dz),.0175,br,H,seg=14)
    if lv>=2:   # goggles pushed up on the hat
        gl=mat('lens',(96,190,236),.04,coat=1,emit=.25)
        for x in(-1,1): 
            g=empty((x*.072+.01,-.205,.118),H); g.rotation_euler=(pi/2-.25,0,x*.28); donut((0,0,0),.056,.017,gold,g,n=28); cone((0,0,-.004),.054,.05,.018,gl,g,seg=28)
        box((.01,-.222,.118),(.03,.02,.02),gold,H,bev=.006); donut((0,.0,.108),.206,.014,lea,H,ry=.19)
    # arms
    def arm(x,el,hd):
        P=[V((x*.075,0,.5)),V((x*.13,-.01,.485)),V(el),V(hd)]; tube([P[0],P[1],P[2],P[2].lerp(P[3],.55),P[3]],[.055,.062,.064,.06,.056],gr,b)
        d=(P[3]-P[2]).normalized(); c=donut(P[3],.046,.024,fl,b,n=22); c.rotation_mode='QUATERNION'; c.rotation_quaternion=d.to_track_quat('Z','Y'); fluff(c,420,.013)
        m=P[3]+d*.055; ball(m,.058,red,b); ball(m+V((-x*.04,-.02,.028)),.024,red,b,seg=14); return m
    sbl=lambda q,r=.08:ball(q,r,snow,b,lump=.10,seg=28)
    if lv<2:
        for q in((-.34,.10,.05),(-.25,.18,.05),(-.35,.215,.045),(-.31,.155,.135)): ball(q,.066,snow,e,lump=.10,seg=24)
    if lv==0:
        if act<.5: arm(-1,(-.23,-.05,.40),(-.24,-.17,.42)); m=arm(1,(.27,-.03,.45),(.335,-.12,.565))
        else: arm(-1,(-.24,.0,.41),(-.27,-.07,.36)); m=arm(1,(.2,-.17,.52),(.10,-.32,.50))
        if ammo and act<.5: sbl(m+V((.012,-.035,.10)),.088)
    if lv==1:
        m=arm(-1,(-.2,-.14,.44),(-.13,-.30,.49)); B=m+V((0,-.02,0)); tube([B+V((0,0,-.10)),B,B+V((0,0,.075))],[.026,.024,.028],wood,b)
        tips=[]
        for x in(-1,1): tube([B+V((0,0,.065)),B+V((x*.055,0,.105)),B+V((x*.082,0,.165)),B+V((x*.084,0,.215))],[.026,.024,.021,.02],wood,b); tips.append(B+V((x*.084,-.0,.20))); donut(B+V((x*.084,0,.195)),.021,.007,cr,b,n=16)
        pu_=V((.10,-.20,.61)) if act<.5 else B+V((0,-.07,.2)); hd=(.215,-.155,.545) if act<.5 else (.23,-.13,.5); arm(1,(.255,-.02,.44),hd)
        for t in tips: tube([t,t.lerp(pu_,.5),pu_],[.011,.0095,.011],mat('rub',(150,40,34),.5),b)
        box(pu_,(.09,.03,.06),lea,b,bev=.012)
        if ammo and act<.5: sbl(pu_+V((0,-.05,.01)),.07)
    if lv>=2:
        k=.10*act; g=empty((.06,-.19+k,.415),b); g.rotation_euler=(-.10-.08*act,0,.10); A=lambda q:V(g.location)+g.rotation_euler.to_matrix()@V(q)
        arm(-1,(-.2,-.1,.38),A((-.085,-.10,-.02))); arm(1,(.26,.0,.38),A((.09,.045,-.03)))
        Y=lambda q,r1,r2,l,m,n=32:cone(q,r1,r2,l,m,g,rot=(pi/2,0,0),seg=n)
        box((0,.1,-.02),(.07,.16,.09),wood,g,bev=.025); Y((0,.03,0),.085,.085,.12,gold)
        if lv==2:
            for i in range(6): Y((0,-.05-.045*i,0),.074,.074,.046,cr if i%2==0 else cw)
            Y((0,-.335,0),.074,.115,.07,gold); donut((0,-.37,0),.108,.018,gold,g,rot=(pi/2,0,0)); Y((0,-.374,0),.095,.095,.004,mat('bore',(20,22,30),.8))
            if ammo and act<.5: ball((0,-.365,0),.088,snow,g,lump=.08)
        else:
            sp=empty((0,-.05,0),g); sp.rotation_euler=(pi/2,0,0); r=empty((0,0,0),sp); r.rotation_euler.z=spin; steel=mat('stl3',(196,206,222),.18,metal=1)
            for i in range(6): a=i/6*2*pi; cone((.078*cos(a),.078*sin(a),.15),.036,.036,.36,cr if i%2 else cw,r,seg=20); donut((.078*cos(a),.078*sin(a),.33),.032,.009,gold,r,n=18); ball((.078*cos(a),.078*sin(a),.325),.027,snow,r,seg=12)
            for z in(.02,.26): donut((0,0,z),.118,.017,gold,r)
        hz=.12; cone((0,.03,hz),.045,.11,.09,gold,g,seg=32); donut((0,.03,hz+.045),.108,.013,gold,g)     # hopper full of snowballs
        for q in((-.05,.0,.165),(.05,.0,.165),(0,.075,.165),(0,.02,.215)): ball(q,.05,snow,g,lump=.1,seg=18)
    if hair:
        for o,n,l in F: fur(o,flh,n,l,kids=34,r=.0032,clump=.55,rough=.012,down=.002)
    return e
