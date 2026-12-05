# Build the dashboard in Tableau Public

Tableau Public is free and gives you a **live public link** for your CV and portfolio. Build the Power BI version first. This one reuses the same data and story, so it's faster (about 2–3 hours).

## 0. Install

1. Create a free account at public.tableau.com.
2. Download **Tableau Public** (the desktop app) from the same site and sign in.

> Tableau Public saves workbooks **only** to your public profile, and anyone can download the data. That's fine here: it's open World Bank data.

## 1. Connect the data (relationships)

1. **Connect → Text file** → `data/model/fact_indicator.csv`.
2. Drag `dim_country.csv`, `dim_indicator.csv` and `dim_year.csv` from the left onto the canvas next to it. Tableau creates **relationships** (the "noodles"). Click each noodle and check the fields match:
   - `Country Code` = `Country Code`
   - `Indicator Code` = `Indicator Code`
   - `Year` = `Year`
3. In the data pane, change `Year` (in dim_year) to a **Dimension** and **Discrete** if Tableau made it a number, and turn off the default aggregation. Do the same for `Year` in the fact table and hide that copy.

## 2. Parameters and calculated fields

**Parameter `p Indicator`**: Data type String, Allowable values **List** → *Add values from* → `Indicator`. Current value: Inflation. Right-click → **Show parameter**.

**Parameter `p Year`**: Integer, List → *Add values from* → `Year`. Current value: 2022.

Calculated fields (Analysis → Create calculated field):

```
// Selected value
IF [Indicator] = [p Indicator] THEN [Value] END
```

```
// Is Sri Lanka
[Country Code] = "LKA"
```

```
// Sri Lanka value
IF [Country Code] = "LKA" THEN [Value] END
```

```
// Neighbour average
// (aggregate with AVG in the view)
IF [Role] = "Neighbour" THEN [Value] END
```

```
// Rank (1 = best)  -- table calculation, compute using Country
IF ATTR([Better When]) = "lower"
THEN RANK_DENSE(AVG([Selected value]), 'asc')
ELSE RANK_DENSE(AVG([Selected value]), 'desc')
END
```

```
// Title
[p Indicator] + " (" + [Unit] + ")"
```

## 3. Sheets

Name each sheet; the names become tooltips and alt text.

| Sheet | Build |
|---|---|
| **KPI GDP growth** | Filter Indicator = GDP growth, Country = Sri Lanka, Year = 2025. Drag `AVG(Value)` to Text. Format: big number (28pt) with the label "GDP growth 2025, %" underneath. Duplicate the sheet for Inflation (2025), Reserves in months (2024) and Youth unemployment (2025). |
| **Trend** | Columns `Year`, Rows `AVG(Selected value)`, Colour `Is Sri Lanka` (True = `#338CED`, False = `#5A6B88`), Detail `Country`. Size: make the lines thin, and put `Is Sri Lanka` on Size too so Sri Lanka's line is thicker. Label: *Line ends*, showing `Country`. This direct-labels the lines, so no legend is needed. Title: insert the `Title` field. |
| **Ranking** | Rows `Country`, Columns `AVG(Selected value)`, Filter `Year` = use `p Year` (a calculated field `[Year] = [p Year]`, set to True). Sort descending. Colour `Is Sri Lanka`. Labels on. |
| **Crisis** | Columns `Year` (filtered to 2015–2025), Rows `AVG(Sri Lanka value)`, then drag `Indicator` to Rows *in front* to get one small chart per indicator. Filter Indicator to: GDP growth, Inflation, Exchange rate, Reserves in months of imports, Remittances received, External debt. Right-click the axis → Edit axis → **Independent axis ranges**. Add a reference line at 2022 (Analytics → Reference line → Constant). |
| **Youth jobs** | Columns `Year`, Rows `AVG(Sri Lanka value)` and `AVG(Neighbour average)` (dual-line via Measure Values on the same axis, **not** a dual axis). Filter Indicator = Youth unemployment. |

Formatting for every sheet (Format → Workbook): font Segoe UI or Tableau Book; light grid lines; no borders. If you want the dark look of the Power BI version, use the worksheet background `#0D1424` and dashboard background `#070B16`, with text `#DBE7F5`. A light background also looks good on Tableau Public and in print.

## 4. Dashboard

- **Size → Fixed: 1200 × 820** (Automatic layouts often look broken on Tableau Public).
- Top: a text object with the title "Sri Lanka's economy: crisis and recovery, 2000–2025" and the source line.
- Row 1: the four KPI sheets, side by side.
- Row 2: **Trend** (left, wide) and **Ranking** (right). Show the `p Indicator` and `p Year` parameters above them.
- Row 3: **Crisis** small multiples (left) and **Youth jobs** (right).
- Bottom: a text box with the three key findings (see the README).
- **Dashboard → Actions → Add action → Highlight**: source Trend and Ranking, run on hover, target field `Country`. Hovering a country then highlights it in both charts.

Optional second dashboard or **Story** (New Story): one point per page, matching the Power BI pages. *Overview → The 2022 crisis → Neighbours → Young people.*

## 5. Publish

1. **File → Save to Tableau Public As…** → "Sri Lanka economy: crisis and recovery".
2. On your Tableau Public profile, add a description, the source (World Bank WDI, CC BY 4.0) and a link to the GitHub repo.
3. Copy the share link into:
   - the project README (replace the placeholder),
   - your portfolio's project list,
   - your CV, next to the project.
