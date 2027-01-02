# What the Shortcut needs to send (GleefulHabit import format)

The Shortcut reads Health, builds lines of plain text, and copies them to the clipboard. The app pastes them, shows a preview with ticks, and saves only when you tap Import. The Shortcut does no maths; the app does the sums.

Fields are split by `|`. Dates are local time, `yyyy-MM-dd'T'HH:mm` (example `2027-01-02T23:10`). The first line `GHH1` and lines starting with `#` are optional.

## 1. Sleep (works today)

One line per sleep sample from the last 8 days:

    sleep|Stage|start|end

- Health type: Sleep Analysis. Action: Find Health Samples, Type = Sleep Analysis, Start Date is in the last 8 days, Sort by Start Date.
- Stage = the sample's Value. Names like Core, Deep, REM, Asleep, Awake, In Bed all work (or the HealthKit numbers 0 to 5). Awake and In Bed are ignored.
- Send every sample, watch and phone both. The app merges overlaps.

## 2. Workouts (works today)

One line per workout from the last 8 days:

    workout|Type|start|end|avgHR|minutes

- Action: Find Workouts, Start Date is in the last 8 days.
- Type = Workout Type (Cycling, Traditional Strength Training, Basketball, Yoga, Walking, Running, HIIT...).
- avgHR = average heart rate (a number, blank if none). minutes = duration in whole minutes.

## 3. Weight (works in 4.0)

    weight|date-time|pounds

- Health type: Body Mass. One line for each sample in the last 8 days (the app uses the latest per day). If the Shortcut only gives kg, send kg and add `|kg`.

## 4. Food day totals (works in 4.0; only if Lose It writes to Health)

Check first: in Health, Browse, Nutrition, is there Protein or Fiber with Lose It as the source? If yes:

    food|date|protein|fiber|satFat|sugar|calories

- One line per day for the last 8 days, each number the day's total in g (calories in kcal). Leave a field blank if Health has no value.
- Health only has total sugar, not added sugar, so the app ignores the sugar and calorie fields (you can leave them blank). Protein, fiber and sat fat go into the day's one "From Lose It" entry, replacing what was there for those fields.
- Only the last 7 days are read, and a day already matching shows "already matches".
- If Lose It does not write to Health, skip this. The app keeps the "Day totals from Lose It" typing sheet.

## How the Shortcut ends

Combine all the lines, one per line, and run Copy to Clipboard. Then show a notification "Copied, open GleefulHabit and tap Sync now". Run it by tapping it, because Health is locked while the phone is locked.

Example of what ends up on the clipboard:

    GHH1
    sleep|Core|2027-01-01T23:10|2027-01-02T01:40
    sleep|Deep|2027-01-02T01:40|2027-01-02T02:30
    sleep|REM|2027-01-02T02:30|2027-01-02T03:20
    sleep|Core|2027-01-02T03:20|2027-01-02T06:40
    workout|Cycling|2027-01-02T08:00|2027-01-02T08:21|121|21
    weight|2027-01-02T07:05|214.6
    food|2027-01-01|152|31|17|22|2180

## 5. Heart rate for Zone 2 (works today in 3.0 and 4.0)

The app needs each workout's start and end (section 2 already sends them) plus heart-rate samples.

- Action: Find Health Samples, Type = Heart Rate, Start Date is in the last 3 days. Repeat with Each, Text: `hr|` Start Date `|` Value. (The Shortcuts export `Heart Rate,Interval,Time` also works as it is.)
- The app only uses the minutes inside a workout. Average, peak and the share of the ride in Zone 2 (107 to 125 bpm) are shown on the Workout tab.
- A ride you logged by hand gets "Heart rate" added on import; nothing else about it changes.

## 6. Shortcuts' own text export also works for sleep

Rows like `1:29,Dec 30, 2026 at 1:30 AM,Dec 30, 2026 at 1:29 AM,Sleep,<uuid>,Core` (Duration, End Date, Start Date, Type, uuid, Value) are read as they are.
