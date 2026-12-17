"""Convert Kaggle's v2 zomato.csv into a minimal, reproducible public extract."""
import csv
import hashlib
import io
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIGEST = '100f5b85699357666b8e8e7ae57d18c723c47fe2a6b47f59809cbbe9d19d21b2'
# Country-Code.xlsx, spelling normalized. Keep dollar markets separate.
MARKETS = dict(zip([1,14,30,37,94,148,162,166,184,189,191,208,214,215,216],
    'India|Australia|Brazil|Canada|Indonesia|New Zealand|Philippines|Qatar|Singapore|South Africa|Sri Lanka|Turkey|UAE|United Kingdom|United States'.split('|')))
CITIES = {'Brasí_lia':'Brasília', 'Sí£o Paulo':'São Paulo', 'ÛÁstanbul':'Istanbul'}
FIELDS = 'Outlet Country City Cuisine Rating Delivery Tier Cost Votes'.split()


def clean(rows):
    seen = {}
    for item in rows:
        key = int(item['Restaurant ID'])
        city = ' '.join(item['City'].split())
        cuisine = item['Cuisines'].split(',')[0].strip() or 'Unknown'
        delivery = {'Yes':1, 'No':0}[item['Has Online delivery'].strip()]
        rating, cost = float(item['Aggregate rating']), int(item['Average Cost for two'])
        tier, votes = int(item['Price range']), int(item['Votes'])
        market = MARKETS[int(item['Country Code'])]
        if not (key > 0 and city and 0 <= rating <= 5 and cost >= 0 and votes >= 0 and 1 <= tier <= 4):
            raise ValueError(f'Invalid record {key}')
        row = (key, market, CITIES.get(city, city), cuisine, rating or None,
               delivery, tier, cost or None, votes)
        if key in seen and row != seen[key]:
            raise ValueError(f'Conflicting rows for {key}')
        seen[key] = row
    return list(seen.values())


if __name__ == '__main__':
    source = Path(sys.argv[1])
    if source.suffix.lower() == '.zip':
        with zipfile.ZipFile(source) as archive:
            raw = archive.read('zomato.csv')
    else:
        raw = source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise SystemExit('Expected unmodified Kaggle version 2 zomato.csv')
    rows = list(csv.DictReader(io.StringIO(raw.decode('latin1'))))
    distinct = clean(rows)
    with (ROOT/'data/outlets.csv').open('w', newline='', encoding='utf8') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(FIELDS)
        writer.writerows(distinct)
    print(len(rows), 'rows read,', len(rows)-len(distinct), 'duplicates removed')
