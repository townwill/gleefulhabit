// Protein tile: chooser (picture / search), search over pantry + past meals, one-tap add.
const ok = (name, cond) => console.log(name + ':', !!cond);
const fresh = (now) => { localStorage.clear(); _setFakeNow(new Date(now).getTime()); S = blankState(); S.startDate = '2026-10-01'; closeSheet(); OV = null; TAB = 'today'; PS = null; };

fresh('2026-12-02T12:00:00');
openProteinPick();
ok('the chooser opens with Take a picture (camera input) and Search foods', SH.kind === 'psearch' && PS.view === 'pick');
const html = $('sheetRoot').innerHTML;
ok('...the picture button is a file input with capture=environment, and there is a way to type instead', /id="tileSnap" accept="image\/\*" capture="environment"/.test(html) && /Search foods/.test(html) && /Type it in instead/.test(html));
psOpenSearch();
ok('Search foods switches the sheet to a search box', PS.view === 'search' && /id="psQ"/.test($('sheetRoot').innerHTML) && /type="search"/.test($('sheetRoot').innerHTML));
ok('with nothing typed it lists pantry foods (the 13 seeded ones)', psResults('').length > 5 && psResults('').every(r => r.protein >= 0));

// search the pantry
S.pantry = [{ id: 'p1', name: 'Fairlife shake', brand: 'Fairlife', servingLabel: '1 bottle', servingGrams: null, protein: 30, addedSugar: 3, fiber: 0, satFat: 1.5, aliases: ['protein shake'] }, { id: 'p2', name: 'Greek yogurt', brand: 'Oikos', servingLabel: '1 cup', servingGrams: null, protein: 17, addedSugar: 0, fiber: 0, satFat: 0, aliases: [] }];
ok('searching matches name, brand, serving and alias (case-insensitive)', psResults('FAIR').length === 1 && psResults('cup')[0].label === 'Greek yogurt' && psResults('protein shake')[0].label === 'Fairlife shake' && psResults('oikos').length === 1);
ok('a search with no match returns nothing (but the sheet offers to ask Claude)', psResults('zzzz').length === 0 && (PS.q = 'zzzz', /Estimate/.test(psListHTML())));

// past meals
S.days['2026-12-01'] = { workout: null, windDown: null, foods: [{ id: 'a', label: 'Chicken burrito bowl', protein: 42, sugar: 2, fiber: 9, satFat: 4, src: 'manual', at: 1 }, { id: 'b', label: 'Manual entry', protein: 10, sugar: 0, src: 'manual', at: 2 }] };
ok('foods you logged before are searchable, "Manual entry" is not', psResults('burrito').length === 1 && psResults('burrito')[0].sub === 'logged before' && psResults('manual').length === 0);
ok('a pantry food and a past meal of the same name do not appear twice', (S.days['2026-12-01'].foods.push({ id: 'c', label: 'Greek yogurt', protein: 17, sugar: 0, src: 'manual', at: 3 }), psResults('greek yogurt').length === 1 && psResults('greek yogurt')[0].src === 'pantry'));
ok('with nothing typed, recent foods lead', psResults('')[0].src === 'chip');

// one tap adds one serving, with the numbers carried
PS.q = 'fair'; PS.list = psResults('fair');
psAdd(0);
const f = S.days['2026-12-02'].foods[0];
ok('tapping a result logs it for today with protein, sugar, fiber and sat fat', f && f.label === 'Fairlife shake' && f.protein === 30 && f.sugar === 3 && f.fiber === 0 && f.satFat === 1.5 && f.src === 'pantry');
ok('...the habit moves and the sheet says so', proteinOn('2026-12-02') === 30 && /Added Fairlife shake · \+30 g · 30 of 150 g today/.test(PS.note));
PS.list = psResults('burrito'); psAdd(0);
ok('a past meal logs as a chip entry', S.days['2026-12-02'].foods[1].label === 'Chicken burrito bowl' && S.days['2026-12-02'].foods[1].src === 'chip' && proteinOn('2026-12-02') === 72);
psAdd(99);
ok('a stale index does nothing', S.days['2026-12-02'].foods.length === 2);

// Claude fallback
PS.q = 'turkey sandwich'; psAsk();
ok('"Estimate with Claude" closes the sheet and opens Say it on the Protein screen', SH === null && OV === 'protein' && aiMode === 'say');

// guards
fresh('2026-12-02T12:00:00'); let t = null; const _t = toast; toast = m => { t = m; };
S.pauses = []; openProteinPick(); toast = _t;
ok('the chooser opens on a normal day', SH && SH.kind === 'psearch');
closeSheet();
ok('closing the sheet clears it', SH === null);
