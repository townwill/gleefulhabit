// Sleep: manual entry, locked days, weekly average, the Sleep habit.
const ok = (name, cond) => console.log(name + ':', !!cond);
const fresh = (now) => { localStorage.clear(); _setFakeNow(new Date(now).getTime()); S = blankState(); S.startDate = '2026-10-01'; closeSheet(); OV = null; TAB = 'sleep'; };

fresh('2026-12-02T08:00:00'); // Wed morning
ok('no entry: the Sleep habit is not done', habitState('sleep', '2026-12-02').st === 'none');
ok('logging last night saves minutes by wake date', setSleep('2026-12-02', 415) === true && S.sleep['2026-12-02'] === 415);
ok('...and ticks the Sleep habit', habitState('sleep', '2026-12-02').st === 'done');
ok('a very short night is still logged (any logged night counts)', setSleep('2026-12-02', 120) === true && habitState('sleep', '2026-12-02').st === 'done');
ok('zero minutes is allowed (never slept)', setSleep('2026-12-02', 0) === true && S.sleep['2026-12-02'] === 0);
ok('impossible values are refused', setSleep('2026-12-02', -5) === false && setSleep('2026-12-02', 99999) === false && setSleep('2026-12-02', 'abc') === false && S.sleep['2026-12-02'] === 0);
ok('minutes are rounded to whole numbers', (setSleep('2026-12-02', 400.6), S.sleep['2026-12-02'] === 401));
ok('yesterday is still editable this morning', setSleep('2026-12-01', 380) === true);
ok('a night from over a week ago is too far back', setSleep('2025-12-02', 380) === false && !('2025-12-02' in S.sleep));
ok('tomorrow is not allowed', setSleep('2026-12-03', 380) === false);
ok('a night can be cleared', clearSleep('2026-12-02') === true && !('2026-12-02' in S.sleep) && habitState('sleep', '2026-12-02').st === 'none');
ok('clearing a night that was never logged does nothing', clearSleep('2026-12-02') === false);
_setFakeNow(new Date('2026-12-02T13:00:00').getTime());
ok('AFTER NOON yesterday is still open (the old noon lock is gone for sleep)', setSleep('2026-12-01', 300) === true && S.sleep['2026-12-01'] === 300);
ok('...and so is any of the last 7 mornings', setSleep('2026-11-26', 410) === true && S.sleep['2026-11-26'] === 410 && canLogSleep('2026-11-26') && !canLogSleep('2026-11-25'));
ok('...but the 8th morning back is closed', setSleep('2026-11-25', 410) === false && clearSleep('2026-11-25') === false);
ok('logging an earlier night ticks that day\'s Sleep habit', habitState('sleep', '2026-12-01').st === 'done');
_setFakeNow(new Date('2026-12-04T12:03:00').getTime());
sleepDay = null;
ok('Friday just after noon: the picker is on last night (today\'s wake date)', sleepTarget() === '2026-12-04');
sleepDaySet('2026-12-03');
ok('...tapping the Wed chip (night of Wed 2 Dec, woke Thu 3 Dec) works even after noon', sleepTarget() === '2026-12-03' && /Night of Wed Dec 2/.test(sleepTabHTML()));
$('slH').value = '6'; $('slM').value = '20'; sleepSave();
ok('...typing 6 and 20 stores it under the morning you woke (Thu), not Friday', S.sleep['2026-12-03'] === 380 && !('2026-12-04' in S.sleep));
ok('the day chips show seven mornings with a dot on the ones logged', (sleepTabHTML().match(/onclick="sleepDaySet\(/g) || []).length === 7 && /<i class="got">/.test(sleepTabHTML()));
sleepDay = null;

// ---- the weekly view: a column is the NIGHT you went to bed ----
fresh('2026-12-06T09:00:00'); // Sunday morning
S.sleep = { '2026-12-01': 360, '2026-12-02': 420, '2026-12-04': 300, '2026-12-06': 480 };    // by wake-up morning
const w = sleepWeek('2026-11-30');
ok('a week lists seven nights, Mon to Sun', w.days.length === 7 && w.days[0].dk === '2026-11-30' && w.days[6].dk === '2026-12-06');
ok('Mon night is the one you woke from on Tuesday, Thu night is logged on Friday', w.days[0].mins === 360 && w.days[1].mins === 420 && w.days[3].mins === 300 && w.days[5].mins === 480);
ok('...and the nights nobody logged are empty', w.days[2].mins === null && w.days[4].mins === null && w.days[6].mins === null);
ok('the average is over the nights that were logged', w.n === 4 && w.avg === 390);
ok('an empty week has no average, not zero', sleepWeek('2026-12-07').avg === null && sleepWeek('2026-12-07').n === 0);
ok('goal is more than 6 hours: 360 min', SLEEP_GOAL_MIN === 360 && fmtHM(390) === '6h 30m' && fmtHM(65) === '1h 05m');

// ---- Friday: last night (Thu) is filed under Thursday, tonight (Fri) is empty ----
fresh('2026-12-04T12:43:00'); // Friday
setSleep('2026-12-04', 420);
const fw = sleepWeek('2026-11-30');
ok('what you log Friday morning is Thursday NIGHT\'s sleep', fw.days[3].dk === '2026-12-03' && fw.days[3].mins === 420 && fw.days[4].dk === '2026-12-04' && fw.days[4].mins === null);
ok('the rivets agree: Thursday lit, Friday (tonight) not yet', rivetState('sleep', '2026-12-03') === 'on' && rivetState('sleep', '2026-12-04') === 'off' && rivetState('sleep', '2026-12-05') === 'fut');
ok('the Today tile still seals and says "7h 00m last night"', /class="ring"/.test(tileHTML('sleep')) && /stroke-dashoffset/.test(tileHTML('sleep')) && /7h 00m last night/.test(tileHTML('sleep')));
sleepDay = null;
const chips = nightsHTML(sleepTarget());
ok('the chips are the seven nights you went to bed, last night (Thu 3) on the right and selected', (chips.match(/sleepDaySet\(/g) || []).length === 7 && /class="on"[^>]*aria-label="Last night, Thu/.test(chips) && chips.lastIndexOf('<b>3</b>') > chips.indexOf('<b>27</b>'));
ok('the heading says Last night while it is today\'s morning', /<h2 class="ph">Last night<\/h2>/.test(sleepTabHTML()));
ok('the chart opens on the week that last night belongs to', (_setFakeNow(new Date('2026-12-07T08:00:00').getTime()), sleepDay = null, SLP.wk = null, sleepTabHTML().includes('This week') && sleepWeek(weekStart(addDays(todayKey(), -1))).wk === '2026-11-30'));
_setFakeNow(new Date('2026-12-04T12:43:00').getTime());

// ---- tab render ----
const html = sleepTabHTML();
ok('the Sleep tab renders, with the picker and the week', /sleep/i.test(html) && html.length > 500);
ok('...with an hours field and a minutes field', /id="slH"/.test(html) && /id="slM"/.test(html));

// ---- Sleep can pause; Protein cannot pause ----
fresh('2026-12-02T10:00:00');
ok('Sleep is pausable, Protein is not', PAUSABLE.includes('sleep') && !PAUSABLE.includes('protein'));

// ---- typing hours and minutes ----
fresh('2026-12-04T12:43:00'); sleepDay = null;
const typed = (h, m) => { $('slH').value = h; $('slM').value = m; return sleepSave(); };
ok('7 hours 30 minutes saves 450', typed('7', '30') === true && S.sleep['2026-12-04'] === 450);
ok('hours alone is fine: "6" = 6h 00m', typed('6', '') === true && S.sleep['2026-12-04'] === 360);
ok('minutes alone is fine: "" and "45" = 45m', typed('', '45') === true && S.sleep['2026-12-04'] === 45);
ok('a decimal hour works: 7.5 = 7h 30m (comma too)', typed('7.5', '') === true && S.sleep['2026-12-04'] === 450 && typed('6,25', '') === true && S.sleep['2026-12-04'] === 375);
ok('both blank asks for the hours and saves nothing', (S.sleep['2026-12-04'] = 100, typed('', '') === false && S.sleep['2026-12-04'] === 100));
ok('nonsense is refused: letters, negative, 17+ hours, 60+ minutes', typed('abc', '') === false && typed('-2', '') === false && typed('17', '') === false && typed('7', '75') === false && S.sleep['2026-12-04'] === 100);
ok('the fields start from the saved night (7h 30m shows 7 and 30)', (S.sleep['2026-12-04'] = 450, /id="slH"[^>]*value="7"/.test(sleepTabHTML()) && /id="slM"[^>]*value="30"/.test(sleepTabHTML())));
ok('...and the tab has no tap grids any more', !/sgrid/.test(sleepTabHTML()));
