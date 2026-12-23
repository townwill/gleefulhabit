"""Packs everything rendered into ../art3d/ (committed; build.py reads it).   python3 pack3d.py           all of it
   python3 pack3d.py only watt,cash0    just these characters, everything else stays
   python3 pack3d.py scenes    only maps, story pictures, portraits, thumbnails and the train (characters stay as they are)
Each frame is trimmed: f[name] = [sheet x, y, w, h, left, top], left/top measured from the ground point under the character."""
import json, math, os, glob, io, sys
import numpy as np
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__))); A='../art3d'; os.makedirs(A,exist_ok=True); ONLY=sys.argv[2].split(',') if 'only' in sys.argv else None; ALL='scenes' not in sys.argv
if ALL and not ONLY: [os.remove(f) for f in glob.glob(A+'/*')]
Q=80; meta={'px':120,'sheets':{}} if ALL and not ONLY else json.load(open(A+'/meta.json')); ONLY or meta.pop('occ',None)
key=lambda f:[int(t) if t.isdigit() else t for t in __import__('re').split(r'(\d+)',os.path.basename(f)[:-4])]
def box(a): ys,xs=np.where(a>10); return xs.min(),ys.min(),xs.max()+1,ys.max()+1
def save(im,name,q=Q): im.save(f'{A}/{name}.webp','WEBP',quality=q,alpha_quality=85,method=6)
def group(name,files,icons):
    if ONLY and name not in ONLY: return
    w,h,cz,px=map(float,open(os.path.dirname(files[0])+'/frame.txt').read().split()); ims=[Image.open(f).convert('RGBA') for f in files]
    ax=w/2*px; ay=h/2*px+cz*math.cos(math.radians(52))*px; F={}; x=y=rh=0; P=[]     # anchor = ground point under the character
    if name=='yeti':      # white fur vanishes on snow: push the cool, pale pixels toward ice blue
        for k,im in enumerate(ims):
            v=np.asarray(im).astype(np.float32); c=v[...,:3]; m=np.clip((c[...,2]-c[...,0]+14)/14,0,1)*np.clip(1.6-(c.max(-1)-c.min(-1))/75,0,1); c*=1-m[...,None]*np.array([.25,.11,.0]); ims[k]=Image.fromarray(v.clip(0,255).astype(np.uint8),'RGBA')
    cut=[(f,im,box(np.asarray(im)[...,3])) for f,im in zip(files,ims)]
    for f,im,(x0,y0,x1,y1) in sorted(cut,key=lambda c:c[2][1]-c[2][3]):                # tallest first, packed in rows, each frame trimmed
        x0,y0,x1,y1=max(0,x0-1),max(0,y0-1),min(im.width,x1+1),min(im.height,y1+1); w_,h_=int(x1-x0),int(y1-y0)
        if x+w_>2048: x=0; y+=rh+2; rh=0
        P.append((im.crop((x0,y0,x1,y1)),x,y)); F[os.path.basename(f)[:-4]]=[x,y,w_,h_,round(x0-ax,1),round(y0-ay,1)]; x+=w_+2; rh=max(rh,h_)
    S=Image.new('RGBA',(2048,y+rh)); [S.paste(im,(x,y)) for im,x,y in P]; save(S,name); print(name,S.size)
    meta['sheets'][name]={'top':-F[os.path.basename(files[0])[:-4]][5],'f':F}
    for f,out in icons:
        im=ims[[os.path.basename(q)[:-4] for q in files].index(f)]; im=im.crop(box(np.asarray(im)[...,3])); im.thumbnail((190,190),Image.LANCZOS); save(im,'icon_'+out,84); meta.setdefault('icons',{})[out]=[im.width,im.height]
