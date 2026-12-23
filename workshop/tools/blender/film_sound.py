"""Music and effects for the intro film, all synthesized here (Carol of the Bells, Jingle Bells and We Wish You are public domain tunes), then joins the shots.
python3 film_sound.py -> out/film/film.mp4"""
import numpy as np,os,subprocess,wave; from scipy.signal import butter,sosfilt,fftconvolve
os.chdir(os.path.dirname(os.path.abspath(__file__))); from film_cut import LEN
R=44100; D=sum(LEN.values()); N=int(R*(D+.5)); rng=np.random.default_rng(1); T0={}; q=0
for k,v in LEN.items(): T0[k]=q; q+=v
mus=np.zeros((N,2)); fx=np.zeros((N,2)); wet=np.zeros((N,2))
hz=lambda m:440*2**((m-69)/12); tt=lambda d:np.arange(int(R*d))/R
def add(b,s,t,g=1,pan=0,rv=.25):
    i=int(t*R); s=s[:max(0,N-i)]; st=np.stack([s*np.sqrt((1-pan)/2),s*np.sqrt((1+pan)/2)],1)*g*1.414; b[i:i+len(s)]+=st; wet[i:i+len(s)]+=st*rv
def filt(x,f,kind='low',o=2): return sosfilt(butter(o,f,kind,fs=R,output='sos'),x)
def bell(m,d=1.6,br=1): t=tt(d); f=hz(m); return sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*k) for r,a,k in((1,.6,3.2),(2.01,.28*br,5),(3.0,.14*br,8),(4.2,.12*br,12),(6.8,.06*br,20)))*np.minimum(1,t*600)
def pizz(m,d=.5): t=tt(d); f=hz(m); return sum(np.sin(2*np.pi*f*n*t)/n*np.exp(-t*(7+3*n)) for n in range(1,7))*np.minimum(1,t*300)*.6
def saw(m,d,cut,att=.03,rel=.08,vib=0): t=tt(d+rel); f=hz(m); y=sum(((t*f*k+vib*np.sin(2*np.pi*5.5*t)*.012+p)%1)*2-1 for k,p in((1,0),(1.004,.3),(.996,.7)))/3; return filt(y,cut)*np.minimum(1,t/att)*np.clip((d+rel-t)/rel,0,1)
def timp(m,d=.9,g=1): t=tt(d); f=hz(m); return (np.sin(2*np.pi*(f*t+f*.35*(1-np.exp(-t*18))/18))*np.exp(-t*5)+.25*filt(rng.normal(size=len(t)),900)*np.exp(-t*40))*g
def snare(d=.2): t=tt(d); return (filt(rng.normal(size=len(t)),[1500,8000],'band')*.6+np.sin(2*np.pi*190*t)*.4)*np.exp(-t*26)
def sleigh(d=.16): t=tt(d); return filt(rng.normal(size=len(t)),6500,'high')*np.exp(-t*30)*.5+sum(np.sin(2*np.pi*f*t) for f in(5200,6100,7350))*np.exp(-t*34)*.05
def noise(d,lo,hi,env): t=tt(d); return filt(rng.normal(size=len(t)),[lo,hi],'band')*env(t/d)
def sweep(f0,f1,d,env,p=1): t=tt(d); f=f0+(f1-f0)*(t/d)**p; return np.sin(2*np.pi*np.cumsum(f)/R)*env(t/d)
bump=lambda u:np.sin(np.pi*u)**2; fall=lambda k:(lambda u:np.minimum(1,u*60)*np.exp(-k*u))
OST=((0,70),(1,69),(1.5,70),(2,67))          # Bb A Bb G in three
# 1: music box, cut dead when he grabs the list
for b in range(4):
    for p,m in OST:
        t=.35+b*1.05+p*.35
        if t<3.8: add(mus,bell(m+12),t,.20,.2,.5); 
    if .35+b*1.05<3.8: add(mus,bell([43,41,39,38][b]+12,2.2,.4),.35+b*1.05,.14,-.2,.5)
