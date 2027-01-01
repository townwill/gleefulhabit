const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),R='/home/claude/gleefulhabit/';
const srv=http.createServer((q,r)=>{let u=q.url.split('?')[0],f=u=='/shed/'?'/tmp/t/live.html':R+u;let b;try{b=fs.readFileSync(f)}catch{r.writeHead(404);return r.end()}if(u=='/shed/')b=b.toString().replace(/<script type="module">\s*\/\* TOWNWILL-CLOUD-BEGIN[\s\S]*?<\/script>/,()=>'<script>'+fake+'</script>');r.end(b)}).listen(9797);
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
const dev=async(id,name)=>{const c=await br.newContext({viewport:process.argv[2]=='desk'?{width:1500,height:900}:{width:390,height:844}});await c.exposeFunction('dbGet',p=>M.get(p)||null);await c.exposeFunction('dbSet',(p,d)=>{M.set(p,{v:(M.get(p)?.v||0)+1,d})});await c.exposeFunction('dbUpd',(p,d)=>{const o=M.get(p);if(!o)throw new Error('not-found');M.set(p,{v:o.v+1,d:{...o.d,...d}})});await c.exposeFunction('dbDel',p=>{M.delete(p)});await c.exposeFunction('dbList',c=>[...M].filter(([p])=>p.startsWith(c+'/')&&!p.slice(c.length+1).includes('/')));await c.exposeFunction('dbCas',(p,v,d)=>{if((M.get(p)?.v||0)!=v){clash++;return false}M.set(p,{v:v+1,d});return true});
 await c.route('**/*',r=>r.request().url().startsWith('http://localhost:9797')?r.continue():r.abort());const p=await c.newPage();p.setDefaultTimeout(9000);p.on('pageerror',e=>err.push(name+': '+e.message));await go(p,id,name);return p};
const go=async(p,id,name)=>{await p.goto('http://localhost:9797/shed/');await nap(1500);if((await p.content()).includes('firebaseConfig'))throw 'real cloud!';await p.evaluate(()=>{try{localStorage.getItem('shed_notesSeen')||localStorage.setItem('shed_notesSeen','102')}catch{}});await p.evaluate(([i,n])=>choose({id:i,name:n,color:'#c33'}),[id,name]);await nap(2500)};
const W=await dev('will','Will'),C=await dev('colton','Colton'),X=await dev('max','Max');const both=[['Will',W],['Colton',C]];const txt=(p,s)=>p.evaluate(s=>document.querySelector(s)?.innerText||'',s),clear=p=>p.addStyleTag({content:'#modal,.celebrate,#toasts{display:none!important}'});
for(const [n,p] of both)await clear(p);
const shot=(p,n)=>p.screenshot({path:'/tmp/t/sl-'+n+'.png'});

