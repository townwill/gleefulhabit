// Gallery cash: sell doubles and numbered extras, buy tickets. node test_cash.js phone|desk
const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),R='/home/claude/gleefulhabit/';
const srv=http.createServer((q,r)=>{let u=q.url.split('?')[0],f=u=='/shed/'?'/tmp/t/live.html':R+u;let b;try{b=fs.readFileSync(f)}catch{r.writeHead(404);return r.end()}if(u=='/shed/')b=b.toString().replace(/<script type="module">\s*\/\* TOWNWILL-CLOUD-BEGIN[\s\S]*?<\/script>/,()=>'<script>'+fake+'</script>');if(u=='/shed/')b=b.replace(/morn=\(\)=>/,()=>'morn=()=>false&&');r.end(b)}).listen(9793);
const M=new Map();// path -> {v,d}
const fake=`(()=>{const J=x=>JSON.parse(JSON.stringify(x)),wd=(p,r)=>({id:p.split('/').pop(),exists:!!r,data:()=>r&&J(r.d)}),
poll=(get,next)=>{let last='';const f=async()=>{const x=await get();if(x.k!=last){last=x.k;next(x.s)}};f();const t=setInterval(f,250);return()=>clearInterval(t)};
const doc=p=>({id:p.split('/').pop(),path:p,get:async()=>wd(p,await dbGet(p)),set:d=>dbSet(p,J(d)),update:d=>dbUpd(p,J(d)),delete:()=>dbDel(p),onSnapshot:n=>poll(async()=>{const r=await dbGet(p);return{k:JSON.stringify(r)||'none',s:wd(p,r)}},n),collection:s=>col(p+'/'+s)});
const qy=(c,w)=>{const get=async()=>{const l=(await dbList(c)).filter(([p,r])=>w.every(([f,o,v])=>r.d[f]===v));return{k:JSON.stringify(l),s:{docs:l.map(([p,r])=>wd(p,r)),size:l.length,empty:!l.length,docChanges:()=>l.map(([p,r])=>({type:'added',doc:wd(p,r)}))}}};return{where:(f,o,v)=>qy(c,[...w,[f,o,v]]),orderBy(){return this},limit(){return this},get:async()=>(await get()).s,onSnapshot:n=>poll(get,n)}};
const col=c=>Object.assign(qy(c,[]),{path:c,doc:id=>doc(c+'/'+(id||Math.random().toString(36).slice(2)))});
const tx=async(p,fn)=>{for(let i=0;i<60;i++){const r=await dbGet(p),o=fn(r?J(r.d):null);if(!o.set)return o.out;if(await dbCas(p,r?r.v:0,J(o.set)))return o.out;await new Promise(q=>setTimeout(q,Math.random()*30))}throw new Error('tx')};
(window.__townwillCloudResolve||(()=>{}))({doc,collection:col,tx})})()`;
let clash=0;const err=[],T=(n,c,x='')=>console.log(c?'PASS':'FAIL',n,x),nap=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{const br=await chromium.launch({args:['--no-sandbox','--use-gl=swiftshader']});
const dev=async(id,name)=>{const c=await br.newContext({viewport:{width:+(process.argv[2]=='desk'?1280:390),height:844}});await c.exposeFunction('dbGet',p=>M.get(p)||null);await c.exposeFunction('dbSet',(p,d)=>{M.set(p,{v:(M.get(p)?.v||0)+1,d})});await c.exposeFunction('dbUpd',(p,d)=>{const o=M.get(p);if(!o)throw new Error('not-found');M.set(p,{v:o.v+1,d:{...o.d,...d}})});await c.exposeFunction('dbDel',p=>{M.delete(p)});await c.exposeFunction('dbList',c=>[...M].filter(([p])=>p.startsWith(c+'/')&&!p.slice(c.length+1).includes('/')));await c.exposeFunction('dbCas',(p,v,d)=>{if((M.get(p)?.v||0)!=v){clash++;return false}M.set(p,{v:v+1,d});return true});
 await c.route('**/*',r=>r.request().url().startsWith('http://localhost:9793')?r.continue():r.abort());const p=await c.newPage();p.setDefaultTimeout(9000);p.on('pageerror',e=>err.push(name+': '+e.message));await go(p,id,name);return p};
const go=async(p,id,name)=>{await p.goto('http://localhost:9793/shed/');await nap(1500);if((await p.content()).includes('firebaseConfig'))throw 'real cloud!';await p.evaluate(()=>{try{localStorage.getItem('shed_notesSeen')||localStorage.setItem('shed_notesSeen','999')}catch{}});await p.evaluate(([i,n])=>choose({id:i,name:n,color:'#c33'}),[id,name]);await nap(2500)};
const W=await dev('will','Will'),C=await dev('colton','Colton');const both=[['Will',W],['Colton',C]];const txt=(p,s)=>p.evaluate(s=>document.querySelector(s)?.innerText||'',s),clear=p=>p.addStyleTag({content:'#modal,.celebrate,#toasts{display:none!important}'});
for(const [n,p] of both)await clear(p);
const shot=(p,n)=>p.screenshot({path:'/tmp/t/gc-'+(process.argv[2]||'phone')+'-'+n+'.png'});
const set=(p,f)=>p.evaluate(f),g=(p,e)=>p.evaluate(e=>{const g=TG._.G();return eval(e)},e);
await C.evaluate(()=>{const g=TG._.G();g.wel=1;g.mg10=1;g.gcg1=1;g.ny27=1;g.mute=true;g.boxes=[];g.base={7:1};g.items=[{i:9001,c:'b12-5',n:1,l:'s'}];g.id=9100;TG.open('room')}).catch(()=>{});
await C.evaluate(()=>TG.open('cards'));await C.click('[data-t=sk]').catch(()=>{});await nap(300);
await W.evaluate(()=>{const g=TG._.G();g.wel=1;g.mg10=1;g.gcg1=1;g.ny27=1;g.mute=true;g.boxes=[];g.base={5:3,1:1};g.tk=0;g.du={d:'2999-01-01',n:0};g.items=[{i:9001,c:'b11-1',l:'s'},{i:9002,c:'b11-1',l:'s'},{i:9004,c:'b13-4',n:3,l:'s'},{i:9005,c:'b13-4',n:5,l:'s'},{i:9006,c:'b12-5',n:2,l:'s'},{i:9007,c:'b12-5',n:4,l:'a',g:10,sn:4},{i:9008,c:'s1-2',n:7,l:'s'},{i:9009,c:'s1-2',n:8,l:'h'},{i:9010,c:'b14-6',n:1,l:'s'}];g.id=9100;TG.open('store')});await nap(500);
T('no cash yet, cannot buy',await W.locator('#gcb').isDisabled()&&/\$0 Gallery cash/.test(await txt(W,'.tgi')));
const shed=await W.evaluate(()=>S.cash);
await W.click('#gcd');await nap(500);T('See my doubles opens them',/extra cards/.test(await txt(W,'#tgv h3')),await txt(W,'#tgv h3'));await shot(W,'dup');
const tot=+(await txt(W,'#sd')).replace(/\D/g,'');await W.click('#sd');await nap(200);await shot(W,'sure');await W.click('#tgm button');await nap(600);
T('doubles pay Gallery cash, not Shed cash',await g(W,'g.gc')==tot&&tot>0&&await W.evaluate(()=>S.cash)==shed&&await g(W,'g.base[5]')==1,tot);
T('numbered cards untouched',await g(W,"g.items.filter(i=>/-[2456]$/.test(i.c)).length")==7);
const open=async(tabN,c)=>{await W.evaluate(()=>TG.open('cards'));await nap(200);if(!await W.locator('[data-t='+tabN+']').count())await W.click('#tgback');await W.click('[data-t='+tabN+']');await nap(400);for(let i=0;i<20&&!await W.locator('[data-q="'+c+'"]').count();i++){await W.click('#b1');await nap(700)}await W.click('[data-q="'+c+'"]');await nap(500)};
const before=tot;
await W.evaluate(()=>TG.open('cards'));await nap(200);if(!await W.locator('[data-t=new]').count())await W.click('#tgback');
const view=async i=>{await W.evaluate(i=>{const _=TG._;_.inspect(_.G().items.find(x=>x.i==i))},i);await nap(500)};
if(!await W.evaluate(()=>!!TG._.inspect)){console.log('NOTE no inspect hook');}
else{
await view(9004);await shot(W,'view10');T('/10 offers $250',/\$250 Gallery cash/.test(await txt(W,'#xs')));await W.click('#xs');await nap(200);const q=await txt(W,'#tgm');await shot(W,'num');T('says Colton lacks it and the number goes',/Colton doesn't have this one/.test(q)&&/number 3 is gone/.test(q),q.replace(/\n/g,' '));await W.click('#tgm button');await nap(400);
T('/10 sold, other copy stays',await g(W,'g.gc')==before+250&&await g(W,"g.items.filter(i=>i.c=='b13-4').map(i=>i.n).join()")=='5');
await view(9005);T('last copy cannot be sold',!await W.locator('#xs').count());await W.click('#xc');
await view(9007);await W.click('#xs');await nap(200);const q2=await txt(W,'#tgm');T('slab /5: same price, no false Colton note',/\$500 Gallery cash/.test(q2)&&/same as a plain one/.test(q2)&&!/doesn't have/.test(q2),q2.replace(/\n/g,' '));await W.click('#tgm button');await nap(400);T('/5 pays $500',await g(W,'g.gc')==before+750);
await view(9009);T('keeper cannot be sold',!await W.locator('#xs').count());await W.click('#xc');
await view(9008);T('/50 offers $100',/\$100 Gallery/.test(await txt(W,'#xs')));await W.click('#xc');
await view(9010);T('1/1 cannot be sold',!await W.locator('#xs').count());await W.click('#xc');}
await W.evaluate(()=>{TG._.G().gc=1200;TG.open('store')});await nap(400);await shot(W,'store');const t0=await g(W,'g.tk');await W.click('#gcb');await nap(400);T('ticket bought, keeps',await g(W,'g.tk')==t0+1&&await g(W,'g.gc')==700);
await W.click('#tgtk');await nap(300);await shot(W,'pop');await W.click('#tgm button:has-text("Buy a ticket")');await nap(400);T('bought from the ticket pop-up, pop-up stays up to date',await g(W,'g.tk')==t0+2&&await g(W,'g.gc')==200&&/\$200 Gallery cash/.test(await txt(W,'#tgm'))&&!await W.locator('#tgm button:has-text("Buy a ticket")').count());await W.click('#tgm button');await nap(200);
T('shop button off again',await W.locator('#gcb').isDisabled());T('Shed cash never moved',await W.evaluate(()=>S.cash)==shed);
const wide=await W.evaluate(()=>{const e=document.querySelector('.tgs');return e.scrollWidth-e.clientWidth});T('fits the screen',wide<=0,wide);
await nap(1500);await W.evaluate(()=>save('now'));await nap(2500);await go(W,'will','Will');T('saved after a reload',await g(W,'g.gc')==200&&await g(W,'g.tk')==t0+2);
console.log('errors',err);await br.close();srv.close()})().catch(e=>{console.error(e,err);process.exit(1)});
