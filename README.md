# Economics and Finance Research Paper Database

A curated, source-linked catalog of economics and finance research papers. The repository stores bibliographic metadata and links to publisher or research-repository records. It does not redistribute full texts or abstracts.

The initial collection contains 18 papers across labor, development, macroeconomics, banking, corporate finance, and asset pricing. It is a starting bibliography, not an exhaustive or ranked list. Each entry should be checked against its linked record, and coverage can be expanded as the project develops.

## Repository contents

- `data/papers.csv` is the catalog. Each row represents one work.
- `scripts/validate_catalog.py` checks required fields, identifiers, and duplicate records.
- `scripts/catalog.py` imports the CSV into SQLite and supports searching and exporting records.
- `CONTRIBUTING.md` explains the record and source standards.

## Add a paper

1. Add one row to `data/papers.csv`.
2. Include a DOI or stable source URL so the record can be verified.
3. Use the abstract only when it is available from an openly accessible source. Keep the abstract text as published and record the source URL.
4. Run the validator with `python scripts/validate_catalog.py`.
5. Submit the change for review.

## Catalog fields

| Field | Required | Meaning |
|---|---:|---|
| `paper_id` | Yes | Stable local identifier, such as `P000001`. |
| `title` | Yes | Published or working-paper title. |
| `authors` | Yes | Authors separated by `; `. Preserve the source order. |
| `year` | Yes | Publication or working-paper year. |
| `publication_type` | Yes | One of `journal_article`, `working_paper`, `book_chapter`, `conference_paper`, or `report`. |
| `venue` | No | Journal, series, publisher, or conference. |
| `doi` | No | DOI without a resolver prefix. |
| `url` | Yes | Stable landing page, DOI resolver, or repository record. |
| `abstract` | No | Abstract text from a source that permits access and reuse. |
| `abstract_source_url` | No | Source for the abstract when included. |
| `fields` | Yes | Semicolon-separated broad topics, such as `macroeconomics;monetary economics`. |
| `jel_codes` | No | Semicolon-separated JEL codes. |
| `keywords` | No | Semicolon-separated keywords. |
| `access_type` | Yes | One of `open_access`, `publisher_page`, `working_paper`, or `metadata_only`. |
| `added_on` | Yes | Date added in ISO format, `YYYY-MM-DD`. |
| `notes` | No | Brief provenance or disambiguation note. |

For unknown fields, leave the value empty. Do not guess metadata. Keep one canonical row per work and use the DOI when available to identify duplicates.

## Validation

Requires Python 3.9 or later and no third-party packages.

```bash
python scripts/validate_catalog.py
```

The validator exits with a nonzero status if it finds errors. It does not establish that a paper exists or that its metadata is accurate. Check every record against its linked source.

## Use the local SQLite database

Requires Python 3.9 or later. No third-party packages are needed.

```bash
python scripts/catalog.py init
python scripts/catalog.py import
python scripts/catalog.py search "monetary policy" --field macroeconomics --year-from 2010
python scripts/catalog.py export /tmp/papers-export.csv
```

The database is created at `data/catalog.sqlite3` and is ignored by Git. The CSV remains the portable source of truth. Import validates the CSV first and safely updates records with matching `paper_id`. Search checks titles, authors, abstracts, fields, keywords, and venues. Searches can be limited by field and year range.

Run the test suite with `python -m unittest discover -s tests -v`.

## Scope and source standards

The catalog can include economics and finance journal articles, working papers, book chapters, conference papers, and research reports. Prefer DOI landing pages, publisher records, and official working-paper repositories such as NBER, CEPR, SSRN, RePEc, and institutional repositories. Link to an open version when one is lawfully available.

Treat the catalog as bibliographic metadata, not investment advice or an endorsement of a paper's claims. Abstracts and paper texts remain subject to the terms of their original sources.

## License

No license has been selected yet. Until one is added, reuse of this repository's original material is not granted beyond rights that apply by law. Source papers, abstracts, and metadata may have separate terms.
