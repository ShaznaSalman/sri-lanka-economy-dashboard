# Build the dashboard in Power BI

Time: about 3–4 hours the first time. Do it in stages; save after every page.

## 0. Install Power BI Desktop (free)

Microsoft Store → **Power BI Desktop**, or in PowerShell:

```powershell
winget install --id 9NTXR16HNW1T --source msstore
```

You don't need to sign in to build or save a `.pbix` file.

## 1. Load the data model

1. **Home → Get data → Text/CSV**. Load these four files from `data/model/` one at a time:
   `fact_indicator.csv`, `dim_country.csv`, `dim_indicator.csv`, `dim_year.csv`.
   Click **Load** (not Transform) for each.
2. **Model view** (third icon on the left). Power BI may have guessed relationships. Make sure there are exactly these three, all **many-to-one, single direction**, from the fact table to each dimension:

   | From (many) | To (one) |
   |---|---|
   | `fact_indicator[country_code]` | `dim_country[country_code]` |
   | `fact_indicator[indicator_code]` | `dim_indicator[indicator_code]` |
   | `fact_indicator[year]` | `dim_year[year]` |

   This is a **star schema**: one fact table of numbers in the middle, with descriptive tables around it. Interviewers often ask about this, so be ready to explain it.
3. Tidy the model:
   - In `fact_indicator`, hide `country_code`, `indicator_code` and `year` (right-click → Hide in report view). People should filter using the dimension tables instead.
   - `dim_year[year]`: in Column tools, set **Data type = Whole number** and **Summarization = Don't summarize**.
   - `dim_year[period]`: already sorts correctly because the names start with 1., 2., 3. …
4. **View → Themes → Browse for themes** → choose `powerbi/theme.json`.

## 2. Add the measures

1. **Modeling → New table**, type `_Measures = { BLANK() }` and press Enter.
2. Select `_Measures`, then **Modeling → New measure** for each measure in `powerbi/measures.dax`. Copy one measure at a time, from its name down to the end of its formula.
3. Once the measures exist, delete the `Value` *column* of `_Measures` (the blank one). The table icon changes to a calculator.
4. Formats (Measure tools ribbon): `Rupee value lost since 2021 %` → Percentage, 0 decimals. All the others → Decimal, 1 decimal place.

Read each measure's comment. Being able to explain why `Value` uses `AVERAGE` and `HASONEVALUE`, or how `Worst year` handles indicators where lower is better, makes a good interview answer.

## 3. Page 1: Overview

Canvas: **Format → Canvas settings → 16:9 (1280 × 720)**.

```
┌──────────────────────────────────────────────────────────────────────┐
│ Sri Lanka's economy: crisis and recovery, 2000–2025       [source]  │
├────────────┬────────────┬────────────┬────────────┬─────────────────┤
│ GDP growth │ Inflation  │ Reserves   │ Rupee lost │ Youth           │
│  5.0%      │  −4.8%     │  2.9 mo    │  34%       │ unemployment 19%│
├────────────┴────────────┴──────────┬─┴────────────┴─────────────────┤
│ GDP growth, Sri Lanka, by year     │ Average growth by period       │
│ (line + zero line)                 │ (bar chart)                    │
├────────────────────────────────────┴────────────────────────────────┤
│ Three key findings (text box)                                       │
└──────────────────────────────────────────────────────────────────────┘
```

1. **Title**: Insert → Text box. Title in 20pt; subtitle "Source: World Bank WDI (CC BY 4.0) · built by Shazna Salman" in 10pt grey.
2. **Five KPI cards** (Card visual, or the newer "Card (new)"), one each for `GDP growth (latest)`, `Inflation (latest)`, `Reserves in months (latest)`, `Rupee value lost since 2021 %` and `Youth unemployment (latest)`. Rename each field in the visual to a plain label (double-click the field in the Fields well).
3. **Line chart**: X-axis `dim_year[year]`, Y-axis `Value`.
   - Filters pane → *Filters on this visual*: `dim_country[country]` = Sri Lanka, `dim_indicator[indicator]` = GDP growth.
   - X-axis → Type = **Categorical** (avoids "2,000"-style labels).
   - Analytics pane → **Constant line** at 0. Recessions then show as dips below the line.
   - Title: "GDP growth, % per year".
4. **Bar chart**: Y-axis `dim_year[period]`, X-axis `Value`, with the same two visual filters. Title: "Average GDP growth by period, %". Turn on data labels.
5. **Text box: key findings** (the numbers come from the data):
   - *In 2022 Sri Lanka was the only one of six South Asian economies to shrink (−7.3%), while its neighbours grew 4.8–13.8%.*
   - *Inflation hit 49.7%, the highest of any of these countries in any year since 2000. Reserves fell to about 1 month of imports.*
   - *Recovery: growth of about 5% in 2024–25, and GDP per capita at a record US$5,002 in 2025. One in five young people is still unemployed.*

