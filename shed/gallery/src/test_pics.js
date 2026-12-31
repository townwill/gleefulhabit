// Profile pictures on two devices: emoji, photo, card, crop, sync, switch off. Pretend database only. node test_pics.js
const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),R='/home/claude/gleefulhabit/';
const srv=http.createServer((q,r)=>{let u=q.url.split('?')[0],f=u=='/shed/'?R+'shed/index.html':R+u;let b;try{b=fs.readFileSync(f)}catch{r.writeHead(404);return r.end()}if(u=='/shed/')b=b.toString().replace(/<script type="module">\s*\/\* TOWNWILL-CLOUD-BEGIN[\s\S]*?<\/script>/,()=>'<script>'+fake+'</script>');r.end(b)}).listen(9799);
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
 await c.route('**/*',r=>r.request().url().startsWith('http://localhost:9799')?r.continue():r.abort());const p=await c.newPage();p.setDefaultTimeout(9000);p.on('pageerror',e=>err.push(name+': '+e.message));await go(p,id,name);return p};
const go=async(p,id,name)=>{await p.goto('http://localhost:9799/shed/');await nap(1500);if((await p.content()).includes('firebaseConfig'))throw 'real cloud!';await p.evaluate(()=>{try{localStorage.getItem('shed_notesSeen')||localStorage.setItem('shed_notesSeen','102')}catch{}});await p.evaluate(([i,n])=>choose({id:i,name:n,color:'#c33'}),[id,name]);await nap(2500)};
const W=await dev('will','Will'),C=await dev('colton','Colton'),X=await dev('max','Max');const both=[['Will',W],['Colton',C]];const txt=(p,s)=>p.evaluate(s=>document.querySelector(s)?.innerText||'',s),clear=p=>p.addStyleTag({content:'#modal,.celebrate,#toasts{display:none!important}'});
for(const [n,p] of both)await clear(p);
const shot=(p,n)=>p.screenshot({path:'/tmp/t/nw-'+n+'.png'});


