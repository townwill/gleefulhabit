from chars import *
def base(e,top=None,r=.5):
    cone((0,0,.12),r,r*.92,.24,mat('stone',(120,124,140),.8,bump=.8,bscale=9,snow=.55),e,seg=10,smooth=False)
    cone((0,0,.29),r*.84,r*.84,.12,top or mat('wood',(140,88,48),.7,bump=.6,bscale=14,var=.3),e)
def ring(p,rx,ry,r,m,par,n=16): return tube([V((p[0]+rx*math.cos(a),p[1]+ry*math.sin(a),p[2])) for a in [i*2*math.pi/n for i in range(n)]],r,m,par,cyc=True)
def mint(p,r,par,twist=2.2,n=7,rot=(0,0,0)):
    a=mat('cred',(214,24,34),.25,coat=1); b=mat('cwhite',(248,244,240),.25,coat=1)
    me=mkbm(lambda bm: bmesh.ops.create_uvsphere(bm,u_segments=112,v_segments=48,radius=1)); me.materials.append(b); me.materials.append(a)
    for f in me.polygons:
        c=f.center; t=math.atan2(c.y,c.x)+twist*(c.z); f.material_index=int((t/(2*math.pi)*n*2)//1)%2; f.use_smooth=True
    o=bpy.data.objects.new('mint',me); bpy.context.scene.collection.objects.link(o); o.parent=par; o.location=p; o.scale=(r,)*3; o.rotation_euler=rot; return o
def mortar(p,s=1,rot=0):
    e=empty(p,None,s,rot); e['ch']=1; base(e)
    wood=mat('wood',(140,88,48),.7,bump=.6,bscale=14,var=.3); ir=mat('irond',(58,62,78),.35,metal=.9,bump=.3,bscale=20); gold=mat('gold',(245,190,60),.25,metal=1); cw=mat('cwhite',(248,244,240),.25,coat=1); cr=mat('cred',(214,24,34),.25,coat=1)
    for x in(-1,1):
        box((x*.27,.02,.5),(.09,.5,.3),wood,e,bev=.03); 
        w=empty((x*.36,-.02,.45),e); 
        for r,m,h in((.21,cr,.07),(.15,cw,.085),(.085,cr,.1)): cone((0,0,0),r,r,h,m,w,rot=(0,math.pi/2,0),seg=32)
        cone((x*.42,-.02,.45),.04,.03,.05,gold,e,rot=(0,x*math.pi/2,0))
    b=empty((0,.02,.66),e); b.rotation_euler=(.62,0,0)   # barrel leans toward viewer
    ball((0,0,-.02),(.25,.25,.25),ir,b); cone((0,0,.18),.24,.27,.4,ir,b,seg=40); ring((0,0,.38),.27,.27,.045,gold,b); ring((0,0,.12),.25,.25,.025,gold,b)
    mint((0,0,.46),.245,b,rot=(.3,.2,0))
    # spare candies and fuse
    for x,y,r in((-.36,-.3,.1),(.36,-.3,.1),(.22,-.37,.085)): mint((x,y,.35+r*.9),r,e,n=5,rot=(1.2,x,0))
    return e
def cocoa(p,s=1,rot=0):
    e=empty(p,None,s,rot); e['ch']=1; base(e)
    red=mat('knit',(190,28,38),.9,bump=1,bscale=60,sheen=.5); wh=mat('knitw',(244,240,232),.9,bump=1,bscale=60,sheen=.5); cer=mat('cer',(246,238,224),.18,coat=1); co=mat('cocoa',(140,78,44),.35,coat=.3); mm=mat('marsh',(255,248,240),.8,sss=.3); 
    cone((0,0,.68),.33,.42,.62,cer,e,seg=48); cone((0,0,.64),.35,.425,.4,red,e,seg=48); ring((0,0,.45),.35,.35,.03,wh,e,24); ring((0,0,.84),.425,.425,.03,wh,e,24); ring((0,0,.99),.42,.42,.035,cer,e,24)
    zz=[]
    for i in range(33):
        a=i/32*2*math.pi; z=.6 if i%2 else .72; r=.35+(z-.44)*.19+.014; zz.append(V((r*math.cos(a),r*math.sin(a),z)))
    for i in range(32): tube([zz[i],zz[i+1]],.02,wh,e)
    tube([V((.4,0,.86)),V((.62,0,.9)),V((.7,0,.7)),V((.58,0,.52)),V((.37,0,.55))],.055,cer,e)
    cone((0,0,.975),.4,.4,.06,co,e,seg=48)
    # fountain: tiers of cocoa pouring
    cone((0,0,1.08),.06,.05,.3,cer,e); ball((0,0,1.2),(.2,.2,.045),cer,e); ball((0,0,1.225),(.18,.18,.04),co,e); cone((0,0,1.32),.04,.035,.2,cer,e); ball((0,0,1.42),(.11,.11,.03),cer,e); ball((0,0,1.44),(.095,.095,.07),co,e)
    for i in range(9):
        a=i/9*6.283+.2; c,s_=math.cos(a),math.sin(a); tube([V((c*.16,s_*.16,1.24)),V((c*.215,s_*.215,1.2)),V((c*.235,s_*.235,1.08)),V((c*.24,s_*.24,.98))],[.025,.032,.027,.036],co,e)
    for i in range(6):
        a=i/6*6.283; c,s_=math.cos(a),math.sin(a); tube([V((c*.07,s_*.07,1.45)),V((c*.12,s_*.12,1.41)),V((c*.13,s_*.13,1.24))],[.018,.024,.022],co,e)
    for i in range(7):
        a=i/7*6.283+.5; box((.325*math.cos(a),.325*math.sin(a),1.0),(.1,.1,.08),mm,e,rot=(.3*math.sin(i*3),.3*math.cos(i*2),a),bev=.03)
    tube([V((-.3,-.31,.95)),V((-.31,-.35,.98)),V((-.3,-.37,.85)),V((-.29,-.355,.72))],[.03,.035,.03,.04],co,e)
    tube([V((.24,.12,.95)),V((.36,.2,1.38))],.035,mat('cred',(214,24,34),.25,coat=1),e)
    return e
def surf(c,r,x,z):
    """y on the front of an ellipsoid, for sticking features onto a face"""
    return c[1]-r[1]*math.sqrt(max(0,1-((x-c[0])/r[0])**2-((z-c[2])/r[2])**2))
def reindeer(p,s=1,rot=0,hair=1,happy=0):
    e=empty(p,None,s,rot); e['ch']=1; base(e,mat('hay',(214,176,88),.95,bump=1,bscale=40,var=.3),.56)
    f=mat('rf',(176,116,70),.85,sheen=.4); h=mat('rh',(190,128,80),.7); cr=mat('rfl',(250,232,204),.85,sheen=.4); ch_=mat('rhl',(252,238,214),.7); hoof=mat('hoof',(92,58,42),.5); ant=mat('ant2',(232,204,160),.6); red=mat('scarfr',(206,32,42),.9,bump=1,bscale=55,sheen=.5); gold=mat('gold',(245,190,60),.25,metal=1); dk=mat('rdk',(40,22,18),.08,coat=1); ln=mat('rln',(96,52,38),.6); wt=mat('rex',(255,255,255),.2,emit=1.6); pk=mat('rpk',(244,150,140),.85); ear=mat('rear',(246,186,170),.8)
    b=empty((0,.05,.34),e,1.08); P=[]; C=[]
    P.append(ball((0,.1,.33),(.205,.25,.195),f,b)); C.append(ball((0,-.055,.31),(.14,.12,.145),cr,b))
    for x in(-1,1):
        for y in(-.03,.23): tube([V((x*.115,y,.28)),V((x*.12,y,.16)),V((x*.12,y,.06))],[.075,.066,.066],f,b); cone((x*.12,y,.04),.078,.074,.085,hoof,b)
        for q in((.13,.12,.46),(.17,.22,.4),(.1,.25,.48)): ball((x*q[0],q[1],q[2]),.022,cr,b,seg=10)
    P.append(ball((0,.36,.4),(.05,.05,.06),f,b)); 
    ring((0,.0,.5),.15,.14,.05,red,b,20); ball((0,-.15,.46),.045,gold,b)
    H=empty((0,-.08,.76),b); H.rotation_euler=(-.05,.07,0)
    hc,hr=(0,0,0),(.285,.25,.255); mc,mr=(0,-.185,-.095),(.135,.1,.09)
    P.append(ball(hc,hr,f,H)); ball(mc,mr,cr,H)
    ball((0,surf(mc,mr,0,-.05)-.004,-.047),(.042,.026,.03),dk,H); ball((-.012,surf(mc,mr,0,-.05)-.026,-.037),(.011,.005,.007),wt,H,seg=10)
    S=[(-.068,-.092),(-.05,-.118),(-.025,-.13),(0,-.133),(.025,-.13),(.05,-.118),(.068,-.092)]
    tube([V((x,surf(mc,mr,x,z)-.002,z)) for x,z in S],[.004,.0062,.007,.007,.007,.0062,.004],ln,H)
    tube([V((0,surf(mc,mr,0,z)-.002,z)) for z in(-.07,-.1,-.13)],.005,ln,H)
    for x in(-1,1):
        ex,ez=x*.142,.0; ey=surf(hc,hr,ex,ez); tz=x*.5
        if happy: tube([V((ex+x*0+dx,surf(hc,hr,ex+dx,ez+dz)-.012,ez+dz)) for dx,dz in((-.05,-.012),(-.03,.022),(0,.036),(.03,.022),(.05,-.012))],[.008,.0125,.014,.0125,.008],dk,H)
        else:
            ball((ex,ey,ez),(.044,.026,.058),dk,H,rot=(0,0,tz)); ball((ex-.012,ey-.025,ez+.024),(.014,.007,.017),wt,H,seg=12); ball((ex+.013,ey-.022,ez-.024),(.007,.004,.008),wt,H,seg=10)
        ball((x*.195,surf(hc,hr,x*.195,-.075)+.006,-.075),(.04,.016,.028),pk,H,rot=(0,0,x*.8))
        tube([V((ex+dx,surf(hc,hr,ex+dx,.092+dz)-.012,.092+dz)) for dx,dz in((-.025,0),(0,.012),(.025,.004))],[.004,.008,.004],ln,H)
        P.append(ball((x*.33,.03,.085),(.115,.04,.065),f,H,rot=(0,-x*.12,x*.15))); ball((x*.335,-.004,.083),(.085,.026,.042),ear,H,rot=(0,-x*.12,x*.15))
        Q=[V((x*.1,.02,.21)),V((x*.13,.02,.3)),V((x*.17,.02,.37)),V((x*.165,.01,.44))]; tube(Q,[.032,.032,.031,.028],ant,H); ball(Q[3],.028,ant,H,seg=14)
        tube([V((x*.145,.02,.325)),V((x*.215,.015,.345)),V((x*.245,.01,.385))],[.026,.026,.024],ant,H); ball((x*.245,.01,.385),.024,ant,H,seg=14)
    TF=[]
    for q in((-.03,.23),(.03,.235),(0,.25)): TF.append(ball((q[0],-.05,q[1]),(.035,.05,.04),f,H))
    wood=mat('wood',(140,88,48),.7,bump=.6,bscale=14,var=.3); sn=mat('fluff',(245,246,250),.95,bump=1,bscale=30,sheen=.6)
    for x in(-1,1):
        for y in(-.16,.24): box((x*.47,y,.47),(.07,.07,.34),wood,e,bev=.015); ball((x*.47,y,.65),(.05,.05,.03),sn,e)
        for z in(.44,.56): box((x*.47,.04,z),(.035,.48,.055),wood,e,bev=.01)
    if hair:
        for o in TF: fur(o,h,200,.012,kids=26,r=.004,down=.002)
        for o in C: fur(o,ch_,500,.008,kids=26,r=.004,down=.002)
    return e
def naughty(p,s=1,rot=0):
    e=empty(p,None,s,rot); e['ch']=1
    skin=mat('nskin',(176,190,140),.5,sss=.2); pu=mat('npu',(104,48,150),.8,bump=.5,bscale=60,sheen=.4); dk=mat('nd',(44,28,62),.7); bl=mat('nbl',(28,26,34),.5); gold=mat('gold',(245,190,60),.25,metal=1); fl=mat('nfl',(150,146,160),.95,bump=1,bscale=30,sheen=.5); hair=mat('nhair',(40,34,44),.6); sack=mat('sack',(146,104,62),.9,bump=.8,bscale=45,var=.2)
    for x in(-1,1):
        tube([V((x*.1,0,.3)),V((x*.12,0,.1))],.06,mat('nst',(70,150,70),.7),e); 
        for z in(.14,.22): ring((x*.115,0,z),.058,.058,.014,bl,e,10)
        ball((x*.13,-.06,.06),(.09,.15,.07),bl,e); tube([V((x*.13,-.17,.07)),V((x*.13,-.25,.11)),V((x*.13,-.22,.19))],[.045,.03,.01],bl,e)
    cone((0,0,.43),.25,.13,.38,pu,e)
    ring((0,0,.25),.235,.225,.03,fl,e,20)
    ring((0,0,.42),.2,.18,.03,bl,e); box((0,-.2,.42),(.1,.04,.08),gold,e,bev=.01)
    h=empty((0,-.03,.8),e); ball((0,0,0),(.21,.185,.19),skin,h); tube([V((0,-.17,0)),V((0,-.27,-.015)),V((0,-.33,-.06))],[.045,.035,.01],skin,h)
    for x in(-1,1): cone((x*.28,.02,.04),.065,.003,.28,skin,h,rot=(0,x*1.1,0)); ball((x*.12,-.14,-.08),(.045,.025,.035),mat('nc',(150,150,96),.6),h)
    eyes(h,(0,-.155,.05),.08,.05,(220,170,20),brow=hair,tilt=.65)
    m=mat('ymouth',(40,16,34),.6); tube([V((-.09,-.165,-.07)),V((-.04,-.18,-.112)),V((.05,-.178,-.11)),V((.125,-.145,-.045))],[.012,.03,.03,.012],m,h)
    th=mat('nteeth',(238,228,190),.35)
    for x,y,z,w_,hh in((-.045,-.2,-.103,.03,.03),(-.008,-.207,-.108,.034,.04),(.062,-.196,-.098,.03,.03)): box((x,y,z),(w_,.018,hh),th,h,rot=(0,x*1.5,x*2),bev=.008)
    ring((0,.01,.12),.2,.185,.05,fl,h); tube([V((0,0,.12)),V((-.01,.02,.27)),V((-.07,.04,.38)),V((-.2,.03,.4)),V((-.27,0,.26))],[.185,.13,.085,.045,.02],pu,h); ball((-.275,0,.23),.05,mat('bellb',(120,120,130),.3,metal=1),h)
    box((.07,-.105,.25),(.09,.02,.09),mat('patch',(200,120,50),.9),h,rot=(-.35,.2,.3),bev=.005)
    tube([V((-.14,0,.58)),V((-.27,-.06,.5)),V((-.25,-.2,.52))],.05,pu,e); ball((-.25,-.23,.53),.055,skin,e)
    # stick of coal / slingshot
    w=mat('wood',(140,88,48),.7,bump=.6,bscale=14,var=.3); tube([V((-.25,-.25,.42)),V((-.25,-.26,.68))],.025,w,e)
    for x in(-1,1): tube([V((-.25,-.26,.67)),V((-.25+x*.08,-.26,.74)),V((-.25+x*.09,-.26,.86))],.02,w,e)
    tube([V((-.34,-.26,.84)),V((-.25,-.36,.78)),V((-.16,-.26,.84))],.01,bl,e); ball((-.25,-.36,.78),.045,mat('coal',(30,30,36),.35,bump=1,bscale=8,var=.5),e,lump=.5,seg=8)
    tube([V((.14,0,.58)),V((.27,.02,.6)),V((.24,-.02,.76))],.05,pu,e); ball((.24,-.03,.76),.055,skin,e)
    ball((.29,.2,.56),(.2,.17,.24),sack,e,lump=.25); cone((.25,.08,.79),.05,.09,.1,sack,e,rot=(.5,0,0))
    return e
def bandit(p,s=1,rot=0,hair=1):
    e=empty(p,None,s,rot); e['ch']=1
    g=mat('bg',(112,118,132),.85); gh=mat('bgh',(140,146,160),.6); w=mat('bw',(228,230,234),.85); wh=mat('bwh',(240,242,246),.6); k=mat('bk',(28,28,36),.8); kh=mat('bkh',(36,36,46),.6); red=mat('red',(200,30,38),.7,bump=.4,bscale=70,sheen=.4); gold=mat('gold',(245,190,60),.25,metal=1); sack=mat('sack',(146,104,62),.9,bump=.8,bscale=45,var=.2)
    G=[];W=[];Kk=[]
    G.append(ball((0,.02,.4),(.26,.22,.28),g,e)); W.append(ball((0,-.1,.38),(.18,.14,.22),w,e))
    for x in(-1,1):
        Kk.append(ball((x*.14,-.05,.08),(.09,.14,.075),k,e)); G.append(ball((x*.24,-.07,.52),(.08,.1,.14),g,e,rot=(.6,-x*.5,0))); Kk.append(ball((x*.24,-.2,.47),.065,k,e))
    H=empty((0,-.05,.8),e); G.append(ball((0,0,0),(.25,.2,.19),g,H)); 
    for x in(-1,1):
        W.append(ball((x*.1,-.12,.1),(.09,.07,.045),w,H,rot=(0,x*.35,0))); Kk.append(ball((x*.115,-.145,.015),(.1,.055,.07),k,H,rot=(0,x*.4,0))); W.append(ball((x*.16,-.12,-.085),(.08,.07,.05),w,H))
        G.append(ball((x*.19,.0,.17),(.075,.05,.09),g,H)); ball((x*.19,-.035,.17),(.045,.03,.06),mat('bear',(230,170,170),.8),H)
    ball((0,-.2,-.05),(.075,.09,.055),w,H); ball((0,-.285,-.03),(.036,.028,.028),mat('pup',(10,10,14),.1,coat=1),H)
    eyes(H,(0,-.185,.025),.095,.04,(240,190,60),brow=k,tilt=.3)
    tube([V((-.06,-.24,-.09)),V((0,-.27,-.1)),V((.08,-.23,-.075))],.01,mat('ymouth',(40,16,34),.6),H)
    # beanie
    ball((0,.03,.14),(.2,.17,.15),red,H); ring((0,.02,.15),.195,.17,.035,mat('knitk',(40,40,52),.9,bump=1,bscale=60),H); ball((0,.03,.31),.05,mat('fluff',(245,246,250),.95,bump=1,bscale=30,sheen=.6),H)
    # striped scarf
    ring((0,-.03,.63),.19,.17,.05,mat('scarf',(40,120,70),.9,bump=1,bscale=60),e)
    # ringed tail
    T=[V((-.12,.2,.2)),V((-.3,.28,.2)),V((-.46,.24,.32)),V((-.52,.18,.52)),V((-.48,.14,.68))]
    for i in range(9):
        t=i/8*4; j=min(3,int(t)); q=T[j].lerp(T[j+1],t-j); r=.075+.045*math.sin(i/8*3.0); (G if i%2==0 else Kk).append(ball(q,(r,r,r*.95),g if i%2==0 else k,e))
    # sack with stolen presents over shoulder
    ball((.33,.2,.66),(.27,.23,.28),sack,e,lump=.22); ring((.27,.08,.93),.13,.1,.035,mat('rope',(206,176,120),.9),e); 
    for q,c,c2,r in(((.2,.1,1.02),(198,34,44),(250,214,90),.35),((.38,.14,1.0),(40,120,200),(245,245,250),-.4)):
        o=empty(q,e); o.rotation_euler=(.2,r,r); s_=.17; m2=mat('q%d'%c[0],c2,.3,coat=.5); box((0,0,0),(s_,)*3,mat('p%d'%c[0],c,.4,coat=.5),o,bev=.012); box((0,0,0),(s_*1.03,s_*.22,s_*1.03),m2,o,bev=.003); box((0,0,0),(s_*.22,s_*1.03,s_*1.03),m2,o,bev=.003)
        for x in(-1,1): tube([V((0,0,s_/2)),V((x*.05,0,s_*.95)),V((x*.09,0,s_*.7)),V((0,0,s_/2))],.013,m2,o)
    if hair:
        for l,m in((G,gh),(W,wh),(Kk,kh)):
            for o in l: fur(o,m,170,.04,kids=22,r=.005,down=.006)
    return e
def ghost(p,s=1,rot=0,ph=0):
    e=empty(p,None,s,rot); e['ch']=1
    def gm(n,c,a,em):
        m=mat(n,c,.4,emit=em); b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); b.inputs['Alpha'].default_value=a; return m
    r=gm('gr',(176,214,255),.42,.5); r2=gm('gr2',(214,234,255),.8,.55); f=mat('gf',(232,242,255),.5,emit=.35,sss=.2); gold=mat('gold',(245,190,60),.25,metal=1); fl=mat('gflame',(255,186,60),.4,emit=4); core=mat('gcore',(255,240,190),.4,emit=6)
    # robe: rippling lathe that curls into a tail
    def lathe(rr,m,k):
        def fn(bm):
            N=56; M=22; pr=None
            for j in range(M+1):
                t=j/M; z=1.12-.98*t; rad=rr*(.13+.27*math.sin(math.pi*min(1,t*1.15+.12))**.8)*(1-t**3*.72); cx=.22*t*t*math.sin(t*3)+.05*t*t*math.sin(ph); cy=.12*t*t
                rg=[bm.verts.new((cx+rad*(1+k*t*math.sin(7*a+t*4+ph))*math.cos(a),cy+rad*.85*(1+k*t*math.sin(7*a+t*4+ph))*math.sin(a),z+.07*t*math.sin(5*a+ph))) for a in [i/N*6.2832 for i in range(N)]]
                if pr: [bm.faces.new((pr[i],pr[(i+1)%N],rg[(i+1)%N],rg[i])) for i in range(N)]
                pr=rg
        return link(mkbm(fn),'robe',m,e)
    lathe(1,r,.16); lathe(.72,r2,.22)
    ring((0,0,.82),.27,.24,.03,gold,e); tube([V((.03,-.25,.82)),V((.06,-.3,.66)),V((.05,-.31,.5))],.018,gold,e); tube([V((-.02,-.25,.82)),V((-.03,-.3,.7)),V((-.05,-.31,.6))],.018,gold,e)
    h=empty((0,-.02,1.28),e); ball((0,0,0),(.19,.175,.2),f,h); ball((0,-.175,-.02),(.026,.028,.026),f,h)
    for x in(-1,1):
        ball((x*.075,-.16,.03),(.036,.022,.05),mat('ge',(38,60,130),.2,coat=1),h); ball((x*.075-.01,-.182,.05),.011,mat('gew',(255,255,255),.2,emit=2),h); tube([V((x*.035,-.17,.105)),V((x*.075,-.17,.125)),V((x*.12,-.15,.1))],.01,mat('gb',(120,150,210),.6),h)
        tube([V((x*.12,.06,.16)),V((x*.23,.05,.02)),V((x*.21,.06,-.18)),V((x*.3,.1,-.34))],[.08,.075,.055,.008],r2,h)
        tube([V((x*.13,0,1.05)),V((x*.3,-.08,.98)),V((x*.4,-.2,1.0))],[.07,.085,.11],r,e); tube([V((x*.36,-.16,.99)),V((x*.45,-.25,1.02))],[.04,.035],f,e); ball((x*.46,-.26,1.02),.05,f,e)
    ball((0,-.165,-.09),(.03,.02,.035),mat('gm',(60,80,150),.5),h)
    # candle crown
    ring((0,0,.15),.15,.14,.022,gold,h); cone((0,0,.23),.05,.045,.13,mat('wax',(255,248,232),.5,sss=.3),h)
    tube([V((0,0,.28)),V((0,0,.37)),V((.02,0,.46)),V((0,0,.58))],[.03,.065,.045,.003],fl,h); ball((0,-.03,.355),(.025,.03,.05),core,h)
    # holly in hand
    lf=mat('holly',(30,120,60),.4,coat=.5); br=mat('berry',(220,24,34),.2,coat=1)
    for a in(-.9,-.2,.5): 
        for t in range(3): ball((.47+math.sin(a)*(.07+t*.05),-.3,1.06+math.cos(a)*(.07+t*.05)),(.045-.008*t,.012,.045-.004*t),lf,e,seg=6)
    for d in((0,0),(.045,.02),(-.03,.04)): ball((.47+d[0],-.33,1.07+d[1]),.026,br,e)
    # extinguisher cap in other hand
    cone((-.47,-.29,1.07),.1,.01,.24,mat('cap',(170,176,190),.25,metal=1),e,seg=24)
    return e
