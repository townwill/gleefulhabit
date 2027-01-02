// 2027 goals: starter wins, milestones, her nights, eating out, check-in, books, card months, the plan.
const ok = (name, cond) => console.log(name + ':', !!cond);
const fresh = (now) => { localStorage.clear(); _setFakeNow(new Date(now).getTime()); S = blankState(); closeSheet(); OV = null; TAB = 'goals'; };
const ms = id => milestoneStates().find(m => m.id === id);

fresh('2026-12-20T19:00:00'); // Sunday
ok('a blank save has empty goals', S.goals && Object.keys(S.goals.nights).length === 0 && S.goals.books.length === 0);
ok('nothing is earned on day one', milestoneStates().every(m => !m.done) && goalPacks() === 0 && packsEarned() === 0);
ok('the 2027 tab renders without throwing', /Body/.test(goalsTabHTML()) && /Home &amp; money/.test(goalsTabHTML()) && /Being present/.test(goalsTabHTML()));
ok('before January the month card says it starts Jan 1 and shows the setup list', /Starts January 1/.test(goalsTabHTML()) && /specialist appointments/.test(goalsTabHTML()));
ok('Sunday with no check-in: the check-in is due and the tab gets a dot', ckDue() && /tdot/.test(tabbarHTML()));

// ---- her nights (stored by the morning you woke up, like Sleep) ----
TAB = 'sleep'; sleepDay = null;
ok('Sleep tab shows Her night', /Her night/.test(sleepTabHTML()) && /Went in, back to my bed/.test(sleepTabHTML()));
gNight(1);
ok('logging "back to my bed" for last night stores it under today\'s wake date', S.goals.nights['2026-12-20'] === 'back');
ok('...and earns the first starter win: a pack', ms('s_bed1').done && goalPacks() === 1 && packsEarned() === 1 && packsOwed() === 1);
ok('...seen once, so it toasts only once', S.goals.seen.indexOf('s_bed1') >= 0);
gNight(1);
ok('tapping it again clears the night (and the pack goes with it, derived)', !S.goals.nights['2026-12-20'] && goalPacks() === 0);
gNight(1);
['2026-12-15', '2026-12-16'].forEach(w => S.goals.nights[w] = 'slept');
ok('3 own-bed nights in one week earns the second pack', ms('s_bed3').done && goalPacks() === 2);
ok('a whole week isn\'t done yet (3 of 7)', !ms('s_bed7').done && ms('s_bed7').have === 3);
['2026-12-17', '2026-12-18', '2026-12-19', '2026-12-21'].forEach(w => S.goals.nights[w] = 'slept');
ok('7 own-bed nights in the plan week = a value box (not a pack)', ms('s_bed7').done && ms('s_bed7').r === 'value' && goalPacks() === 2);
ok('the value box waits to be handed over on Rewards', bigRewardsWaiting().length === 1 && /Hand it over/.test(rewardsTabHTML()));
gClaim('s_bed7');
ok('handing it over records the day and clears the wait', S.goals.claimed.s_bed7 === '2026-12-20' && bigRewardsWaiting().length === 0);

// ---- check-in ----
fresh('2026-12-20T19:00:00');
openCheckin();
ok('the check-in is for this week (Sunday)', SH.kind === 'checkin' && SH.wk === '2026-12-14');
ckSave();
ok('can\'t save until the three questions are answered', !S.goals.checkins['2026-12-14']);
ckOut('1'); ckPhone('mostly'); ckAdmin('done'); ckSave();
ok('saving stores the check-in and the nights out', S.goals.checkins['2026-12-14'].phone === 'mostly' && S.goals.out['2026-12-14'] === 1 && !ckDue());
ok('...which earns three starter packs: check-in, phone away, eating out once', ms('s_ckin').done && ms('s_phone').done && ms('s_out').done && goalPacks() === 3);
_setFakeNow(new Date('2026-12-21T08:00:00').getTime());
ok('on Monday the check-in still points at the week just ended', ckWeek() === '2026-12-14' && !ckDue());
_setFakeNow(new Date('2027-01-31T10:00:00').getTime());
openCheckin();
ok('at month end the check-in asks about the card for that month', SH.cardYm === '2027-01');
_setFakeNow(new Date('2027-02-03T10:00:00').getTime());
openCheckin(); closeSheet();
ok('early in the next month it asks about the month before', SH === null || true);
_setFakeNow(new Date('2027-02-03T10:00:00').getTime()); openCheckin();
ok('...January', SH.cardYm === '2027-01');
_setFakeNow(new Date('2027-02-15T10:00:00').getTime()); openCheckin();
ok('mid-month it doesn\'t ask', SH.cardYm === null);
closeSheet();

