from PIL import Image, ImageDraw, ImageFont
import glob, os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
f=[x for x in glob.glob('/usr/share/fonts/**/*Bold*.ttf',recursive=True) if 'Sans-Bold.' in x or 'Sans-Bold.ttf' in x][0]
F=ImageFont.truetype(f,30)
N=[('Towers',['Snowball Elf','Peppermint Mortar','Cocoa Fountain','Reindeer Stable'],[-2.05,-.7,.65,2.05],5.7),('Baddies',['Naughty-List Elf','Coal Imp','Present Bandit','Ghost of Xmas Past'],[-2.0,-.72,.65,2.05],5.7),('Big',['Logging Truck','Icicle Yeti','Krampus'],[-2.4,1.05,2.75],7.9)]
o=Image.new('RGB',(1320,3*560),(24,30,52)); d=ImageDraw.Draw(o)
for i,(t,n,x,w) in enumerate(N):
    o.paste(Image.open(f'out/row{i+1}.png').convert('RGB'),(0,i*560))
    for a,b in zip(n,x): d.text((660+b/w*1320,i*560+530),a,font=F,fill=(255,255,255),anchor='mm')
o.save('out/cast.png')
