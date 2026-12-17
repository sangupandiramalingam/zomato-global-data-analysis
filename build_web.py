"""Build the offline dashboard data file. No external JavaScript required."""
import json
import sqlite3
from contextlib import closing
from run import build, ROOT

with closing(sqlite3.connect(':memory:')) as db:
    build(db)
    rows = db.execute('SELECT Country,City,Cuisine,Tier,Rating,Delivery,Cost,Votes FROM outlets')
    payload = json.dumps(list(rows), separators=(',',':'))
    (ROOT/'listings.js').write_text('const listings='+payload+';\n', encoding='utf8')
