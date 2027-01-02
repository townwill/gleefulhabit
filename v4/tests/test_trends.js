// 4.0 step 3: Trends tab is derived from what is logged, unknown is never zero.
const ok = (n, c) => console.log(n + ': ' + !!c);
const fresh = now => { localStorage.clear(); _setFakeNow(new Date(now).getTime()); S = blankState(); closeSheet(); OV = null; TAB = 'trends'; TR = 'week'; };
{
  fresh('2027-01-08T12:00:00');   // Friday
  ok('Trends is one of the tabs', TABS.some(t => t[0] === 'trends') && tabbarHTML().includes('Trends'));
  ok('setTab accepts trends', (setTab('trends'), TAB === 'trends'));
  ok('an empty save renders without error and says so', /Log a few mornings/.test(trendsTabHTML()) && /No food logged/.test(trendsTabHTML()));
  const d0 = trendsData('week');
  ok('a week has 7 days (from the launch date on)', d0.days.length === 7 && d0.sl.length === 7);
  ok('no sleep logged = all unknown, never zero', d0.sl.every(x => x.v === null) && d0.slKnown.length === 0);

  // sleep: filed by wake morning, shown by bedtime night
  S.sleep['2027-01-08'] = 450; S.sleep['2027-01-07'] = 330;
  const d1 = trendsData('week');
  ok('the night of Thu 7 shows the sleep logged on the morning of Fri 8 (7.5 h)', d1.sl.find(x => x.dk === '2027-01-07').v === 7.5);
  ok('the night of Wed 6 shows 5.5 h', d1.sl.find(x => x.dk === '2027-01-06').v === 5.5);
  ok('average only counts logged nights', Math.round(trMean(d1.slKnown)) === 390);
  ok('sleep card shows the average 6h 30m', /6h 30m/.test(trendsTabHTML()));

  // protein: a day with no food is unknown
  S.days['2027-01-07'] = { workout:null, windDown:null, foods:[{ id:'a', label:'x', protein:120, sugar:0, src:'manual', at:1 }] };
  S.days['2027-01-06'] = { workout:null, windDown:null, foods:[{ id:'b', label:'y', protein:160, sugar:0, src:'manual', at:1 }] };
  const d2 = trendsData('week');
  ok('protein is unknown on days with no food', d2.pr.find(x => x.dk === '2027-01-05').v === null && d2.pr.find(x => x.dk === '2027-01-07').v === 120);
  ok('protein average is over logged days only (140 g) and counts goal hits', /140<small>g a day/.test(trendsTabHTML()) && /hit on 1 of 2/.test(trendsTabHTML()));

  // workouts per plan week
  S.days['2027-01-04'] = { workout:{ kind:'workout', what:'Weights', len:'20–40', hard:'Solid', at:1 }, windDown:null, foods:[] };
  S.days['2027-01-06'].workout = { kind:'workout', what:'Bike', len:'20–40', hard:'Solid', at:1 };
  const d3 = trendsData('week'), cw = d3.wk.find(x => x.cur);
  ok('this plan week counts 2 workouts so far', cw && cw.v === 2 && cw.dk === '2027-01-04');
  ok('four weeks are listed for the week range (fewer before launch)', d3.wk.length >= 2 && d3.wk.length <= 4);

  // weight
  S.weight.logs['2027-01-03'] = 216; S.weight.logs['2027-01-08'] = 214.5;
  const html = trendsTabHTML();
  ok('weight shows the latest and the change', /214\.5<small>lbs/.test(html) && /▼ 1\.5 lbs/.test(html));
  ok('a single weigh-in says a second shows direction', (S.weight.logs = { '2027-01-08':214.5 }, /second shows the direction/.test(trendsTabHTML())));

  // weight is always the last 2 weeks, even on the quarter range
  trSetRange('quarter'); S.weight.logs = { '2026-12-20':220, '2027-01-05':214 };
  ok('weight ignores weigh-ins older than 2 weeks, even on 3 months', trendsData('quarter').wpts.length === 14 && trendsData('quarter').wpts.filter(p => p.v != null).length === 1);
  ok('the weight card says last 2 weeks', /last 2 weeks/.test(trendsTabHTML()));
  trSetRange('week'); S.weight.logs = { '2027-01-05':214, '2027-01-08':213 };
  ok('a weigh-in from 3 days ago is on the chart', trendsData('week').wpts.some(p => p.dk === '2027-01-05' && p.v === 214));

  // zone 2
  ok('no Zone 2 card without heart-rate rides', !/>Zone 2</.test(trendsTabHTML()));
  S.days['2027-01-06'].workout.z2 = 61; S.days['2027-01-06'].workout.hr = 116;
  ok('a ride with heart rate adds the Zone 2 card', /Zone 2<\/h3><div class="big">61/.test(trendsTabHTML()));

  // ranges
  trSetRange('month'); ok('month = 30 days (from launch)', trendsData('month').days.length === 30 && TR === 'month');
  trSetRange('quarter'); ok('quarter uses weekly bars', trendsData('quarter').weekly === true && trendsData('quarter').sl.length <= 14);
  trSetRange('nonsense'); ok('a bad range is ignored', TR === 'quarter');
  ok('charts are inline svg with labels', /<svg viewBox="0 0 340 104"/.test(trendsTabHTML()));
  ok('nothing is stored for Trends', !('trends' in S));
}
