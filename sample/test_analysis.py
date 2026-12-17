import csv
import sqlite3
import tempfile
import unittest
from pathlib import Path
from run import build, export


class Analysis(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        build(self.db)

    def test_denominators(self):
        self.assertEqual(self.db.execute("SELECT SUM(outlets), SUM(rated) FROM markets").fetchone(),
                         (16, 14))
        self.assertEqual(self.db.execute("SELECT * FROM markets WHERE country='India'").fetchone(),
                         ("India", 5, 4, 4.2, 80.0))

    def test_ties_and_sparse_city(self):
        self.assertEqual(self.db.execute(
            "SELECT COUNT(*) FROM leading_cuisines WHERE country='UAE'").fetchone()[0], 4)
        self.assertIsNone(self.db.execute("SELECT * FROM city_ratings WHERE city='Bristol'").fetchone())

    def test_invalid_rating(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("UPDATE outlets SET rating=7 WHERE outlet_id=1")

    def test_export(self):
        with tempfile.TemporaryDirectory() as folder:
            export(self.db, Path(folder))
            with (Path(folder) / "listings.csv").open(encoding="utf-8-sig") as file:
                rows = list(csv.DictReader(file))
            self.assertEqual(len(rows), 16)
            self.assertEqual(sum(r["rating"] == "" for r in rows), 2)
