import cv2,numpy as np,json,math
from PIL import Image,ImageFilter
G='/home/claude/gleefulhabit/shed/gallery/';Q=2  # drawn at 2x
class L:
    def __init__(s,w,h):s.w,s.h=w,h;s.c=np.zeros((h*Q,w*Q,3),np.uint8);s.a=np.zeros((h*Q,w*Q),np.uint8);s.b=[]
    def ln(s,p,q,col,t=1.):
        f=16;P=(int(p[0]*Q*f),int(p[1]*Q*f));R=(int(q[0]*Q*f),int(q[1]*Q*f));th=max(1,round(t*Q));cv2.line(s.c,P,R,col,th,cv2.LINE_AA,4);cv2.line(s.a,P,R,255,th,cv2.LINE_AA,4)
    def el(s,x,y,rx,ry,col,ang=0):
        f=16;cv2.ellipse(s.c,(int(x*Q*f),int(y*Q*f)),(int(rx*Q*f),int(ry*Q*f)),ang,0,360,col,-1,cv2.LINE_AA,4);cv2.ellipse(s.a,(int(x*Q*f),int(y*Q*f)),(int(rx*Q*f),int(ry*Q*f)),ang,0,360,255,-1,cv2.LINE_AA,4)
    def po(s,pts,col):
        p=np.array(pts,float)*Q*16;cv2.fillPoly(s.c,[p.astype(np.int32)],col,cv2.LINE_AA,4);cv2.fillPoly(s.a,[p.astype(np.int32)],255,cv2.LINE_AA,4)
    def ball(s,x,y,r,col):
        c=np.array(col,float)
        for k in np.linspace(1,.12,9):
            m=(1-k);s.el(x-r*.28*m,y-r*.32*m,r*k,r*k,tuple(np.clip(c*(.42+.78*m)+m**4*110,0,255)))
        s.el(x-r*.36,y-r*.42,r*.16,r*.11,(255,250,240),-35)
rg=np.random.default_rng(12)
def sh(c,k):return tuple(float(v) for v in np.clip(np.array(c,float)*k,0,255))
COL={'w':(255,226,160),'r':(255,70,60),'g':(70,220,110),'b':(80,150,255),'o':(255,176,50),'p':(255,120,200)}
def bulb(o,x,y,k,r=2.6):
    c=COL[k];o.el(x,y-r*1.1,r*.5,r*.6,(40,60,44));o.el(x,y+r*.2,r*.95,r*1.35,sh(c,.72));o.el(x-r*.2,y,r*.42,r*.62,tuple(min(255,v+45) for v in c));o.b.append([round(x),round(y),k])
def curve(a,b,d,n):
    t=np.linspace(0,1,n);return np.stack([a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t+d*4*t*(1-t)],1)
def garland(o,a,b,d,r=12,step=27):
    n=int(abs(b[0]-a[0])/1.5);P=curve(a,b,d,n)
    for pas in range(3):
        for i,(x,y) in enumerate(P):
            for _ in range(5):
                an=rg.uniform(0,2*math.pi);l=r*rg.uniform(.55,1.12)*(1.1-.14*pas);ex,ey=x+math.cos(an)*l,y+math.sin(an)*l*.92+1.5;k=(.34+.24*pas)*(1-.32*math.sin(an))*rg.uniform(.75,1.2);o.ln((x+rg.uniform(-3,3),y+rg.uniform(-3,3)),(ex,ey),sh((74,122,66),k),.75)
    m=max(2,int(abs(b[0]-a[0])/step))
    for i in range(1,m):
        x,y=P[int(i*(n-1)/m)];y+=rg.uniform(-5,7)
        if i%3==1:o.ball(x,y+5,4.6,(196,34,38) if i%2 else (214,160,58))
        else:bulb(o,x,y,'w')
def bow(o,x,y,s=1.):
    r=(186,26,34)
    for k in(-1,1):
        o.po([(x,y),(x+k*7*s,y+27*s),(x+k*13*s,y+23*s)],sh(r,.72));o.po([(x,y),(x+k*20*s,y-11*s),(x+k*23*s,y+1*s),(x+k*19*s,y+10*s)],r);o.po([(x+k*4*s,y),(x+k*17*s,y-5*s),(x+k*18*s,y+4*s)],sh(r,.55))
    o.el(x,y,5*s,5.5*s,sh(r,1.18))
