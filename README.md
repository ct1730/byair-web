# byAir — flight details web app

A single-file mobile UI clone of the byAir flight-details screen (Bangkok DMK → Surat Thani URT, SL746).

Open `index.html` — no build step, no dependencies.

## Features
- Live clock-driven check-in countdown + progress bar (closes 16:00 on departure day)
- "I've checked in" toggle with undo (saved in localStorage)
- Flight timeline with live "in 2h 25m" countdowns, gate / terminal badges
- Notification preferences bottom sheet, wired to real browser notifications while the page is open
- **byAir Predict (estimate)** — transparent, always-visible delay-risk estimate from the forecast at departure time plus schedule factors; each input that moves the number is shown as a chip. Labelled as an estimate, never an airline update
- **Flight timeline** — check-in opens → closes → boarding → departs → lands → at gate, clock-driven and overridden by a live signal
- **Find my plane** — aircraft profile (registration, type, operator, ICAO hex, manufacturer) matched from the live ADS-B signal via the free adsbdb API
- **Destination weather** — temperature, rain chance and gusts at arrival time from Open-Meteo (free, keyless)
- **Share** — copy link/text, WhatsApp and Telegram share buttons
- Details accordion
- **Live aircraft tracking**: when the aircraft is transmitting ADS-B, the page shows live status ("In air"), altitude, ground speed, heading, age of fix, and moves the plane along the route; sourced from free ADS-B data (OpenSky anonymous states, then adsb.lol as fallback)

## Live data
- `tools/snapshot.py` queries the free ADS-B feeds (no API keys) for the flight callsign and writes `data/live.json`.
- `.github/workflows/live-snapshot.yml` runs it every 10 minutes on GitHub Actions and commits `data/live.json` when it changes.
- The page fetches `data/live.json` (cache-busted) at load and every 60 s. Data older than 30 minutes is ignored, and the UI falls back to the schedule (Scheduled → Departed → Landed) with a "No live signal" pill.
- `data/live.json` holds `callsign`, `fetched_at`, `aircraft` (latest live state or null), `last_known` (last seen aircraft), `status` (`ok` | `no_signal`), `errors`.
- Override for testing: `?livejson=<url>` (e.g. a fixture) and `?now=HH:MM` to pin the clock.

- The aircraft profile (`api.adsbdb.com`) and weather (`api.open-meteo.com`) are fetched directly from the page — both are free, keyless and CORS-open — and simply show "—" / "Waiting" when offline.
- Not mimicked (needs paid or scraped data): airport arrivals board, baggage belt, real gate changes, airline check-in, ML-grade prediction, email/calendar import, background push.

## Dev hooks
`?selftest=1` runs the logic assertions, `?diag=1` reports viewport/overflow, `?act=1` drives the UI interactions,
`?now=HH:MM` pins the clock time-of-day for deterministic screenshots.
