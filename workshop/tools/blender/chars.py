from lib import *
V=Vector
def eyes(par,p,dx,r,iris,glow=0,brow=None,tilt=.35):
    w=mat('eyew',(250,250,245),.2,coat=1) if not glow else mat('eg%d%d%d'%iris,iris,.3,emit=glow)
    for s in(-1,1):
        ball((p[0]+s*dx,p[1],p[2]),r,w,par)
        if not glow:
            ball((p[0]+s*dx*.95,p[1]-r*.62,p[2]),r*.6,mat('ir%d%d%d'%iris,iris,.2,coat=1),par); ball((p[0]+s*dx*.93,p[1]-r*.98,p[2]),r*.32,mat('pup',(10,10,14),.1,coat=1),par)
        if brow: tube([V((p[0]+s*(dx-r*1.1),p[1]-r*.9,p[2]+r*(1.1-tilt*2))),V((p[0]+s*dx,p[1]-r*1.1,p[2]+r*1.35)),V((p[0]+s*(dx+r*1.2),p[1]-r*.6,p[2]+r*(1.2+tilt)))],r*.32,brow,par)
def elf(p,s=1,rot=0):
    e=empty(p,None,s,rot); e['ch']=1
    skin=mat('skin',(240,184,150),.5,sss=.25); gr=mat('elfg',(38,140,62),.8,bump=.5,bscale=60,sheen=.4); dk=mat('elfd',(22,84,42),.8); red=mat('red',(200,30,38),.7,bump=.4,bscale=70,sheen=.4)
    wh=mat('fluff',(245,246,250),.95,bump=1,bscale=30,sheen=.6); gold=mat('gold',(245,190,60),.25,metal=1); lea=mat('lea',(92,54,30),.5); wood=mat('wood',(140,88,48),.7,bump=.6,bscale=14,var=.3); hair=mat('hair',(214,120,40),.6)
    # tower platform
    cone((0,0,.12),.5,.46,.24,mat('stone',(120,124,140),.8,bump=.8,bscale=9,snow=.55),e,seg=10,smooth=False)
    cone((0,0,.3),.42,.42,.14,wood,e); 
    b=empty((0,0,.36),e)
    for x in(-1,1):
        tube([V((x*.1,0,.3)),V((x*.11,0,.1))],.07,red,b); ball((x*.12,-.05,.05),(.09,.15,.07),dk,b); tube([V((x*.12,-.16,.06)),V((x*.12,-.23,.09)),V((x*.12,-.21,.15))],[.045,.03,.02],dk,b); ball((x*.12,-.2,.16),.028,gold,b)
    cone((0,0,.42),.24,.13,.36,gr,b); ball((0,0,.26),(.25,.22,.06),wh,b); tube([V((.19*math.cos(a),.17*math.sin(a),.39)) for a in [i*math.pi/6 for i in range(12)]],.03,lea,b,cyc=True); box((0,-.185,.39),(.09,.04,.075),gold,b,bev=.01)
    ball((0,0,.6),(.15,.14,.05),wh,b)
    h=empty((0,0,.8),b)
    ball((0,0,0),(.21,.19,.2),skin,h); ball((0,-.2,-.02),.042,mat('nose',(236,140,115),.5,sss=.3),h)
    for x in(-1,1): 
        cone((x*.25,.02,.02),.06,.005,.2,skin,h,rot=(0,x*1.25,0)); ball((x*.12,-.16,-.06),(.045,.02,.035),mat('chk',(240,130,110),.6),h); ball((x*.15,-.07,.09),(.07,.08,.08),hair,h,lump=.3)
    eyes(h,(0,-.165,.05),.075,.045,(40,110,60),brow=hair,tilt=-.05); tube([V((-.085,-.178,-.07)),V((-.04,-.2,-.125)),V((.04,-.2,-.125)),V((.085,-.178,-.07))],.013,mat('mouth',(120,30,30),.5),h)
    tube([V((.2*math.cos(a),.19*math.sin(a),.12)) for a in [i*math.pi/6 for i in range(12)]],.055,wh,h,cyc=True)
    tube([V((0,0,.12)),V((0,.01,.27)),V((.05,.03,.4)),V((.17,.04,.42)),V((.26,.02,.3))],[.19,.14,.09,.05,.025],gr,h); ball((.27,.01,.27),.055,wh,h)
    # launcher
    tube([V((-.17,0,.55)),V((-.25,-.1,.46)),V((-.12,-.24,.44))],.05,gr,b); tube([V((.17,0,.55)),V((.27,-.08,.46)),V((.18,-.26,.46))],.05,gr,b); ball((-.1,-.26,.44),.055,red,b); ball((.17,-.28,.46),.055,red,b)
    a=empty((.04,-.3,.5),b,1,.35); cone((0,-.05,0),.075,.09,.42,mat('cop',(200,110,60),.25,metal=1),a,rot=(1.45,0,0)); cone((0,-.27,.03),.12,.1,.07,gold,a,rot=(1.45,0,0)); ball((0,-.3,.03),.085,wh,a); ball((0,.1,.06),(.075,.075,.075),mat('glass',(170,220,250),.05,coat=1),a)
    return e