const k=process.argv[2]||'phone';
// New Year 2027 gift: nothing before 6am Jan 1, then once each; Will gets what he misses, Colton too plus the signed 1/1
await X.close();const at=(p,t)=>p.clock.setFixedTime(new Date(t)),items=p=>p.evaluate(()=>TG._.G().items.map(i=>i.c+(i.n?':'+i.n:'')+i.l)),opn=async p=>{await p.evaluate(()=>TG.open('store'));await nap(200);await p.evaluate(()=>TG.open('room'));await nap(1500)};
M.set('gallery/claims',{v:1,d:{j:JSON.stringify({'n1-6:1':'will','n1-3:5':'will','n1-5:1':'will','n1-5:2':'will','n1-5:3':'colton','now1:will':4})}});
const set=(p,it)=>p.evaluate(it=>{const g=TG._.G();Object.assign(g,{wel:1,mg10:1,mute:true,boxes:[],base:{},cur:null,items:it,esc:{},id:50,mb:'2026-12-31',wall:[]})},it);
for(const [n,p] of both)await at(p,'2027-01-01T05:58:00');
await set(W,[{i:1,c:'n1-6',n:1,l:'h'},{i:2,c:'n1-3',n:5,l:'h'},{i:3,c:'n1-5',n:1,l:'g',r:9e15}]);await set(C,[{i:1,c:'n1-0',l:'s'}]);
for(const [n,p] of both){await opn(p);T(n+': nothing at 5:58am',(await items(p)).length==(n=='Will'?3:1)&&!/New Year/.test(await txt(p,'#tgm')));const b=await p.evaluate(()=>TG.entry());T(n+': button says nothing yet',!/New Year/.test(b))}
await C.evaluate(()=>{const g=TG._.G();g.cur={id:1,t:'b',o:1,p:[['b1-0','b2-0','b3-0','b4-1'],['b5-0','b6-0','b7-0','b8-1']]};TG.open('table')});await nap(700);
for(const [n,p] of both)await at(p,'2027-01-01T06:05:00');
T('button says surprise',/New Year surprise/.test(await C.evaluate(()=>TG.entry())));
await Promise.all([opn(W),opn(C)]);await nap(800);for(const [n,p] of both)await shot(p,'ny-'+n+k);
const a=await items(W),b=await items(C);console.log(a.join(' '),'|',b.join(' '));const ks=l=>l.map(x=>x.slice(0,4)).sort().join();
T('Will has one of each',ks(a)=='n1-0,n1-2,n1-3,n1-4,n1-5,n1-6');T('Colton has one of each plus the auto',ks(b)=='n1-0,n1-2,n1-3,n1-4,n1-5,n1-7');
const nm=[...a,...b].filter(x=>x.includes(':')).map(x=>x.slice(0,-1));T('no number twice',new Set(nm).size==nm.length);T('letter first, before the free Blaster',/Happy New Year/.test(await txt(W,'#tgm'))&&/Happy New Year/.test(await txt(C,'#tgm')));
for(const [n,p] of both){await p.click('#tgm [data-v="0"]');await p.waitForSelector('#fq');await nap(1500);if(n=='Colton'){await shot(p,'ny-file'+k);T('signed card not given away while filing',await p.evaluate(()=>!document.querySelector('#tgv img[src*="n1-7"]')&&!document.querySelector('#tgv').innerText.includes('Superfractor Autograph')))}await p.waitForSelector('#tgm [data-v]:visible',{timeout:20000})}
T('Will: then the free Blaster',/Good morning/.test(await txt(W,'#tgm')));await shot(C,'ny-more'+k);T('Colton: one more thing',/One more thing/.test(await txt(C,'#tgm')));
await C.click('#tgm [data-v="0"]');await nap(900);await shot(C,'ny-auto'+k);const x=await txt(C,'#tgx');T('signed card up close',/Superfractor Autograph 1\/1/.test(x)&&/Keeper/.test(x),x.replace(/\n/g,' | ').slice(0,200));T('art loads',await C.evaluate(()=>[...document.querySelectorAll('#tgx img')].every(i=>i.complete&&i.naturalWidth>0)));
await C.click('#xc');await nap(900);T('Colton: then the free Blaster',/Good morning/.test(await txt(C,'#tgm')));await C.locator('#tgm [data-v]').last().click();await W.click('#tgm [data-v="1"]');await nap(500);
await opn(C);await opn(W);T('only once',(await items(C)).length==6&&(await items(W)).length==6&&!/New Year/.test(await txt(C,'#tgm')));
await C.evaluate(()=>{delete TG._.G().ny27;TG._.G().items=[{i:1,c:'n1-0',l:'s'}]});for(const m of ['#tgm [data-v="1"]'])if(await C.locator(m).isVisible().catch(()=>0))await C.click(m);await opn(C);T('an older save gets the same cards, not more',(await items(C)).sort().join()==b.sort().join(),(await items(C)).join(' '));
await W.evaluate(()=>{document.querySelector('#tgm').hidden=true;TG.open('cards')});await nap(400);await W.locator('[data-t=now]').first().click();await nap(900);await shot(W,'ny-wbook'+k);T('Will\'s binder has no spot for it',await W.evaluate(()=>!document.querySelector('#tg').innerText.includes('Superfractor Autograph')));
const cl=JSON.parse(M.get('gallery/claims').d.j);T('claims',cl['n1-7:1']=='colton'&&cl['n1-6:1']=='will'&&cl['now1:colton']==5&&cl['now1:will']==7,JSON.stringify(cl));
T('no errors',!err.length,err.join());await br.close();srv.close()})().catch(e=>{console.log('FAIL',e.message);process.exit(1)})