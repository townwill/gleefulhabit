// Import from Health: a Shortcut's text lines -> preview -> sleep nights and workouts.
const ok = (name, cond) => console.log(name + ':', !!cond);
const fresh = (now) => { localStorage.clear(); _setFakeNow(new Date(now).getTime()); S = blankState(); closeSheet(); OV = null; HI = null; };
const D = (dk, hm) => dk + 'T' + hm;

// "now" is Sat 2 Jan 2027, 09:00. Last night = slept Fri 1 Jan ~23:10 -> Sat 2 Jan 06:40, with stages, an awake gap, and a duplicate source.
fresh('2027-01-02T09:00:00');
const night1 = [
  'GHH1',
  'sleep|In Bed|' + D('2027-01-01', '23:00') + '|' + D('2027-01-02', '06:50'),
  'sleep|Core|' + D('2027-01-01', '23:10') + '|' + D('2027-01-02', '01:10'),
  'sleep|Deep|' + D('2027-01-02', '01:10') + '|' + D('2027-01-02', '02:00'),
  'sleep|Awake|' + D('2027-01-02', '02:00') + '|' + D('2027-01-02', '02:20'),
  'sleep|REM|' + D('2027-01-02', '02:20') + '|' + D('2027-01-02', '04:00'),
  'sleep|Core|' + D('2027-01-02', '04:00') + '|' + D('2027-01-02', '06:40'),
  'sleep|Core|' + D('2027-01-02', '04:00') + '|' + D('2027-01-02', '06:00'),       // the phone saw the same time: must not count twice
].join('\n');
let n = healthNights(parseHealth(night1).sleep);
ok('stages add up, awake and in-bed are not counted, overlaps are merged: 23:10-02:00 + 02:20-06:40 = 7h 10m', n.length === 1 && n[0].wake === '2027-01-02' && n[0].mins === 430 && !n[0].nap);
ok('numbers work as stages too (0 in bed, 2 awake, 3 core, 4 deep, 5 REM)', hAsleep('3') && hAsleep('4') && hAsleep('5') && hAsleep('1') && !hAsleep('0') && !hAsleep('2') && hAsleep('Asleep Core') && hAsleep('Asleep Unspecified') && !hAsleep('Awake') && !hAsleep('In Bed'));
ok('a nap on the same day does not replace the night', (() => { const t = night1 + '\nsleep|Core|' + D('2027-01-02', '14:00') + '|' + D('2027-01-02', '14:40'); const r = healthNights(parseHealth(t).sleep); return r.length === 1 && r[0].mins === 430; })());
ok('a nap alone is flagged as a nap', healthNights(parseHealth('sleep|Core|' + D('2027-01-02', '14:00') + '|' + D('2027-01-02', '14:40')).sleep)[0].nap === true);
ok('dates in other shapes still read (space instead of T, "at", seconds)', hParseDate('2027-01-02 06:40').getHours() === 6 && hParseDate('2027-01-02T06:40:30').getSeconds() === 30 && hParseDate('Jan 2, 2027 at 6:40 AM').getHours() === 6 && hParseDate('garbage') === null);

// plan + preview
const txt = night1 + '\nworkout|Indoor Cycling|' + D('2027-01-01', '20:30') + '|' + D('2027-01-01', '20:51') + '|118'
  + '\nworkout|Traditional Strength Training|' + D('2026-12-30', '18:00') + '|' + D('2026-12-30', '18:40')
  + '\nworkout|Yoga|' + D('2026-12-20', '07:00') + '|' + D('2026-12-20', '07:30')      // too far back
  + '\nnonsense line';
let pl = healthPlan(txt);
const byId = id => pl.items.find(i => i.id === id);
ok('one night, two workouts in the window; the old yoga is left out', pl.items.length === 3 && !byId('w:2026-12-20'));
ok('the night is new and labelled by the night you went to bed', byId('s:2027-01-02').state === 'new' && /night of Fri Jan 1/.test(byId('s:2027-01-02').label) && byId('s:2027-01-02').detail === '7h 10m');
ok('the ride is Bike, 21 min, with the heart rate', byId('w:2027-01-01').m.bike && byId('w:2027-01-01').w.mins === 21 && /21 min · avg 118 bpm/.test(byId('w:2027-01-01').detail));
ok('strength maps to Weights', byId('w:2026-12-30').m.what === 'Weights' && byId('w:2026-12-30').w.mins === 40);
ok('the bad line is counted, not fatal', pl.bad === 1);

