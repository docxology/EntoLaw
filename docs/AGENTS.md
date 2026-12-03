# AGENTS.md — EntoLaw docs/

## Scope
Guidance for agents working in this documentation directory.

## Layout
- `README.md` — human entry point; navigation for contributors and operators
- `ACCURACY_METHODOLOGY.md` — registry-to-manuscript accuracy contract
- `REVIEW_PROTOCOL.md` — claim and citation review protocol
- `CASE_CANDIDATES.md` — what `data/case_candidates.yaml` is, how it is
  fetched/regenerated, and the human-only path to promote a candidate into a
  real claim
- `COURTLISTENER_WATCH.md` — what `config/courtlistener_watch.yaml` and
  `config/courtlistener_alerts.yaml` are for, the dry-run default, the
  no-delete guarantee, and the request-rate budget

## Conventions observed in this repo
- Manuscript prose contains `{{TOKEN}}` placeholders by design; they are
  substituted at render time from registry-derived variables
  (`scripts/generate_manuscript_variables.py`, `scripts/z_generate_manuscript_variables.py`).
  Never hard-code numbers into prose.
- Registry-derived facts must remain `{{TOKEN}}` values or registry-backed text
  (see REVIEW_PROTOCOL.md).
- Business logic lives in `src/`; `scripts/` files are thin orchestrators.

## Maintenance
Keep this index current when files are added or removed. Only factual claims
traceable to repo files belong here.

## Research resources

`research/README.md` maps the source ledger and review protocols. Preserve
reading extent and failed current-law retrievals. `config/records_research.yaml`
contains prospective questions rather than evidence of custody or record
existence. Keep public sources separate from private received records.

Use the [research contributor guide](research/AGENTS.md) when editing the
source ledger, research protocols or local evidence pins.
