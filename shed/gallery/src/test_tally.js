// Trade totals in the Gallery and in the Shed. Pretend database only. node test_tally.js
const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),R='/home/claude/gleefulhabit/';
const srv=http.createServer((q,r)=>{let u=q.url.split('?')[0],f=u=='/shed/'?R+'shed/index.html':R+u;let b;try{b=fs.readFileSync(f)}catch{r.writeHead(404);return r.end()}if(u=='/shed/')b=b.toString().replace(/<script type="module">\s*\/\* TOWNWILL-CLOUD-BEGIN[\s\S]*?<\/script>/,()=>'<script>'+fake+'</script>');r.end(b)}).listen(9796);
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
 await c.route('**/*',r=>r.request().url().startsWith('http://localhost:9796')?r.continue():r.abort());const p=await c.newPage();p.setDefaultTimeout(9000);p.on('pageerror',e=>err.push(name+': '+e.message));await go(p,id,name);return p};
const go=async(p,id,name)=>{await p.goto('http://localhost:9796/shed/');await nap(1500);if((await p.content()).includes('firebaseConfig'))throw 'real cloud!';await p.evaluate(()=>{try{localStorage.getItem('shed_notesSeen')||localStorage.setItem('shed_notesSeen','102')}catch{}});await p.evaluate(([i,n])=>choose({id:i,name:n,color:'#c33'}),[id,name]);await nap(2500)};
const W=await dev('will','Will'),C=await dev('colton','Colton'),X=await dev('max','Max');const both=[['Will',W],['Colton',C]];const txt=(p,s)=>p.evaluate(s=>document.querySelector(s)?.innerText||'',s),clear=p=>p.addStyleTag({content:'#modal,.celebrate,#toasts{display:none!important}'});
for(const [n,p] of both)await clear(p);
const shot=(p,n)=>p.screenshot({path:'/tmp/t/nd-'+n+'.png'});

