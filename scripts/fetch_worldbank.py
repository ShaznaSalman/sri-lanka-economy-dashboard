"""
Fetch Sri Lanka and South Asia indicators from the World Bank API and build a star-schema data model
for Power BI and Tableau.

Run:  python scripts/fetch_worldbank.py
Needs: Python 3.9+ only (standard library). Writes to data/raw and data/model.
Source: World Bank, World Development Indicators (https://data.worldbank.org), CC BY 4.0.
"""
import csv
import json
import time
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW, MODEL = ROOT / "data" / "raw", ROOT / "data" / "model"
FIRST_YEAR, LAST_YEAR = 2000, 2025

COUNTRIES = {  # ISO3: (name, region role)
    "LKA": ("Sri Lanka", "Focus"),
    "IND": ("India", "Neighbour"),
    "BGD": ("Bangladesh", "Neighbour"),
    "PAK": ("Pakistan", "Neighbour"),
    "NPL": ("Nepal", "Neighbour"),
    "MDV": ("Maldives", "Neighbour"),
}

# code: (short name, unit, theme, format, better_when, scale)
# scale divides the raw value so that Power BI shows friendly numbers (e.g. US$ billions)
INDICATORS = {
    "NY.GDP.MKTP.KD.ZG": ("GDP growth", "% per year", "Growth", "0.0", "higher", 1),
    "NY.GDP.PCAP.CD": ("GDP per capita", "US$", "Growth", "#,0", "higher", 1),
    "FP.CPI.TOTL.ZG": ("Inflation", "% per year", "Prices", "0.0", "lower", 1),
    "PA.NUS.FCRF": ("Exchange rate", "local currency per US$", "Prices", "#,0.0", "lower", 1),
    "FI.RES.TOTL.CD": ("Reserves", "US$ billions", "External", "#,0.0", "higher", 1e9),
    "FI.RES.TOTL.MO": ("Reserves in months of imports", "months", "External", "0.0", "higher", 1),
    "BX.TRF.PWKR.CD.DT": ("Remittances received", "US$ billions", "External", "#,0.0", "higher", 1e9),
    "DT.DOD.DECT.CD": ("External debt", "US$ billions", "External", "#,0.0", "lower", 1e9),
    "NE.EXP.GNFS.ZS": ("Exports", "% of GDP", "External", "0.0", "higher", 1),
    "SL.UEM.TOTL.ZS": ("Unemployment", "% of labour force", "Jobs", "0.0", "lower", 1),
    "SL.UEM.1524.ZS": ("Youth unemployment", "% of labour force aged 15-24", "Jobs", "0.0", "lower", 1),
}

# Periods used to tell the story (Sri Lanka's recent economic history)
PERIODS = [
    (2000, 2008, "1. Conflict years"),
    (2009, 2018, "2. Post-war growth"),
    (2019, 2021, "3. Shocks: Easter attacks and COVID-19"),
    (2022, 2022, "4. Crisis and default"),
    (2023, 2025, "5. IMF programme and recovery"),
]


def fetch(indicator: str) -> list:
    url = (f"https://api.worldbank.org/v2/country/{';'.join(COUNTRIES)}/indicator/{indicator}"
           f"?format=json&per_page=1000&date={FIRST_YEAR}:{LAST_YEAR}")
    for attempt in range(4):  # the World Bank API is occasionally slow; retry with back-off
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                payload = json.load(r)
            break
        except (TimeoutError, OSError) as err:
            if attempt == 3:
                raise
            print(f"  retrying after error: {err}")
            time.sleep(3 * (attempt + 1))
    if len(payload) < 2 or payload[1] is None:
        raise RuntimeError(f"No data returned for {indicator}: {payload}")
    (RAW / f"{indicator}.json").write_text(json.dumps(payload, indent=1), encoding="utf-8")
    return payload[1]


def period_for(year: int) -> str:
    return next(name for lo, hi, name in PERIODS if lo <= year <= hi)


def write_csv(path: Path, header: list, rows: list) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"  {path.relative_to(ROOT)}  ({len(rows)} rows)")


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    MODEL.mkdir(parents=True, exist_ok=True)

    facts, latest_year = [], {}
    for code, (name, *_rest) in INDICATORS.items():
        print(f"Fetching {code} ({name})")
        scale = INDICATORS[code][5]
        for rec in fetch(code):
            if rec["value"] is None:
                continue
            iso, year = rec["countryiso3code"], int(rec["date"])
            facts.append([iso, code, year, round(rec["value"] / scale, 4)])
            if iso == "LKA":
                latest_year[code] = max(latest_year.get(code, 0), year)
    facts.sort(key=lambda r: (r[1], r[0], r[2]))

    print("Writing model:")
    write_csv(MODEL / "fact_indicator.csv", ["country_code", "indicator_code", "year", "value"], facts)
    write_csv(MODEL / "dim_country.csv", ["country_code", "country", "role"],
              [[k, v[0], v[1]] for k, v in COUNTRIES.items()])
    write_csv(MODEL / "dim_indicator.csv",
              ["indicator_code", "indicator", "unit", "theme", "format", "better_when", "latest_year_sri_lanka"],
              [[k, v[0], v[1], v[2], v[3], v[4], latest_year.get(k, "")] for k, v in INDICATORS.items()])
    write_csv(MODEL / "dim_year.csv", ["year", "period", "is_crisis_year"],
              [[y, period_for(y), y == 2022] for y in range(FIRST_YEAR, LAST_YEAR + 1)])

    # One wide table (one row per country-year) is easier to start with in Tableau
    names = {k: v[0] for k, v in INDICATORS.items()}
    wide = {}
    for iso, code, year, value in facts:
        wide.setdefault((iso, year), {})[names[code]] = value
    cols = list(names.values())
    write_csv(MODEL / "wide_country_year.csv", ["country_code", "country", "year", "period"] + cols,
              [[iso, COUNTRIES[iso][0], year, period_for(year)] + [vals.get(c, "") for c in cols]
               for (iso, year), vals in sorted(wide.items())])

    (MODEL / "SOURCE.txt").write_text(
        "World Bank, World Development Indicators. Licence: CC BY 4.0.\n"
        f"Fetched {date.today().isoformat()} with scripts/fetch_worldbank.py.\n"
        "US$ amounts are in billions (current US$). Unemployment figures are modelled ILO estimates.\n",
        encoding="utf-8")
    print("Done.")


if __name__ == "__main__":
    main()