a=T0['1']
for i in range(6): add(fx,timp(31,.5)+.0,a+.35+i*.477,.30-.0*i,-.7+.2*i,.2); add(fx,noise(.16,700,3500,fall(5)),a+.38+i*.477,.16,-.7+.2*i)     # hooves in snow
add(fx,noise(.4,500,4500,bump),a+3.78,.5,.2); add(fx,sweep(300,900,.3,bump),a+3.8,.12); add(mus,sweep(620,90,.45,fall(2),.6),a+3.88,.14)
for i in range(6): add(fx,saw(38-(i%2),.13,700,.01,.07)*1.3,a+4.42+i*.238,.42,0,.4)          # ho ho ho, but mean
add(mus,timp(31,1.6),a+4.25,.8,0,.5)
# 2: low tremolo and the quill
a=T0['2']; t=tt(5); tr=(saw(31,4.9,420,.4,.1)+saw(38,4.9,420,.4,.1))*(.75+.25*np.sin(2*np.pi*9*tt(5.0)[:int(R*5.0)])); add(mus,tr,a,.30,0,.3)
def scratch(d): t=tt(d); return filt(rng.normal(size=len(t)),[2200,7500],'band')*(.55+.45*np.sin(2*np.pi*13*t+2*np.sin(20*t)))*np.minimum(1,t*40)*np.minimum(1,(d-t)*40)
for s,d in((.45,.5),(1.35,.45),(2.35,.7)): add(fx,scratch(d),a+s,.42,.1,.12); add(mus,timp(34 if s<2 else 31,.9),a+s+d,.55,0,.4)
for i in range(4): add(mus,pizz(55+i%2,.4),a+3.35+i*.4,.30,.3,.4)
# 3: jolly tune, then poof
a=T0['3']; J=(76,76,76,None,76,76,76,None,76,79,72)
for i,m in enumerate(J):
    if m and i*.17<1.75: add(mus,bell(m,1),a+.05+i*.17,.24,.2,.3); add(mus,sleigh(),a+.05+i*.17,.35,-.2)
    if i%2==0 and i*.17<1.75: add(mus,pizz(48 if i%4==0 else 55),a+.05+i*.17,.35,-.2)
