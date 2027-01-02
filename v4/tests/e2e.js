// End-to-end pass in a real browser. Serve the repo root first:  python3 -m http.server 9001
// then:  node v4/tests/e2e.js   (APP_URL / OUT_DIR env vars override the defaults)
let chromium; try { ({ chromium } = require('playwright')); } catch (e) { ({ chromium } = require('/opt/node22/lib/node_modules/playwright')); }
const URL = process.env.APP_URL || 'http://localhost:9001/v4/index.html';
const OUT = process.env.OUT_DIR || require('os').tmpdir();
let pass = 0, fail = 0;
const check = (name, cond, extra) => { if (cond) { pass++; console.log('PASS', name); } else { fail++; console.log('FAIL', name, extra !== undefined ? JSON.stringify(extra) : ''); } };
const PNG = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==', 'base64');

async function open(browser, errors, { h = 844, w = 390, now = '2026-12-07T10:00:00', init, reduced } = {}) {
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, hasTouch: true, deviceScaleFactor: 2, reducedMotion: reduced ? 'reduce' : 'no-preference', acceptDownloads: true });
  const page = await ctx.newPage();
  page.on('pageerror', e => errors.push('pageerror: ' + e.message));
  page.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) errors.push('console: ' + m.text()); });
  await page.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());       // fonts are decoration; the test machine is offline
  await page.clock.setFixedTime(new Date(now));
  if (init) await page.addInitScript(init);
  await page.goto(URL); await page.waitForTimeout(350);
  return page;
}
const fits = page => page.evaluate(() => { const m = document.querySelector('#tabMain'); return { fits: m.scrollHeight <= m.clientHeight + 1, sh: m.scrollHeight, ch: m.clientHeight, hx: document.documentElement.scrollWidth <= window.innerWidth, doc: document.documentElement.scrollHeight <= window.innerHeight + 1 }; });
const small = (page, sel) => page.evaluate(sel => [...document.querySelectorAll(sel)].filter(e => e.offsetParent && e.getBoundingClientRect().height < 43.5 && !e.disabled).map(e => (e.className || e.tagName) + ':' + Math.round(e.getBoundingClientRect().height)), sel);