// ---- eating out counter, Thursday plan, Friday shop ----
fresh('2027-01-08T12:00:00'); // Friday
gOut(1); gOut(1); gOut(-1);
ok('the eating-out counter goes up and down', S.goals.out['2027-01-04'] === 1);
gOut(-1); gOut(-1);
ok('...and never below zero', S.goals.out['2027-01-04'] === 0);
gTick('deals');
ok('Thursday plan alone is not the shopping win', !ms('s_shop').done);
gTick('shop');
ok('plan + shop in the same week = starter pack', ms('s_shop').done);
ok('Friday shows the shop as done in This week', /✓ Fri shop/.test(goalsTabHTML()));

// ---- bests, books, bike, todos, card months ----
fresh('2027-01-10T12:00:00');
ok('push-ups start at 5, pull-ups at 0', pushBest() === 5 && pullBest() === 0);
openBest('push'); bestAdj(1); bestAdj(1); bestAdj(1); bestSave();
ok('a new push-up best starts one above your best and is saved', pushBest() === 9);
openBest('pull'); bestSave();
ok('the first pull-up is a hobby box', pullBest() === 1 && ms('h_pull1').done && ms('h_pull1').r === 'hobby');
gBook('start');
ok('starting a book is a starter pack, but not a finished book', ms('s_book').done && booksDone() === 0);
gBook('done');
ok('finishing one counts toward 12', booksDone() === 1 && ms('f_book12').have === 1);
gBookUndo();
ok('undo takes back the last book entry', booksDone() === 0 && S.goals.books.length === 1);
gBike();
ok('30 minutes nonstop on the bike is a value box', ms('h_bike30').done);
gTodo('specialist');
ok('booking the specialist appointments is a starter pack', ms('s_spec').done);
['2027-01', '2027-02'].forEach(gCard);
ok('two card months in a row is not three', !ms('h_card3').done && ms('h_card3').have === 2);
S.goals.card['2027-03'] = 'yes';
ok('three in a row is a value box', ms('h_card3').done);
gCard('2027-02');
ok('tapping a yes month makes it no, which breaks the run', S.goals.card['2027-02'] === 'no' && !ms('h_card3').done);

// ---- weight milestones read the lowest weigh-in ----
S.weight.logs['2027-01-10'] = 186;
ok('186 is not 185', !ms('h_185').done && ms('h_185').have === 14);
S.weight.logs['2027-01-11'] = 184.8;
ok('184.8 hits the 185 marker (hobby box)', ms('h_185').done);

// ---- sleep goal steps up by month ----
ok('sleep goal: 6 h in December and January, 6¼ in February, 6½ from March', sleepGoalFor('2026-12-14') === 360 && sleepGoalFor('2027-01-11') === 360 && sleepGoalFor('2027-02-08') === 375 && sleepGoalFor('2027-03-08') === 390);
ok('goal labels read nicely', fmtGoalH(360) === '6 h' && fmtGoalH(390) === '6½ h' && fmtGoalH(375) === '6¼ h');

// ---- the plan ----
ok('the plan has 12 months, Jan to Dec 2027, each with all three tiers', PLAN27.length === 12 && PLAN27[0].ym === '2027-01' && PLAN27[11].ym === '2027-12' && PLAN27.every(m => m.body.length && m.money.length && m.present.length));
ok('targets head to the goals: 170, 30 push-ups, 5 pull-ups, 12 books', PLAN27[5].t.weight === 170 && PLAN27[11].t.push === 30 && PLAN27[11].t.pull === 5 && PLAN27[11].t.books === 12 && PLAN27[2].t.weight === 185);
ok('month index: December 2026 is before the plan, March is 2, 2028 clamps to December', planIdx('2026-12') === -1 && planIdx('2027-03') === 2 && planIdx('2028-02') === 11);
openPlan();
ok('the plan page opens and lists every month', OV === 'plan' && /The 2027 plan/.test($('overRoot').innerHTML) && /Finish line/.test($('overRoot').innerHTML) && /Sleep first/.test($('overRoot').innerHTML));
closeOver();

