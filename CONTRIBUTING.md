# Contributing

## Record quality

- Verify each record against the linked source before submitting it.
- Preserve the title and author order shown by the source.
- Use the publication year for published work and the posted year for working papers.
- Add a DOI when the source provides one. Do not invent or infer a DOI.
- Use a stable source URL. Prefer DOI landing pages, publisher pages, or official repository records.
- Add abstracts only when the source makes them openly accessible and reuse is permitted. Include the source URL alongside each abstract.
- Separate multiple authors with `;`. Separate multiple fields, JEL codes, and keywords with `;`.
- Use an existing `paper_id` only when updating that record. Assign the next unused identifier in the form `P000001` for a new record.
- Search by DOI, title, and URL before adding a paper to avoid duplicates.
- Leave unknown optional values empty. Do not fill fields with guesses.

## Allowed values

`publication_type` must be one of:

- `journal_article`
- `working_paper`
- `book_chapter`
- `conference_paper`
- `report`

`access_type` must be one of:

- `open_access`
- `publisher_page`
- `working_paper`
- `metadata_only`

Use ISO dates (`YYYY-MM-DD`) for `added_on`.

## Before submitting

Run:

```bash
python scripts/validate_catalog.py
```

Include the source link in the record itself so reviewers can verify the metadata without relying on an external explanation.