def yeti(p,s=1,rot=0,hair=1):
    e=empty(p,None,s,rot); e['ch']=1; f=mat('yf',(222,236,250),.8,sheen=.5); h=mat('yh',(235,244,255),.6); face=mat('yface',(92,140,190),.6,sss=.2,bump=.4,bscale=30); ice=mat('ice',(150,215,250),.08,coat=1,emit=.25); cl=mat('claw',(40,48,66),.3,coat=1); th=mat('teeth',(250,246,225),.3)
    parts=[]
    B=lambda *a,**k: parts.append(ball(*a,f,e,**k))
    B((0,.02,.62),(.46,.36,.44),lump=.1); B((0,.05,.92),(.52,.38,.32),lump=.1)
    for x in(-1,1):
        B((x*.23,0,.2),(.18,.2,.24)); ball((x*.24,-.13,.06),(.17,.22,.08),face,e)
        for i in(-1,0,1): cone((x*.24+i*.085,-.34,.05),.03,.003,.09,cl,e,rot=(1.6,0,0))
        B((x*.56,-.06,.86),(.2,.2,.24),rot=(0,x*.4,0)); B((x*.66,-.16,.56),(.17,.18,.27),rot=(.3,-x*.1,0)); ball((x*.66,-.27,.3),(.15,.14,.14),face,e)
        for i in(-1,0,1): cone((x*.66+i*.075,-.36,.2),.03,.003,.12,cl,e,rot=(2.7,0,0))
    B((0,-.14,1.14),(.3,.25,.27))
    ball((0,-.31,1.1),(.215,.12,.2),face,e); ball((0,-.42,1.1),(.06,.04,.04),mat('ynose',(40,64,100),.3,coat=1),e)
    ball((0,-.4,.98),(.13,.05,.055),mat('ymouth',(40,16,34),.6),e)
    for x in(-1,1): cone((x*.075,-.45,.97),.024,.002,.085,th,e); 
    for i in(-1,0,1): cone((i*.04,-.45,1.015),.018,.004,.04,th,e,rot=(math.pi,0,0))
    eyes(e,(0,-.41,1.17),.09,.042,(255,214,70),glow=2.5,brow=h,tilt=.5)
    for x in(-1,1): tube([V((x*.2,-.08,1.32)),V((x*.36,-.08,1.42)),V((x*.4,-.1,1.62))],[.07,.05,.008],ice,e)
    for i,(x,z,l) in enumerate([(-.3,1.22,.2),(-.14,1.25,.26),(.06,1.27,.3),(.24,1.22,.22)]): cone((x,.28,z),.07,.004,l,ice,e,rot=(-.6,x*.8,0),seg=6,smooth=False)
    UP=.3
    for o in e.children:
        if o.type=='CURVE': o.location.z+=UP+.12; continue
        z=o.location.z
        if o in parts and abs(o.location.x)<.3 and z<.3: o.location.z=.3; o.scale.z=.38      # legs
        elif o in parts and abs(z-.62)<.01: o.location.z=.86; o.scale.z=.52                  # belly
        elif z>.96 and abs(o.location.x)<.5: o.location.z+=UP+.12                              # head
        elif z>.15: o.location.z+=UP-(.1 if z<.7 else 0)                                      # chest, arms
    if hair:
        for o in parts: fur(o,h,420,.1,kids=30,r=.007,down=.012)
    return e
