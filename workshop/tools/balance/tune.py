
import asyncio,json,sys
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from bot import *
async def main(lvls):
    out={}
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':844,'height':390}); pg.on('pageerror',lambda e:print('ERR',str(e))); await pg.goto('http://localhost:9011/preview3d.html')
        await pg.evaluate("u=>{localStorage.clear();localStorage.setItem('wd-me',JSON.stringify('will'));localStorage.setItem('wd-p-will',JSON.stringify({stars:[3,3,3,3,3,3,3,3,3,3],ups:JSON.parse(u),upsT:1}))}",UPS['half']); await pg.reload(); await pg.wait_for_timeout(700); await pg.evaluate("()=>{window.requestAnimationFrame=()=>0}")
        for lv in lvls:
            await pg.evaluate("u=>localStorage.setItem('wd-p-will',JSON.stringify({stars:[3,3,3,3,3,3,3,3,3,3],ups:JSON.parse(u),upsT:1}))",UPS['none' if lv<3 else 'half']); await pg.reload(); await pg.wait_for_timeout(600); await pg.evaluate("()=>{window.requestAnimationFrame=()=>0}")
            n=await pg.evaluate("l=>__wd.LEVELS[l].waves.length",lv-1); top=.80 if lv<3 else .85 if lv<5 else .89 if lv<8 else .92; tgt=[.50+(top-.50)*(i/(n-1))**.8 for i in range(n)]
            for i in range(3,n-2,4): tgt[i]-=.10
            T=[1.0]*n; best=None
            for it in range(14):
                F=[[] for _ in range(n)]; res=[]
                for m in('mix','focus'):
                    r=await pg.evaluate(BOT,[lv-1,m,{'tough':T,'late':0,'push':0}]); res.append((r['lives'],r['wave'])); L=r['lossW']
                    for i,f in enumerate(r['far'][:n]): F[i].append(f/100+min(.35,.04*L.get(str(i+1),0)) if f<100 or str(i+1) in L else .97)
                av=[sum(x)/len(x) if x else None for x in F]; err=sum(abs(a-t) for a,t in zip(av,tgt) if a)/n+sum(1 for a in av if a is None)*.2
                if best is None or err<best[0]: best=(err,T[:],av,res)
                for i in range(n):
                    if av[i] is None: T[i]=T[i-1]; continue
                    lo,hi=(.8,1.35) if i<4 else (.7,4 if lv>4 else 3); T[i]=round(max(lo,min(hi,T[i]*(tgt[i]/av[i])**(1.5 if it<6 else .8))),2)
            out[lv]=best[1]; print(lv,round(best[0],3),best[1],[round(100*a) if a else a for a in best[2]],best[3],flush=True)
        await b.close()
    json.dump(out,open(f'/tmp/tough_{lvls[0]}.json','w'))
asyncio.run(main(eval(sys.argv[1])))