if ALL:
    for n in [f'{b}{r}' for b in('naughty','coal','robin','santa','copter','cash','shel') for r in range(3)]+['yeti','krampus']:
        fs=sorted(glob.glob(f'out/spr/{n}/*.png'),key=key)
        if fs: group(n,fs,[('s1',n)])
    for n in('elf','robot','frost','archer','watt','fred'):
        fs=sorted(glob.glob(f'out/spr/{n}/*.png'),key=key)
        if fs: group(n,fs,[(f'{l}_0_a1',f'{n}{l}') for l in range(4)])
    fs=sorted(glob.glob('out/spr/gman/*.png'),key=key); fs and group('gman',fs,[('a0','gman')])
    for n in('coin','present','snowball','pot'): group(n,[f'out/spr/{n}/0.png'],[('0',n)])
group('train',['out/spr/train/0.png'],[])
if ONLY: json.dump(meta,open(f'{A}/meta.json','w'),separators=(',',':')); sys.exit()
# backgrounds + things characters can walk behind
def level(src,masks,name,key_):
    # src is the tall picture (844 x 642 tiles-and-edges at 2.5x); the cut-outs come from its middle 390, which is what the masks (2x) were rendered for
    bg=Image.open(src).convert('RGB'); assert bg.size==(2110,1605),(src,bg.size); save(bg,'bg_'+name,82); bg=bg.crop((0,315,2110,1290)); B=np.asarray(bg); cells=[]
    for i,gx,gy,t in (json.load(open(masks+'/list.json')) if os.path.exists(masks+'/list.json') else print('NO MASKS',name) or []):
        if gy<.5: continue
        a=np.asarray(Image.open(f'{masks}/{i}.png').getchannel('A').resize(bg.size,Image.BICUBIC))
        if a.max()<20: continue
        base=gy+.6 if name=='workshop' and abs(gx-14.55)<.05 and t=='EMPTY' and abs(gy-5.35)<.05 else gy     # the workshop's front wall
        x0,y0,x1,y1=box(a); cells.append((Image.fromarray(np.dstack([B[y0:y1,x0:x1],a[y0:y1,x0:x1]])),int(x0),int(y0),round(2+(base+.5)*48,1)))
    cells.sort(key=lambda c:-c[0].height); x=y=rh=0; W=1280; P=[]
    for im,dx,dy,by in cells:
        if x+im.width>W: x=0; y+=rh+2; rh=0
        P.append((im,x,y,dx,dy,by)); x+=im.width+2; rh=max(rh,im.height)
    S=Image.new('RGBA',(W,max(2,y+rh))); meta[key_]=[]
    for im,x,y,dx,dy,by in P: S.paste(im,(x,y)); meta[key_].append([x,y,im.width,im.height,dx,dy,by])
    save(S,'occ_'+name,84)
def story(f,n):
    im=Image.open(f'out/story/{f}.png').convert('RGB')
    if im.width==1688: save(im,n,82)
    else: print('draft, keeping the old',n)
meta['occS']=2.5; ARTS=['workshop','lake']+[f'l{n}' for n in range(3,11)]; maps={}
for n,art in enumerate(ARTS,1):
    level(f'out/l{n}tall.png','out/masks'+(str(n) if n>1 else ''),art,'occ_'+art)
    im=Image.open(f'out/l{n}tall.png').convert('RGB').crop((0,315,2110,1290)); save(im.resize((300,round(300*im.height/im.width)),Image.LANCZOS),'th_'+art,80)
    if n>2: maps[art]=json.load(open(f'out/map{n}.json'))
    story(f's{n}','story_'+art)
for k in('end','title'): story(k,'story_'+k)
for f in glob.glob('out/story/p_*.png'): im=Image.open(f).convert('RGBA'); save(im.crop(box(np.asarray(im)[...,3])),os.path.basename(f)[:-4],84)
json.dump(maps,open(A+'/maps.json','w'),separators=(',',':'))
json.dump(meta,open(f'{A}/meta.json','w'),separators=(',',':'))
print({f:os.path.getsize(f'{A}/{f}')//1024 for f in sorted(os.listdir(A))}, sum(os.path.getsize(f'{A}/{f}') for f in os.listdir(A))//1024,'KB')