def krampus(p,s=1,rot=0,hair=1):
    e=empty(p,None,s,rot); e['ch']=1; f=mat('kf',(44,28,30),.8); h=mat('kh',(74,44,40),.5); sk=mat('ksk',(150,44,40),.55,sss=.15,bump=.6,bscale=22); horn=mat('horn',(196,172,130),.45,bump=1,bscale=16,var=.35); cl=mat('claw',(40,48,66),.3,coat=1); th=mat('teeth',(250,246,225),.3); ir=mat('iron',(120,124,136),.35,metal=1); red=mat('rob',(120,16,24),.85,bump=.5,bscale=40,sheen=.5); gold=mat('gold',(245,190,60),.25,metal=1); wick=mat('wick',(150,100,52),.8,bump=1,bscale=50,var=.4)
    parts=[]
    B=lambda *a,**k: parts.append(ball(*a,f,e,**k))
    for x in(-1,1):
        B((x*.2,.02,.46),(.18,.2,.26)); B((x*.22,.06,.24),(.1,.12,.18)); cone((x*.22,-.02,.07),.12,.085,.14,cl,e)
    B((0,.03,.86),(.38,.28,.4)); ball((0,-.13,.98),(.27,.18,.25),sk,e)
    tube([V((.36*math.cos(a),.29*math.sin(a)+.02,.68)) for a in [i*math.pi/6 for i in range(12)]],.05,mat('lea',(92,54,30),.5),e,cyc=True); box((0,-.31,.68),(.15,.05,.12),gold,e,bev=.02); 
    for x in(-1,1):
        B((x*.42,0,1.12),(.19,.19,.18)); tube([V((x*.45,0,1.1)),V((x*.6,-.05,.88)),V((x*.58,-.25,.72))],[.11,.095,.08],sk,e); ball((x*.57,-.3,.7),.1,sk,e)
        for i in(-1,0,1): cone((x*.57+i*.055,-.38,.66),.022,.002,.12,cl,e,rot=(2.0,0,0))
    # cape + basket
    ball((0,.2,.86),(.44,.16,.5),red,e); tube([V((.36*math.cos(a),.24*math.sin(a)+.04,1.23)) for a in [i*math.pi/6 for i in range(12)]],.075,mat('fluff',(245,246,250),.95,bump=1,bscale=30,sheen=.6),e,cyc=True)
    # head
    H=empty((0,-.12,1.42),e); ball((0,0,0),(.235,.23,.25),sk,H); ball((0,-.18,-.08),(.13,.13,.1),sk,H); ball((0,-.3,-.05),(.055,.04,.04),mat('kn',(90,20,22),.4),H)
    ball((0,-.24,-.13),(.12,.08,.045),mat('ymouth',(40,16,34),.6),H)
    for i in(-2,-1,1,2): cone((i*.036,-.31,-.125),.016,.002,.06 if abs(i)==2 else .035,th,H,rot=(math.pi if abs(i)==1 else 0,0,0))
    tube([V((0,-.27,-.16)),V((0,-.36,-.24)),V((.03,-.38,-.34)),V((.06,-.43,-.36))],[.035,.032,.022,.006],mat('tong',(230,60,80),.3,coat=1),H)
    eyes(H,(0,-.19,.07),.095,.042,(255,190,40),glow=3,brow=mat('kh2',(28,18,20),.7),tilt=.6)
    for x in(-1,1):
        tube([V((x*.13,0,.18)),V((x*.26,.02,.34)),V((x*.42,.1,.4)),V((x*.5,.14,.24)),V((x*.44,.0,.08)),V((x*.4,-.1,.14))],[.085,.078,.065,.05,.032,.006],horn,H); cone((x*.27,.02,.0),.06,.004,.2,sk,H,rot=(0,x*1.5,0))
    bd=ball((0,-.13,-.22),(.13,.09,.12),f,H); parts.append(bd); mn=ball((0,.09,.06),(.23,.2,.24),f,H); parts.append(mn)
    # chain + bell
    for i in range(9):
        t=i/8; q=V((-.57-.1*math.sin(t*2),-.34-.04*t,.66-.62*t)); 
        bpy.ops.mesh.primitive_torus_add(major_radius=.05,minor_radius=.016,location=q,rotation=(math.pi/2,0,i%2*math.pi/2)); o=bpy.context.object; o.parent=e; o.data.materials.append(ir); [setattr(z,'use_smooth',True) for z in o.data.polygons]
    for k in range(9): 
        a=(k-4)*.06; tube([V((.57,-.34,.55)),V((.6+a*.5,-.38,.95)),V((.62+a*1.9,-.4+abs(a)*.3,1.35+.04*(k%3)))],[.014,.011,.005],mat('birch',(110,72,44),.8),e)
    tube([V((.55,-.4,.72)),V((.6,-.41,.72))],.05,red,e)
    if hair:
        for o in parts: fur(o,h,300,.075,kids=26,r=.006,down=.012)
    return e
