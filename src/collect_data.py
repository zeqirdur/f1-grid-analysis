"""
Data collection – "Does the Grid Decide the Race?"
==================================================
Collects the raw data for the project from three sources and saves it as CSV
files in data/raw/:

  1. Jolpica-F1 API (web API)      -> jolpica_results.csv, jolpica_circuits.csv
  2. Wikipedia (web scraping)      -> wikipedia_circuits.csv
  3. Open-Meteo Historical Weather -> weather.csv
     API (web API)

Run from the project folder:
    pip install -r requirements.txt
    python src/collect_data.py

Runtime: about 5–10 minutes. Steps that are already done are skipped,
so the script can simply be started again after an interruption.
Use  python src/collect_data.py --force  to download everything again.
"""
import sys
import time
from pathlib import Path

import pandas as pd
import requests
from bs4 import BeautifulSoup

SEASONS = range(2000, 2026)          # 2000–2025
RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
FORCE = "--force" in sys.argv

JOLPICA = "https://api.jolpi.ca/ergast/f1"
WIKI_URL = "https://en.wikipedia.org/wiki/List_of_Formula_One_circuits"
METEO = "https://archive-api.open-meteo.com/v1/archive"
HEADERS = {"User-Agent": "ZHAW student project (Data Analytics, F1 grid analysis)"}


def get(url, params=None, pause=0.0, tries=6):
    """GET with retry: waits and tries again on rate limits (HTTP 429) or network errors."""
    for attempt in range(1, tries + 1):
        try:
            r = requests.get(url, params=params, headers=HEADERS, timeout=30)
            if r.status_code == 429:
                wait = 10 * attempt
                print(f"    rate limit reached – waiting {wait} s")
                time.sleep(wait)
                continue
            r.raise_for_status()
            time.sleep(pause)
            return r
        except requests.RequestException as e:
            print(f"    attempt {attempt} failed ({e}) – retrying")
            time.sleep(3 * attempt)
    raise RuntimeError(f"Could not download {url} {params}")


def skip(path):
    if path.exists() and not FORCE:
        print(f"  {path.name} already exists – skipped (use --force to reload)")
        return True
    return False


# --------------------------------------------------------------------------
# 1. Jolpica-F1 API
#    Limits: 4 requests/second, 500 requests/hour -> we pause 0.35 s per request
# --------------------------------------------------------------------------
def collect_jolpica():
    print("\n[1/3] Jolpica-F1 API")
    out = RAW / "jolpica_results.csv"
    if not skip(out):
        rows = []
        for season in SEASONS:
            offset, total = 0, None
            while total is None or offset < total:
                data = get(f"{JOLPICA}/{season}/results.json",
                           {"limit": 100, "offset": offset}, pause=0.35).json()["MRData"]
                total = int(data["total"])
                for race in data["RaceTable"]["Races"]:
                    loc = race["Circuit"]["Location"]
                    for res in race["Results"]:
                        rows.append({
                            "season": int(race["season"]),
                            "round": int(race["round"]),
                            "race_name": race["raceName"],
                            "date": race["date"],
                            "time_utc": race.get("time"),          # missing for some older races
                            "circuit_id": race["Circuit"]["circuitId"],
                            "circuit_name": race["Circuit"]["circuitName"],
                            "circuit_url": race["Circuit"].get("url"),
                            "locality": loc.get("locality"),
                            "country": loc.get("country"),
                            "lat": float(loc["lat"]),
                            "lon": float(loc["long"]),
                            "driver_id": res["Driver"]["driverId"],
                            "driver": f'{res["Driver"]["givenName"]} {res["Driver"]["familyName"]}',
                            "constructor_id": res["Constructor"]["constructorId"],
                            "constructor": res["Constructor"]["name"],
                            "grid": int(res["grid"]),               # 0 = pit-lane start
                            "position": int(res["position"]),
                            "position_text": res["positionText"],  # R = retired, D = disqualified …
                            "points": float(res["points"]),
                            "laps": int(res["laps"]),
                            "status": res["status"],
                        })
                offset += 100
            print(f"  {season}: done ({len(rows)} rows so far)")
        pd.DataFrame(rows).to_csv(out, index=False)
        print(f"  saved {out.name}: {len(rows)} rows")

    out = RAW / "jolpica_circuits.csv"
    if not skip(out):
        data = get(f"{JOLPICA}/circuits.json", {"limit": 100}, pause=0.35).json()["MRData"]
        circuits = [{
            "circuit_id": c["circuitId"], "circuit_name": c["circuitName"], "circuit_url": c.get("url"),
            "locality": c["Location"].get("locality"), "country": c["Location"].get("country"),
            "lat": float(c["Location"]["lat"]), "lon": float(c["Location"]["long"]),
        } for c in data["CircuitTable"]["Circuits"]]
        pd.DataFrame(circuits).to_csv(out, index=False)
        print(f"  saved {out.name}: {len(circuits)} circuits")


