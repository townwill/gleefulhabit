// Day totals from Lose It: one entry per day, updated (not added) each time.
const ok = (name, cond) => console.log(name + ':', !!cond);
const fresh = (now) => { localStorage.clear(); _setFakeNow(new Date(now).getTime()); S = blankState(); S.startDate = '2026-10-01'; closeSheet(); OV = null; TAB = 'today'; LT = null; PS = null; };
const D = '2027-01-05', Y = '2027-01-04';
const fill = (p, f, sat, a) => { $('liP').value = p; $('liF').value = f; $('liS').value = sat; $('liA').value = a; return liSave(); };

fresh(D + 'T20:00:00');
openLoseIt();
ok('the sheet opens on today with four fields and a Save button', SH.kind === 'loseit' && LT.dk === D && ['liP', 'liF', 'liS', 'liA'].every(id => $('sheetRoot').innerHTML.includes('id="' + id + '"')) && /Save totals/.test($('sheetRoot').innerHTML));
ok('empty fields are refused', fill('', '', '', '') === false && foodsOn(D).length === 0);
ok('letters are refused', fill('abc', '', '', '') === false && foodsOn(D).length === 0);
ok('saving protein, fiber and sat fat makes ONE entry labelled "From Lose It"', fill('128', '24', '14', '') === true && foodsOn(D).length === 1 && foodsOn(D)[0].label === 'From Lose It' && foodsOn(D)[0].src === 'loseit');
ok('...the totals land on the habit: protein, fiber, sat fat, no sugar', proteinOn(D) === 128 && mealFiberOn(D) === 24 && mealSatFatOn(D) === 14 && sugarOn(D) === 0);
ok('...and the protein tile moves', /128<small>/.test(tileHTML('protein')));

// later the same evening: the totals go up, and it UPDATES
openLoseIt();
ok('reopening shows the saved numbers and says Update', $('sheetRoot').innerHTML.includes('value="128"') && /Update totals/.test($('sheetRoot').innerHTML) && /Remove these totals/.test($('sheetRoot').innerHTML));
ok('saving again replaces the entry instead of adding a second one', fill('151', '26', '15.5', '4') === true && foodsOn(D).length === 1 && proteinOn(D) === 151 && mealFiberOn(D) === 26 && mealSatFatOn(D) === 15.5 && sugarOn(D) === 4);
ok('151 g reaches the 150 g goal', habitState('protein', D).st === 'done');

// unknown is not zero
openLoseIt(); ok('blank fiber and sat fat become unknown, not zero', fill('100', '', '', '') === true && foodsOn(D)[0].fiber === undefined && foodsOn(D)[0].satFat === undefined && macroTotal(D, foodFiber).known === 0 && macroTotal(D, foodSatFat).known === 0);
openLoseIt(); ok('a typed 0 is a real zero', fill('100', '0', '0', '') === true && foodsOn(D)[0].fiber === 0 && macroTotal(D, foodFiber).known === 1);
openLoseIt(); ok('a comma works as a decimal point', fill('99,5', '', '', '') === true && proteinOn(D) === 99.5);

// it sits alongside foods logged in the app
addFood(D, { label: 'Eggs', protein: 12 });
ok('foods logged in the app add on top of the Lose It total', proteinOn(D) === 111.5 && foodsOn(D).length === 2);
ok('the daily total never shows up as a Quick Add or search result', quickChips(20).every(c => c.label !== 'From Lose It') && psResults('lose').length === 0);

// remove
openLoseIt(); liClear();
ok('Remove takes the totals back out and leaves the other foods', foodsOn(D).length === 1 && foodsOn(D)[0].label === 'Eggs' && liEntry(D) === null);

// yesterday: open until noon only
fresh(D + '09:00:00'.replace(/^/, 'T'));
openLoseIt(Y);
ok('before noon, yesterday can be picked and saved', LT.dk === Y && fill('120', '20', '10', '') === true && proteinOn(Y) === 120 && proteinOn(D) === 0);
_setFakeNow(new Date(D + 'T14:00:00').getTime());
openLoseIt(Y);
ok('after noon, yesterday is locked and the sheet falls back to today', LT.dk === D && /disabled/.test($('sheetRoot').innerHTML));
liDay(D); ok('the Today button works', LT.dk === D);

// buttons in the protein chooser and on the Protein page
fresh(D + 'T20:00:00'); openProteinPick();
ok('the Protein tile chooser offers it', /Day totals from Lose It/.test($('sheetRoot').innerHTML) && /openLoseIt\(\)/.test($('sheetRoot').innerHTML));
protDay = D; ok('so does the Protein page', /openLoseIt\(protDay\)/.test(proteinOverHTML()));
