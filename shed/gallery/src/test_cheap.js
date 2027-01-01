// Sell cheap cards to $200 and Regrade all 7 and under. Pretend database only. node test_cheap.js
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
let clash=0,bad=0;const err=[],T=(n,c,x='')=>(c||bad++,console.log(c?'PASS':'FAIL',n,x)),nap=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{const br=await chromium.launch({args:['--no-sandbox','--use-gl=swiftshader']});
const dev=async(id,name)=>{const c=await br.newContext({viewport:{width:390,height:844}});await c.exposeFunction('dbGet',p=>M.get(p)||null);await c.exposeFunction('dbSet',(p,d)=>{M.set(p,{v:(M.get(p)?.v||0)+1,d})});await c.exposeFunction('dbUpd',(p,d)=>{const o=M.get(p);if(!o)throw new Error('not-found');M.set(p,{v:o.v+1,d:{...o.d,...d}})});await c.exposeFunction('dbDel',p=>{M.delete(p)});await c.exposeFunction('dbList',c=>[...M].filter(([p])=>p.startsWith(c+'/')&&!p.slice(c.length+1).includes('/')));await c.exposeFunction('dbCas',(p,v,d)=>{if((M.get(p)?.v||0)!=v){clash++;return false}M.set(p,{v:v+1,d});return true});
 await c.route('**/*',r=>r.request().url().startsWith('http://localhost:9798')?r.continue():r.abort());const p=await c.newPage();p.setDefaultTimeout(9000);p.on('pageerror',e=>err.push(name+': '+e.message));await go(p,id,name);return p};
const go=async(p,id,name)=>{await p.goto('http://localhost:9798/shed/');await nap(1500);if((await p.content()).includes('firebaseConfig'))throw 'real cloud!';await p.evaluate(()=>{try{localStorage.getItem('shed_notesSeen')||localStorage.setItem('shed_notesSeen','999')}catch{}});await p.evaluate(([i,n])=>choose({id:i,name:n,color:'#c33'}),[id,name]);await nap(2500)};
const W=await dev('will','Will'),C=await dev('colton','Colton'),X=await dev('max','Max');const both=[['Will',W],['Colton',C]];const txt=(p,s)=>p.evaluate(s=>document.querySelector(s)?.innerText||'',s),clear=p=>p.addStyleTag({content:'#modal,.celebrate,#toasts{display:none!important}'});

const shot=(p,n)=>p.screenshot({path:'/tmp/t/cb-'+n+'.png'});

const js=(p,f,a)=>p.evaluate(f,a);await nap(5000);
const r=await js(W,()=>{closeModal(true);S.stacks={};S.pc={};S.shelf=[];S.showcase=[];S.keep=[];S.grading=[];S.cash=1e6;S.up=S.up||{};S.upgrades=S.upgrades||{};
 const id=n=>P.findIndex(p=>p&&p.name==n&&!p.hide),put=(c,n)=>{for(let i=0;i<n;i++)addCard(c,'test');return key(c)},o={};
 const ins=s=>SETD[s].pids;o.pal=put({pid:ins('pals')[0],year:2026,par:19},2);o.snow=put({pid:ins('snowmen')[0],year:2026,par:26},2);o.snow1=put({pid:ins('snowmen')[1],year:2026,par:26},1);put({pid:ins('snowmen')[1],year:2020,par:0},3);
 o.team=put({pid:ins('tcards')[0],year:2026,par:20},1);o.tb=put({pid:ins('thunder')[0],year:2026,par:27},2);o.auto=put({pid:id('Stephen Curry'),year:2015,par:7},1);
 // plain cards worth over $100
 const big=[];for(const p of P){if(!p||p.hide||p.tier<5)continue;for(const y of [p.start]){for(const par of [1,2]){const c={pid:P.indexOf(p),year:y,par},v=valueOf(c);if(v>=100&&v<200&&!isNumbered(c)&&!isOne(c)&&big.length<3){big.push(put(c,2))}}}if(big.length>2)break}
 o.big=big.map(k=>[k,valueOf(fromKey(k))]);const n=m=>{const q={};cheapInfo(m).plan.forEach(x=>q[x.k]=x.n);return q};const at=n(200),lo=n(100);o.at=at;
 o.vals=[o.pal,o.snow,o.team,o.tb].map(k=>valueOf(fromKey(k)));o.bigLo=big.some(k=>lo[k]);o.bigHi=big.every(k=>at[k]>=1);return o});
console.log(JSON.stringify(r));
T('over $100 only sells on the new steps',r.big.length>0&&!r.bigLo&&r.bigHi);T('Pals never',!r.at[r.pal]);T('one of each special stays',r.at[r.snow]==1&&!r.at[r.snow1]&&!r.at[r.team]&&r.at[r.tb]==1,JSON.stringify([r.at[r.snow],r.at[r.tb]]));T('autos safe',!r.at[r.auto]);
await js(W,()=>{S.cheapMax=100;sellCheap()});await nap(300);T('slider ends at $200',/\$200/.test(await txt(W,'#modal'))&&await js(W,()=>+document.querySelector('#chSl').max==CHEAP_STEPS.length-1));
await js(W,()=>{const s=document.querySelector('#chSl');s.value=s.max;s.oninput()});const c0=await js(W,()=>S.cash);await W.click('#cheapYes');await nap(300);await shot(W,'sure');T('asks first above $100',/Are you sure/.test(await txt(W,'#modal'))&&await js(W,()=>S.cash)==c0);
await js(W,()=>{const s=document.querySelector('#chSl');s.value=s.max-1;s.oninput()});T('moving the slider asks again',!/Are you sure/.test(await txt(W,'#modal')));await js(W,()=>{const s=document.querySelector('#chSl');s.value=s.max;s.oninput()});await W.click('#cheapYes');await W.click('#cheapYes');await nap(400);
T('sold, specials still here',await js(W,([c,r])=>S.cash>c&&S.stacks[r.pal]==2&&S.stacks[r.snow]==1&&S.stacks[r.snow1]==1&&S.stacks[r.team]==1&&S.stacks[r.tb]==1&&S.stacks[r.auto]==1,[c0,r]));
await js(W,()=>{closeModal(true);addCard({pid:0,year:P[0].start,par:0},'test');S.cheapMax=100;sellCheap()});await nap(200);if(await js(W,()=>!document.querySelector('#cheapYes').disabled)){await W.click('#cheapYes');await nap(300);T('$100 and under: no question',!/Are you sure/.test(await txt(W,'#modal')))}
const g=await js(W,()=>{closeModal(true);S.stacks={};S.grading=[];const real=up;window._u=real;for(const c of Object.keys(S))if(S[c]&&typeof S[c]=='object'&&'regrade' in S[c])S[c].regrade=1;if(!up('regrade')){S.up&&(S.up.regrade=1);S.upgrades&&(S.upgrades.regrade=1)}
 for(const g of [5,6,7,8])addCard({pid:0,year:P[0].start,par:0,g},'test');tab='binder';render();return{up:up('regrade'),low:lowSlabs().map(k=>fromKey(k).g).sort().join(),btn:document.querySelector('#regLow')?.parentNode.innerText}});console.log(JSON.stringify(g));
T('button covers 7s',g.low=='5,6,7'&&/Regrade all 7 and under \(3\)/.test(g.btn)&&/A 7 can go up or down/.test(g.btn));await W.locator('#regLow').scrollIntoViewIfNeeded();await shot(W,'reg');await W.click('#regLow');await nap(300);
T('three sent, the 8 stays',await js(W,()=>S.grading.length==3&&Object.keys(S.stacks).length==1&&fromKey(Object.keys(S.stacks)[0]).g==8&&S.grading.every(x=>x.g>=1&&x.g<=10)));
T('no errors',!err.length,err.join());console.log(bad?bad+' FAILED':'ALL OK');await br.close();srv.close()})().catch(e=>{console.log('CRASH',e.message);process.exit(1)})