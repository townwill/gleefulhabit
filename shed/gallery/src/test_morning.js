// The free morning Blaster: 6am to midnight, once a day, no pile-up, clock tricks, failed write. Never touches the real cloud. node test_morning.js phone|desk
const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),R=__dirname+'/../../../',W=process.argv[2]||'phone',port=W=='desk'?9796:9795;
const srv=http.createServer((q,r)=>{let f=R+q.url.split('?')[0];if(f.endsWith('/'))f+='index.html';let b;try{b=fs.readFileSync(f)}catch{r.writeHead(404);return r.end()}if(f.endsWith('shed/index.html'))b=b.toString().replace(/<script type="module">\s*\/\* TOWNWILL-CLOUD-BEGIN[\s\S]*?<\/script>/,'');r.end(b)}).listen(port);
let bad=0;const T=(n,c,x='')=>{if(!c)bad++;console.log(c?'PASS':'FAIL',n,x)};
(async()=>{const br=await chromium.launch({args:['--no-sandbox']}),cx=await br.newContext({timezoneId:'America/Los_Angeles',viewport:W=='desk'?{width:1500,height:900}:{width:390,height:844}});await cx.route('**/*',r=>r.request().url().startsWith('http://localhost:'+port)?r.continue():r.abort());
const p=await cx.newPage(),err=[];p.setDefaultTimeout(8000);p.on('pageerror',e=>err.push(e.message));const js=(f,a)=>p.evaluate(f,a),w=n=>p.waitForTimeout(n),at=t=>p.clock.setFixedTime(new Date(t+'-08:00')),shot=n=>p.screenshot({path:`/tmp/t/${W}-am-${n}.png`});
const txt=()=>js(()=>document.getElementById('tgm').hidden?'':document.getElementById('tgm').innerText),nb=()=>js(()=>TG._.G().boxes.length),open=async v=>{await js(v=>TG.open(v),v||'room');await w(400)};
await at('2026-12-27T21:50:00');await p.goto(`http://localhost:${port}/shed/`);await w(1200);if((await p.content()).includes('firebaseConfig'))throw 'cloud still there';
await js(()=>choose({id:'colton',name:'Colton'}));await w(1500);await p.addStyleTag({content:'#modal,#breakLock,#toasts,.celebrate{display:none!important}'});await js(()=>{const g=TG._.G();g.wel=1;g.mg10=1;g.gcg1=1;g.rdx=1;g.mute=true;g.tk=0;g.boxes=[];g.cur=null});
await open();T('not tonight',!await txt());
await at('2026-12-28T05:59:00');await open();T('not before 6am',!await txt());
await at('2026-12-28T06:01:00');T('badge on the Shed button',/Free Blaster/.test(await js(()=>TG.entry())));await open();await shot('pop');T('pop-up at 6am',/free Blaster Box/.test(await txt()));
const tk=await js(()=>TG._.tix());await p.locator('#tgm [data-v="1"]').click();await w(700);T('saved, no tickets used',await nb()==1&&await js(()=>TG._.G().boxes[0].t=='b'&&TG._.G().boxes[0].p.length==6)&&await js(()=>TG._.tix())==tk);
await open();T('only once',!await txt()&&await nb()==1);await open('store');T('no shop panel after',!await p.locator('#mb').count());
await at('2026-12-31T09:00:00');await open('store');T('shop panel, no pop-up',await p.locator('#mb').count()==1&&!await txt());await shot('shop');await p.click('#mb');await w(700);T('missed days do not pile up',await nb()==2&&!await p.locator('#mb').count());
await at('2027-01-01T07:00:00');await open();await p.locator('#tgm [data-v="0"]').click();await w(900);T('Open it now goes to the table',await js(()=>TG._.G().cur&&TG._.G().cur.t=='b')&&await p.locator('#tpl img').count()==6&&await nb()==2);
await at('2027-01-02T07:00:00');await open();T('box already open: save only',/Save it/.test(await txt())&&!/Open it now/.test(await txt()));await p.locator('#tgm [data-v="0"]').click();await w(700);T('saved behind it',await nb()==3);
await at('2027-01-01T08:00:00');await open();T('clock set back gives nothing',!await txt());
T('no errors',!err.length,err.join(' | '));console.log(bad?bad+' FAILED':'ALL OK');await br.close();srv.close()})().catch(e=>{console.log('FAIL',String(e).slice(0,500));process.exit(1)});