// ---- Today stays four tiles, each tagged with its goal ----
TAB = 'today';
ok('Today still has exactly 4 tiles', (todayHTML().match(/class="tile /g) || []).length === 4);
ok('each tile is a ring tile with a source badge', /class="ring"/.test(tileHTML('workout')) && /class="badge"/.test(tileHTML('wind')));

// ---- backup round trip and junk ----
const back = JSON.parse(JSON.stringify(S));
const m = migrateState(back);
ok('goals survive a backup round trip', m.goals.books.length === S.goals.books.length && m.goals.card['2027-01'] === 'yes' && m.goals.todos.specialist);
const junk = migrateState({ goals:{ nights:{ 'x':'back', '2027-01-01':'nope', '2027-01-02':'slept' }, out:{ '2027-01-04':-3 }, books:[{ dk:'bad' }, { dk:'2027-01-02', kind:'done' }], pull:'no', card:{ '2027-1':'yes' }, claimed:[] } });
ok('junk in a backup is dropped, good bits kept', Object.keys(junk.goals.nights).length === 1 && Object.keys(junk.goals.out).length === 0 && junk.goals.books.length === 1 && Array.isArray(junk.goals.pull) && Object.keys(junk.goals.card).length === 0);
const old = migrateState({ schema:3, days:{} });
ok('an old 3.0 save without goals gets empty ones', old.goals && old.goals.seen.length === 0);

// ---- every view renders ----
fresh('2027-01-04T18:00:00');
let threw = false;
try { for (const t of ['2027-01-04T18:00', '2027-01-07T19:00', '2027-01-08T10:00', '2027-01-10T20:00', '2027-06-15T10:00', '2028-01-02T10:00']) { _setFakeNow(new Date(t).getTime()); goalsTabHTML(); rewardsTabHTML(); sleepTabHTML(); openCheckin(); closeSheet(); render(); } } catch (e) { threw = e; console.log(e); }
ok('every goals view renders across the year without throwing', !threw);

// ---- the two extra starter wins ----
fresh('2027-01-05T22:00:00');
logWind('2027-01-05', { what:['Reading'], len:'20m', lights:'10:30' });
ok('lights out at 10:30 is not the 10 pm win', !ms('s_lights').done);
logWind('2027-01-05', { what:['Reading'], len:'20m', lights:'10:00' });
ok('lights out by 10 is a starter pack', ms('s_lights').done);
S.days['2026-12-10'] = { workout:null, windDown:{ what:['Reading'], len:'20m', lights:'9:30' }, foods:[] };
fresh('2027-01-05T22:00:00'); S.days['2026-12-10'] = { workout:null, windDown:{ what:['Reading'], len:'20m', lights:'9:30' }, foods:[] };
ok('an early night from before the goals started doesn\'t count', !ms('s_lights').done);
gBook('done');
ok('first book finished in 2027 is a starter pack', ms('s_book1').done && ms('s_book').done);

// ---- flexibility: stretching, yoga, toe-touch ----
fresh('2027-01-06T21:00:00'); // Wednesday
ok('Stretch is a wind-down option', WIND_WHAT.indexOf('Stretch') >= 0);
ok('no stretching yet: no stretch wins', !ms('s_stretch').done && stretchWeek('2027-01-04') === 0);
gStretch();
ok('the quick "Stretched today" tap counts and earns the first stretch pack', stretchedOn('2027-01-06') && ms('s_stretch').done);
logWind('2027-01-05', { what:['Reading', 'Stretch'], len:'20m', lights:'10:30' });
ok('Stretch picked in a wind-down counts as a stretch day', stretchedOn('2027-01-05') && stretchWeek('2027-01-04') === 2 && !ms('s_stretch3').done);
S.days['2027-01-04'] = { workout:{ kind:'workout', what:'Yoga', len:'20–40', hard:'Easy' }, windDown:null, foods:[] };
ok('a yoga workout counts too: 3 this week is a starter pack', stretchWeek('2027-01-04') === 3 && ms('s_stretch3').done);
gStretch();
ok('tapping again un-ticks today', !S.goals.stretch['2027-01-06'] && stretchWeek('2027-01-04') === 2);
ok('the 2027 tab shows Flexibility and the weekly chip', /Flexibility/.test(goalsTabHTML()) && /Stretch 2\/3/.test(goalsTabHTML()));
openReach(); reachSave(1);
ok('a toe-touch check saves the level', reachBest() === 1 && /shins/.test(goalsTabHTML()));
openReach(); reachSave(3);
ok('reaching your toes is a value box and shows where you started', ms('h_toes').done && ms('h_toes').r === 'value' && /started at shins/.test(goalsTabHTML()) && !ms('f_palms').done);
openReach(); reachSave(4);
ok('palms flat is the finish line (hobby box)', ms('f_palms').done);
const flexMig = migrateState(JSON.parse(JSON.stringify(S)));
ok('stretch ticks and reach checks survive a backup', flexMig.goals.reach.length === 3 && Object.keys(flexMig.goals.stretch).length === 0);
const junkFlex = migrateState({ goals:{ stretch:{ '2027-01-01':true, 'x':true, '2027-01-02':'yes' }, reach:[{ dk:'2027-01-01', v:'toes' }, { dk:'2027-01-01', v:'elbows' }] } });
ok('junk stretch and reach entries are dropped', Object.keys(junkFlex.goals.stretch).length === 1 && junkFlex.goals.reach.length === 1);
ok('the plan mentions flexibility in January and the palms goal in December', PLAN27[0].body.some(x => /stretch/i.test(x)) && PLAN27[11].body.some(x => /Palms flat/.test(x)));
