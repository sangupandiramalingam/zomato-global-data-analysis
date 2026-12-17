"""Run with Python 3.12 and SQLite 3.37+."""
import csv
import sqlite3
from pathlib import Path
from contextlib import closing
from prepare import ROOT, FIELDS


def build(db):
    db.execute('CREATE TABLE staging (' + ','.join(FIELDS) + ')')
    with (ROOT/'data/outlets.csv').open(encoding='utf8') as f:
        rows = csv.reader(f)
        if next(rows) != FIELDS:
            raise ValueError('Invalid CSV header')
        db.executemany('INSERT INTO staging VALUES (?,?,?,?,?,?,?,?,?)', rows)
    db.executescript((ROOT/'analysis.sql').read_text(encoding='utf8'))


if __name__ == '__main__':
    output = ROOT/'output'
    output.mkdir(exist_ok=True)
    with closing(sqlite3.connect(':memory:')) as db:
        build(db)
        for view, order in [('markets','outlets DESC'),('cities','outlets DESC'),
                            ('cuisines','Country, position, Cuisine'),('prices','Country,Tier'),('segments','Country,City,Tier')]:
            result = db.execute(f'SELECT * FROM {view} ORDER BY {order}')
            with (output/f'{view}.csv').open('w', encoding='utf-8-sig', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([c[0] for c in result.description])
                writer.writerows(result)
        print('Outlets, rated, mean stars, delivery, cities, countries, unknown cuisine, missing cost')
        print(db.execute("""SELECT count(*),count(Rating),avg(Rating),sum(Delivery),
              count(distinct City),count(distinct Country),sum(Cuisine='Unknown'),
              count(*)-count(Cost) FROM outlets""").fetchone())
