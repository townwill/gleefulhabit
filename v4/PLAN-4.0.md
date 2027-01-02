# GleefulHabit 4.0: plan (not built yet)

Status: **plan for Will to approve.** Nothing in `v4/` runs yet except a picture mockup (`mockup/index.html`, screenshot `mockup/today-and-trends.png`). v1, v2 and v3 stay live and untouched, like every earlier rebuild.

## The idea in one line
3.0 is a place you *type things in*. 4.0 is a place you *look* and *tick*: Apple Health and Lose It already know your sleep, workouts, food and weight, so the app pulls that in and you only add what nobody else knows.

## What changes

**1. Data comes in, you don't type it.**
- One iPhone Shortcut, "Health to GleefulHabit", copies a text payload; one tap in the app pastes it (same bridge as 3.0's Import from Health, which already works). 4.0 extends the payload: sleep, workouts (with average heart rate), **weight**, and **daily food totals** (protein, fiber, sat fat, added sugar), if Lose It writes those to Health.
- Every value remembers its source (`health`, `loseit`, `you`) and the tile shows a small badge. Health wins over a typed value for the same day, and you can still edit anything.
- A **Sync** pill on Today ("Synced 8:12 pm · Sync now") is the main control. If it is over a day old it turns amber.
- The manual entry screens stay as a fallback (phone locked, shortcut broken) but move out of the way.

**2. Today is a glance, not a form.** Four tiles (Workout, Protein, Wind down, Sleep), each a progress ring with one big number, the source badge and one line of context. No scrolling at 390x844 and 390x760 (same rule as now). Tapping a tile opens its detail. Wind down is the one with no data source, so it is the one true checkbox.

**3. Trends become a tab.** Week / Month / 3 months. Sleep against the goal line, workouts per week against the plan, protein against goal, weight. This replaces "Is it working?" and the zoom-out card, using the same derived numbers.

**4. Look: modern and calm.** Out: wood, leather, brass rivets, Cinzel. In: system font (SF), big rounded numbers, white cards on a soft grey background, frosted tab bar, one accent colour per habit (coral, green, violet, blue), spring animations, real dark mode, respects reduced motion. Warmth moves into the wording (welcome-backs, notes) instead of the textures. Still "inspired by" only, no borrowed brand assets.

**5. Tabs: Today / Trends / Plan / Rewards.** Plan merges the Workout tab (today's session, lifts, rest timer) with the 2027 goals tab. Sleep's "Her night" question and the Sunday check-in move into Plan. The Study menu (Backup, Pantry, Restart plan, Sick day, theme) becomes Settings behind the profile button.

## What stays the same
Single file, no backend, localStorage. `APP_VERSION` on every deploy. `migrateState()` shared by load and import. The four habits, the training plan and progression rules, packs (one per workout day plus the weekly bonus, Colton hands them out), 2027 milestones, pause/sick-day/welcome-back rules, the pantry and Meal Check (as Protein detail), the API key in raw `gh_ai_key`, photos never stored.

## State and migration
- New key **`gh4`** (`schema: 4`). First open with no `gh4` copies the 3.0 save from `gh3` once; never writes `gh3` (same pattern 3.0 used for 2.0). A 3.0 backup file imports too.
- New fields: `src` on sleep/workout/food/weight entries, `S.sync` `{lastAt, lastCount}`. Everything else keeps its 3.0 shape, so the existing migration and the suites port almost as-is.

## Build order (each step shippable and tested)
1. Design system + Today + tab bar (light and dark). **You approve the look here before more is built.**
2. Sync: port Import from Health, extend the payload (weight, food totals), source badges, Sync pill, stale warning.
3. Trends tab.
4. Plan tab (workout session + goals) and Rewards.
5. Settings, migration from `gh3`, backup, tests (harness + Playwright at 390x844/760/667), docs, ship at `/v4/`.

## Honest limits
- A web app cannot read HealthKit or run in the background. The paste step (Shortcut, then one tap) is the price of staying a single-file web app.
- The only way to remove it is a real native iPhone app (Swift, HealthKit, Xcode, a paid Apple developer account, TestFlight). That would replace the whole approach rather than improve it, so I'd only consider it if the paste step turns out to be a daily annoyance.
- Health data is locked while the phone is locked, so the Shortcut has to be run by tap, not left to a timer.

## Decisions for Will
1. **Look:** light-first like the mockup, or dark-first? Keep the old lodge look as an optional "Lamps" skin, or drop it completely?
2. **Lifts:** no other app tracks the six kettlebell/dumbbell lifts, so the set ticks and auto-progression stay in the app. OK, or should weights become just "Apple Fitness says you lifted"?
3. **Tabs:** Today / Trends / Plan / Rewards fine?
4. **Colton's packs:** keep exactly as they are (derived from workouts), yes?
5. **Wind down:** stays a manual tap (nothing to read it from), or should bedtime from Health count as the wind-down?


## Decision update (2027-01-02)
Theme chosen: **Lodge Modern** in light, **Midnight** in dark, following the phone's setting. Step 1 (look + new Today) is built in `v4/index.html`.
