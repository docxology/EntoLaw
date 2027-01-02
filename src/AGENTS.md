# AGENTS.md — `EntoLaw/src`

> `src/` of the parent project. Verified by direct listing (fleet doc pass, 2026-08-29).

## Scope
- Parent standard: the `AGENTS.md` of the lifecycle directory this project sits in; parent project docs: `EntoLaw/AGENTS.md`.

## Layout
Files: `AGENTS.md`, `README.md`, `__init__.py`, `case_candidate_cache.py`, `case_candidate_metrics.py`, `case_candidates.py`, `case_records.py`, `cases.py`, `citations.py`, `claim_ledger.py`, `claim_ledger_loading.py`, `claim_ledger_models.py`, `claim_ledger_validation.py`, `figure_caption_records.py`, `institutions.py`, `interconnections.py`, `manuscript_variables.py`, `metrics.py`, `registry_analysis.py`, `release_archive.py`, `release_metadata.py`, `roles.py`, `species.py`, `statute_records.py`, `statutes.py`, `taxon_records.py`, `timeline.py`, `validation.py`, `viz.py`, `viz_citation_date_records.py`, `viz_cover.py`, `web_bookends.py`, `web_export.py`

`web_bookends.py` validates transmission headings and restores their public
fragment links during the web export preflight. See the
[local validation guide](../docs/local_validation.md).

- `case_candidates.py` — CourtListener case-CANDIDATE register:
  builds/renders/checks `data/case_candidates.yaml` from the inputs read by
  `case_candidate_cache.py` (the query registry `config/case_candidate_queries.yaml`,
  the recorded responses in `data/courtlistener_cache/`, and their record types;
  split out for the publication size gate, re-exported by `case_candidates`). Every row is
  `status: candidate`; nothing here can write `verified`. See
  `docs/CASE_CANDIDATES.md`.
- `case_candidate_metrics.py` — pure cross-tabs over the candidate register for
  the candidate-leads figure: candidates per declared legal issue by
  conservatively-derived court level (`court_level`), and candidates by filing
  decade. Reads `case_candidates` and `config/legal_issues.yaml` only; writes
  nothing and cannot promote a row past `status: candidate`. The only module
  through which `manuscript_variables.py` and `viz.py` ever see candidate
  data — see `docs/CASE_CANDIDATES.md`'s "Surfaced, never promoted" section.

## Kind
- Category: **src**. `src/` of the parent project.

## Release metadata

`release_archive.py` checks the Zenodo record against the publication ledger and validates the draft date.

`release_metadata.py` compares the source and manuscript versions, author
identities and license. Drafts cite the previous edition in a separate
reference. Keep its concept DOI and release date with that edition.

## Agent notes
- See the parent project's AGENTS.md/README.md for the authoritative description.

## Gotchas
- None.

## Registry frame adapter

`registry_analysis.py` — derived-output adapter over the actual public case and
patent registry; exact membership and source-hashed joint coverage table plus
figure. It reuses the shared descriptive engine and supplies no request data or
legal-compliance interpretation.
