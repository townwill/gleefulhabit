/* What's for dinner, GitHub copy. app.js is the same file as in the Claude artifact and only knows window.claude;
   this file provides that here: saving (this device, or Will's Firebase so every phone shares one plan), Claude suggestions
   with the family's own API key, uploaded pictures, and save/bring in a copy. */
(()=>{
if(window.claude?.use)return;
const COL=['family','plan','reviews','deals','shop','recipes','pics','foods','plates','weeks','have','left'],BLOB='blobs';
const ls={get:k=>{try{return localStorage.getItem(k)||''}catch{return''}},set:(k,v)=>{try{v?localStorage.setItem(k,v):localStorage.removeItem(k)}catch{}}};
const APP='dinner',ALLOWED='townwill@gmail.com',KEY='gh_ai_key',MODE='dinner-mode';
const G='https://www.gstatic.com/firebasejs/13.2.0/';
const CONFIG={apiKey:'AIzaSyCQHJfUE5mPvy6KgTb128wuomkkSgad4mM',authDomain:'townwill-4cf01.firebaseapp.com',projectId:'townwill-4cf01',storageBucket:'townwill-4cf01.firebasestorage.app',messagingSenderId:'549139097198',appId:'1:549139097198:web:5d5a7e09a376a85c3da87f'};

/* ---- this device: IndexedDB, one row per document ---- */
const idb=new Promise((ok,no)=>{const r=indexedDB.open('whats-for-dinner',1);r.onupgradeneeded=()=>r.result.createObjectStore('docs');r.onsuccess=()=>ok(r.result);r.onerror=()=>no(r.error)});
const run=async(mode,f)=>{const d=await idb;return new Promise((ok,no)=>{const t=d.transaction('docs',mode),q=f(t.objectStore('docs'));t.oncomplete=()=>ok(q?.result);t.onerror=t.onabort=()=>no(t.error)})};
const range=c=>IDBKeyRange.bound(c+'/',c+'/\uffff');
const local=(()=>{const L={};
 const all=async c=>{const [k,v]=await Promise.all([run('readonly',s=>s.getAllKeys(range(c))),run('readonly',s=>s.getAll(range(c)))]);return k.map((x,i)=>[x.slice(c.length+1),v[i]])};
 const tell=async c=>{const r=await all(c);(L[c]||[]).forEach(f=>f(r))};
 return{all,watch:(c,f,bad)=>{(L[c]||=[]).push(f);all(c).then(f,bad)},get:p=>run('readonly',s=>s.get(p)),set:async(p,v)=>{await run('readwrite',s=>s.put(v,p));tell(p.split('/')[0])},del:async p=>{await run('readwrite',s=>s.delete(p));tell(p.split('/')[0])}}})();

/* ---- shared: Firestore under apps/dinner/ , signed in with the family Google account ---- */
let A,auth,F,fs;
const load=async()=>{const[a,b,c]=await Promise.all(['app','auth','firestore'].map(x=>import(G+'firebase-'+x+'.js')));A=b;F=c;const app=a.initializeApp(CONFIG);auth=A.getAuth(app);
 try{fs=F.initializeFirestore(app,{ignoreUndefinedProperties:true,localCache:F.persistentLocalCache({tabManager:F.persistentMultipleTabManager()})})}catch{fs=F.initializeFirestore(app,{ignoreUndefinedProperties:true})}
 try{await A.getRedirectResult(auth)}catch{}};
const path=p=>'apps/'+APP+'/'+p,rows=q=>q.docs.map(d=>[d.id,d.data()]);
// a write shows at once and is sent when there is signal, so a grocery tick in a dead spot must not wait for the server
const sent=w=>Promise.race([w,new Promise(r=>setTimeout(r,1500))]);
const cloud={all:async c=>rows(await F.getDocs(F.collection(fs,path(c)))),
 watch:(c,f,bad)=>F.onSnapshot(F.collection(fs,path(c)),q=>f(rows(q)),bad),
 get:async p=>{const r=F.doc(fs,path(p));try{const s=await F.getDocFromCache(r);if(s.exists())return s.data()}catch{}const s=await F.getDoc(r);return s.exists()?s.data():undefined},
 set:(p,v)=>{const w=F.setDoc(F.doc(fs,path(p)),v);w.catch(()=>{});return sent(w)},del:p=>{const w=F.deleteDoc(F.doc(fs,path(p)));w.catch(()=>{});return sent(w)}};

/* ---- the question on a new device ---- */
let gate;
const ask=(msg,btns,err)=>{if(!gate){gate=document.createElement('div');gate.id='gate';document.body.append(gate)}
 gate.innerHTML='<div><h2>What’s for dinner</h2><p></p></div>';const box=gate.firstChild;box.querySelector('p').textContent=msg;
 btns.forEach(([t,f],i)=>{const b=document.createElement('button');b.textContent=t;if(!i)b.className='go';b.onclick=f;box.append(b)});if(err){const e=document.createElement('p');e.className='mute';e.textContent=err;box.append(e)}};
const shut=()=>{gate?.remove();gate=null};
let store,user=null,why='';
const pickStore=()=>new Promise(done=>{
 const here=w=>{why=w||'';shut();done(local)},mine=()=>{ls.set(MODE,'local');here()};
 if(ls.get(MODE)==='local')return here();
 const slow=setTimeout(()=>ask('Can’t reach the shared plan right now.',[['Try again',()=>location.reload()],['Use this device for now',()=>here('Not connected to the shared plan. Changes stay on this device.')]]),12000);
 (async()=>{try{await load();
  const provider=new A.GoogleAuthProvider();provider.setCustomParameters({login_hint:ALLOWED,prompt:'select_account'});
  const text='Sign in with the family Google account so every phone and computer shares one plan.';
  const go=async()=>{let c='';try{await A.signInWithPopup(auth,provider);return}catch(e){c=e?.code||String(e);if(/popup-blocked|not-supported|web-storage/.test(c))try{await A.signInWithRedirect(auth,provider);return}catch(e2){c=e2?.code||String(e2)}}
   if(!/popup-closed|cancelled-popup/.test(c))ask(text,[['Sign in with Google',go],['Just use this device',mine]],'Sign-in didn’t work ('+c+'). Try again.')};
  A.onAuthStateChanged(auth,async u=>{clearTimeout(slow);if(store)return;
   if(!u)return ask(text,[['Sign in with Google',go],['Just use this device',mine]]);
   if((u.email||'').toLowerCase()!==ALLOWED)return ask('This is '+u.email+'. The shared plan belongs to the family account.',[['Use a different account',()=>A.signOut(auth)],['Just use this device',mine]]);
   try{const have=new Set();
    // first sign-in on a device that was used by itself: add what the shared plan doesn't have
    if(ls.get('dinner-move')){for(const c of COL)for(const[id]of await cloud.all(c))have.add(c+'/'+id);for(const c of[BLOB,...COL])for(const[id,v]of await local.all(c))if(!have.has(c+'/'+id))await cloud.set(c+'/'+id,v);ls.set('dinner-move','')}
    else await cloud.all('family');
    user=u;ls.set(MODE,'shared');shut();done(cloud)}
   catch(e){if(e?.code==='permission-denied')here('Signed in, but the shared storage isn’t open for this app yet. Changes stay on this device.');else here('Not connected to the shared plan. Changes stay on this device.')}})
 }catch{clearTimeout(slow);ask('Can’t reach the shared plan right now.',[['Try again',()=>location.reload()],['Use this device for now',()=>here('Not connected to the shared plan. Changes stay on this device.')]])}})()});
const ready=pickStore().then(s=>{store=s;if(why)bar(why);return s});
const bar=t=>setTimeout(()=>{const m=document.createElement('div');m.className='hostnote';m.innerHTML='<div class="wrap"></div>';m.firstChild.textContent=t;document.querySelector('header').after(m)});

/* ---- own pictures: kept as small documents, and always in memory before the app is told about them ---- */
const PIC={},want=async ids=>Promise.all(ids.filter(i=>/^[\w-]{16,80}$/.test(i||'')&&!PIC[i]).map(i=>Promise.race([store.get(BLOB+'/'+i).then(v=>{if(/^data:image\/(webp|png|jpeg);base64,/.test(v?.d||''))PIC[i]=v.d}).catch(()=>{}),new Promise(r=>setTimeout(r,8000))])));
window.dinnerPic=id=>PIC[id]||'food/empty.webp';
const shrink=async blob=>{const img=await createImageBitmap(blob);let w=Math.min(900,img.width);for(let i=0;i<12;i++){const c=document.createElement('canvas');c.width=w;c.height=Math.round(img.height*w/img.width);c.getContext('2d').drawImage(img,0,0,c.width,c.height);const d=c.toDataURL('image/webp',.86);if(d.length<700000)return d;w=Math.round(w*.8)}throw Error('too big')};
const assets={upload:async blob=>{const d=await shrink(blob),id='p'+Array.from(crypto.getRandomValues(new Uint8Array(12)),x=>x.toString(16).padStart(2,'0')).join('');await store.set(BLOB+'/'+id,{d});PIC[id]=d;return{id}}};

/* ---- the database the app expects ---- */
const db={doc:p=>({set:v=>store.set(p,JSON.parse(JSON.stringify(v))),delete:()=>store.del(p)}),
 collection:c=>({onSnapshot:(f,bad)=>{let q=Promise.resolve();store.watch(c,r=>{q=q.then(async()=>{if(c==='pics'||c==='foods')await want(r.map(x=>x[1]?.img));f({docs:r.map(([id,v])=>({id,data:()=>v}))})}).catch(e=>console.error(e))},e=>bad?.(e))}})};

/* ---- Claude, with the API key saved on this device (the same one the other apps here use) ---- */
const MODELS=['claude-sonnet-5-6','claude-sonnet-5-5','claude-haiku-4-5-20251001'];
const fail=(code,m)=>Object.assign(Error(m||code),{code});
const pull=t=>{t=t.replace(/```(?:json)?/g,'');for(let i=t.lastIndexOf('}');i>0;i=t.lastIndexOf('}',i-1))for(let j=t.indexOf('{');j>=0&&j<i;j=t.indexOf('{',j+1))try{return JSON.parse(t.slice(j,i+1))}catch{if(j>400)break}throw fail('bad_reply')};
const sample={json:async(prompt,o={})=>{const key=ls.get(KEY).trim();if(!key)throw fail('nokey');
 for(const model of MODELS){let messages=[{role:'user',content:prompt+'\n\nReply with only the JSON object, nothing before or after it.'}],text='';
  for(let turn=0;turn<5;turn++){let r;try{r=await fetch('https://api.anthropic.com/v1/messages',{method:'POST',headers:{'content-type':'application/json','x-api-key':key,'anthropic-version':'2023-06-01','anthropic-dangerous-direct-browser-access':'true'},body:JSON.stringify({model,max_tokens:8000,messages,...(o.webSearch?{tools:[{type:'web_search_20250305',name:'web_search',max_uses:5}]}:{})})})}catch{throw fail('network')}
   if(r.status===429||r.status===529)throw fail('rate_limited');if(r.status===404)break;if(!r.ok)throw fail(r.status===401?'badkey':'http',await r.text().catch(()=>''));
   const d=await r.json();text+=(d.content||[]).filter(b=>b.type==='text').map(b=>b.text).join('');
   if(d.stop_reason==='pause_turn'){messages=[...messages,{role:'assistant',content:d.content}];continue}
   return pull(text)}}
 throw fail('http')}};

const save=async({filename,data})=>{const a=document.createElement('a');a.href=URL.createObjectURL(data);a.download=filename;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),60000)};
const never=new Promise(()=>{});
window.claude={use:n=>n==='db'?ready.then(()=>db):n==='assets'?ready.then(()=>assets):n==='downloads'?Promise.resolve({save}):n==='sample'&&ls.get(KEY)?Promise.resolve(sample):never};

/* ---- extra part of the Family sheet: where it saves, the Claude key, copies ---- */
const goodDoc=v=>v&&typeof v==='object'&&!Array.isArray(v);
const bringIn=async f=>{const o=JSON.parse(await f.text());if(o?.app!=='whats-for-dinner'||!goodDoc(o.data))throw Error('not ours');let n=0;for(const c of[BLOB,...COL])for(const[id,v]of Object.entries(goodDoc(o.data[c])?o.data[c]:{}))if(/^[\w.-]{1,120}$/.test(id)&&goodDoc(v)){await store.set(c+'/'+id,v);n++}return n};
const extra=()=>{const dl=document.getElementById('dl');if(!dl||!document.getElementById('famOk')||dl.querySelector('.host'))return;
 const s=document.createElement('div'),k=ls.get(KEY);s.className='host';
 s.innerHTML=`<div class="psec"><h3>Saving</h3><p>${user?'Shared. Every device signed in to the family Google account sees this plan.':'On this device only.'}</p><div class="row"><button data-h="acct">${user?'Sign out':'Share across devices'}</button></div></div>
<div class="psec"><details><summary>Claude suggestions: ${k?'on':'off'}</summary><p class="mute">Recipe ideas and store sale searches use your own Anthropic API key and are billed to it. The key stays on this device. It is the same key GleefulHabit uses.</p><label class="f">API key<input type="password" id="hKey" autocomplete="off" placeholder="${k?'Saved. Paste a new one to replace it':'sk-ant-…'}"></label><div class="row"><button data-h="key">Save key</button>${k?'<button data-h="nokey">Remove key</button>':''}</div></details></div>
<div class="psec"><h3>Copies</h3><p class="mute">A copy holds the plan, recipes, reviews and pictures. Bringing one in adds to what is here and replaces days that are in both.</p><div class="row"><button data-h="copy">Save a copy</button></div><label class="upb"><input type="file" id="hFile" accept=".json,application/json"><span>Bring in a copy</span></label><p id="hMsg" class="mute" role="status"></p></div>
<p class="mute">Version ${window.DINNER_VERSION||''}</p>`;
 dl.append(s);const M=t=>s.querySelector('#hMsg').textContent=t;
 s.onclick=async e=>{const h=e.target.dataset?.h;if(!h)return;
  if(h==='acct'){if(user){if(!confirm('Sign out? This device will stop showing the shared plan until you sign in again.'))return;await A.signOut(auth);ls.set(MODE,'')}else{ls.set('dinner-move','1');ls.set(MODE,'')}location.reload()}
  if(h==='key'){const v=s.querySelector('#hKey').value.trim();if(v){ls.set(KEY,v);location.reload()}}
  if(h==='nokey'&&confirm('Remove the key from this device? GleefulHabit and your other apps here use it too.')){ls.set(KEY,'');location.reload()}
  if(h==='copy'){M('Getting it ready…');try{const data={};for(const c of[BLOB,...COL])data[c]=Object.fromEntries(await store.all(c));await save({filename:'whats-for-dinner-'+new Date().toLocaleDateString('en-CA')+'.json',data:new Blob([JSON.stringify({app:'whats-for-dinner',data})],{type:'application/json'})});M('')}catch{M('That didn’t work. Try again in a moment.')}}};
 s.querySelector('#hFile').onchange=async e=>{const f=e.target.files[0];if(!f)return;M('Bringing it in…');try{const n=await bringIn(f);if(!n){M('That copy is empty.');return}
   // close the sheet: its name boxes still show the old family, and Save would write them back
   document.getElementById('dlg').close();const t=document.getElementById('toast');document.body.append(t);t.innerHTML='<span>Done. Everything is in.</span>';t.hidden=false;setTimeout(()=>t.hidden=true,5000)}catch{M('That file isn’t a What’s for dinner copy.')}e.target.value=''}};
document.addEventListener('click',e=>{if(e.target.closest?.('#famBtn'))setTimeout(extra)});
})();
