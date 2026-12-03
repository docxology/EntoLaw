# pdf

PDF render products for `EntoLaw`.

## Contents
- `EntoLaw_manuscript_combined.pdf` — the current local render (`scripts/render_manuscript.py`), ignored: its bookend barcode strip carries the template's wall-clock stamp. Formal publication is forbidden by `config/manuscript_metadata.yaml`.
- `EntoLaw_combined.pdf` preserves an earlier local v1.0.0 build.
- `_combined_manuscript.{md,tex,aux,bbl,toc}` and `references.bib` are
  checked-in LaTeX build files.
- `AGENTS.md`, `README.md`.

LaTeX/biber logs (`*.log`, `*.blg`) and the current render PDF are run-local and ignored.

## Published version

Use the [July 2026 version of record](https://doi.org/10.5281/zenodo.21137277) or the
[v1.0.0 GitHub release PDF](https://github.com/docxology/EntoLaw/releases/download/v1.0.0/Friedman_2026_Entomological_5a189170.pdf).
The [publication ledger](../data/publication_ledger.json) lists the release PDF
digests.

## Usage

See the [output guide](../README.md) for the native build and the
[public snapshot replay](../../docs/local_validation.md#replay-the-public-snapshot)
for a fresh local PDF, HTML and EPUB.
