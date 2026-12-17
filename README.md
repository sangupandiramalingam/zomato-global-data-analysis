# Zomato Global Data Analysis

**New reconstruction with synthetic data.** I could not recover the original dataset, workbook or Power BI report. This exercise uses 16 fictional restaurant listings across four countries. It makes no claims about Zomato or real markets.

The question is how delivery coverage varies by country and how missing ratings affect comparisons. Each outlet has one primary cuisine. Zero means unrated, so it counts toward delivery coverage but drops out of average stars.

## Run the SQL analysis

Use Python 3.12 with its bundled SQLite. No packages or database server are needed.

```sh
python run.py
python -m unittest -v
```

The runner loads [sample.sql](sample.sql) into memory, creates the views in [analysis.sql](analysis.sql) and replaces four CSV exports in `output/`. The exports contain clean listings, market summaries, leading cuisines including ties, and city averages for cities with at least two ratings.

| Synthetic market | Outlets | Rated | Mean stars | Delivery |
|---|---:|---:|---:|---:|
| India | 5 | 4 | 4.20 | 80.0% |
| UAE | 4 | 4 | 4.20 | 50.0% |
| UK | 3 | 2 | 4.40 | 33.3% |
| Australia | 4 | 4 | 4.30 | 25.0% |

The UK has the highest sample average, based on only two ratings. Counting its unrated listing as zero would lower the average to 2.93. This is why the report shows the number rated beside the mean.

## Reproduce in Excel

1. Run the script. In a blank workbook put the absolute path of `output/listings.csv` in a cell and name the cell `ListingsPath` using the Name Box.
2. In Data → Get Data → From Other Sources → Blank Query, open Advanced Editor and paste [Excel.pq](Excel.pq). Close and load the result as a table.
3. Format Delivery share as a percentage with one decimal place. Compare with `markets.csv`, where delivery is expressed in percentage points. Refresh after rerunning the script.

## Build the Power BI page

Import `output/listings.csv` as **listings** using Text/CSV. Set rating to decimal with English (US) locale, keep missing ratings null and set delivery to whole number. Add [Measures.dax](Measures.dax) one measure at a time. Format Delivery share as a percentage.

Use cards for Outlets, Rated outlets and Delivery share. Add a horizontal bar chart of Delivery share by country and a matrix of country and city with Rated outlets and Mean stars. Add a cuisine slicer. With filters cleared, check for 16 outlets, 14 rated and 50% delivery. Compute totals from listings to avoid averaging the country percentages.

## Verification and limits

Python 3.12.14 ran the SQL and CSV export locally. Four tests passed for rating denominators, tied ranks and sparse cities, invalid ratings, and blank CSV values. Excel Power Query and DAX are supplied as source and have not been executed in the desktop apps. No native workbook or PBIX is included.

AI assisted with the reconstruction, including fixture design, SQL, Python, Power Query, DAX, tests and documentation.
