# Sri Lanka's economy: crisis and recovery, 2000–2025

An interactive dashboard, built in **Power BI** and **Tableau Public**, on how Sri Lanka's economy went from post-war growth to the 2022 default and back, compared with five South Asian neighbours.

**Live dashboard (Tableau Public):** _link coming soon_ · **Power BI:** [`powerbi/sri-lanka-economy.pbix`](powerbi/) · [PDF export](docs/)

<!-- After building: add docs/page-1-overview.png etc. here -->

## The questions

1. How deep was the 2022 crisis compared with Sri Lanka's own history, and with its neighbours?
2. Which warning signs showed up first: reserves, the rupee, inflation or remittances?
3. How far has the economy recovered, and what hasn't recovered yet, especially for young people?

## Key findings

- **The only economy that shrank.** In 2022 Sri Lanka's GDP fell 7.3%. Every neighbour grew, by 4.8% (Pakistan) to 13.8% (Maldives).
- **Record inflation.** Prices rose 49.7% in 2022, the highest annual inflation of any of the six countries in any year since 2000. The rupee fell from 199 to 323 per US dollar.
- **The warning sign came first in reserves.** Reserves dropped from 3.4 months of imports in 2019 to 1.6 in 2021, the year before the April 2022 default, and then to 1.1. Remittances fell 31% between 2021 and 2022.
- **Recovery is real.** Growth was about 5% in 2024 and 2025. GDP per capita reached US$5,002 in 2025, above its 2018 level (US$4,359). Remittances more than doubled from their 2022 low, to US$8.3 billion.
- **But not for young people.** Youth unemployment is still 18.6%, about 1 in 5 young people in the labour force, and the second highest of the six countries after Nepal (Bangladesh and Pakistan are under 10%).

_Figures are the World Bank's as published. The latest year can be revised, and 2025 inflation (−4.8%) is negative because prices fell that year._

## Data

| | |
|---|---|
| **Source** | World Bank, World Development Indicators via the public API (CC BY 4.0) |
| **Coverage** | Sri Lanka, India, Bangladesh, Pakistan, Nepal, Maldives · 2000–2025 · 11 indicators · 1,694 values |
| **Indicators** | GDP growth, GDP per capita, inflation, exchange rate, reserves (US$ and months of imports), remittances, external debt, exports (% of GDP), unemployment, youth unemployment |
| **Refresh** | `python scripts/fetch_worldbank.py` (standard library only, with retries) |

### Data model (star schema)

```
                dim_country (6)
                     │
dim_indicator (11) ──┼── fact_indicator (1,694 rows: country, indicator, year, value)
                     │
                 dim_year (26, with period labels)
```

The fact table is in **long format** (one row per country, indicator and year), so one chart can switch between indicators with a slicer or parameter. `dim_indicator.better_when` records whether a higher value is good or bad. That lets one ranking measure work correctly for both GDP growth and inflation. `wide_country_year.csv` is also provided for quick exploration.

## How it was built

| Step | Tools |
|---|---|
| Extract | Python (`urllib`), World Bank API v2, raw JSON kept in `data/raw/` |
| Transform | Python: unit scaling (US$ → billions), period labels, star schema |
| Model | Power BI relationships · Tableau relationships |
| Measures | DAX: context-safe base measure, latest-year KPIs, worst-year lookup, direction-aware ranking, dynamic titles ([`powerbi/measures.dax`](powerbi/measures.dax)) |
| Visualise | Power BI (4 pages) and Tableau Public (dashboard + story) |

Design choices: Sri Lanka is highlighted in blue and the neighbours in grey, so the eye goes straight to the story. Every line chart has a single axis. Small multiples use independent scales because the indicators have different units, and each page also has a table view.

## Repository

```
scripts/fetch_worldbank.py    extract + transform
data/raw/                     API responses, untouched
data/model/                   star schema CSVs used by both tools
powerbi/                      theme.json, measures.dax, build guide, .pbix
tableau/                      build guide
docs/                         screenshots and PDF export
```

Rebuild it yourself: [Power BI guide](powerbi/BUILD-POWERBI.md) · [Tableau guide](tableau/BUILD-TABLEAU.md)

---

Built by **Shazna Salman** · [Portfolio](https://shaznasalman.github.io) · [GitHub](https://github.com/ShaznaSalman)
