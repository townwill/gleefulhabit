"""Moves the layers from film_layers.py and films them: python3 film_cut.py [shot ...]  -> out/film/cut/<shot>.mp4 (1280x720, 30 fps)
python3 film_cut.py still <shot> <seconds> -> /tmp/still.png.   film_sound.py makes the sound and joins everything."""
import cv2,numpy as np,json,math,sys,os,glob,subprocess,random
from PIL import Image,ImageDraw,ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__))); cv2.setNumThreads(1)
W,H=1600,900; OW,OH=1280,720; FPS=30; sin,cos,pi=math.sin,math.cos,math.pi
LEN={'1':6,'2':5,'3':5,'4':4.5,'5a':4,'5b':4,'5c':4,'6':5.5,'7':3,'8':4}
cl=lambda x,a=0,b=1:max(a,min(b,x)); ease=lambda x:(lambda x:x*x*(3-2*x))(cl(x)); out=lambda x:1-(1-cl(x))**3; back=lambda x:(lambda x:1+2.7*(x-1)**3+1.7*(x-1)**2)(cl(x)); lerp=lambda a,b,u:a+(b-a)*u
F='/usr/share/fonts/opentype/inter/Inter-%s.otf'
# ---------- pictures ----------
class Spr:
    def __init__(s,a,foot):           # a = RGBA uint8, full frame
        al=a[...,3].copy(); al[al<10]=0; ys,xs=np.where(al>0); s.x,s.y=xs.min(),ys.min(); a=a[s.y:ys.max()+1,s.x:xs.max()+1]; al=al[s.y:ys.max()+1,s.x:xs.max()+1]
        s.a=al; s.c=cv2.cvtColor(a[...,:3],cv2.COLOR_RGB2BGR); s.c=(s.c.astype(np.uint16)*al[...,None]//255).astype(np.uint8); s.foot=foot
class Set:
    def __init__(s,n):
        d=f'out/film/L/{n}/'; s.bg=cv2.imread(d+'bg.png'); s.pos=json.load(open(d+'pos.json')); s.p={}
        for f in glob.glob(d+'*_*.png'):
            k=os.path.basename(f)[:-4]; im=np.asarray(Image.open(f).convert('RGBA')).copy()
            if n=='4': im[...,3]=(np.clip(im[...,3].astype(np.int32)-34,0,221)*255//221); im[752:,:402,3]=0; im[778:,:434,3]=0; im[800:,:458,3]=0      # shot 4 was drawn with real shadows: drop the faint haze and the snowball pile
            s.p[k]=Spr(im,s.pos[k.rsplit('_',1)[0]][0])
def blend(cv,c,a,M,op=1,tint=None):
    h,w=a.shape; P=np.array([[0,0,1],[w,0,1],[0,h,1],[w,h,1]]).T; Q=M@P; x0,y0=max(0,int(Q[0].min())-1),max(0,int(Q[1].min())-1); x1,y1=min(cv.shape[1],int(Q[0].max())+2),min(cv.shape[0],int(Q[1].max())+2)
    if x1<=x0 or y1<=y0: return
    m=M.copy(); m[0,2]-=x0; m[1,2]-=y0; A=cv2.warpAffine(a,m,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR).astype(np.float32)*(op/255)
    C=np.float32(tint)*A[...,None] if tint is not None else cv2.warpAffine(c,m,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR).astype(np.float32)*op
    R=cv[y0:y1,x0:x1]; R[:]=np.clip(R*(1-A[...,None])+C,0,255).astype(np.uint8)
def mat_(s,dx,dy,sx,sy,rot,at=None):
    fx,fy=at or s.foot; c_,s_=cos(rot),sin(rot); L=np.array([[c_*sx,-s_*sy],[s_*sx,c_*sy]]); o=np.array([s.x-fx,s.y-fy]); t=L@o+np.array([fx+dx,fy+dy]); return np.hstack([L,t[:,None]])
def put(cv,s,dx=0,dy=0,sx=1,sy=1,rot=0,op=1,sh=.34,at=None,clip=None):
    M=mat_(s,dx,dy,sx,sy,rot,at)
    if sh:     # shadow lies along the sun, stays on the ground when he jumps
        fx,fy=s.foot[0]+dx,s.foot[1]; k=np.array([[1,-.72],[0,.17]]); t=np.array([fx+dy*.0,fy])-k@np.array([fx,fy+dy]); S=np.hstack([k@M[:,:2],(k@M[:,2]+t)[:,None]]); blend(cv,None,cv2.GaussianBlur(s.a,(0,0),3),S,sh*op*(1-cl(-dy/500)),(78,52,48))
    if clip is not None: a=s.a.copy(); a[:,max(0,int(clip-s.x)):]=0; c=s.c.copy(); c[:,max(0,int(clip-s.x)):]=0; blend(cv,c,a,M,op)
    else: blend(cv,s.c,s.a,M,op)
TX={}
def text(cv,s,x,y,size,col='#ffffff',op=1,sc=1,rot=0,wt='ExtraBold'):
    k=(s,size,col)
    if k not in TX:
        f=ImageFont.truetype(F%wt,size); st=max(4,size//9); b=f.getbbox(s,stroke_width=st); im=Image.new('RGBA',(b[2]-b[0]+8,b[3]-b[1]+8)); ImageDraw.Draw(im).text((4-b[0],4-b[1]),s,font=f,fill=col,stroke_width=st,stroke_fill='#14261c'); a=np.asarray(im); al=a[...,3]; TX[k]=((cv2.cvtColor(a[...,:3],cv2.COLOR_RGB2BGR).astype(np.uint16)*al[...,None]//255).astype(np.uint8),al.copy())
    c,a=TX[k]; h,w=a.shape; c_,s_=cos(rot)*sc,sin(rot)*sc; L=np.array([[c_,-s_],[s_,c_]]); t=np.array([x,y])-L@np.array([w/2,h/2]); blend(cv,c,a,np.hstack([L,t[:,None]]),op)
def caption(o,s,t,a,b,y=668,size=40,col='#ffffff'):
    if a<t<b: text(o,s,OW/2,y+14*(1-out((t-a)/.3)),size,col,min(cl((t-a)/.25),cl((b-t)/.2)))
def label(o,s,x,y,t,a,b,col='#ffd34d'):
    if a<t<b: text(o,s,OW/2,648,62,col,cl((b-t)/.15),max(.01,back((t-a)/.28)),-.05)
def blob(cv,x,y,r,col,op=1):
    r=max(1,r); x0,y0,x1,y1=[int(v) for v in(max(0,x-r-1),max(0,y-r-1),min(cv.shape[1],x+r+2),min(cv.shape[0],y+r+2))]
    if x1<=x0 or y1<=y0: return
    R=cv[y0:y1,x0:x1]; q=R.copy(); cv2.circle(q,(int((x-x0)*16),int((y-y0)*16)),int(r*16),col,-1,cv2.LINE_AA,4); cv2.addWeighted(q,op,R,1-op,0,R)
def burst(cv,t,x,y,n,sp,seed,col=(255,250,244),r=9,g=900,life=.9,ang=(-pi,0)):
    if not 0<=t<life: return
    q=random.Random(seed)
    for i in range(n): a=q.uniform(*ang); v=sp*q.uniform(.3,1); blob(cv,x+cos(a)*v*t,y+sin(a)*v*t+g*t*t/2,r*q.uniform(.3,1)*(1-t/life*.6),col,1-(t/life)**2)
FL=[(random.Random(i).random(),random.Random(i+999).random(),random.Random(i+77).uniform(.35,1)) for i in range(420)]
def snow(o,t,n=110,wind=30,k=1):
    for x,y,z in FL[:n]: blob(o,((x*OW+t*wind*z+18*sin(t*1.3+x*40))%(OW+20))-10,((y+t*(.07+.13*z)*(1+k*.3))%1.04)*OH-10,1.2+2.6*z*k,(255,252,248),.45+.5*z)
def cam(cv,cx,cy,z,sh=0,t=0):       # z = zoom, 1 shows the whole picture
    w=W/z; cx=cl(cx,w/2,W-w/2); cy=cl(cy,H/z/2,H-H/z/2); k=OW/w; dx,dy=sh*sin(t*71),sh*cos(t*57); return cv2.warpAffine(cv,np.float64([[k,0,OW/2-cx*k+dx],[0,k,OH/2-cy*k+dy]]),(OW,OH),flags=cv2.INTER_AREA if k<1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def bolt(cv,x,y,x2,y2,seed,w=1):
    q=random.Random(seed); n=9; P=[(x,y)]+[(lerp(x,x2,i/n)+q.uniform(-26,26),lerp(y,y2,i/n)+q.uniform(-26,26)) for i in range(1,n)]+[(x2,y2)]; p=np.int32([[a*8,b*8] for a,b in P]); g=cv.copy(); cv2.polylines(g,[p],False,(255,190,90),int(26*w),cv2.LINE_AA,3); g=cv2.addWeighted(cv,.6,g,.4,0); cv[:]=g; cv2.polylines(cv,[p],False,(255,236,190),int(11*w),cv2.LINE_AA,3); cv2.polylines(cv,[p],False,(255,255,255),max(2,int(5*w)),cv2.LINE_AA,3)
tick=lambda t,r=12:int(t*r)
IDLE='abacac'; idle=lambda t,o=0:'aabbaacc'[(tick(t,8)+o)%8]
hit=lambda t,a,d=.05:min(4,max(0,int((t-a)/d)))      # attack pose p0..p4
bob=lambda t,a,k=.12,f=16:(1+k*math.exp(-9*(t-a))*cos(f*(t-a))) if t>=a else 1
# ---------- shots: t seconds in, returns the 1280x720 frame ----------
def s1(S,t):
    c=S.bg.copy(); p=S.p; lx,ly=S.pos['list'][0]; u=cl((t-.2)/2.7)
    yank=cl((t-3.85)/.35); L=p['list_a']
    if t<2.9: put(c,p['kra_w%d'%(tick(t,8)%8)],dx=-1000*(1-u),dy=-abs(sin(t*pi*2.1))*8,sh=.25)
    elif t<4.25: q=(t-2.9); a=ease((t-3.45)/.3)*(1-out((t-3.85)/.15)); put(c,p['krc_a'],sx=1+.05*a,sy=(1-.07*a)*bob(t,2.9,.04),rot=.05*a-.06*yank,sh=.25)
    else: l=abs(sin((t-4.4)*pi*4.2)) if t>4.4 else 0; put(c,p['krb_a'],sy=1+.035*l,dy=-9*l,sh=.25)
    if yank<=0: put(c,L,rot=.05*sin(t*40)*(3.5<t),sh=0)
    if yank>0:
        kx=S.pos['kra'][0][0]; e=out(yank); X=lerp(0,kx+95-lx,e); Y=lerp(0,-20,e)-170*sin(pi*e); l=abs(sin((t-4.4)*pi*4.2)) if t>4.4 else 0; put(c,L,dx=X,dy=Y-9*l,sx=lerp(1,.80,e),sy=lerp(1,.80,e),rot=lerp(0,-.16,e)+(1-e)*sin(e*9)*.4,sh=0)
    z=lerp(1.0,1.12,ease(t/4)); cx,cy=800,450; k=out((t-4.25)/.25)
    o=cam(c,lerp(cx,700,k),lerp(cy,330,k),lerp(z,1.5,k),7*math.exp(-6*(t-4.0)) if t>4 else 0,t)
    if t>3.9: o=cv2.convertScaleAbs(o,alpha=1-.16*cl((t-3.9)/.2))
    snow(o,t,110); caption(o,'One snowy night, somebody stole the Nice List.',t,.7,3.6); return cv2.convertScaleAbs(o,alpha=cl(t/.5))
def s2(S,t):
    c=S.bg.copy(); p=S.p; q=S.pos['q'][0]; T_=((.45,.95),(1.35,1.8),(2.35,3.05)); tip=None
    for i,(a,b) in enumerate(T_):
        (x0,y0),(x1,y1)=S.pos[f's{i}']; u=cl((t-a)/(b-a)); X=lerp(x0-14,x1+14,u if i<2 else u)
        if u>0: put(c,p[f's{i}_a'],sh=0,clip=X)
        if t>=a: tip=(X,y0+5*sin(u*22)) 
        n=T_[i+1] if i<2 else None
        if n and b<=t<n[0]: v=ease((t-b)/(n[0]-b)); X2,Y2=S.pos[f's{i+1}'][0]; tip=(lerp(x1+14,X2-14,v),lerp(y0,Y2,v)-40*sin(pi*v))
    x0,y0=S.pos['s0'][0]; xe,ye=S.pos['s2'][1]
    if tip is None: v=out(t/.4); tip=(lerp(x0+700,x0-14,v),lerp(y0+300,y0,v))
    if t>3.05: v=ease((t-3.2)/.6); tip=(lerp(xe+14,xe-125,v)+5*sin(t*23)*(t>3.8),lerp(ye,ye+94,v)-50*sin(pi*v)-(22+8*sin(t*7))*v)
    Q=p['quill_a']; dx,dy=tip[0]-q[0],tip[1]-q[1]; r=.05*sin(t*38)*any(a<t<b for a,b in T_)
    if not hasattr(Q,'x2'):      # the picture ends at the elbow: grow the sleeve
        n=300; h0,w0=Q.a.shape; C2=np.zeros((h0+n,w0+90,3),np.uint8); A2=np.zeros((h0+n,w0+90),np.uint8)
        for i in range(h0+n):
            j=min(i,h0-4-(max(0,i-h0+4)%60)); sx=round((i-j)*.215); A2[i,sx:sx+w0]=Q.a[j]; C2[i,sx:sx+w0]=Q.c[j]
        Q.a,Q.c,Q.x2=A2,C2,1
    blend(c,None,cv2.GaussianBlur(Q.a,(0,0),7),mat_(Q,dx+24,dy+26,1,1,r),.28,(60,50,60)); put(c,Q,dx,dy,rot=r,sh=0)
    z=ease((t-3.1)/1.2); o=cam(c,800,lerp(430,560,z),lerp(1.04+.02*t,1.5,z)); snow(o,t+6,70); caption(o,'Every name he crosses off...',t,.6,3.1); return o
def s3(S,t):
    c=S.bg.copy(); p=S.p; P=2.2; X,Y=S.pos['nice'][0]; s=Sc=1
    if t<1.9: put(c,p['mou_'+idle(t)])
    elif t<P: put(c,p['mou_o'],sy=bob(t,1.9,.1))
    else: j=cl((t-P)/.45); put(c,p['mou_'+('o' if j<1 or tick(t,6)%2 else 'q')],dx=-70*out(j),dy=-120*sin(pi*j),sy=bob(t,P+.45,.12))
    if t<1.75: k=[0,1,2,3,3,2,1,0][tick(t,10)%8]; put(c,p[f'nice_p{k}'],sy=1+.02*sin(t*20))
    elif t<P+.12: put(c,p['nice_f'],dx=7*sin(t*70)*cl((t-1.8)*4),sy=bob(t,1.75,.12))
    elif t<3.0: put(c,p['ng_a'],sy=bob(t,P+.12,.2,14),sx=2-bob(t,P+.12,.2,14))
    else: l=abs(sin((t-3)*pi*3)); put(c,p['ng_w%d'%(tick(t-3,8)%4)],dy=-14*l,sy=1+.03*l)
    e=t-P
    if -.06<e<1.3:
        q=random.Random(3); a=p['puf_a']; e+=.06
        for i in range(40):
            an=q.uniform(0,2*pi); v=q.uniform(.25,1); rr=out(e/.5)*v; life=q.uniform(.75,1.3); x=X-10+cos(an)*230*rr; y=Y-215+sin(an)*260*rr-110*e*v; k=(.35+1.35*out(e/.28))*(1-cl(e/life)**2)*q.uniform(.7,1.15)
            if k>.05: f=a.foot; blend(c,a.c,a.a,mat_(a,x-f[0],y-f[1],k,k,an+e*2),1)
    z=out((t-3.0)/.35); o=cam(c,lerp(800,X-60,z),lerp(450,Y-220,z),lerp(1.03+.02*t,1.42,z),13*math.exp(-5*(t-P)) if t>P else 0,t)
    if P<t<P+.12: o=cv2.addWeighted(o,.45,np.full_like(o,(255,190,225)),.55,0)
    snow(o,t+11,100); caption(o,'...turns NAUGHTY.',t,2.75,4.85,size=52,col='#d9b3ff'); return o
def s4(S,t):
    c=S.bg.copy(); p=S.p
    if t<1.35: h=t/.45; k=h%1; put(c,p['mou_'+'bac'[int(h)%3]],dx=-640*(1-t/1.35),dy=-95*sin(pi*k),sy=1+.10*sin(pi*k)-.05,sh=0)
    elif t<1.95: put(c,p['mou_a'],sy=bob(t,1.35,.12),sh=0)
    elif t<2.35: put(c,p['mof_a'],sy=bob(t,1.95,.06),sh=0)
    else: put(c,p['mof_x' if 3.35<t<3.48 or 3.62<t<3.74 else 'mof_'+'oqor'[tick(t,4)%4]],sy=bob(t,2.35,.16,18),sx=2-bob(t,2.35,.12,18),sh=0)
    x,y=S.pos['mou'][0]; z=back((t-2.35)/.3) if t>2.35 else 0; o=cam(c,lerp(800,x+10,cl(z)),lerp(450,y-360,cl(z)),lerp(1.04,1.95,z)+.03*max(0,t-2.6)); snow(o,t+16,90); caption(o,'For once, Mouthy had nothing to say.',t,2.75,4.4); return o
def s5a(S,t):
    c=S.bg.copy(); p=S.p; put(c,p['r5_p%d'%(hit(t,2.55,.045) if t<3.3 else max(0,4-int((t-3.3)/.08)))],rot=-.05*ease((t-2.0)/.5)*(t<2.58),sy=bob(t,2.72,.09))
    fire=[.75,1.45]; n=0
    for f in fire:
        if t>f-.45: n=hit(t,f,.035) if t<f+.3 else 0
    mx,my=S.pos['mou'][0]; put(c,p[f'mou_p{n}'],dx=-9*cl((t-.4)/.3)*(t<.78),sy=bob(t,.8,.05))
    for f in fire:
        u=t-f-.07
        if 0<u<.5: x=mx+180+2300*u; y=my-300-330*u+500*u*u; [blob(c,x-60*i,y+18*i*u,27-i*5,(255,252,248),.9/(i+1)) for i in(3,2,1,0) if x-60*i>mx+175]
        burst(c,u,mx+185,my-300,14,420,int(f*9),r=8)
    rx,ry=S.pos['r5'][0]; burst(c,t-2.72,rx+390,ry+20,70,1050,5,r=24,g=1700)
    z=ease((t-1.75)/.45); o=cam(c,lerp(mx+150,rx+240,z),lerp(my-290,ry-230,z),lerp(1.42,1.32,z),20*math.exp(-6*(t-2.72)) if t>2.72 else 0,t); snow(o,t+20,80)
    label(o,'MOUTHY',300,120,t,.15,1.8); label(o,'ELF ROBOT 5000',930,120,t,2.0,3.95); return o
def s5b(S,t):
    c=S.bg.copy(); p=S.p; bx,by=S.pos['bow'][0]; x,y=S.pos['brr'][0]; f=2.75
    put(c,p[f'bow_p{hit(t,f,.035)}'],dx=-8*cl((t-2.2)/.4)*(t<f),sy=bob(t,f+.1,.05)); put(c,p[f'brr_p{hit(t,.6,.05) if t<1.75 else max(0,4-int((t-1.75)/.09))}'],sy=bob(t,.75,.05))
    if .72<t<2.0:
        q=random.Random(8)
        for i in range(130):
            b=.72+.95*i/130; u=t-b
            if 0<u<.65: a=q.uniform(-1.05,-.42); v=q.uniform(900,1500); X=x+245+cos(a)*v*u; Y=y-430+sin(a)*v*u; r=q.uniform(5,17)*(1-u/.75)+3; blob(c,X,Y,r*2.2,(255,214,160),.22); blob(c,X,Y,r,(255,246,226) if i%3 else (255,226,170),.95)
            else: q.uniform(0,1),q.uniform(0,1),q.uniform(0,1)
    z=ease((t-1.9)/.45); o=cam(c,lerp(x+210,bx+60,z),lerp(y-330,by-250,z),lerp(1.3,1.5,z)); u=(t-f-.05)/.42
    if 0<u<1.25:     # the arrow comes at the camera
        k=.45+5*u**2; ax,ay=lerp(980,1500,u),lerp(452,330,u); d=np.array([cos(-.12),sin(-.12)]); n=np.array([-d[1],d[0]]); A=np.array([ax,ay]); L=150*k; pt=lambda v,w:(np.array(A+d*v*L+n*w*k)*8).astype(np.int32)
        cv2.fillPoly(o,[np.array([pt(-1,-5),pt(0,-5),pt(0,5),pt(-1,5)])],(240,246,250),cv2.LINE_AA,3)
        for i in range(6): cv2.fillPoly(o,[np.array([pt(-1+i/6,-5),pt(-1+i/6+.08,-5),pt(-1+i/6+.12,5),pt(-1+i/6+.04,5)])],(40,30,214),cv2.LINE_AA,3)
        cv2.fillPoly(o,[np.array([pt(.30,0),pt(0,-15),pt(0.04,0),pt(0,15)])],(90,200,250),cv2.LINE_AA,3); [cv2.fillPoly(o,[np.array([pt(-1.12,s*20),pt(-.85,s*4),pt(-.72,s*4),pt(-.98,s*20)])],(70,150,40),cv2.LINE_AA,3) for s in(-1,1)]
    snow(o,t+24,80); label(o,'BRRRNARD',930,120,t,.15,1.95); label(o,'BOWREGARD',330,120,t,2.1,3.95); return o
def s5c(S,t):
    c=S.bg.copy(); p=S.p; x,y=S.pos['fre'][0]; wx,wy=S.pos['wat'][0]; f=2.45; Z=[.55,1.0,1.4]; n=0; fl=0
    for a in Z:
        if t>a-.2: n=hit(t,a-.1,.04) if t<a+.28 else 1
        if a<t<a+.24: fl=max(fl,1-(t-a)/.24)
    put(c,p[f'fre_p{hit(t,f,.05) if t<3.2 else 0}'],sy=bob(t,f,.09)); put(c,p[f'wat_p{n if t<1.9 else 0}'],sy=bob(t,.55,.04))
    ox,oy=880,418; q=random.Random(tick(t,15))
    if fl:
        for i in range(5): a=-1.95+i*.33+q.uniform(-.12,.12); r=q.uniform(380,700); bolt(c,ox,oy,ox+cos(a)*r,oy+sin(a)*r*.8,q.random(),.5+.7*fl)
        blob(c,ox,oy,60*fl+20,(255,246,220),.85)
    g=p['gm_a']; g.foot=[g.x+g.a.shape[1]/2,g.y+g.a.shape[0]]
    for i in range(3):
        u=t-f-.1-.16*i; gx=x+[60,190,330][i]; gy=y+[62,38,66][i]
        if u<0: continue
        k=cl(u/.45); hop=abs(sin((t+i*.13)*pi*3.2))*42 if k>=1 else 0; X=lerp(x+70,gx,k); Y=lerp(y-190,gy,k)-190*sin(pi*k)-hop; put(c,g,dx=X-g.foot[0],dy=Y-g.foot[1],sx=.55,sy=.55*(1+.05*sin(t*30)*(k>=1)),rot=(1-k)*9+(.12*sin(t*14+i) if k>=1 else 0),sh=0)
    z=ease((t-1.75)/.5); o=cam(c,lerp(wx+190,x+80,z),lerp(wy-320,y-210,z),lerp(1.3,1.42,z),9*fl,t)
    if fl: o=cv2.addWeighted(o,1-.35*fl,np.full_like(o,255),.35*fl,0)
    snow(o,t+28,80); label(o,'WATTSON',930,120,t,.15,1.9); label(o,'GINGER FRED',330,120,t,2.05,3.95); return o
def s6(S,t):
    fog=.75*(1-ease(t/3.2)); c=S.bg.copy(); p=S.p; k=lerp(.80,1,ease(t/3.6)); A=(800,690); roar=t-4.3
    c=cv2.addWeighted(c,1-fog*.6,np.full_like(c,(206,186,176)),fog*.6,0)
    for i,n in enumerate(['kra','yet','san','cop','rob','cas','she','ng','bur']):
        r=.25*(i%4); w=t<3.9; l=abs(sin((t+r)*pi*(1.9 if n!='kra' else 1.2))); pose=(tick(t+r,6 if n!='kra' else 4)%4) if (w or n=='cop') else (0 if roar<0 else tick(t+r,8)%4)
        dy=-(10 if n!='kra' else 6)*l*(w or roar>0)-(30*sin(pi*cl((roar-r*.3)/.35)) if roar>0 else 0)+(12*sin(t*5) if n=='cop' else 0); s=p[f'{n}_w{pose}']; fx,fy=s.foot; X,Y=A[0]+(fx-A[0])*k,A[1]+(fy-A[1])*k
        M=mat_(s,X-fx,Y-fy+dy,k,k,.02*sin(t*8+i)); blend(c,s.c,s.a,M,1)
        if fog>.02: blend(c,None,s.a,M,fog*(1.0 if n in('kra','yet','san') else .8),(206,186,176))
    z=ease((t-3.9)/1.2); o=cam(c,800,lerp(500,440,z),1.05+.16*z,16*math.exp(-3*roar) if roar>0 else 0,t); o=cv2.convertScaleAbs(o,alpha=.93); snow(o,t*1.7+32,260,260,1.1); caption(o,"They're going to need a LOT of snowballs.",t,1.5,4.2); return o
WHITE=None
def splat(o,d):       # d = how far the snow has slid down (0 = covers everything)
    global WHITE
    if WHITE is None:
        r=np.random.default_rng(3); n=sum(cv2.resize(r.random((max(2,OH//s),max(2,OW//s))).astype(np.float32),(OW,OH),interpolation=cv2.INTER_CUBIC)*w for s,w in((160,.5),(60,.3),(18,.2))); sh=np.clip(226+42*(n-.35),205,255); WHITE=np.dstack([np.clip(sh+8,0,255),sh+2,sh-3]).clip(0,255).astype(np.uint8)
    X=np.arange(OW); edge=(d*(OH+190)-150+46*np.sin(X/92)+30*np.sin(X/37+1)+70*d*np.sin(X/210+2)); Y=np.arange(OH)[:,None]; a=np.clip((Y-edge[None])/3,0,1).astype(np.float32)[...,None]; sh=(np.clip(1-(Y-edge[None])/34,0,1)*(a[...,0]>0)).astype(np.float32)[...,None]
    k=int(d*OH); W_=np.vstack([WHITE[:k][::-1],WHITE[:OH-k]])*(1-.10*sh); return (o*(1-a)+W_*a).astype(np.uint8)
def s7(S,t):
    c=S.bg.copy(); p=S.p; f=1.35; x,y=S.pos['mou'][0]; w=ease((t-.85)/.35)*(t<f)
    n='p%d'%hit(t,f,.04) if t>.6 else 'p0'; put(c,p['mou_'+n],sy=(1-.08*w)*bob(t,f+.05,.12),sx=1+.05*w,rot=.07*w,dy=-14*abs(sin(t*9))*(t<.6))
    o=cam(c,x+20,y-300,lerp(1.25,1.5,ease(t/1.3))); u=(t-f-.08)/.62
    if u>0:
        b=p['ball_a']; e=cl(u); r=lerp(16,1150,e**2.6); h=b.a.shape[1]/2; k=r/h; X=lerp(OW/2-60,OW/2,e); Y=lerp(300,OH/2,e)-120*sin(pi*e); L=np.array([[cos(e*5),-sin(e*5)],[sin(e*5),cos(e*5)]])*k; tt=np.array([X,Y])-L@np.array([b.a.shape[1]/2,b.a.shape[0]/2]); blend(o,b.c,b.a,np.hstack([L,tt[:,None]]))
    snow(o,t+38,80)
    if u>=1: o=splat(o,0) if t<2.5 else splat(o,0); o=cv2.warpAffine(o,np.float64([[1,0,14*math.exp(-9*(t-f-.7))*sin(t*70)],[0,1,14*math.exp(-9*(t-f-.7))*cos(t*60)]]),(OW,OH),borderMode=cv2.BORDER_REFLECT)
    return o
def s8(S,t):
    c=S.bg.copy(); p=S.p
    for i,n in enumerate(['brr','bow','wat','r5','mou','fre']): j=cl((t-.75-.07*i)/.4); put(c,p[f'{n}_'+idle(t,i*3)],dx=52*(n=='fre'),dy=-60*sin(pi*j),sy=bob(t,1.15+.07*i,.08))
    o=cam(c,800,450,1.0+.012*t); snow(o,t+41,120)
    if t>.55: k=back((t-.55)/.4); text(o,'WORKSHOP DEFENSE',OW/2,84,96,'#ffd34d',1,max(.01,k))
    if t>1.0: text(o,'The Nice List Is Gone',OW/2,166,46,'#ffffff',cl((t-1)/.25),lerp(.8,1,out((t-1)/.25)))
    o=splat(o,ease(t/.8)**1.0) if t<.85 else o; return cv2.convertScaleAbs(o,alpha=cl((LEN['8']-t)/.35)) if t>LEN['8']-.4 else o
FN={k:globals()['s'+k] for k in LEN}
if __name__=='__main__':
    if sys.argv[1:2]==['still']:
        S=Set(sys.argv[2]); fr=[FN[sys.argv[2]](S,float(t)) for t in sys.argv[3].split(',')]; n=2 if len(fr)>1 else 1; r=[cv2.resize(f,(800,450),interpolation=cv2.INTER_AREA) for f in fr]; r+= [r[-1]*0]*(-len(r)%n); cv2.imwrite('/tmp/still.png',np.vstack([np.hstack(r[i:i+n]) for i in range(0,len(r),n)])); sys.exit()
    os.makedirs('out/film/cut',exist_ok=True)
    for k in sys.argv[1:] or LEN:
        S=Set(k); f=f'out/film/cut/{k}.mp4'; P=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{OW}x{OH}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p',f+'.tmp.mp4'],stdin=subprocess.PIPE)
        for i in range(round(LEN[k]*FPS)): P.stdin.write(cv2.cvtColor(FN[k](S,i/FPS),cv2.COLOR_BGR2RGB).tobytes())
        P.stdin.close(); assert P.wait()==0; os.replace(f+'.tmp.mp4',f); print(k,flush=True)
