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
- **Live aircraft tracking**: when the aircraft is transmitting ADS-B, the page shows live status ("In air"), altitude, ground speed, heading, age of fix, and moves the plane along the route; sourced from free ADS-B data (OpenSky anonymous states, then adsb.lol as fallback)

## Live data
- `tools/snapshot.py` queries the free ADS-B feeds (no API keys) for the flight callsign and writes `data/live.json`.
- `.github/workflows/live-snapshot.yml` runs it every 10 minutes on GitHub Actions and commits `data/live.json` when it changes.
- The page fetches `data/live.json` (cache-busted) at load and every 60 s. Data older than 30 minutes is ignored, and the UI falls back to the schedule (Scheduled → Departed → Landed) with a "No live signal" pill.
- `data/live.json` holds `callsign`, `fetched_at`, `aircraft` (latest live state or null), `last_known` (last seen aircraft), `status` (`ok` | `no_signal`), `errors`.
- Override for testing: `?livejson=<url>` (e.g. a fixture) and `?now=HH:MM` to pin the clock.

## Dev hooks
`?selftest=1` runs the logic assertions, `?diag=1` reports viewport/overflow, `?act=1` drives the UI interactions,
`?now=HH:MM` pins the clock time-of-day for deterministic screenshots.