# --------------------------------------------------------------------------
# 2. Wikipedia – table "Formula One circuits" (web scraping)
#    Columns used: Circuit (+ link), Type, Direction, Location, Country,
#    Last length used, Turns, Season(s), Grands Prix held
# --------------------------------------------------------------------------
def collect_wikipedia():
    print("\n[2/3] Wikipedia scraping")
    out = RAW / "wikipedia_circuits.csv"
    if skip(out):
        return
    soup = BeautifulSoup(get(WIKI_URL).text, "html.parser")
    table = None
    for t in soup.find_all("table", class_="wikitable"):
        heads = [th.get_text(" ", strip=True).lower() for th in t.find("tr").find_all("th")]
        if "type" in heads and any(h.startswith("circuit") for h in heads):
            table, header = t, heads
            break
    if table is None:
        raise RuntimeError("Circuit table not found – the Wikipedia page layout may have changed.")

    def col(name):
        return next(i for i, h in enumerate(header) if h.startswith(name))

    idx = {k: col(k) for k in ["circuit", "type", "direction", "location", "country", "last length", "turns", "season", "grands prix held"]}
    rows = []
    for tr in table.find_all("tr")[1:]:
        cells = tr.find_all(["td", "th"])
        if len(cells) < len(header):
            continue
        link = cells[idx["circuit"]].find("a")
        text = {k: cells[i].get_text(" ", strip=True) for k, i in idx.items()}
        rows.append({
            "wiki_circuit": text["circuit"],
            "wiki_url": ("https://en.wikipedia.org" + link["href"] if link["href"].startswith("/wiki/") else link["href"])
                        if link and "/wiki/" in link.get("href", "") else None,
            "type": text["type"],
            "direction": text["direction"],
            "location": text["location"],
            "country": text["country"],
            "length_text": text["last length"],
            "turns": text["turns"],
            "seasons": text["season"],
            "gp_held": text["grands prix held"],
        })
    pd.DataFrame(rows).to_csv(out, index=False)
    print(f"  saved {out.name}: {len(rows)} circuits")


# --------------------------------------------------------------------------
# 3. Open-Meteo Historical Weather API – one request per race
#    Hourly precipitation (mm) and temperature (°C) around the race start.
#    models=era5: the same reanalysis (ERA5, ~25 km) for all seasons 2000–2025.
#    Without this parameter Open-Meteo uses "best match", which mixes in ECMWF IFS
#    (9 km) from 2017 on, so the data source would change in the middle of the period.
# --------------------------------------------------------------------------
# The three Las Vegas night races start on Saturday 22:00 / 20:00 local time, i.e. on
# Sunday in UTC. Jolpica's "date" field is not consistent for them (2023 and 2025 give
# the UTC date, 2024 the local date), so the UTC start is set explicitly here.
UTC_START_OVERRIDE = {
    (2023, 21): "2023-11-19 06:00",   # Sat 18 Nov 2023, 22:00 local (UTC-8)
    (2024, 22): "2024-11-24 06:00",   # Sat 23 Nov 2024, 22:00 local (UTC-8)
    (2025, 22): "2025-11-23 04:00",   # Sat 22 Nov 2025, 20:00 local (UTC-8)
}


def collect_weather():
    print("\n[3/3] Open-Meteo weather")
    out = RAW / "weather.csv"
    if skip(out):
        return
    races = (pd.read_csv(RAW / "jolpica_results.csv")
             [["season", "round", "date", "time_utc", "lat", "lon"]].drop_duplicates(["season", "round"]))
    # partial results are saved after every race, so an interrupted run can continue
    part = RAW / "weather_partial.csv"
    rows = pd.read_csv(part).to_dict("records") if part.exists() and not FORCE else []
    done = {(int(x["season"]), int(x["round"])) for x in rows}
    for n, r in enumerate(races.itertuples(), 1):
        if (r.season, r.round) in done:
            continue
        has_time = isinstance(r.time_utc, str) and r.time_utc[:2].isdigit()
        if (r.season, r.round) in UTC_START_OVERRIDE:
            start, tz = pd.Timestamp(UTC_START_OVERRIDE[(r.season, r.round)]), "GMT"
        elif has_time:
            start, tz = pd.Timestamp(f"{r.date} {r.time_utc[:2]}:00"), "GMT"
        else:
            # Older races (2000–2004) have no start time in the API. Races then usually started
            # at 14:00 LOCAL time, so we ask Open-Meteo for local time (timezone=auto).
            start, tz = pd.Timestamp(f"{r.date} 14:00"), "auto"
        # Open-Meteo's hourly precipitation is the sum of the PRECEDING hour: the value at 15:00
        # covers 14:00–15:00. The first two race hours after a 14:00 start are therefore the
        # values at 15:00 and 16:00 -> timestamps in (start, start + 2 h].
        js = get(METEO, {
            "latitude": r.lat, "longitude": r.lon, "models": "era5",
            "start_date": start.strftime("%Y-%m-%d"),
            "end_date": (start + pd.Timedelta(days=1)).strftime("%Y-%m-%d"),
            "hourly": "precipitation,temperature_2m", "daily": "precipitation_sum", "timezone": tz,
        }, pause=0.15).json()
        hours = pd.DataFrame(js["hourly"])
        hours["time"] = pd.to_datetime(hours["time"])
        window = hours[(hours["time"] > start) & (hours["time"] <= start + pd.Timedelta(hours=2))]
        assert len(window) == 2, (r.season, r.round)
        rows.append({
            "season": r.season, "round": r.round,
            "start_hour": start.hour, "start_time_zone": "UTC" if tz == "GMT" else "local",
            "start_time_known": has_time,
            "rain_race_mm": round(window["precipitation"].sum(), 2),
            "rain_day_mm": js["daily"]["precipitation_sum"][0],
            "temp_c": round(window["temperature_2m"].mean(), 1),
        })
        pd.DataFrame(rows).to_csv(part, index=False)
        if n % 50 == 0:
            print(f"  {n}/{len(races)} races", flush=True)
    pd.DataFrame(rows).sort_values(["season", "round"]).to_csv(out, index=False)
    part.unlink(missing_ok=True)
    print(f"  saved {out.name}: {len(rows)} races")


if __name__ == "__main__":
    collect_jolpica()
    collect_wikipedia()
    collect_weather()
    print("\nDone. Files in", RAW)
