# Mega Box art for 10 packs of 6 (Will, 2026-12-27): paints new numbers over mbox_front/side and pack/packb, writes mbox2_*, packm, packbm.
# usage: python3 mega10.py <folder with Montserrat_800ExtraBold.ttf etc.>   (npm i @expo-google-fonts/montserrat)
import sys,glob,os,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
F=sys.argv[1];G=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
font=lambda w,s:ImageFont.truetype([p for p in glob.glob(f'{F}/**/Montserrat_{w}*.ttf',recursive=True) if 'Italic' not in p][0],s)
NAVY=(17,24,51);BLUE=(29,66,160);GOLD=(255,196,40)
def wipe(im,boxes):
    # smooth background: blend each box from its own edges, columns top to bottom
    a=np.asarray(im).astype(np.float32).copy()
    for x0,y0,x1,y1 in boxes:
        t=np.linspace(0,1,y1-y0)[:,None,None];a[y0:y1,x0:x1]=a[y0-1,x0:x1]*(1-t)+a[y1,x0:x1]*t
    return Image.fromarray(a.round().astype(np.uint8),im.mode)
def text(im,s,w,h,col,x=None,cx=None,rx=None,base=None,sp=0):
    # h = height of a capital or digit in pixels; drawn 4x and shrunk for clean edges
    k=4;size=int(h*k/.70);f=font(w,size);W=im.width*k;L=Image.new('L',(W,int(h*k*2)),0);d=ImageDraw.Draw(L);X=20;ws=0
    for c in s:d.text((X+ws,h*k*1.5),c,font=f,fill=255,anchor='ls');ws+=f.getlength(c)+sp*k
    bb=L.getbbox();g=L.crop((bb[0],0,bb[2],L.height));g=g.resize((max(1,round(g.width/k)),round(g.height/k)),Image.LANCZOS)
    X=x if x is not None else round(cx-g.width/2) if cx is not None else rx-g.width
    y=round(base-h*1.5);c=Image.new('RGB',g.size,col)
    if im.mode=='RGBA':a=im.getchannel('A');r=im.convert('RGB');r.paste(c,(X,y),g);r.putalpha(a);im.paste(r)
    else:im.paste(c,(X,y),g)
    return X+g.width
O=lambda n:Image.open(G+n+'.webp')
S=lambda im,n:im.save(G+n+'.webp',quality=92,method=6)
f=O('mbox_front').convert('RGB')
f=wipe(f,[(50,570,92,600),(192,570,224,600),(332,570,384,600),(472,570,572,602)])
for s,cx in (('10',71),('6',208),('60',358)):text(f,s,'900',23,BLUE,cx=cx,base=598)
e=text(f,'1-2','900',23,BLUE,x=466,base=598)
text(f,'HITS IN','700',7.6,NAVY,x=e+7,base=585,sp=1.1);text(f,'EVERY PACK','700',7.6,NAVY,x=e+7,base=598,sp=1.1)
S(f,'mbox2_front')
s=O('mbox_side').convert('RGB');ys=[203,231,259,286,314,342]
s=wipe(s,[(232,y-10,280,y+10) for y in ys]+[(18,370,196,394)])
for y,t in zip(ys,['1:1.8','1:3.8','1:4.8','1:4.8','1:4','1:100']):text(s,t,'800',9.6,NAVY,rx=276,base=y+5)
text(s,'10 PACKS, 60 CARDS','800',10.2,NAVY,x=22,base=387)
S(s,'mbox2_side');S(O('mbox_top').convert('RGB'),'mbox2_top')
p=O('pack');d=ImageDraw.Draw(p);d.rectangle((212,720,236,748),fill=(255,255,255,255));text(p,'6','800',17,NAVY,cx=224,base=742);S(p,'packm')
b=O('packb');yy=[322,413,504];LX,RX=138,421
b=wipe(b,[(cx-42,y-15,cx+42,y+16) for y in yy for cx in (LX,RX)]+[(350,148,378,171)])
for y,l,r in zip(yy,['1:1.8','1:4.8','1:4'],['1:3.8','1:4.8','1:100']):text(b,l,'900',21,GOLD,cx=LX,base=y+10);text(b,r,'900',21,GOLD,cx=RX,base=y+10)
text(b,'6','700',16,(255,255,255),cx=364,base=168);S(b,'packbm')
