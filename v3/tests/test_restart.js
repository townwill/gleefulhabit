// Restarting the plan: week 1 again on a Monday; history and packs are untouched.
const ok = (name, cond) => console.log(name + ':', !!cond);
const fresh = (now) => { localStorage.clear(); _setFakeNow(new Date(now).getTime()); S = blankState(); closeSheet(); OV = null; TAB = 'workout'; REST = null; RP = null; };
const seed = (dk, extra) => { S.days[dk] = Object.assign(S.days[dk] || { workout: null, windDown: null, foods: [] }, { workout: Object.assign({ kind: 'workout', what: 'Bike', len: '20–40', hard: 'Solid', at: 1 }, extra || {}) }); };

// the one-off for Will: existing saves restart on Monday 4 Jan 2027
ok('an existing save (no flag) is moved to Mon 4 Jan 2027, once', (() => { const m = migrateState({ schema: 3, training: { planStart: '2026-11-30' } }); return m.training.planStart === '2027-01-04' && m.ui.planRestart0104 === true; })());
ok('...and only once: a restart chosen later sticks through the next load', (() => { let m = migrateState({ schema: 3, training: { planStart: '2026-11-30' } }); m.training.planStart = '2027-02-01'; m = migrateState(JSON.parse(JSON.stringify(m))); return m.training.planStart === '2027-02-01'; })());
ok('a plan that already starts later is left alone', migrateState({ schema: 3, training: { planStart: '2027-03-01' } }).training.planStart === '2027-03-01');
ok('a fresh install still starts on the launch date', blankState().training.planStart === LAUNCH);

// Friday 1 Jan: a warm-up ride, before the restart
fresh('2027-01-01T15:00:00');
S.training.planStart = '2027-01-04'; seed('2027-01-01', { plan: 'bike', mins: 21, light: true });
ok('before the restart Friday is still plan week 1', planWeek('2027-01-01') === 1 && planWeek('2027-01-04') === 1 && planWeek('2027-01-11') === 2);
ok('...Monday 4 Jan is week 1 with the week-1 targets: bike 25 min', planFor('2027-01-05').week === 1 && bikeTarget(planFor('2027-01-05').week) === 25);
let h = workoutTabHTML();
ok('the Workout tab says the plan restarts Monday Jan 4 and that a warm-up ride counts', /The plan restarts <b>Mon Jan 4<\/b>/.test(h) && /warm-up ride or any workout still counts/.test(h));
ok('the warm-up ride still earns its pack (nothing is taken away)', packsEarned() >= 1 && hasWorkout('2027-01-01'));
let z = zoomData();
ok('nothing before the restart counts as planned, so nothing is a miss', z.planned === 0 && z.done === 0 && z.rows.every(r => r.planned === 0) && z.missedYesterday === false);
ok('...the card says so instead of "0 of 0"', /restarts Jan 4, so nothing is counted against you yet/.test(zoomHTML()) && !/0 of 0/.test(zoomHTML()) && /You moved on <b>1<\/b> of the last 28 days/.test(zoomHTML()));

// the week after: counted from the restart only
fresh('2027-01-08T12:00:00'); S.training.planStart = '2027-01-04';
seed('2026-12-07'); seed('2026-12-08'); seed('2027-01-04'); // old perfect-ish days before the restart, one after
z = zoomData();
ok('after the restart only days from Mon 4 Jan are counted (1 done of the 3 planned so far: Mon, Tue, Wed)', z.planned === 3 && z.done === 1 && z.rows[3].done === 1 && z.rows[3].planned === 3);
ok('the older weeks show a dash, not a miss', z.rows[0].planned === 0 && /–/.test(zoomHTML()));
ok('but "days moved" still sees everything you did', z.days28 === 1 && movedIn('2026-12-01', '2027-01-08') === 3);

// the restart sheet
fresh('2027-01-01T18:00:00'); S.training.planStart = '2026-11-30';
openRestart();
let sheet = $('sheetRoot').innerHTML;
ok('the sheet offers next Monday (Jan 4) and this week\'s Monday (Dec 28), and a lift-reset chip', SH.kind === 'restart' && /next Monday · Jan 4/.test(sheet) && /Monday Dec 28/.test(sheet) && /Reset lift targets too/.test(sheet));
ok('...and says what stays', /history, packs and logs stay/i.test(sheet));
ok('today is Week 5 now (planStart Nov 30)', planWeek('2027-01-01') === 5 && /Now: week 5/.test(sheet));
S.training.lifts.goblet = { reps: 12, lb: 31 };
ok('restarting on a day that is not a Monday is refused', restartPlan('2027-01-05') === false && S.training.planStart === '2026-11-30');
ok('...and a date before launch', restartPlan('2026-11-23') === false);
ok('restarting on Monday 4 Jan works: plan week 1, lifts untouched by default', restartPlan('2027-01-04') === true && S.training.planStart === '2027-01-04' && planWeek('2027-01-04') === 1 && S.training.lifts.goblet.reps === 12 && SH === null);
openRestart(); rpReset(); ok('the reset chip toggles', RP.reset === true && /aria-pressed="true"/.test($('sheetRoot').innerHTML));
ok('restarting with it on puts the lift targets back to the start', restartPlan('2027-01-11') === true && S.training.lifts.goblet.reps === 10 && S.training.lifts.goblet.lb === 26 && S.training.planStart === '2027-01-11');
fresh('2027-01-04T09:00:00'); S.training.planStart = '2027-01-04'; openRestart();
ok('on a Monday, "restart today" is offered and "this week" is not', /Restart today \(Monday\)/.test($('sheetRoot').innerHTML) && !/Restart this week/.test($('sheetRoot').innerHTML));
ok('the Study lists it', (openStudy(), /openRestart\(\)/.test($('overRoot').innerHTML)));
