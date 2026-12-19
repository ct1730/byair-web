#!/usr/bin/env python3
"""Snapshot live ADS-B state for the tracked flight into data/live.json.

Primary source: OpenSky Network (anonymous, bbox query filtered by callsign).
Fallback:        adsb.lol v2 callsign lookup (no key).
Run by GitHub Actions every ~10 minutes; also runnable locally.
"""
import json, sys, time, urllib.request, urllib.error, datetime, pathlib, os

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "live.json"
CALLSIGN = os.environ.get("BYAIR_CALLSIGN", "TLM746").strip().upper()

# Bounding box covering DMK (13.91,100.61) -> URT (9.13,99.14) with a wide margin
BBOX = {"lamin": 5.0, "lomin": 95.0, "lamax": 17.0, "lomax": 104.0}
UA = {"User-Agent": "byair-web-live-snapshot/1.0"}


def get(url, timeout=25):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def from_opensky():
    url = ("https://opensky-network.org/api/states/all?"
           f"lamin={BBOX['lamin']}&lomin={BBOX['lomin']}&lamax={BBOX['lamax']}&lomax={BBOX['lomax']}")
    d = get(url)
    for s in (d.get("states") or []):
        cs = (s[1] or "").strip().upper()
        if cs == CALLSIGN:
            return {
                "source": "OpenSky Network",
                "icao24": (s[0] or "").strip(),
                "callsign": cs,
                "origin_country": s[2],
                "time_position": s[3],
                "last_contact": s[4],
                "lon": s[5], "lat": s[6],
                "baro_alt_m": s[7], "on_ground": s[8],
                "velocity_mps": s[9], "true_track": s[10],
                "vertical_rate_mps": s[11],
                "geo_alt_m": s[13], "squawk": s[14],
                "spi": s[15], "position_source": s[16],
            }
    return None


def from_adsblol():
    d = get(f"https://api.adsb.lol/v2/callsign/{CALLSIGN}")
    for a in (d.get("ac") or []):
        flight = (a.get("flight") or "").strip().upper()
        if flight and flight != CALLSIGN:
            continue
        alt = a.get("alt_baro")
        on_ground = (alt == "ground")
        return {
            "source": "adsb.lol",
            "icao24": a.get("hex"),
            "callsign": flight or CALLSIGN,
            "origin_country": None,
            "time_position": None,
            "last_contact": d.get("now", 0) // 1000 if d.get("now") else None,
            "lon": a.get("lon"), "lat": a.get("lat"),
            "baro_alt_m": (alt * 0.3048) if isinstance(alt, (int, float)) else None,
            "on_ground": on_ground,
            "velocity_mps": (a.get("gs", 0) * 0.514444) if a.get("gs") is not None else None,
            "true_track": a.get("track"),
            "vertical_rate_mps": (a.get("baro_rate") or 0) * 0.00508 if isinstance(a.get("baro_rate"), (int, float)) else None,
            "geo_alt_m": (a.get("alt_geom") * 0.3048) if isinstance(a.get("alt_geom"), (int, float)) else None,
            "squawk": a.get("squawk"),
            "spi": None, "position_source": 2,
        }
    return None


def main():
    now = int(time.time())
    aircraft = None
    errors = []
    for fn in (from_opensky, from_adsblol):
        try:
            aircraft = fn()
        except Exception as e:  # noqa: BLE001
            errors.append(f"{fn.__name__}: {type(e).__name__}: {str(e)[:120]}")
            aircraft = None
        if aircraft:
            break
    prev = {}
    try:
        prev = json.loads(OUT.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        prev = {}
    last_known = None
    if aircraft:
        last_known = dict(aircraft, seen_at=now)
    elif prev.get("aircraft"):
        last_known = dict(prev["aircraft"], seen_at=prev.get("fetched_at") or 0)
    elif prev.get("last_known"):
        last_known = prev["last_known"]
    status = "ok" if aircraft else "no_signal"
    fetched_at = now
    # Avoid a commit every run while there is nothing to report: keep the old
    # timestamp when the snapshot is unchanged, so the file is byte-identical.
    if (status == "no_signal" and prev.get("status") == "no_signal"
            and prev.get("aircraft") is None and prev.get("last_known") == last_known
            and prev.get("errors") == errors and prev.get("fetched_at")):
        fetched_at = prev["fetched_at"]
    payload = {
        "callsign": CALLSIGN,
        "fetched_at": fetched_at,
        "fetched_at_iso": datetime.datetime.fromtimestamp(fetched_at, datetime.timezone.utc).isoformat(timespec="seconds"),
        "aircraft": aircraft,
        "last_known": last_known,
        "status": status,
        "errors": errors,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(payload)[:600])


if __name__ == "__main__":
    sys.exit(main())