def wire(o,P,every,kind='w',r=2.3):
    for p,q in zip(P[:-1],P[1:]):o.ln(p,q,(24,34,26),.8)
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];
    for i,t in enumerate(np.arange(every*.5,d[-1],every)):
        x=np.interp(t,d,P[:,0]);y=np.interp(t,d,P[:,1]);bulb(o,x,y+2.5,kind,r)
def wrap(o,x0,x1,y0,y1,g):
    y=y0
    while y<y1:wire(o,curve((x0,y+g*.36),(x1,y),5,14),(x1-x0)/3+.5);y+=g
def tree(o,cx,by,H,R):
    # shadow and skirt
    for k in range(7):o.el(cx-30,by+1,0,0,(0,0,0))
    o.el(cx,by,R*.74,R*.17,(120,18,26));o.el(cx,by-3,R*.70,R*.145,(168,26,34));o.el(cx,by-7,R*.30,R*.06,(92,14,20))
    o.po([(cx-7,by-H*.16),(cx+7,by-H*.16),(cx+8,by-6),(cx-8,by-6)],(66,42,26))
    B=[]
    for i in range(430):
        h=rg.uniform(.0,1)**1.12;th=rg.uniform(0,2*math.pi);r=R*(1-h)**.86*rg.uniform(.80,1.06)+4;B.append((math.cos(th),h,math.sin(th),r))
    B.sort();y0=by-H*.13;HH=H*.87;tips=[]
    for z,h,sx,r in B:
        ax,ay=cx,y0-h*HH;tx=cx+sx*r;dr=r*(.30+.12*(z+1)/2)+z*r*.16;ty=ay+dr;pts=np.array([[ax+(tx-ax)*t,ay+(ty-ay)*(t**1.5)] for t in np.linspace(.12,1,15)])
        lum=.34+.5*(z+1)/2
        for i,(x,y) in enumerate(pts):
            t=i/14;nl=(5.5+6*(1-t))*(.72+.28*R/125)
            for k in(-1,1):
                for _ in range(3):
                    an=math.atan2(ty-ay,(tx-ax) or .01)+k*rg.uniform(.35,1.15);c=lum*(.55+.62*t)*rg.uniform(.72,1.25);warm=1+.16*(h>.55);o.ln((x,y),(x+math.cos(an)*nl,y+math.sin(an)*nl+1),sh((66*warm,118,64),c),.72)
        if z>.05:tips.append((tx,ty,h,z))
    # ornaments and lights go on the near side, spread out
    used=[]
    def spots(n,gap):
        out=[]
        for i in rg.permutation(len(tips)):
            x,y,h,z=tips[i];x=cx+(x-cx)*.93
            if h>.93 or any(math.hypot(x-a,y-b)<gap for a,b in used):continue
            used.append((x,y));out.append((x,y))
            if len(out)==n:break
        return out
    cs=[(200,32,38),(222,166,60),(44,92,186),(206,210,220),(160,40,120),(30,132,84)]
    for i,(x,y) in enumerate(spots(24,R*.17)):o.ln((x,y-R*.05),(x,y-R*.09),(190,160,90),.7);o.ball(x,y,R*(.054+.012*(i%3)),cs[i%6])
    for i,(x,y) in enumerate(spots(46,R*.085)):bulb(o,x,y,'wrgbop'[i%6],2.7)
    sy=by-H-2;s=[(cx+math.sin(i*math.pi/5)*(R*.155 if i%2==0 else R*.066),sy-math.cos(i*math.pi/5)*(R*.155 if i%2==0 else R*.066)) for i in range(10)]
    for i in range(10):o.po([(cx,sy),s[i],s[(i+1)%10]],sh((248,196,74),.78 if i%2 else 1.05))
    o.b.append([round(cx),round(sy),'s'])
