#!/usr/bin/env python3
"""One-off: builds v4/index.html from v3/index.html (step 1 of 4.0). After this, v4/index.html is edited by hand."""
import re, sys, pathlib
root = pathlib.Path(__file__).resolve().parents[2]
src = (root / 'v3/index.html').read_text()
css_new = (root / 'v4/tools/newlook.css').read_text()
lines = src.split('\n')

def rep(s, old, new, count=1):
    assert s.count(old) >= 1, 'missing: ' + old[:80]
    if count == 1: assert s.count(old) == 1, 'ambiguous (%d): %s' % (s.count(old), old[:80])
    return s.replace(old, new)

# --- CSS: keep base (lines 15-237), drop the lodge block (239-478), add the new look
css_base = '\n'.join(lines[14:237])            # '<style>' .. before the lodge :root
head = '\n'.join(lines[:14])
tail = '\n'.join(lines[478:])                   # from '</style>'
assert lines[478].strip() == '</style>', lines[478]
out = head + '\n' + css_base + '\n' + css_new + tail

# --- head tweaks
out = re.sub(r'<link rel="preconnect"[^\n]*\n<link href="https://fonts[^\n]*\n', '', out)
out = rep(out, '<meta name="theme-color" content="#2b1a0e">', '<meta name="theme-color" content="#F3EDE1">')
out = rep(out, '<title>GleefulHabit 3.0</title>', '<title>GleefulHabit 4.0</title>')
out = out.replace('GleefulHabit 3.0', 'GleefulHabit 4.0')
out = rep(out, "to 3.0? Days from today on are skipped.", "to 4.0? Days from today on are skipped.")
out = rep(out, "(weight, protein, workouts, wins) to 3.0?", "(weight, protein, workouts, wins) to 4.0?")
out = rep(out, '<h2>Welcome to 3.0</h2>', '<h2>Welcome to 4.0</h2>')
out = rep(out, "gh3_lastExport", "gh4_lastExport")

# --- constants / storage
out = rep(out, "const SCHEMA = 3;\nconst STORE_KEY = 'gh3';\nconst V2_KEY = 'gh2';",
               "const SCHEMA = 4;\nconst STORE_KEY = 'gh4';\nconst V3_KEY = 'gh3';\nconst V2_KEY = 'gh2';")
out = re.sub(r"const APP_VERSION = '[^']+';", "const APP_VERSION = '2027-01-02.2000';", out)
out = rep(out, "   GleefulHabit 4.0 — the lodge. Single file, localStorage only (key: gh3).",
               "   GleefulHabit 4.0 — glance and tick. Single file, localStorage only (key: gh4; copies gh3 once).")

# --- blankState + migrate
out = rep(out, "    sleep: {},       // wake-up date -> minutes slept the night before\n",
               "    sleep: {},       // wake-up date -> minutes slept the night before\n"
               "    sleepSrc: {},    // wake-up date -> 'health' when the night came from an Apple Health import (anything typed by hand is not listed)\n"
               "    sync: { lastAt:0, lastCount:0 },   // the last Import from Health: when (ms) and how many items\n")
out = rep(out, "ui: { lastVersion:null, v1Offer:'none', theme:'auto', from2:null, fiberAdded:true, planRestart0104:true },",
               "ui: { lastVersion:null, v1Offer:'none', theme:'auto', from2:null, from3:null, fiberAdded:true, planRestart0104:true },")
out = rep(out, "s.ui = Object.assign({ lastVersion:null, v1Offer:'none', theme:'auto', from2:null }, raw.ui || {});",
               "s.ui = Object.assign({ lastVersion:null, v1Offer:'none', theme:'auto', from2:null, from3:null }, raw.ui || {});")
out = rep(out, "  s.sleep = cleanSleep(raw.sleep); s.training",
               "  s.sleep = cleanSleep(raw.sleep); s.sleepSrc = cleanSleepSrc(raw.sleepSrc, s.sleep); s.sync = cleanSync(raw.sync); s.training")
