#!/usr/bin/env python3
"""Validate the economics and finance paper CSV catalog."""

from __future__ import annotations

import csv
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "papers.csv"
EXPECTED_FIELDS = [
    "paper_id",
    "title",
    "authors",
    "year",
    "publication_type",
    "venue",
    "doi",
    "url",
    "abstract",
    "abstract_source_url",
    "fields",
    "jel_codes",
    "keywords",
    "access_type",
    "added_on",
    "notes",
]
REQUIRED_FIELDS = [
    "paper_id",
    "title",
    "authors",
    "year",
    "publication_type",
    "url",
    "fields",
    "access_type",
    "added_on",
]
PUBLICATION_TYPES = {
    "journal_article",
    "working_paper",
    "book_chapter",
    "conference_paper",
    "report",
}
ACCESS_TYPES = {"open_access", "publisher_page", "working_paper", "metadata_only"}
DOI_PATTERN = re.compile(r"^10\.\d{4,9}/\S+$")
PAPER_ID_PATTERN = re.compile(r"^P\d{6}$")


def is_http_url(value: str) -> bool:
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def validate_catalog(path: Path = CATALOG) -> list[str]:
    errors: list[str] = []
    if not path.exists():
        return [f"Catalog file not found: {path}"]

    try:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            headers = reader.fieldnames
            if headers is None:
                return ["Catalog is empty or has no header row."]
            if len(headers) != len(set(headers)):
                errors.append("Header row contains duplicate field names.")
            if headers != EXPECTED_FIELDS:
                errors.append(
                    "Header row does not match the documented schema. "
                    f"Expected {EXPECTED_FIELDS!r}, got {headers!r}."
                )
            seen_ids: set[str] = set()
            seen_dois: set[str] = set()
            seen_urls: set[str] = set()

            for row_number, row in enumerate(reader, start=2):
                if None in row:
                    errors.append(f"Row {row_number}: has more values than the header.")
                    continue
                values = {key: (value or "").strip() for key, value in row.items()}
                if not any(values.values()):
                    continue

                for field in REQUIRED_FIELDS:
                    if not values.get(field):
                        errors.append(f"Row {row_number}: missing required field '{field}'.")

                paper_id = values.get("paper_id", "")
                if paper_id:
                    if not PAPER_ID_PATTERN.fullmatch(paper_id):
                        errors.append(
                            f"Row {row_number}: paper_id must use the format P000001."
                        )
                    if paper_id in seen_ids:
                        errors.append(f"Row {row_number}: duplicate paper_id '{paper_id}'.")
                    seen_ids.add(paper_id)

                year = values.get("year", "")
                if year:
                    try:
                        parsed_year = int(year)
                        if not 1700 <= parsed_year <= 2100:
                            raise ValueError
                    except ValueError:
                        errors.append(
                            f"Row {row_number}: year must be an integer from 1700 to 2100."
                        )

                publication_type = values.get("publication_type", "")
                if publication_type and publication_type not in PUBLICATION_TYPES:
                    errors.append(
                        f"Row {row_number}: unsupported publication_type "
                        f"'{publication_type}'."
                    )

                access_type = values.get("access_type", "")
                if access_type and access_type not in ACCESS_TYPES:
                    errors.append(
                        f"Row {row_number}: unsupported access_type '{access_type}'."
                    )

                doi = values.get("doi", "")
                if doi:
                    normalized_doi = doi.removeprefix("https://doi.org/").lower()
                    if not DOI_PATTERN.fullmatch(normalized_doi):
                        errors.append(f"Row {row_number}: DOI format looks invalid.")
                    if normalized_doi in seen_dois:
                        errors.append(f"Row {row_number}: duplicate DOI '{doi}'.")
                    seen_dois.add(normalized_doi)

                for field in ("url", "abstract_source_url"):
                    value = values.get(field, "")
                    if value and not is_http_url(value):
                        errors.append(
                            f"Row {row_number}: '{field}' must be an http(s) URL."
                        )

                url = values.get("url", "")
                if url:
                    normalized_url = url.rstrip("/").lower()
                    if normalized_url in seen_urls:
                        errors.append(f"Row {row_number}: duplicate URL '{url}'.")
                    seen_urls.add(normalized_url)

                if values.get("abstract") and not values.get("abstract_source_url"):
                    errors.append(
                        f"Row {row_number}: abstract_source_url is required "
                        "when an abstract is included."
                    )

                added_on = values.get("added_on", "")
                if added_on:
                    try:
                        date.fromisoformat(added_on)
                    except ValueError:
                        errors.append(
                            f"Row {row_number}: added_on must use YYYY-MM-DD format."
                        )
    except (OSError, UnicodeError, csv.Error) as exc:
        return [f"Could not read catalog: {exc}"]

    return errors


def main() -> int:
    errors = validate_catalog()
    if errors:
        print(f"Catalog validation failed with {len(errors)} error(s):")
        for error in errors:
            print(f"- {error}")
        return 1

    with CATALOG.open(encoding="utf-8-sig", newline="") as handle:
        record_count = sum(1 for _ in csv.DictReader(handle))
    print(f"Catalog is valid ({record_count} paper row(s)).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
