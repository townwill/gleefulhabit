/* node dinner/tests/test_host.js  (needs playwright). Never touches the real Firebase or Anthropic: both are stand-ins. */
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const root=path.join(__dirname,'..'),T={js:'text/javascript',html:'text/html',webp:'image/webp',png:'image/png',jpg:'image/jpeg'};
const srv=http.createServer((q,r)=>{let f=q.url.split('?')[0].slice(1)||'index.html';try{const b=fs.readFileSync(path.join(root,f));r.setHeader('content-type',T[f.split('.').pop()]||'text/plain');r.end(b)}catch{r.statusCode=404;r.end()}});
let bad=0;const ok=(n,v)=>{console.log(v?'ok  ':'FAIL',n);if(!v)bad++};
(async()=>{await new Promise(r=>srv.listen(0,r));const url='http://127.0.0.1:'+srv.address().port+'/',b=await chromium.launch();
const remote={},subs=[];let rules=true,email='townwill@gmail.com';const push=()=>subs.forEach(p=>p.evaluate(d=>window.__fb?.(d),remote).catch(()=>{}));
const FB={app:'export const initializeApp=()=>({})',
auth:`let cb;const u=()=>localStorage.getItem('fakeuser');export const getAuth=()=>({});export const getRedirectResult=async()=>{};export class GoogleAuthProvider{setCustomParameters(){}};export const onAuthStateChanged=(a,f)=>{cb=f;setTimeout(()=>f(u()?{email:u()}:null))};export const signInWithPopup=async()=>{localStorage.setItem('fakeuser',await window.fbEmail());cb({email:u()})};export const signInWithRedirect=signInWithPopup;export const signOut=async()=>{localStorage.removeItem('fakeuser');cb(null)};`,
firestore:`const w=[];const docs=(d,c)=>({docs:Object.entries(d).filter(([k])=>k.startsWith(c+'/')).map(([k,v])=>({id:k.slice(c.length+1),data:()=>v}))});const no=()=>Object.assign(Error('no'),{code:'permission-denied'});
export const initializeFirestore=()=>({}),persistentLocalCache=()=>({}),persistentMultipleTabManager=()=>({}),doc=(f,p)=>p,collection=(f,p)=>p;
export const getDocs=async c=>{const d=await window.fbAll();if(!d)throw no();return docs(d,c)};export const getDocFromCache=async()=>{throw 0};export const getDoc=async p=>{const d=await window.fbAll();return{exists:()=>p in d,data:()=>d[p]}};
export const setDoc=(p,v)=>window.fbSet(p,v),deleteDoc=p=>window.fbSet(p,null);export const onSnapshot=(c,f)=>{w.push([c,f]);window.fbAll().then(d=>f(docs(d,c)))};window.__fb=d=>w.forEach(([c,f])=>f(docs(d,c)));`};
const errs=[],calls=[];
const mk=async(w=390,h=844)=>{const c=await b.newContext({viewport:{width:w,height:h},acceptDownloads:true}),p=await c.newPage();p.setDefaultTimeout(8000);p.on('pageerror',e=>errs.push(e.message));p.on('response',r=>r.status()===404&&errs.push('404 '+r.url()));
 await p.exposeFunction('fbAll',()=>rules?remote:null);await p.exposeFunction('fbEmail',()=>email);await p.exposeFunction('fbSet',(k,v)=>{if(v)remote[k]=v;else delete remote[k];push()});
 await c.route('https://www.gstatic.com/firebasejs/**',r=>r.fulfill({contentType:'text/javascript',body:FB[r.request().url().match(/firebase-(\w+)\.js/)[1]]}));await c.route('https://fonts.*/**',r=>r.fulfill({contentType:'text/css',body:''}));
 await c.route('https://api.anthropic.com/**',r=>{const q=r.request().postDataJSON();calls.push(q);r.fulfill({json:q.model==='claude-sonnet-5-6'&&calls.length===1?{stop_reason:'pause_turn',content:[{type:'text',text:'Looking. '}]}:{stop_reason:'end_turn',content:[{type:'text',text:'Here: ```json\n{"ideas":[{"n":"Test {dish}","why":"x"}]}\n```'}]}})});
 subs.push(p);await p.goto(url);return p};
const put=(p,k,v)=>p.evaluate(async([k,v])=>(await claude.use('db')).doc(k).set(v),[k,v]),read=(p,c)=>p.evaluate(c=>new Promise(async r=>(await claude.use('db')).collection(c).onSnapshot(q=>r(Object.fromEntries(q.docs.map(d=>[d.id,d.data()]))))),c);
const copy={app:'whats-for-dinner',data:{plan:{'2026-12-31':{t:'Tacos'}},family:{main:{members:[{id:'a',name:'Pat'},{id:'k',name:'Sam',kid:true,likes:['taco']}]}}}};
// by itself
let p=await mk();await p.click('text=Just use this device');await p.waitForSelector('#gate',{state:'detached'});
await p.click('#famBtn');await p.setInputFiles('#hFile',{name:'x.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(copy))});await p.waitForSelector('text=Done. Everything is in.');
await p.reload();await p.click('#famBtn');ok('a copy comes in and stays after reload',await p.inputValue('#fm-a')==='Pat'&&(await read(p,'plan'))['2026-12-31'].t==='Tacos');
await p.setInputFiles('#hFile',{name:'x.json',mimeType:'application/json',buffer:Buffer.from('{"a":1}')});ok('a wrong file is refused',await p.waitForSelector('text=isn’t a What’s for dinner copy'));
const [dl]=await Promise.all([p.waitForEvent('download'),p.click('text=Save a copy')]);ok('a copy goes out whole',JSON.parse(fs.readFileSync(await dl.path())).data.plan['2026-12-31'].t==='Tacos');
await p.screenshot({path:'/tmp/fam.png'});
// pictures
const id=await p.evaluate(async()=>{const c=document.createElement('canvas');c.width=c.height=900;const x=c.getContext('2d'),d=x.createImageData(900,900);for(let i=0;i<d.data.length;i++)d.data[i]=Math.random()*255;x.putImageData(d,0,0);const bl=await new Promise(r=>c.toBlob(r,'image/png'));const a=await(await claude.use('assets')).upload(bl);await(await claude.use('db')).doc('foods/f1').set({n:'Test food',img:a.id});return a.id});
await p.reload();await read(p,'foods');ok('an uploaded picture is there after reload and fits one document',await p.evaluate(i=>{const u=dinnerPic(i);return u.startsWith('data:image/')&&u.length<700001},id));
// move to shared, second device follows
remote['apps/dinner/plan/2026-12-31']={t:'Soup'};await p.click('#famBtn');await p.click('text=Share across devices');await p.click('text=Sign in with Google');await p.waitForSelector('#gate',{state:'detached'});
ok('sharing adds this device’s data but keeps what was already shared',remote['apps/dinner/family/main']&&remote['apps/dinner/blobs/'+id]&&remote['apps/dinner/plan/2026-12-31'].t==='Soup');
const m=await mk(1280,800);await m.click('text=Sign in with Google');await m.waitForSelector('#gate',{state:'detached'});await put(p,'have/x',{n:'Rice'});await m.waitForTimeout(400);
ok('the second device sees the plan and the picture',(await read(m,'have')).x?.n==='Rice'&&(await read(m,'foods')).f1&&await m.evaluate(i=>dinnerPic(i).startsWith('data:'),id));
await m.click('#famBtn');ok('the second device has the family',await m.inputValue('#fm-a')==='Pat');await m.screenshot({path:'/tmp/mac.png'});
// wrong account, closed rules
email='x@example.com';const w=await mk();await w.click('text=Sign in with Google');ok('another account is turned away',await w.waitForSelector('text=The shared plan belongs to the family account'));
email='townwill@gmail.com';rules=false;const n=await mk();await n.click('text=Sign in with Google');await n.waitForSelector('text=shared storage isn’t open');await put(n,'plan/2027-01-01',{t:'Pizza'});await n.waitForTimeout(200);ok('no permission: says so and still saves here',(await read(n,'plan'))['2027-01-01'].t==='Pizza');rules=true;
// Claude
ok('no key: no Claude buttons',!(await p.evaluate(()=>Promise.race([claude.use('sample').then(()=>1),new Promise(r=>setTimeout(()=>r(0),300))]))));
await p.evaluate(()=>localStorage.setItem('gh_ai_key','test'));await p.reload();const o=await p.evaluate(async()=>(await claude.use('sample')).json('hi',{webSearch:true}));
ok('Claude answers are read, with search and a paused turn',o.ideas[0].n==='Test {dish}'&&calls.length===2&&calls[0].tools[0].name==='web_search'&&calls[1].messages.length===2);
await p.waitForTimeout(500);await p.screenshot({path:'/tmp/home.png'});
ok('no errors or missing files',!errs.length);if(errs.length)console.log(errs);
await b.close();srv.close();process.exit(bad?1:0)})().catch(e=>{console.error(e);process.exit(1)});
