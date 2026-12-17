"""Build the fictional example in memory, then export tables for Excel and Power BI."""
import csv
import sqlite3
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VIEWS = ("listings", "markets", "leading_cuisines", "city_ratings")


def build(db):
    for script in ("sample.sql", "analysis.sql"):
        db.executescript((ROOT / script).read_text(encoding="utf-8"))


def export(db, directory):
    directory.mkdir(exist_ok=True)
    for name in VIEWS:
        rows = db.execute(f"SELECT * FROM {name} ORDER BY 1, 2")
        with (directory / f"{name}.csv").open("w", newline="", encoding="utf-8-sig") as file:
            writer = csv.writer(file)
            writer.writerow(column[0] for column in rows.description)
            writer.writerows(rows)


if __name__ == "__main__":
    with closing(sqlite3.connect(":memory:")) as db:
        build(db)
        export(db, ROOT / "output")
        print("Synthetic sample | Country, outlets, rated, mean stars, delivery %")
        for row in db.execute("SELECT * FROM markets ORDER BY delivery_pct DESC"):
            print(*row, sep=" | ")
