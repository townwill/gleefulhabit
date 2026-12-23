import asyncio,sys,json
from playwright.async_api import async_playwright
BOT='''async([lv,mode,ov])=>{const W=__wd;Object.assign(W.LEVELS[lv],ov||{});const rows=[],lossW={};let far=0,coins=[];await W.startLevel(lv,mode=='noup'?'noup':mode=='elf'?'elves':null);const S=()=>W.S,L=W.LEVELS[lv];
const cost=Object.fromEntries(Object.entries(W.TW).map(([k,t])=>[k,[t.cost,...t.ups]]));
const B=W.blocked(),R=W.routes(),pts=[];R.forEach((r,ri)=>r.segs.forEach(s=>{for(let d=0;d<s.L;d+=12){const x=s.a[0]+(s.b[0]-s.a[0])*d/s.L,y=s.a[1]+(s.b[1]-s.a[1])*d/s.L;if(x>20&&x<820)pts.push([x,y,ri])}}));
const rng=110+(L.reach||0)*48,cov=new Map();const free=[];for(let x=0;x<16;x++)for(let y=0;y<8;y++)if(!B.has(x+','+y))free.push([x,y]);
const tiles=[],w=pts.map(()=>1);while(tiles.length<(mode=='noup'||mode=='elf'?26:14)&&free.length){let bi=0,bs=-1;free.forEach(([x,y],i)=>{const cx=38+x*48+24,cy=2+y*48+24;let s=0;pts.forEach((p,k)=>{if(Math.hypot(p[0]-cx,p[1]-cy)<rng)s+=w[k]});if(s>bs){bs=s;bi=i}});const [x,y]=free.splice(bi,1)[0];tiles.push([x,y]);const cx=38+x*48+24,cy=2+y*48+24;pts.forEach((p,k)=>{if(Math.hypot(p[0]-cx,p[1]-cy)<rng)w[k]*=.8})}
let seq=mode.includes(',')?mode.split(',').map(c=>({e:'elf',r:'robot',f:'frost',a:'archer',w:'watt',g:'fred'}[c])):{mix:['elf','robot','elf','frost','watt','fred','archer','robot','elf','watt','archer','fred','robot','elf'],elf:Array(14).fill('elf'),robot:['elf','robot','robot','elf','robot','robot','elf','robot','robot','robot','elf','robot','robot','robot'],lazy:['elf','elf','robot','archer','elf','frost','robot','archer'],noup:Array(30).fill(0).map((_,i)=>['elf','robot','archer','elf','frost','archer','robot','elf','archer','elf'][i%10]),focus:['elf','robot','elf','archer','watt','robot','fred','archer','watt'],watts:['elf','watt','watt','watt','elf','watt','watt','watt','elf','watt'],freds:['elf','fred','robot','fred','archer','fred','elf','fred','archer','fred'],old:['elf','robot','elf','archer','frost','robot','elf','archer','robot']}[mode];
seq=seq.map(k=>k=='frost'&&lv<1?'elf':k=='archer'&&lv<2?'elf':k=='watt'&&lv<4?(lv<2?'elf':'archer'):k=='fred'&&lv<5?'robot':k);const every=mode=='lazy'?150:30;
let pi=0,g=0,log=[],lw=0,ll=S().lives;const t0=performance.now();while(!S().over&&g++<600000){const s=S();if(!s.queue.length&&!s.enemies.length){if(s.wave){rows.push(Math.round(100*far));coins.push(Math.round(s.money))}far=0;if(s.lives<ll){lossW[s.wave]=ll-s.lives;log.push(s.wave+':-'+(ll-s.lives));ll=s.lives}W.startWave()}
 if(g%every==0){if(pi<seq.length&&pi<tiles.length&&pi<3+s.wave*(mode=='noup'?2.2:1)){const k=seq[pi],[x,y]=tiles[pi];if(s.money>=cost[k][0]){s.money-=cost[k][0];s.towers.push({k,x,y,lv:0,cd:0,spent:50});pi++}}
 else{const t=s.towers.filter(t=>t.lv<3&&mode!='noup').sort((a,b)=>cost[a.k][a.lv+1]-cost[b.k][b.lv+1])[0];if(t){if(s.money>=cost[t.k][t.lv+1]){s.money-=cost[t.k][t.lv+1];t.lv++}}else{const q=s.towers.filter(t=>t.m===undefined&&mode!='noup').sort((a,b)=>W.masterCost(a)-W.masterCost(b))[0];if(q&&s.money>=W.masterCost(q)){s.money-=W.masterCost(q);q.m=(pi+s.towers.indexOf(q))%2}}}}
 W.update(1/30);for(const e of S().enemies){const R0=W.routes()[e.p];if(R0&&!e.back)far=Math.max(far,Math.min(1,e.d/R0.len))}if(g%3000==0)await new Promise(r=>setTimeout(r))}
rows.push(Math.round(100*far));return {lives:S().lives,wave:S().wave,n:L.waves.length,money:Math.round(S().money),far:rows,m:S().towers.filter(t=>t.m!==undefined).length,lost:log.join(' '),lossW:lossW}}'''

UPS={'none':'{}','half':json.dumps({k:1 for k in 'elf1 mor1 coc1 rei1 bon1 wat1 fre1'.split()}),'all':json.dumps({k:1 for k in 'elf1 elf2 mor1 mor2 coc1 coc2 rei1 rei2 bon1 bon2 bon3 bon4 wat1 wat2 fre1 fre2'.split()})}
async def runall(jobs):
    async with async_playwright() as p:
        b=await p.chromium.launch(); cur=None; pg=await b.new_page(viewport={'width':844,'height':390}); pg.on('pageerror',lambda e:print('ERR',str(e))); await pg.goto('http://localhost:9011/preview3d.html')
        for lv,mode,ups,ov in jobs:
            if ups!=cur:
                await pg.evaluate("u=>{localStorage.clear();localStorage.setItem('wd-me',JSON.stringify('will'));localStorage.setItem('wd-p-will',JSON.stringify({stars:[3,3,3,3,3,3,3,3,3,3],ups:JSON.parse(u),upsT:1}))}",UPS[ups]); await pg.reload(); await pg.wait_for_timeout(700); await pg.evaluate("()=>{window.requestAnimationFrame=()=>0}"); cur=ups
            r=await pg.evaluate(BOT,[lv-1,mode,ov]); print(f"L{lv} {mode:18} {ups:4} {json.dumps(ov):28} lives {r['lives']:3} w{r['wave']}/{r['n']} coins {r['money']:5} masters {r['m']:2} far {r['far']} lost {r['lost']}",flush=True)
        await b.close()
if __name__=='__main__': asyncio.run(runall(eval(sys.argv[1])))
