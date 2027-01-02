# src

`src/` of the parent project.

Part of `EntoLaw`.

## Contents
Files: `AGENTS.md`, `README.md`, `__init__.py`, `case_candidate_cache.py`, `case_candidate_metrics.py`, `case_candidates.py`, `case_records.py`, `cases.py`, `citations.py`, `claim_ledger.py`, `claim_ledger_loading.py`, `claim_ledger_models.py`, `claim_ledger_validation.py`, `figure_caption_records.py`, `institutions.py`, `interconnections.py`, `manuscript_variables.py`, `metrics.py`, `registry_analysis.py`, `release_archive.py`, `release_metadata.py`, `roles.py`, `species.py`, `statute_records.py`, `statutes.py`, `taxon_records.py`, `timeline.py`, `validation.py`, `viz.py`, `viz_citation_date_records.py`, `viz_cover.py`, `web_bookends.py`, `web_export.py`

`web_bookends.py` validates transmission headings and restores their public
fragment links during the web export preflight. See the
[local validation guide](../docs/local_validation.md).

## Usage
- See `EntoLaw/README.md` for how this directory is produced and used.

## Registry frame analysis

`registry_analysis.py` adapts curated decision/patent entries to the engine's
descriptive API, retains exact cell membership, and renders the jurisdiction by
role figure with its source-hashed data table. No request ages or legal findings
are inferred from authored summaries.