const src=(p,s)=>p.evaluate(s=>{const a=document.querySelector(s);return a?(a.querySelector('img')?.src||a.textContent):null},s);
const show=p=>p.addStyleTag({content:'#modal{display:grid!important}'}),open=p=>p.evaluate(()=>{document.querySelector('#picBtn').click()});for(const [,p] of both){await show(p);await p.evaluate(()=>{modalQ=[];closeModal(true);S.introSeen=true;['Stephen Curry','Michael Jordan'].forEach(n=>{const q=P.find(x=>x.name===n&&!x.hide);addCard({pid:q.id,year:2016>q.y2?1996:2016,par:0},'hand')});modalQ=[];closeModal(true)})}
T('starts with initials',await src(C,'#pAv')=='CO');
await open(C);await nap(200);await shot(C,'pick');await C.click('[data-em="🦖"]');await nap(300);T('emoji in the header',await src(C,'#pAv')=='🦖');T('emoji on the picture screen',await src(C,'.mbox .av')=='🦖');
// a real photo: 3000x2000, left half red, right half blue
const png=Buffer.from((await C.evaluate(()=>{const c=document.createElement('canvas');c.width=3000;c.height=2000;const x=c.getContext('2d');x.fillStyle='#d00';x.fillRect(0,0,1500,2000);x.fillStyle='#00d';x.fillRect(1500,0,1500,2000);return c.toDataURL('image/png')})).split(',')[1],'base64');
await W.evaluate(()=>picModal());await W.setInputFiles('#ppFile',{name:'me.png',mimeType:'image/png',buffer:png});await W.waitForSelector('#ppCv');await nap(200);const px=(p,s,x,y)=>p.evaluate(([s,x,y])=>{const c=document.querySelector(s);return [...c.getContext('2d').getImageData(x,y,1,1).data].slice(0,3)},[s,x,y]);
const l=await px(W,'#ppCv',60,260),r=await px(W,'#ppCv',460,260);T('photo is centered',l[0]>150&&r[2]>150,l+' / '+r);
const bx=await W.locator('#ppCv').boundingBox();await W.mouse.move(bx.x+200,bx.y+130);await W.mouse.down();await W.mouse.move(bx.x+20,bx.y+130,{steps:5});await W.mouse.up();const l2=await px(W,'#ppCv',230,260);T('drag moves it',l2[2]>150&&l2[0]<60,''+l2);
await W.evaluate(()=>{const z=document.querySelector('#ppZ');z.value=3;z.dispatchEvent(new Event('input'))});await W.click('#ppOk');await nap(500);const ph=await src(W,'#pAv');T('photo saved small',ph.startsWith('data:image/jpeg')&&ph.length<60000,ph.length);await W.evaluate(()=>closeModal());
await W.evaluate(()=>picModal());await W.setInputFiles('#ppFile',{name:'x.png',mimeType:'image/png',buffer:Buffer.from('nope')});await nap(400);T('a broken file is refused kindly',await W.evaluate(()=>document.querySelector('#toasts').innerText.includes("couldn't be opened"))&&await src(W,'#pAv')==ph);await W.evaluate(()=>closeModal());
await C.click('#ppCard');await C.waitForSelector('.ppcards button');await C.fill('#ppQ','curry');await nap(500);await shot(C,'cards');T('search my cards',await C.evaluate(()=>{const n=[...document.querySelectorAll('.ppcards button')].map(b=>b.getAttribute('aria-label'));return n.length>0&&n.every(x=>/curry/i.test(x))}));await C.locator('.ppcards button').first().click();await C.waitForSelector('#ppCv');await nap(200);await shot(C,'crop');await C.click('#ppOk');await nap(500);const cd=await src(C,'#pAv');T('card picture',cd.startsWith('data:image/jpeg'),cd.length);await shot(C,'set');await C.click('.mbox [data-close]');await nap(300);await shot(C,'head');
await nap(1500);T('online summary carries both',M.get('profiles/will').d.summary.pic==ph&&M.get('profiles/colton').d.summary.pic==cd);
await C.evaluate(()=>showPicker());await nap(1500);T("Colton sees Dad's photo",await src(C,'[data-pid=will] .av')==ph);T('and his own',await src(C,'[data-pid=colton] .av')==cd);await shot(C,'who');T('change button there',await C.locator('#ppGo').count()==1);
await C.evaluate(()=>{closeModal(true);tab='trade';renderTabs();render()});await nap(600);T('in the trade mailbox',await src(C,'.mail .av')==ph);
await C.evaluate(()=>buddyModal());await nap(300);T('in Sort together',await src(C,'[data-bud=will] .av')==ph);await C.evaluate(()=>closeModal(true));
await C.evaluate(()=>TG.open('trade'));await nap(900);T('in the Gallery trade tab',await src(C,'#tg .av')==ph);await shot(C,'gal');
// reload: still there, before and after picking
await go(C,'colton','Colton');T('kept after a reload',await src(C,'#pAv')==cd);
// bad data from the net never reaches the page
T('junk is ignored',await C.evaluate(()=>['e:<img src=x>','javascript:1','data:text/html;base64,AAAA','data:image/jpeg;base64,AA" onerror="x',5,null].every(x=>okPic(x)==='')));
await C.evaluate(()=>{TL.sw={...TL.sw,pics:'off'};featApply()});T('switch off brings back initials',await src(C,'#pAv')=='CO'&&await C.evaluate(()=>getComputedStyle(document.querySelector('#picBtn')).display=='none'));await C.evaluate(()=>{delete TL.sw.pics;featApply()});T('and on again',await src(C,'#pAv')==cd);
await C.evaluate(()=>picSet(''));T('use my initials',await src(C,'#pAv')=='CO');
T('no errors',!err.length,err.join(' | '));console.log(bad?bad+' FAILED':'ALL OK');await br.close();srv.close()})().catch(e=>{console.log('CRASH',e);process.exit(1)});
