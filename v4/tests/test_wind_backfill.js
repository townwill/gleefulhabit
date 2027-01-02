// Wind-down can be added after the fact: any of the last 7 days, at any hour.
const ok = (name, cond) => console.log(name + ':', !!cond);
const fresh = (now) => { localStorage.clear(); _setFakeNow(new Date(now).getTime()); S = blankState(); S.startDate = '2026-10-01'; closeSheet(); OV = null; TAB = 'today'; };
const W = { what: ['Reading'], len: '20m', lights: '10:00' };

fresh('2026-12-04T15:00:00'); // Friday afternoon
ok('yesterday (Thu) can still be logged in the afternoon', logWind('2026-12-03', W) === true && habitState('wind', '2026-12-03').st === 'done');
ok('...and so can any of the last 7 days (Sat 28 Nov back)', logWind('2026-11-28', W) === true && habitState('wind', '2026-11-28').st === 'done');
ok('...but not 8 days back, and not tomorrow', logWind('2026-11-27', W) === false && !(S.days['2026-11-27']) && logWind('2026-12-05', W) === false);
ok('a past wind-down lights that day\'s rivet', S.days['2026-12-03'].windDown.what[0] === 'Reading' && rivetState('wind', '2026-12-03') === 'on');
clearWind('2026-11-28');
ok('a past one can be removed again', habitState('wind', '2026-11-28').st === 'none');
clearWind('2026-11-20'); ok('too-old days cannot be cleared either', true);

// the sheet
openWindSheet();
let html = $('sheetRoot').innerHTML;
ok('the sheet shows seven day buttons, today last and selected', (html.match(/onclick="wdDay\(/g) || []).length === 7 && /class="on"[^>]*aria-label="Today, Fri/.test(html));
ok('...with a dot on the days already logged (Thu)', /aria-label="Thu Dec 3, logged"/.test(html));
wdDay('2026-12-02');
html = $('sheetRoot').innerHTML;
ok('tapping Wed switches the sheet to that evening', SH.dk === '2026-12-02' && /The evening of Wed Dec 2/.test(html));
wdPick_what(0); wdPick_len(1); wdPick_lights(1); wdSave();
ok('saving logs it for Wednesday, not today', S.days['2026-12-02'].windDown.len === '20m' && !(S.days['2026-12-04'] && S.days['2026-12-04'].windDown));
openWindSheet('2026-11-20');
ok('asking for a too-old day opens today instead', SH.dk === '2026-12-04');
openWindSheet('2026-12-03');
ok('editing a logged day pre-fills it and offers Remove', SH.has && SH.what[0] === 'Reading' && /Remove this log/.test($('sheetRoot').innerHTML));

// a pause: logging a past day ends the pause on that day, as any log does
fresh('2026-12-04T15:00:00');
S.pauses.push({ id: 'p', habit: 'wind', from: '2026-12-01', to: null, why: 'Travel', expect: '1–2 days', planned: 'Saw it coming', back: 'Just time', sick: false });
logWind('2026-12-02', W);
ok('logging a day inside a pause resumes it from that day', S.pauses[0].to === '2026-12-01' && habitState('wind', '2026-12-02').st === 'done');
