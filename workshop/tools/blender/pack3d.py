"""Packs out/spr/*, out/l1bg.png and out/masks into ../art3d/ (committed; build.py inlines them).
Each sheet: equal cells, one anchor (the ground point under the character) shared by every frame."""
import json, math, os, glob, io
import numpy as np
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__))); A='../art3d'; os.makedirs(A,exist_ok=True)
Q=80; meta={'px':120,'sheets':{},'occ':[]}
key=lambda f:[int(t) if t.isdigit() else t for t in __import__('re').split(r'(\d+)',os.path.basename(f)[:-4])]
def box(a): ys,xs=np.where(a>10); return xs.min(),ys.min(),xs.max()+1,ys.max()+1
def save(im,name,q=Q): im.save(f'{A}/{name}.webp','WEBP',quality=q,alpha_quality=85,method=6)
def group(name,files,icons):
    w,h,cz,px=map(float,open(os.path.dirname(files[0])+'/frame.txt').read().split()); ims=[Image.open(f).convert('RGBA') for f in files]
    b=[box(np.asarray(i)[...,3]) for i in ims]; x0,y0,x1,y1=min(q[0] for q in b)-2,min(q[1] for q in b)-2,max(q[2] for q in b)+2,max(q[3] for q in b)+2
    x0,y0,x1,y1=max(0,x0),max(0,y0),min(ims[0].width,x1),min(ims[0].height,y1); fw,fh=int(x1-x0),int(y1-y0); n=len(ims); cols=max(1,min(n,3600//fw,math.ceil(math.sqrt(n*fh/fw))))
    S=Image.new('RGBA',(cols*fw,math.ceil(n/cols)*fh)); F={}
    for i,(im,f) in enumerate(zip(ims,files)): S.paste(im.crop((x0,y0,x1,y1)),(i%cols*fw,i//cols*fh)); F[os.path.basename(f)[:-4]]=i
    ax=w/2*px-x0; ay=h/2*px+cz*math.cos(math.radians(52))*px-y0; save(S,name)
    meta['sheets'][name]={'fw':fw,'fh':fh,'ax':round(ax,1),'ay':round(ay,1),'cols':cols,'f':F,'top':round(ay-(b[0][1]-y0),1)}
    for f,out in icons:
        im=ims[[os.path.basename(q)[:-4] for q in files].index(f)]; im=im.crop(box(np.asarray(im)[...,3])); im.thumbnail((190,190),Image.LANCZOS); save(im,'icon_'+out,84); meta.setdefault('icons',{})[out]=[im.width,im.height]
for n in('naughty','imp','bandit','ghost','yeti','krampus'):
    fs=sorted(glob.glob(f'out/spr/{n}/*.png'),key=key)
    if fs: group(n,fs,[('s1',n)])
fs=sorted(glob.glob('out/spr/truck/*.png'),key=key)
if fs: group('truck',fs,[('h03_0','truck')])
for n in('elf','mortar','cocoa','reindeer'):
    fs=sorted(glob.glob(f'out/spr/{n}/*.png'),key=key)
    if fs: group(n,fs,[(f'{l}_0',f'{n}{l}') for l in range(4) if any(f.endswith(f'/{l}_0.png') for f in fs)])
for n in('coin','present','mintball','snowball'): group(n,[f'out/spr/{n}/0.png'],[('0',n)])
# background + things characters can walk behind
bg=Image.open('out/l1bg.png').convert('RGB'); save(bg,'bg_workshop',86); B=np.asarray(bg); cells=[]
for i,gx,gy,t in json.load(open('out/masks/list.json')):
    if gy<.5: continue
    a=np.asarray(Image.open(f'out/masks/{i}.png'))[...,3]
    if a.max()<20: continue
    base=gy+.6 if abs(gx-14.55)<.05 and t=='EMPTY' and abs(gy-5.35)<.05 else gy     # the workshop's front wall
    x0,y0,x1,y1=box(a); cells.append((Image.fromarray(np.dstack([B[y0:y1,x0:x1],a[y0:y1,x0:x1]])),int(x0),int(y0),round(2+(base+.5)*48,1)))
cells.sort(key=lambda c:-c[0].height); x=y=rh=0; W=1024; P=[]
for im,dx,dy,by in cells:
    if x+im.width>W: x=0; y+=rh+2; rh=0
    P.append((im,x,y,dx,dy,by)); x+=im.width+2; rh=max(rh,im.height)
S=Image.new('RGBA',(W,y+rh))
for im,x,y,dx,dy,by in P: S.paste(im,(x,y)); meta['occ'].append([x,y,im.width,im.height,dx,dy,by])
save(S,'occ_workshop',84); json.dump(meta,open(f'{A}/meta.json','w'),separators=(',',':'))
print({f:os.path.getsize(f'{A}/{f}')//1024 for f in sorted(os.listdir(A))}, sum(os.path.getsize(f'{A}/{f}') for f in os.listdir(A))//1024,'KB')