def truck(p,s=1,rot=0):
    e=empty(p,None,s,rot); e['ch']=1
    red=mat('tred',(186,28,30),.35,coat=.8,bump=.15,bscale=10,snow=.05); dk=mat('tdk',(40,42,52),.6,metal=.4); ch=mat('chr',(206,212,222),.15,metal=1); gl=mat('tgl',(70,110,150),.08,coat=1); ty=mat('tyre',(24,24,28),.9,bump=.6,bscale=30); hl=mat('hlamp',(255,226,150),.3,emit=5); bark=mat('tbark',(92,62,42),.95,bump=1,bscale=16,var=.35,snow=.05); end=mat('tend',(222,176,116),.8,bump=.3,bscale=20); rg=mat('tring',(166,112,64),.8); sn=mat('snowt',(240,245,253),.8,bump=.6,bscale=9); gold=mat('gold',(245,190,60),.25,metal=1)
    # faces -Y (toward viewer)
    box((0,.85,.3),(.5,3.0,.1),dk,e)
    for y in(-.45,.5,.86,1.72,2.08):
        for x in(-1,1): cone((x*.34,y,.2),.2,.2,.15,ty,e,rot=(0,math.pi/2,0),seg=28); cone((x*.42,y,.2),.1,.08,.03,ch,e,rot=(0,x*math.pi/2,0),seg=16)
    for x in(-1,1): tube([V((x*.35,-.72,.28)),V((x*.35,-.6,.44)),V((x*.35,-.4,.46)),V((x*.35,-.22,.36))],.075,red,e)
    box((0,-.5,.52),(.52,.5,.32),red,e,bev=.09,seg=5); box((0,-.1,.72),(.68,.46,.72),red,e,bev=.09,seg=5); box((0,-.1,1.1),(.74,.54,.07),sn,e,bev=.035)
    box((0,-.335,.86),(.54,.03,.25),gl,e,bev=.03); box((0,-.35,.86),(.03,.03,.26),red,e,bev=0)
    for x in(-1,1): box((x*.345,-.1,.86),(.02,.28,.23),gl,e,bev=.02); ball((x*.27,-.73,.5),(.075,.05,.075),hl,e); ring((x*.27,-.735,.5),.075,.0,.001,ch,e,8); cone((x*.27,-.71,.5),.095,.095,.05,ch,e,rot=(math.pi/2,0,0)); tube([V((x*.4,.2,.4)),V((x*.4,.2,1.32))],.04,ch,e)
    # grille = angry teeth
    box((0,-.755,.5),(.3,.03,.26),dk,e,bev=.02)
    for i in range(6): cone((-.115+i*.046,-.775,.585),.022,.003,.1,ch,e,rot=(math.pi,0,0),seg=4); cone((-.115+i*.046,-.775,.41),.022,.003,.1,ch,e,seg=4)
    box((0,-.8,.27),(.74,.08,.12),ch,e,bev=.03)
    for x in(-1,1): tube([V((x*.05,-.355,1.0)),V((x*.26,-.355,1.05))],.03,dk,e)
    ring((0,-.8,.3),.0,.0,.001,ch,e,8)
    # wreath
    tube([V((.1*math.cos(a),-.8,.27+.1*math.sin(a))) for a in [i*math.pi/6 for i in range(12)]],.035,mat('elfg2',(30,110,56),.6),e,cyc=True); ball((0,-.84,.18),.035,mat('red',(200,30,38),.7,bump=.4,bscale=70,sheen=.4),e)
    # logs
    for x in(-1,1):
        for y in(.45,1.2,1.95): tube([V((x*.4,y,.3)),V((x*.4,y,1.0))],.03,dk,e)
    for x,z in((-.25,.5),(0,.5),(.25,.5),(-.125,.72),(.125,.72),(0,.94)):
        tube([V((x,.27,z)),V((x,1.3,z)),V((x,2.35,z))],.125,bark,e); cone((x,.262,z),.108,.108,.02,end,e,rot=(math.pi/2,0,0)); cone((x,2.355,z),.108,.108,.02,end,e,rot=(math.pi/2,0,0))
    ball((0,1.3,1.06),(.09,.95,.035),sn,e,lump=.4)
    for x in(-1,1): ball((x*.17,1.3,.835),(.06,.92,.03),sn,e,lump=.4)
    return e