const base=`const g=TG._.G();g.wel=1;g.mg10=1;g.gcg1=1;g.rdx=1;g.mute=true;g.boxes=[];g.cur=null;g.wall=[];g.mb='2099-01-01';`;
await W.evaluate(b=>{eval(b+`g.base={5:3};g.items=[{i:9001,c:'b11-1',l:'s'},{i:9002,c:'b20-0',l:'a',g:10,sn:3}];g.id=9100;`);TG.open('trade')},base);
await C.evaluate(b=>{eval(b+`g.base={7:2};g.items=[{i:9001,c:'b50-5',n:3,l:'s'}];g.id=9100;`);TG.open('trade')},base);await nap(3500);
await C.evaluate(()=>{const b=document.querySelector('#tgm:not([hidden]) [data-v]');b&&b.click()});await C.evaluate(()=>TG.open('trade'));await nap(400);
const $n=s=>+s.replace(/[^0-9]/g,''),tl=(p,s='.tly')=>p.evaluate(s=>{const e=document.querySelector(s);return e?{g:e.querySelectorAll('b')[0].textContent,r:e.querySelectorAll('b')[1].textContent,d:e.querySelector('p').textContent.trim()}:null},s);
const v=(c,g)=>W.evaluate(([c,g])=>TG._.val(c,g),[c,g]);
await W.click('[data-p]');await W.waitForSelector('#dn');let t=await tl(W);T('starts at zero, no verdict',t.g=='$0'&&t.r=='$0'&&t.d=='',JSON.stringify(t));
const pick=(p,re)=>p.evaluate(r=>{const b=[...document.querySelectorAll('#tgv [data-i]')].find(b=>new RegExp(r).test(b.innerText));b.click()},re);
const names=await W.evaluate(()=>[...document.querySelectorAll('#tgv [data-i]')].map(b=>b.innerText.replace(/\s+/g,' ')));console.log(names.join(' | '));
for(let i=0;i<3;i++)await W.evaluate(i=>{const b=[...document.querySelectorAll('#tgv [data-i]')].filter(b=>!b.classList.contains('on'));b[0].click()},i);
await nap(200);t=await tl(W);const vals=[await v('b5-0'),await v('b11-1'),await v('b20-0',10)];const G1=vals.reduce((a,b)=>a+b);T('give side adds up, slab at its graded value',$n(t.g)==G1,t.g+' '+vals);await shot(W,'ty1');
await W.click('#dn');await nap(300);t=await tl(W);T('kept on the next step',$n(t.g)==G1&&t.d=='');
await W.evaluate(()=>document.querySelectorAll('#tgv [data-i]')[0].click());await nap(200);t=await tl(W);const g2=$n(t.r);T('difference, live',t.d==`You ${g2>G1?'get':'give'} $${Math.abs(g2-G1).toLocaleString('en-US')} more`,JSON.stringify(t));await shot(W,'ty2');T('fits the phone',await W.evaluate(()=>{const e=document.querySelector('.tlb2').getBoundingClientRect();return e.left>=0&&e.right<=innerWidth&&e.bottom<=innerHeight&&document.documentElement.scrollWidth<=innerWidth}));
const mine=t;await W.click('#dn');await nap(1500);t=await tl(W);T('on the offer I sent',JSON.stringify(t)==JSON.stringify(mine),JSON.stringify(t));await shot(W,'ty3');
await C.waitForSelector('[data-y]');t=await tl(C);T('Colton sees it from his side',t.g==mine.r&&t.r==mine.g&&t.d==(mine.d.includes('get')?mine.d.replace('get','give'):mine.d.replace('give','get')),JSON.stringify(t));await shot(C,'ty4');
await C.click('[data-y]');await nap(1500);T('trade still goes through',await W.evaluate(()=>TG._.G().items.length)+await C.evaluate(()=>TG._.G().items.length)>=3);
// the Shed's own trades
await W.evaluate(()=>{document.querySelector('#tgback').click()});await W.addStyleTag({content:'#modal:not([hidden]){display:grid!important}'});
const sh=await W.evaluate(()=>{modalQ=[];closeModal(true);const ids=P.filter(p=>p.sport==='nba'&&!p.hide&&p.tier>=3).slice(0,6);const mk=(p,par)=>key({pid:p.id,year:p.y1,par});const a=ids.slice(0,3).map(p=>mk(p,2)),b=ids.slice(3).map(p=>mk(p,3));openBuilder({title:'t',mine:itemsFrom(a),theirs:itemsFrom(b),fair:true,sendLabel:'x',onSend:async()=>false});const df=()=>document.querySelector('#tbDf').textContent,z=df();document.querySelector('#tbM [data-k]').click();document.querySelector('#tbT [data-k]').click();const g=keysVal([document.querySelector('#tbM .on').dataset.k]),r=keysVal([document.querySelector('#tbT .on').dataset.k]);return{z,d:df(),want:tradeDiff(g,r),row:offerRowHTML({ico:'',who:'x',give:a,get:b,btns:''}).includes(tradeDiff(keysVal(a),keysVal(b)))}});
T('Shed builder shows the difference',sh.z===''&&sh.d===sh.want&&/more|Even/.test(sh.d),JSON.stringify(sh));T('Shed mailbox row too',sh.row);await nap(300);await shot(W,'ty5');
T('mystery trades keep their secret',await W.evaluate(()=>{const k=Object.keys(S.stacks)[0]||key({pid:0,year:P[0].y1,par:0});openBuilder({title:'t',mine:itemsFrom([k]),theirs:itemsFrom([k]),mystery:true,sendLabel:'x'});return !document.querySelector('#tbDf')}));
T('no errors',!err.length,err.join('|'));console.log(bad?bad+' FAILED':'ALL OK');await br.close();srv.close()})().catch(e=>{console.log('FAIL',e.stack||e,err.join('|'));process.exit(1)});
