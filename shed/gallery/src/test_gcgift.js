// Colton's one-time $15,000 Gallery cash. node test_gcgift.js phone|desk
const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),R=__dirname+'/../../../',W=process.argv[2]||'phone',port=W=='desk'?9798:9797;
const srv=http.createServer((q,r)=>{let f=R+q.url.split('?')[0];if(f.endsWith('/'))f+='index.html';let b;try{b=fs.readFileSync(f)}catch{r.writeHead(404);return r.end()}if(f.endsWith('shed/index.html'))b=b.toString().replace(/<script type="module">\s*\/\* TOWNWILL-CLOUD-BEGIN[\s\S]*?<\/script>/,'');r.end(b)}).listen(port);
let bad=0;const T=(n,c,x='')=>{if(!c)bad++;console.log(c?'PASS':'FAIL',n,x)};
(async()=>{const br=await chromium.launch({args:['--no-sandbox']}),cx=await br.newContext({timezoneId:'America/Los_Angeles',viewport:W=='desk'?{width:1500,height:900}:{width:390,height:844}});await cx.route('**/*',r=>r.request().url().startsWith('http://localhost:'+port)?r.continue():r.abort());
const p=await cx.newPage(),err=[];p.setDefaultTimeout(8000);p.on('pageerror',e=>err.push(e.message));const js=(f,a)=>p.evaluate(f,a),w=n=>p.waitForTimeout(n),at=t=>p.clock.setFixedTime(new Date(t+'-08:00')),shot=n=>p.screenshot({path:`/tmp/t/${W}-am-${n}.png`});
const txt=()=>js(()=>document.getElementById('tgm').hidden?'':document.getElementById('tgm').innerText),nb=()=>js(()=>TG._.G().boxes.length),open=async v=>{await js(v=>TG.open(v),v||'room');await w(400)};
const pick=async(id,name)=>{await js(([i,n])=>choose({id:i,name:n}),[id,name]);await w(1500);await p.addStyleTag({content:'#modal,#breakLock,#toasts,.celebrate{display:none!important}'});await js(()=>{const g=TG._.G();g.wel=1;g.mg10=1;g.rdx=1;g.ny27=1;g.mute=true;g.boxes=[];g.cur=null})},gc=()=>js(()=>TG._.G().gc||0);
const load=async()=>{await p.goto(`http://localhost:${port}/shed/`);await w(1200);if((await p.content()).includes('firebaseConfig'))throw 'cloud still there';await p.addStyleTag({content:'#modal,#breakLock,#toasts,.celebrate{display:none!important}'})};
await at('2027-01-02T12:00:00');await load();await pick('colton','Colton');await js(()=>{TG._.G().gc=70});const cash=await js(()=>S.cash);
await open();await shot('gift');T('pop-up',/\$15,000 from Dad/.test(await txt())&&/30 tickets/.test(await txt()));T('added on top of what he has',await gc()==15070);
await p.click('#tgm button >> nth=1');await w(300);T('morning Blaster still offered after',/free Blaster/i.test(await txt()));await p.click('#tgm button >> nth=1');await w(300);
await open();T('only once',await gc()==15070&&!/15,000/.test(await txt()));
await js(()=>save('now'));await w(1200);await load();await js(()=>choose({id:'colton',name:'Colton'}));await w(1500);await open('store');T('still once after a reload',await gc()==15070&&!/from Dad/.test(await txt()));
await js(()=>{document.querySelector('#gcb').click()});await w(300);T('buys a ticket',await gc()==14570);T('Shed cash untouched',await js(()=>S.cash)==cash);
await js(()=>{const g=TG._.G();delete g.gcg1;g.gc=0});await open('room');await p.click('#tgm button >> nth=0');await w(400);T('button goes to the Card Shop',await p.locator('#gcb').count()==1&&await gc()==15000);
await load();await pick('will','Will').catch(()=>{});await open();T('not for Will',await js(()=>PROFILE.id)=='will'&&await gc()==0&&!/15,000/.test(await txt()));
T('no errors',!err.length,err.join('|'));console.log(bad?bad+' BAD':'ALL OK');await br.close();srv.close()})().catch(e=>{console.log('FAIL',e.stack||e);process.exit(1)})