def imp(p,s=1,rot=0):
    e=empty(p,None,s,rot); e['ch']=1; c=mat('coal',(30,30,36),.35,bump=1,bscale=8,var=.5); em=mat('ember',(255,84,8),.5,emit=2.2); fl=mat('flame',(255,150,24),.5,emit=1.8)
    random.seed(4)
    def rock(q,r,sd):
        def f(bm):
            bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1)
            for v in bm.verts: v.co*=1+.32*noise.noise(v.co*1.6+V((sd,2,3)))
        o=link(mkbm(f),'rk',c,e,smooth=False); o.location=q; o.scale=(r,r*.92,r); return o
    ball((0,0,.42),.235,em,e); rock((0,.02,.42),.3,1)
    for i in range(16):
        a=random.random()*6.28; z=random.uniform(-.2,.24); r=math.sqrt(max(0,.27**2-z*z)); rock((r*math.cos(a),r*math.sin(a)+.02,.42+z),random.uniform(.07,.12),i*3)
    for x in(-1,1):
        rock((x*.13,-.02,.08),.1,x+5); tube([V((x*.26,0,.44)),V((x*.4,-.06,.4)),V((x*.42,-.16,.52))],[.05,.04,.04],c,e); rock((x*.42,-.18,.55),.085,x+9)
        ball((x*.42,-.2,.66),(.05,.05,.09),fl,e); cone((x*.15,-.02,.74),.07,.006,.2,c,e,rot=(0,x*.4,0),seg=7,smooth=False)
    ey=mat('impe',(255,176,40),.4,emit=3)
    for x in(-1,1):
        ball((x*.105,-.31,.51),(.075,.03,.042),ey,e,rot=(0,x*.5,0)); ball((x*.095,-.337,.505),(.016,.012,.03),c,e)
        tube([V((x*.02,-.335,.525)),V((x*.1,-.35,.575)),V((x*.2,-.3,.64))],[.03,.036,.02],c,e)
    Z=[V((-.17+.34*k/8,-.335+.05*abs(k-4)/4,.36+.028*(1 if k%2 else -1)+.05*((k-4)/4)**2)) for k in range(9)]
    for k in range(8): tube([Z[k],Z[k+1]],.02,em,e)
    for i in range(7):
        a=i/7*6.28; tube([V((.09*math.cos(a),.09*math.sin(a)+.03,.68)),V((.1*math.cos(a+.6),.1*math.sin(a+.6)+.03,.82)),V((.05*math.cos(a+1.4),.05*math.sin(a+1.4)+.03,.95+.08*(i%3)))],[.05,.04,.004],fl if i%2 else em,e)
    return e