def gift(o,x,by,w,h,c,rb):
    d=w*.34;o.po([(x,by),(x+w,by),(x+w,by-h),(x,by-h)],c);o.po([(x+w,by),(x+w+d,by-d*.5),(x+w+d,by-h-d*.5),(x+w,by-h)],sh(c,.62));o.po([(x,by-h),(x+w,by-h),(x+w+d,by-h-d*.5),(x+d,by-h-d*.5)],sh(c,1.22))
    k=w*.13;m=x+w/2;o.po([(m-k/2,by),(m+k/2,by),(m+k/2,by-h),(m-k/2,by-h)],rb);o.po([(m-k/2,by-h),(m+k/2,by-h),(m+k/2+d,by-h-d*.5),(m-k/2+d,by-h-d*.5)],sh(rb,1.1));tx,ty=m+d*.5,by-h-d*.25
    for q in(-1,1):o.el(tx+q*w*.13,ty-w*.07,w*.14,w*.075,sh(rb,1.05),q*-28);o.el(tx+q*w*.13,ty-w*.07,w*.07,w*.035,sh(rb,.6),q*-28)
    o.el(tx,ty-w*.03,w*.05,w*.05,sh(rb,.85))
def out(o,bg,name,shadows):
    a=o.a.copy();rgb=Image.fromarray(o.c).resize((o.w,o.h),Image.LANCZOS)
    c=np.asarray(o.c,np.float32)*(a[...,None]/255.);A=cv2.resize(a.astype(np.float32),(o.w,o.h),interpolation=cv2.INTER_AREA);C=cv2.resize(np.asarray(o.c,np.float32),(o.w,o.h),interpolation=cv2.INTER_AREA);C=C*255/np.maximum(A,1)[...,None]
    im=Image.fromarray(np.dstack([np.clip(C,0,255),A]).astype(np.uint8));S=Image.new('RGBA',im.size,(0,0,0,0))
    s=np.zeros((o.h,o.w),np.uint8)
    for x,y,rx,ry in shadows:cv2.ellipse(s,(int(x),int(y)),(int(rx),int(ry)),0,0,360,190,-1,cv2.LINE_AA)
    s=cv2.GaussianBlur(s,(0,0),13);g=cv2.GaussianBlur(np.roll(A,(5,3),(0,1)).astype(np.uint8),(0,0),5)*.5;S.putalpha(Image.fromarray(np.maximum(s,g).astype(np.uint8)));S.alpha_composite(im);S.save(G+name+'.webp',quality=82,method=6,alpha_quality=85)
    b=Image.open(G+bg).convert('RGBA');b.alpha_composite(S.resize(b.size));b.convert('RGB').save('/tmp/t/'+name+'.jpg');return o.b
W=L(2000,1125)
for x0,x1,n in((236,690,2),(712,1286,3),(1318,1764,2)):
    w=(x1-x0)/n
    for i in range(n):garland(W,(x0+i*w,150),(x0+(i+1)*w,150),25)
    wire(W,np.concatenate([curve((x0+20+i*(x1-x0-40)/4,729),(x0+20+(i+1)*(x1-x0-40)/4,729),13,16) for i in range(4)]),26,'w',2.1)
for x in(236,701,1300,1764):bow(W,x,152,1.05)
wrap(W,682,721,205,850,64);wrap(W,1279,1321,205,850,64)
T=L(1100,1956)
for i in range(3):garland(T,(170+i*255,352),(170+(i+1)*255,352),36,17,34)
for x in(150,935):bow(T,x+3,356,1.5)
wire(T,np.concatenate([curve((190+i*180,1243),(190+(i+1)*180,1243),18,18) for i in range(4)]),36,'w',3)
wrap(T,123,178,430,1420,84);wrap(T,925,980,430,1420,84)
bw=out(W,'wide.webp','xmas_w',[]);bt=out(T,'tall.webp','xmas_t',[])
enc=lambda b:';'.join(f'{x},{y},{k}' for x,y,k in b)
open('/tmp/xb.json','w').write(json.dumps([enc(bw),enc(bt)]));print(len(bw),len(bt))