## 4. Page 2: The 2022 crisis

1. **Line chart with small multiples**: X `dim_year[year]`, Y `Value`, **Small multiples** `dim_indicator[indicator]`.
   - Visual filters: country = Sri Lanka; indicator = GDP growth, Inflation, Exchange rate, Reserves in months of imports, Remittances received, External debt; year 2015 to 2025 (Advanced filtering: greater than or equal to 2015).
   - Format → Small multiples → Layout: 3 columns × 2 rows. **Y-axis → Scale to fit each multiple: On** (each indicator has different units).
   - Title: "Six signs of the crisis (Sri Lanka, 2015–2025)".
2. **Matrix** beside or below it, for anyone who prefers numbers: rows `dim_indicator[indicator]`, columns `dim_year[year]` (filtered to 2019–2025), values `Value`. Add conditional formatting → background colour → gradient, using **only** the Inflation row (or skip the colour). A table view also makes the page accessible.
3. Text box with one line per indicator explaining what happened. Say what you see, for example: "Reserves fell from 3.4 months of imports in 2019 to 1.1 in 2022, so imports of fuel and medicine could not be paid for."

## 5. Page 3: Sri Lanka vs neighbours (the interactive page)

1. **Slicer** on `dim_indicator[indicator]`, set to a dropdown and **single select** (Format → Slicer settings → Selection → Single select on). Default: Inflation.
2. **Slicer** on `dim_year[year]`, dropdown, single select. Default: 2022.
3. **Line chart**: X `dim_year[year]`, Y `Value`, Legend `dim_country[country]`.
   - Format → Lines → apply settings to **Sri Lanka**: stroke width 3. Leave the neighbours at 2px.
   - Title → fx → Field value → `Title trend` (the title changes with the indicator slicer).
   - **Format → Edit interactions**: select the *year* slicer, then click the **None** icon on this line chart, so the trend always shows every year.
4. **Bar chart**: Y `dim_country[country]`, X `Value`, sorted descending. Data labels on. Title → fx → `Title ranking`. Highlight Sri Lanka: Bars → Colour → **fx** → Format style **Field value** → `Bar colour`. Sri Lanka turns blue and the neighbours grey, so the eye goes straight to it.
5. **Cards**: `Rank (1 = best)` with a visual filter of country = Sri Lanka (label: "Sri Lanka's rank of 6"), `Gap vs neighbours` (label: "Sri Lanka minus neighbour average"), and `Card note`.

> Why a single-select indicator slicer? `Value` returns blank when more than one indicator is in context, because averaging inflation with GDP would be meaningless. The single-select slicer guarantees exactly one.

## 6. Page 4: Jobs and young people

1. **Line chart**: X year, Y `Sri Lanka value` **and** `Neighbour average` (two measures), visual filter indicator = Youth unemployment. Title: "Youth unemployment, % of 15–24 labour force".
2. **Bar chart**: countries by `Value` for youth unemployment, year 2025.
3. **Text box** linking it to your research: "This is why my final-year research models how long IT graduates in Sri Lanka take to find their first job. Youth unemployment has been around 18–25% for most of the period."

## 7. Polish (this is what makes it look professional)

- **Tooltips**: on the line charts, add `dim_year[period]` to Tooltips so hovering shows which period a year belongs to.
- **Navigation**: Insert → Buttons → Navigator → **Page navigator** at the top of each page.
- **Consistency**: the same title size on every visual, aligned edges (Format → Align), and 16px gaps.
- **Alt text**: every visual → General → Alt text, describing what it shows.
- Turn off "Visual header" icons on cards (Format → Header icons) so they look clean in screenshots.
- Check every page with the Sri Lanka focus: it should be blue everywhere.

## 8. Save and share

1. Save as `powerbi/sri-lanka-economy.pbix`.
2. **File → Export → Export to PDF** → save as `docs/sri-lanka-economy-dashboard.pdf`.
3. Take a screenshot of each page (Win + Shift + S) and save them as `docs/page-1-overview.png` … `docs/page-4-jobs.png`. The README shows these.
4. *Publishing a public link*: "Publish to web" needs a work or school Microsoft account. With a personal account, share the PDF, the screenshots and the `.pbix` on GitHub instead. The Tableau Public version provides the live link.

## Refreshing the data

Run `python scripts/fetch_worldbank.py`, then in Power BI click **Home → Refresh**. The KPI measures pick up the newest year automatically.
