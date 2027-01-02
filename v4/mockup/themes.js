// Renders the 4.0 mockup in four colour themes (mockup only, not the app).
const fs = require('fs');
const T = {
  'Daylight': { note: 'Clean and bright', bg:'#F2F2F7', card:'#FFFFFF', ink:'#0B0B0F', mut:'#6B6F7A', line:'#E6E6EC', badge:'#F0F0F5', tabbg:'rgba(255,255,255,.82)', tabic:'#C9CCD4',
    wo:'#FF6A3D', pr:'#22A45D', wd:'#8B5CF6', sl:'#3B6FF0', nextbg:'#0B0B0F', nextfg:'#FFFFFF', nextpill:'#FFFFFF', nextpillfg:'#0B0B0F', trackmix:.16, outer:'#D9DBE1', shadow:'0 1px 2px rgba(0,0,0,.05)' },
  'Midnight': { note: 'Dark, glowing rings', bg:'#0A0C11', card:'#151922', ink:'#F4F6FA', mut:'#8A91A1', line:'#222836', badge:'#222836', tabbg:'rgba(16,19,27,.85)', tabic:'#3A4254',
    wo:'#FF7A4D', pr:'#39D98A', wd:'#A78BFA', sl:'#5B8CFF', nextbg:'#F4F6FA', nextfg:'#0A0C11', nextpill:'#0A0C11', nextpillfg:'#F4F6FA', trackmix:.22, outer:'#05060a', shadow:'none' },
  'Lodge Modern': { note: 'Warm cream and earth tones (a nod to 3.0)', bg:'#F3EDE1', card:'#FFFBF2', ink:'#2B2118', mut:'#81715F', line:'#E6DCC8', badge:'#F0E7D4', tabbg:'rgba(255,251,242,.85)', tabic:'#CDBFA5',
    wo:'#C8552F', pr:'#5E8B3A', wd:'#8A4F7D', sl:'#3D6B8C', nextbg:'#2F4A34', nextfg:'#FBF3DD', nextpill:'#F1C96B', nextpillfg:'#2B2118', trackmix:.18, outer:'#D8CFBD', shadow:'0 1px 2px rgba(60,40,10,.08)' },
  'Ocean': { note: 'Cool teal and blue', bg:'#E9F3F6', card:'#FFFFFF', ink:'#0A2533', mut:'#5B7786', line:'#D5E6EC', badge:'#E4F0F4', tabbg:'rgba(255,255,255,.85)', tabic:'#B5CBD4',
    wo:'#FF7B54', pr:'#12A594', wd:'#6C63E6', sl:'#1E88E5', nextbg:'#0A3A52', nextfg:'#FFFFFF', nextpill:'#7FE3D4', nextpillfg:'#0A2533', trackmix:.16, outer:'#CFE1E8', shadow:'0 1px 2px rgba(10,60,80,.07)' },
};
const mix = (hex, bgHex, t) => { const p = h => [1,3,5].map(i => parseInt(h.substr(i,2),16)); const a=p(hex), b=p(bgHex); return '#'+a.map((v,i)=>Math.round(b[i]*(1-t)+v*t).toString(16).padStart(2,'0')).join(''); };
function ring(c, track, pct, inner) { const off = Math.round(239*(1-pct)); return `<svg width="92" height="92" viewBox="0 0 92 92"><circle cx="46" cy="46" r="38" fill="none" stroke="${track}" stroke-width="11"/>${pct?`<circle cx="46" cy="46" r="38" fill="none" stroke="${c}" stroke-width="11" stroke-linecap="round" stroke-dasharray="239" stroke-dashoffset="${off}" transform="rotate(-90 46 46)"/>`:''}${inner}</svg>`; }
const chk = c => `<path d="M33 47l9 9 17-19" fill="none" stroke="${c}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>`;
function today(n, t) {
  const tr = c => mix(c, t.card, t.trackmix);
  return `<div class="phone" style="background:${t.bg};color:${t.ink}"><div class="sb"></div><div class="pad">
  <div class="sub" style="color:${t.mut}">Saturday</div><h1>January 2</h1>
  <div class="sync" style="background:${t.card};box-shadow:${t.shadow}"><span class="dot" style="background:${t.pr}"></span>Synced 8:12 pm · <span style="color:${t.sl}">Sync now</span></div>
  <div class="grid">
   <div class="tile" style="background:${t.card};box-shadow:${t.shadow}"><div class="top"><span style="color:${t.wo}">Workout</span><span class="badge" style="background:${t.badge};color:${t.mut}">⌚ Health</span></div><div class="ring">${ring(t.wo,tr(t.wo),1,chk(t.wo))}</div><div><div class="big">21 <span class="unit" style="color:${t.mut}">min ride</span></div><div class="unit" style="color:${t.mut}">Avg 118 bpm · Zone 2</div></div></div>
   <div class="tile" style="background:${t.card};box-shadow:${t.shadow}"><div class="top"><span style="color:${t.pr}">Protein</span><span class="badge" style="background:${t.badge};color:${t.mut}">Lose It</span></div><div class="ring">${ring(t.pr,tr(t.pr),.74,`<text x="46" y="52" text-anchor="middle" font-size="18" font-weight="800" fill="${t.ink}">74%</text>`)}</div><div><div class="big">111 <span class="unit" style="color:${t.mut}">of 150 g</span></div><div class="unit" style="color:${t.mut}">Fiber 19 g · Sat 11 g</div></div></div>
   <div class="tile" style="background:${t.card};box-shadow:${t.shadow}"><div class="top"><span style="color:${t.wd}">Wind down</span><span class="badge" style="background:${t.badge};color:${t.mut}">✋ You</span></div><div class="ring">${ring(t.wd,tr(t.wd),0,chk(t.tabic))}</div><div><div class="big" style="font-size:22px">Tap to finish</div><div class="unit" style="color:${t.mut}">Lights low by 9:30</div></div></div>
   <div class="tile" style="background:${t.card};box-shadow:${t.shadow}"><div class="top"><span style="color:${t.sl}">Sleep</span><span class="badge" style="background:${t.badge};color:${t.mut}">⌚ Health</span></div><div class="ring">${ring(t.sl,tr(t.sl),1,chk(t.sl))}</div><div><div class="big">7h 30m</div><div class="unit" style="color:${t.mut}">Goal 6h · 3 nights up</div></div></div>
  </div>
  <div class="strip" style="background:${t.card};box-shadow:${t.shadow}"><h3 style="color:${t.mut}">This week · plan week 1</h3><div class="days" style="color:${t.mut}">
   ${['M','T','W','T','F','S','S'].map((d,i)=>{const y=i===0||i===4, today=i===5; const st = y?`background:${t.wo}`:today?`background:${t.card};outline:2px solid ${t.ink};outline-offset:2px`:`background:${t.line}`; return `<div class="d" style="color:${t.mut}"><i style="${st}"></i>${d}</div>`;}).join('')}</div></div>
  <div class="next" style="background:${t.nextbg};color:${t.nextfg}"><div><b>Monday · Weights</b><span>Goblet squat, deadlift, bench…</span></div><div class="pill" style="background:${t.nextpill};color:${t.nextpillfg}">Plan</div></div>
  </div><div class="tab" style="background:${t.tabbg};border-top:1px solid ${t.line};color:${t.mut}">${['Today','Trends','Plan','Rewards'].map((x,i)=>`<div style="${i===0?`color:${t.ink}`:''}"><i style="background:${i===0?t.ink:t.tabic}"></i>${x}</div>`).join('')}</div></div>`;
}
const css = `*{box-sizing:border-box;margin:0}body{font-family:-apple-system,BlinkMacSystemFont,"SF Pro Text","Inter","Helvetica Neue",Arial,sans-serif;background:#c9ccd2;padding:24px 16px}
.wrap{display:flex;gap:18px;justify-content:center}.col{display:flex;flex-direction:column;align-items:center;gap:10px}.col h2{font-size:22px;font-weight:800;color:#111}.col p{font-size:14px;color:#444;margin-top:-6px}
.phone{width:390px;height:844px;border-radius:44px;overflow:hidden;position:relative;box-shadow:0 20px 60px rgba(0,0,0,.25)}
.sb{height:54px}.pad{padding:0 20px}h1{font-size:34px;font-weight:800;letter-spacing:-.02em}.sub{font-size:15px;margin-top:2px}
.sync{display:inline-flex;align-items:center;gap:8px;margin-top:12px;border-radius:999px;padding:9px 14px;font-size:14px;font-weight:600}.dot{width:8px;height:8px;border-radius:50%}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:18px}.tile{border-radius:24px;padding:16px;height:186px;display:flex;flex-direction:column;justify-content:space-between}
.tile .top{display:flex;justify-content:space-between;align-items:center;font-size:14px;font-weight:700}.badge{font-size:11px;font-weight:700;border-radius:999px;padding:3px 8px}
.ring{display:flex;justify-content:center}.big{font-size:26px;font-weight:800;letter-spacing:-.02em}.unit{font-size:13px;font-weight:600}
.strip{border-radius:24px;margin-top:12px;padding:14px 16px}.strip h3{font-size:13px;font-weight:700;letter-spacing:.04em;text-transform:uppercase}
.days{display:flex;justify-content:space-between;margin-top:10px}.d{display:flex;flex-direction:column;align-items:center;gap:6px;font-size:12px;font-weight:600}.d i{width:28px;height:28px;border-radius:50%;display:block}
.next{margin-top:12px;border-radius:24px;padding:16px;display:flex;justify-content:space-between;align-items:center}.next b{font-size:17px}.next span{font-size:13px;opacity:.7;display:block;margin-top:2px}.pill{border-radius:999px;padding:10px 16px;font-weight:700;font-size:14px}
.tab{position:absolute;left:0;right:0;bottom:0;height:86px;backdrop-filter:blur(20px);display:flex;justify-content:space-around;padding-top:10px;font-size:11px;font-weight:600}.tab div{display:flex;flex-direction:column;align-items:center;gap:4px}.tab i{width:24px;height:24px;border-radius:8px;display:block}
svg text{font-family:inherit}`;
const cols = Object.entries(T).map(([n,t],i)=>`<div class="col"><h2>${i+1}. ${n}</h2><p>${t.note}</p>${today(n,t)}</div>`).join('');
fs.writeFileSync(__dirname + '/themes.html', `<!doctype html><html><head><meta charset="utf-8"><style>${css}</style></head><body><div class="wrap">${cols}</div></body></html>`);
