"""Cut the Gemini sprite sheets (solid magenta background) into sprites.

Usage: python3 safari/tools/cut_sheets.py
Reads safari/tools/sheets/*.jpg, writes safari/tools/spr/<name>.webp, the two
ground tiles (tile_grass.jpg, tile_dirt.jpg) and spr/meta.json (original size of
each sprite in sheet pixels; the game scales frames of one character together).
Each sheet is a grid; cells are named in reading order (None = skip).
Needs Pillow, numpy, scipy.
"""
import json, os, numpy as np
from PIL import Image
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__))
SH, OUT = os.path.join(HERE, 'sheets'), os.path.join(HERE, 'spr')
SHEETS = {
 'def1': (4,3,['ele_idle','ele_rear','ele_runA','ele_runB','buf_idle','buf_hook','buf_walk','buf_snort','bad_hole','bad_leap','bad_lunge','bad_idle']),
 'def2': (4,3,['bird_idle','bird_kick','bird_flyA','bird_flyB','por_idle','por_fling','por_ball','por_quills','lion_idle','lion_pounce','lion_roar','lion_walk']),
 'poachers': (4,4,['gru_A','gru_B','gru_act','gru_stun','tra_A','tra_B','tra_act','tra_stun','net_A','net_B','net_act','net_stun','saw_A','saw_B','saw_act','saw_stun']),
 'boss': (4,3,['truck','truck_dmg',None,None,'hy_A','hy_B','hy_idle','hy_laugh','gnu_A','gnu_B','gnu_C','gnu_idle']),
 'babies': (4,4,['ele_b0','ele_b1','ele_b2','ele_b3','zeb_b0','zeb_b1','zeb_b2','zeb_b3','rhi_b0','rhi_b1','rhi_b2','rhi_b3','gir_b0','gir_b1','gir_b2','gir_b3']),
 'props': (4,3,['tree','rocks','bush','grass','hut','fence','posts','fire','snare','netprop','wall','sign']),
 'walk4': (4,4,['gru_w0','gru_w1','gru_w2','gru_w3','tra_w0','tra_w1','tra_w2','tra_w3','net_w0','net_w1','net_w2','net_w3','saw_w0','saw_w1','saw_w2','saw_w3']),
 'extra': (4,4,['lion_wA','lion_wB','lion_pin','lion_rest','gru_sA','tra_sA','net_sA','saw_sA','gru_sB','tra_sB','net_sB','saw_sB','ele_hop','zeb_hop','rhi_hop','gir_hop']),
}
os.makedirs(OUT, exist_ok=True)
meta = {}
for sheet,(C,R,names) in SHEETS.items():
  a = np.asarray(Image.open(f'{SH}/{sheet}.jpg').convert('RGB')).astype(np.float32)
  H,W,_ = a.shape; r,g,b = a[...,0],a[...,1],a[...,2]
  d = np.sqrt((r-250)**2+(g-3)**2+(b-250)**2)
  alpha = np.clip((d-95)/(175-95),0,1)
  ex = np.clip(np.minimum(r,b)-g,0,None)          # magenta spill
  rgb = np.dstack([r-ex,g,b-ex]).clip(0,255)
  mask = alpha>0.5
  lab,n = ndi.label(ndi.binary_dilation(mask,iterations=3))
  sizes = ndi.sum(mask,lab,range(1,n+1)); cells = {}
  for i,sl in enumerate(ndi.find_objects(lab)):
    if sizes[i]<40: continue
    cy=(sl[0].start+sl[0].stop)/2; cx=(sl[1].start+sl[1].stop)/2
    k=min(R-1,int(cy/(H/R)))*C+min(C-1,int(cx/(W/C)))
    box=(sl[0].start,sl[0].stop,sl[1].start,sl[1].stop)
    if k in cells: o=cells[k]; box=(min(o[0],box[0]),max(o[1],box[1]),min(o[2],box[2]),max(o[3],box[3]))
    cells[k]=box
  for k,nm in enumerate(names):
    if not nm: continue
    if k not in cells: print('MISSING',sheet,nm); continue
    y0,y1,x0,x1=cells[k]; y0=max(0,y0-2);x0=max(0,x0-2);y1=min(H,y1+2);x1=min(W,x1+2)
    img=Image.fromarray(np.dstack([rgb[y0:y1,x0:x1],alpha[y0:y1,x0:x1]*255]).astype(np.uint8),'RGBA')
    sh,sw=y1-y0,x1-x0; sc=min(1,170/max(sh,sw*0.75))
    if sc<1: img=img.resize((max(1,round(sw*sc)),max(1,round(sh*sc))),Image.LANCZOS)
    img.save(f'{OUT}/{nm}.webp',quality=88,method=6); meta[nm]={'h':int(sh),'w':int(sw)}
# one gate post = left part of the 'posts' pair
im=Image.open(f'{OUT}/posts.webp'); w,h=im.size; p=im.crop((0,0,int(w*0.42),h)); p=p.crop(p.getbbox())
p.save(f'{OUT}/post.webp',quality=88); meta['post']={'h':int(meta['posts']['h']*p.size[1]/h),'w':int(meta['posts']['w']*p.size[0]/w)}
# ground tiles from tex.jpg (left = grass, right = dirt), made seamless by cross-fading the edges
def seamless(im,bw):
  a=np.asarray(im).astype(np.float32); H,W,_=a.shape; o=a[:H-bw].copy()
  for y in range(bw): o[y]=a[y]*(y/bw)+a[H-bw+y]*(1-y/bw)
  a=o; o=a[:,:W-bw].copy()
  for x in range(bw): o[:,x]=a[:,x]*(x/bw)+a[:,W-bw+x]*(1-x/bw)
  return Image.fromarray(o.clip(0,255).astype(np.uint8))
t=Image.open(f'{SH}/tex.jpg').convert('RGB')
for nm,box,sc in (('tile_grass',(4,4,664,752),0.5),('tile_dirt',(680,4,1340,752),0.6)):
  im=seamless(t.crop(box),60); im.resize((round(im.width*sc),round(im.height*sc)),Image.LANCZOS).save(f'{OUT}/{nm}.jpg',quality=86)
json.dump(meta,open(f'{OUT}/meta.json','w'),indent=0)
print(len(meta),'sprites')
