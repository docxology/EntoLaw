# Versioning and releases

The current development version is `2027.01.02`. Use `YYYY.MM.DD` for
a planned edition and append `.N` for further editions on the same day.
The lockfile normalizes the version to `2027.1.2`. The draft date records
the edition. It does not change the dates on source checks.

The project version, manuscript, citation file, CodeMeta and Zenodo
submission metadata must agree with the planned changelog heading.
Run `python scripts/check_metadata_consistency.py` after edits.

The [GitHub release](https://github.com/docxology/EntoLaw/releases/tag/v1.1.0)
retains its original 2026-11-29 date. Its
citation records the [concept DOI](https://doi.org/10.5281/zenodo.21137276)
for the series. The [archived manuscript](https://zenodo.org/records/21137277)
is version `1.0.0`. Neither identifier establishes publication of the draft.

Before release, follow the [review protocol](../REVIEW_PROTOCOL.md), refresh
derived documentation, run the tests and prepare release notes. Tagging
requires maintainer authorization. Preserve existing tags and minted DOIs.
