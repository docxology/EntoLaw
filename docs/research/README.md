# Methods and records-access research

Start with the [source ledger](methods_sources.yaml) for declared source
identities and reading extent. The [depth readings](depth_readings.json) retain
the exact scope of targeted public checks and retrieval failures. The
[instrument readings](instrument_readings.json) and [provenance
record](PROVENANCE.json) document additional source bindings.

| Task | Record |
| --- | --- |
| Review the curated decisions and patents frame | [Statistical protocol](statistical_protocol.md) |
| Review the coding units and decision rules | [Rhetorical codebook](rhetorical_codebook.md) · [Coding review configuration](../../config/coding_review.yaml) |
| Check who might hold a record and which process applies | [Records-access playbook](records_access_playbook.md) · [Research plan](../../config/records_research.yaml) |
| Trace registered propositions to manuscript claims | [Accuracy methodology](../ACCURACY_METHODOLOGY.md) · [Review protocol](../REVIEW_PROTOCOL.md) |

The frame and its figure describe the curated records. They provide neither
a disclosure-rate denominator nor an estimate of doctrinal prevalence. The
coding configuration selects hash-bound spans and operational decision rules.
Its retained entries declare no independent reviews or judgments, so agreement
remains unassessed. The prospective records plan identifies questions to ask of
possible custodians. The public directory contains no received agency corpus.

## Local integrity validation

In the qualified project environment, run from the project root:

```sh
.venv/bin/python scripts/check_research_integrity.py --project-root . --json
```

The [integrity declaration](../../config/research_integrity.yaml) selects the
local ledgers and file pins. The read-only check reports on declared metadata,
reading extent and file digests. External text correspondence and current law
require a separate source review. A local pin authenticates the retained bytes
it identifies.

## Read the paper and verify the public snapshot

Use the [published PDF guide](../../output/pdf/README.md) to identify the
version of record. For the working paper, follow the [pinned public replay
recipe](../local_validation.md#replay-the-public-snapshot) in a disposable
checkout and read the PDF, EPUB or HTML it produces. Keep the HTML with its
figures and data. The reader uses retained public inputs.

The native lock validation and synthetic case-register exercise have their own
scope. Reproduction of the original case cache and the corpus-dependent tests
remain tracked in [issue #17](https://github.com/docxology/EntoLaw/issues/17).