add(fx,sweep(300,1500,.3,bump),a+1.85,.16); add(fx,noise(1.0,120,2600,fall(5)),a+2.2,1.0,.1,.5); add(fx,timp(28,1.2),a+2.2,1.0,0,.4); add(fx,sweep(900,120,.7,fall(3)),a+2.22,.18,.1,.5); add(fx,sweep(420,820,.22,bump),a+2.2,.16,-.5)
for i in range(6): add(fx,saw(50+(i%2)*3-i//2,.12,1500,.01,.05),a+3.05+i*.3,.36,.1,.25)
add(mus,saw(31,1.8,500,.1,.3)+saw(37,1.8,500,.1,.3),a+3.0,.28,0,.4)
# 4: hop hop hop, then nothing at all
a=T0['4']
for i in range(3): add(fx,sweep(260,620,.2,bump),a+.03+i*.45,.22,-.7+.3*i,.1); add(fx,noise(.18,400,3000,fall(5)),a+.45*(i+1),.42,-.5+.2*i,.1)
add(fx,sweep(500,1050,.1,bump),a+2.35,.25); add(fx,noise(4.3,250,900,lambda u:.5+.3*np.sin(u*9)),a+.1,.045,0,.2)
for i in range(2):      # cricket
    for j in range(5): add(fx,np.sin(2*np.pi*4300*tt(.035))*bump(tt(.035)/.035),a+2.95+i*.72+j*.052,.09,.5,.2)
for i in range(2): add(fx,bell(98,.12,.2),a+[3.35,3.62][i],.05)
# 5-6: the full band, one bar a second
B=T0['5a']; b3=1/3
for b in range(17):
    t=B+b; root=[43,41,39,38][b%4]; six=b>=12
    if t>=T0['7']: break
    for p,m in OST:
        if t+p*b3<T0['7']:
            add(mus,bell(m+12,.9),t+p*b3,.17,.3,.3); add(mus,pizz(m,.35),t+p*b3,.30,-.3,.2)
            if b>=8: add(mus,bell(m+24,.7),t+p*b3,.08,.5,.3)
            if six: add(mus,saw(m-12,.14,1500,.01,.05),t+p*b3,.26,-.2,.25)
    add(mus,saw(root,.80,700,.01,.1),t,.42,0,.15); add(mus,timp(root-12 if root-12>27 else root,.8),t,.62,0,.25)
    for p in(1,2): add(mus,snare(),t+p*b3,.20 if b<4 else .27,.1,.2)
    for p in np.arange(0,3,.5): add(mus,sleigh(),t+p*b3,.30 if p%1==0 else .18,.4,.1)
    if b%4==3: [add(mus,snare(.12),t+(2+i/4)*b3,.12+.05*i,0,.2) for i in range(4)]
    if 4<=b<12: # strings carry the tune
        for p,d,m in [((0,1,74),(1,1,74),(2,1,74)),((0,.5,74),(.5,.5,72),(1,2,70)),((0,1,70),(1,1,70),(2,1,70)),((0,.5,72),(.5,.5,70),(1,2,69))][b%4]: add(mus,saw(m,d*b3*.92,2600,.03,.06,1),t+p*b3,.24,-.1,.35)
    if six:
        for m in(root,root+7,root+12): add(mus,saw(m,.55,900,.03,.2),t,.26,-.3,.35)
    if b in(0,4,8,12): add(mus,filt(rng.normal(size=int(R*1.6)),4000,'high')*np.exp(-tt(1.6)*3.2),t,.20,.2,.3)
a=T0['5a']
for s in(.75,1.45): add(fx,sweep(900,180,.13,fall(4)),a+s,.5,-.1); add(fx,noise(.35,700,5000,bump),a+s+.05,.38,.3)
add(fx,noise(.35,300,2500,bump),a+2.35,.5); add(fx,timp(26,1.2),a+2.72,1.5,.2,.4); add(fx,noise(.5,150,3000,fall(6)),a+2.72,.9,.2,.3); add(fx,bell(91,.8),a+2.72,.18,.2)
a=T0['5b']; add(fx,noise(1.4,3000,11000,bump),a+.62,.42,.1,.4); [add(fx,bell(rng.integers(96,110),.5),a+.75+i*.075,.07,rng.uniform(-.6,.6),.5) for i in range(15)]
add(fx,sweep(180,260,.4,lambda u:u*.6),a+2.25,.2,-.3); add(fx,sweep(340,90,.25,fall(5)),a+2.75,.8,-.2); add(fx,noise(.5,900,7000,lambda u:np.sin(np.pi*u**.6)**2),a+2.8,.65,.4)
a=T0['5c']
for s in(.55,1.0,1.4): t=tt(.32); z_=(((t*95)%1)*2-1)*(rng.random(len(t))>.35); add(fx,filt(z_+.6*rng.normal(size=len(t)),[700,9000],'band')*np.exp(-t*8),a+s,.75,-.2,.25); add(fx,sweep(2600,300,.2,fall(4)),a+s,.16)
add(fx,noise(.25,500,3500,bump),a+2.42,.4,.1)
for i in range(3):
    add(fx,sweep(420+90*i,980+90*i,.22,bump),a+2.55+.16*i,.24,.1+.2*i); [add(fx,sweep(700+120*i,1250+120*i,.07,bump),a+3.05+.16*i+j*.31,.13,.1+.2*i) for j in range(3)]
a=T0['6']; add(fx,noise(5.2,300,1500,lambda u:np.sin(np.pi*u)**.6),a,.16,0,.2)
for i in range(11): add(fx,noise(.14,90,900,fall(5)),a+.2+i*.33,.25+.045*i,(-.4,.4)[i%2],.2)
t=tt(3.4); add(fx,sum(g*np.sin(2*np.pi*98*r*t)*np.exp(-t*k) for r,g,k in((.5,.5,1),(1,.6,1.4),(1.19,.35,2),(1.5,.25,2.4),(2,.3,3),(2.74,.18,4.5))),a+3.35,.75,0,.6)
for i,m in enumerate((33,36,38,40,31)): add(fx,saw(m,.75,1100,.06,.3)*(1+.5*np.sin(2*np.pi*31*tt(1.05))),a+4.3+.05*i,.34,(-.6,-.3,0,.3,.6)[i],.4)
# 7: hold your breath, throw, splat
a=T0['7']; [add(mus,timp(31,.3),a+i*.085,.08+.035*i,0,.2) for i in range(14)]; add(fx,bell(100,.5),a+.45,.15,.2,.4)
add(fx,sweep(300,1100,.68,lambda u:u**1.5*.8),a+1.42,.22); add(fx,noise(.72,400,6000,lambda u:u**2),a+1.38,.9,0,.2); add(fx,noise(.55,80,2600,fall(6)),a+2.05,1.7,0,.3); add(fx,timp(26,.9),a+2.05,1.3,0,.3)
add(fx,noise(1.0,200,1600,lambda u:np.sin(np.pi*u)),a+2.75,.35,0,.2)
# 8: title
a=T0['8']; W=((.55,.17,74),(.72,.17,74),(.89,.34,76),(1.23,.34,81),(1.57,.34,78),(1.91,1.7,79))
for s,d,m in W:
    add(mus,bell(m+12,2),a+s,.26,.2,.4); add(mus,saw(m,d*.92,3000,.02,.15,1),a+s,.26,-.1,.35); add(mus,sleigh(),a+s,.5,.3); add(mus,timp({74:38,76:36,81:33,78:38,79:43}[m],.6),a+s,.4,0,.2)
for m in(43,50,55,59,62,67,71): add(mus,saw(m,1.45,1900,.02,.4),a+1.91,.17,(m%5-2)*.25,.4); 
[add(mus,bell(m,1.8),a+1.91+i*.06,.15,-.4+.13*i,.5) for i,m in enumerate((79,83,86,91,95,98,103))]; add(mus,timp(31,1.4),a+1.91,.9,0,.4); [add(mus,sleigh(),a+2.0+i*.11,.4-.03*i,.3) for i in range(12)]
for i in range(6): add(fx,noise(.14,400,3000,fall(5)),a+1.15+.07*i,.2,-.6+.24*i)
ir=rng.normal(size=(int(R*1.5),2))*np.exp(-np.arange(int(R*1.5))/R*4.2)[:,None]; ir=np.stack([filt(ir[:,i],4500) for i in(0,1)],1); ir/=np.sqrt((ir**2).sum(0)); rv=np.stack([fftconvolve(wet[:,i],ir[:,i])[:N] for i in(0,1)],1)
x=(mus*.95+fx*.9+rv*.8)[:int(R*D)]; x=np.tanh(x*1.15); e=np.ones(len(x)); e[-int(R*.35):]=np.linspace(1,0,int(R*.35)); x*=e[:,None]; x*=.89/np.abs(x).max()
w=wave.open('out/film/sound.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
for k in LEN: i=int(T0[k]*R); s=x[i:i+int(LEN[k]*R)]; print(k,'rms %.1f dB  peak %.2f'%(20*np.log10(np.sqrt((s**2).mean())+1e-9),np.abs(s).max()))
if all(os.path.exists(f'out/film/cut/{k}.mp4') for k in LEN):
    open('out/film/cut/list.txt','w').write(''.join(f"file '{k}.mp4'\n" for k in LEN))
    subprocess.run('ffmpeg -y -loglevel error -f concat -i out/film/cut/list.txt -i out/film/sound.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart -shortest out/film/film.mp4',shell=True,check=True); print(subprocess.run('ffprobe -v error -show_entries format=duration,size out/film/film.mp4',shell=True,capture_output=True,text=True).stdout)
