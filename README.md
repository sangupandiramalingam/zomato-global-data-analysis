# Zomato restaurant listings across 15 countries

How do price tiers, ratings and online delivery vary across markets? This analysis uses **9,551 real restaurant listings** from [Shruti Mehta's Zomato Restaurants Data, version 2](https://www.kaggle.com/datasets/shrutimehta/zomato-restaurants-data) (Kaggle, CC0). It is a historical sample. It cannot establish current availability, customer purchases or changes over time.

This is a new extension of my portfolio reconstruction. I could not recover the original workbook or report. The initial 16-row fictional exercise remains isolated in [sample](sample/). None of its records feed the real analysis. AI assisted with data preparation, code, reporting, checks and documentation.

## Explore the results

- **Browser** — Download the repository and open [dashboard.html](dashboard.html) with [listings.js](listings.js) beside it. Filter by country, city, first cuisine or price tier. Select a bar to narrow the results. Reset restores the full sample. No server or network is needed.
- **Excel** — Open [Zomato.xlsx](Zomato.xlsx). Markets compares all countries. On Prices, change the country in C5 to recalculate cost and rating by tier. The Segments table holds 349 country, city and tier combinations. Sums and denominators let Excel recompute weighted totals.
- **Power BI Desktop** — Keep the entire [powerbi](powerbi/) directory together. Open [Zomato.pbip](powerbi/Zomato.pbip) in a recent project-compatible Desktop release and choose **Refresh** to populate the embedded CSV. The import query uses no absolute paths or accounts. Select India, then North Indian, and check for 2,990 listings. Clear filters for 9,551. The page includes country, city and cuisine slicers, four cards, cuisine and price charts and a city table. The DAX cost measure returns blank when multiple countries are in scope. See [Microsoft's project documentation](https://learn.microsoft.com/power-bi/developer/projects/projects-overview).

## Findings

| Question | Result | Interpretation |
|---|---:|---|
| How concentrated is the sample? | India has 8,652 listings (90.6%) | The global average largely reflects India. |
| How many outlets have ratings? | 7,403 of 9,551 | Excluding 2,148 unrated entries gives 3.44 stars out of 5. |
| How common is online delivery? | 2,451 listings (25.7%) | Includes unrated listings in the denominator. |
| What stands out in India? | 2,990 North Indian listings | Each listing contributes its first cuisine only. |
| How do two large cities compare? | Gurgaon 38.01%, New Delhi 27.21% | Delivery coverage differs by 10.80 percentage points in this sample. |

## Reproduce

Python 3.12 with SQLite 3.37 or newer is sufficient. The cleaned extract is included.

```sh
python run.py
python -m unittest -v
python build_web.py
python build_powerbi.py
```

[analysis.sql](analysis.sql) defines the typed table and five views. The runner writes market, city, cuisine, price and segment summaries to output/. The two builders replace their generated assets. Save manual Desktop changes separately before regenerating. To rebuild the extract first, download the source archive and run `python prepare.py path/to/archive.zip`. The loader checks the original CSV hash and uses the country mapping from Country-Code.xlsx.

To cross-check the Excel data, run the SQL and compare output/segments.csv with Segments. An optional [Power Query script](Excel.pq) performs the grouping independently. Create an Excel cell named OutletsPath containing the full path to data/outlets.csv, paste the script into a blank query's Advanced Editor and load to a new sheet. The workbook is a fixed snapshot. For this same version, update only Segments B6:K354 with the sorted 349 data rows and verify Markets C21 and D21. A different dataset needs new ranges and country choices.

## Cleaning and validation

- All 9,551 IDs were distinct. Identical projected duplicates collapse and conflicting IDs fail. Three city encoding errors and the Philippines spelling were normalized. Names, addresses and coordinates were dropped.
- Nine missing cuisines appear as Unknown. The SQL cuisine ranking and browser leaderboard exclude them. Blank and zero ratings and costs are excluded from means. There are 18 missing costs. Votes can legitimately be zero.
- Compare cost for two within one market. The Philippines currency label conflicts with the country mapping. Treat that amount as an unverified local unit. The four price tiers describe local bands.
- Five new Python tests passed, including SQL reconciliation, invalid ratings, duplicate handling and the embedded model data. Four separate legacy tests passed in sample/. Browser filters, reset and mobile width were exercised in Chrome.
- Excel formulas, cached values, dropdown and a switch to Canada were checked with spreadsheet tooling. The optional Power Query script was not executed in Excel.
- All 17 project and report JSON documents passed Microsoft schema checks. Microsoft's Tabular Object Model library loaded 9 columns and 6 measures. Power BI Desktop was unavailable. Refresh, DAX execution and visual interactions still require a Desktop check. The deliverable is editable PBIP source without a PBIX or cached model.