out = rep(out, "function cleanSleep(raw) {",
"""/* Where a night came from. Only 'health' is kept, and only for nights that are still logged. */
function cleanSleepSrc(raw, sleep) {
  const o = {};
  if (raw && typeof raw === 'object') for (const k of Object.keys(raw)) if (raw[k] === 'health' && /^\\d{4}-\\d{2}-\\d{2}$/.test(k) && typeof sleep[k] === 'number') o[k] = 'health';
  return o;
}
function cleanSync(raw) {
  const a = raw && typeof raw === 'object' ? raw : {};
  return { lastAt:isFinite(+a.lastAt) && +a.lastAt > 0 ? Math.floor(+a.lastAt) : 0, lastCount:isFinite(+a.lastCount) && +a.lastCount > 0 ? Math.floor(+a.lastCount) : 0 };
}
function cleanSleep(raw) {""")

# --- loadState: copy gh3 once, then gh2
out = rep(out, "  if (raw) return migrateState(raw);\n  let old = null;",
"""  if (raw) return migrateState(raw);
  let prev = null;                                        // first open of 4.0: copy the 3.0 save once (3.0 itself is left exactly as it was)
  try { prev = JSON.parse(localStorage.getItem(V3_KEY) || 'null'); } catch (e) {}
  if (prev && typeof prev === 'object' && prev.schema === 3) { const s = migrateState(prev); s.ui.from3 = { at:Date.now(), days:Object.keys(s.days).length }; if (!s.startDate) s.startDate = todayKey(); return s; }
  let old = null;""")
out = rep(out, "  if (obj.schema === SCHEMA || obj.schema === 2) {                          // a 3.0 backup, or a 2.0 backup (same data plus the new parts, defaulted)\n    const from2 = obj.schema === 2;",
               "  if (obj.schema === SCHEMA || obj.schema === 3 || obj.schema === 2) {      // a 4.0 backup, or a 3.0 / 2.0 one (same data plus the new parts, defaulted)\n    const from2 = obj.schema === 2;")
out = rep(out, "  S.ui.lastVersion = APP_VERSION; save();", "  S.ui.lastVersion = APP_VERSION; save();") if False else out

# --- manual sleep entry clears the Health badge
out = rep(out, "  S.sleep[dk] = mins; afterLog(dk); return true;", "  S.sleep[dk] = mins; delete S.sleepSrc[dk]; afterLog(dk); return true;")
out = rep(out, "delete S.sleep[dk]; save(); refresh(); return true; }", "delete S.sleep[dk]; delete S.sleepSrc[dk]; save(); refresh(); return true; }")
# --- Health import records its source and the sync time
out = rep(out, "{ resumeIfPaused('sleep', i.dk); S.sleep[i.dk] = i.mins; ns++; }", "{ resumeIfPaused('sleep', i.dk); S.sleep[i.dk] = i.mins; S.sleepSrc[i.dk] = 'health'; ns++; }")
out = rep(out, "  HI = null; closeSheet(); afterLog(todayKey());\n  toast(`Imported", "  S.sync = { lastAt:Date.now(), lastCount:ns + nw };\n  HI = null; closeSheet(); afterLog(todayKey());\n  toast(`Imported")

# --- shell: header + Today
a = out.index("function headerHTML() {")
b = out.index("function tabbarHTML() {")
out = out[:a] + r'''function headerHTML() {
  const d = new Date(), day = d.toLocaleDateString('en-US', { weekday:'long' }), date = d.toLocaleDateString('en-US', { month:'long', day:'numeric' });
  const sub = TAB === 'today' ? day : `${day} · ${date}`, title = TAB === 'today' ? date : (TABS.find(t => t[0] === TAB) || ['', 'GleefulHabit'])[1];
  return `<header class="hd"><div class="hd-l"><div class="hd-sub">${sub}</div><h1 class="hd-title">${title}</h1></div>
    <div class="hd-r"><button class="hd-btn" aria-label="Little win" onclick="openWin()">${ICONS.star}</button><button class="hd-btn" aria-label="Menu" onclick="openStudy()">${ICONS.menu}</button></div></header>`;
}
''' + out[b:]