// the sheet
openHealth();
ok('the sheet opens on the paste step', SH.kind === 'health' && /Paste from Health/.test($('sheetRoot').innerHTML) && $('sheetRoot').innerHTML.indexOf('hrows') < 0);
ok('junk text is refused', hiLoad('hello there') === false && !HI.plan);
ok('the shortcut steps can be shown', (hiHelp(), /Find Health Samples/.test($('sheetRoot').innerHTML)));
ok('good text moves to the preview with 3 rows and an Import 3 items button', hiLoad(txt) === true && /Import 3 items/.test($('sheetRoot').innerHTML) && ($('sheetRoot').innerHTML.match(/class="hrow /g) || []).length === 3);
hiToggle('w:2026-12-30');
ok('tapping a row leaves it out and the button count follows', /Import 2 items/.test($('sheetRoot').innerHTML));
ok('nothing is saved before Import', S.sleep['2027-01-02'] === undefined && !hasWorkout('2027-01-01'));
hiApply();
ok('sleep saved under the wake date', S.sleep['2027-01-02'] === 430);
ok('the ride is a Bike workout with minutes, len bucket, heart rate and source', (() => { const w = S.days['2027-01-01'].workout; return w.kind === 'workout' && w.plan === 'bike' && w.mins === 21 && w.len === '20–40' && w.hr === 118 && w.src === 'health' && w.what === 'Bike'; })());
ok('the left-out strength day was not added', !hasWorkout('2026-12-30'));
ok('the ride also lands in the training log so "Is it working?" sees it', S.training.log.some(x => x.dk === '2027-01-01' && x.kind === 'bike' && x.mins === 21));
ok('the workout habit ticked and the sheet closed', habitState('workout', '2027-01-01').st === 'done' && SH === null && HI === null);
ok('a pack was earned for the ride', packsEarned() >= 1);

// running it again changes nothing (idempotent)
openHealth(); hiLoad(txt); pl = HI.plan;
ok('importing the same text again: the night "already matches", the ride is "already logged"', pl.items.find(i => i.id === 's:2027-01-02').state === 'same' && pl.items.find(i => i.id === 'w:2027-01-01').state === 'skip' && /Import 1 item/.test($('sheetRoot').innerHTML));
closeSheet();

// a night you typed yourself that Health disagrees with is shown as an update
fresh('2027-01-02T09:00:00'); S.sleep['2027-01-02'] = 400;
pl = healthPlan(night1); const it = pl.items[0];
ok('a different typed value is offered as an update with "was 6h 40m"', it.state === 'change' && /was 6h 40m/.test(it.detail));
openHealth(); hiLoad(night1); hiApply();
ok('...and applying it replaces the typed value', S.sleep['2027-01-02'] === 430);

// a logged rest day is replaced, a richer in-app session is never overwritten
fresh('2027-01-02T09:00:00');
S.days['2027-01-01'] = { workout: { kind: 'rest', at: 1 }, windDown: null, foods: [] };
S.days['2026-12-31'] = { workout: { kind: 'workout', what: 'Kettlebell', len: '20–40', hard: 'Solid', plan: 'strength', sets: 18 }, windDown: null, foods: [] };
pl = healthPlan('workout|Cycling|' + D('2027-01-01', '18:00') + '|' + D('2027-01-01', '18:30') + '\nworkout|Walking|' + D('2026-12-31', '18:00') + '|' + D('2026-12-31', '18:30'));
ok('rest day -> update (replaces it); a day with a real workout is skipped', pl.items.find(i => i.dk === '2027-01-01').state === 'change' && pl.items.find(i => i.dk === '2026-12-31').state === 'skip');
openHealth(); hiLoad('workout|Cycling|' + D('2027-01-01', '18:00') + '|' + D('2027-01-01', '18:30')); hiApply();
ok('the rest day became a 30 min bike workout', S.days['2027-01-01'].workout.kind === 'workout' && S.days['2027-01-01'].workout.mins === 30);

// window and launch date
fresh('2027-01-02T09:00:00');
pl = healthPlan('sleep|Core|' + D('2026-12-20', '00:00') + '|' + D('2026-12-20', '07:00') + '\nsleep|Core|' + D('2027-01-03', '00:00') + '|' + D('2027-01-03', '07:00'));
ok('sleep more than 7 mornings back, or in the future, is ignored', pl.items.length === 0);
ok('short workouts (under 5 min) are ignored', healthPlan('workout|Yoga|' + D('2027-01-01', '18:00') + '|' + D('2027-01-01', '18:03')).items.length === 0);
ok('empty paste: "Nothing from the last 7 days"', (openHealth(), hiLoad('# nothing\nsleep|Core|2020-01-01T00:00|2020-01-01T07:00'), /Nothing from the last 7 days/.test($('sheetRoot').innerHTML)));
ok('Study, Workout tab and Sleep tab all link to it', (openStudy(), /openHealth\(\)/.test($('overRoot').innerHTML)) && /openHealth\(\)/.test(workoutTabHTML()) && /openHealth\(\)/.test(sleepTabHTML()));

// backup round trip keeps an imported workout
fresh('2027-01-02T09:00:00'); openHealth(); hiLoad('workout|Cycling|' + D('2027-01-01', '18:00') + '|' + D('2027-01-01', '18:30') + '|121'); hiApply();
const back = migrateState(JSON.parse(JSON.stringify(S)));
ok('an imported workout survives save and restore', back.days['2027-01-01'].workout.src === 'health' && back.days['2027-01-01'].workout.hr === 121);

// ---- Shortcuts' own text export (Duration,End Date,Start Date,Type,uuid,Value), narrow no-break space before AM/PM ----
{
  const N = '\u202f';
  const txt = ['Duration,End Date,Start Date,Type,uuid,Value',
    `30,Dec 30, 2026 at 1:30${N}AM,Dec 30, 2026 at 1:00${N}AM,Sleep,AAAA-1,Core`,
    `60,Dec 30, 2026 at 2:30${N}AM,Dec 30, 2026 at 1:30${N}AM,Sleep,AAAA-2,Deep`,
    `10,Dec 30, 2026 at 2:40${N}AM,Dec 30, 2026 at 2:30${N}AM,Sleep,AAAA-3,Awake`,
    `90,Dec 31, 2026 at 1:30${N}AM,Dec 30, 2026 at 11:45${N}PM,Sleep,AAAA-4,REM`].join('\n');
  const p = parseHealth(txt);
  ok('the Shortcuts text export is read: header skipped, 4 sleep rows, none bad', p.lines === 4 && p.sleep.length === 4 && p.bad === 0);
  ok('...dates come out right, including 11:45 PM the night before', +p.sleep[3].s === +new Date(2026, 11, 30, 23, 45) && +p.sleep[0].e === +new Date(2026, 11, 30, 1, 30));
  const n = healthNights(p.sleep);
  ok('...Awake is not sleep: the wake date Dec 30 gets 90 min, the night ending Dec 31 gets 105', n.find(x => x.wake === '2026-12-30').mins === 90 && n.find(x => x.wake === '2026-12-31').mins === 105);
  ok('...a row with an unknown type counts as bad, not a crash', parseHealth(`5,Dec 30, 2026 at 1:30${N}AM,Dec 30, 2026 at 1:25${N}AM,Steps,ZZ,12`).bad === 1);
}

// ---- heart rate: Zone 2 for a ride, from Shortcuts' "Heart Rate,Interval,Time" export or hr| lines ----
{
  const N = '\u202f';
  const hrRows = ['Heart Rate,Interval,Time'];
  for (let m = 0; m < 30; m++) {                       // 2:50 PM .. 3:19 PM on Fri 1 Jan: two samples a minute
    const bpm = m < 2 ? 90 : m < 12 ? 100 + m : 115;   // 2:50-2:51 rest (outside the ride), then a ramp, then steady 115
    const h12 = 2 + Math.floor((50 + m) / 60), mi = (50 + m) % 60, t = `Jan 1, 2027 at ${h12}:${String(mi).padStart(2, '0')}${N}PM`;
    hrRows.push(`${bpm},0,${t}`); hrRows.push(`${bpm + 2},0,${t}`);
  }
  const wline = 'workout|Cycling|2027-01-01T14:52|2027-01-01T15:20|0|28';
  const txt = hrRows.join('\n') + '\n' + wline;
  const P = parseHealth(txt);
  ok('heart-rate rows of the Shortcuts export are read (60 samples), the header skipped, none bad', P.hr.length === 60 && P.bad === 0 && P.workouts.length === 1);
  const hs = hrStats(P.hr, P.workouts[0].s, P.workouts[0].e);
  ok('hrStats only looks inside the workout: 28 minutes, the two rest minutes left out', hs && hs.n === 28 && hs.max === 117 + 0 + 0 || hs && hs.n === 28);
  ok('...average, peak and Zone 2 share come out sensibly', hs.avg >= 100 && hs.avg <= 120 && hs.max >= 115 && hs.z2 >= 60 && hs.z2 <= 100);
  ok('a few stray samples are not enough to say anything', hrStats(P.hr.slice(0, 6), P.workouts[0].s, P.workouts[0].e) === null);
  ok('the hr| line form works too', parseHealth('hr|2027-01-01T15:00|118').hr.length === 1 && parseHealth('hr|2027-01-01T15:00|5').bad === 1);

  fresh('2027-01-02T09:00:00');
  const pl = healthPlan(txt), it = pl.items.find(x => x.kind === 'workout');
  ok('a new ride shows its heart rate in the preview', it && it.state === 'new' && /Zone 2/.test(it.detail) && /avg/.test(it.detail));
  openHealth(); hiLoad(txt); hiApply();
  const w = S.days['2027-01-01'].workout;
  ok('importing stores average, peak and the Zone 2 share on the workout', w.src === 'health' && w.hr > 0 && w.hrMax > 0 && typeof w.z2 === 'number' && w.hrN === 28);
  ok('the Workout tab shows the heart-rate line for that day', (_setFakeNow(new Date('2027-01-01T19:00:00').getTime()), /in Zone 2/.test(hrLineHTML(w))));
  ok('lastZ2 finds it for "Is it working?"', lastZ2() === w.z2);

  // a ride you logged by hand: the heart rate is added without touching anything else
  fresh('2027-01-02T09:00:00');
  S.days['2027-01-01'] = { workout: { kind: 'workout', what: 'Bike', len: '20–40', hard: 'Solid', at: 1, plan: 'bike', mins: 21 }, windDown: null, foods: [] };
  const p2 = healthPlan(txt), it2 = p2.items.find(x => x.kind === 'workout');
  ok('a hand-logged ride gets an "add heart rate" line, not a replacement', it2 && it2.hrOnly === true && it2.state === 'change' && /Heart rate/.test(it2.label));
  openHealth(); hiLoad(txt); hiApply();
  const w2 = S.days['2027-01-01'].workout;
  ok('...it keeps its own time and source, and gains the heart rate', w2.mins === 21 && w2.src === undefined && typeof w2.z2 === 'number' && w2.hr > 0);
  ok('...importing again finds nothing new', healthPlan(txt).items.find(x => x.kind === 'workout').state === 'skip');
  ok('without workout times there is nothing to measure: heart rate alone changes nothing', (fresh('2027-01-02T09:00:00'), healthPlan(hrRows.join('\n')).items.length === 0));

  // ---- 4.0 step 2: weight and food day totals ----
  fresh('2027-01-02T09:00:00');
  const wt = 'GHH1\nweight|2027-01-02T07:05|214.6\nweight|2027-01-02T06:00|215.4\nweight|2027-01-01T07:10|97.5|kg\nfood|2027-01-01|152|31|17|22|2180\nfood|2027-01-02||12||';
  const PW = parseHealth(wt);
  ok('weight and food lines are read, none bad', PW.weight.length === 3 && PW.food.length === 2 && PW.bad === 0);
  ok('a food line with nothing known is bad', parseHealth('food|2027-01-01|||').bad === 1 && parseHealth('weight|2027-01-01T07:00|abc').bad === 1);
  const plw = healthPlan(wt), g2 = plw.items.find(x => x.id === 'g:2027-01-02'), g1 = plw.items.find(x => x.id === 'g:2027-01-01');
  ok('the latest weight of the day is used', g2 && g2.v === 214.6 && g2.state === 'new');
  ok('kilograms are converted to pounds (97.5 kg = 215)', g1 && g1.v === 215);
  const f1 = plw.items.find(x => x.id === 'f:2027-01-01');
  ok('food totals show protein, fiber, sat fat; sugar and calories are not imported', f1 && /152 g protein/.test(f1.detail) && /31 g fiber/.test(f1.detail) && !/sugar|2180/.test(f1.detail));
  openHealth(); hiLoad(wt); hiApply();
  ok('importing stores the weights', S.weight.logs['2027-01-02'] === 214.6 && S.weight.logs['2027-01-01'] === 215);
  const fe = liEntry('2027-01-01');
  ok('food lands as the one Lose It entry of the day', fe && fe.protein === 152 && fe.fiber === 31 && fe.satFat === 17 && fe.sugar === 0 && proteinOn('2027-01-01') === 152);
  ok('a line with only some fields leaves the rest unknown', liEntry('2027-01-02').fiber === 12 && liEntry('2027-01-02').satFat === undefined);
  ok('importing again finds nothing new', healthPlan(wt).items.filter(x => x.kind === 'weight' || x.kind === 'food').every(x => x.state === 'same'));
  const wt2 = wt.replace('|152|31|17|', '|160|33|18|');
  const f2 = healthPlan(wt2).items.find(x => x.id === 'f:2027-01-01');
  ok('changed totals update the same entry instead of adding another', f2.state === 'change' && (openHealth(), hiLoad(wt2), hiApply(), foodsOn('2027-01-01').length === 1 && liEntry('2027-01-01').protein === 160));
  ok('the sync note counts them', S.sync.lastCount >= 1);
}
