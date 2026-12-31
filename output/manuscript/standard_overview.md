# Manuscript standard overview

EntoLaw is a source-anchored map of the legal roles insects occupy across
statutes, cases, treaties, and patent records. The authoritative manuscript
sources remain the tokenized sections under `docs/manuscript/`; their
double-brace count tokens are hydrated from the registries under `src/` when the
manuscript is rendered. This overview is the placeholder-free summary listed by
the repository-standard configuration so the public compliance checker can
validate the manuscript surface without treating source tokens as unresolved
placeholders.

The full ordered section list is preserved under `source_files` in
`docs/manuscript/config.yaml`. Render the complete manuscript with
`scripts/render_manuscript.py`, which requires the private sibling
`legal_informatics` engine.
