// January helpers: lighter version, readiness check, zoom out, "is it working?".
const ok = (name, cond) => console.log(name + ':', !!cond);
const fresh = (now) => { localStorage.clear(); _setFakeNow(new Date(now).getTime()); S = blankState(); closeSheet(); OV = null; TAB = 'workout'; REST = null; };
const seed = (dk, extra) => { S.days[dk] = Object.assign(S.days[dk] || { workout: null, windDown: null, foods: [] }, { workout: Object.assign({ kind: 'workout', what: 'Bike', len: '20–40', hard: 'Solid', at: 1 }, extra || {}) }); };
const sets = (html) => (html.match(/onclick="setToggle\(/g) || []).length;

// ================= Lighter version =================
fresh('2027-01-04T09:00:00'); // Monday, plan week 6
ok('2027-01-04 is a Monday in plan week 6', planFor('2027-01-04').kind === 'strength' && planFor('2027-01-04').week === 6);
ok('a full session has 3 sets of each lift', (startSession('2027-01-04'), sets(sessionHTML(S.training.cur)) === 18 && S.training.cur.light === false));
cancelSession();
ok('the lighter version starts with 2 sets of each lift', startSession('2027-01-04', true) === true && S.training.cur.light === true && sets(sessionHTML(S.training.cur)) === 12);
ok('...and says so', /Lighter weights · week 6/.test(sessionHTML(S.training.cur)) && /0 of 12 sets/.test(sessionHTML(S.training.cur)) && /Finish lighter session · 0\/12/.test(sessionHTML(S.training.cur)));
LIFTS.forEach(l => [0, 1].forEach(i => { S.training.cur.sets[l.id][i] = true; }));
S.training.cur.sets.goblet[2] = true;
ok('a hidden third set never counts', sessionSetsDone(S.training.cur) === 12);
const before = JSON.stringify(S.training.lifts);
let r = finishSession();
ok('finishing a lighter day counts as a workout: habit ticks, a pack is earned', r.ok && habitState('workout', '2027-01-04').st === 'done' && S.days['2027-01-04'].workout.light === true && packsOwed() === 1);
ok('...but targets do not move up (even in week 6, even with every set done)', r.progressed.length === 0 && JSON.stringify(S.training.lifts) === before);
ok('...and the log remembers it was lighter', S.training.log[0].light === true && S.training.log[0].sets === 12);
ok('the Done card says lighter', /Done for today/.test(workoutTabHTML()) && /\(lighter\)/.test(workoutTabHTML()));
ok('a lighter session still counts toward the five planned sessions', plannedDone(weekStart('2027-01-04')) === 1);

fresh('2027-01-04T09:00:00'); startSession('2027-01-04'); LIFTS.forEach(l => [0, 1, 2].forEach(i => { S.training.cur.sets[l.id][i] = true; })); r = finishSession();
ok('a FULL session in week 6 still progresses every lift', r.progressed.length === 6 && S.training.lifts.goblet.reps === 11);

fresh('2027-01-05T18:00:00'); // Tuesday: bike, week 6 target 50
ok('a full ride starts at the week target (50)', (startSession('2027-01-05'), S.training.cur.mins === 50 && !S.training.cur.light));
cancelSession();
ok('the lighter ride starts at 20 minutes', startSession('2027-01-05', true) && S.training.cur.mins === 20 && /Lighter ride/.test(sessionHTML(S.training.cur)) && /20 minutes is plenty/.test(sessionHTML(S.training.cur)));
$('bikeMin').value = '20'; onFinishSession();
ok('...and logs 20 minutes, flagged lighter', S.days['2027-01-05'].workout.mins === 20 && S.days['2027-01-05'].workout.light === true && habitState('workout', '2027-01-05').st === 'done');

// sanitising
let t = cleanTraining({ cur: { dk: '2027-01-04', kind: 'strength', light: 1, warm: [], mins: 0, sets: {} }, ready: { dk: '2027-01-04', v: 'tired' }, log: [{ dk: '2027-01-04', kind: 'strength', light: true }] });
ok('a session in progress keeps its lighter flag, the readiness answer and the log flag survive', t.cur.light === true && t.ready.v === 'tired' && t.log[0].light === true);
ok('junk readiness is dropped', cleanTraining({ ready: { dk: 'nope', v: 'tired' } }).ready === null && cleanTraining({ ready: { dk: '2027-01-04', v: 'fine' } }).ready === null && cleanTraining({}).ready === null);
ok('a blank state has no readiness answer', blankState().training.ready === null);

// ================= Readiness =================
fresh('2027-01-04T09:00:00');
ok('nothing entered: full plan', readiness('2027-01-04').level === 'full' && /Nothing says to hold back/.test(readiness('2027-01-04').text));
setReady('tired');
ok('"Tired" says go lighter', S.training.ready.v === 'tired' && readiness('2027-01-04').level === 'light' && /you said tired/.test(readiness('2027-01-04').text));
setReady('tired');
ok('tapping the same answer again clears it', S.training.ready === null);
setReady('wrecked');
ok('"Wrecked" on its own is still a lighter day', readiness('2027-01-04').level === 'light');
S.sleep['2027-01-04'] = 230;
ok('Wrecked plus under 4 hours of sleep says take the day off', readiness('2027-01-04').level === 'rest' && /only 3h 50m of sleep/.test(readiness('2027-01-04').text) && /10-minute walk/.test(readiness('2027-01-04').text));
S.training.ready = null; S.sleep['2027-01-04'] = 200;
ok('3h 20m of sleep alone is a lighter day', readiness('2027-01-04').level === 'light');
S.goals.nights['2027-01-04'] = 'stuck';
ok('...plus a broken night with her is a rest day', readiness('2027-01-04').level === 'rest');
delete S.goals.nights['2027-01-04']; S.sleep['2027-01-04'] = 300;
ok('5 hours of sleep is a lighter day...', readiness('2027-01-04').level === 'light');
setReady('good');
ok('...unless you say Good: then it is the full plan', readiness('2027-01-04').level === 'full' && /feel good/.test(readiness('2027-01-04').text));
S.sleep['2027-01-04'] = 420; S.training.ready = null;
ok('a full night of sleep changes nothing', readiness('2027-01-04').level === 'full');
S.training.ready = { dk: '2027-01-03', v: 'wrecked' };
ok('yesterday\'s answer is ignored today', readiness('2027-01-04').level === 'full' && readiness('2027-01-04').r === null);

// the Workout tab
S.training.ready = null; S.sleep['2027-01-04'] = 200; // 3h 20m
let h = workoutTabHTML();
ok('Monday shows the feeling check and the suggestion', /How are you feeling\?/.test(h) && /Go lighter/.test(h));
ok('the lighter button leads and is the big one', h.indexOf('onStartSession(true)') < h.indexOf('onStartSession()') && /class="btn primary big" onclick="onStartSession\(true\)"/.test(h));
S.training.ready = { dk: '2027-01-04', v: 'wrecked' };
h = workoutTabHTML();
ok('when rest is suggested, "Take today off" leads', /Take today off/.test(h) && h.indexOf('onTakeRest') < h.indexOf('onStartSession(true)'));
onTakeRest();
ok('taking the day off logs a rest day: no pack, but the habit is not a miss', habitState('workout', '2027-01-04').st === 'rest' && packsOwed() === 0);
ok('the feeling check is gone once the day is settled', !/How are you feeling\?/.test(workoutTabHTML()));
fresh('2027-01-07T09:00:00'); // Thursday: rest day
ok('no feeling check on a planned rest day', !/How are you feeling\?/.test(workoutTabHTML()));
fresh('2027-01-04T09:00:00'); seed('2027-01-04');
ok('...or after the workout is done', !/How are you feeling\?/.test(workoutTabHTML()));

// ================= Zoom out =================
fresh('2027-01-06T12:00:00'); // Wednesday
['2026-12-07', '2026-12-08', '2026-12-09', '2026-12-11', '2026-12-13'].forEach(d => seed(d));          // a perfect week
['2026-12-14', '2026-12-15', '2026-12-16'].forEach(d => seed(d));                                        // 3 of 5
['2026-12-28', '2026-12-29', '2027-01-04'].forEach(d => seed(d));                                        // 2 of 5, then this week so far
let z = zoomData();
ok('four weeks are listed oldest first, ending with this week', z.rows.length === 4 && z.rows[0].wk === '2026-12-14' && z.rows[3].wk === '2027-01-04');
ok('per-week numbers: 3/5, 0/5, 2/5, 1/2 (an unfinished today is not counted as a miss)', z.rows.map(x => x.done + '/' + x.planned).join() === '3/5,0/5,2/5,1/2');
ok('the totals: 6 of 17, against 5 the 4 weeks before', z.done === 6 && z.planned === 17 && z.prevDone === 5);
ok('days moved in the last 28: 8', z.days28 === 8);
ok('yesterday (Tue) was planned and missed', z.missedYesterday === true);
h = zoomHTML();
ok('the card says so in plain words', /6 of 17/.test(h) && /up from 5 the 4 weeks before/.test(h) && /8<\/b> of the last 28 days/.test(h) && /Missed yesterday\? It is one dot in a bigger picture\./.test(h));
ok('the Workout tab carries the card and a link to the numbers', /Zoom out/.test(workoutTabHTML()) && /openProgress\(\)/.test(workoutTabHTML()));
_setFakeNow(new Date('2027-01-11T08:00:00').getTime());
ok('on a Monday it says this week starts blank', zoomData().monday === true && /New week: this one starts blank\./.test(zoomHTML()));
_setFakeNow(new Date('2027-01-21T08:00:00').getTime());
ok('after a quiet stretch it offers the lighter version as a way back in', zoomData().quiet === true && /lighter version counts/.test(zoomHTML()));
fresh('2026-11-30T08:00:00');
ok('before anything has happened the card stays out of the way', zoomHTML() === '');

// ================= Is it working? =================
fresh('2027-01-06T12:00:00');
S.training.lifts.goblet = { reps: 12, lb: 26 }; S.training.lifts.hang = { secs: 25 };
S.training.log = [25, 30, 35, 40].map((m, i) => ({ dk: '2026-12-0' + (i + 1), kind: 'bike', week: 1, mins: m, sets: 0, hit: [], light: false }));
S.weight.logs['2026-12-01'] = 200; S.weight.logs['2027-01-05'] = 196.4;
for (let i = 0; i < 7; i++) S.sleep[addDays('2027-01-06', -i)] = 360;
for (let i = 7; i < 14; i++) S.sleep[addDays('2027-01-06', -i)] = 300;
['2026-12-07', '2026-12-08', '2027-01-04'].forEach(d => seed(d));
const pd = progressData();
ok('lifts: two have gone up since the start', pd.liftsUp === 2 && pd.lifts[0].up === true && /12 reps/.test(pd.lifts[0].to) && pd.lifts[1].up === false);
ok('bike: first 25, recent (last three) 35, best 40', pd.bike.first === 25 && pd.bike.recent === 35 && pd.bike.best === 40 && pd.bike.n === 4);
ok('weight: 200 to 196.4 is down 3.6', pd.weight.change === -3.6 && pd.weight.first === 200 && pd.weight.latest === 196.4);
ok('sleep: 6h a night this week against 5h the week before', pd.sleep.now.avg === 360 && pd.sleep.before.avg === 300 && pd.sleep.now.n === 7);
ok('moving: 3 workout days since launch', pd.total === 3);
openProgress();
h = $('overRoot').innerHTML;
ok('the overlay opens and lists Strength, Bike, Moving, Weight and Sleep', OV === 'progress' && ['Strength', 'Bike', 'Moving', 'Weight', 'Sleep'].every(x => h.includes('<h3>' + x + '</h3>')));
ok('...with the numbers in plain language', /2 of 6<\/b> lifts have gone up/.test(h) && /35 min<\/b> a ride lately, up from 25/.test(h) && /▼ 3\.6 lbs/.test(h) && /6h 00m<\/b> a night/.test(h) && /up from 5h 00m the week before/.test(h) && /you are there/.test(h));
fresh('2027-01-06T12:00:00'); openProgress(); h = $('overRoot').innerHTML;
ok('with nothing logged every section still says something kind', /Targets start going up/.test(h) && /Finish a ride/.test(h) && /Log your weight/.test(h) && /Log a few mornings/.test(h));
ok('the Study lists it', (openStudy(), /openProgress\(\)/.test($('overRoot').innerHTML)));
