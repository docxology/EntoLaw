# EntoLaw — A Field Map of Entomological Law

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.21137276.svg)](https://doi.org/10.5281/zenodo.21137276)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](LICENSE)
[![Release](https://img.shields.io/github/v/release/docxology/EntoLaw)](https://github.com/docxology/EntoLaw/releases)

A source-anchored, reproducible reference for **entomological law** (legal
entomology): the synthetic field where insects and the legal system collide.
The reference is organized around eight registered legal **roles** an insect can
occupy — witness, regulated threat, protected subject, property, invention,
defendant, moral patient, and weapon — while leaving room for other roles a
larger field map could add. It binds those roles to a machine-readable
registry of cases, statutes, species, institutions, historical milestones, and
cross-domain interconnections.

![Entomological Law field map: insects as evidence, threat, property, product, patient and weapon, with the registered roles in this release](output/figures/cover.png)

It is built on the research-template's two-layer, thin-orchestrator,
claim-sourced pattern: all domain knowledge lives in source-of-truth registries
under `src/`, every count in the
manuscript is generated from those registries, legal propositions are
source-bound in the bibliography, and every externally-sourced numeral is bound to a
verifiable quote in a claim ledger.

## What's here

| Path | Contents |
| --- | --- |
| `src/roles.py` | Registered legal roles (the manuscript spine) |
| `src/cases.py` | Landmark decisions (Daubert, Almond Alliance, Chakrabarty, …) |
| `src/statutes.py` | Statutes, regulations, treaties across nine categories |
| `src/species.py` | Insect taxa by role (lanternfly, monarch, Oxitec mosquito, trial weevils, …) |
| `src/institutions.py` | Certifying and regulatory bodies (ABFE, APHIS, USFWS, EFSA, …) |
| `src/timeline.py` | Long historical arc of milestones (-1650 → 2026) |
| `src/interconnections.py` | The recurring themes that link the roles |
| `src/manuscript_variables.py` | `{{TOKEN}}` generation (no hard-coded prose numbers) |
| `src/claim_ledger.py` + `data/claim_ledger.yaml` | External-statistic verification |
| `src/case_candidates.py` + `data/case_candidates.yaml` | CourtListener case-**candidate** register — never a claim source; see `docs/CASE_CANDIDATES.md` |
| `src/viz.py` (+ `legal_informatics` figure harnesses) | Deterministic matplotlib figures |
| `docs/manuscript/` | Modular, token-injected manuscript (abstract → conclusion) |
| `docs/ACCURACY_METHODOLOGY.md` | What the offline gates prove vs. the live oracle |
| `docs/REVIEW_PROTOCOL.md` | Deep-review checklist and final gate sequence |
| `docs/CASE_CANDIDATES.md` | The case-candidate register: what it is, how to rebuild it, how to promote a candidate |

## Install, run and review

Use the declared Python 3.15.2 environment, the compatible shared engine and
the rendering template. [Local validation](docs/local_validation.md) covers
provisioning, the complete offline gate, and its output and receipt paths.
[Review protocol](docs/REVIEW_PROTOCOL.md) covers reviewing the source and
the rendered package.

Install the locked offline environment from the project root (after making the
declared engine and template available as described in the local validation
guide):

```bash
uv sync --locked --offline --extra dev --no-python-downloads
```

Then run the offline gate and verification commands:

```bash
.venv/bin/python -m legal_informatics.local_validation --project-root .
.venv/bin/python scripts/generate_case_candidates.py --check
```

The first command runs the declared offline gate, including the configured
manuscript render. The [public snapshot replay](docs/local_validation.md#replay-the-public-snapshot)
builds PDF, HTML and EPUB with the pinned Template checkout and checked-in inputs. The second verifies the committed case-candidate register
against the checked-in cache. Run both through the qualified offline runner
when working in a managed vault. Formal publication is forbidden by the
distribution declaration.

See the [documentation index](docs/README.md) for manuscript sources, evidence
review, case candidates and the prospective records-access plan.

## Guarantees and their limits

The offline test suite guarantees the manuscript's *internal* numbers are
generated from the registries and cannot drift, and that every numeral-form
external statistic is attributed and well-formed. The claim ledger also covers
volatile current-status claims that the manuscript needs to preserve. The separately authorized live suite fetches the ledger URLs and checks for
the recorded quotes. See [`docs/ACCURACY_METHODOLOGY.md`](docs/ACCURACY_METHODOLOGY.md)
and [`docs/REVIEW_PROTOCOL.md`](docs/REVIEW_PROTOCOL.md) for the full boundary.
The registries are curated to anchor each role with its leading authorities —
they are not a census of the entire field, and every figure caption states that
scope.

## Citation

Cite via [`CITATION.cff`](CITATION.cff), or:

```bibtex
@software{friedman2026entomologicallaw,
  title   = {Entomological Law},
  author  = {Friedman, Daniel Ari},
  year    = {2026},
  version = {1.1.0},
  doi     = {10.5281/zenodo.21137276},
  url     = {https://github.com/docxology/EntoLaw}
}
```

This checkout targets [planned edition 2027.01.02](docs/guides/versioning-and-releases.md).
The citation above identifies the previous GitHub release.

**Concept DOI** (always resolves to the latest version): [10.5281/zenodo.21137276](https://doi.org/10.5281/zenodo.21137276)
**Releases:** [v1.1.0](https://github.com/docxology/EntoLaw/releases/tag/v1.1.0) · [v1.0.0](https://github.com/docxology/EntoLaw/releases/tag/v1.0.0) ([Zenodo 1.0.0 record](https://doi.org/10.5281/zenodo.21137277))

Licensed under [CC-BY-4.0](LICENSE).

Located coding plans use `config/coding_review.yaml` and the shared builder before hydration in the bounded local gate. New reports in `output/coding_review_v1/` distinguish authored registry summaries from short public-instrument passage copies. This edition declares no performed coding or agreement estimate.

## Acknowledgments

We thank **Aset Uisin** ([OrganeticSphere/yuce](https://github.com/OrganeticSphere/yuce)) for an independent deterministic evidence-kernel audit of `tahc_nws2026` across Web Archive snapshots and the live Texas Animal Health Commission page, which surfaced the summer 2026 wording transition in `new-world-screwworm-spread-2026` and informed claim-ledger page-version pinning (`archive_url` and `source_text_sha256`).
