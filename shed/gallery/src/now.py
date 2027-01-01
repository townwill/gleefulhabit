# NBA Today cards (2026-12-31): draws fronts, thumbs and backs for n<card>-<version>. python3 now.py [preview.png]
# New card: make the picture (portrait 3:4, whole player), cut the player out with rembg (isnet-general-use) and save it as now<N>.webp with the cutout in
# the alpha channel (quality 88, exact=True), add a line to CARDS, run this, then add the same card to NOW in index.html. Frames come from b95 (blue Warriors badge).
import sys, colorsys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os; HERE=os.path.dirname(os.path.abspath(__file__))+'/'; G=HERE+'../'
S=2; W,H=576*S,806*S; X0,Y0,X1,Y1=[v*S for v in(32,31,546,722)]
NAVY=(14,28,78); GOLD=(255,199,44)
CARDS=[dict(n=1,date='DECEMBER 29, 2026',a='WARRIORS ACQUIRE',b='ANTHONY DAVIS',up=36,frame=95,
  story="The Warriors made a deal with the Washington Wizards for a 10-time All-Star. Davis picked number 3, and he moves into Draymond Green's old locker.",
  facts=[('FROM','WASHINGTON'),('TO','GOLDEN STATE'),('NUMBER','3')])]
F=lambda f,s:ImageFont.truetype(G+f,round(s*S))
def fit(d,t,f,s,w):
  while d.textlength(t,font=F(f,s))>w*S: s-=1
  return F(f,s)
def recol(im,hue,sat,val):
  a=np.asarray(im).astype(float)/255; r=a[...,:3]; mx=r.max(2); mn=r.min(2); s=(mx-mn)/np.maximum(mx,1e-3)
  red=(r[...,0]>=r[...,1]-.02)&(r[...,0]>r[...,2]-.02)&(s>.25); t=np.array(colorsys.hsv_to_rgb(hue,1,1)); L=np.clip(mx*val,0,1)[...,None]; q=np.clip(s*sat,0,1)[...,None]; k=red[...,None]
  a[...,:3]=np.where(k,L*(1-q+q*t),r); return Image.fromarray((a*255).astype('uint8'),'RGBA')
def photo(c):
  im=Image.open(HERE+f'now{c["n"]}.webp').convert('RGBA'); w,h=X1-X0,Y1-Y0; sc=max(w/im.width,h/im.height); z=(round(im.width*sc),round(im.height*sc)); m=im.split()[3].resize(z,3); im=im.convert('RGB').resize(z,3); ox=(z[0]-w)//2  # apart: resizing RGBA blackens what the cutout hides
  return im.crop((ox,c['up']*S,ox+w,c['up']*S+h)),m.crop((ox,c['up']*S,ox+w,c['up']*S+h))
