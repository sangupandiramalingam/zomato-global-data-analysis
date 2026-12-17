# Zomato Global Data Analysis

I started with a simple question. How common was online delivery among the restaurants listed on Zomato?

Across 9,551 listings in 15 countries, **25.7% offered online delivery**. But 90.6% of the listings came from India, so that overall figure mostly reflects one country. Even within India, delivery was available at 38.01% of listings in Gurgaon and 27.21% in New Delhi.

I used SQL to calculate the figures, Excel to compare price bands and Power BI to explore individual markets. There's also a browser dashboard you can try without installing anything.

## Explore the data

### Browser

Download the repository and open [dashboard.html](dashboard.html) with [listings.js](listings.js) in the same folder. Select India, then switch between Gurgaon and New Delhi to compare delivery rates. You can also click a bar to filter the results. **Reset** brings back all 9,551 listings.

### Excel

Open [Zomato.xlsx](Zomato.xlsx) and start on **Markets** for a country overview. On **Prices**, change cell C5 to see how ratings and cost for two vary by price tier in one country. The **Segments** sheet contains 349 combinations of country, city and tier. It stores sums and counts so that a small city doesn't carry the same weight as a large one.

### Power BI

Keep the [powerbi](powerbi/) folder together. Open [Zomato.pbip](powerbi/Zomato.pbip) in a [project-compatible version of Power BI Desktop](https://learn.microsoft.com/power-bi/developer/projects/projects-overview) and select **Refresh** to load the embedded CSV.

Try filtering by India and North Indian cuisine. The expected count is 2,990. Clear both filters to get 9,551. The cost measure stays blank when several countries are selected because the amounts use different currencies.

This is editable PBIP source without a cached model or PBIX file. I checked the report structure and model, but Power BI Desktop was unavailable to verify refresh, DAX calculations or the visuals.

## Reading the numbers

- **Ratings.** The 7,403 rated listings averaged 3.44 out of 5. Treating the 2,148 unrated listings as zero would have pulled the average down.
- **Delivery.** I included all listings, even those without ratings. Of those, 2,451 offered online delivery. The data can't tell us how many orders people placed.
- **Cuisine.** Each listing counts towards its first cuisine only. Nine missing entries appear as Unknown and are excluded from the cuisine rankings.
- **Prices.** I excluded 18 missing costs from the averages. Price tiers are local, and the currency label for the Philippines is uncertain.

## Data source

I rebuilt this analysis using [Shruti Mehta's Zomato Restaurants Data, version 2](https://www.kaggle.com/datasets/shrutimehta/zomato-restaurants-data) (Kaggle, CC0) because I couldn't recover my original workbook or report. It's a historical snapshot. The earlier [16-row practice example](sample/) uses fictional data and is separate from this analysis.

All 9,551 restaurant IDs were unique. I corrected three city encoding errors and standardized the spelling of the Philippines. The cleaned extract leaves out names, addresses and coordinates.

## Run the SQL analysis

Use Python 3.12 with SQLite 3.37 or later. The first two commands use the included extract. The last two are optional and overwrite the dashboard files, so save any manual edits first.

```sh
python run.py
python -m unittest -v
python build_web.py
python build_powerbi.py
```

[analysis.sql](analysis.sql) defines the typed table and five views. The runner writes market, city, cuisine, price and segment summaries to output/. To rebuild the extract first, download the source archive and run `python prepare.py path/to/archive.zip`. The loader checks the original CSV hash and uses the country mapping from Country-Code.xlsx.

### Check the workbook

To cross-check the Excel data, run the SQL and compare output/segments.csv with Segments. An optional [Power Query script](Excel.pq) performs the grouping independently. Create an Excel cell named OutletsPath containing the full path to data/outlets.csv, paste the script into a blank query's Advanced Editor and load to a new sheet. The workbook is a fixed snapshot. For this same version, update only Segments B6:K354 with the sorted 349 data rows and verify Markets C21 and D21. A different dataset needs new ranges and country choices.

## Checks

Five Python tests passed for the main analysis and four passed for the practice example. The main tests cover SQL totals, invalid ratings, duplicates and the data embedded in the Power BI model.

I checked the browser filters, reset button and mobile layout in Chrome. Spreadsheet checks covered formulas, saved values and switching the dropdown to Canada. The optional Power Query script still needs testing in Excel.

All 17 Power BI project and report JSON files passed schema checks. Microsoft's Tabular Object Model library loaded nine columns and six measures.
