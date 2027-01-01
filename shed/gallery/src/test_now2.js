// NBA Today on two devices: numbers are never handed out twice, the made count, a trade. Pretend database only. node test_now2.js
const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),R='/home/claude/gleefulhabit/';
const srv=http.createServer((q,r)=>{let u=q.url.split('?')[0],f=u=='/shed/'?R+'shed/index.html':R+u;let b;try{b=fs.readFileSync(f)}catch{r.writeHead(404);return r.end()}if(u=='/shed/')b=b.toString().replace(/<script type="module">\s*\/\* TOWNWILL-CLOUD-BEGIN[\s\S]*?<\/script>/,()=>'<script>'+fake+'</script>');r.end(b)}).listen(9798);
const M=new Map();// path -> {v,d}
const fake=`(()=>{const J=x=>JSON.parse(JSON.stringify(x)),wd=(p,r)=>({id:p.split('/').pop(),exists:!!r,data:()=>r&&J(r.d)}),
poll=(get,next)=>{let last='';const f=async()=>{const x=await get();if(x.k!=last){last=x.k;next(x.s)}};f();const t=setInterval(f,250);return()=>clearInterval(t)};
const doc=p=>({id:p.split('/').pop(),path:p,get:async()=>wd(p,await dbGet(p)),set:d=>dbSet(p,J(d)),update:d=>dbUpd(p,J(d)),delete:()=>dbDel(p),onSnapshot:n=>poll(async()=>{const r=await dbGet(p);return{k:JSON.stringify(r)||'none',s:wd(p,r)}},n),collection:s=>col(p+'/'+s)});
const qy=(c,w)=>{const get=async()=>{const l=(await dbList(c)).filter(([p,r])=>w.every(([f,o,v])=>r.d[f]===v));return{k:JSON.stringify(l),s:{docs:l.map(([p,r])=>wd(p,r)),size:l.length,empty:!l.length,docChanges:()=>l.map(([p,r])=>({type:'added',doc:wd(p,r)}))}}};return{where:(f,o,v)=>qy(c,[...w,[f,o,v]]),orderBy(){return this},limit(){return this},get:async()=>(await get()).s,onSnapshot:n=>poll(get,n)}};
const col=c=>Object.assign(qy(c,[]),{path:c,doc:id=>doc(c+'/'+(id||Math.random().toString(36).slice(2)))});
const tx=async(p,fn)=>{for(let i=0;i<60;i++){const r=await dbGet(p),o=fn(r?J(r.d):null);if(!o.set)return o.out;if(await dbCas(p,r?r.v:0,J(o.set)))return o.out;await new Promise(q=>setTimeout(q,Math.random()*30))}throw new Error('tx')};
(window.__townwillCloudResolve||(()=>{}))({doc,collection:col,tx})})()`;
let NOWT='2026-12-31T18:00:00Z',clash=0,bad=0;const err=[],T=(n,c,x='')=>(c||bad++,console.log(c?'PASS':'FAIL',n,x)),nap=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{const br=await chromium.launch({args:['--no-sandbox','--use-gl=swiftshader']});
const dev=async(id,name)=>{const c=await br.newContext({timezoneId:'America/Los_Angeles',viewport:{width:390,height:844}});await c.exposeFunction('dbGet',p=>M.get(p)||null);await c.exposeFunction('dbSet',(p,d)=>{M.set(p,{v:(M.get(p)?.v||0)+1,d})});await c.exposeFunction('dbUpd',(p,d)=>{const o=M.get(p);if(!o)throw new Error('not-found');M.set(p,{v:o.v+1,d:{...o.d,...d}})});await c.exposeFunction('dbDel',p=>{M.delete(p)});await c.exposeFunction('dbList',c=>[...M].filter(([p])=>p.startsWith(c+'/')&&!p.slice(c.length+1).includes('/')));await c.exposeFunction('dbCas',(p,v,d)=>{if((M.get(p)?.v||0)!=v){clash++;return false}M.set(p,{v:v+1,d});return true});
 await c.route('**/*',r=>r.request().url().startsWith('http://localhost:9798')?r.continue():r.abort());await c.addInitScript(()=>{const q=Math.random;Math.random=()=>window._f??q()});const p=await c.newPage();p.setDefaultTimeout(9000);p.on('pageerror',e=>err.push(name+': '+e.message));await go(p,id,name);return p};
const go=async(p,id,name)=>{await p.clock.setFixedTime(new Date(NOWT));await p.goto('http://localhost:9798/shed/');await nap(1500);if((await p.content()).includes('firebaseConfig'))throw 'real cloud!';await p.evaluate(()=>{try{localStorage.getItem('shed_notesSeen')||localStorage.setItem('shed_notesSeen','102')}catch{}});await p.evaluate(([i,n])=>choose({id:i,name:n,color:'#c33'}),[id,name]);await nap(2500)};
const W=await dev('will','Will'),C=await dev('colton','Colton'),X=await dev('max','Max');const both=[['Will',W],['Colton',C]];const txt=(p,s)=>p.evaluate(s=>document.querySelector(s)?.innerText||'',s),clear=p=>p.addStyleTag({content:'#modal,.celebrate,#toasts{display:none!important}'});
for(const [n,p] of both)await clear(p);
const shot=(p,n)=>p.screenshot({path:'/tmp/t/nw-'+n+'.png'});

for(const [n,p] of both)await p.evaluate(()=>{S.gal={tk:60,boxes:[],cur:null,base:{},items:[],done:{},st:{b:0,p:0,c:0},id:1,esc:{},trd:[],wel:1,mg10:1,wall:[],mb:'2026-12-31'};TG.open('store')});await nap(600);
// both buy red (roll .03) at the same moment, over and over: 5 reds exist, the rest come out plain

const one=async p=>{await p.waitForSelector('#nwb:not([disabled])');await p.evaluate(()=>window._f=.03);await p.click('#nwb');await p.waitForSelector('#tgm [data-v]');await p.evaluate(()=>window._f=null);await p.click('#tgm [data-v]');await nap(250);await p.click('#xc');await nap(200)};
for(let i=0;i<5;i++)await Promise.all(both.map(([,p])=>one(p)));
const it=p=>p.evaluate(()=>S.gal.items.map(o=>o.c+':'+(o.n||0)));const a=await it(W),b=await it(C),nb=[...a,...b].filter(x=>!x.startsWith('n1-0'));
T('5 each',a.length==5&&b.length==5);T('5 different reds, then plain',nb.length==5&&new Set(nb).size==5&&nb.every(x=>x.startsWith('n1-5')),nb.join(' ')+' clashes '+clash);
const cl=JSON.parse(M.get('gallery/claims').d.j);T('count of made',cl['now1:will']==5&&cl['now1:colton']==5);
await nap(3500);for(const [,p] of both)await p.evaluate(()=>document.querySelector('#tgnav [data-v=trade]').click());await nap(500);
await W.click('[data-p]');await W.waitForSelector('#sq');await W.fill('#sq','nba today');await nap(200);T('found by search',(await txt(W,'#sqn')).includes('found'),await txt(W,'#sqn'));
await W.evaluate(()=>[...document.querySelectorAll('.tgg button')].find(b=>!b.hidden&&!b.disabled).click());await W.click('#dn');await nap(300);await W.evaluate(()=>[...document.querySelectorAll('.tgg button')].find(b=>!b.disabled).click());await W.click('#dn');await C.waitForSelector('[data-y]');await C.click('[data-y]');await nap(2500);
const c=await it(W),d=await it(C);T('traded',c.length==5&&d.length==5&&[...c,...d].sort().join()==[...a,...b].sort().join());
for(const [,p] of both){await p.clock.setFixedTime(new Date('2027-01-03T18:00:00Z'));await p.evaluate(()=>document.querySelector('#tgnav [data-v=store]').click())}await nap(1200);
T('both see 10 made',(await txt(W,'.nwp')).includes('Only 10 made')&&(await txt(C,'.nwp')).includes('Only 10 made'),await txt(W,'.nwp'));
T('no errors',!err.length,err.join(' | '));console.log(bad?bad+' FAILED':'ALL OK');await br.close();srv.close()})().catch(e=>{console.log('CRASH',e);process.exit(1)});