def front(c,v):
  base={0:0,2:5,3:5,4:4,5:5,6:6}[v]; ref=Image.open(G+f'f/b{c["frame"]}-{base}.webp').convert('RGBA').resize((W,H),3); fr=ref
  if v==2: fr=recol(ref,.125,.92,1.18)
  if v==3: fr=recol(ref,.065,1.05,1.12)
  p,m=photo(c); w,h=p.size
  if v==6:
    r=np.random.default_rng(3); g=np.asarray(p.convert('L'))/255.; yy,xx=np.mgrid[0:h,0:w]; an=np.arctan2(yy-h*.42,xx-w*.5); ray=.5+.5*np.sin(an*46+np.sin(an*9)*3)
    n=np.asarray(Image.fromarray((r.random((h//3+1,w//3+1))*255).astype('uint8')).resize((w,h),2))/255.
    l=np.clip(.22+g*.6+ray*.2+(n-.5)*.42+(n>.94)*.4,0,1)[...,None]; gd=np.clip(np.array([1.05,.80,.36])*l*1.15+np.maximum(l-.72,0)*np.array([.4,.8,1.4]),0,1)
    p=Image.composite(p,Image.fromarray((gd*255).astype('uint8')),m)
  win=Image.new('L',(W,H)); ImageDraw.Draw(win).rounded_rectangle((X0,Y0,X1,Y1),13*S,fill=255); full=Image.new('RGB',(W,H)); full.paste(p,(X0,Y0)); o=fr.copy(); o.paste(full,(0,0),win)
  bd=Image.new('L',(W,H)); ImageDraw.Draw(bd).ellipse((461*S,30*S,546*S,115*S),fill=255); o.paste(ref,(0,0),bd)
  sh=Image.new('RGBA',(W,H)); ImageDraw.Draw(sh).rounded_rectangle((22*S,638*S,554*S,784*S),12*S,fill=(0,0,0,150)); o.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5*S)))
  d=ImageDraw.Draw(o); d.rounded_rectangle((22*S,632*S,554*S,778*S),12*S,fill=NAVY,outline=(196,200,210),width=2*S)
  d.text((40*S,662*S),c['date'],font=F('team.ttf',23),fill=GOLD,anchor='ls'); d.text((536*S,662*S),f'CARD {c["n"]}',font=F('team.ttf',23),fill=(225,230,245),anchor='rs'); d.rectangle((40*S,670*S,536*S,672*S),fill=GOLD)
  d.text((38*S,720*S),c['a'],font=fit(d,c['a'],'name.ttf',42,496),fill='white',anchor='ls'); d.text((38*S,765*S),c['b'],font=fit(d,c['b'],'name.ttf',52,496),fill=GOLD,anchor='ls')
  d.rounded_rectangle((44*S,44*S,166*S,112*S),9*S,fill=GOLD,outline=NAVY,width=3*S); d.text((105*S,62*S),'NBA',font=F('team.ttf',23),fill=NAVY,anchor='mm'); d.text((104*S,89*S),'TODAY',font=F('name.ttf',37),fill=NAVY,anchor='mm')
  return o.resize((576,806),1)
def back(c):
  bw,bh=640*S,896*S; o=Image.new('RGBA',(bw,bh)); d=ImageDraw.Draw(o); d.rounded_rectangle((0,0,bw-1,bh-1),30*S,fill=(247,247,245))
  p,_=photo(c); pw=562*S; q=p.resize((pw,round(p.height*pw/p.width)),1); q=q.crop((0,50*S,pw,50*S+330*S)).convert('L'); g=np.asarray(q)[...,None]/255.; g=np.array(NAVY)*(1-g)+np.array([150,176,235])*g
  k=np.clip(np.linspace(1.15,-.35,pw),0,1)[None,:,None]; g=g*(1-k)+np.array(NAVY)*k; mk=Image.new('L',(pw,330*S)); ImageDraw.Draw(mk).rounded_rectangle((0,0,pw,330*S),14*S,fill=255); o.paste(Image.fromarray(g.astype('uint8')),(39*S,39*S),mk)
  d.text((66*S,74*S),'NBA',font=F('team.ttf',44),fill='white',anchor='lt'); d.text((64*S,116*S),'TODAY',font=F('name.ttf',74),fill=GOLD,anchor='lt'); d.text((66*S,214*S),f'CARD {c["n"]}',font=F('team.ttf',28),fill='white',anchor='lt')
  d.text((39*S,404*S),c['date'],font=F('team.ttf',26),fill=(29,66,160),anchor='lt'); t=c['a']; d.text((38*S,440*S),t,font=fit(d,t,'name.ttf',52,562),fill=(20,22,30),anchor='lt'); t=c['b']; d.text((38*S,494*S),t,font=fit(d,t,'name.ttf',64,562),fill=(29,66,160),anchor='lt')
  d.rounded_rectangle((39*S,572*S,601*S,668*S),12*S,fill=NAVY)
  for i,(l,t) in enumerate(c['facts']):
    x=(39+562*(i+.5)/3)*S; d.text((x,608*S),t,font=fit(d,t,'name.ttf',34,172),fill='white',anchor='mm'); d.text((x,644*S),l,font=F('team.ttf',19),fill=(190,204,240),anchor='mm')
    if i: xx=(39+562*i/3)*S; d.line((xx,590*S,xx,650*S),fill=(80,98,160),width=S)
  y=694; ln=''; f=F('team.ttf',28)
  for wd in c['story'].split()+[None]:
    if wd is None or d.textlength((ln+' '+wd).strip(),font=f)>562*S: d.text((39*S,y*S),ln,font=f,fill=(24,26,34),anchor='lt'); y+=37; ln=wd or ''
    else: ln=(ln+' '+wd).strip()
  d.text((320*S,846*S),'2026 TOWNSEND CLASSICS',font=F('team.ttf',22),fill=(29,66,160),anchor='mm'); d.text((320*S,870*S),'© 2026 TOWNSEND CARD CO.',font=F('team.ttf',14),fill=(130,130,135),anchor='mm')
  return o.resize((640,896),1)
def signed(c):  # n<card>-7, the one-of-one autograph (New Year 2027 gift): blue and gold burst, pearl strip signed in ink. now<N>_sign.webp = the ink mask
  ref=Image.open(G+f'f/b{c["frame"]}-6.webp').convert('RGBA').resize((W,H),3); p,m=photo({**c,'up':c['up']+6}); w,h=p.size
  yy,xx=np.mgrid[0:h,0:w]; cx,cy=w*.5,h*.33; an=np.arctan2(yy-cy,xx-cx); rd=np.hypot(yy-cy,xx-cx)/h; r=np.random.default_rng(30)
  ray=np.clip((np.sin(an*18)*.5+.5-.5)*6+.5,0,1); n=np.asarray(Image.fromarray((r.random((h//2+1,w//2+1))*255).astype('uint8')).resize((w,h),2))/255.
  gold=np.array([255,199,44])/255.; blue=np.array([20,62,170])/255.; deep=np.array([6,16,62])/255.
  bg=blue*(1-np.clip(rd*1.1,0,1))[...,None]+deep*np.clip(rd*1.1,0,1)[...,None]; k=(ray*np.clip(.95-rd*.5,0,1))[...,None]; bg=bg*(1-k)+gold*k*(.86+.4*n[...,None])
  bg+=np.clip(.55-rd*1.9,0,1)[...,None]*np.array([.75,.66,.4]); bg+=(n>.965)[...,None]*np.array([.55,.5,.38])*(.4+.6*ray)[...,None]; bg=Image.fromarray((np.clip(bg,0,1)*255).astype('uint8'))
  d=ImageDraw.Draw(bg)
  for _ in range(46):
    x,y=r.integers(0,w),r.integers(0,int(h*.78)); q=int(r.integers(4,15)*S); col=(255,244,205)
    d.polygon([(x,y-q),(x+q*.13,y-q*.13),(x+q,y),(x+q*.13,y+q*.13),(x,y+q),(x-q*.13,y+q*.13),(x-q,y),(x-q*.13,y-q*.13)],fill=col)
  halo=Image.new('RGB',(w,h),(255,236,170)); bg.paste(halo,(0,0),m.filter(ImageFilter.GaussianBlur(9*S)).point(lambda v:int(v*.75))); ph=Image.composite(p,bg,m)
  win=Image.new('L',(W,H)); ImageDraw.Draw(win).rounded_rectangle((X0,Y0,X1,Y1),13*S,fill=255); full=Image.new('RGB',(W,H)); full.paste(ph,(X0,Y0)); o=ref.copy(); o.paste(full,(0,0),win)
  bd=Image.new('L',(W,H)); ImageDraw.Draw(bd).ellipse((461*S,30*S,546*S,115*S),fill=255); o.paste(ref,(0,0),bd)
  sh=Image.new('RGBA',(W,H)); ImageDraw.Draw(sh).rounded_rectangle((22*S,512*S,554*S,784*S),14*S,fill=(0,0,0,170)); o.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6*S)))
  d=ImageDraw.Draw(o); d.rounded_rectangle((22*S,506*S,554*S,778*S),14*S,fill=NAVY,outline=GOLD,width=3*S)
  ph2=np.linspace(0,1,532*S-12*S)[None,:,None]; vv=np.linspace(0,1,172*S)[:,None,None]; pearl=np.array([250,247,238])-14*np.sin((ph2*2.2+vv*.8)*np.pi)**2*np.array([1,.8,.25]); pm=Image.new('L',(520*S,172*S)); ImageDraw.Draw(pm).rounded_rectangle((0,0,520*S-1,172*S-1),9*S,fill=255); o.paste(Image.fromarray(np.broadcast_to(pearl,(172*S,520*S,3)).astype('uint8')),(28*S,512*S),pm)
  sg=Image.open(HERE+f'now{c["n"]}_sign.webp').convert('L'); z=506*S; sg=sg.resize((z,round(sg.height*z/sg.width)),1); ink=np.zeros((sg.height,z,3)); gx=np.linspace(0,1,z)[None,:,None]; ink[:]=np.array([20,44,150])*(1-gx)+np.array([30,70,196])*gx; o.paste(Image.fromarray(ink.astype('uint8')),(35*S,517*S),sg)
  d.text((288*S,735*S),c['b'],font=fit(d,c['b'],'name.ttf',50,500),fill=GOLD,anchor='ms'); d.text((288*S,764*S),'AUTOGRAPH   \u2022   ONE OF ONE   \u2022   1/1',font=F('team.ttf',21),fill='white',anchor='ms')
  d.rounded_rectangle((44*S,44*S,166*S,112*S),9*S,fill=GOLD,outline=NAVY,width=3*S); d.text((105*S,62*S),'NBA',font=F('team.ttf',23),fill=NAVY,anchor='mm'); d.text((104*S,89*S),'TODAY',font=F('name.ttf',37),fill=NAVY,anchor='mm')
  return o.resize((576,806),1)
if __name__=='__main__':
  A=[]
  for c in CARDS:
    for v in(0,2,3,4,5,6): o=front(c,v); A.append(o); o.save(G+f'f/n{c["n"]}-{v}.webp',quality=86,method=6); o.resize((210,294),1).save(G+f't/n{c["n"]}-{v}.webp',quality=84,method=6)
    if os.path.exists(HERE+f'now{c["n"]}_sign.webp'): o=signed(c); o.save(G+f'f/n{c["n"]}-7.webp',quality=90,method=6); o.resize((210,294),1).save(G+f't/n{c["n"]}-7.webp',quality=86,method=6)
    b=back(c); A.append(b); b.save(G+f'b/n{c["n"]}.webp',quality=86,method=6)
  if len(sys.argv)>1:
    C=Image.new('RGB',(4*420,1180),(38,40,46))
    for i,o in enumerate(A[-7:]): r=o.resize((400,560),1); C.paste(r,(10+i%4*420,15+i//4*580),r)
    C.save(sys.argv[1])