a = out.index("function rivetsHTML(h) {")
b = out.index("function todayModel() {")
new_today = r'''let _litNext = null;
/* Where today's number came from: a small badge on each tile. */
function srcOf(id, dk) {
  if (id === 'workout') { const w = (S.days[dk] || {}).workout; return w && w.src === 'health' ? 'health' : (w ? 'you' : 'health'); }
  if (id === 'protein') return typeof liEntry === 'function' && liEntry(dk) ? 'loseit' : ((foodsOn(dk).length) ? 'you' : 'loseit');
  if (id === 'sleep') return S.sleepSrc[dk] === 'health' ? 'health' : (typeof S.sleep[dk] === 'number' ? 'you' : 'health');
  return 'you';
}
const SRC_LBL = { health:'⌚ Health', loseit:'Lose It', you:'✋ You' };
const ICON_PAUSE = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="6" y="5" width="4" height="14" rx="1.5"/><rect x="14" y="5" width="4" height="14" rx="1.5"/></svg>';
function ringHTML(pct, inner, cls) {
  const p = Math.max(0, Math.min(1, pct || 0)), off = Math.round(239 * (1 - p));
  return `<div class="ring"><svg viewBox="0 0 92 92" aria-hidden="true"><circle class="rt" cx="46" cy="46" r="38"/>${p > 0 ? `<circle class="rp" cx="46" cy="46" r="38" stroke-dasharray="239" stroke-dashoffset="${off}" transform="rotate(-90 46 46)"/>` : ''}</svg><div class="ri ${cls || ''}">${inner}</div></div>`;
}
/* One ring per habit: how far along, and what goes in the middle. */
function ringFor(id, s, dk) {
  const d = S.days[dk] || {};
  if (s.st === 'paused') return ringHTML(0, ICON_PAUSE, 'sm');
  if (id === 'workout') {
    if (s.st === 'rest') return ringHTML(1, 'Rest', 'sm');
    if (s.st === 'done') return ringHTML(1, ICON_CHECK);
    const p = planFor(dk);
    if (S.training.cur && S.training.cur.dk === dk) return ringHTML(0.5, '…', 'sm');
    return ringHTML(0, dk < LAUNCH || p.kind === 'rest' ? '–' : (p.kind === 'strength' ? 'Weights' : 'Bike'), 'sm');
  }
  if (id === 'protein') return ringHTML(s.pct || 0, `${Math.round(s.val || 0)}<small>of ${S.settings.proteinGoal} g</small>`);
  if (id === 'wind') return ringHTML(d.windDown ? 1 : 0, d.windDown ? ICON_CHECK : '+', d.windDown ? '' : 'plus');
  if (id === 'sleep') { const m = S.sleep[dk]; return typeof m === 'number' ? ringHTML(m / sleepGoalFor(dk), fmtHM(m), 'sm') : ringHTML(0, '+', 'plus'); }
  return ringHTML(0, '');
}
function tileHTML(id) {
  const dk = todayKey(), s = habitState(id, dk), meta = HABIT_META[id], paused = s.st === 'paused', h = new Date().getHours();
  const pz = PAUSABLE.includes(id) || (id === 'protein' && paused) ? `<span class="pz" role="button" aria-label="${paused ? 'Resume' : 'Pause'} ${meta.name}" onclick="event.stopPropagation();onPauseTap('${id}')">${paused ? 'Resume' : ICON_PAUSE}</span>` : '';
  const nudge = (id === 'sleep' && !paused && typeof S.sleep[dk] !== 'number' && h < 12) || (id === 'wind' && !paused && !(S.days[dk] || {}).windDown && h >= 20);
  return `<div class="tile ${id}${paused ? ' paused' : ''}${nudge ? ' nudge' : ''}" role="button" tabindex="0" aria-label="${meta.name}" onclick="onTile('${id}')">
    <div class="t-top"><span class="t-nm">${meta.name}</span><span class="badge">${SRC_LBL[srcOf(id, dk)]}</span></div>
    <div class="t-mid">${ringFor(id, s, dk)}</div>
    <div class="t-foot"><span class="t-sub">${esc(subFor(id, s, dk))}</span>${pz}</div></div>`;
}
function syncPillHTML() {
  const a = S.sync.lastAt; let txt = 'Not synced yet', warn = true;
  if (a) {
    const d = new Date(a), same = dkOf(d) === todayKey(), t = d.toLocaleTimeString('en-US', { hour:'numeric', minute:'2-digit' });
    txt = `Synced ${same ? t : d.toLocaleDateString('en-US', { weekday:'short' }) + ' ' + t}`; warn = Date.now() - a > 864e5;
  }
  return `<button class="sync${warn ? ' warn' : ''}" aria-label="Sync from Health" onclick="openHealth()"><span class="sp"><i class="sd"></i>${txt} · <b>Sync now</b></span></button>`;
}
function weekStripToday() {
  const t = todayKey(), wk = weekDays(t), seen = _lit, cur = new Set();
  const dots = wk.map((dk, i) => {
    const st = rivetState('workout', dk), key = 'workout|' + dk;
    if (st === 'on') cur.add(key);
    const pop = st === 'on' && seen && !seen.has(key);
    return `<span class="rvw"><i class="rv ${st}${dk === t ? ' today' : ''}${pop ? ' pop' : ''}"></i>${'MTWTFSS'[i]}</span>`;
  }).join('');
  _litNext = (_litNext || new Set()); cur.forEach(k => _litNext.add(k));
  return `<div class="wkstrip"><h3>This week · plan week ${planWeek(t)}</h3><div class="wkd" aria-hidden="true">${dots}</div></div>`;
}
/* The next planned session, as a card: today if it is still to do, else the next day with a plan. */
function nextUpHTML() {
  const t = todayKey();
  for (let i = 0; i < 8; i++) {
    const dk = addDays(t, i), p = planFor(dk);
    if (p.kind === 'rest' || dk < planDay0() || (i === 0 && hasWorkout(dk)) || (i === 0 && S.training.cur && S.training.cur.dk === dk)) continue;
    const when = i === 0 ? 'Today' : i === 1 ? 'Tomorrow' : parseDk(dk).toLocaleDateString('en-US', { weekday:'long' });
    const what = p.kind === 'strength' ? 'Weights' : p.wild ? 'Wild card ride' : 'Bike';
    const det = p.kind === 'strength' ? 'Six lifts, three sets each' : p.wild ? 'Ride what feels right' : `${bikeTarget(p.week)} minutes, Zone 2`;
    return `<button class="next" onclick="setTab('workout')"><div><b>${when} · ${what}</b><span>${det}</span></div><span class="pill">Plan</span></button>`;
  }
  return '';
}
'''
out = out[:a] + new_today + out[b:]
out = rep(out, "function todayHTML() {\n  return `<section class=\"today\">${HABITS.map(tileHTML).join('')}</section>`;\n}",
               "function todayHTML() {\n  return `<section class=\"today\">${syncPillHTML()}<div class=\"tgrid\">${HABITS.map(tileHTML).join('')}</div>${weekStripToday()}${nextUpHTML()}</section>`;\n}")
# the old 'let _litNext = null;' line now duplicated? (it sat after rivetsHTML and before tileHTML in v3, inside the removed range)
assert out.count('let _litNext = null;') == 1, out.count('let _litNext = null;')
(root / 'v4/index.html').write_text(out)
print('wrote v4/index.html', len(out))
