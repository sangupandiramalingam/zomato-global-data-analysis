import base64
import gzip
import json
import sqlite3
import unittest
from prepare import clean, ROOT
from run import build


class Snapshot(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        build(self.db)

    def test_reconciliation(self):
        for view in ('markets','cities','segments'):
            self.assertEqual(self.db.execute(
                f'SELECT SUM(outlets), SUM(rated) FROM {view}').fetchone(), (9551,7403))
        self.assertEqual(self.db.execute(
            'SELECT SUM(priced),SUM(delivery),SUM(votes) FROM segments').fetchone(),
            (9533,2451,1498645))

    def test_market_boundaries(self):
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM markets').fetchone()[0],15)
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM cities').fetchone()[0],141)
        self.assertEqual(self.db.execute(
            "SELECT outlets FROM cuisines WHERE Country='India' AND position=1").fetchone()[0],2990)
        self.assertEqual(self.db.execute('SELECT SUM(outlets) FROM cuisines').fetchone()[0],9542)

    def test_invalid_rating(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute('UPDATE outlets SET Rating=10')

    def test_duplicates_missing_and_conflicts(self):
        row = dict(zip(['Restaurant ID','Country Code','City','Cuisines','Has Online delivery',
                        'Aggregate rating','Average Cost for two','Price range','Votes'],
                       ['3','1','  New  Delhi ','','Yes','0','0','2','0']))
        self.assertEqual(clean([row,row]), [(3,'India','New Delhi','Unknown',None,1,2,None,0)])
        with self.assertRaisesRegex(ValueError,'Conflicting'):
            clean([row,dict(row,Votes='10')])

    def test_model_matches_sql_input(self):
        model = json.loads((ROOT/'powerbi/Zomato.SemanticModel/model.bim').read_text())
        lines = model['model']['tables'][0]['partitions'][0]['source']['expression']
        data = ''.join(line.strip().strip('",') for line in lines if line.strip().startswith('"'))
        self.assertEqual(gzip.decompress(base64.b64decode(data)),(ROOT/'data/outlets.csv').read_bytes())
