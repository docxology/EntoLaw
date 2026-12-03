# AGENTS.md — `EntoLaw/output/pdf`

> PDF render products. Layout verified by direct listing after a clean local validation build (2026-11-16).

## Scope
- Parent docs: `EntoLaw/output/AGENTS.md`.

## Layout
Tracked: `EntoLaw_combined.pdf` (archived local v1.0.0 build), `_combined_manuscript.{md,tex,aux,bbl,toc}`, `references.bib`, `AGENTS.md`, `README.md`. Ignored: `*.log`, `*.blg`, `EntoLaw_manuscript_combined.pdf` (current local render).

## Gotchas
- Preserve `EntoLaw_combined.pdf` in the source checkout. The public replay
  writes a fresh PDF with this name in its disposable checkout. Follow the
  [PDF guide](README.md) for the published release and its digest.
- `scripts/render_manuscript.py` pins `SOURCE_DATE_EPOCH`, so the PDF text, `/CreationDate` and trailer `/ID` are stable; only the bookend barcode strip (pages 1 and last) still carries the template's wall-clock stamp, which is why the render PDF is not tracked.
