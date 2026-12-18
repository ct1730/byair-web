# byAir — flight details web app

A single-file mobile UI clone of the byAir flight-details screen (Bangkok DMK → Surat Thani URT, SL746).

Open `index.html` — no build step, no dependencies.

## Features
- Live clock-driven check-in countdown + progress bar (closes 16:00 on departure day)
- "I've checked in" toggle with undo (saved in localStorage)
- Flight timeline with live "in 2h 25m" countdowns, gate / terminal badges
- Notification preferences bottom sheet
- "byAir Predict" delay prediction unlock
- Details accordion

## Dev hooks
`?selftest=1` runs the logic assertions, `?diag=1` reports viewport/overflow, `?act=1` drives the UI interactions,
`?now=HH:MM` pins the clock time-of-day for deterministic screenshots.