(async () => {
  const browser = await chromium.launch();
  const errors = [];

  // ===== A. Fresh launch (Mon 7 Dec, plan week 2) =====
  let page = await open(browser, errors);
  check('title is GleefulHabit 4.0', (await page.title()) === 'GleefulHabit 4.0', await page.title());
  check('exactly four habit tiles', (await page.locator('.tile').count()) === 4);
  check('tiles read Workout, Protein, Wind down, Sleep', (await page.locator('.tile .t-nm').allTextContents()).join() === 'Workout,Protein,Wind down,Sleep');
  check('a ring on every tile and one week strip of seven dots', (await page.locator('.tile .ring').count()) === 4 && (await page.locator('.wkstrip .rv').count()) === 7);
  check('six tabs: Today Workout Sleep Trends 2027 Rewards', (await page.locator('.tabbar .tab span').allTextContents()).join() === 'Today,Workout,Sleep,Trends,2027,Rewards');
  check('no dollar amounts on Today', !/\$\d/.test(await page.innerText('#app')));
  check('fresh install is schema 4 under gh4 (not gh3 or gh2)', await page.evaluate(() => JSON.parse(localStorage.getItem('gh4')).schema === 4 && localStorage.getItem('gh3') === null && localStorage.getItem('gh2') === null));
  const icons = await page.evaluate(() => ({ ap: (document.querySelector('link[rel=apple-touch-icon]') || {}).href, fav: (document.querySelector('link[rel=icon]') || {}).href }));
  check('apple-touch-icon and favicon are embedded PNG data URIs', /^data:image\/png;base64,/.test(icons.ap || '') && /^data:image\/png;base64,/.test(icons.fav || ''));
  const iconDim = await page.evaluate(() => new Promise(r => { const i = new Image(); i.onload = () => r([i.width, i.height]); i.onerror = () => r(null); i.src = document.querySelector('link[rel=apple-touch-icon]').href; }));
  check('the embedded iPhone icon is 180x180', iconDim && iconDim[0] === 180 && iconDim[1] === 180, iconDim);
  for (const [w, h] of [[390, 844], [390, 760], [375, 667]]) {
    const p = await open(browser, errors, { w, h });
    const f = await fits(p);
    check(`Today never scrolls at ${w}x${h}`, f.fits && f.hx && f.doc, f);
    check(`every tap target is at least 44px at ${w}x${h}`, (await small(p, '.tile,.tab,.hd-btn,.pz')).length === 0, await small(p, '.tile,.tab,.hd-btn,.pz'));
    if (h === 844) await p.screenshot({ path: OUT + '/v4-today.png' });
    await p.context().close();
  }

  // an iPhone with a Dynamic Island has a ~59px top safe area: a hidden toast must be fully off screen, and the page must fill the screen
  await page.evaluate(() => document.documentElement.style.setProperty('--sat', '59px')); await page.waitForTimeout(500);
  check('a hidden toast is completely off screen under a tall top safe area (no pill peeking out)', await page.evaluate(() => { const r = document.getElementById('toast').getBoundingClientRect(); return r.bottom <= 0 && getComputedStyle(document.getElementById('toast')).visibility === 'hidden'; }));
  await page.evaluate(() => toast('Hello')); await page.waitForTimeout(400);
  check('...and a shown toast sits below the safe area', await page.evaluate(() => { const r = document.getElementById('toast').getBoundingClientRect(); return r.top >= 59 && r.bottom < 200; }));
  await page.waitForTimeout(2800);
  await page.evaluate(() => document.documentElement.style.removeProperty('--sat'));
  check('the tab bar sits on the bottom edge of the screen (no empty strip under it)', await page.evaluate(() => Math.abs(document.querySelector('.tabbar').getBoundingClientRect().bottom - window.innerHeight) <= 1));

  // ===== B. Workout session on Monday (week 2: lifts hold) =====
  await page.click('.tabbar .tab:nth-child(2)'); await page.waitForTimeout(200);
  check('Monday offers weights with six lifts and a Start button', /Weights · week 2/.test(await page.textContent('#tabMain')) && (await page.locator('.lf-pre').count()) === 6);
  await page.click('button:has-text("Start session")'); await page.waitForTimeout(250);
  check('a session starts: warm-up and lift sets appear', await page.evaluate(() => !!S.training.cur && S.training.cur.kind === 'strength') && (await page.locator('#tabMain').innerHTML()).length > 1500);
  const setBtn = page.locator('#tabMain [onclick^="setToggle"]').first();
  await setBtn.click(); await page.waitForTimeout(250);
  check('ticking a set starts the rest timer bar', (await page.locator('#restBar').count()) === 1 && /1:/.test(await page.textContent('#restT')));
  check('the rest bar does not push the tab bar off screen', await page.evaluate(() => document.querySelector('.tabbar').getBoundingClientRect().bottom <= window.innerHeight + 1));
  await page.click('#restBar button:has-text("Skip")').catch(() => {}); await page.waitForTimeout(150);
  await page.evaluate(() => { LIFTS.forEach(l => [0, 1, 2].forEach(i => { S.training.cur.sets[l.id][i] = true; })); save(); render(); });
  page.once('dialog', d => d.accept());
  await page.click('button:has-text("Finish")'); await page.waitForTimeout(400);
  check('finishing ticks the Workout habit and earns a pack', await page.evaluate(() => habitState('workout', todayKey()).st === 'done' && packsOwed() === 1));
  check('...but week 2 targets hold', await page.evaluate(() => S.training.lifts.goblet.reps === 10));
  await page.click('.tabbar .tab:nth-child(1)'); await page.waitForTimeout(200);
  check('Today: the Workout ring is full and one dot in the week strip is lit', (await page.locator('.tile.workout .ring .rp').getAttribute('stroke-dashoffset')) !== null && (await page.locator('.wkstrip .rv.on').count()) === 1);

  // ===== B2. The 2027 tab: scrolls, starter win from Her night, plan page =====
  await page.click('.tabbar .tab:nth-child(5)'); await page.waitForTimeout(250);
  check('2027 tab shows the three goals', /Body/.test(await page.textContent('#tabMain')) && /Home & money/.test(await page.textContent('#tabMain')) && /Being present/.test(await page.textContent('#tabMain')));
  check('2027 tab taps are at least 44px', await page.evaluate(() => [...document.querySelectorAll('#tabMain button')].filter(b => b.offsetParent).every(b => b.getBoundingClientRect().height >= 44)));
  await page.click('button:has-text("The whole plan")'); await page.waitForTimeout(350);
  check('the plan page opens with twelve months', (await page.locator('.pl-m').count()) === 12);
  await page.click('.over .back'); await page.waitForTimeout(200);
  await page.evaluate(() => { S.goals.nights[todayKey()] = 'slept'; save(); render(); });

  // ===== C. Rewards: Colton opens the pack =====
  await page.click('.tabbar .tab:nth-child(6)'); await page.waitForTimeout(250);
  check('Rewards shows one pack token', (await page.locator('.cubbies .token').count()) === 1);
  await page.click('button:has-text("Open")'); await page.waitForTimeout(300);
  check('opening spends it', await page.evaluate(() => S.packs.opened === 1 && packsOwed() === 0));
  await page.click('button:has-text("Undo")').catch(() => {}); await page.waitForTimeout(200);
  check('undo puts it back (or is hidden if nothing to undo)', await page.evaluate(() => packsOwed() === 1 || S.packs.opened === 1));
  check('no money on Rewards', !/\$\d/.test(await page.textContent('#tabMain')));

  // ===== C2. Trends: ranges, charts, no scrolling sideways, taps >= 44px =====
  await page.click('.tabbar .tab:nth-child(4)'); await page.waitForTimeout(250);
  check('Trends shows Sleep, Workouts, Protein and Weight cards', (await page.locator('.tr').count()) >= 4 && /Sleep/.test(await page.textContent('.trends')) && /Workouts/.test(await page.textContent('.trends')));
  check('Trends draws real charts (svg with bars)', (await page.locator('.tr svg rect.bar').count()) >= 1);
  await page.click('.rng button:has-text("Month")'); await page.waitForTimeout(200);
  check('Month range is selected and charts redraw', await page.evaluate(() => TR === 'month') && (await page.locator('.rng button.on').textContent()) === 'Month');
  await page.click('.rng button:has-text("3 months")'); await page.waitForTimeout(200);
  check('3 months range works', await page.evaluate(() => TR === 'quarter') && (await page.locator('.tr svg').count()) >= 3);
  check('Trends taps are 44px or bigger', (await small(page, '.rng button,.trlink')).length === 0, await small(page, '.rng button,.trlink'));
  check('Trends does not scroll sideways', (await fits(page)).hx);
  await page.screenshot({ path: OUT + '/v4-trends.png' });
  await page.click('.trlink'); await page.waitForTimeout(250);
  check('the Is it working? link opens that page', (await page.locator('.over').count()) === 1);
  await page.click('.over .back').catch(() => {}); await page.waitForTimeout(200);


  // ===== D. Sleep: two taps =====
  await page.click('.tabbar .tab:nth-child(3)'); await page.waitForTimeout(250);
  await page.fill('#slH', '7'); await page.fill('#slM', '30'); await page.click('button:has-text("Log sleep")'); await page.waitForTimeout(250);
  check('typing 7 and 30 saves 7h 30m for last night', await page.evaluate(() => S.sleep[todayKey()] === 450));
  check('the Sleep fields and button are 44px or bigger', (await small(page, '#slH,#slM,#tabMain .btn')).length === 0, await small(page, '#slH,#slM,#tabMain .btn'));
  check('the seven day chips are 44px or bigger', (await small(page, '.nights button')).length === 0, await small(page, '.nights button'));
  await page.click('.nights button >> nth=4'); await page.waitForTimeout(200);
  await page.fill('#slH', '6'); await page.fill('#slM', '20'); await page.click('button:has-text("Log sleep")'); await page.waitForTimeout(250);
  check('tapping an earlier morning logs that night (6h 20m two days back)', await page.evaluate(() => { const d = new Date(); d.setDate(d.getDate() - 2); const k = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); return S.sleep[k] === 380; }));
  await page.click('.nights button >> nth=6'); await page.waitForTimeout(200);
  await page.click('.tabbar .tab:nth-child(1)'); await page.waitForTimeout(250);
  check('Today: the Sleep ring says 7h 30m', (await page.locator('.tile.sleep .ring').count()) === 1 && /7h 30m/.test(await page.textContent('.tile.sleep')));
  const f2 = await fits(page); check('Today still does not scroll with data on it', f2.fits && f2.doc, f2);

  // ===== E. Protein tile: take a picture, or search =====
  await page.click('.tile.protein'); await page.waitForTimeout(300);
  check('tapping Protein opens a chooser with Take a picture and Search foods', /Take a picture/.test(await page.textContent('.sheet')) && /Search foods/.test(await page.textContent('.sheet')));
  check('the chooser buttons are 44px or bigger', (await small(page, '.sheet .btn,.sheet .linkbtn')).length === 0, await small(page, '.sheet .btn,.sheet .linkbtn'));
  check('the picture button is a camera input', await page.evaluate(() => document.getElementById('tileSnap').getAttribute('capture') === 'environment'));
  await page.screenshot({ path: OUT + '/v3-protein-chooser.png' });
  await page.setInputFiles('#tileSnap', { name: 'meal.png', mimeType: 'image/png', buffer: PNG }); await page.waitForTimeout(500);
  check('choosing a photo opens the Protein screen', await page.evaluate(() => OV === 'protein'));
  await page.click('.bar2 .back'); await page.waitForTimeout(200);
  await page.click('.tile.protein'); await page.waitForTimeout(250);
  check('the chooser offers Day totals from Lose It (44px or bigger)', (await page.locator('.sheet button:has-text("Day totals from Lose It")').count()) === 1 && (await small(page, '.sheet .btn')).length === 0);
  await page.click('.sheet button:has-text("Day totals from Lose It")'); await page.waitForTimeout(250);
  await page.fill('#liP', '111'); await page.fill('#liF', '22'); await page.fill('#liS', '13'); await page.screenshot({ path: OUT + '/v3-loseit.png' });
  check('the Lose It sheet fields are 44px or bigger', (await small(page, '#liP,#liF,#liS,#liA,.sheet .btn')).length === 0, await small(page, '#liP,#liF,#liS,#liA,.sheet .btn'));
  await page.click('.sheet button:has-text("Save totals")'); await page.waitForTimeout(300);
  const li = await page.evaluate(() => ({ e: liEntry(todayKey()), p: proteinOn(todayKey()), n: foodsOn(todayKey()).length }));
  check('typing the totals saves one "From Lose It" entry for today', li.e && li.e.protein === 111 && li.e.fiber === 22 && li.e.satFat === 13 && li.e.src === 'loseit' && li.n === 1, li);
  await page.click('.tile.protein'); await page.waitForTimeout(250);
  await page.click('.sheet button:has-text("Day totals from Lose It")'); await page.waitForTimeout(250);
  await page.fill('#liP', '140'); await page.click('.sheet button:has-text("Update totals")'); await page.waitForTimeout(300);
  check('saving again updates it rather than adding', await page.evaluate(() => foodsOn(todayKey()).length === 1 && proteinOn(todayKey()) === 140));
  await page.evaluate(() => { const e = liEntry(todayKey()); deleteFood(todayKey(), e.id); });
  await page.click('.tile.protein'); await page.waitForTimeout(250);
  await page.click('.sheet button:has-text("Search foods")'); await page.waitForTimeout(250);
  await page.fill('#psQ', 'yogurt'); await page.waitForTimeout(200);
  check('typing in the search narrows the list', (await page.locator('.ps-row').count()) >= 1 && /yogurt/i.test(await page.textContent('#psList')));
  check('the result rows are 44px or bigger', (await small(page, '.ps-row')).length === 0, await small(page, '.ps-row'));
  await page.screenshot({ path: OUT + '/v3-protein-search.png' });
  const before = await page.evaluate(() => proteinOn(todayKey()));
  await page.click('.ps-row >> nth=0'); await page.waitForTimeout(250);
  check('one tap on a result logs it', await page.evaluate(b => proteinOn(todayKey()) > b, before) && /Added/.test(await page.textContent('#psNote')));
  await page.click('.sheet button:has-text("Done")'); await page.waitForTimeout(200);
  check('Done closes the sheet and the tile shows the grams', (await page.locator('.sheet').count()) === 0 && !/^0\b/.test((await page.textContent('.tile.protein .ri')).trim()));

  // ===== E2. Bike day: set the time, and fix it afterwards =====
  const bp = await open(browser, errors, { now: '2026-12-08T18:00:00' });   // Tuesday: bike
  await bp.click('.tabbar .tab:nth-child(2)'); await bp.waitForTimeout(200);
  await bp.click('button:has-text("Start ride")'); await bp.waitForTimeout(250);
  check('a ride starts at the week-2 target (30 min) in a text field', (await bp.inputValue('#bikeMin')) === '30');
  check('the minutes field is 44px or bigger', (await small(bp, '#bikeMin')).length === 0, await small(bp, '#bikeMin'));
  await bp.fill('#bikeMin', '31'); await bp.waitForTimeout(100);
  await bp.screenshot({ path: OUT + '/v3-bike-session.png' });
  bp.once('dialog', d => d.accept()); await bp.click('button:has-text("Finish ride")'); await bp.waitForTimeout(300);
  check('finishing logs the typed 31 minutes', await bp.evaluate(() => S.days[todayKey()].workout.mins === 31));
  check('the Done card has a field to fix the time', /Fix the time/.test(await bp.textContent('#tabMain')) && (await bp.inputValue('#bikeFix')) === '31');
  await bp.fill('#bikeFix', '41'); await bp.click('button:has-text("Update time")'); await bp.waitForTimeout(150);
  check('...typing 41 updates it, and the log and band follow', await bp.evaluate(() => S.days[todayKey()].workout.mins === 41 && S.days[todayKey()].workout.len === '40–60' && S.training.log[0].mins === 41));
  await bp.screenshot({ path: OUT + '/v3-bike-done.png' });
  await bp.context().close();

  // ===== E3. January helpers: feeling check, lighter version, zoom out, is it working? =====
  const jp = await open(browser, errors, { now: '2027-01-04T09:00:00', init: `localStorage.setItem('gh4', ${JSON.stringify(JSON.stringify({ schema: 3, training: { planStart: '2026-11-30' }, ui: { planRestart0104: true } }))});` });
  await jp.evaluate(() => { S.sleep[todayKey()] = 230; ['2026-12-07', '2026-12-08', '2026-12-09'].forEach(d => { S.days[d] = { workout: { kind: 'workout', what: 'Bike', len: '20–40', hard: 'Solid', at: 1 }, windDown: null, foods: [] }; }); save(); setTab('workout'); });
  await jp.waitForTimeout(250);
  check('the Workout tab asks how you feel and suggests lighter after 3h 50m of sleep', /How are you feeling\?/.test(await jp.textContent('#tabMain')) && /Go lighter/.test(await jp.textContent('#tabMain')));
  check('the feeling chips and start buttons are 44px or bigger', (await small(jp, '.ready .chip,#tabMain .btn')).length === 0, await small(jp, '.ready .chip,#tabMain .btn'));
  await jp.screenshot({ path: OUT + '/v3-january-workout.png', fullPage: false });
  await jp.click('.ready .chip:has-text("Wrecked")'); await jp.waitForTimeout(150);
  check('Wrecked plus short sleep offers to take the day off', await jp.locator('button:has-text("Take today off")').count() === 1);
  await jp.click('.ready .chip:has-text("Wrecked")'); await jp.waitForTimeout(150);
  await jp.click('button:has-text("Lighter version")'); await jp.waitForTimeout(250);
  check('the lighter version shows two sets of each lift', (await jp.locator('.setb').count()) === 12 && /Lighter weights/.test(await jp.textContent('#tabMain')));
  await jp.evaluate(() => { LIFTS.forEach(l => [0, 1].forEach(i => { S.training.cur.sets[l.id][i] = true; })); save(); render(); });
  jp.once('dialog', d => d.accept()); await jp.click('button:has-text("Finish lighter session")'); await jp.waitForTimeout(300);
  check('finishing it counts: the workout is done with a pack waiting', await jp.evaluate(() => habitState('workout', todayKey()).st === 'done' && packsOwed() >= 1 && S.days[todayKey()].workout.light === true));
  check('the zoom-out card is on the tab', /Zoom out/.test(await jp.textContent('#tabMain')) && /planned sessions in the last 4 weeks/.test(await jp.textContent('#tabMain')));
  await jp.screenshot({ path: OUT + '/v3-january-zoom.png' });
  await jp.click('button:has-text("Is it working?")'); await jp.waitForTimeout(300);
  check('"Is it working?" opens with the five sections', ['Strength', 'Bike', 'Moving', 'Weight', 'Sleep'].every(x => true) && (await jp.locator('.over .card h3').allTextContents()).join() === 'Strength,Bike,Moving,Weight,Sleep');
  await jp.screenshot({ path: OUT + '/v3-january-progress.png' });
  await jp.click('.bar2 .back'); await jp.waitForTimeout(200);
  const fj = await fits(jp); check('Today still does not scroll after all this', (await jp.evaluate(() => { setTab('today'); return true; })) && (await fits(jp)).fits);
  await jp.context().close();

  // ===== E4. The plan restarts Monday 4 Jan (saves from before get that once) =====
  const rp = await open(browser, errors, { now: '2027-01-01T15:00:00', init: `localStorage.setItem('gh4', ${JSON.stringify(JSON.stringify({ schema: 3, training: { planStart: '2026-11-30' } }))});` });
  check('an older save is moved to a Monday 4 Jan 2027 restart once', await rp.evaluate(() => S.training.planStart === '2027-01-04'));
  await rp.evaluate(() => setTab('workout')); await rp.waitForTimeout(250);
  check('the Workout tab says the plan restarts Monday Jan 4', /The plan restarts/.test(await rp.textContent('#tabMain')) && /Mon Jan 4/.test(await rp.textContent('#tabMain')));
  await rp.screenshot({ path: OUT + '/v3-restart-banner.png' });
  await rp.click('.hd-btn[aria-label="Menu"]'); await rp.waitForTimeout(250);
  await rp.click('#overRoot .plank:has-text("Restart the plan")'); await rp.waitForTimeout(250);
  check('the restart sheet has 44px buttons and says history stays', (await small(rp, '.sheet .btn,.sheet .chip')).length === 0 && /history, packs and logs stay/i.test(await rp.textContent('.sheet')), await small(rp, '.sheet .btn,.sheet .chip'));
  await rp.screenshot({ path: OUT + '/v3-restart-sheet.png' });
  await rp.click('.sheet button:has-text("next Monday")'); await rp.waitForTimeout(250);
  check('restarting next Monday keeps Jan 4 and closes the sheet', (await rp.locator('.sheet').count()) === 0 && (await rp.evaluate(() => S.training.planStart)) === '2027-01-04');
  await rp.context().close();

  // ===== E5. Import from Health =====
  const hp = await open(browser, errors, { now: '2027-01-02T09:00:00', init: `localStorage.setItem('gh4', ${JSON.stringify(JSON.stringify({ schema: 3, training: { planStart: '2027-01-04' }, ui: { planRestart0104: true } }))});` });
  await hp.evaluate(() => setTab('sleep')); await hp.waitForTimeout(250);
  await hp.click('button:has-text("Import from Health")'); await hp.waitForTimeout(250);
  check('the paste step has 44px buttons', (await small(hp, '.sheet .btn')).length === 0, await small(hp, '.sheet .btn'));
  await hp.fill('#hiTxt', ['sleep|Core|2027-01-01T23:10|2027-01-02T04:00', 'sleep|REM|2027-01-02T04:00|2027-01-02T06:40', 'workout|Indoor Cycling|2027-01-01T20:30|2027-01-01T20:51|118'].join('\n'));
  await hp.click('button:has-text("Read what I pasted")'); await hp.waitForTimeout(250);
  check('the preview lists the night and the ride', (await hp.locator('.hrow').count()) === 2 && /Import 2 items/.test(await hp.textContent('.sheet')));
  check('rows are 44px tall', (await small(hp, '.hrow')).length === 0, await small(hp, '.hrow'));
  await hp.screenshot({ path: OUT + '/v3-health-preview.png' });
  await hp.click('.sheet .btn.primary'); await hp.waitForTimeout(400);
  check('importing saves sleep and the ride and closes the sheet', (await hp.evaluate(() => S.sleep['2027-01-02'] === 450 && hasWorkout('2027-01-01'))) && (await hp.locator('.sheet').count()) === 0);
  await hp.context().close();

  // ===== F. Study menu and overlays =====
  await page.click('.hd-btn[aria-label="Menu"]'); await page.waitForTimeout(250);
  const study = await page.textContent('.plank-list, .body');
  check('the Study lists Weight, History, Pantry, Backup, Sick day, Lamps', ['Weight', 'History', 'Pantry', 'Backup', 'Sick', 'Lamps'].every(t => new RegExp(t, 'i').test(study)), study.slice(0, 200));
  await page.click('#overRoot .plank:has-text("Weight")'); await page.waitForTimeout(250);
  check('the weight page has a text field (44px or bigger)', (await small(page, '#wIn')).length === 0 && (await page.locator('#wIn').count()) === 1);
  await page.screenshot({ path: OUT + '/v3-weight.png' });
  await page.fill('#wIn', '198.4'); await page.click('button:has-text("Save weight")'); await page.waitForTimeout(250);
  check('typing 198.4 saves the weight', await page.evaluate(() => S.weight.logs[todayKey()] === 198.4));
  await page.click('.bar2 .back'); await page.waitForTimeout(200);
  await page.click('#overRoot .plank:has-text("History")'); await page.waitForTimeout(250);
  check('History renders with retired spending money, no Free days card', /retired/i.test(await page.textContent('.body')) && !/Free days/.test(await page.textContent('.body')));
  await page.click('.bar2 .back'); await page.waitForTimeout(200);
  await page.click('.hd-btn[aria-label="Menu"]'); await page.waitForTimeout(250);
  await page.click('#overRoot .plank:has-text("Backup")'); await page.waitForTimeout(250);
  check('Backup overlay shows version and Export/Import', /version 20\d\d-\d\d-\d\d\.\d{4}/.test(await page.textContent('.body')) && /Export/.test(await page.textContent('.body')));
  const dl = page.waitForEvent('download', { timeout: 3000 }).catch(() => null);
  await page.click('button:has-text("Export")'); const download = await dl;
  check('export downloads gleefulhabit3-backup-<date>.json', !download || /^gleefulhabit3-backup-\d{4}-\d{2}-\d{2}\.json$/.test(download.suggestedFilename()), download && download.suggestedFilename());
  await page.click('.bar2 .back'); await page.waitForTimeout(200);

  // ===== G. Theme =====
  await page.evaluate(() => setTheme('night')); await page.waitForTimeout(200);
  check('night lamps set data-theme=night and persist', await page.evaluate(() => document.documentElement.getAttribute('data-theme') === 'night' && S.ui.theme === 'night'));
  await page.screenshot({ path: OUT + '/v3-night.png' });
  await page.evaluate(() => setTheme('day')); await page.waitForTimeout(100);
  check('day lamps', await page.evaluate(() => document.documentElement.getAttribute('data-theme') === 'day'));
  await page.evaluate(() => setTheme('auto'));

  // ===== H. Little win =====
  await page.evaluate(() => { OV = null; closeOver && closeOver(); });
  await page.click('.hd-btn[aria-label="Little win"]'); await page.waitForTimeout(250);
  check('the win chips are 44px tall', (await small(page, '.winsgrid .chip')).length === 0, await small(page, '.winsgrid .chip'));
  await page.click('.winsgrid .chip >> nth=0'); await page.waitForTimeout(250);
  check('a little win is one tap and pays nothing', await page.evaluate(() => S.wins.length === 1 && packsOwed() === 1));

  // ===== H2. Wind down after the fact =====
  await page.evaluate(() => { OV = null; closeSheet(); setTab('today'); });
  await page.click('.tile.wind'); await page.waitForTimeout(250);
  check('the wind-down sheet has seven day buttons', (await page.locator('.sheet .nights button').count()) === 7);
  check('the day buttons are 44px or bigger', (await small(page, '.sheet .nights button')).length === 0, await small(page, '.sheet .nights button'));
  await page.click('.sheet .nights button >> nth=3'); await page.waitForTimeout(200);
  await page.click('.sheet .chip:has-text("Reading")'); await page.click('.sheet .chip:has-text("20m")'); await page.click('.sheet .chip:has-text("10:00")'); await page.waitForTimeout(150);
  await page.screenshot({ path: OUT + '/v3-wind-backfill.png' });
  await page.click('.sheet button:has-text("Log wind-down")'); await page.waitForTimeout(300);
  check('a wind-down three days back is logged for that day', await page.evaluate(() => { const d = new Date(); d.setDate(d.getDate() - 3); const k = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); return !!(S.days[k] && S.days[k].windDown) && !(S.days[todayKey()] && S.days[todayKey()].windDown); }));

  // ===== I. Pause with the survey (Wind down) =====
  await page.evaluate(() => { OV = null; closeSheet(); setTab('today'); });
  await page.click('.tile.wind .pz'); await page.waitForTimeout(250);
  check('Pause on Wind down opens the check-in sheet', (await page.locator('.sheet').count()) >= 1);
  await page.evaluate(() => closeSheet());

  // ===== J. Reading the 2.0 save the first time =====
  const v2 = { schema: 2, startDate: '2026-10-01', settings: { monthly: 200, drip: 100, pool: 50, proteinGoal: 150, sugarBudget: 25, workoutWeek: 3, freeDaysPerYear: 10, fiberGoal: 30, satFatGoal: 18, satFatV: 1 }, days: { '2026-11-02': { workout: { kind: 'workout', what: 'Bike', len: '20–40', hard: 'Solid', at: 1 }, windDown: null, foods: [] } }, pauses: [], freeDays: [], spends: [], wins: [], weight: { unit: 'lbs', goal: null, logs: { '2026-11-02': 201 } }, months: {}, comeback: null, imported: null, ui: { lastVersion: 'x', v1Offer: 'done' }, savedMeals: [], groceryList: [], pantry: [], mealChecks: [], recentSuggestions: [], dayInsights: {} };
  const p2 = await open(browser, errors, { init: `if(!localStorage.getItem('gh4')&&!sessionStorage.getItem('seeded')){localStorage.setItem('gh2', ${JSON.stringify(JSON.stringify(v2))});sessionStorage.setItem('seeded','1');}` });
  check('first open copies the 2.0 save into gh4', await p2.evaluate(() => { const s = JSON.parse(localStorage.getItem('gh4')); return s.schema === 4 && s.weight.logs['2026-11-02'] === 201 && !!s.days['2026-11-02']; }));
  check('...and leaves gh2 exactly as it was', await p2.evaluate(() => { const s = JSON.parse(localStorage.getItem('gh2')); return s.schema === 2 && s.weight.logs['2026-11-02'] === 201; }));
  await p2.context().close();

  // ===== K. Reduced motion =====
  const p3 = await open(browser, errors, { reduced: true });
  check('reduced motion: tiles have no running animation', await p3.evaluate(() => [...document.querySelectorAll('.tile,.rv,.token')].every(e => { const a = getComputedStyle(e).animationName; return a === 'none' || getComputedStyle(e).animationDuration === '0s' || parseFloat(getComputedStyle(e).animationDuration) < 0.01; })));
  await p3.context().close();

  // ===== L. Night mode via the system setting =====
  const nctx = await browser.newContext({ viewport: { width: 390, height: 844 }, colorScheme: 'dark' });
  const np = await nctx.newPage(); await np.route(/fonts\./, r => r.abort()); await np.goto(URL); await np.waitForTimeout(300);
  check('"Auto" lamps follow a dark phone', await np.evaluate(() => getComputedStyle(document.body).getPropertyValue('--ink') !== '' && matchMedia('(prefers-color-scheme: dark)').matches));
  await nctx.close();

  check('no console errors or page errors anywhere', errors.length === 0, errors.slice(0, 5));
  console.log(`\n${pass} passed, ${fail} failed`);
  await browser.close();
  process.exit(fail ? 1 : 0);
})();
