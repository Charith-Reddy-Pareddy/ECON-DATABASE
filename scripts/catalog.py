#!/usr/bin/env python3
"""Manage a local SQLite database backed by the repository CSV catalog."""

from __future__ import annotations

import argparse
import csv
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

try:
    from .validate_catalog import EXPECTED_FIELDS, validate_catalog
except ImportError:  # Support direct execution as `python scripts/catalog.py`.
    from validate_catalog import EXPECTED_FIELDS, validate_catalog

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CSV = ROOT / "data" / "papers.csv"
DEFAULT_DB = ROOT / "data" / "catalog.sqlite3"

SCHEMA = """
CREATE TABLE IF NOT EXISTS papers (
    paper_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    authors TEXT NOT NULL,
    year INTEGER NOT NULL,
    publication_type TEXT NOT NULL,
    venue TEXT,
    doi TEXT UNIQUE,
    url TEXT NOT NULL,
    abstract TEXT,
    abstract_source_url TEXT,
    fields TEXT NOT NULL,
    jel_codes TEXT,
    keywords TEXT,
    access_type TEXT NOT NULL,
    added_on TEXT NOT NULL,
    notes TEXT
);
CREATE INDEX IF NOT EXISTS papers_year_idx ON papers(year);
CREATE INDEX IF NOT EXISTS papers_title_idx ON papers(title);
"""


def connect(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    connection.executescript(SCHEMA)
    return connection


def import_csv(csv_path: Path, db_path: Path) -> int:
    errors = validate_catalog(csv_path)
    if errors:
        raise ValueError("\n".join(errors))

    with csv_path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))

    columns = ", ".join(EXPECTED_FIELDS)
    placeholders = ", ".join("?" for _ in EXPECTED_FIELDS)
    update_columns = ", ".join(
        f"{field}=excluded.{field}" for field in EXPECTED_FIELDS if field != "paper_id"
    )
    statement = (
        f"INSERT INTO papers ({columns}) VALUES ({placeholders}) "
        f"ON CONFLICT(paper_id) DO UPDATE SET {update_columns}"
    )

    with closing(connect(db_path)) as connection:
        with connection:
            for row in rows:
                connection.execute(
                    statement,
                    [row.get(field, "") or None for field in EXPECTED_FIELDS],
                )
    return len(rows)


def search_papers(
    db_path: Path,
    query: str = "",
    field: str | None = None,
    year_from: int | None = None,
    year_to: int | None = None,
    limit: int = 20,
) -> list[sqlite3.Row]:
    if limit < 1:
        raise ValueError("limit must be at least 1")
    conditions: list[str] = []
    parameters: list[object] = []
    if query:
        conditions.append(
            "(title LIKE ? OR authors LIKE ? OR abstract LIKE ? OR "
            "fields LIKE ? OR keywords LIKE ? OR venue LIKE ?)"
        )
        pattern = f"%{query}%"
        parameters.extend([pattern] * 6)
    if field:
        conditions.append("fields LIKE ?")
        parameters.append(f"%{field}%")
    if year_from is not None:
        conditions.append("year >= ?")
        parameters.append(year_from)
    if year_to is not None:
        conditions.append("year <= ?")
        parameters.append(year_to)

    sql = "SELECT * FROM papers"
    if conditions:
        sql += " WHERE " + " AND ".join(conditions)
    sql += " ORDER BY year DESC, title COLLATE NOCASE LIMIT ?"
    parameters.append(limit)
    with closing(connect(db_path)) as connection:
        return list(connection.execute(sql, parameters))


def export_csv(db_path: Path, output_path: Path) -> int:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with closing(connect(db_path)) as connection:
        rows = connection.execute(
            f"SELECT {', '.join(EXPECTED_FIELDS)} FROM papers ORDER BY year, title"
        ).fetchall()
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=EXPECTED_FIELDS)
        writer.writeheader()
        writer.writerows({key: row[key] or "" for key in EXPECTED_FIELDS} for row in rows)
    return len(rows)


def print_papers(rows: list[sqlite3.Row]) -> None:
    if not rows:
        print("No papers found.")
        return
    for row in rows:
        print(f"{row['paper_id']} ({row['year']}) {row['title']} — {row['authors']}")
        print(f"  Fields: {row['fields']} | Source: {row['url']}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help="SQLite database path")
    commands = parser.add_subparsers(dest="command", required=True)

    commands.add_parser("init", help="create the SQLite database and schema")

    import_parser = commands.add_parser("import", help="validate and import a CSV catalog")
    import_parser.add_argument("csv_path", nargs="?", type=Path, default=DEFAULT_CSV)

    search_parser = commands.add_parser("search", help="search paper metadata")
    search_parser.add_argument("query", nargs="?", default="")
    search_parser.add_argument("--field")
    search_parser.add_argument("--year-from", type=int)
    search_parser.add_argument("--year-to", type=int)
    search_parser.add_argument("--limit", type=int, default=20)

    export_parser = commands.add_parser("export", help="export database records to CSV")
    export_parser.add_argument("output", type=Path)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "init":
            with closing(connect(args.db)):
                pass
            print(f"Initialized {args.db}")
        elif args.command == "import":
            count = import_csv(args.csv_path, args.db)
            print(f"Imported or updated {count} paper row(s) from {args.csv_path}")
        elif args.command == "search":
            if (
                args.year_from is not None
                and args.year_to is not None
                and args.year_from > args.year_to
            ):
                raise ValueError("year-from cannot be greater than year-to")
            print_papers(
                search_papers(
                    args.db,
                    args.query,
                    args.field,
                    args.year_from,
                    args.year_to,
                    args.limit,
                )
            )
        elif args.command == "export":
            count = export_csv(args.db, args.output)
            print(f"Exported {count} paper row(s) to {args.output}")
    except (OSError, sqlite3.Error, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
