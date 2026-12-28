import csv
import sqlite3
import tempfile
import unittest
from pathlib import Path

from scripts.catalog import export_csv, import_csv, search_papers

HEADERS = [
    "paper_id", "title", "authors", "year", "publication_type", "venue", "doi",
    "url", "abstract", "abstract_source_url", "fields", "jel_codes", "keywords",
    "access_type", "added_on", "notes",
]


def paper(paper_id="P000001", title="Credit and the Economy", year="2020"):
    return {
        "paper_id": paper_id,
        "title": title,
        "authors": "A. Researcher; B. Economist",
        "year": year,
        "publication_type": "working_paper",
        "venue": "Research Series",
        "doi": "10.1234/example.1",
        "url": "https://example.org/papers/credit-economy",
        "abstract": "",
        "abstract_source_url": "",
        "fields": "macroeconomics;finance",
        "jel_codes": "E44;G21",
        "keywords": "credit;business cycles",
        "access_type": "working_paper",
        "added_on": "2026-01-15",
        "notes": "",
    }


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.csv_path = self.root / "papers.csv"
        self.db_path = self.root / "catalog.sqlite3"
        self.write_rows([paper()])

    def tearDown(self):
        self.temp_dir.cleanup()

    def write_rows(self, rows):
        with self.csv_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=HEADERS)
            writer.writeheader()
            writer.writerows(rows)

    def test_import_search_filter_and_export(self):
        self.assertEqual(import_csv(self.csv_path, self.db_path), 1)
        matches = search_papers(self.db_path, query="credit", field="finance", year_from=2019)
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0]["paper_id"], "P000001")

        output = self.root / "export.csv"
        self.assertEqual(export_csv(self.db_path, output), 1)
        with output.open(encoding="utf-8", newline="") as handle:
            exported = list(csv.DictReader(handle))
        self.assertEqual(exported[0]["title"], "Credit and the Economy")

    def test_import_is_safe_to_repeat(self):
        import_csv(self.csv_path, self.db_path)
        self.assertEqual(import_csv(self.csv_path, self.db_path), 1)
        with sqlite3.connect(self.db_path) as connection:
            self.assertEqual(connection.execute("SELECT COUNT(*) FROM papers").fetchone()[0], 1)

    def test_invalid_catalog_is_rejected(self):
        row = paper()
        row["url"] = "file:///tmp/paper.pdf"
        self.write_rows([row])
        with self.assertRaisesRegex(ValueError, r"http\(s\) URL"):
            import_csv(self.csv_path, self.db_path)

    def test_search_can_return_no_matches(self):
        import_csv(self.csv_path, self.db_path)
        self.assertEqual(search_papers(self.db_path, query="unmatched phrase"), [])


if __name__ == "__main__":
    unittest.main()
