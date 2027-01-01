const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),R='/home/claude/gleefulhabit/';
const srv=http.createServer((q,r)=>{let u=q.url.split('?')[0],f=u=='/shed/'?'/tmp/t/live.html':R+u;let b;try{b=fs.readFileSync(f)}catch{r.writeHead(404);return r.end()}if(u=='/shed/')b=b.toString().replace(/<script type="module">\s*\/\* TOWNWILL-CLOUD-BEGIN[\s\S]*?<\/script>/,()=>'<script>'+fake+'</script>');r.end(b)}).listen(9796);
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
 await c.route('**/*',r=>r.request().url().startsWith('http://localhost:9796')?r.continue():r.abort());const p=await c.newPage();p.setDefaultTimeout(9000);p.on('pageerror',e=>err.push(name+': '+e.message));await go(p,id,name);return p};
const go=async(p,id,name)=>{await p.goto('http://localhost:9796/shed/');await nap(1500);if((await p.content()).includes('firebaseConfig'))throw 'real cloud!';await p.evaluate(()=>{try{localStorage.getItem('shed_notesSeen')||localStorage.setItem('shed_notesSeen','102')}catch{}});await p.evaluate(([i,n])=>choose({id:i,name:n,color:'#c33'}),[id,name]);await nap(2500)};
const W=await dev('will','Will'),C=await dev('colton','Colton'),X=await dev('max','Max');const both=[['Will',W],['Colton',C]];const txt=(p,s)=>p.evaluate(s=>document.querySelector(s)?.innerText||'',s),clear=p=>p.addStyleTag({content:'#modal,.celebrate,#toasts{display:none!important}'});
for(const [n,p] of both)await clear(p);
const shot=(p,n)=>p.screenshot({path:'/tmp/t/sl-'+n+'.png'});

const k=process.argv[2]||'phone';
// a finished box: every new card (all kinds) files into its own binder; doubles, graded and redemption cards don't
const box=()=>W.evaluate(()=>{const g=TG._.G();Object.assign(g,{wel:1,mg10:1,mute:true,boxes:[],base:{11:2,1:1},mb:'2099-01-01',id:90,cur:null,items:[]});TG.open('room');let n=0;const it=(c,l,x={})=>({i:++n,c,l,x:1,t:n,...x});
 g.items=[{i:60,c:'b3-1',l:'s'},it('b1-0','p'),it('b2-0','p',{nw:1}),it('b40-0','p',{nw:1}),it('b3-1','s'),it('b7-1','s'),it('b9-2','s'),it('s1-0','s'),it('c2-0','h'),it('c3-3','h',{n:4}),it('b5-4','h',{n:2}),it('b11-6','h',{n:1}),it('p6-6','h',{n:1}),it('s4-0','q'),it('b8-5','h',{n:3,rd:1})];
 g.cur={id:1,t:'b',o:1,p:[['b1-0']]};TG.open('table')});
await W.evaluate(()=>{window._seen=[];const f=()=>{const e=document.getElementById('fl');if(e&&e.textContent&&_seen.at(-1)!=e.textContent)_seen.push(e.textContent);requestAnimationFrame(f)};f()});
await box();await nap(900);const t0=Date.now();await W.click('#k1');
for(const s of ['Sketches','Superfractor']){await W.waitForFunction(x=>(document.getElementById('fl')?.textContent||'').includes(x),s,{timeout:30000});await nap(250);await shot(W,'file-'+s+k)}
await W.waitForSelector('#tgm .tgg',{timeout:60000});const secs=(Date.now()-t0)/1000,seen=await W.evaluate(()=>_seen);console.log(secs+'s',seen.join(' | '));
const want=['Base set','Diamond Foil','Sketches','Comet Shot','Sparkle','Black /10','Superfractor','Autographs'];T('binders in order',seen.filter(x=>want.includes(x)).join()==want.join());
const cards=seen.filter(x=>/^\d+\. /.test(x));T('10 new cards filed',cards.length==10,cards.length);T('double stays out',!cards.some(x=>x.startsWith('1. ')&&!x.includes(',')||x.startsWith('3. ')&&/Diamond/.test(x)));T('graded and redemption stay out',!cards.some(x=>/^8\. /.test(x)||/^4\. .*Sketches/.test(x)));
const m=await txt(W,'#tgm');await shot(W,'file-done'+k);T('summary',/2 new base cards/.test(m)&&/Also new: 1 Diamond Foil, 1 Sketches, 2 Comet Shot, 1 Sparkle, 1 Black \/10, 1 Superfractor, 1 Autograph\./.test(m),m.slice(0,260));
T('all saved',await W.evaluate(()=>{const g=TG._.G();return !g.cur&&g.base[2]==1&&g.base[40]==1&&g.base[1]==2&&!g.items.some(i=>i.x)}));
await W.click('#tgm .bk.tl');await nap(400);await box();await nap(900);await W.click('#k1');await W.waitForSelector('#fq');await nap(700);const t1=Date.now();await W.click('#fq');await W.waitForSelector('#tgm .tgg');T('one skip skips every binder',Date.now()-t1<2500,Date.now()-t1);
T('header is back',await W.evaluate(()=>document.getElementById('tgtop').style.display==''));
T('no errors',!err.length,err.join());await br.close();srv.close()})().catch(e=>{console.log('FAIL',e.message);process.exit(1)})