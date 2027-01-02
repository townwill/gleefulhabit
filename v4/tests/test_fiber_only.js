// Fiber-only foods (psyllium powder, mayo, fruit): zero protein is fine when something else is known.
const ok = (name, cond) => console.log(name + ':', !!cond);
const fresh = (now) => { localStorage.clear(); _setFakeNow(new Date(now).getTime()); S = blankState(); S.startDate = '2026-10-01'; closeSheet(); OV = null; TAB = 'today'; PS = null; };
const D = '2027-01-04';

fresh(D + 'T12:00:00');
const fp = S.pantry.find(p => p.id === 'p-psyllium');
ok('a fresh pantry has the Kirkland psyllium powder, numbers off the label', fp && fp.servingLabel === '1 tsp (rounded)' && fp.servingGrams === 5.8 && fp.protein === 0 && fp.fiber === 3 && fp.addedSugar === 0 && fp.satFat === 0);
ok('...found by its nicknames (psyllium, metamucil, fiber powder)', ['psyllium', 'metamucil', 'fiber powder', 'FIBER'].every(q => psResults(q).some(r => r.label.indexOf('Psyllium') >= 0)));
ok('...and it is a pantry row with its fiber showing on the search list', (PS = { view: 'search', q: 'psyllium', list: [], note: '' }, /3 g fiber/.test(psListHTML())));

// the food log
ok('protein 0 with nothing else known is still refused', addFood(D, { label: 'Nothing', protein: 0 }) === false);
ok('zero protein with a known fiber number is a real entry', addFood(D, { label: 'Psyllium', protein: 0, fiber: 3, satFat: 0, src: 'pantry' }) === true && foodsOn(D).length === 1);
ok('...fiber counts, protein stays at 0, and the protein tile is not done', mealFiberOn(D) === 3 && proteinOn(D) === 0 && habitState('protein', D).st === 'none');
ok('mayo (all zeros in the pantry) can be logged too', addFood(D, { label: 'Mayo', protein: 0, sugar: 0, fiber: 0, satFat: 0, src: 'pantry' }) === true);
ok('a zero-protein food with added sugar alone is allowed (a soda)', addFood(D, { label: 'Soda', protein: 0, sugar: 30 }) === true);
ok('a food that carries protein still works as before', addFood(D, { label: 'Eggs', protein: 12 }) === true && proteinOn(D) === 12);

// the search sheet
fresh(D + 'T12:00:00'); openProteinPick(); psOpenSearch(); PS.q = 'psyllium'; PS.list = psResults('psyllium');
psAdd(0);
ok('one tap in the search logs the fiber powder: 3 g fiber, 0 protein', foodsOn(D).length === 1 && foodsOn(D)[0].fiber === 3 && foodsOn(D)[0].protein === 0 && /Added Kirkland Psyllium Fiber/.test(PS.note) && /\+3 g fiber/.test(PS.note));
psAdd(0);
ok('tapping it twice (2 rounded tsp) gives 6 g fiber', mealFiberOn(D) === 6);

// manual add form
fresh(D + 'T12:00:00'); protDay = D;
const set = (l, p, sg, f, sat) => { $('fLabel').value = l; $('fProt').value = p; $('fSugar').value = sg; $('fFiber').value = f; $('fSat').value = sat; };
set('Fiber drink', '', '', '6', ''); manualAdd();
ok('the typed form takes fiber alone with protein left blank', foodsOn(D).length === 1 && foodsOn(D)[0].fiber === 6 && foodsOn(D)[0].protein === 0);
set('', '', '', '', ''); manualAdd();
ok('...but a fully blank form is refused', foodsOn(D).length === 1);

// the edit sheet keeps a fiber-only entry
const id = foodsOn(D)[0].id; openFoodEdit(id);
$('eProt').value = '0'; $('eLabel').value = 'Fiber drink'; $('eSugar').value = '0'; $('eFiber').value = '5'; $('eSat').value = '';
saveFoodEdit();
ok('editing a fiber-only entry (protein 0) saves', foodsOn(D)[0].fiber === 5 && foodsOn(D)[0].protein === 0);
openFoodEdit(id); $('eProt').value = '0'; $('eFiber').value = ''; $('eSat').value = ''; $('eSugar').value = '0'; saveFoodEdit();
ok('...but clearing every number on it is refused', foodsOn(D)[0].fiber === 5);

// scaling from the pantry: 2 tsp of the powder
fresh(D + 'T12:00:00');
const f2 = scaleFactor('2 tsp', S.pantry.find(p => p.id === 'p-psyllium'));
ok('"2 tsp" is two servings of the powder; "11.6 g" is two as well', f2 === 2 && Math.abs(scaleFactor('11.6 g', S.pantry.find(p => p.id === 'p-psyllium')) - 2) < 1e-9 && scaledNums(S.pantry.find(p => p.id === 'p-psyllium'), 2).fiber === 6);

// existing pantries get it once
let m = migrateState({ schema: 3, pantry: [{ id: 'mine', name: 'Oats', servingLabel: '1 cup', protein: 5, addedSugar: 0, fiber: 4, satFat: 1 }] });
ok('an existing pantry gets the powder added once', m.pantry.length === 2 && m.pantry[1].id === 'p-psyllium' && m.ui.fiberAdded === true);
m = migrateState(JSON.parse(JSON.stringify(m)));
ok('...and only once, even after it is deleted', (m.pantry = m.pantry.filter(x => x.id !== 'p-psyllium'), m = migrateState(JSON.parse(JSON.stringify(m))), m.pantry.length === 1));
m = migrateState({ schema: 3, pantry: [] });
ok('a deliberately emptied pantry stays empty', m.pantry.length === 0);
m = migrateState({ schema: 3, pantry: [{ id: 'x', name: 'My psyllium husk', servingLabel: '1 tsp', protein: 0, addedSugar: 0, fiber: 3, satFat: 0 }] });
ok('...and a pantry that already has a psyllium item is left alone', m.pantry.length === 1);
